"""Renders one drawing (a block face, a sheet, a frame) as color, normal and material map in the Vyx style.

The style: every square of the drawing is a little tile. Squares of one tone lie at one height and form a plate; a lighter
plate lies higher. Between two plates is a wall of one texel that falls ONE way. Never a groove on both sides of a border,
never a soft blur across one. On top lies quiet grain that fits the material.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve

from scripts.pixlli import pixlli_items as items

LUM = np.array([0.30, 0.59, 0.11], np.float32)
CLEAR = 8
SIDES = ((0, -1), (0, 1), (-1, 0), (1, 0))


@dataclass
class Mat:
    """What one part of a drawing is made of."""
    kind: str = "plain"  # a key of KINDS
    f0: int | None = None  # LabPBR metal id (230 iron, 231 gold, 234 copper, 255 colored metal), only for kind metal
    tol: float | None = None  # neighbors that differ by up to this many levels are one plate
    step: float | None = None  # height of a small step in texels; None: from KINDS
    more: float | None = None  # extra height for a step of 90 levels
    grain: float = 1.0  # strength of the grain
    gloss: tuple[float, float] | None = None  # smoothness of the darkest and lightest squares, 0 to 254
    sss: int = 0  # LabPBR blue channel: 1-64 porosity, 65-255 light shines through
    jitter: float | None = None  # difference between single squares of one tone


@dataclass
class Look:
    """Everything a family may decide about a drawing."""
    mats: dict[int, Mat] = field(default_factory=lambda: {1: Mat()})
    part: np.ndarray | None = None  # number of the material of each ORIGINAL pixel (0: nothing); None: all 1
    wrap: bool = True  # the face repeats: top meets bottom, left meets right
    lift: np.ndarray | None = None  # extra height of each ORIGINAL pixel in texels, e.g. -1.5 for the joints of bricks
    form: np.ndarray | None = None  # smooth height in texels for each texel of the RESULT (size x size), e.g. a wide bevel
    contrast: float = 1.0  # of the drawing, around its mean color
    glow: np.ndarray | None = None  # light given off by each ORIGINAL pixel, 0 to 254
    redraw: object = None  # function (rgba16, part, rng, look) -> (rgba32, part32) for the 32 grid; None: draw32.redraw
    square: bool = False  # 32 grid: corners stay square and seams become one square wide (bricks, panels, planks); False: natural shapes
    parallax: bool = True  # write heights to the alpha channel of the normal map (only for full faces)


#        tol, step, more, jitter, gloss, grain
KINDS = {
    "stone": (5, 0.34, 0.55, 0.030, (40, 92), 0.75), "brick": (6, 0.34, 0.60, 0.030, (34, 84), 0.75), "soil": (5, 0.44, 0.60, 0.035, (14, 50), 0.8),
    "sand": (4, 0.26, 0.50, 0.025, (28, 76), 0.7), "wood": (5, 0.34, 0.70, 0.022, (52, 104), 0.9), "bark": (5, 0.44, 0.80, 0.030, (20, 62), 0.9),
    "metal": (5, 0.32, 0.60, 0.020, (104, 168), 0.6), "crystal": (7, 0.40, 0.55, 0.020, (190, 244), 0.7), "glass": (10, 0.34, 0.40, 0.0, (232, 252), 0.3),
    "ice": (6, 0.24, 0.40, 0.012, (190, 236), 0.6), "snow": (4, 0.20, 0.40, 0.010, (60, 112), 0.5), "leaf": (7, 0.46, 0.60, 0.030, (34, 92), 0.6),
    "plant": (8, 0.34, 0.50, 0.020, (34, 92), 0.5), "cloth": (4, 0.28, 0.45, 0.018, (16, 44), 0.8), "leather": (6, 0.32, 0.50, 0.025, (48, 92), 0.8),
    "bone": (6, 0.30, 0.50, 0.015, (80, 128), 0.8), "flesh": (6, 0.36, 0.55, 0.020, (70, 140), 0.7), "slime": (10, 0.30, 0.40, 0.010, (190, 240), 0.4),
    "fire": (12, 0.10, 0.20, 0.0, (40, 70), 0.2), "fluid": (12, 0.10, 0.20, 0.0, (220, 250), 0.1), "plain": (6, 0.32, 0.55, 0.022, (62, 118), 0.7),
}
SURFACE = {"brick": "stone", "soil": "food", "sand": "stone", "bark": "wood", "ice": "crystal", "snow": "bone", "leaf": "plain", "plant": "plain",
           "flesh": "leather", "slime": "glass", "fire": "glass", "fluid": "glass"}
SSS = {"leaf": 150, "plant": 150, "slime": 200, "ice": 170, "snow": 90, "crystal": 120}


def contact(z: np.ndarray, c: int, soft) -> np.ndarray:
    """Ambient occlusion: a plate throws a soft shadow on the lower one beside it and has a light rim itself.
    Torch light in shaders does not use the normal map, so indoors this map is what makes the pieces stand out."""
    near, wide = soft(z, max(0.28 * c, 0.5)) - z, soft(z, max(0.8 * c, 0.8)) - z
    near = np.sign(near) * np.maximum(np.abs(near) - 0.06, 0)  # the grain of a plate is no edge
    shadow = 0.55 * np.tanh(4 * np.maximum(near, 0)) + 0.26 * np.tanh(1.3 * np.maximum(wide - 0.06, 0))
    return np.clip(0.82 - shadow + 0.18 * np.tanh(9 * np.maximum(-near, 0)), 0.1, 1)


def roll(a: np.ndarray, dy: int, dx: int, wrap: bool, fill=0) -> np.ndarray:
    """The neighbor a[y + dy, x + dx] of every place."""
    return np.roll(a, (-dy, -dx), (0, 1)) if wrap else items._shift(a, dy, dx, fill=fill)


def up(a: np.ndarray, k: int) -> np.ndarray:
    return a.repeat(k, 0).repeat(k, 1)


def value(m: Mat, i: int):
    return KINDS.get(m.kind, KINDS["plain"])[i]


def step(d: np.ndarray, tol: np.ndarray, small: np.ndarray, more: np.ndarray) -> np.ndarray:
    """How much higher a square lies than a neighbor that is d levels darker."""
    return np.sign(d) * np.clip((np.abs(d) - tol) / 5 + 0.35, 0, 1) * (np.abs(d) > tol) * (small + more * np.clip(np.abs(d) / 90, 0, 1))


def heights(lum: np.ndarray, part: np.ndarray, look: Look) -> np.ndarray:
    """Height of every square in texels. All steps are solved together, so that they agree all over the face."""
    h, w = lum.shape
    solid = part > 0
    table = {k: np.zeros(int(part.max()) + 1, np.float32) for k in ("tol", "step", "more")}
    for i, m in look.mats.items():
        if i < len(table["tol"]):
            table["tol"][i] = value(m, 0) if m.tol is None else m.tol
            table["step"][i] = value(m, 1) if m.step is None else m.step
            table["more"][i] = value(m, 2) if m.more is None else m.more
    a = np.arange(h * w).reshape(h, w)
    ij = []
    for dy, dx in ((0, 1), (1, 0)):
        b = np.roll(a, (-dy, -dx), (0, 1))
        keep = np.ones((h, w), bool)
        if not look.wrap:
            keep[h - 1 if dy else slice(None), w - 1 if dx else slice(None)] = False
        keep &= solid & solid.ravel()[b]
        ij.append(np.stack([a[keep], b[keep]], 1))
    i, j = np.concatenate(ij).T
    if not len(i):
        return np.zeros((h, w), np.float32)
    L, P = lum.ravel(), part.ravel()
    d = L[i] - L[j]
    tol, small, more = (np.maximum(table[k][P[i]], table[k][P[j]]) for k in ("tol", "step", "more"))
    one = (np.abs(d) <= tol) & (P[i] == P[j])
    _, plate = connected_components(coo_matrix((np.ones(one.sum()), (i[one], j[one])), shape=(h * w, h * w)), directed=False)
    want = step(d, tol, small, more)[~one]
    pi, pj = plate[i[~one]], plate[j[~one]]
    n = plate.max() + 1
    e = np.ones(len(pi))
    m = coo_matrix((np.concatenate([e, e, -e, -e, np.full(n, 0.03)]), (np.concatenate([pi, pj, pi, pj, np.arange(n)]), np.concatenate([pi, pj, pj, pi, np.arange(n)]))), shape=(n, n))
    v = np.bincount(pi, want, n) - np.bincount(pj, want, n)
    return np.asarray(spsolve(m.tocsc(), v))[plate].reshape(h, w).astype(np.float32)


def grain(rng, m: Mat, mask: np.ndarray, scale: float):
    """(brightness, relief, gloss) of a material's surface. Square and repeating as far as the noise of pixlli_items allows."""
    n = max(mask.shape)
    q = np.zeros((n, n), bool)
    q[:mask.shape[0], :mask.shape[1]] = mask
    kind = SURFACE.get(m.kind, m.kind)
    f0 = m.f0 if m.kind == "metal" else None
    out = items.surface(rng, kind, f0, "body", q, scale)
    return [np.asarray(a, np.float32)[:mask.shape[0], :mask.shape[1]] for a in out]


def render(art: np.ndarray, look: Look, c: int, seed: int, grid: int = 16):
    """(color, normal, material) maps. art: the drawing (RGBA, h x w squares); c: texels across one square.
    look.part and look.lift must already have the size of art (see family.render_frame, which redraws them for the 32 grid)."""
    h, w = art.shape[:2]
    H, W = h * c, w * c
    solid = art[..., 3] > CLEAR
    part = np.where(solid, 1 if look.part is None else look.part, 0).astype(int)
    rgb = art[..., :3].astype(np.float32)
    lum = np.where(solid, rgb @ LUM, 0)
    wrap = look.wrap
    mode = "wrap" if wrap else "nearest"
    soft = lambda a, s: ndimage.gaussian_filter(a, s, mode=mode)

    lie = heights(lum, part, look)
    if look.lift is not None:
        lie = lie + look.lift
    if (~solid).any() and solid.any():  # what is empty lies as high as its neighbor, so that only real edges show
        near = tuple(ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True))
        filled, lum_filled = lie[near], lum[near]
    else:
        filled, lum_filled = lie, lum
    big, P, LIE, TONE = up(solid, c), up(part, c), up(filled, c), up(lum_filled, c)
    color = up(rgb, c)

    # ---- walls
    gx, gy, rim = (np.zeros((H, W), np.float32) for _ in range(3))
    edge_light = np.zeros((H, W), np.float32)
    ys, xs = np.arange(H) % c, np.arange(W) % c
    for dy, dx in SIDES:
        t = (xs if dx < 0 else c - 1 - xs)[None, :] if dx else (ys if dy < 0 else c - 1 - ys)[:, None]
        first = np.broadcast_to(t == 0, (H, W))
        there = roll(big, dy, dx, wrap, False)
        drop = np.where(there, LIE - roll(LIE, dy, dx, wrap), 0.55) * first * big
        drop = np.clip(drop, -2.6, 2.6)
        if c <= 2:  # a square of 2 texels: only the higher one slopes, so both stay flat and apart
            g = (0.75 if c == 2 else 0.5) * np.maximum(drop, 0)
        else:
            g = 0.5 * drop
        gx, gy = gx - dx * g, gy - dy * g
        rim = np.maximum(rim, np.abs(drop) * np.where(drop > 0, 0.6, 1.0))
        force = np.clip(np.abs(drop) / 0.9, 0, 1)
        edge_light += np.where(drop > 0, 3.0, -6.0) * force * (1 if c > 1 else 0.4)
    deep = np.clip(soft(LIE, 1.1 * c / 2) - LIE, 0, 1.2) + np.clip(soft(LIE, 1.0 * c) - LIE, 0, 1.2)

    if look.form is not None:
        pad = np.pad(look.form, 1, mode="wrap" if wrap else "edge")
        fy, fx = (pad[2:, 1:-1] - pad[:-2, 1:-1]) / 2, (pad[1:-1, 2:] - pad[1:-1, :-2]) / 2
        gx, gy = gx + fx, gy + fy
        deep = deep + np.clip(soft(look.form, 2.0) - look.form, 0, 1)

    # ---- surface, one material after the other
    add, bump, gloss = (np.zeros((H, W), np.float32) for _ in range(3))
    spec = np.zeros((H, W, 4), np.float32)
    spec[..., 3] = 255
    scale = 0.5 * min(max(c * grid / 16 / 4, 0.5), 2)
    for i, m in look.mats.items():
        q = P == i
        if not q.any():
            continue
        a, b, s = grain(np.random.default_rng([seed, 5, i]), m, q, scale)
        g = value(m, 5) * m.grain
        add[q], bump[q], gloss[q] = (a * g)[q], (b * g)[q], (s * g)[q]
        lo, hi = m.gloss or value(m, 4)
        p10, p95 = np.percentile(TONE[q], (10, 95))
        lit = np.clip((TONE - p10) / max(float(p95 - p10), 30), 0, 1)
        spec[q, 0] = (lo + (hi - lo) * lit)[q]
        spec[q, 1] = (m.f0 or 230) if m.kind == "metal" else 10
        spec[q, 2] = 0 if m.kind == "metal" else (m.sss or SSS.get(m.kind, 0))
    by, bx = np.gradient(soft(bump, 0.4))
    gx, gy = gx + 0.30 * bx, gy + 0.30 * by

    # ---- color: the drawing keeps its mean color, so tinted and matching textures still fit
    if solid.any():
        mean = rgb[solid].mean(0)
        color = mean + (color - mean) * look.contrast
    level = np.maximum(color @ LUM, 12)
    shade = (add * np.clip(0.55 + level / 300, 0.3, 1.2) + edge_light * np.clip(0.4 + level / 220, 0.3, 1.3)) / level
    color = color * (1 + np.clip(shade, -0.5, 0.6) - 0.13 * np.minimum(deep, 1))[..., None]
    if solid.any():
        now = color[big].mean(0)
        color = color * np.clip((rgb[solid].mean(0) + 1) / (now + 1), 0.85, 1.2)
    albedo = np.dstack([np.clip(np.rint(color), 0, 255), up(art[..., 3], c)]).astype(np.uint8)
    albedo[~big] = 0

    nz = 1 / np.sqrt(1 + gx * gx + gy * gy)
    alpha = np.full((H, W), 255, np.float32)
    if look.parallax and solid.all():  # 1 texel is 1/64 of a block, and the full range is 1/4 of a block in most shaders
        z = LIE + (look.form if look.form is not None else 0)
        alpha = 255 - np.clip((np.percentile(z, 99) - z) * 11, 0, 70)
    normal = np.dstack([127.5 - 127.5 * gx * nz, 127.5 - 127.5 * gy * nz, 255 * contact(LIE if look.form is None else LIE + soft(look.form, 0.9), c, soft), alpha])
    normal = np.clip(np.rint(normal), 0, 255).astype(np.uint8)
    normal[~big] = (128, 128, 255, 255)

    spec[..., 0] = np.clip((spec[..., 0] + gloss) * (1 - 0.12 * np.minimum(rim, 1)), 4, 254)
    if look.glow is not None:
        g = up(look.glow, c)
        spec[..., 3] = np.where(g >= 2, np.minimum(g, 254), 255)
    spec[~big] = (0, 0, 0, 255)
    return albedo, normal, np.clip(np.rint(spec), 0, 255).astype(np.uint8)
