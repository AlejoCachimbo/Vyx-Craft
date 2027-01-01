"""Tools and weapons in the style of the Pixlli pack (LabPBR 1.3), piece by piece.

Every original pixel keeps its place and color. What is added:
  1. the pieces of a tool are found first (handle, pommel, guard, blade and its other materials, gem, string) and a
     thin dark seam parts them,
  2. equal neighbors join into one tile with a worn bright rim and dark corners,
  3. each piece has the grain of its material: blotchy metal, wood fibre, cracked crystal, bright twisted string,
  4. blades have a real ground bevel in the normal map, stones are cut and sparkle.
Metal ids, gloss and glow come from the same presets as the rest of the pack.
"""
from __future__ import annotations

import re

import numpy as np
from scipy import ndimage

from scripts.pixlli import pixlli_engine as eng
from scripts.pixlli import tool_heads




def fine_steps(rgb: np.ndarray, part: np.ndarray, solid: np.ndarray, wrap: bool, step: float) -> tuple[np.ndarray, np.ndarray]:
    """For each square of a grid twice as fine: the pixel (y, x) it shows. Every slanted border gets steps of half the size.

    A clear pixel stays clear in all four squares, so gaps never close.
    """
    h, w = part.shape
    yy, xx = np.mgrid[0:h, 0:w]

    def beside(dy, dx):
        y, x = yy + dy, xx + dx
        out = (y < 0) | (y >= h) | (x < 0) | (x >= w)
        y, x = (y % h, x % w) if wrap else (np.clip(y, 0, h - 1), np.clip(x, 0, w - 1))
        on = solid[y, x] & (wrap | ~out)
        return y, x, on, rgb[y, x], part[y, x]

    def same(a, b, step=step):
        return (~a[2] & ~b[2]) | (a[2] & b[2] & (a[4] == b[4]) & (np.abs(a[3] - b[3]).max(-1) < step))

    me, side = beside(0, 0), {d: beside(*d) for d in ((-1, 0), (1, 0), (0, -1), (0, 1))}
    around = [beside(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
    mine = sum(same(me, q).astype(int) for q in around)
    line = {(dy, dx): np.all([same(me, beside(k * dy, k * dx), 2 * step) for k in (1, 2, 3)], 0) for dy, dx in side}
    py, px = np.repeat(np.repeat(yy, 2, 0), 2, 1), np.repeat(np.repeat(xx, 2, 0), 2, 1)
    cuts = {}
    for dy in (-1, 1):
        for dx in (-1, 1):
            v, u = side[dy, 0], side[0, dx]
            change = same(v, u) & ~same(v, side[0, -dx]) & ~same(u, side[-dy, 0]) & ~same(me, u) & solid
            # only corners that stick out are cut, inner ones are not filled: letters and thin lines keep their shape
            change &= sum(same(u, q).astype(int) for q in around) >= mine
            change &= ~(line[-dy, 0] & line[0, -dx])  # the corner of a frame or a plate is no stair
            # the outline: a corner is cut only where the outline goes on as a stair, the end of a bar stays square
            change &= (mine >= 2) | ~u[2]  # a single spot (a letter, a chip) stays a square
            stair = np.any([beside(dy, -k * dx)[2] | beside(-k * dy, dx)[2] for k in (1, 2, 3)], 0)
            change &= stair | u[2]
            cuts[dy, dx] = change, u, change & ~u[2]
    for (dy, dx), (change, u, open_) in cuts.items():
        if dy > 0:  # a line one pixel wide loses only one side
            change = change & ~cuts[-1, -dx][0]
        a, b = np.nonzero(change)
        ty, tx = 2 * a + (dy > 0), 2 * b + (dx > 0)
        if wrap or len(a):
            py[ty, tx], px[ty, tx] = u[0][a, b], u[1][a, b]
            gone = ~u[2][a, b]
            py[ty[gone], tx[gone]] = -1  # clear
    return py, px


def wear(seed: int, h: int, w: int, way: str = "spots") -> np.ndarray:
    """Worn marks on the squares themselves: -1, 0 or 1. way: spots, rows (long flat marks) or columns."""
    rng = np.random.default_rng([seed, 41])
    size = {"spots": (1.6, 1.6), "rows": (1.0, 4.5), "columns": (4.5, 1.0)}[way]
    field = eng._value_noise(rng, h, w, *size) + 0.35 * (rng.random((h, w)) - 0.5)
    low, high = np.percentile(field, (20, 82))
    return np.where(field > high, 1.0, np.where(field < low, -1.0, 0.0)).astype(np.float32)


def double_grid(frame: np.ndarray, part: np.ndarray | None, seed: int, tool: bool = True,
                blunt: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Split every pixel into four squares. Returns (frame, piece map), both twice as large.

    Stairs get twice as many steps of half the size: on the outline, between pieces and between colors. Corners that
    are not part of a stair stay square. The shading gets finer steps too, and each square has a small tone of its own.
    """
    h, w = frame.shape[:2]
    solid = frame[..., 3] > 8
    if part is None:
        part = solid.astype(np.int32)
    rgb = np.where(solid[..., None], frame[..., :3], 0).astype(np.float32)
    wrap = bool(solid.all())  # a block: its sides touch the next one

    def at(dy, dx):  # (color, piece) of the pixel next to each pixel; outside counts as clear
        if wrap:
            return np.roll(rgb, (-dy, -dx), (0, 1)), np.roll(part, (-dy, -dx), (0, 1))
        box = (slice(1 + dy, 1 + dy + h), slice(1 + dx, 1 + dx + w))
        return np.pad(rgb, ((1, 1), (1, 1), (0, 0)))[box], np.pad(np.where(solid, part, 0), 1)[box]

    alike = lambda a, b, limit: (a[1] == b[1]) & (np.abs(a[0] - b[0]).max(-1) < limit)
    here = (rgb, np.where(solid, part, 0))
    yy, xx = np.mgrid[0:2 * h, 0:2 * w]
    y, x = yy // 2, xx // 2
    if not tool:
        py, px = fine_steps(rgb, here[1], solid, wrap, 22)
        gone = py < 0
        big = np.where(gone, 0, here[1][py, px])
        own = rgb[py, px]
        moved = gone | (py != y) | (px != x)
        total, count = own * 6.0, np.full((2 * h, 2 * w), 6.0, np.float32)
        dy, dx = np.where(yy % 2, 1, -1), np.where(xx % 2, 1, -1)
        for sy, sx, weight in ((1, 0, 3.0), (0, 1, 3.0)):  # a middle tone between two soft shades
            b, a = y + dy * sy, x + dx * sx
            ok = np.ones_like(b, bool) if wrap else (b >= 0) & (b < h) & (a >= 0) & (a < w)
            b, a = b % h, a % w
            q = (ok & ~moved & (here[1][b, a] == big)) * weight * np.clip(1.7 - np.abs(rgb[b, a] - own).max(-1) / 34, 0, 1)
            total, count = total + rgb[b, a] * q[..., None], count + q
        art = total / count[..., None]
        out = np.dstack([np.clip(np.rint(art), 0, 255), np.where(gone, 0, frame[..., 3][py, px])]).astype(np.uint8)
        out[big == 0] = 0
        return out, big
    from_x = x.copy()
    # Stairs: the corner that sticks out goes to the color beside it, the inner corner is never filled. This way the
    # steps get finer while nothing gets thicker: clear cuts into the drawing, a dark outline into the light middle.
    light = eng._lum(rgb) + 300.0 * solid
    order = np.pad(light, 1, mode="wrap" if wrap else "constant")
    corners = {}
    for dy in (-1, 1):
        for dx in (-1, 1):
            over, beside, diagonal = at(dy, 0), at(0, dx), at(dy, dx)
            before, after = alike(here, at(dy, -dx), 60), alike(here, at(-dy, dx), 60)
            # tools get slim ends; round things only lose corners in the middle of a stair, or they turn into diamonds
            stair = before | after if tool else before & after
            lower = order[1:-1, 1 + dx:1 + dx + w] < light - 25
            step = 40 if tool else 64  # on other items only strong steps are edges, soft shades stay square
            corners[dy, dx] = alike(over, beside, 48) & ~alike(here, beside, step) & ~alike(here, over, step) & stair \
                & ~alike(here, diagonal, 40) & lower & solid & (True if blunt is None else ~blunt)
    for (dy, dx), cut in corners.items():
        if dy < 0:  # a line one pixel wide loses only one side
            cut = cut & ~corners[1, -dx]
        q = (yy % 2 == (dy > 0)) & (xx % 2 == (dx > 0)) & cut[y, x]
        from_x[q] += dx
    from_x %= w
    big, alpha = here[1][y, from_x], frame[..., 3][y, from_x]
    own = rgb[y, from_x]
    dy, dx = np.where(yy % 2, 1, -1), np.where(xx % 2, 1, -1)
    total, count = own * 6.0, np.full((2 * h, 2 * w), 6.0, np.float32)
    for sy, sx, weight in ((1, 0, 3.0), (0, 1, 3.0), (1, 1, 1.5)):
        b, a = y + dy * sy, x + dx * sx
        ok = np.ones_like(b, bool) if wrap else (b >= 0) & (b < h) & (a >= 0) & (a < w)
        b, a = b % h, a % w
        diff = np.abs(rgb[b, a] - own).max(-1)  # strong steps (outline, glint, another color) stay hard
        q = (ok & (here[1][b, a] == big)) * weight * np.clip(1.7 - diff / 34, 0, 1)
        total, count = total + rgb[b, a] * q[..., None], count + q
    tone = np.random.default_rng([seed, 21]).random((2 * h, 2 * w), dtype=np.float32) - 0.5
    fine = np.clip(total / count[..., None] * (1 + (0.0 if wrap else 0.15 if tool else 0.04) * tone[..., None]), 0, 255)
    out = np.dstack([np.rint(fine), alpha]).astype(np.uint8)
    out[big == 0] = 0
    return out, big


CHIPS = re.compile(r"cookie|brownie|biscuit")  # dark chips in quiet dough
HEAD = 10 ** 6  # number of all head pieces together


def _strips(part: np.ndarray, grid: float, pick: np.ndarray, solid: np.ndarray) -> None:
    """Draw blades, shafts and strings that run at 45 degrees as strips of one width, so their steps are all the same.

    Changes pick, the pixel (y, x) that each square shows. A square that becomes clear points to a clear pixel.
    """
    h, w = part.shape
    n = pick.shape[0]
    clear = np.argwhere(~solid)
    if h != w or pick.shape[1] != n or not len(clear):
        return
    ys, xs = np.mgrid[0:h, 0:w]
    sy, sx = np.mgrid[0:n, 0:n]
    base = pick.copy()
    owner = np.where(solid[base[..., 0], base[..., 1]], part[base[..., 0], base[..., 1]], -1)
    for i in np.unique(part[part > 0]):
        mine = part == i
        if mine.sum() < 4:
            continue
        for turn in (1, -1):  # up to the right, down to the right
            flip = (lambda q, size: size - 1 - q) if turn == 1 else (lambda q, size: q)
            across, along = xs - flip(ys, h), xs + flip(ys, h)
            number, amount = np.unique(across[mine], return_counts=True)
            main = number[amount >= 0.55 * amount.max()]
            lo, hi = int(main.min()), int(main.max())
            body = mine & (across >= lo) & (across <= hi)
            group, _ = ndimage.label(body, AROUND)  # one piece of it: an outline further up is something else
            body = group == np.bincount(group[body]).argmax()
            first, last = int(along[body].min()), int(along[body].max())
            size = hi - lo + 1
            cells = (across >= lo) & (across <= hi) & (along >= first) & (along <= last)
            if (last - first + 1) < (2.4 if i == HEAD else 1.8) * size or last - first < 5 or body.sum() < 0.8 * cells.sum() or body.sum() < (0.75 if i == HEAD else 0.6) * mine.sum():
                continue
            wide = size if size <= 3 else int(round(size * grid - 0.01))  # shafts and strings stay slim
            left = int(np.floor((lo + hi) / 2 * grid - (wide - 1) / 2 + 0.5))
            new_across, new_along = sx - flip(sy, n), sx + flip(sy, n)
            start, stop = (first + 1) * grid - 1, (last + 1) * grid - 1
            inside = (new_across >= left) & (new_across < left + wide) & (new_along >= start - 0.6) & (new_along <= stop + 0.6)
            shown = body[base[..., 0], base[..., 1]] & (owner == i)
            before = pick.copy()
            for a, b in np.argwhere(shown & ~inside & (new_along <= stop)):
                around = pick[max(0, a - 1):a + 2, max(0, b - 1):b + 2].reshape(-1, 2)
                free = [c for c in around if not solid[c[0], c[1]]]
                other = [c for c in around if solid[c[0], c[1]] and part[c[0], c[1]] != i]
                edge = a in (0, n - 1) or b in (0, n - 1)
                pick[a, b] = free[0] if free else clear[0] if edge or not other else other[0]
            step = (new_across - left) / max(1, wide - 1) * (size - 1)
            for a, b in np.argwhere(inside & ((owner == i) | (owner == -1))):
                source = np.argwhere(body & (across == lo + int(step[a, b] + 0.5)))
                if len(source):
                    far = np.abs((along[source[:, 0], source[:, 1]] + 1) * grid - 1 - new_along[a, b])
                    pick[a, b] = source[far.argmin()]
            # a gap that would close: this piece is no plain strip, leave it as it was drawn
            full = np.ones((h, w), bool)
            np.logical_and.at(full, (base[..., 0], base[..., 1]), solid[pick[..., 0], pick[..., 1]])
            if (full & ~solid).sum() > 1:
                pick[:] = before
            break


def finer_grid(frame: np.ndarray, part: np.ndarray, seed: int, grid: float, tool: bool = True,
               blunt: np.ndarray | None = None, joined: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Redraw a frame with grid times as many squares along each side (above 1, up to 2). blunt: pixels that keep all corners.
    joined: number of each blade (with its outline), shaft and string, 0 elsewhere.

    Clear gaps stay clear and lines one pixel wide stay whole.
    """
    if grid == 1:
        return frame.copy(), np.where(frame[..., 3] > 8, part, 0)
    if grid == 2:
        return double_grid(frame, part, seed, tool, blunt)
    # Each pixel owns at least one square; a square that lies half on two pixels has to be given to one of them.
    h, w = part.shape
    solid = frame[..., 3] > 8
    part = np.where(solid, part, 0)
    rgb = np.where(solid[..., None], frame[..., :3], 0).astype(np.float32)
    lum = eng._lum(rgb)
    nh, nw = int(round(h * grid)), int(round(w * grid))

    def pixels(n, size):  # first and last pixel under each square
        a, b = np.arange(n) * size / n, (np.arange(n) + 1) * size / n
        first, last = np.floor(a + 1e-6).astype(int), np.ceil(b - 1e-6).astype(int) - 1
        share = (first + 1 - a) * n / size
        return np.where((first != last) & (share <= 0.26), last, first), np.where((first != last) & (share >= 0.74), first, last)

    (r0, r1), (c0, c1) = pixels(nh, h), pixels(nw, w)
    (y0, x0), (y1, x1) = np.meshgrid(r0, c0, indexing="ij"), np.meshgrid(r1, c1, indexing="ij")
    pick = np.stack([y0, x0], -1).astype(np.int32)
    at = lambda y, x: int(part[y, x]) if 0 <= y < h and 0 <= x < w else 0
    firm = solid & (False if blunt is None else blunt)
    rim = solid & ~ndimage.binary_erosion(np.pad(solid, 1), ndimage.generate_binary_structure(2, 1))[1:-1, 1:-1]

    def thin(c, dy, dx):  # one pixel wide between two other pieces
        return at(c[0] + dy, c[1] + dx) not in (0, part[c]) and at(c[0] - dy, c[1] - dx) not in (0, part[c])

    for a, b in zip(*np.nonzero((y0 != y1) | (x0 != x1))):
        p, q = (y0[a, b], x0[a, b]), (y1[a, b], x1[a, b])
        if p[0] != q[0] and p[1] != q[1]:  # four pixels meet
            four = [p, (p[0], q[1]), (q[0], p[1]), q]
            on = sorted((c for c in four if solid[c]), key=lambda c: lum[c])
            slim = [c for c in on if thin(c, 0, 1) != thin(c, 1, 0)] if len(on) == 4 and len({int(part[c]) for c in on}) > 1 else []
            stairs = len(on) == 2 and on[0][0] != on[1][0] and on[0][1] != on[1][1]
            hard = [c for c in on if firm[c]]
            if slim:  # a needle or a string
                pick[a, b] = slim[0]
            elif stairs or len(on) >= 3:
                pick[a, b] = on[(len(on) - 1) // 2]
            elif hard:
                pick[a, b] = hard[0]
            else:
                pick[a, b] = next((c for c in four if not solid[c]), p)
            continue
        dy, dx = q[0] - p[0], q[1] - p[1]
        if solid[p] != solid[q]:  # an edge: the drawing gives way, unless it is only one pixel wide there
            full, clear = (p, q) if solid[p] else (q, p)
            sign = 1 if full == q else -1
            pick[a, b] = clear if at(full[0] + sign * dy, full[1] + sign * dx) and not firm[full] else full
        elif part[p] != part[q] and thin(p, dy, dx) != thin(q, dy, dx):  # a needle or a string keeps its width
            pick[a, b] = p if thin(p, dy, dx) else q
        else:
            # an outline is one square thick everywhere, other steps go to the darker side
            pick[a, b] = (p if lum[p] >= lum[q] else q) if tool and rim[p] != rim[q] else p if lum[p] <= lum[q] else q
    if joined is not None:
        _strips(np.where(solid, joined, 0), grid, pick, solid)
    out = frame[pick[..., 0], pick[..., 1]].copy()
    owner = part[pick[..., 0], pick[..., 1]].copy()
    tone = np.random.default_rng([seed, 21]).random((nh, nw), dtype=np.float32) - 0.5
    out[..., :3] = np.clip(np.rint(out[..., :3] * (1 + 0.10 * tone[..., None])), 0, 255)
    out[owner == 0] = 0
    return out, owner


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


def _merge_shades(mat: np.ndarray, rgb: np.ndarray) -> np.ndarray:
    """Join materials that are only lighter or darker shades of one hue. mat: material of each pixel, 0 = clear."""
    ids = [i for i in np.unique(mat) if i]
    hue, sat, val, cast = {}, {}, {}, {}
    for i in ids:
        m = rgb[mat == i]
        c = m[np.argsort(eng._lum(m))[len(m) // 2:]].mean(0)  # the lighter half: dark shades have no clear hue
        hi, lo = float(c.max()), float(c.min())
        cast[i] = c - c.mean()
        hue[i], sat[i], val[i] = float(eng._hsv(c[None, None])[0][0, 0]), (hi - lo) / max(hi, 1), hi
    out = mat.copy()
    size = {i: int((mat == i).sum()) for i in ids}
    for i in sorted(ids, key=lambda k: size[k]):
        area = out == i
        around = out[ndimage.binary_dilation(area) & ~area & (out > 0)]
        best = None
        for j in np.unique(around):
            d = abs(hue[i] - hue[j]) % 360
            d = min(d, 360 - d)
            near_cast = np.abs(cast[i] - cast[j]).sum() < 42 and max(sat[i], sat[j]) < 0.45
            # a white glint on a bright blade
            near_cast |= val[i] > 225 and val[j] > 225 and sat[i] < 0.35 and size[i] < size[j]
            if near_cast or (sat[i] >= 0.2 and sat[j] >= 0.2 and d < (24 if min(val[i], val[j]) > 185 else 15)) or (val[i] < 50 and size[i] < 6):
                n = int((around == j).sum())
                if best is None or n > best[0]:
                    best = (n, j)
        if best:
            out[area] = best[1]
    return out


NOT_A_SWORD = re.compile(r"(axe|pick|hammer|shovel|spade|hoe|mace|scythe|sickle|staff|wand|rod|bow|spear|lance|halberd|glaive"
                         r"|trident|javelin|pike|arrow|gun|rifle|pistol|shield|wrench|shears|paxel|mattock|drill|saw|chakram|whip)")
ORB = re.compile(r"pearl|orb|(ender|end|chorus|spider)_?eye|eye_of|bubble|glass|lens|marble")
AROUND = np.ones((3, 3), bool)


def _alike(a: np.ndarray, b: np.ndarray, limit: float) -> bool:
    """Same color cast (difference from gray), so only the brightness differs."""
    return float(np.abs((a - a.mean()) - (b - b.mean())).sum()) < limit


def _find_string(opaque: np.ndarray, rgb: np.ndarray, unit: float) -> np.ndarray:
    """The string of a bow or crossbow: long one-pixel lines without much color, or on the open side of the bow."""
    h, w = opaque.shape
    thick = ndimage.binary_opening(opaque, np.ones((2, 2)))
    thin = opaque & ~thick
    lum = eng._lum(rgb)
    span = rgb.max(-1) - rgb.min(-1)
    yy, xx = np.mgrid[0:h, 0:w]
    open_side = xx + yy
    middle = open_side[opaque].mean()
    out = np.zeros_like(opaque)
    labels, n = ndimage.label(thin, AROUND)
    for i in range(1, n + 1):
        area = labels == i
        # split by color: the string often touches the limbs
        pale = area & (span < 60) & (lum > 75)
        for cand in (pale, area):
            pieces, m = ndimage.label(cand, AROUND)
            for k in range(1, m + 1):
                q = pieces == k
                y, x = np.nonzero(q)
                length = max(np.ptp(y), np.ptp(x)) + 1
                if length >= 4 * unit and q.sum() < 2.1 * length and open_side[q].mean() > middle - 0.5 * unit \
                        and (cand is pale or rgb[q].std(0).max() < 34):
                    out |= q
            if out[area].any():
                break
    return out


def _parts(opaque: np.ndarray, mat: np.ndarray, rgb: np.ndarray, brown: np.ndarray, name: str = ""):
    """Find the pieces of a drawn tool. Returns (piece id per pixel, {id: role}); 0 = clear.

    Roles: handle, pommel, guard, head, gem, string. Tools are drawn from the bottom left (handle) to the top right
    (head), so place and width along that diagonal tell the pieces apart even when they share one color. Inside a head,
    another material (an inlay, a golden edge, a dark core) is a piece of its own.
    """
    h, w = opaque.shape
    unit = w / 16
    mat = _merge_shades(mat, rgb)
    HANDLE, POMMEL, GUARD, STRING, HEAD = 1, 2, 3, 4, 0
    zone = np.zeros((h, w), np.int32)
    yy, xx = np.mgrid[0:h, 0:w]
    along, across = xx + (h - 1 - yy), xx - (h - 1 - yy)
    bow = "bow" in name
    if bow:
        zone[_find_string(opaque, rgb, unit)] = STRING
    body = opaque & (zone == 0)
    used = np.nonzero(np.bincount(along[body], minlength=2 * w))[0] if body.any() else np.array([0])
    a, b = int(used[0]), int(used[-1])
    size = b - a + 1
    start = body & (along < a + 0.3 * size)
    diagonal = h == w and w >= 16 and size > 1.2 * w and (start & (np.abs(across) > 0.24 * w)).sum() < 0.12 * start.sum() + 1
    if diagonal and not bow:
        # half width of the drawing on both sides of the diagonal
        reach = np.zeros(2 * w, np.float32)
        np.maximum.at(reach, along[body], np.abs(across[body]).astype(np.float32))
        reach = np.maximum(reach, np.concatenate([reach[1:], [np.float32(0)]]))
        width = np.bincount(along[body], minlength=2 * w).astype(np.float32)
        width[:-1] = (width[:-1] + width[1:]) / 2
        thin = 2.1 * unit if w <= 16 else 1.9 * unit
        end = None
        if not NOT_A_SWORD.search(name):
            tail = np.arange(int(a + 0.62 * size), b + 1)
            blade = float(np.median(reach[tail]))
            lo, hi = int(a + 0.14 * size), int(a + 0.62 * size)
            peak = lo + int(reach[lo:hi].argmax())
            if reach[peak] >= max(1.3 * blade + unit, 3 * unit):
                edge = blade + 0.75 * unit
                first, last = peak, peak
                while first > lo and reach[first - 1] > edge:
                    first -= 1
                while last < hi and reach[last + 1] > edge:
                    last += 1
                arms = body & (along >= first) & (along <= last) & (np.abs(across) > edge)
                line = along[arms].mean() if arms.any() else peak
                if last - first < 0.42 * size:
                    low = int(np.floor(min(first, line - unit)))
                    # the bar runs straight across; the blade starts right behind it
                    zone[body & (along >= low) & (along <= line + 1.0 * unit)] = GUARD
                    zone[arms] = GUARD
                    end = low
        if end is None:
            top = mat[body & (along > a + 0.72 * size)]
            head = int(np.bincount(top).argmax()) if len(top) else 0
            d = a
            while d < a + 3 * unit and width[d] > thin:
                d += 1
            grip0 = d
            begin = mat[body & (along >= grip0) & (along < grip0 + 2 * unit)]
            same = len(begin) and (begin == head).mean() > 0.6  # handle and head in one color
            while d < b and width[d] <= thin:
                here = mat[body & (along == d)]
                if d > grip0 + 2 * unit and head and not same and len(here) and (here == head).mean() > 0.6:
                    break
                d += 1
            if d - grip0 >= 3 * unit and d - a < 0.85 * size:
                end = d
                # The rest of the shaft can run on behind or beside the head: same material, not that of the head.
                shaft = np.bincount(mat[body & (along >= grip0) & (along < d)]).argmax()
                if shaft != head:
                    zone[body & (mat == shaft)] = HANDLE
        if end is not None:
            under = body & (along < end) & (zone != GUARD)
            zone[under] = HANDLE
            # the knob at the end: wider than the grip, or another material
            grip = under & (along >= a + 3 * unit)
            if grip.any():
                own = np.bincount(mat[grip]).argmax()
                knob = under & (along < a + 3.2 * unit)
                usual = float(np.median(width[int(a + 3 * unit):max(end, int(a + 3 * unit) + 1)]))
                if (mat[knob] != own).mean() > 0.6 or width[a:int(a + 3 * unit)].max() > 1.45 * usual:
                    cut = int(a + 3 * unit)
                    while cut > a + unit and width[cut - 1] <= 1.15 * usual and (mat[under & (along == cut - 1)] == own).all():
                        cut -= 1
                    zone[under & (along < cut)] = POMMEL
    if not (zone == HANDLE).any() and not bow:
        zone[brown & (zone == 0)] = HANDLE
    elif bow and brown.any():
        zone[brown & (zone == 0)] = HANDLE

    # a head can hold two materials of one hue: a dark core with bright edges
    core = np.zeros((h, w), np.int32)
    lum = eng._lum(rgb)
    inner = ndimage.binary_erosion(np.pad(opaque, 1), ndimage.generate_binary_structure(2, 1))[1:-1, 1:-1]
    for m in np.unique(mat[(zone == HEAD) & opaque]):
        area = (zone == HEAD) & (mat == m) & inner
        if area.sum() < 14 * unit:
            continue
        v = lum[area]
        cut = (np.percentile(v, 12) + np.percentile(v, 88)) / 2
        lo, hi = v[v < cut], v[v >= cut]
        if min(len(lo), len(hi)) < 0.22 * len(v) or hi.mean() - lo.mean() < 62:
            continue
        good = True
        for side in (area & (lum < cut), area & (lum >= cut)):
            pieces, n = ndimage.label(side)  # joined by whole sides only: a checker pattern is shading, not a core
            good &= n > 0 and np.bincount(pieces[pieces > 0]).max() > 0.55 * side.sum()
        if good:
            core[area & (lum >= cut)] = 1
    group = np.where(zone == GUARD, 0, mat)  # shades of one guard stay together unless they are another material
    guard = (zone == GUARD) & opaque
    if guard.any():
        main = np.bincount(mat[guard]).argmax()
        other = guard & (mat != main)
        base = np.median(rgb[guard & (mat == main)], 0)
        for m in np.unique(mat[other]):
            q = other & (mat == m)
            if not _alike(np.median(rgb[q], 0), base, 60):
                group[q] = m
    group = np.where(zone == STRING, 0, group)
    key = np.where(opaque, 1 + zone * 100000 + group * 10 + core, 0)
    _, part = np.unique(np.concatenate([[0], key.ravel()]), return_inverse=True)
    part = part[1:].reshape(h, w).astype(np.int32)
    names = {HANDLE: "handle", POMMEL: "pommel", GUARD: "guard", STRING: "string", HEAD: "head"}
    roles = {int(i): names[int(np.bincount(zone[part == i]).argmax())] for i in np.unique(part) if i}

    # small pieces: cut stones, details in a color of their own, or stray shades
    _, sat, val = eng._hsv(rgb)
    total, fresh = int(opaque.sum()), int(part.max()) + 1
    for i in list(roles):
        if roles[i] == "string":
            continue
        pieces, n = ndimage.label(part == i, AROUND)
        for k in range(1, n + 1):
            piece = pieces == k
            count = int(piece.sum())
            if count > 0.16 * total and count >= 2.2 * unit * unit:
                continue
            ring = ndimage.binary_dilation(piece, AROUND) & ~piece
            inside = (opaque & ring).sum() / max(1, ring.sum())
            near = part[ring & opaque]
            near = near[near != i]
            if not len(near):
                continue
            host = int(np.bincount(near).argmax())
            own, other = rgb[piece].mean(0), np.median(rgb[part == host], 0)
            turn = abs(float(eng._hsv(own[None, None])[0][0, 0]) - float(eng._hsv(other[None, None])[0][0, 0])) % 360
            differs = not _alike(own, other, 70) and min(turn, 360 - turn) >= 24
            y, x = np.nonzero(piece)
            box = (np.ptp(y) + 1, np.ptp(x) + 1)
            pearl = sat[piece].mean() < 0.3 and float(np.median(lum[piece])) - float(np.median(lum[part == host])) > 90
            if count < 0.13 * total and n <= 3 and inside > 0.8 and max(box) <= 5 * unit and max(box) <= 1.7 * min(box) \
                    and count > 0.6 * box[0] * box[1] and val[piece].max() > 120 \
                    and ((differs and sat[piece].mean() > 0.4) or (pearl and count >= 3 * unit * unit)):
                part[piece] = fresh
                roles[fresh] = "gem"
                fresh += 1
            elif count < 2.2 * unit * unit and inside > 0.5 and not differs and roles[host] not in ("string", "gem"):
                part[piece] = host
    return part, {i: r for i, r in roles.items() if (part == i).any()}


def _material_map(color, base, gloss, handle, solid, params, sub, stats) -> np.ndarray:
    """LabPBR specular map: gloss, metal, scattering, glow."""
    oh, ow = solid.shape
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
    specular[..., 2] = np.where(handle, sub["blue"], params["blue"]) if sub else params["blue"]
    specular[..., 3] = glow_map
    specular[~solid] = (0, 0, 0, 255)
    return specular


def _grain_of(kind: str, crystal: bool, rng, h: int, w: int, s: float) -> tuple[np.ndarray, np.ndarray]:
    """(brightness, height) of a material's surface, both around 0. Brightness has a spread of about 1."""
    fine = eng._value_noise(rng, h, w, 1, 1)
    mid = eng._value_noise(rng, h, w, 0.45 * s + 0.6, 0.45 * s + 0.6)
    big = eng._value_noise(rng, h, w, 1.6 * s, 1.6 * s)
    if crystal:  # light cracks and cloudy planes
        d1, d2, ident, n = eng._voronoi(rng, h, w, max(4.0, 2.1 * s))
        crack = np.clip(1 - (d2 - d1) / 0.9, 0, 1)
        plane = (rng.random(n, dtype=np.float32) - 0.5)[ident]
        g = 1.7 * plane + 0.8 * crack + 0.5 * fine
        rough = 0.5 * crack
    elif kind.startswith("wood"):
        fibre = eng._value_noise(rng, h, w, 1, 1.3 * s)
        g = fibre + 0.5 * eng._value_noise(rng, h, w, 1, 2) + 0.35 * big
        rough = fibre
    elif kind == "brushed":  # blotchy worn metal with small pits and scratches
        pits = np.clip(-eng._value_noise(rng, h, w, 1.4, 1.4) - 0.45, 0, 1)
        scratch = np.clip(eng._value_noise(rng, h, w, 1, 3.2) - 0.35, 0, 1)
        g = 0.8 * mid + 0.6 * big + 0.55 * fine - 1.5 * pits + 0.8 * scratch
        rough = 0.4 * mid - pits
    else:
        g = eng._grain(kind if kind != "none" else "fine", rng, h, w, s) + 0.5 * mid + 0.4 * fine
        rough = g
    return (g - g.mean()) / max(float(g.std()), 1e-3), np.clip(rough, -1, 1)


def _flow(region: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Shape of a piece: (angle its length runs in, depth from its edge, and the direction to its middle as x, y)."""
    depth = ndimage.distance_transform_edt(np.pad(region, 1))[1:-1, 1:-1].astype(np.float32)
    gy, gx = np.gradient(ndimage.gaussian_filter(np.pad(depth, 4), 0.8))
    blur = lambda q: ndimage.gaussian_filter(q, 2.2)
    xx, yy, xy = blur(gx * gx), blur(gy * gy), blur(gx * gy)
    cut = (slice(4, -4), slice(4, -4))
    angle = (0.5 * np.arctan2(2 * xy, xx - yy) + np.pi / 2)[cut]
    size = np.maximum(np.hypot(gx, gy), 0.12)
    return angle.astype(np.float32), depth, (gx / size)[cut], (gy / size)[cut]


def _along(noise: np.ndarray, angle: np.ndarray, length: float) -> np.ndarray:
    """Stretch noise along the angle of each texel, so the grain follows the shape."""
    h, w = noise.shape
    yy, xx = np.mgrid[0:h, 0:w]
    c, d = np.cos(angle), np.sin(angle)
    k = 1 / np.maximum(np.abs(c), np.abs(d))  # one texel per step
    total, reach = noise.copy(), max(1, int(round(length)))
    for i in range(1, reach + 1):
        for j in (-i, i):
            total += noise[np.rint(yy + j * d * k).astype(int) % h, np.rint(xx + j * c * k).astype(int) % w]
    return total / np.sqrt(2 * reach + 1)


def _surface(kind: str, crystal: bool, rng, angle: np.ndarray, region: np.ndarray, px: float) -> tuple[np.ndarray, np.ndarray]:
    """Like _grain_of, but laid along the piece. angle: per texel; px: texels per original pixel."""
    h, w = angle.shape
    white = rng.random((h, w), dtype=np.float32) - 0.5
    spots = eng._value_noise(rng, h, w, 0.4 * px + 0.6, 0.4 * px + 0.6)
    if crystal:  # long planes that run along the piece, with light cracks between them
        a = angle[region]
        mid = 0.5 * np.arctan2(np.sin(2 * a).mean(), np.cos(2 * a).mean())
        d1, d2, ident, n = eng._voronoi(rng, 2 * h, 2 * w, max(3.0, 0.62 * px))
        yy, xx = np.mgrid[0:h, 0:w]
        u, v = xx * np.cos(mid) + yy * np.sin(mid), yy * np.cos(mid) - xx * np.sin(mid)
        iy, ix = np.rint(v).astype(int) % (2 * h), np.rint(u / 2.6).astype(int) % (2 * w)
        crack = np.clip(1 - (d2 - d1)[iy, ix] / 0.8, 0, 1)
        g = 2.2 * (rng.random(n, dtype=np.float32) - 0.5)[ident[iy, ix]] + 0.9 * crack + 0.4 * white
        rough = 0.6 * crack
    elif kind.startswith("wood"):
        fibre = _along(white, angle, 1.6 * px)
        fibre /= max(float(fibre.std()), 1e-3)
        g, rough = fibre + 0.35 * spots, 0.8 * fibre
    else:  # metal and stone: polishing marks along the piece, small dents
        marks = _along(white, angle, (0.9 if kind == "brushed" else 0.35) * px)
        marks /= max(float(marks.std()), 1e-3)
        dents = np.clip(-spots - 0.5, 0, 1)
        g, rough = 0.8 * marks + 0.8 * spots - 1.6 * dents, 0.35 * marks - dents
    return (g - g[region].mean()) / max(float(g[region].std()), 1e-3), np.clip(rough, -1, 1)


KINDS = (("pick", re.compile(r"pick|mattock")), ("shovel", re.compile(r"shovel|spade")), ("hoe", re.compile(r"hoe|scythe|sickle")),
         ("hammer", re.compile(r"hammer|mace|maul")), ("axe", re.compile(r"(?<!pick)axe")),
         ("sword", re.compile(r"sword|katana|dagger|knife|sab(er|re)|rapier|blade|machete|cutlass")))


def _forge(kind, rgb, head, handle, guard, outer, depth, inx, iny, unit, crystal, seed):
    """Work a plain head into what it is: (colors, brightness, edge). unit: squares per original pixel.

    sword: two ground edges, two planes and a groove. pickaxe: a ridge, polished points and a socket for the shaft.
    axe: a dark cheek and a honed edge on the side away from the shaft. shovel: a dished blade with a rib. hoe: one edge.
    """
    h, w = head.shape
    yy, xx = np.mgrid[0:h, 0:w]
    across, along = xx - (h - 1 - yy), xx + (h - 1 - yy)
    core = head & ~outer
    factor, edge = np.ones((h, w), np.float32), np.zeros((h, w), bool)
    # the drawn shades are replaced by one that changes slowly, or old and new light would mix
    blur = lambda q: ndimage.gaussian_filter(q, 1.6 * unit)
    lum = eng._lum(rgb)
    metal = core & (lum > 0.62 * np.percentile(lum[core], 70)) if core.any() else core
    if not metal.any():
        return rgb, factor, edge
    # a pale glint takes the color of the rest: gold stays gold
    span = rgb.max(-1) - rgb.min(-1)
    rich = metal & (span >= np.percentile(span[metal], 60))
    if np.median(span[rich]) > 60:
        hue = np.median(rgb[rich], 0)
        pale = metal & (span < 0.6 * np.median(span[rich]))
        rgb = np.where(pale[..., None], 0.35 * rgb + 0.65 * hue * (lum / max(eng._lum(hue[None])[0], 1))[..., None], rgb)
    weight = np.maximum(blur(metal.astype(np.float32)), 1e-4)
    core = metal
    even = np.dstack([blur(np.where(metal, rgb[..., c], 0).astype(np.float32)) / weight for c in range(3)])
    rgb = np.where(core[..., None], 0.90 * even + 0.10 * rgb, rgb)
    rng = np.random.default_rng([seed, 31])
    if crystal:  # long cut planes that meet at an angle
        plane = ((along + np.abs(across) * (1 if kind == "sword" else 0.5)) // (2.6 * unit)).astype(int) % 3
        factor *= np.choose(plane, [1.10, 0.96, 0.84])
    else:  # worn patches, a few squares wide
        spots = eng._value_noise(rng, h, w, 1.9 * unit, 1.9 * unit)
        factor *= np.select([spots > 0.30, spots < -0.30], [1.03, 0.95] if kind == "shovel" or np.median(span[rich]) > 60 else [1.07, 0.89], 1.0)
    wear, factor = factor, np.ones((h, w), np.float32)
    shaft = float(np.median(across[handle])) if handle.any() else 0.0
    if kind == "sword":
        center = float(np.median(across[core]))
        side = across - center
        half = np.abs(side[core]).max()
        factor[core] = np.where(side[core] < 0, 1.02, 0.82)  # the planes left and right of the middle
        first, last = along[core].min(), along[core].max()
        groove = core & (side >= -0.6) & (side <= 1.1) & (along > first + 1.5 * unit) & (along < last - 5.5 * unit)
        factor[groove] = 0.70
        lit = core & (side < -0.6) & (side >= -1.7) & (along > first + 1.5 * unit) & (along < last - 5.5 * unit)
        factor[lit] = 1.06
        edge = core & (np.abs(side) > half - 1.4)
        factor[edge & (side < 0)] = 1.18
        factor[edge & (side >= 0)] = 0.98
        return rgb, factor * wear, edge
    offset = np.abs(across - shaft)
    ridge = core & (depth >= ndimage.maximum_filter(np.where(head, depth, 0), 3) - 0.05)
    light = -(inx + iny) / 1.414  # -1: the side that looks to the top left
    if kind in ("pick", "hoe"):
        factor[core] = np.where(light[core] < -0.15, 1.12, np.where(light[core] > 0.15, 0.82, 1.0))
        if kind == "pick":
            factor[ridge] = 1.20
        socket = core & (offset <= 1.7 * unit) if handle.any() else core & False
        factor[socket] *= 0.86
        rim = head & (offset > 1.7 * unit) & (offset <= 1.7 * unit + 1.2) & handle.any()
        factor[rim] *= 0.60
        reach = np.abs(across - shaft)
        far = reach[core].max()
        tip = core & (reach > 0.74 * far)  # freshly ground points
        factor[tip] *= 1.16
        factor[core & (reach > 0.74 * far - 1.2) & ~tip] *= 0.74
        edge = tip
        if kind == "hoe":
            edge = core & (iny < -0.35) & (depth <= 2.3) & ~socket
            factor[edge] = 1.32
    elif kind in ("axe", "hammer"):
        left = head & (across < shaft - 1.2 * unit)
        right = head & (across > shaft + 1.2 * unit)
        blade, away = (left, 1.0) if left.sum() >= right.sum() else (right, -1.0)
        inward = (inx + iny) / 1.414 * away  # 1 where the shape opens towards the shaft
        factor[core] = 0.86
        factor[core & ~blade] = 0.94
        if kind == "axe":
            edge = core & blade & (inward > 0.25) & (depth <= 1.1 * unit + 1.0)
            factor[edge] = 1.28
            step = core & blade & ~edge & ndimage.binary_dilation(edge, AROUND)
            factor[step] = 0.66
        else:
            edge = core & (offset > 0.72 * offset[core].max())
            factor[edge] = 1.15
        socket = core & (offset <= 1.1 * unit)
        factor[socket] *= 1.10
    elif kind == "shovel":
        first, last = along[core].min(), along[core].max()
        side = across - np.median(across[core])
        rib = core & (side >= -0.6) & (side <= 1.1) & (along < first + 0.62 * (last - first))
        factor[core] = np.where(side < 0, 1.0, 0.80)[core]
        factor[rib] = 1.14
        factor[head & (along <= first + 1.5 * unit)] = 0.58  # the socket that holds the shaft
        edge = core & (depth <= 2.05) & ((-inx + iny) / 1.414 > 0.35)
        factor[edge] = 1.18
    return rgb, factor * wear, edge


def _sharpen(art, part, zone, times: int) -> None:
    """Take the corners off the end of a piece until it is a point, and draw its dark edge again (changes the arrays)."""
    cross = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]])
    tone = eng._lum(art[..., :3].astype(np.float32))
    inside = zone & (part > 0)
    if inside.sum() < 6:
        return
    dark = np.median(art[inside][tone[inside] <= np.percentile(tone[inside], 25)], 0)
    for _ in range(times):
        full = np.pad(part > 0, 1)
        up, down, left, right = full[:-2, 1:-1], full[2:, 1:-1], full[1:-1, :-2], full[1:-1, 2:]
        gone = zone & (part > 0) & (up != down) & (left != right)
        art[gone], part[gone] = 0, 0
    full = np.pad(part > 0, 1)
    open_side = ndimage.convolve(full.astype(int), cross)[1:-1, 1:-1] < 4
    edge = zone & (part > 0) & open_side & (tone > 1.5 * eng._lum(dark[None, :3])[0])
    art[edge, :3] = dark[:3]


def _break_chips(art, part, seed) -> None:
    """Chocolate breaks into lumps: every chip loses a corner and gets a square somewhere else (changes the arrays)."""
    rng = np.random.default_rng([seed, 51])
    on = part > 0
    lum = eng._lum(art[..., :3].astype(np.float32))
    inner = ndimage.binary_erosion(np.pad(on, 1), AROUND, iterations=2)[1:-1, 1:-1]
    usual = np.median(lum[on])
    group, n = ndimage.label(inner & (lum < 0.55 * usual))
    dough = inner & (lum > 0.8 * usual)
    for i in range(1, n + 1):
        chip = group == i
        size = int(chip.sum())
        if not 5 <= size <= 14:
            continue
        full = np.pad(chip, 1).astype(int)
        beside = full[:-2, 1:-1] + full[2:, 1:-1] + full[1:-1, :-2] + full[1:-1, 2:]
        round_ = ndimage.binary_dilation(chip, ndimage.generate_binary_structure(2, 1)) & dough
        for q, source in ((chip & (beside == 2), round_), (round_ & (np.roll(chip, 1, 0) | np.roll(chip, -1, 1)), chip)):
            spots, other = np.argwhere(q), np.argwhere(source)
            if len(spots) and len(other):
                for y, x in spots[rng.permutation(len(spots))[:2 if size >= 8 else 1]]:
                    b, a = other[np.abs(other - (y, x)).sum(1).argmin()]
                    art[y, x], part[y, x] = art[b, a], part[b, a]
    # no letters: a thin bar gets a square at its side, a notch is filled
    group, n = ndimage.label(inner & (eng._lum(art[..., :3].astype(np.float32)) < 0.55 * usual))
    for i, box in enumerate(ndimage.find_objects(group), 1):
        h, w = (s.stop - s.start for s in box)
        chip = group == i
        if min(h, w) == 1 and max(h, w) >= 3:
            spots = np.argwhere(chip)[1:-1]
            q = np.zeros_like(chip)
            for y, x in spots:
                q[y + (h == 1), x + (w == 1)] = True
            q[tuple(np.argwhere(chip)[0])] = False
        else:
            full = np.pad(chip, 1).astype(int)
            q = full[:-2, 1:-1] + full[2:, 1:-1] + full[1:-1, :-2] + full[1:-1, 2:] >= 3
        b, a = np.argwhere(chip)[0]
        q &= ~chip & on
        art[q], part[q] = art[b, a], part[b, a]
    # baked dough: darker and paler patches; the lower edge of a chip melts into it
    lum = eng._lum(art[..., :3].astype(np.float32))
    chip, dough = on & (lum < 0.55 * usual), inner & (lum > 0.8 * usual)
    spots = eng._value_noise(np.random.default_rng([seed, 52]), *on.shape, 2.6, 3.4)
    art[..., :3] = np.where(dough[..., None], np.clip(art[..., :3] * np.select([spots > 0.40, spots < -0.30], [1.07, 0.84], 1.0)[..., None], 0, 255), art[..., :3])
    foot = chip & np.roll(dough, -1, 0) & np.roll(chip, 1, 0) & inner
    art[foot, :3] = 0.62 * art[foot, :3] + 0.38 * np.median(art[dough][:, :3], 0)


def _orb(frame, grid, eye: bool):
    """A glass ball, or an eye, drawn from its shape and its own colors: (art, pieces, slope x, slope y)."""
    n = int(round(frame.shape[1] * grid))
    solid = frame[..., 3] > 8
    y, x = np.nonzero(solid)
    cy, cx = (y.min() + y.max() + 1) / 2 * grid, (x.min() + x.max() + 1) / 2 * grid
    cy, cx = round(2 * cy) / 2, round(2 * cx) / 2  # the middle of a square or a corner: both halves alike
    radius = (np.ptp(x) + np.ptp(y) + 2) / 4 * grid
    half = 0.0 if cx % 1 else 0.5
    reach = np.floor(radius - half - 0.2) + half  # the outermost rows are a few squares long, no single nubs
    radius = float(np.hypot(reach, 0.3 * reach + 0.4))
    colors = frame[solid][:, :3].astype(np.float32)
    colors = colors[np.argsort(eng._lum(colors))]
    tint = lambda q: colors[int(q * (len(colors) - 1))]
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    dx, dy = (xx - cx) / radius, (yy - cy) / radius
    r, light = np.hypot(dx, dy), -(dx + dy) / 1.414
    ball = r <= 1.0
    out, part = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.int32)
    ring = 1 - 1.25 / radius
    glint = tint(1.0)
    if eye:
        _, sat, val = eng._hsv(colors)
        strong = np.argsort(sat * val)
        iris = np.median(colors[strong[-max(3, len(strong) // 4):]], 0)
        rest = colors[strong[:len(strong) * 6 // 10]]
        rest = rest[np.argsort(eng._lum(rest))]
        white, rim = rest[int(0.8 * len(rest))], rest[int(0.25 * len(rest))]
        out[ball] = white
        out[ball & (light < -0.1)] = 0.80 * white
        out[ball & (light > 0.45)] = 1.14 * white
        out[ball & (r > ring)] = rim
        part[ball] = 1
        disc = np.hypot(dx / 0.76, dy / 0.68)
        inner = np.maximum(np.abs(dx) * radius / 1.6 + 0.60 * (np.abs(dy) > 0.30), np.abs(dy) / 0.52)
        q = ball & (disc <= 1)
        rays = np.floor((np.arctan2(dy, dx) / (2 * np.pi) + 0.5) * 14).astype(int)
        out[q] = (iris * np.where(rays % 2, 1.10, 0.84)[..., None] * np.where(light > 0.12, 1.12, 0.94)[..., None])[q]
        out[q & (np.hypot(dx / (0.76 - 1.3 / radius), dy / (0.68 - 1.3 / radius)) > 1)] = 0.48 * iris
        part[q] = 2
        q = ball & (inner <= 1)
        out[q], part[q] = 0.55 * tint(0.0), 3
    else:
        out[ball] = tint(0.52)
        out[ball & (r < 0.52)] = 0.45 * tint(0.12) + 0.55 * tint(0.52)
        out[ball & (np.hypot(dx - 0.08, dy - 0.08) < 0.25)] = tint(0.12)
        out[ball & (r > 0.60) & (light > 0.30)] = tint(0.72)
        out[ball & (r > 0.70) & (light > 0.52)] = tint(0.88)
        out[ball & (r > 0.62) & (r < 0.88) & (light < -0.45)] = tint(0.88)  # light that went through the glass
        out[ball & (r > ring)] = np.where(light[..., None] > 0.2, tint(0.18), tint(0.02))[ball & (r > ring)]
        part[ball] = 1
    u = max(1, int(round(grid)))
    spots = eng._value_noise(np.random.default_rng([n, 5]), n, n, 0.30 * radius, 0.30 * radius)
    out *= np.select([spots > 0.32, spots < -0.32], [1.09, 0.88], 1.0)[..., None]
    at = 0.52 if eye else 0.50
    gy, gx = int(round(cy - at * radius)), int(round(cx - (at + 0.06 * eye) * radius))
    soft = 0.55 * glint + 0.45 * tint(0.88)
    if u > 1:  # a reflection that follows the ball, not a sticker
        for a, b, c in ((0, 1, glint), (0, 2, glint), (1, 0, glint), (1, 1, glint), (2, 0, glint), (-1, 2, soft), (0, 3, soft), (3, 0, soft), (2, -1, soft)):
            out[gy + a, gx + b] = c
    else:
        out[gy, gx] = glint
    if not eye:  # light that leaves the glass on the other side
        gy, gx = int(round(cy + 0.52 * radius)), int(round(cx + 0.52 * radius))
        for a, b, c in ((0, 0, glint), (0, 1, soft), (1, 0, soft), (-1, 1, soft))[:4 if u > 1 else 1]:
            out[gy + a, gx + b] = c
    step = lambda q: np.rint(q * 3) / 3 * 0.85 * ball
    art = np.dstack([np.clip(np.rint(out), 0, 255), 255 * ball]).astype(np.uint8)
    return art, part, step(dx).astype(np.float32), step(dy).astype(np.float32)


def render_pieces(frame, ow, oh, params, sub, stats, seed, part, roles, grid, name="", tool=True):
    """A finer grid (1.5 or 2 times). part, roles: pieces of the frame. Shape, seams and colors are worked out per square, so all
    edges stay square; only the grain of the material is finer.
    """
    knob, grips = ([i for i, r in roles.items() if r == q] for q in ("pommel", "handle"))
    knob_ = np.isin(part, knob)
    if tool and 4 <= knob_.sum() <= 9 and frame.shape[0] == frame.shape[1]:  # the dark edge of a knob is not part of the grip
        y, x = np.nonzero(knob_)
        yy, xx = np.mgrid[0:part.shape[0], 0:part.shape[1]]
        near_ = (yy >= y.min()) & (yy <= y.max()) & (xx >= x.min()) & (xx <= x.max()) & (xx - yy <= x.min() - y.max() + np.ptp(x) + 1)
        part = np.where(near_ & np.isin(part, grips), knob[0], part)
    if grid == 2 and grips:  # a single pixel in a color of the grip is no gem
        wood = np.isin(part, grips)
        for i in [i for i, r in roles.items() if r == "gem" and (part == i).sum() <= 2]:
            color_ = frame[part == i][:, :3].astype(np.float32).mean(0)
            if np.abs(frame[wood][:, :3].astype(np.float32) - color_).max(1).min() < 45:
                part = np.where(part == i, grips[0], part)
        guards_ = np.isin(part, [i for i, r in roles.items() if r == "guard"])
        if guards_.any():  # a pixel of the grip that was counted to the guard
            guard_rgb, wood_rgb = frame[guards_][:, :3].astype(np.float32), frame[wood][:, :3].astype(np.float32)
            for y, x in np.argwhere(guards_ & ndimage.binary_dilation(wood)):
                c = frame[y, x, :3].astype(np.float32)
                far = np.abs(wood_rgb - c).max(1)
                like = np.sort(np.abs(guard_rgb - c).max(1))[1:3]  # the first one is the pixel itself
                if far.min() < 45 and len(like) and like.max() > far.min() and c.max() - c.min() > 30:
                    part = part.copy()
                    part[y, x] = part[wood][far.argmin()]
    px, part0, art0 = ow / frame.shape[1], part, frame
    orb = bool(grid > 1 and not tool and ORB.search(name) and frame.shape[0] == frame.shape[1])
    if orb:
        art, part, ball_x, ball_y = _orb(frame, grid, "eye" in name)
        roles = {int(i): "body" for i in np.unique(part) if i}
    else:
        art, part = finer_grid(frame, part, seed, grid, tool,
                               np.isin(part, [i for i, r in roles.items() if r in ("guard", "pommel")]) if tool else None,
                               np.select([np.isin(part, [i for i, r in roles.items() if r == "head"]),
                                          np.isin(part, [i for i, r in roles.items() if r in ("handle", "string")])], [HEAD, part], 0) if tool else None)
    fh, fw = part.shape
    if grid == 2 and not tool and CHIPS.search(name):
        _break_chips(art, part, seed)
    s = ow / fw  # texels per square
    yy, xx = np.mgrid[0:fh, 0:fw]
    kind = next((k for k, q in KINDS if q.search(name)), None)
    heads = [i for i, r in roles.items() if r == "head"]
    plain = kind is not None and bool(heads) and (kind != "sword" or "guard" in roles.values())
    common = False
    if plain:  # a plain head becomes a real sword, axe, pickaxe...; heads with a design of their own keep it
        whole = np.isin(part0, heads)
        plain = len(np.unique(_merge_colors(art0[..., :3], whole, 16.0)[0][whole])) <= 10
        main = max(heads, key=lambda i: int((part0 == i).sum()))
        border = ndimage.binary_dilation(np.pad(art0[..., 3] <= 8, 1, constant_values=True), ndimage.generate_binary_structure(2, 1))[1:-1, 1:-1]
        cast = lambda q: np.median(art0[q][:, :3].astype(np.float32), 0)
        # a dark spot inside the head, away from its outline, is a drawing (an eye, a rune) that has to stay
        level = eng._lum(art0[..., :3].astype(np.float32))
        middle = whole & ~ndimage.binary_dilation(np.pad(~whole if kind == "sword" else art0[..., 3] <= 8, 1, constant_values=True), AROUND)[1:-1, 1:-1]
        if kind != "sword" and fh == fw:  # the end of the shaft that shows in the head is no drawing
            cols, rows_ = np.meshgrid(np.arange(art0.shape[1]), np.arange(art0.shape[0]))
            middle &= np.abs(cols + rows_ - art0.shape[0]) > 1
        plain &= not (middle & (level < 0.45 * np.median(level[whole & ~border]) if (whole & ~border).any() else middle & False)).any()
        common = plain  # no drawing on it
        for i in heads:
            q = part0 == i
            tint = cast(q)
            glint = tint.max() - tint.min() < 0.35 * tint.max() and tint.max() > 215
            plain &= bool(i == main or border[q].mean() > 0.7 or glint or _alike(tint, cast(part0 == main), 60) or q.sum() <= 2)
    drawn = False
    if kind is not None and heads and grid == 2 and grips and common:  # the common tools get a head designed for this grid
        joined, joined0 = np.where(np.isin(part, heads), main, part), np.where(whole, main, part0)
        drawn = tool_heads.redraw(kind, frame, joined0, art, joined, main, max(grips, key=lambda i: int((part0 == i).sum())))
        if drawn:
            plain, part = True, joined
    if plain:
        part0, part = np.where(whole, main, part0), np.where(np.isin(part, heads), main, part)
        source = part == main
        heads = [main]
    if plain and not drawn and grid > 1 and kind == "shovel" and "handle" in roles.values():
        across, along = xx - (fh - 1 - yy), xx + (fh - 1 - yy)
        u = fw / 16
        ends = [source & (along > along[source].max() - 2.4 * u)]
        for end in ends:
            _sharpen(art, part, end, 1)
        if grid == 2:
            rear = source & (along < np.median(along[source]))
            whole_ = np.pad(part > 0, 3)
            nub = rear & ~ndimage.binary_opening(whole_, ndimage.generate_binary_structure(2, 1))[3:-3, 3:-3]
            if nub.sum() < 0.12 * source.sum():
                art[nub], part[nub] = 0, 0
                _sharpen(art, part, rear, 0)
        source = part == main
    if plain and kind == "axe" and 1 < grid < 2 and "handle" in roles.values():  # one straight cutting edge
        across = xx - (fh - 1 - yy)
        c = float(np.median(across[np.isin(part, [i for i, r in roles.items() if r == "handle"])]))
        side = -1 if (source & (across < c)).sum() >= (source & (across > c)).sum() else 1
        far = side * across
        amount = np.array([(source & (far == d)).sum() for d in range(int(far[source].max()) + 1)])
        limit = int(np.nonzero(amount >= max(4, 0.25 * fw))[0].max()) if (amount >= max(4, 0.25 * fw)).any() else len(amount)
        off = source & (far > limit)
        if 0 < off.sum() < 0.12 * source.sum():
            tone = eng._lum(art[..., :3].astype(np.float32))
            dark = np.median(art[source & (tone <= np.percentile(tone[source], 20))], 0)
            art[off], part[off] = 0, 0
            art[source & (part > 0) & (far >= limit)] = dark
        source = part == main
    if plain and not drawn and grid > 1 and kind == "shovel" and "handle" in roles.values():  # both shoulders alike: no ragged edge
        across = xx - (fh - 1 - yy)
        c = int(round(float(np.median(across[np.isin(part, [i for i, r in roles.items() if r == "handle"])]))))
        my, mx = (fh - 1) - (xx - c), (fh - 1 - yy) + c
        ok = (my >= 0) & (my < fh) & (mx >= 0) & (mx < fw)
        mate = np.zeros_like(source)
        mate[ok] = part[my[ok], mx[ok]] > 0
        lone = source & ~mate
        if lone.sum() < 0.15 * source.sum():
            art[lone], part[lone] = 0, 0
    if plain and grid > 1 and kind == "sword":  # the blade runs out into a point
        across, along = xx - (fh - 1 - yy), xx + (fh - 1 - yy)
        off = np.abs(across - np.mean(across[source & (along == along[source].max())]))
        left = along[source].max() - along
        tip = source & (off > np.maximum(0.6 * left + 0.6, np.minimum(left, 2) + 0.1))
        dark = np.median(art[source][np.argsort(eng._lum(art[source][:, :3].astype(np.float32)))[:max(1, source.sum() // 5)]], 0)
        art[tip], part[tip] = 0, 0
        rim = source & ~tip & ndimage.binary_dilation(tip, ndimage.generate_binary_structure(2, 1))
        art[rim | (source & ~tip & (left <= 1))] = dark
        point_ = source & ~tip & (left <= 1)
        bright = source & ~tip & (left >= 4) & (eng._lum(art[..., :3].astype(np.float32)) > 1.8 * eng._lum(dark[None, :3])[0])
        if bright.any():
            art[source & ~tip & ~rim & (left > 1) & (left < 4), :3] = np.median(art[bright][:, :3], 0)
        if grid == 2 and bright.any():  # the end itself is ground, not black
            art[point_ & (part > 0), :3] = 0.75 * np.median(art[bright][:, :3], 0) + 0.25 * dark[:3]
        if grid < 2:
            full = np.pad(part > 0, 1)
            open_ = ~(full[:-2, 1:-1] & full[2:, 1:-1] & full[1:-1, :-2] & full[1:-1, 2:])
            art[source & (part > 0) & open_ & (left < 5)] = dark
        for _ in range(3):  # nothing hangs on by a corner
            full = np.pad(part > 0, 1)
            touching = ndimage.convolve(full.astype(int), np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]]))[1:-1, 1:-1]
            loose = source & (part > 0) & (touching < 2) & (along > along[source].max() - 8)
            art[loose], part[loose] = 0, 0
    opaque = art[..., 3] > 8
    part = part * opaque
    rgb = art[..., :3].astype(np.float32)
    lum0 = eng._lum(rgb)
    is_role = lambda *r: np.isin(part, [i for i, q in roles.items() if q in r]) & opaque

    def near(q, dy, dx, fill=0):
        return np.pad(q, ((3, 3), (3, 3)) + ((0, 0),) * (q.ndim - 2), constant_values=fill)[3 + dy:3 + dy + fh, 3 + dx:3 + dx + fw]

    four = ((-1, 0), (1, 0), (0, -1), (0, 1))
    angle, depth = np.zeros((fh, fw), np.float32), np.zeros((fh, fw), np.float32)
    inx, iny, wide = angle.copy(), angle.copy(), angle.copy()
    groups = [is_role("head", "gem", "body")] + [part == i for i, r in roles.items() if r not in ("head", "gem", "body")]
    for region in groups:
        if region.any():
            a, d, x, y = _flow(region)
            angle[region], depth[region], inx[region], iny[region] = a[region], d[region], x[region], y[region]
            wide[region] = ndimage.maximum_filter(d, 7)[region]

    # 1. colors run along the piece: bands instead of a checkerboard
    way = np.rint(angle / (np.pi / 4)).astype(int) % 4
    total, count = rgb * 1.0, np.ones((fh, fw), np.float32)
    for k, (dy, dx) in enumerate(((0, 1), (1, 1), (1, 0), (1, -1))):
        for j, weight in ((1, 1.0), (-1, 1.0), (2, 0.7), (-2, 0.7)):
            v = near(rgb, j * dy, j * dx)
            q = (way == k) & opaque & (near(part, j * dy, j * dx) == part) & (np.abs(v - rgb).max(-1) < 70)
            total, count = total + v * (q * weight)[..., None], count + q * weight
    rgb = np.where((is_role("gem", "body") | (is_role("head") & (not plain or drawn)))[..., None], rgb, total / count[..., None])
    grip_ = is_role("handle")
    for _ in range(2):  # a shaft is one piece of wood: no spots along it
        total, count = rgb * 1.0, np.ones((fh, fw), np.float32)
        for k, (dy, dx) in enumerate(((0, 1), (1, 1), (1, 0), (1, -1))):
            for j in (1, -1, 2, -2, 3, -3):
                v = near(rgb, j * dy, j * dx)
                q = (way == k) & grip_ & near(grip_, j * dy, j * dx, False) & (np.abs(eng._lum(v) - eng._lum(rgb)) < 45)
                total, count = total + v * q[..., None], count + q
        rgb = np.where(grip_[..., None], 0.7 * total / count[..., None] + 0.3 * rgb, rgb)
    # back to the few colors the piece was drawn with, so the bands have hard edges
    shades = np.zeros((fh, fw), np.int32)
    for i in roles:
        here = part == i
        source = part0 == i
        if orb or not here.any() or not source.any():
            continue
        if drawn and roles[i] == "head":
            shades[here] = np.rint(eng._lum(rgb[here]) / 12).astype(int) + 1
            continue
        names, colors = _merge_colors(frame[..., :3], source, 16.0)
        used, amount = np.unique(names[source], return_counts=True)
        colors = colors[used[amount >= (1 if roles[i] in ("pommel", "guard", "head") else min(2, amount.max()))]]
        if grid == 2 and roles[i] == "handle" and len(colors) > 2:  # one stray light pixel does not light up in the wood
            calm_ = eng._lum(colors) <= 2.6 * np.median(eng._lum(rgb[here]))
            colors = colors[calm_] if calm_.any() else colors
        pick = np.abs(rgb[here][:, None] - colors[None]).sum(-1).argmin(1)
        rgb[here], shades[here] = colors[pick], pick + 1
    if not tool and not orb and grid == 2:
        rgb = rgb * (1 + 0.045 * wear(seed, fh, fw))[..., None]

    # 2. what each piece is
    head, guard, handle, pommel = is_role("head"), is_role("guard"), is_role("handle"), is_role("pommel")
    outer = np.any([~near(opaque, *d, False) for d in four], 0) & opaque
    shades = np.where(outer, 91, shades)
    forged, honed = np.ones((fh, fw), np.float32), np.zeros((fh, fw), bool)
    if plain:
        inner_edge = head & ~outer & (eng._lum(rgb) < 0.62 * np.percentile(eng._lum(rgb[head]), 70))
        body = head & ~outer & ~inner_edge
        if grid > 1 and not drawn and body.any() and inner_edge.any():
            far, (iy_, ix_) = ndimage.distance_transform_edt(~body, return_indices=True)
            side_dark = np.where(inx + iny > 0.2, 0.66, 0.48)
            fill = rgb[iy_, ix_] * side_dark[..., None]
            rgb = np.where((inner_edge & (far < 3.5))[..., None], 0.75 * fill + 0.25 * rgb, rgb)
        if drawn:
            spots = eng._value_noise(np.random.default_rng([seed, 31]), fh, fw, 3.0, 3.0)
            forged = np.where(head & ~outer, np.select([spots > 0.35, spots < -0.35], [1.07, 0.91], 1.0), 1.0).astype(np.float32)
            honed = head & ~outer & (eng._lum(rgb) >= np.percentile(eng._lum(rgb[head]), 88))
        else:
            rgb, forged, honed = _forge(kind, rgb, head, handle, guard, outer, depth, inx, iny, fw / frame.shape[1], params["facet"] > 0, seed)
        plain_gray = head & (rgb.max(-1) - rgb.min(-1) < 0.12 * rgb.max(-1))
        forged = np.where(plain_gray & (forged > 1), 1 + 0.55 * (forged - 1), forged)
        shades = np.where(head & ~outer, 100 + np.rint(forged * 25).astype(int), shades)
        warm = head & (forged < 1) & (rgb[..., 0] >= 0.96 * rgb[..., 1]) & (rgb[..., 2] < 0.8 * rgb[..., 0])
        rgb[..., 1] = np.where(warm, rgb[..., 1] * forged ** 0.6, rgb[..., 1])
        rgb[..., 2] = np.where(warm, rgb[..., 2] * forged ** 1.5, rgb[..., 2])  # gold darkens to orange, not to olive
    if not orb and grid > 1 and "body" in roles.values():
        # raised spots (chips, needles) catch light on their upper left side, dark ones the most
        small_ = is_role("body") & (np.bincount(part.ravel())[part] < 0.08 * opaque.sum())
        over, before = near(part, -1, 0) != part, near(part, 0, -1) != part
        step_ = lambda dy, dx: eng._lum(near(rgb, dy, dx)) - eng._lum(rgb) > 45
        chip = is_role("body") & np.isin(part, [i for i, r in roles.items() if r == "body" and (part == i).any()
                                                and np.median(eng._lum(rgb[part == i])) < 70 < np.median(eng._lum(rgb[opaque])) - 40])
        catch = small_ & ~outer & ~chip & ((over & step_(-1, 0)) | (before & step_(0, -1)))
        rgb = np.where(catch[..., None], rgb * 1.25 + 9 * rgb / np.maximum(rgb.max(-1, keepdims=True), 1), rgb)
    top = rgb.max(-1)  # pure white leaves no room for a surface
    if not orb:
        cast_ = np.median((top - rgb.min(-1))[head] / np.maximum(top[head], 1)) if head.any() else 1
        gray = np.where(head & plain & (top - rgb.min(-1) < 0.12 * top) & (cast_ < 0.2), 0.80 if head.any() and np.median(top[head & ~outer] if (head & ~outer).any() else top[head]) < 240 else 0.94, 1.0)  # iron is gray
        rgb *= gray[..., None]
        top = top * gray
        for i, r in roles.items():  # nearly black pieces: lift them until their surface shows, the outline stays
            q = (part == i) & ~outer
            if r != "body" and q.any() and np.median(eng._lum(rgb[q])) < 52:
                gain = np.clip(1.6 - eng._lum(rgb[q]) / 85, 1.0, 1.42)[:, None]
                rgb[q] = rgb[q] * gain + 14 * (gain - 1)
        if not drawn and head.any() and np.median(eng._lum(rgb[head & ~outer])) < 95 if (head & ~outer).any() else False:
            rgb[head & ~outer] *= 1.16  # a dark tool: blade, guard and grip still differ in brightness
            rgb[guard & ~outer] *= 1.22
        top = rgb.max(-1)
        rgb *= (np.where(top > 170, 165 + (top - 165) * np.where(is_role("body"), 0.75, 0.50), top) / np.maximum(top, 1))[..., None]
    form = np.ones((fh, fw), np.float32)

    # 3. the form of each piece under light from the top left
    facing = np.clip((inx + iny) / 1.414, -1, 1)  # 1: the side that looks to the top left
    step = np.select([facing > 0.4, facing > -0.4], [1.0, 0.0], -1.0)  # flat planes with hard steps, nothing swells
    side_ = depth <= 1.5
    form *= np.where(handle, np.select([step > 0, step == 0], [1.22, 1.12], 0.88), 1)
    form *= np.where((guard | pommel) & side_, 1 + 0.12 * step, 1)
    form *= forged
    slope = np.where(handle, 0.45 * (step != 0), np.where(guard | pommel, 0.40 * side_, 0))
    slope = np.where(head, 0.42 * np.where(wide <= 5.5 * fw / 32, 1.0, honed | side_), slope)
    if pommel.any():  # a knob: lit, flat and shaded side around its bright middle
        y, x = np.nonzero(pommel)
        v = (x - x.mean() + y - y.mean()) / max(1.0, np.ptp(x) + np.ptp(y)) * 2
        form[pommel] = np.select([v < -0.35, v < 0.4], [1.22, 1.04], 0.74)
        mid = np.maximum(np.abs(x - x.mean()), np.abs(y - y.mean())) < 0.75 * fw / 16
        tone_ = rgb[pommel][np.argsort(eng._lum(rgb[pommel]))[int(0.92 * (len(y) - 1))]]
        rgb[y[mid], x[mid]] = tone_ * 1.12
    if guard.any() and head.any() and _alike(np.median(rgb[guard], 0), np.median(rgb[head], 0), 90):
        form[guard | pommel] *= 0.92
    nx0, ny0 = -slope * np.sign(np.rint(1.4 * inx)), -slope * np.sign(np.rint(1.4 * iny))
    if orb:
        nx0, ny0 = ball_x, ball_y
    # a sword's grip is wrapped: a dark gap across it every fourth square
    wrap = np.zeros((fh, fw), bool)
    if guard.any() and handle.any() and handle.sum() < 0.22 * opaque.sum():
        wrap = handle & ((xx + fh - 1 - yy) % 4 == 0)
        form[wrap] *= 0.72
        form[handle & ((xx + fh - 1 - yy) % 4 == 2)] *= 1.14

    # 4. where two pieces meet, the lower one gets a dark line one square wide and the upper one a light edge
    amount = np.bincount(part.ravel())
    small = is_role("body") * (0.4 * (1 - np.minimum(amount[part] / max(1, opaque.sum()), 1)))  # a needle lies on the dial
    rank = small + 1.0 * opaque - 0.5 * handle + 0.5 * guard + 0.9 * is_role("gem") - 0.3 * is_role("string")
    line, inlay, lip = np.zeros((fh, fw), bool), np.zeros((fh, fw), bool), np.zeros((fh, fw), bool)
    for d in four:
        p, r = near(part, *d), near(rank, *d)
        meet = opaque & (p > 0) & (p != part)
        low = meet & ((r > rank) | ((r == rank) & (p < part)))
        same = is_role("head", "body") & near(is_role("head", "body"), *d, False)
        line |= low & ~same
        inlay |= low & same
        lip |= meet & ~low & ~same
    line &= ~is_role("string", "gem")
    body = is_role("body")
    if body.any():
        r1, r2 = near(rank, -1, 0), near(rank, 0, -1)
        r3, r4 = near(rank, 1, 0), near(rank, 0, 1)
        shade_ = body & ~orb & ((r1 > rank + 0.02) | (r2 > rank + 0.02))
        lit_ = body & ~orb & (((r1 < rank - 0.02) & (r1 > 0)) | ((r2 < rank - 0.02) & (r2 > 0)))
        dim_ = body & ~orb & ~lit_ & (((r3 < rank - 0.02) & (r3 > 0)) | ((r4 < rank - 0.02) & (r4 > 0)))
        jump = lambda dy, dx: np.abs(near(rgb, dy, dx) - rgb).max(-1) > 42  # only real steps, not two shades of one thing
        shade_ &= (jump(-1, 0) & (r1 > rank)) | (jump(0, -1) & (r2 > rank))
        lit_ &= (jump(-1, 0) | jump(0, -1)) & ~(eng._lum(rgb) < 70)
        dim_ &= jump(1, 0) | jump(0, 1)
        form = form if grid == 1 else np.where(shade_, 0.86, np.where(lit_, np.where(eng._lum(rgb) > 140, 1.04, 1.12), np.where(dim_, 0.93, form)))
        inlay &= ~body
    if plain:
        # where two pieces meet at the outside, the dark joint is a real notch and not a black square
        beside = np.max([np.where(near(line, *d, False), 0, eng._lum(near(rgb, *d))) for d in four], 0)
        notch = line & outer & ~handle & (eng._lum(rgb) < np.maximum(60, 0.62 * beside)) & (eng._lum(rgb) < 90)
        group, n = ndimage.label(notch, AROUND)
        if n:  # a notch is one or two pixels; a longer dark line is a drawn edge
            amount_ = np.bincount(group.ravel())
            notch &= amount_[group] <= max(2, 1.5 * grid * grid)
        still = opaque & ~notch
        if notch.any() and ndimage.label(still, AROUND)[1] == ndimage.label(opaque, AROUND)[1]:
            opaque, part = still, np.where(still, part, 0)
            art[notch] = 0
            line &= still
            outer = np.any([~near(opaque, *d, False) for d in four], 0) & opaque
    line &= ~outer  # on the outer edge a joint keeps its own color: no black that was never drawn
    shadow = np.any([near(line, *d, False) & (near(part, *d) == part) for d in four], 0) & ~line & (handle | head)
    form = np.where(line, np.where(handle, 0.60, 0.36), np.where(shadow, np.where(handle, 0.94, 0.84) * form, np.where(lip & ~outer, 1.20 * form, np.where(inlay, 0.80 * form, form))))

    form = np.where(outer & ~is_role("string"), np.maximum(form, 0.80), form)  # no black edge that was never drawn
    if grid == 2:
        form = np.where(handle, np.minimum(form, 1.24), form)
        value = eng._lum(rgb) * form
        for q in (handle, guard):  # no single glaring square in a shaft or a guard
            if q.sum() >= 8:
                most = max(1.12 * np.percentile(value[q], 80), 2.0 * np.median(value[q]) if q is guard else 0)
                form = np.where(q & (value > most), form * most / np.maximum(value, 1), form)
    # up to the size of the texture
    iy, ix = np.arange(oh) * fh // oh, np.arange(ow) * fw // ow
    up = lambda q: q[iy][:, ix]
    solid, piece, base = up(opaque), up(part), up(rgb)
    grip = up(handle) if sub is not None else np.zeros((oh, ow), bool)
    gem, string = up(is_role("gem")), up(is_role("string"))
    tone, rough, spread = (np.zeros((oh, ow), np.float32) for _ in range(3))
    fine_angle = up(angle)
    for i, role in roles.items():
        a = piece == i
        if not a.any():
            continue
        p = sub if role == "handle" and sub is not None else params
        crystal = p["facet"] > 0 and role != "string"
        rng = np.random.default_rng([seed, i])
        g, r = _surface(p["grain"], crystal, rng, fine_angle, a, px)
        g2, r2 = _grain_of(p["grain"], crystal, rng, oh, ow, px)  # the blotchy, worn part
        if role == "body":  # one quiet worn surface, no weave
            g = 0.3 * g
        tone[a], rough[a] = (0.6 * g + 0.8 * g2)[a], (0.5 * r + 0.5 * r2)[a]
        spread[a] = 0.085 if crystal else 0.11 if p["grain"].startswith("wood") else 0.08 if role == "head" else 0.035 if role == "body" else 0.095
    k = min(1.0, px / 4)
    # light and dark squares take turns along each piece, a little uneven
    turn = np.select([way == 0, way == 1, way == 2], [xx, (xx + yy) // 2, yy], (xx - yy + 2 * fh) // 2) % 2 - 0.5
    jitter = up(0.75 * turn * ~wrap * np.where(handle, 0.2, np.where(is_role("body"), 0.0, 0.35 if kind == "shovel" else 1.0)) + np.where(is_role("body"), 0.3, 0.6) * (np.random.default_rng([seed, 9]).random((fh, fw), dtype=np.float32) - 0.5))
    shade = 1 + (spread * np.clip(tone, -1.8, 2.2) + 0.13 * jitter) * k
    # bands of one color are worn tiles: a bright chipped rim, dark corners
    tile = up(part.astype(np.int64) * 1000 + shades)
    look = lambda dy, dx: np.pad(tile, 1, constant_values=-1)[1 + dy:1 + dy + oh, 1 + dx:1 + dx + ow] != tile
    top, low, left, right = look(-1, 0), look(1, 0), look(0, -1), look(0, 1)
    rim = (top | low | left | right) & solid
    corner = (top | low) & (left | right) & solid
    sharp = s >= 2.6
    edge = np.where(low | right, 0.10, 0.04) * (0.8 + 0.4 * np.clip(tone, -1, 1)) * (1 if sharp else 0.5)
    plainly = up(is_role("body")) & (grid == 2)  # an item is no row of tiles
    shade += np.where(corner, -0.08 * sharp * ~plainly, np.where(rim, edge * np.where(plainly, 0.4, 1), 0)) * solid
    if grid == 1 and sharp:  # large squares: each one is a tile with a lit and a shaded edge
        ty, tx = np.arange(oh) * fh % oh // fh, np.arange(ow) * fw % ow // fw
        last = int(np.ceil(s)) - 1
        differs = lambda dy, dx: up(np.abs(near(art[..., :3].astype(np.float32), dy, dx) - art[..., :3]).max(-1) > 10)
        lit_edge = ((ty == 0)[:, None] & differs(-1, 0)) | ((tx == 0)[None] & differs(0, -1))
        dim_edge = ((ty == last)[:, None] & differs(1, 0)) | ((tx == last)[None] & differs(0, 1))
        shade += solid * ~string * np.where(dim_edge, -0.10, np.where(lit_edge, 0.07, 0)) * (1 + 0.4 * np.clip(tone, -1, 1))
    # the outline itself has a thin worn rim
    clear = lambda dy, dx: ~np.pad(solid, 1)[1 + dy:1 + dy + oh, 1 + dx:1 + dx + ow] & solid
    if sharp:
        shade += np.where(up(is_role("body")), 0.0 if grid == 2 else 0.12, 0.30) * (clear(-1, 0) | clear(0, -1) | clear(1, 0) | clear(0, 1)) * (0.7 + 0.5 * np.clip(tone, -1, 1))
    shade *= up(form)
    shade = np.where(string, 1.15 * np.clip(shade, 0.9, 1.15), shade)

    bright = np.clip((up(lum0) - stats["lo"]) / (stats["hi"] - stats["lo"]), 0, 1)
    big = lambda q: up(q.astype(np.float32))
    height = 0.45 * bright + 0.8 * up(rank) + 0.22 * rough * k - 0.9 * big(line) - 0.35 * big(inlay) - 0.35 * big(wrap)
    height -= 0.20 * rim + 0.25 * corner
    gx, gy = eng._scharr(height.astype(np.float32), False)
    nx, ny = -0.62 * gx + up(nx0), -0.62 * gy + up(ny0)
    flat = np.where(grip, sub["facet"] if sub else 0, params["facet"]) * solid * ~string
    if np.any(flat):
        fx, fy = eng._facets(np.random.default_rng([seed, 3]), oh, ow, px)
        nx, ny = nx + 0.28 * fx * flat, ny + 0.28 * fy * flat
    base = base.astype(np.float32)
    dim = np.clip((205 - base.max(-1) * shade) / 100, 0, 1)[..., None]
    for i in [i for i, r in roles.items() if r in ("head", "guard")] if grid == 2 else []:
        a = piece == i
        usual = np.median(base[a], 0) if a.any() else np.zeros(3)
        if usual.max() > 140 and usual.max() - usual.min() > 0.4 * usual.max():  # the shaded side of a glint has the color of the metal
            gray = a & (base.max(-1) - base.min(-1) < 0.25 * base.max(-1))
            base[gray] = ((1 - dim) * base + dim * base.max(-1, keepdims=True) * usual / usual.max())[gray]
    yellow = solid & (base[..., 0] > 1.4 * base[..., 2]) & (base[..., 1] > 0.85 * base[..., 0]) & (base[..., 1] < 1.1 * base[..., 0])
    base[yellow] *= (1 - dim * np.array([0.0, 0.24, 0.35], np.float32))[yellow]  # gold turns orange in the shade, not green
    color = base * shade[..., None]
    _cut_stones(color, nx, ny, piece, roles)
    dark = np.maximum(big(line), 0.5 * big(inlay))
    return _maps(color, base, nx, ny, up(art[..., 3]), solid, grip, params, sub, stats,
                 np.maximum(dark, 0.4 * big(outer)), 0.30 + 0.45 * bright + 0.12 * tone + 0.35 * big(honed) - 0.3 * dark + 0.35 * gem)


def _cut_stones(color, nx, ny, piece, roles) -> None:
    """Facets and a spark for every gem (changes the arrays)."""
    for i, role in roles.items():
        if role != "gem" or not (piece == i).any():
            continue
        y, x = np.nonzero(piece == i)
        dy, dx = y - y.mean(), x - x.mean()
        r = max(1.0, float(np.abs(dy).max()), float(np.abs(dx).max()))
        v = (dx + dy) / r
        color[y, x] *= np.select([v < -0.55, v < 0.35, v < 0.95], [1.32, 1.06, 0.80], 0.60)[:, None]
        spark = np.abs(dx / r + 0.36) + np.abs(dy / r + 0.36) < max(0.3, 0.8 / r)
        color[y[spark], x[spark]] = 0.25 * color[y[spark], x[spark]] + 0.75 * 255
        nx[y, x], ny[y, x] = 0.6 * np.sign(np.round(dx / r)), 0.6 * np.sign(np.round(dy / r))


def _maps(color, base, nx, ny, alpha, solid, handle, params, sub, stats, hollow, shine):
    """(albedo, normal, specular) from color, slopes, hollow (0-1: how deep in a gap) and shine (0-1)."""
    oh, ow = solid.shape
    inv = 1 / np.sqrt(nx * nx + ny * ny + 1)
    par = lambda q, i=None: np.where(handle, *(np.float32(v[q] if i is None else v[q][i]) for v in (sub, params))) if sub \
        else np.float32(params[q] if i is None else params[q][i])
    normal = np.empty((oh, ow, 4), np.uint8)
    normal[..., 0] = np.clip(np.rint(128 + 127 * nx * inv), 0, 255)
    normal[..., 1] = np.clip(np.rint(128 + 127 * ny * inv), 0, 255)
    normal[..., 2] = np.clip(np.rint(255 - par("ao") * hollow), 150, 255)
    normal[..., 3] = 255
    normal[~solid] = (128, 128, 255, 255)
    albedo = np.empty((oh, ow, 4), np.uint8)
    albedo[..., :3] = np.clip(np.rint(color), 0, 255)
    albedo[..., 3] = alpha * solid
    lo, hi = par("smooth", 0), par("smooth", 1)
    gloss = np.clip(lo + (hi - lo) * shine, lo, hi)
    return albedo, normal, _material_map(base, base, gloss, handle, solid, params, sub, stats)


def render(frame, ow, oh, params, sub, stats, seed, sheet: bool, union=None, name: str = "", grid: float = 0, tool: bool = True):
    """One frame -> (albedo, normal, specular). sheet=True: UV sheet of a 3D model, where only colors tell pieces."""
    fh, fw = frame.shape[:2]
    s = ow / fw
    alpha_n = frame[..., 3]
    opaque = alpha_n > 8
    if not opaque.any():
        clear = np.zeros((oh, ow, 4), np.uint8)
        flat_n, flat_s = clear.copy(), clear.copy()
        flat_n[...] = (128, 128, 255, 255)
        flat_s[..., 3] = 255
        return clear, flat_n, flat_s
    rgb = frame[..., :3].astype(np.float32)
    labels, mean = _merge_colors(frame[..., :3], opaque, 9.0)
    seg = eng._segment_mask(frame, params["segment"], stats) if sub else np.zeros((fh, fw), bool)
    mat = _materials(mean)[labels]
    if not sheet and not tool:  # any other item: every material is a piece, small spots of another color too
        color = _merge_colors(frame[..., :3], opaque, 45.0)[0]
        # dark spots on a light ground (chips, seeds) are one color each, and the ground between them is quiet
        level = eng._lum(rgb)
        ground = level[opaque].astype(np.float32)
        usual = float(np.percentile(ground, 60))
        inner = ndimage.binary_erosion(np.pad(opaque, 1), ndimage.generate_binary_structure(2, 1))[1:-1, 1:-1]
        warm = opaque & (rgb[..., 0] > rgb[..., 1] + 25) & (rgb[..., 1] > rgb[..., 2])
        if CHIPS.search(name) and warm.sum() > 0.9 * opaque.sum() and usual > 110:
            spot = inner & (level < 0.68 * usual)
            rest = inner & ~spot
            if 0.04 < spot.sum() / inner.sum() < 0.35:
                even = np.median(rgb[rest], 0)
                frame = frame.copy()
                frame[rest, :3] = np.rint(0.65 * even + 0.35 * rgb[rest])
                frame[spot, :3] = np.percentile(rgb[spot], 25, axis=0)
                rgb = frame[..., :3].astype(np.float32)
                color = np.where(spot, color.max() + 1, np.where(rest, color.max() + 2, color))
        part, last = np.zeros_like(color), 0
        for i in np.unique(color[opaque]):  # every chip, needle or knob is a piece of its own
            spots, n = ndimage.label(color == i)
            part, last = np.where(spots > 0, spots + last, part), last + n
        roles = {int(i): "body" for i in np.unique(part[opaque])}
        if ORB.search(name):
            params = {**params, "facet": 0.0, "grain": "none", "smooth": (185.0, 245.0)}
    elif sheet:
        part = _merge_shades(mat, rgb)
        part = np.where(seg & opaque, part + 1000, part)
        roles = {int(i): "handle" if i >= 1000 else "head" for i in np.unique(part[opaque])}
    else:
        part, roles = _parts(opaque, mat, rgb, seg, name)
    mask_n = lambda *r: np.isin(part, [i for i, q in roles.items() if q in r]) & opaque
    if sub is None and not sheet and not params["emit"] and mask_n("handle").any():
        # a handle that is not made of the head's material: wood or leather, not metal or crystal
        grip, head = mask_n("handle"), mask_n("head", "guard")
        if not head.any() or not _alike(np.median(rgb[grip], 0), np.median(rgb[head], 0), 40):
            sub = {**params, "f0": 0, "facet": 0.0, "grain": "wood_h", "grain_color": 0.10, "smooth": (45.0, 105.0)}

    if grid and not sheet:
        return render_pieces(frame, ow, oh, params, sub, stats, seed, part, roles, grid, name, tool)
    if not sheet:  # neighbors along the diagonal share some of their shade: a blade reads as one piece, not a checkerboard
        for i, role in roles.items():
            if role not in ("head", "handle"):
                continue
            a = part == i
            total, count = rgb * a[..., None] * 2.0, a * 2.0
            for dy, dx in ((-1, 1), (1, -1), (-1, 0), (0, 1), (1, 0), (0, -1)):
                q = np.pad(a, 1)[1 + dy:1 + dy + fh, 1 + dx:1 + dx + fw]
                v = np.pad(rgb, ((1, 1), (1, 1), (0, 0)))[1 + dy:1 + dy + fh, 1 + dx:1 + dx + fw]
                near = a & q & (np.abs(eng._lum(v) - eng._lum(rgb)) < 45)  # outline and core never mix
                weight = near * (1.0 if dy * dx else 0.35)
                total, count = total + v * weight[..., None], count + weight
            mixed = total / np.maximum(count, 1e-3)[..., None]
            rgb = np.where(a[..., None], (0.45 if role == "head" else 0.2) * mixed + (0.55 if role == "head" else 0.8) * rgb, rgb)

    iy, ix = np.arange(oh) * fh // oh, np.arange(ow) * fw // ow
    up = lambda q: q[iy][:, ix]
    solid, piece, base = up(opaque), up(part), up(rgb)
    area = lambda *r: up(mask_n(*r))
    handle, guard, gem, string, head = area("handle"), area("guard"), area("gem"), area("string"), area("head")
    if sub is None:
        handle = np.zeros_like(handle)
    # tiles: equal neighbors inside one piece
    key = np.where(opaque, part.astype(np.int64) * (1 << 24) + labels, 0)
    tile = up(key)

    def beside(q, dy, dx, fill=0):
        r = np.pad(q, 1, constant_values=fill)
        return r[1 + dy:1 + dy + oh, 1 + dx:1 + dx + ow]

    side = {d: beside(tile, *d, -1) != tile for d in ((-1, 0), (1, 0), (0, -1), (0, 1))}
    rim = np.any(list(side.values()), 0) & solid
    corner = (side[-1, 0] | side[1, 0]) & (side[0, -1] | side[0, 1]) & solid

    # 1. surface of each piece
    tone, rough = np.zeros((oh, ow), np.float32), np.zeros((oh, ow), np.float32)
    spread = np.zeros((oh, ow), np.float32)
    k = min(1.0, s / 4)
    for i, role in roles.items():
        a = piece == i
        p = sub if role == "handle" and sub is not None else params
        rng = np.random.default_rng([seed, i])
        crystal = p["facet"] > 0 and role != "string"
        g, r = _grain_of(p["grain"], crystal, rng, oh, ow, s)
        tone[a], rough[a] = g[a], r[a]
        spread[a] = 0.075 if crystal else 0.085 if p["grain"].startswith("wood") else 0.075 if role == "head" else 0.095
    # smaller squares inside every original pixel
    fine = 2 if s >= 4 else 1
    jitter = np.random.default_rng([seed, 9]).random((fh * fine, fw * fine), dtype=np.float32) - 0.5
    jitter = jitter[np.arange(oh) * fh * fine // oh][:, np.arange(ow) * fw * fine // ow]
    shade = 1 + (spread * np.clip(tone, -1.6, 2.2) + 0.10 * jitter) * k

    # 2. worn rims: brightest where they face down and right, dark corners
    if s >= 3:
        lit = 0.15 * (side[1, 0] | side[0, 1]) + 0.09 * ((side[-1, 0] | side[0, -1]) & ~(side[1, 0] | side[0, 1]))
        shade += np.where(corner, -0.12, lit * (0.8 + 0.4 * np.clip(tone, -1, 1))) * solid
    elif s == 2:
        ty, tx = np.mgrid[0:oh, 0:ow] % 2
        shade += np.where(tx + ty == 2, 0.045, np.where(tx + ty == 0, -0.045, 0)) * solid
    shade = np.where(guard, 1.05 * shade, shade)
    shade = np.where(string, 1.18 * np.clip(shade, 0.9, 1.15), shade)

    # 3. relief: tiles, seams and the bevel of a blade
    lum = eng._lum(base)
    bright = np.clip((lum - stats["lo"]) / (stats["hi"] - stats["lo"]), 0, 1)
    rank = 1.0 * solid - 0.5 * handle + 0.5 * guard + 0.9 * gem - 0.3 * string
    seam, soft_seam = np.zeros((oh, ow), bool), np.ones((oh, ow), bool)
    for d in side:
        q = beside(piece, *d)
        cut = solid & (q > 0) & (q != piece) & ((beside(rank, *d) > rank) | ((beside(rank, *d) == rank) & (q < piece)))
        seam |= cut
        soft_seam &= ~cut | (head & beside(head, *d, False))  # another material inside a blade: a finer line
    if s >= 2:
        for _ in range(max(1, round(s / 5)) - 1):
            seam |= np.any([beside(seam, *d) & (beside(piece, *d) == piece) for d in side], 0)
        seam &= ~string & ~gem
        # the first texels behind a seam are lit, so the edge of the next piece stands out
        behind = np.any([beside(seam, *d) for d in side], 0) & solid & ~seam
        shade = np.where(seam, np.where(soft_seam & head, 0.72, 0.40) * shade, np.where(behind, 1.10 * shade, shade))
    height = (0.55 * bright + 0.9 * rank + 0.30 * rough * k - 0.9 * seam).astype(np.float32)
    height -= (0.35 * rim * (s >= 3) + 0.35 * corner * (s >= 3))
    if sheet:
        gx, gy = eng._scharr(np.where(solid, height, ndimage.uniform_filter(height, 3)), False)
    else:
        gx, gy = eng._scharr(height, False)
    nx, ny = -0.62 * gx, -0.62 * gy
    if not sheet and s >= 3:
        for i, role in roles.items():
            a = piece == i
            if role not in ("head", "guard") or a.sum() < 12 * s * s:
                continue
            whole = np.isin(piece, [j for j, q in roles.items() if q == "head"]) if role == "head" else a
            dist = ndimage.distance_transform_edt(np.pad(whole, 1))[1:-1, 1:-1]
            soft = ndimage.gaussian_filter(dist, 0.8 * s)
            by, bx = np.gradient(soft)
            size = np.maximum(np.hypot(bx, by), 1e-3)
            keen = np.clip(1.25 - dist / (1.6 * s), 0, 1) * np.clip(size / 0.25, 0, 1) * a
            nx, ny = nx - 0.42 * keen * bx / size, ny - 0.42 * keen * by / size
            shade += 0.10 * keen * (bx + by) / size  # the ground edge catches light at the top left
    # crystal planes and cut stones
    flat = np.where(handle & (sub is not None), sub["facet"] if sub else 0, params["facet"]) * solid * ~string
    if np.any(flat):
        fx, fy = eng._facets(np.random.default_rng([seed, 3]), oh, ow, s)
        nx, ny = nx + 0.5 * fx * flat, ny + 0.5 * fy * flat
    color = base * shade[..., None]
    _cut_stones(color, nx, ny, piece, roles)
    hollow = np.maximum(0.45 * rim * (s >= 3), 1.0 * seam)
    shine = 0.30 + 0.45 * bright + 0.12 * tone + 0.15 * rim - 0.3 * seam + 0.35 * gem
    return _maps(color, base, nx, ny, up(alpha_n), solid, handle, params, sub, stats, hollow, shine)


def process(rgba, namespace, rel_path, spec, target: int, meta, sheet: bool, union=None, grid: float = 0, tool: bool = True):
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
            art = rgba[cell]
            whole = None if union is None else union[cell] | (art[..., 3] > 8)
            maps = render(art, ow, oh, params, sub, stats, seed, sheet, whole,
                          rel_path.rsplit("/", 1)[-1], grid if 2 * fw <= ow and fw == fh and fw < 32 and fw % 2 == 0 else 0, tool)
            for o, m in zip(out, maps):
                o[j * oh:(j + 1) * oh, i * ow:(i + 1) * ow] = m
    return (*out, dict(frame=(fw, fh), out_frame=(ow, oh), frames=rows * cols, animated=animated))
