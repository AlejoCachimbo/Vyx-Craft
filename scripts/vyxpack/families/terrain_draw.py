"""Draws ground: the renderer of core.py with four additions, and a 32 grid drawing for natural shapes.

 - a face may repeat in one direction only (the side of a grass block), and its border never shows as a rim
 - the grain repeats without a seam, and may come from another texture (the stone of an ore has the grain of the plain stone)
 - a part may lie a set height above the others (ore on stone, grass over dirt), whatever its color
 - crystals have facets: each patch of one tone is a flat face that leans to or away from the light
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve

from scripts.pixlli import grid32, pixlli_items as items
from scripts.vyxpack import draw32
from scripts.vyxpack.core import CLEAR, LUM, SIDES, SSS, SURFACE, Look, Mat, step, up, value


@dataclass
class Ground(Look):
    """A Look with what only ground needs. wrap is unused here: see around."""
    around: tuple[bool, bool] = (True, True)  # repeats up and down, left and right
    rise: dict[int, float] = field(default_factory=dict)  # part -> how high it lies above part 1, in texels
    seeds: dict[int, int] = field(default_factory=dict)  # part -> seed of its grain, if not that of the texture
    facet: dict[int, float] = field(default_factory=dict)  # part -> how far its faces lean
    rough: float = 0.10  # 32 grid: how freely the outlines of natural shapes wander
    chunk: float = 0.0  # 32 grid: how many corners stay square, about half at 0.12
    grow: float = 0.0  # 32 grid: lighter patches grow over darker ones (stones over their joints)
    plates: tuple[float, float, int] = (0.5, 0.16, 4)  # 32 grid: share of the face with fine plates, their height in texels, longest side
    shade: float = 1.0  # how much the walls show in the color map
    edge: int = 0  # 32 grid: seed of the outline between the parts, so that two textures with the same outline stay the same
    free: bool = True  # 32 grid: the outline of the whole drawing may change (False: it is the exact cut of a model)
    hang: bool = False  # 32 grid: part 2 hangs from above in blades of one square


@dataclass
class Art:
    """A drawing ready to render. high: the tone that decides the height of each square; extra: height added to it."""
    rgba: np.ndarray
    part: np.ndarray
    high: np.ndarray
    extra: np.ndarray
    glow: np.ndarray | None = None
    source: np.ndarray | None = None  # index of the old pixel each square shows


# ---------------------------------------------------------------- noise that repeats

def unit(a: np.ndarray) -> np.ndarray:
    return (a - a.mean()) / max(float(a.std()), 1e-6)


def surface(rng, m: Mat, mask: np.ndarray, scale: float) -> list[np.ndarray]:
    """(brightness, relief, gloss) of a material. It goes on without a seam over all four edges."""
    h, w = mask.shape
    white = lambda: rng.standard_normal((h, w)).astype(np.float32)
    soft = lambda a, s: ndimage.gaussian_filter(a, s, mode="wrap")
    cloud = lambda cell: unit(soft(white(), max(cell * scale, 2.0) * 0.45))
    speck = lambda much=0.55: unit(white() + much * unit(soft(white(), 0.8)))
    zero = np.zeros((h, w), np.float32)
    k = m.kind
    if k in ("stone", "brick"):
        chip = np.clip(cloud(3.4) - 1.1, 0, 1)
        return [7.0 * speck(0.8) + 3.6 * cloud(8) - 9 * chip, 0.20 * speck(0.8) - 0.8 * chip, -8 * chip]
    if k == "soil":
        pore = np.clip(cloud(2.8) - 1.1, 0, 1.2)
        return [8.6 * speck(0.8) + 3.0 * cloud(6) - 10 * pore, 0.22 * speck(0.8) - 0.8 * pore, -8 * pore]
    if k == "sand":
        grain = speck(0.2)
        glint = np.clip(white() - 2.3, 0, 1)
        return [7.5 * grain + 2.0 * cloud(7) + 14 * glint, 0.26 * grain, 60 * glint]
    if k == "snow":
        glint = np.clip(white() - 2.3, 0, 1)
        return [2.6 * speck(1.0) + 2.4 * cloud(8), 0.10 * speck(1.0), 90 * glint]
    if k == "ice":
        return [2.4 * speck() + 3.0 * cloud(9), zero, 6 * cloud(9)]
    if k in ("crystal", "glass"):
        return [2.6 * speck() + 2.6 * cloud(8), zero, 5 * cloud(8)]
    if k in ("leaf", "plant"):
        return [5.0 * speck(0.3) + 3.0 * cloud(5), 0.20 * speck(0.3), zero]
    if k in ("metal", "wood", "bark", "cloth", "leather"):  # the grain of the items; near the border it is mixed with itself, moved by half
        n = max(h, w)
        q = np.zeros((n, n), bool)
        q[:h, :w] = mask
        out = items.surface(rng, SURFACE.get(k, k), m.f0 if k == "metal" else None, "body", q, scale)
        return [seamless(np.asarray(a, np.float32)[:h, :w]) for a in out]
    return [4.6 * speck() + 3.6 * cloud(8), 0.14 * speck(), zero]


def seamless(a: np.ndarray) -> np.ndarray:
    for axis, n in enumerate(a.shape):
        if n < 12:
            continue
        d = np.minimum(np.arange(n), np.arange(n)[::-1]).astype(np.float32)
        t = np.clip((d - 1) / 4, 0, 1)
        t = t[:, None] if axis == 0 else t[None]
        a = (a * t + np.roll(a, n // 2, axis) * (1 - t)) / np.sqrt(t * t + (1 - t) ** 2)
    return a


# ---------------------------------------------------------------- heights

def near(a: np.ndarray, dy: int, dx: int, around) -> np.ndarray:
    """The neighbor a[y + dy, x + dx]. Past an edge that does not repeat lies the same as on it."""
    out = np.roll(a, (-dy, -dx), (0, 1))
    if dy and not around[0]:
        out[-1 if dy > 0 else 0] = a[-1 if dy > 0 else 0]
    if dx and not around[1]:
        out[:, -1 if dx > 0 else 0] = a[:, -1 if dx > 0 else 0]
    return out


def heights(high: np.ndarray, part: np.ndarray, look: Ground) -> np.ndarray:
    """core.heights, but the step between two parts is the difference of their rise."""
    h, w = high.shape
    solid = (part > 0).ravel()
    n = int(part.max()) + 1
    table = {k: np.zeros(n, np.float32) for k in ("tol", "step", "more", "rise")}
    for i, m in look.mats.items():
        if i < n:
            table["tol"][i], table["step"][i], table["more"][i] = (value(m, k) if v is None else v for k, v in enumerate((m.tol, m.step, m.more)))
            table["rise"][i] = look.rise.get(i, 0)
    a = np.arange(h * w).reshape(h, w)
    ij = []
    for axis, along in enumerate(look.around):
        b = np.roll(a, -1, axis)
        keep = solid[a] & solid[b]
        if not along:
            keep[(-1, slice(None)) if axis == 0 else (slice(None), -1)] = False
        ij.append(np.stack([a[keep], b[keep]], 1))
    i, j = np.concatenate(ij).T
    if not len(i):
        return np.zeros((h, w), np.float32)
    L, P = high.ravel(), part.ravel()
    d = L[i] - L[j]
    tol, small, more = (np.maximum(table[k][P[i]], table[k][P[j]]) for k in ("tol", "step", "more"))
    same = P[i] == P[j]
    one = same & (np.abs(d) <= tol)
    _, plate = connected_components(coo_matrix((np.ones(one.sum()), (i[one], j[one])), shape=(h * w, h * w)), directed=False)
    want = np.where(same, step(d, tol, small, more), table["rise"][P[i]] - table["rise"][P[j]])[~one]
    pi, pj = plate[i[~one]], plate[j[~one]]
    n = plate.max() + 1
    e = np.where(same, 1.0, 2.0)[~one]
    k = np.arange(n)
    m = coo_matrix((np.concatenate([e, e, -e, -e, np.full(n, 0.03)]), (np.concatenate([pi, pj, pi, pj, k]), np.concatenate([pi, pj, pj, pi, k]))), shape=(n, n))
    v = np.bincount(pi, want * e, n) - np.bincount(pj, want * e, n)
    return np.asarray(spsolve(m.tocsc(), v))[plate].reshape(h, w).astype(np.float32)


def faces(high: np.ndarray, part: np.ndarray, look: Ground, rng) -> tuple[np.ndarray, np.ndarray]:
    """(gx, gy) of each square of a crystal: a light face leans to the light at the upper left, a dark one away from it."""
    gx, gy = np.zeros(high.shape, np.float32), np.zeros(high.shape, np.float32)
    for i, much in look.facet.items():
        q = part == i
        if not q.any() or not much:
            continue
        mode = ["wrap" if a else "nearest" for a in look.around]
        w = ndimage.uniform_filter(q.astype(np.float32), 5, mode=mode)
        mean = ndimage.uniform_filter(np.where(q, high, 0).astype(np.float32), 5, mode=mode) / np.maximum(w, 1e-3)
        lean = np.clip((high - mean) / max(1.3 * float(high[q].std()), 12), -1, 1) * much
        key = np.round(high / 6).astype(int) * 7 + np.round(mean / 24).astype(int)  # patches of one tone lean the same way
        turn = rng.uniform(-0.75, 0.75, 4096)[key % 4096] + np.pi / 4
        gx[q], gy[q] = (lean * np.cos(turn))[q], (lean * np.sin(turn))[q]
    return gx, gy


# ---------------------------------------------------------------- the maps

def render(art: Art, look: Ground, c: int, seed: int, grid: int):
    """(color, normal, material). See core.render; the comments there hold here too."""
    h, w = art.part.shape
    H, W = h * c, w * c
    solid = art.part > 0
    around = look.around
    mode = ["wrap" if a else "nearest" for a in around]
    soft = lambda a, s: ndimage.gaussian_filter(a, s, mode=mode)
    rgb = art.rgba[..., :3].astype(np.float32)

    lie = heights(art.high, art.part, look) + art.extra
    tone = rgb @ LUM
    if (~solid).any() and solid.any():
        at = tuple(ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True))
        lie, tone = lie[at], tone[at]
    big, P, LIE, TONE, color = (up(a, c) for a in (solid, art.part, lie, tone, rgb))

    gx, gy, rim, edge = (np.zeros((H, W), np.float32) for _ in range(4))
    ys, xs = np.arange(H) % c, np.arange(W) % c
    for dy, dx in SIDES:
        t = (xs if dx < 0 else c - 1 - xs)[None, :] if dx else (ys if dy < 0 else c - 1 - ys)[:, None]
        drop = np.where(near(big, dy, dx, around), LIE - near(LIE, dy, dx, around), 0.55) * (t == 0) * big
        drop = np.clip(drop, -2.6, 2.6)
        g = (0.75 if c == 2 else 0.5) * np.maximum(drop, 0) if c <= 2 else 0.5 * drop
        gx, gy = gx - dx * g, gy - dy * g
        rim = np.maximum(rim, np.abs(drop) * np.where(drop > 0, 0.6, 1.0))
        edge += np.where(drop > 0, 3.0, -6.0) * np.clip(np.abs(drop) / 0.9, 0, 1) * (1 if c > 1 else 0.4)
    deep = np.clip(soft(LIE, 0.55 * c) - LIE, 0, 1.2) + np.clip(soft(LIE, 1.0 * c) - LIE, 0, 1.2)
    if look.form is not None:
        fy, fx = (near(look.form, 1, 0, around) - near(look.form, -1, 0, around)) / 2, (near(look.form, 0, 1, around) - near(look.form, 0, -1, around)) / 2
        gx, gy = gx + fx, gy + fy
        deep = deep + np.clip(soft(look.form, 2.0) - look.form, 0, 1)
        edge += 10 * np.clip(fx + fy, -0.8, 0.8)
    fx, fy = faces(art.high, art.part, look, np.random.default_rng([seed, 9]))
    gx, gy = gx + up(fx, c), gy + up(fy, c)

    add, bump, gloss = (np.zeros((H, W), np.float32) for _ in range(3))
    spec = np.zeros((H, W, 4), np.float32)
    spec[..., 3] = 255
    scale = 0.5 * min(max(c * grid / 16 / 4, 0.5), 2)
    for i, m in look.mats.items():
        q = P == i
        if not q.any():
            continue
        a, b, s = surface(np.random.default_rng([look.seeds.get(i, seed), 5, 1 if i in look.seeds else i]), m, q, scale)
        g = value(m, 5) * m.grain * float(np.clip(0.36 + TONE[q].std() / 14, 0.45, 1))  # a quiet drawing gets quiet grain
        add[q], bump[q], gloss[q] = (a * g)[q], (b * g)[q], (s * g)[q]
        lo, hi = m.gloss or value(m, 4)
        p10, p95 = np.percentile(TONE[q], (10, 95))
        spec[q, 0] = (lo + (hi - lo) * np.clip((TONE - p10) / max(float(p95 - p10), 30), 0, 1))[q]
        spec[q, 1] = (m.f0 or 230) if m.kind == "metal" else 10
        spec[q, 2] = 0 if m.kind == "metal" else (m.sss or SSS.get(m.kind, 0))
    b = soft(bump, 0.4)
    gx, gy = gx + 0.15 * (near(b, 0, 1, around) - near(b, 0, -1, around)), gy + 0.15 * (near(b, 1, 0, around) - near(b, -1, 0, around))

    if solid.any() and look.contrast != 1:
        mean = rgb[solid].mean(0)
        color = mean + (color - mean) * look.contrast
    level = np.maximum(color @ LUM, 12)
    shade = (add * np.clip(0.55 + level / 300, 0.3, 1.2) + look.shade * edge * np.clip(0.4 + level / 220, 0.3, 1.3)) / level
    color = color * (1 + np.clip(shade, -0.5, 0.6) - 0.13 * np.minimum(deep, 1))[..., None]
    if solid.any():
        color = color * np.clip((rgb[solid].mean(0) + 1) / (color[big].mean(0) + 1), 0.85, 1.2)
    albedo = np.dstack([np.clip(np.rint(color), 0, 255), up(art.rgba[..., 3], c)]).astype(np.uint8)
    albedo[~big] = 0

    steep = np.sqrt(gx * gx + gy * gy)
    limit = np.minimum(1, 2.0 / np.maximum(steep, 1e-6))  # never steeper than about 63 degrees
    gx, gy = gx * limit, gy * limit
    nz = 1 / np.sqrt(1 + gx * gx + gy * gy)
    alpha = np.full((H, W), 255, np.float32)
    if look.parallax and solid.all():
        z = LIE + (look.form if look.form is not None else 0)
        alpha = 255 - np.clip((np.percentile(z, 99) - z) * 11, 0, 70)
    normal = np.dstack([127.5 - 127.5 * gx * nz, 127.5 - 127.5 * gy * nz, 252 - 20 * np.minimum(rim, 1) - 46 * np.minimum(deep, 1), alpha])
    normal = np.clip(np.rint(normal), 0, 255).astype(np.uint8)
    normal[~big] = (128, 128, 255, 255)
    spec[..., 0] = np.clip((spec[..., 0] + gloss) * (1 - 0.12 * np.minimum(rim, 1)), 4, 254)
    if art.glow is not None:
        g = up(art.glow, c)
        spec[..., 3] = np.where(g >= 2, np.minimum(g, 254), 255)
    spec[~big] = (0, 0, 0, 255)
    return albedo, normal, np.clip(np.rint(spec), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- drawings

def plain(frame: np.ndarray, look: Ground) -> Art:
    """The drawing as it is."""
    zero = np.zeros(frame.shape[:2], np.float32)
    return Art(frame, look.part, frame[..., :3].astype(np.float32) @ LUM, zero if look.lift is None else look.lift, look.glow)


def fine(frame: np.ndarray, look: Ground, rng) -> Art:
    """The drawing on a grid of twice as many squares."""
    h, w = frame.shape[:2]
    source = straight(frame, look) if look.square else natural(frame, look, rng)
    flat = lambda a: a.reshape(h * w, *a.shape[2:])[source]
    part = flat(look.part)
    color = flat(frame)[..., :3].astype(np.float32)
    high = color @ LUM
    extra = np.zeros(high.shape, np.float32) if look.lift is None else flat(look.lift).copy()
    lum = frame[..., :3].astype(np.float32) @ LUM
    for i, m in look.mats.items():
        q = part == i
        if q.sum() < 4:
            continue
        share, tall, most = look.plates
        if m.kind in ("crystal", "glass", "ice", "fluid", "slime"):
            share, tall = 0.6 * share, 0.5 * tall
        long = stretch(lum, look.part == i)
        p = scales(rng, q, share, most, long)
        much = value(m, 3) if m.jitter is None else m.jitter
        much *= float(np.clip(95 / max(np.median(high[q]), 1), 1, 1.8) * np.clip(0.36 + high[q].std() / 14, 0.4, 1))
        color[q] *= (1 + 1.4 * much * p + 0.4 * much * rng.choice((-1, 0, 1), q.shape))[q][:, None]
        extra[q] += tall * p[q]
    alpha, own = flat(frame)[..., 3], up(frame[..., 3], 2)
    alpha = np.where((alpha > CLEAR) & (own > CLEAR), own, alpha)  # thin glass and thick glass stay where they were
    rgba = np.dstack([np.clip(np.rint(color), 0, 255), alpha]).astype(np.uint8)
    return Art(rgba, part, high, extra, None if look.glow is None else flat(look.glow), source)


def stretch(lum: np.ndarray, q: np.ndarray) -> float:
    """How a drawing runs: 1 along the rows, -1 along the columns, 0 neither."""
    if q.sum() < 9:
        return 0.0
    side = lambda a, b, m: float(np.abs(a - b)[m].mean()) if m.any() else 0.0
    dx, dy = side(lum[:, 1:], lum[:, :-1], q[:, 1:] & q[:, :-1]), side(lum[1:], lum[:-1], q[1:] & q[:-1])
    return float(np.clip(2.2 * (dy - dx) / max(dx + dy, 1e-3), -1, 1))


def scales(rng, q: np.ndarray, share: float, most: int, long: float) -> np.ndarray:
    """Fine plates, one tone up or down. They are longer in the direction the drawing runs, and go on over the edges of the face."""
    h, w = q.shape
    out = np.zeros((h, w), np.float32)
    count = int(share * h * w / 3.5)
    ys, xs, size, thin = rng.integers(0, h, count), rng.integers(0, w, count), rng.integers(2, most + 1, count), rng.integers(1, 3, count)
    across, sign = rng.random(count) < 0.5 + 0.5 * long, rng.choice((-1.0, 1.0), count)
    for y, x, a, b, flat, s in zip(ys, xs, size, thin, across, sign):
        b = min(a, b) if abs(long) < 0.5 else 1
        dy, dx = (b, a) if flat else (a, b)
        out[np.ix_(np.arange(y, y + dy) % h, np.arange(x, x + dx) % w)] = s
    return out * q


def straight(frame: np.ndarray, look: Ground) -> np.ndarray:
    """Sources for built things, from draw32.seams: corners stay square, joints become one square wide."""
    h, w = frame.shape[:2]
    pad, mode = draw32.PAD, "edge"
    a, index = frame, np.arange(h * w).reshape(h, w)
    for axis, along in enumerate(look.around):
        mode = "wrap" if along else "edge"
        wide = [(0, 0)] * 2
        wide[axis] = (pad, pad)
        a, index = np.pad(a, wide + [(0, 0)], mode=mode), np.pad(index, wide, mode=mode)
    sy, sx = draw32.seams(a, a[..., 3] > grid32.CLEAR)
    return index[sy, sx][2 * pad:2 * pad + 2 * h, 2 * pad:2 * pad + 2 * w]


def natural(frame: np.ndarray, look: Ground, rng) -> np.ndarray:
    """Sources for natural shapes: first the outlines of the parts, then the patches inside them."""
    inside = wander(frame, look, rng)
    parts = look.part.ravel()
    if look.part.min() == look.part.max():
        return inside
    flat = np.dstack([np.repeat(look.part[..., None] * 60, 3, 2), np.full(look.part.shape, 255)]).astype(np.uint8)
    shape = wander(flat, replace(look, rough=0.06, grow=0, chunk=0.0 if look.hang else 0.10), np.random.default_rng([look.edge, 7]))
    if look.hang:
        shape = blades(shape, parts, np.random.default_rng([look.edge, 8]))
    if not look.free:
        own = up(np.arange(parts.size).reshape(look.part.shape), 2)
        shape = np.where((parts[shape] > 0) == (parts[own] > 0), shape, own)
    return np.where(parts[inside] == parts[shape], inside, shape)


def blades(shape: np.ndarray, parts: np.ndarray, rng) -> np.ndarray:
    """The lower edge of hanging grass: neighbor squares end at different depths."""
    out = shape.copy()
    on = parts[shape] == 2
    deep = np.where(on.any(0), on.shape[0] - on[::-1].argmax(0), 0)  # first free square below the grass
    for x, (y, move) in enumerate(zip(deep, rng.permutation(np.arange(on.shape[1]) % 4))):
        if move == 0 and 2 < y < on.shape[0] - 1:  # one longer
            out[y, x] = shape[y - 1, x]
        elif move == 1 and y > 3 and on[y - 2, x] and y < on.shape[0]:  # one shorter
            out[y - 1, x] = shape[y, x]
    return out


def wander(frame: np.ndarray, look: Ground, rng) -> np.ndarray:
    """Sources for natural shapes. Each square asks its own pixel and the three pixels at its corner; the tone with the most votes wins.
    So stairs get half the step and corners vary, but no pixel of the drawing is lost."""
    h, w = frame.shape[:2]
    index = np.arange(h * w).reshape(h, w)
    solid = frame[..., 3] > CLEAR
    rgb = np.where(solid[..., None], frame[..., :3].astype(np.float32), -400)
    lum = rgb @ LUM
    sign = np.array([-1, 1])
    cand = np.zeros((4, 2 * h, 2 * w), int)
    for a in (0, 1):
        for b in (0, 1):
            dy, dx = int(sign[a]), int(sign[b])
            for k, (y, x) in enumerate(((0, 0), (dy, 0), (0, dx), (dy, dx))):
                q = near(near(index, y, 0, look.around), 0, x, look.around) if (y or x) else index
                cand[k, a::2, b::2] = q
    C, S, P = rgb.reshape(-1, 3)[cand], lum.ravel()[cand], look.part.ravel()[cand]
    pairs = np.concatenate([np.abs(near(rgb, dy, dx, look.around) - rgb).max(-1)[solid & near(solid, dy, dx, look.around)] for dy, dx in ((0, 1), (1, 0))] + [np.zeros(1)])
    wide = float(np.clip(1.1 * np.median(pairs[pairs > 3]), 8, 30)) if (pairs > 3).any() else 8.0  # tones closer than about half of this are one
    weight = np.array([0.42, 0.22, 0.22, 0.14])
    score = np.zeros(cand.shape, np.float32)
    for k in range(4):
        for j in range(4):
            like = np.clip(1.5 - np.abs(C[k] - C[j]).max(-1) / wide, 0, 1) * (P[k] == P[j])
            score[k] += weight[j] * like
    score[0] += 0.04 + look.chunk
    score += look.rough * rng.standard_normal(score.shape)
    if look.grow:
        score += look.grow * np.clip((S - S.mean(0)) / 30, -1, 1)
    best = score.argmax(0)
    # a pixel keeps at least two of its four squares, and three if no neighbor is like it
    keep = score[0] - score.max(0)
    cell = keep.reshape(h, 2, w, 2).transpose(0, 2, 1, 3).reshape(h, w, 4)
    taken = (best != 0).reshape(h, 2, w, 2).transpose(0, 2, 1, 3).reshape(h, w, 4)
    friends = sum((np.abs(near(rgb, dy, dx, look.around) - rgb).max(-1) < 0.6 * wide).astype(int) for dy, dx in SIDES)
    most = np.where(friends == 0, 1, 2)[..., None]
    order = np.argsort(np.argsort(cell, -1), -1)  # 0: the square that belongs to it the least
    taken &= order < most
    taken = taken.reshape(h, w, 2, 2).transpose(0, 2, 1, 3).reshape(2 * h, 2 * w)
    return np.where(taken, np.take_along_axis(cand, best[None], 0)[0], cand[0])
