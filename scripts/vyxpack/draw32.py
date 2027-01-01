"""Redraws a face on a grid of twice as many squares: steps of half the size, joints one square wide, tones in between."""
from __future__ import annotations

import numpy as np
from scipy import ndimage

from scripts.pixlli import grid32

LUM = grid32.LUM
PAD = 3


def redraw(rgba: np.ndarray, part: np.ndarray, rng, look) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(RGBA, part, source) with twice as many squares each way. source: index (y * w + x) of the old pixel of each square."""
    h, w = rgba.shape[:2]
    mode = "wrap" if look.wrap else "edge"
    a = np.pad(rgba, ((PAD, PAD), (PAD, PAD), (0, 0)), mode=mode)
    p = np.pad(part, PAD, mode=mode)
    index = np.pad(np.arange(h * w).reshape(h, w), PAD, mode=mode)
    solid = a[..., 3] > grid32.CLEAR
    big = solid.repeat(2, 0).repeat(2, 1) if solid.all() or not look_is_plant(look) else soften_outline(solid)
    sy, sx = seams(a, solid) if look.square else grid32.sources(a, big)
    color = a[sy, sx, :3].astype(np.float32)
    new = np.where(big, p[sy, sx], 0)
    color = between(color, big, new, sy, sx, look.square)
    cut = (slice(2 * PAD, 2 * PAD + 2 * h), slice(2 * PAD, 2 * PAD + 2 * w))
    color, new, big = color[cut], new[cut], big[cut]
    source = index[sy, sx][cut]
    # plates of a few squares and single squares that differ a little, so that the fine grid shows on even faces too
    from scripts.vyxpack.core import value
    lum = color @ LUM
    for i, m in look.mats.items():
        q = big & (new == i)
        much = value(m, 3) if m.jitter is None else m.jitter
        if much and q.sum() > 3:
            much = much * float(np.clip(95 / max(np.median(lum[q]), 1), 1, 1.8))
            tone = 1 + 0.9 * much * grid32.plates(rng, q, 0.35, 3) + 0.7 * much * rng.choice((-1, 0, 1), q.shape)
            color[q] *= tone[q][:, None]
    out = np.dstack([np.clip(np.rint(color), 0, 255), np.where(big, rgba.reshape(-1, 4)[source, 3], 0)]).astype(np.uint8)
    out[~big] = 0
    return out, new, source


def seams(a: np.ndarray, solid: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Sources for built things: every corner stays square, and a dark line of one pixel becomes a line of one square.
    A line is thinned along its whole length or not at all, so it never gets ragged."""
    h, w = solid.shape
    oy, ox = np.arange(2 * h)[:, None].repeat(2 * w, 1) // 2, np.arange(2 * w)[None].repeat(2 * h, 0) // 2
    sy, sx = oy.copy(), ox.copy()
    lum = np.where(solid, a[..., :3] @ LUM, -999).astype(np.float32)
    for q, source in ((lum, sy), (lum.T, sx.T)):
        before, after = grid32._at(q, -1, 0, -999), grid32._at(q, 1, 0, -999)
        depth = np.minimum(before, after) - q
        usable = (q > -900) & (before > -900) & (after > -900)
        strong, weak = usable & (depth > 7), usable & (depth > -3)
        runs, n = ndimage.label(weak, [[0, 0, 0], [1, 1, 1], [0, 0, 0]])
        long = np.bincount(runs.ravel(), strong.ravel(), n + 1)
        keep = (long >= 3) & (long >= 0.6 * np.bincount(runs.ravel(), minlength=n + 1))
        keep[0] = False
        line = keep[runs]
        half = line.repeat(2, 0).repeat(2, 1)
        half[1::2] = False  # the upper (left) half of the line goes to the brick above it (left of it)
        source[half] -= 1
    empty = ~solid[sy, sx]  # never read from nothing
    sy[empty], sx[empty] = oy[empty], ox[empty]
    return sy, sx


def look_is_plant(look) -> bool:
    return any(m.kind in ("plant", "leaf") for m in look.mats.values())


def soften_outline(solid: np.ndarray) -> np.ndarray:
    """Stairs become steps of half the size; lines that touch at a corner run on."""
    frame = np.zeros((*solid.shape, 4), np.uint8)
    frame[solid] = 255
    return grid32.outline(frame, "plant", np.zeros(solid.shape, bool))


def between(color, big, part, sy, sx, square=False):
    """A darker patch below or to the right of a lighter one starts with a row of squares half as dark."""
    out = color.copy()
    lum = color @ LUM
    own = sy * 4096 + sx
    for dy, dx in ((-1, 0), (0, -1)):
        at = lambda a, fill=0: grid32._at(a, dy, dx, fill)
        d = at(lum) - lum
        q = big & at(big) & (part == at(part)) & (own != at(own, -1)) & (d > 9) & (d < 120)
        if square:  # a seam keeps its full depth; only patches of two or more pixels get a tone in between
            q &= np.abs(grid32._at(lum, -2 * dy, -2 * dx, -999) - lum) < 6
        out[q] = 0.58 * color[q] + 0.42 * at(color)[q]
    return out
