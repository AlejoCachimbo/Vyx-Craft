"""Redraws a 16 x 16 item drawing on a grid of 32 x 32 squares.

Every square first gets a pixel of the old drawing it stands for (its source), and then a color of its own:
  outline()  the shape: stairs become steps of half the size, real corners stay, round things become ellipses, blades get a point
  sources()  which old pixel each square stands for: patches of color get the same finer steps
  ink()      the dark line around the thing is one square wide, with a bevel square inside it
  paint()    each material is drawn on the fine grid: faces of a blade, plates, mail, grains, crumbs, fibres
"""
from __future__ import annotations

import re

import numpy as np
from scipy import ndimage

CLEAR = 8
LUM = np.array([0.30, 0.59, 0.11], np.float32)
EIGHT = np.ones((3, 3), int)
CROSS = ndimage.generate_binary_structure(2, 1)
BLADE = re.compile(r"sword|dagger|knife|katana|rapier|sab(er|re)|machete|cutlass|scimitar|spear|lance|javelin")
TOOL = re.compile(r"sword|axe|shovel|hoe|bow|trident|mace|spear|staff|scythe|dagger|hammer|wand|knife|blade|rod|sickle|wrench|arrow")
ARMOR = re.compile(r"helm|chestplate|legging|boots|tunic|robe|_hood|_cap(_|$|\.)|pants|shoes|jacket")
TOOTHED = re.compile(r"saw|gear|cog|sprocket|teeth|thorn|spike|comb(_|$|\.)")
MAIL = re.compile(r"chain(mail|_)|(^|_)mail(_|\.|$)")
GRAINS = re.compile(r"dust|powder|redstone|glowstone|sugar|gravel|(^|_)sand|ash(\.|$)|salt|seeds|flour")


def _at(a: np.ndarray, dy: int, dx: int, fill=0) -> np.ndarray:
    """The neighbor (dy, dx) of every place."""
    h, w = a.shape[:2]
    return np.pad(a, ((2, 2), (2, 2)) + ((0, 0),) * (a.ndim - 2), constant_values=fill)[2 + dy:2 + dy + h, 2 + dx:2 + dx + w]


def _twice(a: np.ndarray) -> np.ndarray:
    return a.repeat(2, 0).repeat(2, 1)


def _depth(solid: np.ndarray) -> np.ndarray:
    """1 on the edge of the thing, 2 next to it ..."""
    return ndimage.distance_transform_cdt(np.pad(solid, 1), "taxicab")[1:-1, 1:-1]


def _nearest(q: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    return tuple(ndimage.distance_transform_edt(~q, return_distances=False, return_indices=True))


def ellipse(solid: np.ndarray) -> np.ndarray | None:
    """The ellipse a round drawing stands for, in squares, or None."""
    y, x = np.nonzero(solid)
    h, w = np.ptp(y) + 1, np.ptp(x) + 1
    if min(h, w) < 7 or not 0.6 < h / w < 1.6:
        return None
    box = solid[y.min():y.max() + 1, x.min():x.max() + 1]
    if not ndimage.binary_fill_holes(box).sum() == box.sum() or box[0, 0] or box[0, -1] or box[-1, 0] or box[-1, -1]:
        return None
    if max((box ^ box[::-1]).mean(), (box ^ box[:, ::-1]).mean()) > 0.03:
        return None
    yy, xx = np.mgrid[0:2 * solid.shape[0], 0:2 * solid.shape[1]] + 0.5
    form = ((yy - y.min() - y.max() - 1) / (h + 0.2)) ** 2 + ((xx - x.min() - x.max() - 1) / (w + 0.2)) ** 2 <= 1
    return form if (form ^ _twice(solid)).sum() < 0.13 * form.sum() else None


def _lost(solid: np.ndarray, big: np.ndarray) -> int:
    """How many old pixels have no square left."""
    h, w = solid.shape
    return int((solid & ~big.reshape(h, 2, w, 2).any((1, 3))).sum())


def outline(frame: np.ndarray, name: str, string: np.ndarray) -> np.ndarray:
    """The squares the thing covers. string: the old pixels that are string."""
    solid = frame[..., 3] > CLEAR
    big = _twice(solid)
    if TOOTHED.search(name):
        return big
    form = ellipse(solid)
    if form is not None and _lost(solid, form) <= 2:
        return form
    armor = bool(ARMOR.search(name))
    h, w = solid.shape
    block = solid & _at(solid, 0, 1) & _at(solid, 1, 0) & _at(solid, 1, 1)
    thick = block | _at(block, 0, -1) | _at(block, -1, 0) | _at(block, -1, -1)  # the rest is a line of one pixel
    get = lambda y, x: 0 <= y < h and 0 <= x < w and bool(solid[y, x])

    def put(y, x, sy, sx, on):  # the square of pixel (y, x) in its corner (sy, sx)
        if 0 <= y < h and 0 <= x < w:
            big[2 * y + (sy > 0), 2 * x + (sx > 0)] = on

    def run(y, x, sy, sx, dy, dx):  # how many pixels long a side is that starts at this corner
        k = 0
        while get(y + k * dy, x + k * dx) and not get(y + k * dy + sy, x + k * dx + sx):
            k += 1
        return k

    center = np.nonzero(solid)[1].mean()
    point = max(np.argwhere(solid).tolist(), key=lambda q: q[1] - q[0]) if BLADE.search(name) else ()
    point = tuple(point)
    for y, x in np.argwhere(solid & ~string):
        corners = {(a, b) for a in (-1, 1) for b in (-1, 1) if not get(y + a, x) and not get(y, x + b)}
        for a, b in sorted(corners):
            if get(y + a, x + b):  # two pixels that touch at a corner: a line runs on through it with steps of one square
                if not (thick[y, x] and thick[y + a, x + b]):
                    put(y + a, x, -a, b, True)
                    put(y, x + b, a, -b, True)
                continue
            wide, high = run(y, x, a, 0, 0, -b), run(y, x, 0, b, -a, 0)
            stairs = get(y + a, x - b) or get(y - a, x + b)
            if wide == 1 and (a, -b) in corners:  # a tip one pixel wide: it gets a foot instead
                if high == 1 and get(y - a, x + b):
                    put(y, x + b, -a, -b, True)
                continue
            if high == 1 and (-a, b) in corners:
                if wide == 1 and get(y + a, x - b):
                    put(y + a, x, -a, -b, True)
                continue
            if not (stairs or armor or max(wide, high) <= 3) or (not thick[y, x] and not (stairs and max(wide, high) <= 2)):
                continue
            if point == (y, x) and (a, b) == (-1, 1):
                continue
            if armor and a > 0 and wide == 2 and (b > 0) != (x > center):  # a foot is round on its outer side
                continue
            put(y, x, a, b, False)
            # a step two pixels long and the next one: one more square goes, so that the slope is even
            if wide >= 3 and get(y - a, x + b) and get(y - a, x + 2 * b):
                put(y, x, a, -b, False)
            if high >= 3 and get(y + a, x - b) and get(y + 2 * a, x - b):
                put(y, x, -a, b, False)
    if string.any():  # a string is one square wide, and runs from pixel to pixel
        big &= ~_twice(string)
        for y, x in np.argwhere(string):
            big[2 * y + 1, 2 * x + 1] = True
            for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)):
                to = get(y + dy, x + dx) and (not (dy and dx) or not (get(y + dy, x) or get(y, x + dx)))
                if to:
                    big[2 * y + 1 + dy, 2 * x + 1 + dx] = True
    if BLADE.search(name) and solid.shape == (16, 16):  # a point
        y, x = np.mgrid[0:32, 0:32]
        along = np.where(big, x - y, -99)
        end = along == along.max()
        if end.sum() <= 2 and along.max() > 12:
            ty, tx = y[end].mean(), x[end].mean()
            back = along.max() - along
            cut = big & (back <= 11) & (np.abs(x + y - tx - ty) > 0.62 * back + 0.8)
            if cut.sum() <= 22 and _lost(solid, big & ~cut) <= _lost(solid, big):
                big &= ~cut
    return join(big, _twice(solid))


def join(big: np.ndarray, whole: np.ndarray) -> np.ndarray:
    """Puts squares back where the cuts broke a thing apart, such as a string held by one corner."""
    want = ndimage.label(whole, EIGHT)[1]
    for _ in range(12):
        spots, count = ndimage.label(big, EIGHT)
        if count <= want:
            break
        near = np.stack([_at(spots, dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)])
        most = near.max(0)
        least = np.where(near > 0, near, 99).min(0)
        gone = whole & ~big
        put = np.argwhere(gone & (most > 0) & (least < most))
        if len(put):
            big[tuple(put[0])] = True
            continue
        two = np.argwhere(gone & (most > 0))  # two squares apart: fill from the smallest piece
        if not len(two):
            break
        size = np.bincount(spots.ravel())
        big[tuple(min(two, key=lambda q: size[most[tuple(q)]]))] = True
    return big


def sources(frame: np.ndarray, big: np.ndarray, near: float = 14) -> tuple[np.ndarray, np.ndarray]:
    """(row, column) of the old pixel each square stands for."""
    solid = frame[..., 3] > CLEAR
    h, w = solid.shape
    rgb = np.where(solid[..., None], frame[..., :3].astype(np.float32), -999)
    sy, sx = np.mgrid[0:2 * h, 0:2 * w] // 2
    like = lambda a, b: np.abs(a - b).max(-1) <= near
    beside = [solid & like(_at(rgb, *d, -999), rgb) for d in ((-1, 0), (1, 0), (0, -1), (0, 1))]
    alone = sum(q.astype(int) for q in beside) == 0  # a stud, an eye, a stitch of mail: keeps its shape
    for dy in (-1, 1):
        for dx in (-1, 1):
            v, s, o = _at(rgb, dy, 0, -999), _at(rgb, 0, dx, -999), _at(rgb, dy, dx, -999)
            q = solid & ~alone & _at(solid, dy, 0) & _at(solid, 0, dx) & like(v, s) & ~like(v, rgb)
            q &= (like(_at(rgb, dy, -dx, -999), rgb) | like(_at(rgb, -dy, dx, -999), rgb)) & like(o, v)
            y, x = np.nonzero(q)
            sy[2 * y + (dy > 0), 2 * x + (dx > 0)] = y + dy
    # two pixels of one tone that touch at a corner, on a ground of other tones: a line runs on through the corner
    for y in range(h - 1):
        for x in range(w - 1):
            if not solid[y:y + 2, x:x + 2].all():
                continue
            a, b, c, d = rgb[y, x], rgb[y, x + 1], rgb[y + 1, x], rgb[y + 1, x + 1]
            down, up = like(a, d), like(b, c)
            if min(np.abs(a - b).max(), np.abs(a - c).max(), np.abs(d - b).max(), np.abs(d - c).max()) <= near or not (down or up):
                continue
            if down and up:  # the rarer tone is the line
                zone = rgb[max(y - 1, 0):y + 3, max(x - 1, 0):x + 3]
                down = like(zone, a).sum() <= like(zone, b).sum()
            if down:
                sy[2 * y + 1, 2 * x + 2], sx[2 * y + 1, 2 * x + 2] = y, x
                sy[2 * y + 2, 2 * x + 1], sx[2 * y + 2, 2 * x + 1] = y + 1, x + 1
            else:
                sy[2 * y + 1, 2 * x + 1], sx[2 * y + 1, 2 * x + 1] = y, x + 1
                sy[2 * y + 2, 2 * x + 2], sx[2 * y + 2, 2 * x + 2] = y + 1, x
    lost = big & ~_twice(solid)
    iy, ix = _nearest(_twice(solid))
    sy, sx = np.where(lost, sy[iy, ix], sy), np.where(lost, sx[iy, ix], sx)
    return sy, sx


def ink(frame: np.ndarray, big: np.ndarray, sy: np.ndarray, sx: np.ndarray, part: np.ndarray, string: np.ndarray):
    """(color, row, column, squares of the line): the line around the thing."""
    solid = frame[..., 3] > CLEAR
    lum = frame[..., :3].astype(np.float32) @ LUM
    edge = solid & (_depth(solid) == 1)
    inner = solid & ~edge
    color = frame[sy, sx, :3].astype(np.float32)
    line = np.zeros_like(big)
    if inner.sum() < 4:
        return color, sy, sx, line
    iy, ix = _nearest(inner)
    dark = edge & (lum < 0.86 * lum[iy, ix])  # the line that was drawn
    if dark.sum() < 0.3 * edge.sum():
        return color, sy, sx, line
    depth = _depth(big)
    by, bx = _nearest(_twice(dark) & big)
    close = np.hypot(by - np.arange(32)[:, None], bx - np.arange(32)[None]) < 2.3
    line = big & (depth == 1) & close
    ny, nx = sy[by, bx], sx[by, bx]
    hue = lambda c: c / np.maximum(c.max(-1, keepdims=True), 24)
    same = np.abs(hue(frame[ny, nx, :3].astype(np.float32)) - hue(color)).max(-1) < 0.6  # not over a string or a white stripe
    put = line & ~dark[sy, sx] & same & ~string[sy, sx]  # the line runs on where a corner was cut
    line &= ~string[sy, sx] & (put | dark[sy, sx])
    sy, sx = np.where(put, ny, sy), np.where(put, nx, sx)
    color = frame[sy, sx, :3].astype(np.float32)
    # the other half of the old line: a bevel between the line and the body
    bevel = big & ~line & ~string[sy, sx] & dark[sy, sx] & (depth >= 2)
    body = big & ~line & ~dark[sy, sx]
    own = part[sy, sx]
    for i in np.unique(own[bevel]):  # only colors of its own part: the head of a tool does not tint the handle
        mine = body & (own == i)
        if not mine.any():
            continue
        by, bx = _nearest(mine)
        q = bevel & (own == i) & (np.hypot(by - np.arange(32)[:, None], bx - np.arange(32)[None]) < 2.3)
        usual = np.median(color[mine], 0)  # a white glint turns into a pale shade of the thing, not into gray
        new = 0.14 * color + 0.56 * color[by, bx] + 0.18 * usual
        like = np.abs(hue(color) - hue(usual)).max(-1) < 0.6  # red next to white is a stripe, not a line
        color[q & like] = new[q & like]
    return color, sy, sx, line


def between(color: np.ndarray, line: np.ndarray, big: np.ndarray, part: np.ndarray, sy: np.ndarray, sx: np.ndarray) -> np.ndarray:
    """A tone between two tones: where a darker patch lies below or to the right of a lighter one, its first row of squares is half as dark.
    The first row of a lighter patch is a little lighter still."""
    out = color.copy()
    lum = color @ LUM
    own = sy * 32 + sx
    hue = color / np.maximum(color.max(-1, keepdims=True), 24)
    inside = big & ~line
    spots = ndimage.label(inside & (np.abs(lum - ndimage.median_filter(lum, 3)) < 9), CROSS)[0]
    flat = (np.bincount(spots.ravel())[spots] >= 10) & (spots > 0)
    for dy, dx in ((-1, 0), (0, -1)):
        q = inside & _at(inside, dy, dx) & (part == _at(part, dy, dx)) & (own != _at(own, dy, dx, -1))
        step = _at(lum, dy, dx) - lum
        q &= (np.abs(step) > 9) & (np.abs(step) < 120) & (np.abs(_at(hue, dy, dx) - hue).max(-1) < 0.5)
        rim = q & (step < 0) & flat  # the upper left rim of a lighter patch catches the light
        out[rim] = np.minimum(out[rim] * 1.07 + 3, 255)
        q &= step > 0
        if dx:
            q &= flat  # a patch of a few squares keeps its tone on one side
        out[q] = 0.55 * color[q] + 0.45 * _at(color, dy, dx)[q]
    return out


def plates(rng, m: np.ndarray, share: float, most: int = 3) -> np.ndarray:
    """Little plates of 1 to most squares each way, one tone up or down (-1, 0, 1), on a part."""
    out = np.zeros(m.shape, np.float32)
    spots = np.argwhere(m)
    for _ in range(int(share * len(spots) / 3.2) + 1 if len(spots) > 3 else 0):
        y, x = spots[rng.integers(len(spots))]
        a, b = rng.integers(1, most + 1), rng.integers(1, most + 1)
        out[y:y + min(a, 2 if b > 2 else most), x:x + b] = rng.choice((-1.0, 1.0))
    return out * m


def crumbs(color: np.ndarray, m: np.ndarray, lum: np.ndarray, rng) -> None:
    """Dark bits in food, chips of chocolate: no even blocks, and lighter at the upper left (changes color)."""
    dough = float(np.median(lum[m]))
    spots, count = ndimage.label(m & (lum < 0.62 * dough))
    for i in range(1, count + 1):
        q = spots == i
        if not 3 <= q.sum() <= 20:
            continue
        ring = ndimage.binary_dilation(q, CROSS) & m & ~q & (lum > 0.8 * dough)
        ys, xs = np.nonzero(q)
        own = color[q].mean(0)
        ends = [(y, x) for y, x in zip(ys, xs) if _at(q, 0, 1)[y, x].astype(int) + _at(q, 0, -1)[y, x] + _at(q, 1, 0)[y, x] + _at(q, -1, 0)[y, x] <= 2]
        beside = np.argwhere(ring)
        if ends and len(beside):
            color[ends[rng.integers(len(ends))]] = color[tuple(beside[rng.integers(len(beside))])]
        if len(beside):
            color[tuple(beside[rng.integers(len(beside))])] = own
        color[ys[0], xs[0]] = np.minimum(own * 1.45 + 8, 255)


def paint(color: np.ndarray, big: np.ndarray, line: np.ndarray, part: np.ndarray, roles: dict, made: dict, name: str, rng, round_: bool = False) -> np.ndarray:
    """Draws the surface of each part on the fine grid."""
    y, x = np.mgrid[0:32, 0:32]
    tone = np.ones((32, 32), np.float32)
    inside = big & ~line
    lum = color @ LUM
    for i, role in roles.items():
        m = inside & (part == i)
        if m.sum() < 3:
            continue
        kind = made[i][0]
        if role == "blade" and BLADE.search(name) and m.sum() > 20:
            # two ground faces that meet in a ridge; its colors run along the blade
            w = m.astype(np.float32)
            weight = np.maximum(ndimage.gaussian_filter(w, 1.5), 1e-3)
            even = ndimage.gaussian_filter(color * w[..., None], (1.5, 1.5, 0)) / weight[..., None]
            middle = np.median((x + y)[m])
            light = float(np.clip(lum[m].std() / max(lum[m].mean(), 1), 0.08, 0.17))
            side = np.where(x + y < middle, 1.0, np.where(x + y > middle + 1, -0.9, 0.2))
            check = np.where(((x - y) // 2) % 2 == 0, 1.0, -1.0)
            color[m] = (0.35 * color + 0.65 * even * (1 - 0.8 * light + light * side + 0.5 * light * check)[..., None])[m]
        elif MAIL.search(name) and kind == "metal":  # rings: every other square lies behind
            w = m.astype(np.float32)
            weight = np.maximum(ndimage.gaussian_filter(w, 1.6), 1e-3)
            even = ndimage.gaussian_filter(color * w[..., None], (1.6, 1.6, 0)) / weight[..., None]
            color[m] = (even * np.where((x + y) % 2 == 0, 1.10, 0.78)[..., None])[m]
        elif GRAINS.search(name):  # grains: a square often takes the color of a grain nearby
            jy, jx = (rng.integers(-2, 3, (32, 32)) for _ in range(2))
            ay, ax = (y + jy).clip(0, 31), (x + jx).clip(0, 31)
            take = m & (rng.random((32, 32)) < 0.50) & inside[ay, ax]
            color = np.where(take[..., None], color[ay, ax], color)
            tone[m] *= 1 + 0.06 * rng.choice((-1, 0, 1), m.sum())
        elif role in ("handle", "string"):
            v = (x + y)
            tone[m] *= (1 + 0.05 * np.sign(np.median(v[m]) - v) + 0.06 * (rng.random((32, 32)) < 0.18) * -1)[m]
        elif role == "orb" or (round_ and kind != "food"):  # shades run round it: new tones between the old ones
            w = m.astype(np.float32)
            even = ndimage.gaussian_filter(color * w[..., None], (1.0, 1.0, 0)) / np.maximum(ndimage.gaussian_filter(w, 1.0), 1e-3)[..., None]
            soft = m & (np.abs(even - color).max(-1) < 46)
            color[soft] = 0.25 * color[soft] + 0.75 * even[soft]
        else:
            much, share, most = {"metal": (0.065, 0.55, 3), "crystal": (0.045, 0.30, 3), "stone": (0.09, 0.80, 2), "food": (0.065, 0.70, 3), "wood": (0.08, 0.55, 3),
                                 "leather": (0.06, 0.45, 2), "cloth": (0.045, 0.40, 2)}.get(kind, (0.05, 0.45, 2))
            much = much * float(np.clip(95 / max(np.median(lum[m]), 1), 1, 1.9))  # a dark surface needs more
            # plates of a few squares, and a small step from square to square
            tone[m] *= (1 + much * plates(rng, m, share, most) + 0.6 * much * rng.choice((-1, 0, 1), (32, 32)))[m]
            if kind == "food":
                crumbs(color, m, lum, rng)
    return np.clip(color * tone[..., None], 0, 255)


def draw(frame: np.ndarray, name: str, part: np.ndarray, roles: dict, made: dict, seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """(RGBA drawing of 32 x 32, part number of each square). part: part numbers of the 16 x 16 pixels."""
    rng = np.random.default_rng([seed, 32])
    string = np.isin(part, [i for i, role in roles.items() if role == "string"])
    big = outline(frame, name, string)
    sy, sx = sources(frame, big)
    color, sy, sx, line = ink(frame, big, sy, sx, part, string)
    new = np.where(big, part[sy, sx], 0)
    color = between(color, line, big, new, sy, sx)
    color = paint(color, big, line, new, roles, made, name, rng, ellipse(frame[..., 3] > CLEAR) is not None)
    alpha = np.where(big, frame[sy, sx, 3], 0)
    art = np.dstack([np.rint(color), alpha]).astype(np.uint8)
    art[~big] = 0
    return art, new
