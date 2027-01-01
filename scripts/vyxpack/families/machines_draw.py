"""Draws faces that are built of parts: the renderer of core.py with two things more.

Zones: the planner (machines.py) says that a frame lies higher than its panel or that an opening is deep, and the tone of the
drawing only decides inside such a zone. Cuts: faces that lie side by side on a model sheet do not touch in the world, so no
wall, shadow or height passes between them.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import cg, spsolve

from scripts.pixlli import grid32
from scripts.pixlli import pixlli_items as items
from scripts.vyxpack import core
from scripts.vyxpack.core import CLEAR, LUM, SIDES, SSS, SURFACE, Mat, contact, roll, up, value


ROUGH = {"stone", "soil", "sand", "bark", "flesh", "leaf", "plant", "fire", "fluid", "ice", "snow", "slime", "crystal", "bone"}  # natural shapes, not built ones


@dataclass
class Part(Mat):
    turn: bool = False  # the grain runs from top to bottom


@dataclass
class Plan:
    """How one frame is built. All arrays have one value per square of the drawing."""
    part: np.ndarray  # number of the material, 0: empty
    mats: dict[int, Mat]
    zone: np.ndarray  # squares of one zone lie together; between two zones the levels decide
    level: np.ndarray  # height of the zone in texels
    right: np.ndarray  # True: the square to the right belongs to another face
    down: np.ndarray  # the same for the square below
    middle: tuple[np.ndarray, np.ndarray]  # middle (y, x) of the face each square lies on
    wrap: bool = False  # the face repeats
    edge: float = 0.0  # height of the bevel where a face ends
    glow: np.ndarray | None = None  # light, 0 to 254
    parallax: bool = True
    flat: bool = False  # an overlay or a mask: color only
    fine: bool = True  # the 32 grid may add small plates
    tone: np.ndarray | None = None  # brightness that decides the heights, when the drawing has extra marks on it


def heights(lum: np.ndarray, p: Plan) -> np.ndarray:
    """Height of every square in texels. Inside a zone a lighter tone lies higher, between zones their levels count."""
    h, w = lum.shape
    n = max(int(p.part.max()), max(p.mats)) + 1
    tol_, small_, more_ = (np.zeros(n, np.float32) for _ in range(3))
    for i, m in p.mats.items():
        tol_[i] = value(m, 0) if m.tol is None else m.tol
        small_[i] = value(m, 1) if m.step is None else m.step
        more_[i] = value(m, 2) if m.more is None else m.more
    a = np.arange(h * w).reshape(h, w)
    ij = []
    for dy, dx, cut in ((0, 1, p.right), (1, 0, p.down)):
        b = np.roll(a, (-dy, -dx), (0, 1))
        keep = (p.part > 0) & (p.part.ravel()[b] > 0) & ~cut
        if not p.wrap:
            keep[h - 1 if dy else slice(None), w - 1 if dx else slice(None)] = False
        ij.append(np.stack([a[keep], b[keep]], 1))
    i, j = np.concatenate(ij).T
    if not len(i):
        return np.zeros((h, w), np.float32)
    L, P, Z, V = lum.ravel(), p.part.ravel(), p.zone.ravel(), p.level.ravel()
    d = L[i] - L[j]
    tol, small, more = (np.maximum(t[P[i]], t[P[j]]) for t in (tol_, small_, more_))
    same = Z[i] == Z[j]
    one = same & (np.abs(d) <= tol) & (P[i] == P[j])
    _, plate = connected_components(coo_matrix((np.ones(one.sum()), (i[one], j[one])), shape=(h * w, h * w)), directed=False)
    want = np.where(same, core.step(d, tol, small, more), V[i] - V[j])[~one]
    # a border between two zones is a sure thing, a change of tone is a guess
    sure = np.where(same, 1.0, 6.0)[~one]
    pi, pj = plate[i[~one]], plate[j[~one]]
    n = plate.max() + 1
    k = np.arange(n)
    m = coo_matrix((np.concatenate([sure, sure, -sure, -sure, np.full(n, 0.03)]), (np.concatenate([pi, pj, pi, pj, k]), np.concatenate([pi, pj, pj, pi, k]))), shape=(n, n)).tocsr()
    v = np.bincount(pi, want * sure, n) - np.bincount(pj, want * sure, n)
    if n > 6000:
        out = cg(m, v, rtol=1e-3, maxiter=400)[0]
    else:
        out = spsolve(m.tocsc(), v)
    return np.asarray(out)[plate].reshape(h, w).astype(np.float32)


def grain(rng, m: Mat, mask: np.ndarray, scale: float):
    """(brightness, relief, gloss) of a material's surface."""
    n = max(mask.shape)
    q = np.zeros((n, n), bool)
    q[:mask.shape[0], :mask.shape[1]] = mask
    turn = getattr(m, "turn", False)
    role = "body"
    out = items.surface(rng, SURFACE.get(m.kind, m.kind), m.f0 if m.kind == "metal" else None, role, q.T if turn else q, scale)
    return [(np.asarray(a, np.float32).T if turn else np.asarray(a, np.float32))[:mask.shape[0], :mask.shape[1]] for a in out]


def render(art: np.ndarray, p: Plan, c: int, seed: int, grid: int = 16):
    """(color, normal, material) maps. art: the drawing (RGBA, h x w squares); c: texels across one square."""
    h, w = art.shape[:2]
    H, W = h * c, w * c
    solid = art[..., 3] > CLEAR
    rgb = art[..., :3].astype(np.float32)
    big = up(solid, c)
    out_color = np.dstack([up(art[..., :3], c), up(art[..., 3], c)]).astype(np.uint8)
    out_color[~big] = 0
    if p.flat or not solid.any():
        normal = np.zeros((H, W, 4), np.uint8) + np.array([128, 128, 255, 255], np.uint8)
        spec = np.zeros((H, W, 4), np.uint8) + np.array([70, 10, 0, 255], np.uint8)
        if p.glow is not None:
            g = up(p.glow, c)
            spec[..., 3] = np.where(g >= 2, np.minimum(g, 254), 255)
        spec[~big] = (0, 0, 0, 255)
        return out_color, normal, spec
    lum = np.where(solid, rgb @ LUM, 0)
    wrap = p.wrap
    lie = heights(lum if p.tone is None else p.tone, p)
    P, LIE, TONE = up(p.part, c), up(lie, c), up(lum, c)
    color = up(rgb, c)

    # ---- walls: one step between two squares, and shade under what stands higher
    gx, gy, rim, light, deep, dim = (np.zeros((H, W), np.float32) for _ in range(6))
    ys, xs = np.arange(H) % c, np.arange(W) % c
    cuts = {(0, 1): p.right, (1, 0): p.down, (0, -1): roll(p.right, 0, -1, wrap, True), (-1, 0): roll(p.down, -1, 0, wrap, True)}
    reach = max(1, round(5 / c))
    for dy, dx in SIDES:
        t = (xs if dx < 0 else c - 1 - xs)[None, :] if dx else (ys if dy < 0 else c - 1 - ys)[:, None]
        first = np.broadcast_to(t == 0, (H, W))
        there = roll(solid, dy, dx, wrap, False) & ~cuts[dy, dx]
        ends = ~there & solid & (cuts[dy, dx] | ~roll(np.ones_like(solid), dy, dx, wrap, False) | roll(solid, dy, dx, wrap, False))  # the face ends here, or the picture
        drop = np.where(there, lie - roll(lie, dy, dx, wrap), np.where(ends, p.edge, 0.5)) * solid
        drop = np.clip(drop, -2.6, 2.6)
        DROP = up(drop, c) * first
        g = (0.75 if c == 2 else 0.5) * np.maximum(DROP, 0) if c <= 2 else 0.5 * DROP
        gx, gy = gx - dx * g, gy - dy * g
        rim = np.maximum(rim, np.abs(DROP) * np.where(DROP > 0, 0.6, 1.0))
        light += np.where(DROP > 0, 3.0, -6.0) * np.clip(np.abs(DROP) / 0.9, 0, 1) * (1 if c > 1 else 0.4)
        # shade: squares up to 5 texels away that stand higher
        seen, shade = there.copy(), np.zeros((H, W), np.float32)
        for k in range(1, reach + 1):
            rise = np.where(seen, np.clip(roll(lie, dy * k, dx * k, wrap) - lie, 0, 2.2), 0) * solid
            shade = np.maximum(shade, up(rise, c) * np.exp(-(t + (k - 1) * c) / 2.2))
            seen = seen & roll(there, dy * k, dx * k, wrap, False)
        deep += shade * 0.55
        dim += shade * (0.20 if (dy, dx) == (-1, 0) else 0.14 if (dy, dx) == (0, -1) else 0.07)

    # ---- surface, one material after the other
    add, bump, gloss = (np.zeros((H, W), np.float32) for _ in range(3))
    spec = np.zeros((H, W, 4), np.float32)
    spec[..., 3] = 255
    scale = 0.5 * min(max(c * grid / 16 / 4, 0.5), 2)
    for i, m in p.mats.items():
        q = P == i
        if not q.any():
            continue
        g = value(m, 5) * m.grain
        if g > 0:
            a, b, s = grain(np.random.default_rng([seed, 5, i]), m, q, scale)
            add[q], bump[q], gloss[q] = (a * g)[q], (b * g)[q], (s * g)[q]
        lo, hi = m.gloss or value(m, 4)
        lit = np.clip((TONE[q] - 40) / 170, 0, 1)
        spec[q, 0] = lo + (hi - lo) * lit
        spec[q, 1] = (m.f0 or 230) if m.kind == "metal" else 10
        spec[q, 2] = 0 if m.kind == "metal" else (m.sss or SSS.get(m.kind, 0))
    by, bx = np.gradient(ndimage.gaussian_filter(bump, 0.4, mode="wrap" if wrap else "nearest"))
    gx, gy = gx + 0.30 * bx, gy + 0.30 * by

    # ---- color: the drawing keeps its mean color
    level = np.maximum(color @ LUM, 12)
    shade = (add * np.clip(0.55 + level / 300, 0.3, 1.2) + light * np.clip(0.4 + level / 220, 0.3, 1.3)) / level
    glow = None if p.glow is None else up(p.glow, c)
    if glow is not None:  # light is not shaded
        dim = np.where(glow >= 2, 0.25 * dim, dim)
        shade = np.where(glow >= 2, 0.5 * shade, shade)
    color = color * (1 + np.clip(shade, -0.5, 0.6) - np.minimum(dim, 0.5))[..., None]
    now = color[big].mean(0)
    color = color * np.clip((rgb[solid].mean(0) + 1) / (now + 1), 0.9, 1.15)
    out_color[big, :3] = np.clip(np.rint(color), 0, 255)[big]

    nz = 1 / np.sqrt(1 + gx * gx + gy * gy)
    alpha = np.full((H, W), 255, np.float32)
    if p.parallax and solid.all():  # 1 texel is 1/64 of a block, and the full range is 1/4 of a block in most shaders
        alpha = 255 - np.clip((np.percentile(lie, 99) - LIE) * 11, 0, 70)
    normal = np.dstack([127.5 - 127.5 * gx * nz, 127.5 - 127.5 * gy * nz, 255 * contact(LIE, c, lambda a, s: ndimage.gaussian_filter(a, s, mode="wrap" if wrap else "nearest")), alpha])
    normal = np.clip(np.rint(normal), 0, 255).astype(np.uint8)
    normal[~big] = (128, 128, 255, 255)
    spec[..., 0] = np.clip((spec[..., 0] + gloss) * (1 - 0.12 * np.minimum(rim, 1)), 4, 254)
    if glow is not None:
        spec[..., 3] = np.where(glow >= 2, np.minimum(glow, 254), 255)
    spec[~big] = (0, 0, 0, 255)
    return out_color, normal, np.clip(np.rint(spec), 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ the 32 grid

def redraw(art: np.ndarray, p: Plan, rng) -> tuple[np.ndarray, Plan]:
    """The same drawing with twice as many squares: seams of one square, stairs of half the step, a chamfer on light edges."""
    h, w = art.shape[:2]
    solid = art[..., 3] > CLEAR
    rgb = art[..., :3].astype(np.float32)
    lum = np.where(solid, rgb @ LUM, -999).astype(np.float32)
    at = lambda a, dy, dx, fill: roll(a, dy, dx, p.wrap, fill)
    sy, sx = (a.repeat(2, 0).repeat(2, 1) for a in np.mgrid[0:h, 0:w])
    open_ = {(0, 1): ~p.right, (1, 0): ~p.down, (0, -1): ~at(p.right, 0, -1, True), (-1, 0): ~at(p.down, -1, 0, True)}
    joined = {d: open_[d] & solid & at(solid, *d, False) for d in open_}  # the neighbor is on the same face
    if not p.flat:
        found, inside = {}, np.ones((h, w), bool)
        inside[0] = inside[-1] = inside[:, 0] = inside[:, -1] = False  # what runs along the border must still fit the next block
        bright = np.where(solid, rgb.max(-1), -999)
        deep, hard = {}, {}
        for sign in (1, -1):  # dark seams, light edges
            q = sign * lum
            depth = deep[sign] = {}
            for name, a, b in (("h", (-1, 0), (1, 0)), ("v", (0, -1), (0, 1))):
                ok = joined[a] & joined[b] & inside
                one, two = sign * at(lum, *a, 0), sign * at(lum, *b, 0)
                depth[name] = np.where(ok, np.minimum(one, two) - q, -99)
                # a line of another color that is about as bright is painted on, no seam
                painted = np.minimum(sign * at(bright, *a, 0), sign * at(bright, *b, 0)) - sign * bright < 0.35 * depth[name]
                depth[name] = np.where(painted & (depth[name] > 24), 0, depth[name])
                if sign == 1:
                    hard[name] = joined[a] & joined[b] & (np.maximum(one, two) - q > 150)
                # between a light and a dark patch it is no seam but the shade at the foot of the light one
                depth[name] = np.where((np.abs(one - two) > 40) & (np.abs(one - two) > 1.6 * depth[name]), np.minimum(depth[name], 0), depth[name])
        depth = deep[1]
        for name, dy, dx in (("h", 0, 1), ("v", 1, 0)):
            strong = depth[name] > 7
            # the run of squares along the line, as long as its tone stays about the same: all of it gets thin, or nothing
            weak = depth[name] > -4
            go = weak & at(weak, dy, dx, False) & joined[dy, dx] & (np.abs(at(lum, dy, dx, 0) - lum) < np.maximum(24, 0.35 * depth[name]))
            # lines as wide as the gaps between them are a pattern (bars, threads, checks): they keep their width
            rival = np.maximum(at(deep[-1][name], dx, dy, -99), at(deep[-1][name], -dx, -dy, -99))
            pattern = strong & (rival > 0.6 * depth[name])
            found[name] = long_runs(weak, go, strong, name) & ~long_runs(weak, go, pattern, name)
            # a ring of very high contrast is a part of the drawing and keeps its weight
            found[name] &= ~touched(weak, hard[name], go, name)
        near = lambda a, k: at(a, *((0, 1) if k == "h" else (1, 0)), False) | at(a, *((0, -1) if k == "h" else (-1, 0)), False)
        meet = {k: found[k] | (depth[k] > -4) & near(found[k], k) for k in "hv"}  # with the corners and crossings
        for name, dy, dx in (("h", 0, 1), ("v", 1, 0)):
            # a line that fades into a patch of its own tone would be cut to pieces: it stays whole
            line, other = found[name], meet["v" if name == "h" else "h"]
            loose = np.zeros_like(line)
            # a light line that ends where the dark one ends (the lit and the dark edges of a button): both keep their width
            turn = deep[-1]["v" if name == "h" else "h"]
            turn = (turn > 20) & (np.minimum(at(turn, dx, dy, 0), at(turn, -dx, -dy, 0)) < 20)
            for d in ((dy, dx), (-dy, -dx)):
                loose |= line & joined[d] & ~at(line, *d, False) & (np.abs(at(lum, *d, 0) - lum) < 14) & ~at(other, *d, False)
                loose |= line & joined[d] & ~at(line, *d, False) & at(turn, *d, False)
                for k in (2, 3):  # the line goes on behind a strip that crosses it, but is too short there to get thin
                    on = (d[0] * k, d[1] * k)
                    loose |= line & ~at(line, *d, False) & at((depth[name] > 7) & ~line & inside, *on, False) & (np.abs(at(lum, *on, 0) - lum) < 24)
            found[name] = line & ~touched(line, loose, line & joined[dy, dx], name)
        meet = {k: found[k] | (depth[k] > -4) & near(found[k], k) for k in "hv"}
        whole = {}
        for name, other, a, b in (("h", "v", (0, -1), (0, 1)), ("v", "h", (-1, 0), (1, 0))):  # a short seam between two long ones
            strong = (depth[name] > 7) & ~found[name] & ~hard[name]
            ends = [at(meet[other], *d, False) for d in (a, b)]
            two = [at(strong & e, *d, False) & strong for d, e in ((a, ends[0]), (b, ends[1]))]
            whole[name] = strong & (ends[0] & ends[1] | ends[0] & two[1] | ends[1] & two[0])
        for name in whole:
            found[name] = found[name] | whole[name]
        for name, other in (("h", "v"), ("v", "h")):  # corners and crossings belong to both lines
            corner = (depth[name] > -4) & (depth[other] > -4) & near(found[name], name) & near(found[other], other)
            found[name + "+"] = found[name] | corner
        my, mx = p.middle
        yy, xx = np.mgrid[0:h, 0:w]
        for name, source, before in (("h", sy, yy + 0.5 < my), ("v", sx, xx + 0.5 < mx)):
            line = found[name + "+"]
            out = np.zeros((2 * h, 2 * w), bool)
            out[(slice(0, None, 2), slice(None)) if name == "h" else (slice(None), slice(0, None, 2))] = True
            # the outer half of the line goes to the neighbor outside
            source += np.where(up(line & before, 2) & out, -1, 0) + np.where(up(line & ~before, 2) & ~out, 1, 0)
    sy, sx = sy % h, sx % w
    oy, ox = (a.repeat(2, 0).repeat(2, 1) for a in np.mgrid[0:h, 0:w])
    if not p.flat:
        thin = {k: found[k + "+"] for k in "hv"}
        natural = np.isin(p.part, [i for i, m in p.mats.items() if m.kind in ROUGH - {"stone"}])
        if natural.any():
            stairs(rgb, solid, {d: q & natural & (at(p.zone, *d, -1) == p.zone) for d, q in joined.items()}, at, sy, sx)
        slants(rgb, faces_of(p, solid), joined, solid & ~natural & ~thin["h"] & ~thin["v"], p.wrap, at, sy, sx)
        sy, sx = sy % h, sx % w
    bad = ~solid[sy, sx]
    sy[bad], sx[bad] = oy[bad], ox[bad]
    big = up(solid, 2)
    full = all((np.flatnonzero(q) % 16 == 15).all() for q in (p.right.any(0), p.down.any(1)))  # every face is a whole block wide
    if full and not solid.all():  # the outline of a cut-out shape; on other sheets it must fit the boxes of the model
        mask = np.repeat(solid[..., None] * 255.0, 3, 2).astype(np.float32)
        yes = np.ones((h, w), bool)
        near = {d: q & roll(yes, *d, p.wrap, False) for d, q in open_.items()}
        ay, ax = oy.copy(), ox.copy()
        slants(mask, faces_of(p, solid), near, yes, p.wrap, at, ay, ax)
        ay, ax = ay % h, ax % w
        more = solid[ay, ax] & ~big
        sy[more], sx[more] = ay[more], ax[more]
        big = solid[ay, ax]
    color = rgb[sy, sx]
    if not p.flat:
        quiet = solid & ~natural & (True if p.glow is None else p.glow < 2)
        shape = lips(lum, rgb, joined, at, thin, p.middle, quiet)
        shape = np.where(shape == 0, points(lum, rgb, joined, at, quiet), shape) * ((sy == oy) & (sx == ox))
        own = np.maximum(lum[sy, sx], 1)
        much = np.clip(np.maximum(0.11 * own, 7), 0, 17)
        color = color * (1 + np.where(shape > 0, 0.8, 1.15) * shape * much / np.maximum(own, 12))[..., None]
    part = np.where(big, p.part[sy, sx], 0)
    if not p.flat:
        halfway(color, lum[sy, sx], big, part, p.zone[sy, sx], p.glow is not None and p.glow[sy, sx] >= 2, sy * w + sx)
    tone = np.where(big, color @ LUM, 0)
    if not p.flat:
        trim(color, tone, big, part, p.level[sy, sx], p.glow is not None and p.glow[sy, sx] >= 2, sy * w + sx, up(p.right, 2), up(p.down, 2))
    if p.fine and not p.flat:
        quiet = np.ones((2 * h, 2 * w), bool)
        if p.glow is not None:
            quiet = p.glow[sy, sx] < 2
        for i, m in p.mats.items():
            q = big & (part == i) & quiet
            much = value(m, 3) if m.jitter is None else m.jitter
            if much and q.sum() > 15:
                much = much * float(np.clip(95 / max(np.median(tone[q]), 1), 1, 1.8))
                marks = streaks(rng, q, getattr(m, "turn", False)) if m.kind == "wood" else grid32.plates(rng, q, 0.30, 3)
                color[q] *= (1 + 0.9 * much * marks + 0.5 * much * rng.choice((-1, 0, 1), q.shape))[q][:, None]
    out = np.dstack([np.clip(np.rint(color), 0, 255), np.where(big, np.where(up(solid, 2), art[oy, ox, 3], art[sy, sx, 3]), 0)]).astype(np.uint8)
    out[~big] = 0
    right, down = np.zeros((2 * h, 2 * w), bool), np.zeros((2 * h, 2 * w), bool)
    right[:, 1::2], down[1::2] = p.right.repeat(2, 0), p.down.repeat(2, 1)
    pick = lambda a: None if a is None else a[sy, sx]
    return out, replace(p, part=part, zone=pick(p.zone), level=pick(p.level), glow=pick(p.glow),
                        right=right, down=down, tone=tone, middle=(up(p.middle[0], 2) * 2, up(p.middle[1], 2) * 2))


def halfway(color, lum, big, part, zone, lit, source) -> None:
    """Soft shading gets finer: where a patch is a little darker than the one above or to the left, its first row lies in between (changes color)."""
    old = color.copy()
    at = lambda a, dy, dx, fill=0: items._shift(a, dy, dx, fill)
    for dy, dx in ((-1, 0), (0, -1)):
        d = at(lum, dy, dx) - lum
        q = big & at(big, dy, dx) & (part == at(part, dy, dx)) & (zone == at(zone, dy, dx, -1)) & (source != at(source, dy, dx, -1)) & (d > 7) & (d < 48) & ~np.asarray(lit)
        # only between two patches that are at least two old pixels wide
        for k in (1, 2, 3):
            q &= np.abs(at(lum, -dy * k, -dx * k, -99) - lum) < 7
        for k in (2, 3, 4):
            q &= np.abs(at(lum, dy * k, dx * k, -99) - at(lum, dy, dx, -999)) < 7
        color[q] = 0.5 * old[q] + 0.5 * at(old, dy, dx)[q]


def trim(color, lum, big, part, level, lit, source, right, down) -> None:
    """The edge of a plate that stands higher: one row of squares catches the light above and on the left, one is darker below and on the right (changes color)."""
    at = lambda a, dy, dx, fill=0: items._shift(a, dy, dx, fill)
    factor = np.ones(big.shape, np.float32)
    for dy, dx, k, cut in ((-1, 0, 1.10, at(down, -1, 0, True)), (0, -1, 1.08, at(right, 0, -1, True)), (1, 0, 0.87, down), (0, 1, 0.90, right)):
        edge = big & at(big, dy, dx, False) & (source != at(source, dy, dx, -1)) & ~cut & ~np.asarray(lit)
        up_ = level - at(level, dy, dx)
        high = edge & ((up_ > 0.3) | (np.abs(up_) <= 0.3) & (lum - at(lum, dy, dx) > 20))
        for n in (1, 2):  # only on a plate of some width
            high &= (np.abs(at(lum, -dy * n, -dx * n, -99) - lum) < 13) & (at(part, -dy * n, -dx * n) == part)
        factor = np.where(high, factor * k, factor)
    color *= factor[..., None]


def streaks(rng, m: np.ndarray, turn: bool) -> np.ndarray:
    """Marks of one square across and three to seven along the wood (-1, 0, 1)."""
    if turn:
        return streaks(rng, m.T, False).T
    out = np.zeros(m.shape, np.float32)
    spots = np.argwhere(m)
    for _ in range(len(spots) // 14):
        y, x = spots[rng.integers(len(spots))]
        out[y, x:x + rng.integers(3, 8)] = rng.choice((-1.0, 1.0))
    return out * m


def faces_of(p: Plan, solid: np.ndarray) -> np.ndarray:
    """A number for each face on the sheet."""
    h, w = solid.shape
    a = np.arange(h * w).reshape(h, w)
    i = np.concatenate([a[:, :-1][~p.right[:, :-1]], a[:-1][~p.down[:-1]]])
    j = np.concatenate([a[:, 1:][~p.right[:, :-1]], a[1:][~p.down[:-1]]])
    return connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(h * w, h * w)), directed=False)[1].reshape(h, w)


def long_runs(line: np.ndarray, go: np.ndarray, sure: np.ndarray, name: str) -> np.ndarray:
    """The runs of at least three squares of which nearly all are surely part of a line. go: the run goes on to the next square."""
    if name == "v":
        return long_runs(line.T, go.T, sure.T, "h").T
    start = line & ~np.pad(go, ((0, 0), (1, 0)))[:, :-1]
    run = np.cumsum(start.ravel()).reshape(line.shape) * line
    good = np.bincount(run.ravel(), sure.ravel())
    good[(good < 3) | (good < 0.8 * np.bincount(run.ravel()))] = 0
    good[0] = 0
    return good[run] > 0


def touched(line: np.ndarray, mark: np.ndarray, go: np.ndarray, name: str) -> np.ndarray:
    """All squares of the runs that hold a mark."""
    if name == "v":
        return touched(line.T, mark.T, go.T, "h").T
    start = line & ~np.pad(go, ((0, 0), (1, 0)))[:, :-1]
    run = np.cumsum(start.ravel()).reshape(line.shape) * line
    bad = np.bincount(run.ravel(), mark.ravel()) > 0
    bad[0] = False
    return bad[run]


def stairs(rgb, solid, joined, at, sy, sx, least: float = 14, near: float = 14) -> None:
    """Loose version for natural things: every slanted edge gets steps of half the size (changes sy and sx)."""
    like = lambda a, b: np.abs(a - b).max(-1) <= near
    beside = sum((joined[d] & like(at(rgb, *d, -999), rgb)).astype(int) for d in joined)
    for dy in (-1, 1):
        for dx in (-1, 1):
            v, s, o = at(rgb, dy, 0, -999), at(rgb, 0, dx, -999), at(rgb, dy, dx, -999)
            a, b = at(rgb, dy, -dx, -999), at(rgb, -dy, dx, -999)
            q = solid & (beside > 0) & joined[dy, 0] & joined[0, dx] & joined[-dy, 0] & joined[0, -dx]
            q &= like(v, s) & (np.abs(v - rgb).max(-1) > least) & like(o, v) & (like(a, rgb) | like(b, rgb))
            y, x = np.nonzero(q)
            sy[2 * y + (dy > 0), 2 * x + (dx > 0)] = y + dy


def slants(rgb, face, joined, ok, wrap: bool, at, sy, sx) -> None:
    """Arcs, diagonals and diamonds of a built thing get steps of half the size (changes sy and sx).
    The outline is followed from each corner: where it goes on as a staircase with steps of one old pixel the corner is cut, the corner of a box stays."""
    h, w = ok.shape
    far = lambda a, b: np.abs(a - b).max(-1)
    move = lambda i, n: i % n if wrap else np.clip(i, 0, n - 1)
    R = np.arange(-5, 6)
    # checks and dither have no outline: where nearly every square differs from the next, all stays
    edges = sum((joined[d] & (far(at(rgb, *d, 0), rgb) > 14)).astype(np.float32) for d in ((0, 1), (1, 0))) / 2
    mode = "wrap" if wrap else "nearest"
    ok = ok & (ndimage.maximum_filter(ndimage.uniform_filter(edges, 5, mode=mode), 5, mode=mode) < 0.93)

    def outline(y, x, dy, dx, mine, out):
        """Follows the border between two tones both ways from a corner that points to (dy, dx)."""
        yy, xx = y[:, None, None] - R[None, :, None] * dy, x[:, None, None] - R[None, None, :] * dx  # the outside is above and to the left now
        there = (face[move(yy, h), move(xx, w)] == face[y, x][:, None, None]) & (wrap | (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w))
        near = rgb[move(yy, h), move(xx, w)]
        one, two = far(near, mine[:, None, None]), far(near, out[:, None, None])
        m = there & (one < two)
        m[:, 5, 5] = True
        (sh, lh, mh), (sv, lv, mv) = goes_on(m), goes_on(m.transpose(0, 2, 1))
        large = np.ones(len(y), bool)  # eyes and buttons have no slants
        for a, top in ((there & (one < 0.5 * two), 5), (there & (two < 0.5 * one), 4)):
            patch = np.zeros_like(a)
            patch[:, top, 5] = True
            for _ in range(5):
                patch = patch | ndimage.maximum_filter(patch, (1, 3, 3)) & a
            large &= patch.sum((1, 2)) >= 6
        # one step between two longer straight edges is a notch in a panel
        return (sh & large & (sv | (mh <= 2)), lh), (sv & large & (sh | (mv <= 2)), lv)

    for dy in (-1, 1):
        for dx in (-1, 1):
            v, s, r, b = (at(rgb, *d, 0) for d in ((dy, 0), (0, dx), (0, -dx), (-dy, 0)))
            # a square of a middle tone that only softens a step is divided between both sides
            soft = ok & joined[dy, 0] & joined[0, dx] & joined[0, -dx] & joined[-dy, 0]
            apart = np.minimum(far(v, r), far(s, b))
            soft &= (apart > 40) & (np.maximum(far(v, s), far(r, b)) < 0.45 * apart) & (np.maximum(far(rgb, v), far(rgb, r)) < 0.88 * apart)
            # a band of middle tone that runs along the slant, three squares or more, is a part of the drawing
            band = {k: far(at(rgb, k * dy, -k * dx, 0), rgb) <= 0.2 * apart for k in (-2, -1, 1, 2)}
            soft &= ~(band[1] & band[-1] | band[1] & band[2] | band[-1] & band[-2])
            share = far(rgb, v) / np.maximum(apart, 1)
            y, x = np.nonzero(soft & (share > 0.25) & (share < 0.8))
            one, two = 0.5 * (r + b)[y, x], 0.5 * (v + s)[y, x]
            (k, _), (e, _) = outline(y, x, dy, dx, one, two)
            (m, _), (n, _) = outline(y, x, -dy, -dx, two, one)
            soft[y, x] = k | e | m | n
            y, x = np.nonzero(soft & (share >= 0.5) & (share < 0.8))  # it is closer to the tone below and beside
            a, e = 2 * y + (dy > 0), 2 * x + (dx > 0)
            for i, j, m, n in ((a, e, y + dy, x), (a - dy, e, y, x - dx), (a, e - dx, y, x - dx), (a - dy, e - dx, y, x - dx)):
                sy[i, j], sx[i, j] = m, n
            ok = ok & ~(soft & (share > 0.25) & (share < 0.8))
            gap = np.minimum(far(rgb, v), far(rgb, s))
            q = ok & at(ok, dy, 0, False) & joined[dy, 0] & joined[0, dx] & (gap > 16) & (far(v, s) < 0.55 * gap)
            q &= ~(joined[0, -dx] & (far(r, v) < far(r, rgb))) & ~(joined[-dy, 0] & (far(b, s) < far(b, rgb)))
            y, x = np.nonzero(q)
            if not len(y):
                continue
            out = 0.5 * (v + s)[y, x]
            (sh, lh), (sv, lv) = outline(y, x, dy, dx, rgb[y, x], out)
            light = rgb[y, x] @ LUM > out @ LUM
            k = sh | sv
            a, e = 2 * y + (dy > 0), 2 * x + (dx > 0)
            sy[a[k], e[k]], sx[a[k], e[k]] = y[k] + dy, x[k]
            # a flat slant: the cut is two squares long, so that the steps come out even
            k = sh & ((lh == 4) | (lh == 3) & light)
            sy[a[k], e[k] - dx], sx[a[k], e[k] - dx] = y[k] + dy, x[k]
            k = sv & ((lv == 4) | (lv == 3) & light)
            sy[a[k] - dy, e[k]], sx[a[k] - dy, e[k]] = y[k], x[k] + dx


def goes_on(m: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(whether, length of the first step, of the longer of two steps): follows the upper edge to the right from the middle of each window m: along, up, and along again."""
    n = np.arange(len(m))
    on, length = np.ones(len(m), bool), np.ones(len(m), int)
    for k in range(1, 5):
        on &= m[:, 5, 5 + k] & ~m[:, 4, 5 + k]
        length += on
    x = 5 + np.minimum(length, 5)
    up_ = (length <= 4) & m[n, 5, x] & m[n, 4, x]
    on, rise = up_.copy(), up_.astype(int)
    for k in range(2, 6):
        on &= m[n, 5 - k, x] & ~m[n, 5 - k, x - 1]
        rise += on
    top = 5 - np.minimum(rise + 1, 5)
    return up_ & (rise <= 4) & ~m[n, top, x] & (np.minimum(length, rise) == 1), length, np.maximum(length, rise)


def lips(lum, rgb, joined, at, thin, middle, quiet) -> np.ndarray:
    """Frames, bars, rings and threads of one old pixel get a profile: the outer square lighter, the inner one darker; what lies deep the other way around.
    Returns the change of brightness of each new square (-1 to 1)."""
    h, w = lum.shape
    yy, xx = np.mgrid[0:h, 0:w]
    far = lambda d: np.where(joined[d], np.maximum(np.abs(at(rgb, *d, 0) - rgb).max(-1) * 0.7, np.abs(at(lum, *d, 0) - lum)), 99)
    gaps = {d: far(d) for d in joined}
    line, sunk, pos = {}, {}, {}
    for name, a, b, dy, dx in (("h", (-1, 0), (1, 0), 0, 1), ("v", (0, -1), (0, 1), 1, 0)):
        clear = np.minimum(gaps[a], gaps[b]) > np.maximum(10, 0.14 * lum)
        alone = ~joined[a] & ~joined[b]
        go = clear & at(clear, dy, dx, False) & joined[dy, dx] & (gaps[dy, dx] < 26)
        line[name] = long_runs(clear & ~alone, go, clear, name) & ~thin[name] & quiet
        sides = [np.where(joined[d], at(lum, *d, 0), np.nan) for d in (a, b)]
        sunk[name] = lum < np.nanmin(np.stack([*sides, np.full_like(lum, 999)]), 0) - 10
        pos[name] = (yy + 0.5 < middle[0]) if name == "h" else (xx + 0.5 < middle[1])
    for name, d in (("h", (1, 0)), ("v", (0, 1))):  # between threads and bars the gaps stay plain
        stands = line[name] & ~sunk[name]
        line[name] &= ~(sunk[name] & (at(stands, *d, False) | at(stands, -d[0], -d[1], False)))
    out = np.zeros((2 * h, 2 * w), np.float32)
    beside = lambda a, d: at(a, *d, False) & joined[d] & (gaps[d] < 26)
    ends = {"h": beside(line["h"], (0, 1)) | beside(line["h"], (0, -1)), "v": beside(line["v"], (1, 0)) | beside(line["v"], (-1, 0))}
    corner = quiet & ends["h"] & ends["v"] & ~line["h"] & ~line["v"] & ~thin["h"] & ~thin["v"]
    inner = {}
    first = {"h": np.arange(2 * h)[:, None] % 2 == 0, "v": np.arange(2 * w)[None] % 2 == 0}
    for name in "hv":
        inner[name] = first[name] ^ up(pos[name], 2)
    for name in "hv":
        q = up(line[name] & ~(line["v" if name == "h" else "h"]), 2)
        out = np.where(q, np.where(inner[name], -1, 1) * np.where(up(sunk[name], 2), -1, 1), out)
    q = up(corner | line["h"] & line["v"], 2)
    low = up(sunk["h"] | sunk["v"], 2)
    return np.where(q, np.where(inner["h"] & inner["v"], -1, 1) * np.where(low, -1, 1), out).astype(np.float32)


def points(lum, rgb, joined, at, quiet) -> np.ndarray:
    """Screws, rivets, eyes and hinges of one or two old pixels: a lit and a shaded corner on what stands up, a shadow at the top of what is a hole."""
    h, w = lum.shape
    same = {d: joined[d] & (np.abs(at(rgb, *d, -999) - rgb).max(-1) < 16) for d in joined}
    count = sum(q.astype(int) for q in same.values())
    other = sum(np.where(joined[d] & ~same[d], at(lum, *d, 0), 0) for d in joined) / np.maximum(sum((joined[d] & ~same[d]).astype(int) for d in joined), 1)
    clear = quiet & (np.abs(lum - other) > 14) & (sum(joined[d].astype(int) for d in joined) >= 3)
    one = clear & (count == 0)
    two = clear & (count == 1)
    two &= sum((same[d] & at(two, *d, False)).astype(int) for d in joined) > 0
    flat = two & (same[0, 1] | same[0, -1])
    yy, xx = np.mgrid[0:2 * h, 0:2 * w] % 2
    left, right = up(same[0, -1], 2), up(same[0, 1], 2)  # the partner of a pair
    above, below = up(same[-1, 0], 2), up(same[1, 0], 2)
    stands = up(lum > other, 2)
    lit = np.where(up(flat, 2), yy == 0, np.where(up(two, 2), xx == 0, (yy == 0) & (xx == 0)))
    shaded = np.where(up(flat, 2), (yy == 1) & ~((xx == 0) & ~left), np.where(up(two, 2), (xx == 1) & ~((yy == 0) & ~above), (yy == 1) & (xx == 1)))
    high = np.where(lit, 1.0, np.where(shaded, -1.2, 0))
    hole = np.where((yy == 0) & ~above, -1.2, np.where((yy == 1) & ~below & ((xx == 1) | right | left), 0.9, 0))
    share = (one | two).sum() / max(quiet.sum(), 1)
    return np.where(up(one | two, 2), np.where(stands, high, hole), 0) * (1.0 if share < 0.15 else 0.5)
