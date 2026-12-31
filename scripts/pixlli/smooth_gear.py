"""Smooth 128x renderer for tools and weapons (LabPBR 1.3).

pixlli_engine draws every original pixel as its own bevelled square. That suits blocks, but it makes a sword look
like a checkerboard. This renderer rebuilds the shapes behind the pixels instead:
  1. the outline and every color area are grown with an EPX/Scale2x filter, so stair steps become slopes,
  2. shades of one material flow into each other, while the border between two materials (blade and handle) stays crisp,
  3. one rounded bevel runs along each part, and the grain follows its long side (brushed steel, wood fibre).
Colors, metal ids, gloss and glow come from the same presets as the rest of the pack.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage

from scripts.pixlli import pixlli_engine as eng


def _epx(a: np.ndarray) -> np.ndarray:
    """Scale2x on a label image (borders repeat)."""
    p = np.pad(a, 1, mode="edge")
    e, b, d, f, h = p[1:-1, 1:-1], p[:-2, 1:-1], p[1:-1, :-2], p[1:-1, 2:], p[2:, 1:-1]
    out = np.repeat(np.repeat(a, 2, 0), 2, 1)
    ok = (b != h) & (d != f)
    out[0::2, 0::2] = np.where(ok & (d == b), d, e)
    out[0::2, 1::2] = np.where(ok & (b == f), f, e)
    out[1::2, 0::2] = np.where(ok & (d == h), d, e)
    out[1::2, 1::2] = np.where(ok & (h == f), f, e)
    return out


def _grow(a: np.ndarray, oh: int, ow: int) -> np.ndarray:
    """Scale labels to the output size with as many EPX steps as fit, then plain copies for the rest."""
    while a.shape[1] * 2 <= ow:
        a = _epx(a)
    if a.shape != (oh, ow):
        a = a[np.arange(oh) * a.shape[0] // oh][:, np.arange(ow) * a.shape[1] // ow]
    return a


def _round(labels: np.ndarray, sigma: float) -> np.ndarray:
    """Round off label borders: every pixel takes the label that is strongest around it."""
    ids = np.unique(labels)
    if sigma <= 0 or len(ids) < 2:
        return labels
    best = np.full(labels.shape, -1.0, np.float32)
    out = labels.copy()
    for i in ids:
        w = ndimage.gaussian_filter((labels == i).astype(np.float32), sigma, mode="nearest")
        take = w > best
        best[take] = w[take]
        out[take] = i
    return out


def _merge_colors(rgb: np.ndarray, opaque: np.ndarray, limit: float) -> tuple[np.ndarray, np.ndarray]:
    """Group near-equal colors (0 = clear). Returns labels and the mean color of each label."""
    flat = rgb[opaque]
    colors, inv, count = np.unique(flat, axis=0, return_inverse=True, return_counts=True)
    colors = colors.astype(np.float32)
    parent = np.arange(len(colors))
    if len(colors) <= 600:
        order = np.argsort(-count)
        dist = np.sqrt(((colors[:, None] - colors[None]) ** 2).sum(-1))
        for a in order:
            if parent[a] != a:
                continue
            parent[(dist[a] <= limit) & (parent == np.arange(len(colors)))] = a
    _, group = np.unique(parent[inv.ravel()], return_inverse=True)
    labels = np.zeros(opaque.shape, np.int32)
    labels[opaque] = group + 1
    n = group.max() + 1 if len(group) else 0
    mean = np.zeros((n + 1, 3), np.float32)
    for c in range(3):
        mean[1:, c] = np.bincount(group, weights=flat[:, c], minlength=n) / np.maximum(np.bincount(group, minlength=n), 1)
    return labels, mean


def _materials(mean: np.ndarray) -> np.ndarray:
    """Sort colors into materials by hue, so a blade's light and dark shades stay together. Index 0 = clear."""
    lum = eng._lum(mean)
    chroma = mean / np.maximum(mean.sum(-1, keepdims=True), 24.0)
    n = len(mean)
    mat = np.zeros(n, np.int32)
    centers: list[np.ndarray] = []
    for i in sorted(range(1, n), key=lambda k: -lum[k]):
        d = [np.abs(chroma[i] - c).sum() for c in centers]
        # Very dark shades have no reliable hue: they join the closest material.
        limit = 0.13 if lum[i] > 45 else 0.45
        if d and min(d) < limit:
            mat[i] = int(np.argmin(d)) + 1
        else:
            centers.append(chroma[i])
            mat[i] = len(centers)
    return mat


def _axis(mask: np.ndarray) -> tuple[float, float, float]:
    """Direction of the long side (unit vector dx, dy) and how elongated the shape is (0..1)."""
    y, x = np.nonzero(mask)
    if len(x) < 8:
        return 0.7071, -0.7071, 0.0
    cov = np.cov(np.stack([x, y]).astype(np.float32))
    val, vec = np.linalg.eigh(cov)
    return float(vec[0, 1]), float(vec[1, 1]), float(1 - val[0] / max(val[1], 1e-3))


def _streaks(rng, h: int, w: int, dx: float, dy: float, across: float, along: float) -> np.ndarray:
    """Noise stretched along (dx, dy), in [-1, 1]."""
    size = int(np.ceil(np.hypot(h, w))) + 4
    field = eng._value_noise(rng, size, size, across, along)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xx, yy = xx - w / 2, yy - h / 2
    u = xx * dx + yy * dy + size / 2
    v = -xx * dy + yy * dx + size / 2
    return ndimage.map_coordinates(field, [v, u], order=1, mode="wrap")


def render(frame, ow, oh, params, sub, stats, seed, sheet: bool, union=None):
    """One frame -> (albedo, normal, specular). sheet=True: UV sheet of a 3D model, whose outline must not change."""
    fh, fw = frame.shape[:2]
    s = ow / fw
    alpha_n = frame[..., 3]
    opaque_n = alpha_n > 8
    rgb_n = frame[..., :3].astype(np.float32)
    seg = eng._segment_mask(frame, params["segment"], stats) if sub else np.zeros((fh, fw), bool)

    labels_n, mean = _merge_colors(frame[..., :3], opaque_n, 10.0)
    mat_of = _materials(mean)
    # A handle found by its place and color is always a material of its own.
    nmat = int(mat_of.max(initial=0))
    if seg.any():
        extra = np.where(seg & opaque_n, labels_n + len(mean), labels_n)
        mean = np.concatenate([mean, mean])
        mat_of = np.concatenate([mat_of, np.where(mat_of > 0, nmat + 1, 0)])
        labels_n = extra
        nmat += 1

    # 1. shapes
    if sheet:
        # Clear pixels first take the nearest color, so nothing bleeds in at the border of a face.
        idx = ndimage.distance_transform_edt(~opaque_n, return_distances=False, return_indices=True) if (~opaque_n).any() and opaque_n.any() else None
        filled = labels_n[tuple(idx)] if idx is not None else labels_n
        labels = _round(_grow(filled, oh, ow), 0.10 * s)
        iy, ix = np.arange(oh) * fh // oh, np.arange(ow) * fw // ow
        solid = opaque_n[iy][:, ix]
        alpha = alpha_n[iy][:, ix]
    else:
        shape = _round(_grow(opaque_n.astype(np.int32), oh, ow), 0.17 * s) > 0
        idx = ndimage.distance_transform_edt(~opaque_n, return_distances=False, return_indices=True) if (~opaque_n).any() and opaque_n.any() else None
        filled = labels_n[tuple(idx)] if idx is not None else labels_n
        labels = _round(_grow(filled, oh, ow), 0.15 * s)
        if union is not None:
            # A layer keeps its square corners where another layer touches it, or gaps would open between them.
            whole_tool = _round(_grow(union.astype(np.int32), oh, ow), 0.17 * s) > 0
            iy, ix = np.arange(oh) * fh // oh, np.arange(ow) * fw // ow
            shape = (shape | opaque_n[iy][:, ix]) & whole_tool
        solid = shape
        soft = alpha_n[opaque_n]
        if soft.size and soft.min() < 250:  # glass, ghosts: keep the see-through parts
            near = alpha_n if idx is None else alpha_n[tuple(idx)]
            grown = ndimage.zoom(near.astype(np.float32), (oh / fh, ow / fw), order=1, grid_mode=True, mode="nearest")
            alpha = np.where(solid, np.clip(np.rint(grown), 1, 255), 0).astype(np.uint8)
        else:
            alpha = np.where(solid, 255, 0).astype(np.uint8)
    if not solid.any():
        clear = np.zeros((oh, ow, 4), np.uint8)
        flat_n, flat_s = clear.copy(), clear.copy()
        flat_n[...] = (128, 128, 255, 255)
        flat_s[..., 3] = 255
        return clear, flat_n, flat_s

    # 2. colors: blend the shades inside one material only
    mat = mat_of[labels]
    base = mean[labels]
    color = np.zeros((oh, ow, 3), np.float32)
    lum = np.zeros((oh, ow), np.float32)
    sig = 0.30 * s
    edge = np.full((oh, ow), 1e3, np.float32)
    grain = np.zeros((oh, ow), np.float32)
    k = min(1.0, s / 4.0)
    seg_mat = nmat if seg.any() else -1
    whole = _axis(solid)
    for m in np.unique(mat[solid]):
        area = (mat == m) & solid
        w = ndimage.gaussian_filter(area.astype(np.float32), sig, mode="constant")
        for c in range(3):
            blur = ndimage.gaussian_filter(base[..., c] * area, sig, mode="constant") / np.maximum(w, 1e-4)
            color[..., c][area] = blur[area]
        inside = ndimage.distance_transform_edt(np.pad(area, 1) if not sheet else area)
        edge[area] = (inside[1:-1, 1:-1] if not sheet else inside)[area]
        p = sub if (m == seg_mat and sub) else params
        dx, dy, long = _axis(area)
        if long < 0.6 or area.sum() < 0.04 * solid.sum():
            dx, dy, long = whole
        rng = np.random.default_rng([seed, int(m)])
        kind = p["grain"]
        if kind in ("wood_h", "wood_v"):
            g = 0.6 * _streaks(rng, oh, ow, dx, dy, 1.6, 22) + 0.4 * _streaks(rng, oh, ow, dx, dy, 3.4, 34)
        elif kind == "brushed":
            g = 0.55 * _streaks(rng, oh, ow, dx, dy, 1.3, 26) + 0.30 * eng._grain("mineral", rng, oh, ow, s) \
                + 0.25 * eng._value_noise(rng, oh, ow, 14, 14)
        else:
            g = eng._grain(kind if kind != "none" else "fine", rng, oh, ow, s)
        grain[area] = g[area]
    # Keep part of the original contrast, or a small highlight is washed out.
    color = np.where(solid[..., None], 0.45 * color + 0.55 * ndimage.gaussian_filter(base, (0.05 * s, 0.05 * s, 0)), base)
    lum = eng._lum(color)

    handle = mat == seg_mat

    def par(key, i=None):
        a = params[key] if i is None else params[key][i]
        if not (sub and handle.any()):
            return np.float32(a)
        b = sub[key] if i is None else sub[key][i]
        return np.where(handle, np.float32(b), np.float32(a))

    # 3. relief: a rounded bevel along every part plus the shading the artist painted
    bw = max(1.2, 0.95 * s)
    t = np.clip((edge - 0.5) / bw, 0, 1)
    profile = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)).astype(np.float32)
    tone = np.clip((lum - stats["lo"]) / (stats["hi"] - stats["lo"]), 0, 1)
    tone = ndimage.gaussian_filter(tone, 0.14 * s)
    worn = np.clip(eng._value_noise(np.random.default_rng([seed, 91]), oh, ow, 5, 5)
                   + 0.6 * eng._value_noise(np.random.default_rng([seed, 92]), oh, ow, 2, 2) - 0.35, 0, 1)
    # Fine scratches and nicks, as on Pixlli's own tools
    veins = np.zeros((oh, ow), np.float32)
    if s >= 3:
        for q, (a, b) in enumerate(((whole[0], whole[1]), (-whole[1], whole[0]), (1.0, 0.25))):
            n = _streaks(np.random.default_rng([seed, 60 + q]), oh, ow, a, b, 5.5, 30 - 8 * q)
            veins = np.maximum(veins, np.clip(1 - np.abs(n) / 0.055, 0, 1) * (0.9 - 0.2 * q))
        veins *= np.clip(eng._value_noise(np.random.default_rng([seed, 70]), oh, ow, 18, 18) + 0.35, 0, 1)
    height = (0.50 * bw * profile + 0.60 * s * tone + par("grain_normal") * 1.8 * grain * k - 0.45 * veins * k).astype(np.float32)
    height = np.where(solid, height, 0)
    if sheet:
        # Faces of a model end where the sheet does: no bevel towards clear pixels.
        gx, gy = eng._scharr(np.where(solid, height, ndimage.uniform_filter(height, 3)), False)
    else:
        gx, gy = eng._scharr(ndimage.gaussian_filter(height, 0.6), False)
    gx, gy = gx * 0.62, gy * 0.62

    facet = par("facet") * solid
    facet_shade = 0.0
    if np.any(facet):
        fx, fy = eng._facets(np.random.default_rng([seed, 3]), oh, ow, s * 1.25)
        gx, gy = gx + fx * facet * 0.8, gy + fy * facet * 0.8
        facet_shade = (fx + fy) * facet * 0.16
    nx, ny = -gx, -gy
    inv = 1 / np.sqrt(nx * nx + ny * ny + 1)
    rim = np.clip(1 - (edge - 0.5) / max(1.0, 0.22 * s), 0, 1)
    normal = np.empty((oh, ow, 4), np.uint8)
    normal[..., 0] = np.clip(np.rint(128 + 127 * nx * inv), 0, 255)
    normal[..., 1] = np.clip(np.rint(128 + 127 * ny * inv), 0, 255)
    normal[..., 2] = np.clip(np.rint(255 - par("ao") * rim), 150, 255)
    normal[..., 3] = 255
    normal[~solid] = (128, 128, 255, 255)

    # 4. color: soft light from the top left, a dark seam between parts, worn bright edges
    slope = np.clip((nx + ny) * -inv, -1, 1)
    seam = rim * np.where(sheet, 0.55, 1.0)
    metal = 1.0 if params["f0"] else 0.6
    shine = np.clip(1 - np.abs(edge - 0.42 * bw) / (0.30 * bw), 0, 1) * worn
    shade = (1 + 0.27 * slope - 0.85 * par("crevice") * seam + 2.1 * par("grain_color") * grain * k
             + 0.16 * metal * shine * ~handle + 0.17 * veins * k * ~handle - 0.10 * veins * k * handle + facet_shade)
    albedo = np.empty((oh, ow, 4), np.uint8)
    albedo[..., :3] = np.clip(np.rint(color * shade[..., None]), 0, 255)
    albedo[..., 3] = alpha

    lo, hi = par("smooth", 0), par("smooth", 1)
    gloss = lo + (hi - lo) * (0.20 + 0.45 * tone + 0.25 * profile + 0.22 * grain + 0.12 * shine - 0.18 * rim)
    gloss = np.clip(gloss, lo, hi)
    f0 = np.zeros((oh, ow), np.float32)
    for p, region in ((params, ~handle), (sub, handle)):
        if p is None or not p["f0"]:
            continue
        src = np.dstack([np.clip(color, 0, 255), np.full((oh, ow), 255)]).astype(np.uint8)
        is_metal, alt = eng._metal_mask(src, p["metal_mask"])
        ids = np.full((oh, ow), p["f0"], np.float32)
        if alt is not None:
            ids = np.where(alt > 0, alt, ids)
        f0 = np.where(region & is_metal, ids, f0)
        if p["metal_mask"] != "all":
            gloss = np.where(region & ~is_metal, 55 + (gloss - 55) * 0.5, gloss)
    glow_map = np.full((oh, ow), 255, np.uint8)
    for key, p, region in (("base", params, ~handle), ("sub", sub, handle)):
        if p is None or not p["emit"]:
            continue
        e = p["emit"]
        _, sat, val = eng._hsv(base)
        thr = stats["vthr_" + key]
        lit = (((val >= thr) & (sat >= e["s"])) | (val >= e["white"])) & region & solid
        if lit.any():
            ramp = np.clip((val - thr) / max(1.0, stats["vmax"] - thr), 0, 1)
            glow_map = np.where(lit, np.clip(np.rint(e["floor"] + (e["max"] - e["floor"]) * ramp), 1, 254), glow_map).astype(np.uint8)
    specular = np.empty((oh, ow, 4), np.uint8)
    specular[..., 0] = np.rint(gloss)
    specular[..., 1] = f0
    specular[..., 2] = np.broadcast_to(par("blue"), (oh, ow))
    specular[..., 3] = glow_map
    specular[~solid] = (0, 0, 0, 255)
    return albedo, normal, specular


def process(rgba, namespace, rel_path, spec, target: int, meta, sheet: bool, union=None):
    """Same contract as pixlli_engine.process_texture. union: outline of all layers stacked with this one."""
    import zlib

    h, w = rgba.shape[:2]
    fw, fh, animated = eng._frame_layout(w, h, meta)
    rows, cols = h // fh, w // fw
    if fw < target:
        k = target / fw if animated or fw == fh else max(1, target // min(fw, fh))
        if k != int(k) and not (fw == fh):
            k = max(1, int(k))
        ow, oh = int(round(fw * k)), int(round(fh * k))
    else:
        ow, oh = fw, fh
    _, params, sub = eng.resolve_params(spec, namespace, rel_path, "item", rgba)
    stats = eng._global_stats(rgba, params, sub)
    seed = zlib.crc32(f"{namespace}:{rel_path}".encode())
    out = [np.empty((rows * oh, cols * ow, 4), np.uint8) for _ in range(3)]
    for j in range(rows):
        for i in range(cols):
            cell = (slice(j * fh, (j + 1) * fh), slice(i * fw, (i + 1) * fw))
            maps = render(rgba[cell], ow, oh, params, sub, stats, seed, sheet, None if union is None else union[cell] | (rgba[cell][..., 3] > 8))
            for o, m in zip(out, maps):
                o[j * oh:(j + 1) * oh, i * ow:(i + 1) * ow] = m
    return (*out, dict(frame=(fw, fh), out_frame=(ow, oh), frames=rows * cols, animated=animated))
