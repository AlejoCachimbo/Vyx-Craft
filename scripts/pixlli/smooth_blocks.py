"""Blocks on a finer grid (1.5 or 2 times the drawn pixels), built from what they are made of.

The pieces are found on the original drawing: plates, bricks and mortar, boards and seams, crystals and rock. Each piece
is lit in hard steps, one square wide: a light top left, a dark bottom right, and a shadow in the gap next to it. Only
the grain of the material is finer than a square.
"""
from __future__ import annotations

import zlib

import numpy as np
from scipy import ndimage

from scripts.pixlli import pixlli_engine as eng
from scripts.pixlli import smooth_gear as gear

# light on the upper left edge, shade on the lower right edge, tone between pieces, slope of the edges
LOOK = {"metal": (0.05, 0.10, 0.02, 0.14), "brick": (0.05, 0.15, 0.18, 0.20), "wood": (0.06, 0.11, 0.06, 0.14),
        "rock": (0.05, 0.12, 0.03, 0.16), "crystal": (0.08, 0.20, 0.05, 0.32), "other": (0.06, 0.14, 0.05, 0.22)}


def _join(mask: np.ndarray, start: int, corners: bool) -> np.ndarray:
    """Number the connected areas of a mask on a block, whose sides touch the next one."""
    h, w = mask.shape
    label, _ = ndimage.label(np.tile(mask, (3, 3)), gear.AROUND if corners else None)
    label = label[h:2 * h, w:2 * w]
    for a, b in ((label[0], label[-1]), (label[:, 0], label[:, -1])):
        for p, q in zip(a.copy(), b.copy()):
            if p and q and p != q:
                label[label == q] = p
    return np.where(label > 0, label + start, 0)


def _frame(rgb, kind) -> np.ndarray:
    """The border of a plate, one pixel wide, if the block is drawn with one."""
    h, w = rgb.shape[:2]
    ring = np.zeros((h, w), bool)
    if kind not in ("metal", "other") or min(h, w) < 8:
        return ring
    lum = eng._lum(rgb)
    diff = np.concatenate([lum[1, 1:-1] - lum[0, 1:-1], lum[-2, 1:-1] - lum[-1, 1:-1], lum[1:-1, 1] - lum[1:-1, 0], lum[1:-1, -2] - lum[1:-1, -1]])
    sides = [np.mean(q > 3) for q in np.array_split(diff, 4)]
    if min(sides) > 0.6 or np.mean(diff > 3) > 0.75:
        ring[[0, -1]] = ring[:, [0, -1]] = True
    return ring


def _pieces(frame, params, sub, stats):
    """(piece number per pixel, gaps, crystals, kind of material) on the original pixels."""
    rgb = frame[..., :3].astype(np.float32)
    lum = eng._lum(rgb)
    none = np.zeros(lum.shape, bool)
    dull = none
    seg = eng._segment_mask(frame, params["segment"], stats, params.get("pixlli_host")) if sub else none
    gap = none
    merge = min(params["merge"], max(4.0, 0.36 * (stats["hi"] - stats["lo"])))
    grain = params["grain"]
    kind = "wood" if grain.startswith("wood") else "metal" if params["f0"] and not sub else "rock" if grain in ("mineral", "cells") else "other"
    if params["seams"]:
        rows = lum.mean(1)
        dark = rows < rows.mean() - 0.6 * rows.std()
        if rows.std() > 3 and dark.mean() <= 0.4:
            gap = dark[:, None] | eng._board_joints(lum, dark, stats["hi"] - stats["lo"])
    elif params["mortar"]:
        _, sat, _ = eng._hsv(rgb)
        # the best cut between dull mortar and colored brick
        cuts = np.linspace(float(sat.min()), float(sat.max()), 26)[1:-1]
        spread = [(sat <= c).mean() * (sat > c).mean() * (sat[sat <= c].mean() - sat[sat > c].mean()) ** 2 for c in cuts]
        pale = sat <= cuts[int(np.argmax(spread))] if float(sat.max() - sat.min()) > 0.15 else none
        if 0.04 < pale.mean() < 0.55:
            gap, kind = pale, "brick"
        else:  # gray bricks: the mortar is a dark net that runs through the whole block
            dark = np.tile(lum < stats["lo"] + 0.36 * (stats["hi"] - stats["lo"]), (3, 3))
            runs = ndimage.binary_opening(dark, np.ones((1, 7), bool)) | ndimage.binary_opening(dark, np.ones((5, 1), bool))
            below = np.tile(lum, (3, 3)) > np.roll(np.tile(lum, (3, 3)), -1, 0) + 3  # the shaded foot of a brick is not mortar
            foot = runs & below & np.roll(runs, -1, 0) & ~np.roll(runs, 1, 0)
            foot = ndimage.binary_opening(foot, np.ones((1, 5), bool))
            net = _join((runs & ~foot)[lum.shape[0]:2 * lum.shape[0], lum.shape[1]:2 * lum.shape[1]], 1, False)
            if net.any():
                net = net == np.bincount(net[net > 0]).argmax()
                if 0.08 < net.mean() < 0.4 and net.mean(1).max() > 0.9:
                    gap, kind = net, "brick"
    if gap.any():
        label = _join(~gap, 1, False)
    else:
        label = eng._clusters(frame, seg.astype(np.int8), merge, True) + 1
        label = np.where(_frame(rgb, kind), int(label.max()) + 1, label)
    if params["segment"] == "ore" and seg.any():
        kind = "rock"
        _, sat, _ = eng._hsv(rgb)
        rich = seg & (sat > 0.30)
        dull = seg & ~rich & (lum < max(0.98 * np.median(lum[rich]), 0.5 * (np.median(lum[rich]) + lum[seg].max()))) if rich.any() else none  # the grayish shade under a crystal is rock in its shadow
        if dull.sum() < 0.7 * seg.sum():
            seg = seg & ~dull
            label = np.where(dull, 0, label)
        alone, n = ndimage.label(np.tile(seg, (3, 3)), gear.AROUND)  # a pale pixel without any color next to it is a pebble
        has = np.isin(alone, np.unique(alone[np.tile(rich, (3, 3))]))[seg.shape[0]:2 * seg.shape[0], seg.shape[1]:2 * seg.shape[1]]
        if rich.any():
            seg = seg & has
        # the rock around it: only stones of some size are pieces, single pixels belong to the ground
        stones, amount = np.unique(label[~seg], return_counts=True)
        label = np.where(np.isin(label, stones[amount < 4]) & ~seg, 0, label)
        label = np.where(seg, _join(seg, int(label.max()) + 1, True), label)
    return label, gap, seg, kind, dull


def _draw_fine(rgb, label, gap, ore, kind, seed, ring):
    """The pixel (y, x) that each square of the 2x grid shows, so that the drawing itself uses the finer squares."""
    h, w = label.shape
    group = np.where(gap, 1, np.where(ore, 2, 3))
    whole = np.ones((h, w), bool)
    py, px = gear.fine_steps(rgb, group, whole, True, 14)
    y, x = np.mgrid[0:2 * h, 0:2 * w] // 2
    keep = ring[py, px] != ring[y, x]  # a frame has straight sides and square corners
    if ring.any():
        keep |= np.isin(y, (1, 2, h - 3, h - 2)) & np.isin(x, (1, 2, w - 3, w - 2))
    if kind == "brick":
        keep |= gap[py, px] != gap[y, x]
    py, px = np.where(keep, y, py), np.where(keep, x, px)
    # streaks: each row (or column) of squares ends its marks at another place
    flat = ~gap & ~ore
    across = (np.abs(rgb - np.roll(rgb, 1, 1)).sum(-1) * (flat & np.roll(flat, 1, 1))).mean()
    down = (np.abs(rgb - np.roll(rgb, 1, 0)).sum(-1) * (flat & np.roll(flat, 1, 0))).mean()
    rng = np.random.default_rng([seed, 6])
    yy, xx = np.mgrid[0:2 * h, 0:2 * w]
    if kind == "metal":
        return py, px
    if down > 1.25 * across or (kind == "wood" and gap.any()):
        sy, sx = yy // 2, ((xx + rng.integers(-1, 2, 2 * h)[:, None]) % (2 * w)) // 2
    elif across > 1.25 * down:
        sy, sx = ((yy + rng.integers(-1, 2, 2 * w)[None]) % (2 * h)) // 2, xx // 2
    else:
        return py, px
    ok = (label[sy, sx] == label[yy // 2, xx // 2]) & (group[sy, sx] == 3) & (group[yy // 2, xx // 2] == 3) if gap.any() \
        else (group[sy, sx] == 3) & (group[yy // 2, xx // 2] == 3)
    ok &= np.abs(rgb[sy, sx] - rgb[yy // 2, xx // 2]).max(-1) < (45 if kind == "wood" else 28)  # joints stay straight
    return np.where(ok, sy, py), np.where(ok, sx, px)


def render(frame, ow, oh, params, sub, stats, seed, grid):
    fh, fw = frame.shape[:2]
    nh, nw = int(round(fh * grid)), int(round(fw * grid))
    label, gap, seg, kind, dull = _pieces(frame, params, sub, stats)
    iy, ix = ((np.arange(nh) + 0.5) / grid).astype(int), ((np.arange(nw) + 0.5) / grid).astype(int)
    py, px_ = np.meshgrid(iy, ix, indexing="ij")
    flat_ = frame[..., :3].astype(np.float32)
    ring = _frame(flat_, kind) & ~gap.any()
    if ring.any():  # each side of the frame is one bar of metal, not a row of tiles
        for side in (np.s_[0, :], np.s_[-1, :], np.s_[1:-1, 0], np.s_[1:-1, -1]):
            flat_[side] = 0.2 * flat_[side] + 0.8 * np.median(flat_[side], 0)
        if kind == "metal":  # brushed rows
            usual = np.median(flat_[1:-1, 1:-1], (0, 1))
            flat_[1:-1, 1:-1] = np.clip(usual + 1.8 * (flat_[1:-1, 1:-1] - usual), 0, 255)
    span = flat_.max(-1) - flat_.min(-1)
    if kind in ("metal", "other") and np.median(span) > 60:  # a glint keeps some of the color: gold stays gold
        hue = np.median(flat_, 0)
        flat_ = np.where((span < 0.5 * np.median(span))[..., None], 0.72 * flat_ + 0.28 * hue * 255 / hue.max(), flat_)
    # the cut end of a log: rings, no streaks
    change = [np.abs(flat_ - np.roll(flat_, 1, a)).mean() for a in (0, 1)]
    rings = kind == "wood" and not gap.any() and max(change) < 1.35 * min(change)
    if grid == 2:
        py, px_ = _draw_fine(flat_, label, gap, seg, kind, seed, ring)
    fine = lambda q: q[py, px_]
    rgb, part, gap, ore = fine(flat_), fine(label), fine(gap), fine(seg)
    next_to = lambda q, dy, dx: np.roll(q, (-dy, -dx), (0, 1))
    rng = np.random.default_rng([seed, 1])

    if dull.any():
        rock = np.median(rgb[~ore & ~fine(dull)], 0)
        rgb[fine(dull)] = 0.86 * rock
    if ore.any():  # quiet rock
        ground = ~ore & ~fine(dull)
        rgb[ground] = 0.55 * rgb[ground] + 0.45 * np.median(rgb[ground], 0)
        gem = np.median(rgb[ore], 0)
        if gem.max() - gem.min() > 0.3 * gem.max():  # a glint is pale, not white
            white = ore & (rgb.max(-1) - rgb.min(-1) < 0.35 * rgb.max(-1))
            rgb[white] = 0.55 * rgb[white] + 0.45 * gem * 255 / gem.max()
    if ore.any() and grid == 1.5:  # crystals lose the corners of their stairs: points instead of a pile of pixels
        cut = np.zeros_like(ore)
        for dy in (-1, 1):
            for dx in (-1, 1):
                out = ~next_to(ore, dy, 0) & ~next_to(ore, 0, dx) & ~next_to(ore, dy, dx)
                inside = next_to(ore, -dy, 0) & next_to(ore, 0, -dx) & next_to(ore, -dy, -dx)
                cut |= ore & out & inside
        stone = np.median(rgb[~ore], 0)
        rgb[cut] = stone * (0.94 + 0.12 * rng.random(int(cut.sum()))[:, None])
        part[cut], ore[cut] = 0, False

    top, left = next_to(part, -1, 0) != part, next_to(part, 0, -1) != part
    low, right = next_to(part, 1, 0) != part, next_to(part, 0, 1) != part
    if ring.any():  # a plate: inside the frame only real steps are edges
        border, value = fine(ring), eng._lum(rgb)
        real = lambda dy, dx: (next_to(border, dy, dx) != border) | (np.abs(next_to(value, dy, dx) - value) > ((90 if np.median(span) <= 60 else 24) if kind == "metal" else 14))
        top, left, low, right = top & real(-1, 0), left & real(0, -1), low & real(1, 0), right & real(0, 1)
    form, nx0, ny0 = np.ones((nh, nw), np.float32), np.zeros((nh, nw), np.float32), np.zeros((nh, nw), np.float32)
    tone = (rng.integers(0, 3, int(part.max()) + 1)[part] - 1) * 0.4  # three tones
    # an edge is as strong as the step between the two pieces
    level = eng._lum(rgb)
    step_to = lambda dy, dx: (np.abs(next_to(level, dy, dx) - level) > 24) * 1.0 if kind == "metal" else np.clip(np.abs(next_to(level, dy, dx) - level) / 30, 0.22, 1.0)
    hard = np.max([step_to(*d) * (next_to(part, *d) != part) for d in ((-1, 0), (1, 0), (0, -1), (0, 1))], 0)
    if ring.any():  # one even step all along the frame, quiet inside
        border = fine(ring)
        beside_ = border | np.any([next_to(border, *d) for d in ((-1, 0), (1, 0), (0, -1), (0, 1))], 0)
        hard = np.where(border, 0.45, np.where(beside_, 0.2, hard))
    hard = np.where(gap | ore, 1.0, hard) if kind in ("metal", "rock", "other") else np.ones((nh, nw))
    for area, look in ((~ore, LOOK[kind]), (ore, LOOK["crystal"])):
        light, dark, vary, slope = look
        if kind == "wood" and not gap.any():
            light, dark, slope = 0.4 * light, 0.5 * dark, 0.6 * slope
        if grid == 1:  # the drawn pixels have their own light and shade
            light, dark = 0.4 * light, 0.4 * dark
        step = np.where(low | right, 1 - dark, np.where(top | left, 1 + light, 1.0))
        step = np.where((low & right) & area, 1 - 1.35 * dark, step)
        step = 1 + (step - 1) * hard
        form = np.where(area & ~gap, step * (1 + 2 * vary * tone), form)
        nx0 += area * ~gap * slope * hard * (right.astype(np.float32) - left)
        ny0 += area * ~gap * slope * hard * (low.astype(np.float32) - top)
    if gap.any():  # deep, and darkest right below and beside a piece
        above, beside = ~next_to(gap, -1, 0), ~next_to(gap, 0, -1)
        form = np.where(gap, np.where(above, 0.78 if kind == "wood" else 0.70, np.where(beside, 0.86, 0.98)) if grid > 1 else np.where(above, 0.90, 0.97), form)
    if ore.any():  # crystals stand out of the rock and throw a hard shadow
        shadow = ~ore & (next_to(ore, -1, 0) | next_to(ore, 0, -1))
        rim = ~ore & ~shadow & (next_to(ore, 1, 0) | next_to(ore, 0, 1))
        form = np.where(shadow, 0.82 if grid > 1 else 0.80, np.where(rim, 0.90, form))
    top_value = rgb.max(-1)  # no pure white: light metal still needs room for its surface
    rgb = rgb * (np.where(top_value > 185, 185 + (top_value - 185) * (0.55 if kind == "metal" and np.median(span) <= 60 else 0.92), top_value) / np.maximum(top_value, 1))[..., None]
    square = rng.random((nh, nw), dtype=np.float32) - 0.5
    if grid == 2:  # wear, drawn in squares
        streaks = kind == "wood" and gap.any()
        marks = gear.wear(seed, nh, nw, "rows" if streaks else "spots")
        rgb = rgb * (1 + {"wood": 0.03 if rings else 0.07, "metal": 0.02, "brick": 0.07, "rock": 0.05}.get(kind, 0.045) * marks * ~ore)[..., None]

    by, bx = np.arange(oh) * nh // oh, np.arange(ow) * nw // ow
    up = lambda q: q[by][:, bx]
    s, px = ow / nw, ow / fw
    grain = eng._grain(params["grain"], np.random.default_rng([seed, 2]), oh, ow, px)
    if ore.any() and sub:
        grain = np.where(up(ore), eng._grain(sub["grain"], np.random.default_rng([seed, 3]), oh, ow, px), grain)
    if kind == "wood" and gap.any():  # long streaks, one square high
        streak = eng._value_noise(np.random.default_rng([seed, 4]), nh, nw, 1, 5 * grid)
        grain = 0.55 * grain / max(float(grain.std()), 1e-3) + 0.95 * up(np.select([streak > 0.35, streak < -0.35], [1.0, -1.3], 0.0))
    grain = grain / max(float(grain.std()), 1e-3)
    calm = (0.2 if kind == "metal" else 0.45) if grid == 2 else 1.0  # the squares carry the surface, the texels only a fine grain
    if rings:
        grain, calm = eng._value_noise(np.random.default_rng([seed, 8]), oh, ow, 1.5, 1.5), 0.12
        grain = grain / max(float(grain.std()), 1e-3)
    amount = calm * np.where(up(ore), 0.03, {"wood": 0.075, "metal": 0.018, "brick": 0.060, "rock": 0.055}.get(kind, 0.05))
    shade = up(form) * (1 + amount * np.clip(grain, -1.8, 1.8) + 0.05 * calm * up(square) * (kind != "metal"))
    if s >= 4:  # a chipped rim, one texel wide
        ty = (np.arange(oh) * nh % oh // nh == 0)[:, None]
        tx = (np.arange(ow) * nw % ow // nw == 0)[None]
        shade += (0.02 if ring.any() else 0.07) * ((ty & up(top)) | (tx & up(left))) * ~up(gap) * (0.6 + 0.4 * np.clip(grain, -1, 1) * (kind != "metal"))
    deep = up(gap).astype(np.float32)
    height = (0.05 if grid == 2 else 0.16) * np.clip(grain, -2, 2) * params["grain_normal"] / 0.4 - 1.1 * deep + 0.9 * up(ore)
    if grid == 2:  # the relief is made of squares as well: lighter ones stand a little higher
        value = eng._lum(rgb)
        rise = np.clip((value - ndimage.uniform_filter(value, 5, mode="wrap")) / 26, -1, 1)
        height = height + up(rise * ~gap * (0.18 if kind == "metal" else 0.34))
    gx, gy = eng._scharr(height.astype(np.float32), True)
    nx, ny = -0.62 * gx + up(nx0), -0.62 * gy + up(ny0)
    base = up(rgb)
    solid = np.ones((oh, ow), bool)
    bright = np.clip((eng._lum(base) - stats["lo"]) / (stats["hi"] - stats["lo"]), 0, 1)
    edge = up(low | right) & ~up(gap)
    hollow = np.maximum(deep, np.maximum(0.35 * edge, up(form) < 0.62))
    out = list(gear._maps(base * shade[..., None], base, nx, ny, up(fine(frame[..., 3])), solid, up(ore) if sub else np.zeros((oh, ow), bool),
                          params, sub, stats, hollow, 0.30 + 0.45 * bright + 0.10 * np.clip(grain, -1, 1) - 0.25 * hollow))
    level = np.where(up(gap), 0.0, np.where(up(ore), 1.0, 0.45 if ore.any() else 0.9))
    out[1][..., 3] = np.clip(np.rint(255 - params["pom"] * (1 - level)), 1, 255)
    return tuple(out)


def process(rgba, namespace, rel_path, spec, target: int, meta, grid: float):
    """Same contract as pixlli_engine.process_texture, for opaque square blocks."""
    h, w = rgba.shape[:2]
    fw, fh, animated = eng._frame_layout(w, h, meta)
    _, params, sub = eng.resolve_params(spec, namespace, rel_path, "block", rgba)
    stats = eng._global_stats(rgba, params, sub)
    seed = zlib.crc32(f"{namespace}:{rel_path}".encode())
    rows, size = h // fh, target
    out = [np.empty((rows * size, size, 4), np.uint8) for _ in range(3)]
    for j in range(rows):
        maps = render(rgba[j * fh:(j + 1) * fh], size, size, params, sub, stats, seed, grid)
        for o, m in zip(out, maps):
            o[j * size:(j + 1) * size] = m
    return (*out, dict(frame=(fw, fh), out_frame=(size, size), frames=rows, animated=animated))
