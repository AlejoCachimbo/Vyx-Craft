"""Draws one frame of a plant, fluid or flame: the 32 grid, the edge of every leaf, and leaves that lie at a slant."""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from scipy import ndimage

from scripts.pixlli import grid32
from scripts.vyxpack import core, draw32

PAD = 2
SLANT = {"leaf": 0.17, "plant": 0.10}  # how far leaves lean to one side
RIM = {"leaf": 0.13, "plant": 0.11, "coral": 0.09, "mushroom": 0.06, "sculk": 0.08, "gourd": 0.06, "slime": 0.05, "flesh": 0.07, "wax": 0.05, "torch": 0.09, "bark": 0.07}


@dataclass
class Style:
    sort: str
    moving: bool = False  # an animation: nothing may depend on chance
    soft: bool = True  # the outline gets finer steps (not where it lies on a box of a model)
    fluid: bool = False  # soft tones, no grain, no plates


def meets(frame: np.ndarray, sort: str) -> bool:
    """Whether the texture goes on at its own opposite edge. Cutouts do where both edges have something in the same places."""
    solid = frame[..., 3] > core.CLEAR
    if solid.all():
        from scripts.vyxpack.family import repeats
        return repeats(frame)
    if sort == "leaf" and solid.mean() > 0.45:
        return True
    ends = [(solid[0], solid[-1]), (solid[:, 0], solid[:, -1])]
    return all(a.sum() == b.sum() == 0 or min(a.sum(), b.sum()) >= 3 and (a & b).sum() >= 0.5 * min(a.sum(), b.sum()) for a, b in ends) and any(a.any() for a, _ in ends)


def frame(t, rgba: np.ndarray, look: core.Look, style: Style):
    """(color, normal, material) of one frame."""
    h, w = rgba.shape[:2]
    if style.moving:  # the shine must not depend on what else is in the frame
        mid = lambda m: (sum(m.gloss or core.value(m, 4)) / 2,) * 2
        look = replace(look, mats={i: replace(m, gloss=mid(m)) for i, m in look.mats.items()})
    part = np.where(rgba[..., 3] > core.CLEAR, 1 if look.part is None else look.part, 0).astype(int)
    fine = t.grid == 32 and (t.c >= 4 or style.fluid and t.c == 2)
    k = 2 if fine else 1
    pad = 0 if look.wrap else PAD
    grow = lambda a: None if a is None else np.pad(a, ((pad, pad), (pad, pad)) + ((0, 0),) * (a.ndim - 2), mode="edge") if pad else a
    art, part, lift, glow = grow(rgba), grow(part), grow(look.lift), grow(look.glow)
    H, W = art.shape[:2]
    rng = np.random.default_rng([t.seed, 32])
    source = np.arange(H * W).reshape(H, W)
    if fine and style.fluid:
        art, part, source, glow = flow(art, part, look, glow, style.soft)
    elif fine and look.square:
        art, part, source = draw32.redraw(art, part, rng, look)
    elif fine:
        art, part, source = redraw(art, part, rng, look, style)
    if fine:
        lift = None if lift is None else lift.reshape(-1)[source]
        glow = glow if glow is None or style.fluid else glow.reshape(-1)[source]
    c = t.c // k
    color, normal, spec = core.render(art, replace(look, part=part, lift=lift, glow=glow), c, t.seed, t.grid)
    if not style.fluid and style.sort in RIM:
        solid = part > 0
        plates = plates_of(art, part, source if fine else None, look)
        if fine:
            shade_rims(color, art, solid, plates, c, RIM[style.sort], look.wrap)
        if style.sort in SLANT and not style.moving:
            lean(normal, plates, solid, part, c, SLANT[style.sort], np.random.default_rng([t.seed, 7]))
    cut = (slice(pad * t.c, (pad + h) * t.c), slice(pad * t.c, (pad + w) * t.c))
    return color[cut], normal[cut], spec[cut]


def flow(art, part, look, glow, soft):
    """Twice as many squares. Every square takes the color among the nine pixels around it that fits the smooth run of tones best:
    steps of half the size, no blur, and the same sum for every frame, so nothing flickers."""
    h, w = art.shape[:2]
    solid = art[..., 3] > core.CLEAR
    big = solid.repeat(2, 0).repeat(2, 1) if solid.all() or not soft else grid32.outline(np.dstack([art[..., :3], solid * 255]).astype(np.uint8), "", np.zeros((h, w), bool))
    goal = between(art.astype(np.float32), solid, look.wrap)
    index = np.arange(h * w).reshape(h, w)
    best, source = np.full((2 * h, 2 * w), 1e9, np.float32), np.zeros((2 * h, 2 * w), int)
    flat = art.reshape(-1, 4).astype(np.float32)
    for dy, dx in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
        there = core.roll(np.where(solid, index, -1), dy, dx, look.wrap, -1).repeat(2, 0).repeat(2, 1)
        off = np.abs(flat[there][..., :3] - goal[..., :3]).sum(-1) + (0 if dy == dx == 0 else 10)  # its own pixel, if nothing fits better
        better = (there >= 0) & (off < best)
        best[better], source[better] = off[better], there[better]
    out = flat[source].copy()
    out[..., 3] = np.where(big, np.maximum(flat[source][..., 3], core.CLEAR + 1), 0)
    out = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    out[~big] = 0
    light = None if glow is None else glow.reshape(-1)[source]
    return out, np.where(big, np.maximum(part.reshape(-1)[source], 1), 0), source, light


def between(a: np.ndarray, solid: np.ndarray, wrap: bool) -> np.ndarray:
    """a at twice the size with a sharp cubic filter; empty pixels take no part."""
    near = tuple(ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True))
    a = a[near] if solid.any() else a
    lo, hi = a.min((0, 1)), a.max((0, 1))
    weights = (-0.0703, 0.8672, 0.2266, -0.0234)
    for axis in (0, 1):
        b = np.pad(a, [(2, 2) if i == axis else (0, 0) for i in range(3)], mode="wrap" if wrap else "edge")
        n = a.shape[axis]
        at = lambda d: np.take(b, np.arange(n) + 2 + d, axis)
        back = weights[1] * a + weights[2] * at(-1) + weights[0] * at(1) + weights[3] * at(-2)
        ahead = weights[1] * a + weights[2] * at(1) + weights[0] * at(-1) + weights[3] * at(2)
        a = np.stack([back, ahead], axis + 1).reshape([2 * n if i == axis else s for i, s in enumerate(a.shape)])
    return np.clip(a, lo, hi)


def redraw(rgba, part, rng, look, style):
    """(RGBA, part, source) on the fine grid: steps of half the size, tips one square wide, and every spot of the drawing kept."""
    h, w = rgba.shape[:2]
    p = 3
    mode = "wrap" if look.wrap else "edge"
    a = np.pad(rgba, ((p, p), (p, p), (0, 0)), mode=mode)
    q = np.pad(part, p, mode=mode)
    index = np.pad(np.arange(h * w).reshape(h, w), p, mode=mode)
    solid = a[..., 3] > core.CLEAR
    big = solid.repeat(2, 0).repeat(2, 1)
    if style.soft and not solid.all():
        if style.sort == "leaf":
            big = leaflets(solid, rng)
        else:
            big = draw32.soften_outline(solid)
            tips(big, solid)
            crosses(big, solid)
    sy, sx = sources(a, big, style.sort, q)
    cut = (slice(2 * p, 2 * p + 2 * h), slice(2 * p, 2 * p + 2 * w))
    source, big = index[sy, sx][cut], big[cut]
    color = rgba.reshape(-1, 4)[source].astype(np.float32)
    new = np.where(big, part.reshape(-1)[source], 0)
    for i, m in look.mats.items():
        spot = big & (new == i)
        much = core.value(m, 3) if m.jitter is None else m.jitter
        if much and spot.sum() > 3:
            much *= float(np.clip(95 / max(np.median(color[spot][:, :3] @ core.LUM), 1), 1, 1.8))
            tone = 1 + 0.9 * much * grid32.plates(rng, spot, 0.25, 3) + 0.5 * much * rng.choice((-1, 0, 1), spot.shape)
            color[spot, :3] *= tone[spot][:, None]
    color[~big] = 0
    return np.clip(np.rint(color), 0, 255).astype(np.uint8), new, source


def leaflets(solid: np.ndarray, rng) -> np.ndarray:
    """Outline of leaves that fill a block: every cluster stays apart from the next, its corners are cut and its hollow corners filled,
    so the share of holes stays the same. A leaf of one pixel loses one corner."""
    at = lambda dy, dx: grid32._at(solid, dy, dx, False)
    big = solid.repeat(2, 0).repeat(2, 1)
    alone = solid & ~(at(-1, 0) | at(1, 0) | at(0, -1) | at(0, 1))
    for dy in (-1, 1):
        for dx in (-1, 1):
            v, s, o, back, side = at(dy, 0), at(0, dx), at(dy, dx), at(-dy, 0), at(0, -dx)
            cut = solid & ~v & ~s & ~o & (back | side) & (at(dy, -dx) | at(-dy, dx) | back & side)
            fill = ~solid & v & s & o & ~(back & side)
            big[(dy > 0)::2, (dx > 0)::2] ^= cut | fill
    n = solid.shape[0] - 6
    which = rng.integers(0, 4, (64, 64))
    for y, x in np.argwhere(alone):
        k = which[(y - 3) % n % 64, (x - 3) % (solid.shape[1] - 6) % 64]  # the same on both sides of a face that repeats
        big[2 * y + k // 2, 2 * x + k % 2] = False
    return big


def tips(big: np.ndarray, solid: np.ndarray) -> None:
    """A blade that ends in the air gets a tip one square wide (changes big)."""
    at = lambda dy, dx: grid32._at(solid, dy, dx, False)
    beside = at(0, -1) | at(0, 1) | at(-1, -1) | at(-1, 1)
    up = solid & ~at(-1, 0) & ~beside & at(1, 0) & at(2, 0) & ~at(1, -1) & ~at(1, 1)
    for y, x in np.argwhere(up):
        big[2 * y, 2 * x + (1 if x % 2 else 0)] = False


def crosses(big: np.ndarray, solid: np.ndarray) -> None:
    """A little flower of five pixels stays a cross and does not turn into a diamond (changes big)."""
    at = lambda dy, dx: grid32._at(solid, dy, dx, False)
    q = solid & at(-1, 0) & at(1, 0) & at(0, -1) & at(0, 1) & ~(at(-1, -1) | at(-1, 1) | at(1, -1) | at(1, 1))
    q &= ~(at(-2, 0) | at(2, 0) | at(0, -2) | at(0, 2))
    for y, x in np.argwhere(q):
        big[2 * y - 2:2 * y + 4, 2 * x - 2:2 * x + 4] = solid[y - 1:y + 2, x - 1:x + 2].repeat(2, 0).repeat(2, 1)


def sources(rgba: np.ndarray, big: np.ndarray, sort: str, part: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(row, column) of the old pixel of every square. Corners of patches become finer steps; lines of three or more pixels run on
    through their corners; single spots keep their shape."""
    at = grid32._at
    solid = rgba[..., 3] > core.CLEAR
    h, w = solid.shape
    near = 7
    rgb = np.where(solid[..., None], rgba[..., :3].astype(np.float32), -999)
    sy, sx = np.mgrid[0:2 * h, 0:2 * w] // 2
    like = lambda a, b: np.abs(a - b).max(-1) <= near
    around = {d: solid & like(at(rgb, *d, -999), rgb) for d in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))}
    alone = ~(around[-1, 0] | around[1, 0] | around[0, -1] | around[0, 1])
    friends = sum(v.astype(int) for v in around.values())
    for dy in (-1, 1):
        for dx in (-1, 1):
            v, s, o = at(rgb, dy, 0, -999), at(rgb, 0, dx, -999), at(rgb, dy, dx, -999)
            q = solid & ~alone & at(solid, dy, 0) & at(solid, 0, dx) & like(v, s) & ~like(v, rgb) & like(o, v)
            q &= at(rgb, dy, -dx, -999).max(-1) >= 0
            q &= like(at(rgb, dy, -dx, -999), rgb) | like(at(rgb, -dy, dx, -999), rgb)
            y, x = np.nonzero(q)
            sy[2 * y + (dy > 0), 2 * x + (dx > 0)] = y + dy
    # a diagonal line: pixels of one tone that touch only at a corner, go on at one end, and run over an even ground
    for dx in (-1, 1) if sort != "leaf" and not solid.all() else ():
        d = around[1, dx] & ~around[1, 0] & ~around[0, dx] & ~around[1, -dx] & ~around[-1, dx]
        d &= (friends >= 2) | (at(friends, 1, dx) >= 2)
        d &= (friends <= 3) & (at(friends, 1, dx) <= 3) & at(solid, 1, 0) & at(solid, 0, dx)
        d &= ~at(alone, 1, 0, True) & ~at(alone, 0, dx, True)
        for y, x in np.argwhere(d):
            sy[2 * y + 1, 2 * (x + dx) + (dx < 0)], sx[2 * y + 1, 2 * (x + dx) + (dx < 0)] = y, x
            sy[2 * y + 2, 2 * x + (dx > 0)], sx[2 * y + 2, 2 * x + (dx > 0)] = y + 1, x + dx
    lost = big & ~solid.repeat(2, 0).repeat(2, 1)
    whole = solid.repeat(2, 0).repeat(2, 1)
    if sort == "leaf" and (part == 1).any():  # a new square belongs to the leaves, not to a fruit
        whole &= ((part == 1) | (part == 2)).repeat(2, 0).repeat(2, 1)
    iy, ix = grid32._nearest(whole)
    return np.where(lost, sy[iy, ix], sy), np.where(lost, sx[iy, ix], sx)


def plates_of(art, part, source, look) -> np.ndarray:
    """A number for every plate: squares that touch and are of one part and about one tone."""
    lum = art[..., :3].astype(np.float32) @ core.LUM
    tol = np.array([0] + [core.value(look.mats[i], 0) if i in look.mats and look.mats[i].tol is None else look.mats[i].tol if i in look.mats else 0
                          for i in range(1, max(look.mats) + 1)], np.float32)[part]
    h, w = part.shape
    a = np.arange(h * w).reshape(h, w)
    ends = []
    for dy, dx in ((0, 1), (1, 0)):
        b = core.roll(a, dy, dx, look.wrap, -1)
        ok = (b >= 0) & (part > 0)
        ok &= (part.ravel()[b] == part) & (np.abs(lum.ravel()[b] - lum) <= tol)
        ends.append(np.stack([a[ok], b[ok]]))
    i, j = np.concatenate(ends, 1)
    return core.connected_components(core.coo_matrix((np.ones(len(i)), (i, j)), shape=(h * w, h * w)), directed=False)[1].reshape(h, w)


def shade_rims(color, art, solid, plates, c, much, wrap) -> None:
    """The upper left squares of a leaf catch the light, the lower right ones lie in shade (changes color)."""
    lum = np.where(solid, art[..., :3].astype(np.float32) @ core.LUM, -1)
    level = np.zeros(solid.shape, np.float32)
    for dy, dx, way in ((-1, 0, 1), (0, -1, 1), (1, 0, -1), (0, 1, -1)):
        other = core.roll(plates, dy, dx, wrap, -1) != plates
        level += way * 0.5 * (other & (core.roll(lum, dy, dx, wrap, -1) < lum))
    level = np.where(solid, level, 0)
    color[..., :3] = np.clip(np.rint(color[..., :3] * (1 + much * core.up(level, c))[..., None]), 0, 255).astype(np.uint8)


def lean(normal, plates, solid, part, c, much, rng) -> None:
    """Every leaf lies at its own small slant, so that light plays over a tree (changes normal)."""
    n = plates.max() + 1
    way = rng.uniform(-1, 1, (n, 2)) * much
    size = np.bincount(plates.ravel(), minlength=n)
    way[size < 2] *= 0.5
    way -= (way * size[:, None] * (np.bincount(plates.ravel(), solid.ravel(), n) > 0)[:, None]).sum(0) / max(solid.sum(), 1)
    slant = np.where((solid & (part != 2))[..., None], way[plates], 0)
    xy = normal[..., :2].astype(np.float32) / 127.5 - 1 + core.up(slant, c)
    far = np.maximum(np.hypot(xy[..., 0], xy[..., 1]) / 0.9, 1)
    on = core.up(solid, c)
    normal[on, :2] = np.clip(np.rint((xy / far[..., None] + 1) * 127.5), 0, 255).astype(np.uint8)[on]
