"""The look of Pixlli on a grid twice as fine: same outline, same width, same angles, same surface, squares half as large.

double() splits every pixel into four squares. Only where the drawing runs diagonally do its stairs become finer. Nothing
is added outside the drawing, and its dark outline is one square wide, with a softer step inside.

render() gives those squares the surface of Pixlli, as measured on its own textures: a tile is flat, with a thin bevel and
a slightly lighter rim at its edge, darker corners and dark specks; crystal has facets; white metal is light gray.
"""
from __future__ import annotations

import re
import zlib

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from scripts.pixlli import pixlli_engine as eng
from scripts.pixlli import smooth_blocks as blocks
from scripts.pixlli import smooth_gear as gear

TOOL = re.compile(r"sword|axe|shovel|hoe|bow|trident|mace|spear|staff|scythe|dagger|hammer|wand|knife|katana|glaive|halberd|lance|rod|rapier|saber|sabre|machete|cutlass|scimitar|sickle|tomahawk|javelin|cleaver|(^|_)pike")


# things that are meant to have teeth
TEETH = re.compile(r"saw|serrat|(^|[_/])gear|(^|[_/])cog|sprocket|teeth|aquatooth|thorn|spike|jagged|(^|[_/])comb(_|$|\.)")
STRUNG = re.compile(r"bow|fishing_rod|harp|lute|lyre|slingshot")
HOLD = (0.42, 0.14)  # how far, in pixels, a line may move before it counts as a real corner
CROSS = ndimage.generate_binary_structure(2, 1)
BLADE = re.compile(r"sword|dagger|knife|katana|rapier|saber|sabre|machete|cutlass|scimitar|spear|lance|javelin")


def ellipse(solid: np.ndarray, least: int = 50) -> np.ndarray | None:
    """The even circle or ellipse, in squares, that a round drawing stands for; None if the drawing is not round."""
    h, w = solid.shape
    y, x = np.nonzero(solid)
    if len(y) < least:
        return None
    a, b = (np.ptp(x) + 1), (np.ptp(y) + 1)
    cy, cx = y.min() + y.max() + 1, x.min() + x.max() + 1  # in squares
    if not 0.7 < a / b < 1.43:
        return None
    dy, dx = np.arange(2 * h)[:, None] + 0.5 - cy, np.arange(2 * w)[None] + 0.5 - cx
    form = np.hypot(dx / (a + 0.15), dy / (b + 0.15)) <= 1
    big = np.repeat(np.repeat(solid, 2, 0), 2, 1)
    corners = solid[y.min(), [x.min(), x.max()]].any() or solid[y.max(), [x.min(), x.max()]].any()
    box = solid[y.min():y.max() + 1, x.min():x.max() + 1]
    even = max((box ^ box[::-1]).mean(), (box ^ box[:, ::-1]).mean()) < 0.02  # an egg, a cap or a tuft is not a circle
    flat = max(box[0].sum() / a, box[-1].sum() / a, box[:, 0].sum() / b, box[:, -1].sum() / b)  # a barrel has long straight sides
    return form if even and flat <= 0.62 and not corners and (form ^ big).sum() < 0.13 * form.sum() else None


def smooth_round(frame: np.ndarray, form: np.ndarray, near: float) -> np.ndarray:
    """A round drawing: its outline is a true circle, and the bands of color inside follow it instead of the old stairs."""
    solid = frame[..., 3] > 8
    h, w = solid.shape
    label, _ = gear._merge_colors(frame[..., :3], solid, near)
    border = solid & ~ndimage.binary_erosion(np.pad(solid, 1), ndimage.generate_binary_structure(2, 1))[1:-1, 1:-1]
    label = np.where(border, label.max() + 1, label)  # the outline is a band of its own
    twice = lambda q: np.repeat(np.repeat(q, 2, 0), 2, 1)
    big, on = twice(label), twice(solid)
    names = np.unique(label[solid])
    weight = np.stack([ndimage.gaussian_filter((on & (big == i)).astype(np.float32), 0.95) for i in names])
    n, m = 2 * h, 2 * w
    y, x = np.nonzero(form)
    cy, cx, ry, rx = (y.min() + y.max()) / 2, (x.min() + x.max()) / 2, np.ptp(y) + 1, np.ptp(x) + 1
    gy, gx = (np.arange(n)[:, None] - cy) / ry, (np.arange(m)[None] - cx) / rx
    far, turn = np.hypot(gy, gx), np.arctan2(gy, gx)
    for j, i in enumerate(names):  # bands run around the middle, small spots stay as they are
        if (label == i).sum() >= 7:
            weight[j] = sum(p * ndimage.map_coordinates(weight[j], [cy + ry * far * np.sin(turn + t), cx + rx * far * np.cos(turn + t)], order=1)
                            for t, p in zip(np.linspace(-0.5, 0.5, 9), np.hanning(11)[1:-1] / np.hanning(11).sum()))
    best = names[weight.argmax(0)]
    rim = form & ~ndimage.binary_erosion(np.pad(form, 1), ndimage.generate_binary_structure(2, 1))[1:-1, 1:-1]
    weight[-1] = 0
    best = np.where(rim, names[-1], names[weight.argmax(0)] if len(names) > 1 else best)
    out = np.zeros((2 * h, 2 * w, 4), np.uint8)
    small = [i for i in names if (label == i).sum() < 7]
    # no single squares that stick out of a band
    near4 = np.stack([sum(np.roll((best == i) & form, d, (0, 1)) for d in ((-1, 0), (1, 0), (0, -1), (0, 1))) for i in names])
    own = np.take_along_axis(near4, np.searchsorted(names, best)[None], 0)[0]
    near4[-1] = 0
    lone = form & ~rim & (own <= 1) & (near4.max(0) >= 3) & ~np.isin(best, small)
    best = np.where(lone, names[near4.argmax(0)], best)
    best = np.where(form & on & ~rim & (own <= 1) & ~lone, np.where(big == names[-1], best, big), best)
    for i in names:
        iy, ix = ndimage.distance_transform_edt(~(on & (big == i)), return_distances=False, return_indices=True)
        q = form & (best == i)
        out[q] = twice(frame)[iy[q], ix[q]]
    out[form, 3] = 255
    return out


def refine(frame: np.ndarray, art: np.ndarray, wrap: bool, near: float = 18, keep: np.ndarray | None = None) -> np.ndarray:
    """No pixel stays a block of four equal squares: patches of color get finer edges, and every square takes a little
    of the color it lies next to."""
    h, w = frame.shape[:2]
    twice = lambda q: np.repeat(np.repeat(q, 2, 0), 2, 1)
    solid0, solid = frame[..., 3] > 8, art[..., 3] > 8
    border = np.zeros((h, w), bool)
    if not wrap:
        full = np.pad(solid0, 1)
        border = solid0 & ~(full[:-2, 1:-1] & full[2:, 1:-1] & full[1:-1, :-2] & full[1:-1, 2:])
    out = art.astype(np.float32)
    free = twice(solid0 & ~border) & solid
    if keep is not None:
        free &= ~keep
    if not wrap:  # studs, runes and eyes keep their shape
        level = frame[..., :3].astype(np.float32)
        fine, _ = gear._merge_colors(frame[..., :3], solid0, 30)
        spot = np.zeros((h, w), bool)
        for i in np.unique(fine[solid0 & ~border]):
            spots, count = ndimage.label((fine == i) & solid0)
            size = np.bincount(spots.ravel(), minlength=count + 1)
            for j in np.nonzero(size[1:] <= 3)[0] + 1:
                q = spots == j
                ring = ndimage.binary_dilation(q, np.ones((3, 3))) & ~q & solid0
                if not (q & border).any() and ring.sum() > 0.9 * (ndimage.binary_dilation(q, np.ones((3, 3))) & ~q).sum() and \
                        np.abs(level[ring] - level[q].mean(0)).max(-1).min() > 45:
                    spot |= q
        free &= ~twice(spot)
    label, _ = gear._merge_colors(frame[..., :3], solid0, near)
    big = twice(np.where(solid0 & ~border, label, -1))
    names = [i for i in np.unique(big) if i >= 0]
    mode = "wrap" if wrap else "constant"
    if len(names) > 1:
        weight = np.stack([ndimage.gaussian_filter((big == i).astype(np.float32), 0.85, mode=mode) for i in names])
        best = np.array(names)[weight.argmax(0)]
        for i in names:
            q = free & (best == i) & (big != i)
            if q.any():
                iy, ix = ndimage.distance_transform_edt(big != i, return_distances=False, return_indices=True)
                out[q, :3] = twice(frame)[iy[q], ix[q], :3]
    # the squares beside each other flow into each other within one material
    n, m = 2 * h, 2 * w
    sy, sx = np.where(np.arange(n) % 2, 1, -1)[:, None], np.where(np.arange(m) % 2, 1, -1)[None]
    yy, xx = np.mgrid[0:n, 0:m]
    total, share = 0.5 * out[..., :3], np.full((n, m), 0.5)
    for dy, dx, part in ((1, 0, 0.22), (0, 1, 0.22), (1, 1, 0.06)):
        y, x = yy + dy * sy, xx + dx * sx
        inside = np.ones((n, m), bool) if wrap else (y >= 0) & (y < n) & (x >= 0) & (x < m)
        y, x = y % n, x % m
        ok = inside & solid[y, x] & (np.abs(out[y, x, :3] - out[..., :3]).max(-1) < 30) & (free[y, x] == free)
        total, share = total + part * ok[..., None] * out[y, x, :3], share + part * ok
    mixed = total / share[..., None]
    q = solid if keep is None else solid & ~keep
    out[q, :3] = mixed[q]
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def outline(solid: np.ndarray) -> list[tuple[np.ndarray, np.ndarray]]:
    """The closed lines around a drawing, as (corner points, middles of the pixel edges after them), in pixels (x, y)."""
    q = np.pad(solid, 1)
    go = {}  # start corner -> [(end corner)], the drawing on the right hand
    for y, x in np.argwhere(q):
        for ny, nx, a, b in ((y - 1, x, (x, y), (x + 1, y)), (y, x + 1, (x + 1, y), (x + 1, y + 1)),
                             (y + 1, x, (x + 1, y + 1), (x, y + 1)), (y, x - 1, (x, y + 1), (x, y))):
            if not q[ny, nx]:
                go.setdefault(a, []).append(b)
    lines = []
    while go:
        at = start = next(iter(go))
        last, line = None, []
        while True:
            ends = go[at]
            if len(ends) > 1 and last is not None:  # pixels that touch by a corner hang together: turn left
                dx, dy = at[0] - last[0], at[1] - last[1]
                ends.sort(key=lambda e: dx * (e[1] - at[1]) - dy * (e[0] - at[0]))
            to = ends.pop(0)
            if not ends:
                del go[at]
            line.append(at)
            last, at = at, to
            if at == start and at not in go:
                break
            if at not in go:
                break
        corner = np.array(line, float) - 1
        lines.append((corner, (corner + np.roll(corner, -1, 0)) / 2))
    return lines


def curve(solid: np.ndarray, soft: float = 2.0) -> np.ndarray:
    """The outline on the fine grid with every run of stairs drawn as the bend or the slanted line it stands for. Real corners,
    points and notches stay: they lie further from the smoothed line than a stair ever does."""
    h, w = solid.shape
    fine = 8  # samples per square
    canvas = Image.new("L", (2 * w * fine, 2 * h * fine), 0)
    ink = np.zeros((2 * h * fine, 2 * w * fine), bool)
    for corner, middle in outline(solid):
        if len(middle) < 8:
            line = corner
        else:
            even = ndimage.gaussian_filter1d(middle, soft, axis=0, mode="wrap")
            off = np.hypot(*(middle - even).T)
            hold = np.clip((off - HOLD[0]) / HOLD[1], 0, 1)
            way = np.roll(corner, -1, 0) - corner
            turn = np.roll(way, 1, 0)[:, 0] * way[:, 1] - np.roll(way, 1, 0)[:, 1] * way[:, 0]  # at the start of each edge
            hold = np.maximum(hold, 0.9 * (turn * np.roll(turn, -1) > 0))  # a stair turns left, right, left; a bump turns twice the same way
            hold = np.maximum(hold, 0.8 * ndimage.gaussian_filter1d(hold, 0.7, mode="wrap"))[:, None]
            middle_ = hold * middle + (1 - hold) * even
            hold_ = np.maximum(hold, np.roll(hold, 1, 0))
            corner_ = hold_ * corner + (1 - hold_) * (even + np.roll(even, 1, 0)) / 2
            line = np.stack([corner_, middle_], 1).reshape(-1, 2)
        canvas.paste(0, (0, 0, canvas.width, canvas.height))
        ImageDraw.Draw(canvas).polygon([tuple(q) for q in line * 2 * fine - 0.5], fill=1)
        ink ^= np.asarray(canvas) > 0
    share = ink.reshape(2 * h, fine, 2 * w, fine).mean((1, 3))
    out = share >= 0.5
    # nothing falls apart or disappears: every pixel keeps its best square
    each = share.reshape(h, 2, w, 2).transpose(0, 2, 1, 3).reshape(h, w, 4)
    lost = solid & ~(out.reshape(h, 2, w, 2).any((1, 3)))
    for y, x in np.argwhere(lost):
        i = int(each[y, x].argmax())
        out[2 * y + i // 2, 2 * x + i % 2] = True
    return out


def reshape(frame: np.ndarray, art: np.ndarray, form: np.ndarray) -> np.ndarray:
    """art with another outline: the edge keeps the colors of the old edge, the inside those of the old inside."""
    twice = lambda q: np.repeat(np.repeat(q, 2, 0), 2, 1)
    solid0 = frame[..., 3] > 8
    full = np.pad(solid0, 1)
    border = twice(solid0 & ~(full[:-2, 1:-1] & full[2:, 1:-1] & full[1:-1, :-2] & full[1:-1, 2:]))
    big = twice(frame)
    out = art.copy()
    out[~form] = 0
    full = np.pad(form, 1)
    edge = form & ~(full[:-2, 1:-1] & full[2:, 1:-1] & full[1:-1, :-2] & full[1:-1, 2:])
    for q, source in ((edge & ~border, border), (form & ~edge & (art[..., 3] <= 8), art[..., 3] > 8)):
        if q.any() and source.any():
            iy, ix = ndimage.distance_transform_edt(~source, return_distances=False, return_indices=True)
            out[q] = (big if source is border else art)[iy[q], ix[q]]
    return out


def strings(frame: np.ndarray, name: str) -> tuple[np.ndarray, np.ndarray]:
    """(string pixels, the drawing without them) for things that have a string: long thin gray lines, also across a stock."""
    solid = frame[..., 3] > 8
    line = np.zeros_like(solid)
    rgb = frame[..., :3].astype(np.float32)
    if not STRUNG.search(name):  # a bow by another name: one thin gray line from limb to limb across an open space
        body = ndimage.binary_opening(np.pad(solid, 1), np.ones((2, 2)))[1:-1, 1:-1]
        thin = solid & ~body & (np.ptp(rgb, -1) < 0.30 * np.maximum(rgb.max(-1), 1))
        spots, count = ndimage.label(thin, np.ones((3, 3)))
        for i in range(1, count + 1):
            y, x = np.nonzero(spots == i)
            dx, dy = x - x.mean(), y - y.mean()
            if len(y) >= 7 and len(y) <= 1.2 * (np.ptp(x) + 1) and np.ptp(rgb[y, x], 0).max() < 40 and \
                    (dx * dy).sum() < -0.97 * np.sqrt((dx * dx).sum() * (dy * dy).sum()) and (body & (np.add.outer(np.arange(solid.shape[0]), np.arange(solid.shape[1])) < (x + y).mean() - 1)).sum() > 0.7 * body.sum():
                line[y, x] = True
        if not line.any():
            return line, frame
        out = frame.copy()
        out[line] = 0
        return line, out
    top, span = rgb.max(-1), np.ptp(rgb, -1)
    around = np.pad(solid, 1)
    open_ = ~(around[:-2, 1:-1] & around[2:, 1:-1] & around[1:-1, :-2] & around[1:-1, 2:])
    gray = solid & (span < 0.22 * np.maximum(top, 1)) & (top > 40)
    metal = (solid & ~gray).sum() < 0.5 * solid.sum()
    if metal:  # a gray bow: its string is what is one pixel thin
        body = np.pad(solid, 1)
        body = ndimage.binary_opening(body, np.ones((2, 2)))[1:-1, 1:-1]
        gray = solid & ~body
    if "rod" in name:  # the line runs along the rod, then hangs from its tip
        rest = np.pad(solid & ~gray, 1)
        along = gray & (rest[:-2, 1:-1] | rest[2:, 1:-1] | rest[1:-1, :-2] | rest[1:-1, 2:]) & open_
        spots, count = ndimage.label(gray & ~along, np.ones((3, 3)))
        beside, more = ndimage.label(along, np.ones((3, 3)))
        spots = np.where(beside > 0, beside + count, spots)
        count += more
    else:
        spots, count = ndimage.label(gray, np.ones((3, 3)))
        if (solid & ~gray).sum() and metal:  # an arrow on a string has another color
            label, _ = gear._merge_colors(frame[..., :3], gray, 40)
            spots, count = np.zeros(solid.shape, int), 0
            for j in np.unique(label[gray]):
                more_, n_ = ndimage.label(gray & (label == j), np.ones((3, 3)))
                for a in range(1, n_ + 1):
                    y, x = np.nonzero(more_ == a)
                    dx, dy = x - x.mean(), y - y.mean()
                    if len(y) >= 3 and (dx * dy).sum() > 0.8 * np.sqrt((dx * dx).sum() * (dy * dy).sum()):
                        gray = gray & (more_ != a)
            spots, count = ndimage.label(gray, np.ones((3, 3)))
    for i in range(1, count + 1):
        q = spots == i
        y, x = np.nonzero(q)
        long = max(np.ptp(y), np.ptp(x)) + 1
        if long < 3 or len(y) >= 2.15 * long or len(y) > long and long < 5:
            continue
        if "crossbow" in name and long <= 4 and len(y) > long:
            continue  # the metal stirrup at the front
        dx, dy = x - x.mean(), y - y.mean()
        if "rod" not in name and (dx * dy).sum() > 0.8 * np.sqrt((dx * dx).sum() * (dy * dy).sum()):
            continue  # an arrow points away from the string
        usual = np.median(top[q])
        line |= q & ~((top > 190) & (top > 1.45 * usual))  # the bright end of a line is its hook
    spots, count = ndimage.label(line, np.ones((3, 3)))
    line &= ~np.isin(spots, [i for i in range(1, count + 1) if (spots == i).sum() < 3])  # that bit belongs to the hook
    if line.sum() < 3:
        return np.zeros_like(solid), frame
    rest = solid & ~line
    if not rest.any():
        return np.zeros_like(solid), frame
    under = line & ndimage.binary_closing(np.pad(rest, 2), np.ones((3, 3)))[2:-2, 2:-2]
    out = frame.copy()
    iy, ix = ndimage.distance_transform_edt(~rest, return_distances=False, return_indices=True)
    out[under] = frame[iy[under], ix[under]]
    out[line & ~under] = 0
    return line, out


def cord_ways(line: np.ndarray, solid: np.ndarray, taut: bool) -> list[np.ndarray]:
    """The way each string runs, as points (x, y) in pixels (solid: the rest, in squares): straight if it is meant to be, else one even bend."""
    spots, count = ndimage.label(line, np.ones((3, 3)))
    ways = []
    for i in range(1, count + 1):
        yx = np.argwhere(spots == i)
        if len(yx) < 2:
            ways.append(np.repeat(yx[:, ::-1] + 0.5, 2, 0))
            continue
        near = np.abs(yx[:, None] - yx[None]).max(-1) == 1
        def walk(a):
            come, todo = {a: None}, [a]
            for j in todo:
                for n in np.nonzero(near[j])[0]:
                    if n not in come:
                        come[n] = j
                        todo.append(n)
            return todo[-1], come
        a, _ = walk(0)
        b, come = walk(a)
        way = [b]
        while come[way[-1]] is not None:
            way.append(come[way[-1]])
        p = yx[way][:, ::-1] + 0.5
        ends = p[-1] - p[0]
        off = np.abs(ends[0] * (p[:, 1] - p[0, 1]) - ends[1] * (p[:, 0] - p[0, 0])) / max(np.hypot(*ends), 1e-3)
        if off.max() <= 0.95:
            p = np.stack([p[0], p[-1]])
        elif taut:  # a drawn string has one corner
            j = int(off.argmax())
            p = np.stack([p[0], p[j], p[-1]])
        else:
            wide = np.concatenate([2 * p[0] - p[6:0:-1], p, 2 * p[-1] - p[-2:-8:-1]])
            lead = len(p[6:0:-1])
            p = ndimage.gaussian_filter1d(wide, 1.6, axis=0)[lead:lead + len(p)]
        # tie it to what it hangs on
        for end, before in ((0, 1), (-1, -2)):
            way_ = p[end] - p[before]
            way_ = way_ / max(np.hypot(*way_), 1e-3)
            for t in np.arange(0.25, 2.1, 0.25):
                x, y = np.floor(2 * (p[end] + t * way_)).astype(int)
                if 0 <= y < solid.shape[0] and 0 <= x < solid.shape[1] and solid[y, x]:
                    p[end] = p[end] + (t + 0.4) * way_
                    break
            else:
                rest = (np.argwhere(solid)[:, ::-1] + 0.5) / 2
                far = np.hypot(*(rest - p[end]).T)
                if len(far) and far.min() < 2.3:
                    p[end] = rest[far.argmin()]
        ways.append(p)
    return ways


def even_outline(art: np.ndarray) -> None:
    """One clean step between the dark outline and the body, all the way round (changes art)."""
    solid = art[..., 3] > 8
    depth = ndimage.distance_transform_cdt(np.pad(solid, 1), "taxicab")[1:-1, 1:-1]
    body, ring = (depth >= 3) & ndimage.binary_dilation(depth >= 4, np.ones((5, 5))), depth == 1
    if body.sum() < 12:
        return
    c = art[..., :3].astype(np.float32)
    pick = lambda q: ndimage.distance_transform_edt(~q, return_indices=True)
    far, (iy, ix) = pick(body)
    _, (oy, ox) = pick(ring)
    inside, outside = c[iy, ix], c[oy, ox]
    step = (depth == 2) & (far < 2.3) & (outside.mean(-1) < 0.8 * inside.mean(-1))
    slant = ndimage.binary_dilation(np.pad(~solid, 1, constant_values=True), np.ones((3, 3)))[1:-1, 1:-1]  # keeps a slanted line closed
    much = np.where(slant, 0.75, 0.3)[..., None]
    art[step, :3] = np.rint((much * outside + (1 - much) * inside)[step])


def join_plates(pieces: np.ndarray, level: np.ndarray, frame_: np.ndarray) -> np.ndarray:
    """Plates of a metal block: neighbors that differ only a little are one plate."""
    out = pieces.copy()
    limit = 0.45 * max(float(np.ptp(np.percentile(level[~frame_] if (~frame_).any() else level, (5, 95)))), 6.0)
    for i in sorted(np.unique(out), key=lambda j: (out == j).sum()):
        q = out == i
        if not q.any() or (q & frame_).any():
            continue
        near = np.unique(out[ndimage.binary_dilation(q, CROSS) & ~q & ~frame_])
        if len(near):
            gap = [abs(float(level[out == j].mean() - level[q].mean())) for j in near]
            if min(gap) < limit:
                out[q] = near[int(np.argmin(gap))]
    return out


def sharpen(frame: np.ndarray, out: np.ndarray, name: str) -> None:
    """Points: a blade tapers to the corner it ends in, the ends of a pickaxe lose their outer corner (changes out)."""
    solid = out[..., 3] > 8
    n = out.shape[0]
    if solid.shape[0] != solid.shape[1]:
        return
    y, x = np.mgrid[0:n, 0:n]
    before, cut, point = out.copy(), np.zeros_like(solid), np.zeros_like(solid)
    if BLADE.search(name):
        along = np.where(solid, x - y, -999)
        end = along == along.max()
        if end.sum() <= 2:
            ty, tx = y[end].mean(), x[end].mean()
            back, across = (tx - x) + (y - ty), np.abs((x - tx) + (y - ty))
            zone = solid & (back <= 9)
            cut = zone & (across > 0.52 * back + 0.6)
            point = zone & ~cut & (back <= 3)
            if not 0 < cut.sum() <= 18:
                cut = point = np.zeros_like(solid)
    elif re.search(r"pick", name):
        s = frame[..., 3] > 8
        p = np.pad(s, 1)
        up_, down, left, right = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
        for q, oy, ox in ((s & right & ~left & ~up_ & ~down, 0, 0), (s & up_ & ~down & ~left & ~right, 1, 1)):
            for a, b in np.argwhere(q):
                cut[2 * a + oy, 2 * b + ox] = solid[2 * a + oy, 2 * b + ox]
                tip = out[2 * a:2 * a + 2, 2 * b:2 * b + 2]  # the point itself is bare metal
                bare = out[2 * a:2 * a + 2, 2 * b + 2, :3].astype(float).mean(0) if oy == 0 else out[2 * a - 1, 2 * b:2 * b + 2, :3].astype(float).mean(0)
                tip[..., :3] = np.rint(0.4 * tip[..., :3] + 0.6 * bare)
    if cut.any():
        out[cut] = 0
        left_ = solid & ~cut
        full = np.pad(left_, 1)
        edge = left_ & ~(full[:-2, 1:-1] & full[2:, 1:-1] & full[1:-1, :-2] & full[1:-1, 2:]) & ndimage.binary_dilation(cut)
        iy, ix = ndimage.distance_transform_edt(~cut, return_distances=False, return_indices=True)
        out[edge] = before[iy[edge], ix[edge]]
        if point.any():  # the point itself is one piece of polished metal
            blade = left_ & ~edge & (x - y > (x - y)[point].min() - 9) & ~point
            if blade.any():
                out[point, :3] = np.rint(0.85 * np.median(out[blade][:, :3], 0) + 0.15 * np.median(before[cut][:, :3], 0))


def double(frame: np.ndarray, wrap: bool = False, near: float = 26, blend: float = 0.35, fill: bool = False) -> np.ndarray:
    """RGBA pixels -> RGBA squares, twice as many each way. fill: close the stairs of round things, which
    would turn into diamonds if their corners were cut."""
    h, w = frame.shape[:2]
    c = frame.astype(np.float32)
    clear = c[..., 3] <= 8
    c[clear] = (-999, -999, -999, 0)
    pad = lambda q, v: np.pad(q, ((1, 1), (1, 1)) + ((0, 0),) * (q.ndim - 2), constant_values=v)
    wide, gone = pad(c, -999), np.pad(clear, 2, constant_values=True)
    at = lambda dy, dx: np.roll(c, (-dy, -dx), (0, 1)) if wrap else wide[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
    no = lambda dy, dx: np.roll(clear, (-dy, -dx), (0, 1)) if wrap else gone[2 + dy:2 + dy + h, 2 + dx:2 + dx + w]
    like = lambda a, b: np.abs(a[..., :3] - b[..., :3]).max(-1) <= near
    out = np.repeat(np.repeat(c, 2, 0), 2, 1)
    cut = {}
    for sy in (-1, 1):
        for sx in (-1, 1):
            v, s, on, back = at(sy, 0), at(0, sx), at(sy, -sx), at(-sy, sx)
            nv, ns, non, nback = no(sy, 0), no(0, sx), no(sy, -sx), no(-sy, sx)
            put = lambda q, value: out.__setitem__((2 * np.nonzero(q)[0] + (sy > 0), 2 * np.nonzero(q)[1] + (sx > 0)), value[q])
            if sy < 0 or fill:
                inner = ~(clear | nv | ns) & like(v, s) & ~like(c, v) & (like(on, c) | like(back, c)) & (sy < 0)
                put(inner, blend * c + (1 - blend) * v)
            if fill:
                put(clear & ~nv & ~ns & (non | nback), v)
            else:
                # only inside a run of stairs: the ends of a blade, a guard or a shaft keep their square corners
                run = ~non & ~nback | ~non & ~no(2 * sy, -2 * sx) & no(2 * sy, -sx) | ~nback & ~no(-2 * sy, 2 * sx) & no(-sy, 2 * sx)
                run &= ~clear & nv & ns
                if sy > 0:  # a line one pixel wide loses only one of its corners
                    run &= ~cut[-sx]
                cut[sx] = run | cut.get(sx, False)
                put(run, np.zeros_like(c))
    solid = out[..., 3] > 8
    if not wrap and not solid.all():  # a thin outline: its inner square is half way to the color beside it
        border = np.repeat(np.repeat(~clear & (no(-1, 0) | no(1, 0) | no(0, -1) | no(0, 1)), 2, 0), 2, 1) & solid
        depth = ndimage.distance_transform_cdt(np.pad(solid, 1), "taxicab")[1:-1, 1:-1]
        body = solid & ~border
        if body.any():
            iy, ix = ndimage.distance_transform_edt(~body, return_distances=False, return_indices=True)
            inside = out[iy, ix]
            near_ = np.hypot(iy - np.arange(2 * h)[:, None], ix - np.arange(2 * w)[None]) < 2.3
            dark = inside[..., :3].mean(-1) > 1.15 * out[..., :3].mean(-1)
            soft = border & (depth >= 2) & near_ & dark
            out[soft, :3] = 0.25 * out[soft, :3] + 0.75 * inside[soft, :3]
    out[out[..., 3] <= 8] = 0
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def tool_parts(frame, wood, art, name: str):
    """The parts of a tool on the fine grid -> (part number per square, {number: role}). Slanted joints get fine steps, and a
    square that changes hands takes the color of its new part (changes art)."""
    solid0, solid = frame[..., 3] > 8, art[..., 3] > 8
    rgb = frame[..., :3].astype(np.float32)
    label, mean = gear._merge_colors(frame[..., :3], solid0, 9.0)
    part, roles = gear._parts(solid0, gear._materials(mean)[label], rgb, wood, name)
    twice = lambda q: np.repeat(np.repeat(q, 2, 0), 2, 1)
    # inside a part, a patch of quite another hue is another material: a part of its own
    hue, sat, val = eng._hsv(rgb)
    for i in [j for j in roles if roles[j] == "handle" or roles[j] in ("head", "guard") and not BLADE.search(name)]:
        q = part == i
        if q.sum() < 12:
            continue
        h0, s0, _ = look(rgb[q])
        if roles[i] == "handle" and (q & (sat > 0.3)).any():  # the hue most of a shaft has, not a mix of it and its foot
            bins = np.bincount((hue[q & (sat > 0.3)] // 30).astype(int) % 12)
            most = q & (sat > 0.3) & ((hue // 30).astype(int) % 12 == bins.argmax())
            h0, s0 = float(np.median(hue[most])), float(np.median(sat[most]))
        turn = np.abs(hue - h0) % 360
        other = q & (np.minimum(turn, 360 - turn) > 55) & (sat > 0.35) & (val > 70) & (s0 > 0.25)
        if s0 > 0.35:
            other |= q & (sat < 0.2) & (val > 90)  # metal on wood
        spots, count = ndimage.label(other, np.ones((3, 3)))
        for j in range(1, count + 1):
            if (spots == j).sum() >= 3 and other.sum() < 0.6 * q.sum():
                new_ = max(int(part.max()), max(roles)) + 1
                part[spots == j], roles[new_] = new_, "handle" if roles[i] == "handle" else "head"
    bar_ = np.isin(part, [i for i, q in roles.items() if q in ("handle", "pommel")])
    top_ = np.isin(part, [i for i, q in roles.items() if q == "head"])
    if bar_.any() and top_.any():  # the dark rim of a head, drawn in the shade of the handle, is still the head
        dim = bar_ & (rgb.max(-1) < 0.62 * np.percentile(rgb.max(-1)[bar_], 95))
        rim = dim & ~ndimage.binary_dilation(bar_ & ~dim, np.ones((3, 3)))
        spots, count = ndimage.label(rim, np.ones((3, 3)))
        for j in range(1, count + 1):
            near = part[ndimage.binary_dilation(spots == j, CROSS) & top_]
            if len(near):
                part[spots == j] = np.bincount(near).argmax()
    old = twice(part)
    ids = [i for i in roles if (part == i).any()]
    if not ids:
        return np.where(solid, 1, 0), {1: "head"}
    weight = np.stack([ndimage.gaussian_filter((old == i).astype(np.float32), 0.85) for i in ids])
    new = np.where(solid, np.array(ids)[weight.argmax(0)], 0)
    for i in ids:
        if roles[i] in ("string", "gem", "hook"):
            new[(old == i) & solid] = i
    for i in ids:
        q = (new == i) & (old != i) & (old > 0)
        if q.any():
            iy, ix = ndimage.distance_transform_edt(~((old == i) & solid), return_distances=False, return_indices=True)
            art[q, :3] = art[iy[q], ix[q], :3]
    for i in ids:  # a bit of a grip that lies away from it is the edge of the part it touches
        if roles[i] in ("handle", "pommel"):
            spots, count = ndimage.label(new == i, np.ones((3, 3)))
            size = np.bincount(spots.ravel(), minlength=count + 1)[1:]
            for j in range(1, count + 1):
                q = spots == j
                near = new[ndimage.binary_dilation(q, np.ones((3, 3))) & ~q & solid]
                away = roles[i] == "pommel" and len(near) and not any(roles[int(n)] == "handle" for n in near) and any(q_ == "handle" for q_ in roles.values())
                if (size[j - 1] < 0.4 * size.max() or away) and len(near):
                    new[q] = np.bincount(near).argmax()
    # an outline or a few squares in another hue are not a part of their own: they belong to the same kind of part beside them
    for i in sorted(ids, key=lambda j: (new == j).sum()):
        q = new == i
        if roles[i] in ("gem", "string", "hook") or not q.any():
            continue
        core = ndimage.binary_erosion(np.pad(q, 1), CROSS)[1:-1, 1:-1].sum()
        near = new[ndimage.binary_dilation(q, np.ones((3, 3))) & ~q & solid]
        near = near[[roles[int(j)] == roles[i] for j in near]] if len(near) else near
        if len(near) and roles[i] in ("head", "handle"):  # a tip of another material stays a part
            a, b = look(art[q][:, :3].astype(np.float32)), look(art[new == np.bincount(near).argmax()][:, :3].astype(np.float32))
            turn = abs(a[0] - b[0]) % 360
            if q.sum() >= 5 and min(a[1], b[1]) > 0.25 and min(turn, 360 - turn) > 40 or q.sum() >= 12 and abs(a[1] - b[1]) > 0.4 and min(a[2], b[2]) > 90:
                continue
        if len(near) and (core < 0.2 * q.sum() or q.sum() < 24):
            new[q] = np.bincount(near).argmax()
    # there is one blade, one grip and one knob, whatever colors they are drawn in; so is a head that is only striped
    blade = bool(BLADE.search(name))
    for role in ("handle", "pommel", "head"):
        same = [i for i in ids if roles[i] == role and (new == i).any()]
        for i in sorted(same, key=lambda j: (new == j).sum())[:-1]:
            q = new == i
            spots, count = ndimage.label(q)
            if role == "head" and not blade and np.ptp([look(art[q][:, :3].astype(np.float32))[1], look(art[new == same[-1]][:, :3].astype(np.float32))[1]]) > 0.4:
                continue
            if role != "pommel" and q.sum() >= 8:  # but a metal foot on a wooden shaft is not wood
                a, b = (look(art[z][:, :3].astype(np.float32)) for z in (q, new == same[-1] if i != same[-1] else q))
                turn = abs(a[0] - b[0]) % 360
                if min(a[1], b[1]) > 0.3 and min(turn, 360 - turn) > 60:
                    if role == "head" and 12 <= a[0] <= 48 and a[2] < 185:  # a brown shaft between a tip and a foot of metal
                        roles[i] = "handle"
                    continue
            if role != "head" or blade or count > 3 and q.sum() / count < 16:
                near = new[ndimage.binary_dilation(q, np.ones((3, 3))) & ~q & solid]
                near = near[np.isin(near, same)]
                if len(near):
                    new[q] = np.bincount(near).argmax()
    for i in ids:  # a knob is a square block, not a corner of one
        if roles[i] == "pommel" and (new == i).any():
            y, x = np.nonzero(new == i)
            box = (slice(y.min(), y.max() + 1), slice(x.min(), x.max() + 1))
            tall, wide = np.ptp(y) + 1, np.ptp(x) + 1
            if max(tall, wide) <= 8 and abs(tall - wide) <= 1 and solid[box].mean() > 0.75:
                new[box] = np.where(solid[box], i, 0)
    roles = {i: q for i, q in roles.items() if (new == i).any()}
    if BLADE.search(name) and not gear.NOT_A_SWORD.search(name.replace("spear", "").replace("lance", "")):
        roles = {i: "blade" if q == "head" else q for i, q in roles.items()}
    return new, roles


def item_parts(art, name: str):
    """The parts of any other item, told apart by color: large dark ones inside are sunk, small ones are lumps."""
    solid = art[..., 3] > 8
    if gear.ORB.search(name):
        return solid.astype(int), {1: "orb"}
    inner = ndimage.binary_erosion(np.pad(solid, 1), CROSS)[1:-1, 1:-1]
    body = inner if inner.sum() > 0.3 * solid.sum() else solid
    label, _ = gear._merge_colors(art[..., :3], body, 48.0)
    part, last = np.zeros(solid.shape, int), 0
    for i in np.unique(label[body]):
        spots, count = ndimage.label(label == i)
        part, last = np.where(spots > 0, spots + last, part), last + count
    size = np.bincount(part.ravel(), minlength=last + 1)
    part[np.isin(part, np.nonzero(size < 4)[0])] = 0
    if not part.any():
        return solid.astype(int), {1: "body"}
    iy, ix = ndimage.distance_transform_edt(part == 0, return_distances=False, return_indices=True)
    part = np.where(solid, part[iy, ix], 0)  # the outline is the edge of the part it surrounds
    level, total = art[..., :3].max(-1).astype(np.float32), solid.sum()
    color = art[..., :3].astype(np.float32)
    hue = color / np.maximum(color.sum(-1, keepdims=True), 60)
    ids = [int(i) for i in np.unique(part) if i]
    big = [i for i in ids if (part == i).sum() > 0.12 * total]
    main = float(np.percentile(level[body], 85))
    roles, edge = {}, solid & ~inner
    for i in ids:
        q = part == i
        inside = (q & edge).sum() < 0.12 * q.sum()
        sunk = i in big and (q & edge).sum() < 0.3 * q.sum() and np.median(level[q]) < 0.6 * main
        y, x = np.nonzero(q)
        sunk &= q.sum() > 0.5 * (np.ptp(y) + 1) * (np.ptp(x) + 1) and max(np.ptp(y), np.ptp(x)) < 2.2 * min(np.ptp(y), np.ptp(x)) + 2  # compact
        sunk = sunk and bool((ndimage.binary_dilation(q, CROSS) & inner & ~q).sum() > 0.35 * (ndimage.binary_dilation(q, CROSS) & ~q).sum())
        ring = ndimage.binary_dilation(q, CROSS) & ~q & solid
        if ring.any() and (q & body).any():  # a lighter shade is a highlight, not a lump
            a, b = np.median(color[q & body], 0), np.median(color[ring], 0)
            plain = a.max() > b.max() and np.abs(a / max(a.sum(), 60) - b / max(b.sum(), 60)).sum() < 0.22
        else:
            plain = True
        if not plain:  # an inlay has a color of its own; another shade of the same color is only shading
            (h_a, s_a, v_a), (h_b, s_b, v_b) = look(color[q & body]), look(color[ring])
            turn = abs(h_a - h_b) % 360
            plain = not (min(s_a, s_b) > 0.25 and min(turn, 360 - turn) > 30 or abs(s_a - s_b) > 0.55 or v_a < 0.5 * v_b)
        other = not plain and ring.any() and np.abs(np.median(color[q & body], 0) - np.median(color[ring], 0)).max() > 45 if (q & body).any() else False
        roles[i] = "dish" if sunk else \
            "lump" if inside and other and q.sum() < 0.12 * total and q.sum() > 0.4 * (np.ptp(y) + 1) * (np.ptp(x) + 1) else "body"
    # the rest is one body as long as only its shade changes
    for i in sorted((j for j in ids if roles[j] == "body"), key=lambda j: (part == j).sum()):
        q = part == i
        near = part[ndimage.binary_dilation(q, CROSS) & ~q & solid]
        near = [int(j) for j in np.unique(near) if roles[int(j)] == "body" and
                (np.abs(np.median(hue[q], 0) - np.median(hue[part == j], 0)).sum() < 0.22 or q.sum() < 12)]
        if near:
            part[q] = max(near, key=lambda j: (part == j).sum())
    return part, {i: q for i, q in roles.items() if (part == i).any()}


# What a thing is made of. smooth: labPBR smoothness from dull to shiny places; f0: reflectance (10 = 4 %, 230 and up = metals);
# blue: up to 64 how much water it soaks up, from 65 how much light shines through; rough: how much grain it shows; gleam: highlight
SURFACE = {
    "metal": dict(smooth=(125, 220), f0=230, blue=0, rough=0.60, gleam=0.16),
    "crystal": dict(smooth=(205, 250), f0=43, blue=110, rough=0.35, gleam=0.22),
    "glass": dict(smooth=(238, 253), f0=12, blue=120, rough=0.08, gleam=0.30),
    "wood": dict(smooth=(55, 110), f0=10, blue=22, rough=1.0, gleam=0.0),
    "leather": dict(smooth=(75, 130), f0=10, blue=12, rough=0.8, gleam=0.03),
    "stone": dict(smooth=(40, 90), f0=10, blue=30, rough=1.4, gleam=0.0),
    "bone": dict(smooth=(100, 155), f0=11, blue=90, rough=0.45, gleam=0.05),
    "cloth": dict(smooth=(20, 50), f0=9, blue=50, rough=0.9, gleam=0.0),
    "cord": dict(smooth=(35, 65), f0=9, blue=40, rough=0.2, gleam=0.0),
    "food": dict(smooth=(60, 115), f0=10, blue=80, rough=1.2, gleam=0.0),
    "plain": dict(smooth=None, f0=10, blue=None, rough=1.0, gleam=0.03),
}
NAMED = [(re.compile(q), m) for q, m in (
    (r"glass|(^|_)lens|potion|vial|flask|pearl|(^|_)orb(_|$)|bubble|eye(_|$|\.)", "glass"),
    (r"diamond|emerald|amethyst|crystal|ruby|sapphire|(^|_)gem|bloodgem|quartz|prismarine|opal|(^|_)jade|topaz|peridot|(^|_)ice(_|$|\.)|fluix|lapis", "crystal"),
    (r"bone|skull|fang|tusk|tooth|ivory|(^|_)horn|chitin|shell", "bone"),
    (r"wood|(^|_)oak|birch|spruce|jungle|acacia|mangrove|cherry|bamboo|(^|_)stick(_|$|\.)", "wood"),
    (r"(?<!red)(?<!glow)stone|flint|cobble|basalt|slate", "stone"),
    (r"leather|(^|_)hide(_|$|\.)", "leather"),
    (r"cloth|wool|robe|cape|cloak|banner|scroll|paper|(^|_)map(_|$|\.)|book|tome|feather|(^|_)bag(_|$|\.)|pouch|backpack|sack", "cloth"),
    (r"cookie|bread|(^|_)pie|cake|apple|meat|beef|pork|steak|stew|berr|carrot|potato|cheese|chocolate|egg(_|$|\.)", "food"),
    (r"iron|steel|gold|copper|bronze|silver|brass|netherite|titanium|lead(_|$|\.)|metal|compass|clock|(^|_)(lamp|lantern|bell|coin|crown|ring|ingot|nugget|goblet|chalice|key|chain|bucket|anvil)(_|$|\.)", "metal"))]


def look(rgb: np.ndarray) -> tuple[float, float, float]:
    """(hue, saturation, value) of the lighter half of some squares: dark shades have no clear hue."""
    v = rgb.max(-1)
    c = np.median(rgb[v >= np.median(v)], 0)
    hue, sat, val = eng._hsv(c[None, None].astype(np.float32))
    return float(hue[0, 0]), float(sat[0, 0]), float(val[0, 0])


def draw_cord(out: list, ways: list, color: np.ndarray, k: int) -> None:
    """A twisted cord over the finished maps (changes them). It is thinner than a square, so it is drawn in texels."""
    albedo, normal, specular = out
    H, W = albedo.shape[:2]
    y, x = np.mgrid[0:H, 0:W] + 0.5
    best, along, side = np.full((H, W), 99.0), np.zeros((H, W)), np.zeros((H, W, 2))
    for p in ways:
        done = 0.0
        for a, b in zip(p[:-1] * 2 * k, p[1:] * 2 * k):
            d = b - a
            long = max(float(np.hypot(*d)), 1e-6)
            d = d / long
            t = np.clip((x - a[0]) * d[0] + (y - a[1]) * d[1], 0, long)
            vx, vy = x - a[0] - t * d[0], y - a[1] - t * d[1]
            far = np.hypot(vx, vy)
            q = far < best
            best[q], along[q] = far[q], (done + t)[q]
            side[q] = np.stack([vx, vy], -1)[q]
            done += long
    half = 0.36 * k
    on = best <= half
    solid = albedo[..., 3] > 8
    below = np.roll(on, (1, 1), (0, 1)) | np.roll(on, (2, 1), (0, 1))
    albedo[below & solid & ~on, :3] = np.rint(0.62 * albedo[below & solid & ~on][:, :3])
    across = side / half
    twist = 0.5 + 0.5 * np.sin(2 * np.pi * along / (1.1 * k) + 1.6 * across[..., 0])
    light = (0.86 + 0.24 * twist) * (1 - 0.16 * np.clip(across.sum(-1), -1, 1))
    albedo[on, :3] = np.clip(np.rint(color * light[on][:, None]), 0, 255)
    albedo[on, 3] = 255
    slope = np.clip(across * 0.55, -0.6, 0.6)
    normal[on, 0], normal[on, 1] = (np.rint(127.5 + 127.5 * slope[on][:, i]) for i in (0, 1))
    normal[on, 2] = np.rint(200 + 55 * twist[on])
    normal[on, 3] = 255
    lo, hi = SURFACE["cord"]["smooth"]
    specular[on, 0] = np.rint(lo + (hi - lo) * twist[on])
    specular[on, 1], specular[on, 2], specular[on, 3] = SURFACE["cord"]["f0"], SURFACE["cord"]["blue"], 255


def materials(part, roles, art, params, name: str, path: str) -> dict:
    """{part: (material, f0)}: from the name of the item, the job of the part and its color."""
    rgb = art[..., :3].astype(np.float32)
    seen = {i: look(rgb[part == i]) for i in roles}
    size = {i: int((part == i).sum()) for i in roles}
    lead = [i for i in roles if roles[i] in ("blade", "head", "orb")] or [i for i in roles if roles[i] in ("body", "dish")] or list(roles)
    lead = max(lead, key=size.get)
    brown = lambda h, s, v: 12 <= h <= 48 and s > 0.30 and v < 185
    gold = lambda h, s, v: 34 <= h <= 62 and s > 0.45 and v >= 185
    pale = lambda h, s, v: 20 <= h <= 60 and 0.08 < s < 0.40 and v > 185
    stem = name.rsplit(".", 1)[0]
    folder = path.rsplit("/", 1)[0].rsplit("/", 1)[-1] if "/" in path else ""  # iron/claw.png is an iron claw
    main = next((m for q, m in NAMED if q.search(stem)), None) or next((m for q, m in NAMED if q.search(folder)), None)
    tinted = re.search(r"copper|bronze|gold|brass|rust", stem + folder)
    if main is None:
        main = "bone" if pale(*seen[lead]) and not params["f0"] and not params["facet"] else "crystal" if params["facet"] > 0 else "metal" if params["f0"] else "wood" if params["grain"].startswith("wood") or \
            brown(*seen[lead]) and params["grain"] == "none" else "metal" if (TOOL.search(name) or re.search(r"saw|ring|shears|" + TOOL.pattern, folder)) and (seen[lead][1] < 0.25 or gold(*seen[lead])) else \
            "stone" if params["grain"] in ("mineral", "cells") else "plain"
    timber = main in ("metal", "crystal", "stone") and not tinted  # the brown part of a diamond crossbow or an iron claw is wood
    out = {}
    for i, role in roles.items():
        h, s, v = seen[i]
        turn = abs(h - seen[lead][0]) % 360
        same = i == lead or (min(turn, 360 - turn) < 18 and abs(s - seen[lead][1]) < 0.3) or (s < 0.18 and seen[lead][1] < 0.18)
        if role == "string":
            m = "cord"
        elif role == "gem":
            m = "crystal"
        elif role == "hook":
            m = "metal"
        elif timber and brown(h, s, v):
            m = "leather" if role == "handle" and BLADE.search(name) else "wood"
        elif role == "handle":
            wrapped = "sword" in name or "dagger" in name or "knife" in name or "katana" in name
            m = ("leather" if wrapped else "wood") if brown(h, s, v) or s > 0.3 and not same else \
                "leather" if s < 0.25 and v < 100 and main == "metal" else main
        elif same or role == "orb":
            m = main
        elif brown(h, s, v):
            m = "food" if main == "food" else "wood"
        elif gold(h, s, v):
            m = "metal"
        elif pale(h, s, v):
            m = "bone"
        elif s < 0.2:
            m = "metal" if main in ("metal", "wood", "crystal", "plain", "leather") else main
        elif s > 0.5 and v > 140 and re.search(r"compass|clock|gauge|meter", stem):
            m = "plain"
        elif s > 0.5 and v > 140 and size[i] < 0.35 * sum(size.values()):  # a small bright spot of another color is a stone
            m = "crystal" if main != "food" else "food"
        else:
            m = main
        f0 = SURFACE[m]["f0"]
        if m == "metal":
            f0 = 231 if gold(h, s, v) or h > 34 and h < 62 and s > 0.45 else 234 if 8 <= h <= 34 and s > 0.35 else 230 if s < 0.2 else 255
        out[i] = (m, f0)
    return out


#        how high it lies, in texels of a square of four
BASE = {"handle": 0.0, "string": 2.6, "hook": 1.0, "blade": 1.2, "head": 1.8, "guard": 3.0, "pommel": 2.0, "gem": 4.0, "orb": 0.0, "body": 1.0, "lump": 1.6, "dish": -2.2}


def construct(part, roles, k: int, name: str):
    """The height of an item in texels, built from its parts, and the ribs of a wrapped grip (0-1).

    A blade has a ridge and two faces, a grip is a round bar, a guard is a thick bar on top of both, a pommel is a knob, a head
    is a plate with a ground edge, a stone has a flat table, a pearl is a ball."""
    up = lambda q: np.repeat(np.repeat(q, k, 0), k, 1)
    big = up(part)
    H, W = big.shape
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    height, ribs = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    u = k / 4
    for i, role in roles.items():
        q = big == i
        if not q.any():
            continue
        far = ndimage.distance_transform_edt(np.pad(q, 1))[1:-1, 1:-1].astype(np.float32)
        # the steps of the outline must not show in the shape
        weight = np.maximum(ndimage.gaussian_filter(q.astype(np.float32), 0.6 * k), 1e-3)
        even = np.where(q, ndimage.gaussian_filter(np.where(q, far, 0), 0.6 * k) / weight, 0)
        top = max(float(np.percentile(even[q], 97)), 1.0)
        bar = lambda t: np.sqrt(np.clip(1 - (1 - np.clip(even / t, 0, 1)) ** 2, 0, 1)) * t
        if role == "blade":
            form = 0.62 * even
        elif role in ("handle", "string", "hook"):
            form = 0.85 * bar(top)
            if role == "handle" and "sword" in name:  # a wrapped grip
                turn = ((x - y) / (2.0 * k)) % 1.0
                ribs = np.where(q, np.clip(1 - np.abs(turn - 0.5) * 5, 0, 1), ribs)
                form = form - 1.1 * u * ribs * q
        elif role == "guard":
            form = 0.72 * even
        elif role == "pommel":
            form = 0.7 * bar(top)
        elif role == "gem":
            form = 0.9 * np.minimum(even, 1.2 * k)
        elif role == "orb":
            cy, cx = y[q].mean(), x[q].mean()
            ry, rx = np.ptp(y[q]) / 2 + 1, np.ptp(x[q]) / 2 + 1
            form = 0.52 * min(ry, rx) * np.sqrt(np.clip(1.12 - ((y - cy) / ry) ** 2 - ((x - cx) / rx) ** 2, 0.02, None))
        elif role == "dish":
            form = -0.35 * bar(min(top, 2.0 * k))
        elif role == "lump":
            form = 0.6 * bar(min(top, 1.5 * k))
        elif role == "head":  # a plate with a ground edge
            form = 0.70 * np.minimum(even, 1.5 * k) + 0.22 * even
        else:
            form = 0.55 * np.minimum(even, 1.5 * k) + 0.25 * even
        height = np.where(q, BASE[role] * u + form, height)
    return height, ribs


def joints(part, k: int, wrap: bool = False) -> np.ndarray:
    """Distance in texels to the nearest place where two parts meet."""
    big = np.repeat(np.repeat(part, k, 0), k, 1)
    if wrap:
        big = np.pad(big, 4 * k, mode="wrap")
    seam = np.zeros(big.shape, bool)
    for axis in (0, 1):
        other = np.roll(big, 1, axis)
        q = (other != big) & (other > 0) & (big > 0)
        if not wrap:
            q[(0,) if axis == 0 else (slice(None), 0)] = False
        seam |= q | np.roll(q, -1, axis)
    far = ndimage.distance_transform_edt(~seam) if seam.any() else np.full(big.shape, 99.0)
    return (far[4 * k:-4 * k, 4 * k:-4 * k] if wrap else far).astype(np.float32)


def occlusion(height, solid, k: int, wrap: bool):
    """(dark, light, shadow) from the height, each 0-1 per texel. dark: lies lower than its surroundings. shadow: something
    higher stands above and to the left. Clear texels do not count, so nothing darkens toward the outline."""
    mode = "wrap" if wrap else "constant"
    on = solid.astype(np.float32)
    dark = light = 0
    for sigma, much in ((0.35 * k, 0.55), (0.9 * k, 0.40), (2.2 * k, 0.26)):
        weight = np.maximum(ndimage.gaussian_filter(on, sigma, mode=mode), 1e-3)
        mean = ndimage.gaussian_filter(height * on, sigma, mode=mode) / weight
        dark = dark + much * np.maximum(mean - height, 0)
        light = light + much * np.maximum(height - mean, 0)
    shadow = np.zeros(height.shape, np.float32)
    p = 2 * k
    wide = np.pad(np.where(solid, height, -99), p, mode="wrap") if wrap else \
        np.pad(np.where(solid, height, -99), p, constant_values=-99)
    h, w = height.shape
    for t in range(1, int(1.5 * k) + 1):
        above = wide[p - t:p - t + h, p - t:p - t + w]
        shadow = np.maximum(shadow, np.clip((above - height - 0.75 * t) / (0.5 * k), 0, 1))
    return (1 - np.exp(-dark)) * on, (1 - np.exp(-light)) * on, shadow * on


def render(frame, size, params, sub, stats, seed, block: bool, name: str, path: str = ""):
    """One frame -> (albedo, normal, specular), size x size."""
    h, w = frame.shape[:2]
    n, m = 2 * h, 2 * w
    k = size // m  # texels per square
    rng = lambda i: np.random.default_rng([seed, i])
    twice = lambda q: np.repeat(np.repeat(q, 2, 0), 2, 1)
    up = lambda q: np.repeat(np.repeat(q, k, 0), k, 1)
    beside = (lambda q, dy, dx: np.roll(q, (-dy, -dx), (0, 1))) if block else \
        (lambda q, dy, dx: np.pad(q, ((1, 1), (1, 1)) + ((0, 0),) * (q.ndim - 2), mode="edge")[1 + dy:1 + dy + q.shape[0], 1 + dx:1 + dx + q.shape[1]])
    frame = frame.copy()
    gap = seg = np.zeros((h, w), bool)
    kind = "item"
    if block:
        pieces, gap, seg, kind, dull = blocks._pieces(frame, params, sub, stats)
        rgb0 = frame[..., :3].astype(np.float32)
        if seg.any() and kind == "rock":  # the shade next to a crystal is rock
            stone = np.median(rgb0[~seg & ~dull], 0)
            frame[dull, :3] = np.rint(0.9 * stone)
        if seg.any() and kind == "rock":  # a crystal keeps its color in the light
            gem = np.median(rgb0[seg], 0)
            frame[seg, :3] = np.rint(np.where((np.ptp(rgb0[seg], 1) < 0.35 * rgb0[seg].max(1))[:, None], 0.45 * rgb0[seg] + 0.55 * gem, 0.8 * rgb0[seg] + 0.2 * gem))
        if gap.any():  # one quiet line of mortar, one dark seam between boards
            frame[gap, :3] = np.rint(0.75 * np.median(rgb0[gap], 0) + 0.25 * rgb0[gap])
        if kind == "metal" and np.ptp(rgb0, 2).mean() < 40:  # the bands of a plate stay visible
            usual = np.median(rgb0, (0, 1))
            frame[..., :3] = np.clip(np.rint(usual * 0.93 + 1.5 * (rgb0 - usual)), 0, 238)
        art = double(frame, True, near=10)
        straight = twice(gap) | np.any([beside(twice(gap), *d) for d in ((-1, 0), (1, 0), (0, -1), (0, 1))], 0) | twice(seg) | \
            np.any([beside(twice(seg), *d) for d in ((-1, 0), (1, 0), (0, -1), (0, 1))], 0)
        art = np.where(straight[..., None], twice(frame), art)
        art = refine(frame, art, True, 10, straight)
        grip = twice(seg) if sub else np.zeros((n, m), bool)
    else:
        tool = bool(TOOL.search(name))
        faint = (frame[..., 3] > 0) & (frame[..., 3] < 200)
        halo = None
        if faint.any() and (frame[..., 3] >= 200).sum() > 0.4 * (frame[..., 3] > 8).sum():  # a glow around it is light, not a body
            halo = np.where(faint[..., None], frame, 0)
            frame[faint] = 0
        line, bare = strings(frame, name)
        if line.any():
            hair = np.percentile(frame[line][:, :3], 65, axis=0)
            frame = bare
        clear = frame[..., 3]
        whole = not (ndimage.binary_fill_holes(clear > 8) & (clear <= 8)).any() and ((clear > 8) & (clear < 200)).sum() < 4
        form = ellipse(clear > 8) if whole and not tool else None
        if not whole and not tool:  # a ring is one circle inside another
            full = ndimage.binary_fill_holes(clear > 8)
            hole = full & (clear <= 8)
            if hole.sum() > 0.1 * full.sum() and ndimage.label(hole)[1] == 1:
                form, inside = ellipse(full), ellipse(hole, 9)
                form = form & ~inside if form is not None and inside is not None else None
        art = smooth_round(frame, form, 18) if form is not None else double(frame)
        if form is None:
            if not TEETH.search(path or name):
                bend, body = curve(clear > 8), np.pad(clear > 8, 1)
                spots, count = ndimage.label((clear > 8) & ~ndimage.binary_opening(body, np.ones((2, 2)))[1:-1, 1:-1], np.ones((3, 3)))
                short = np.isin(spots, [i for i in range(1, count + 1) if (spots == i).sum() <= 6])  # a stirrup or a barb has no bend
                art = reshape(frame, art, np.where(twice(short), art[..., 3] > 8, bend))
            art = refine(frame, art, False)
            even_outline(art)
        if tool:
            sharpen(frame, art, name)
        if line.any():
            ways = cord_ways(line, art[..., 3] > 8, "rod" not in name)
        wood = eng._segment_mask(frame, params["segment"], stats) if sub else np.zeros((h, w), bool)
        grip = twice(wood) & (art[..., 3] > 8)
        parts, roles = tool_parts(frame, wood, art, name) if tool else item_parts(art, name)
        if line.any():  # every string is found by now: another thin piece is an arrow
            roles = {i: "head" if q == "string" else q for i, q in roles.items()}
        made = materials(parts, roles, art, params, name, path or name)
        for i in [i for i, q in roles.items() if q == "body"]:  # a thin streak of the same stuff is paint on the body
            q = parts == i
            near = parts[ndimage.binary_dilation(q, CROSS) & ~q & (parts > 0)]
            near = [int(j) for j in near if roles[int(j)] == "body" and made[int(j)] == made[i]]
            if near and (parts == i).sum() < 0.2 * (parts > 0).sum() and not ndimage.binary_erosion(np.pad(q, 1), np.ones((3, 3))).any():
                j = max(set(near), key=near.count)
                parts = np.where(q, j, parts)
                del roles[i], made[i]
        for i in [i for i, q in roles.items() if q == "lump"]:  # single squares beside a streak are not inlays
            q = parts == i
            near = parts[ndimage.binary_dilation(q, CROSS) & ~q & (parts > 0)]
            if q.sum() <= 6 and len(near) and len(set(near.tolist())) > 1:
                parts = np.where(q, np.bincount(near).argmax(), parts)
                del roles[i], made[i]
        of = lambda key: sum((parts == i) * float(SURFACE[m][key]) for i, (m, _) in made.items())
        coarse, gleam = of("rough"), of("gleam")
        for i, role in roles.items():  # a string is one cord of one color
            if role == "string":
                q = (parts == i) & (art[..., 3] > 8)
                tone_ = np.percentile(art[q][:, :3], 65, axis=0)
                art[q, :3] = np.rint(0.2 * art[q][:, :3] + 0.8 * tone_)
        if not tool and gear.ORB.search(name):
            params = {**params, "facet": 0.0, "grain": "none", "smooth": (185.0, 245.0)}
    solid = art[..., 3] > 8
    rgb = art[..., :3].astype(np.float32)
    if not block:  # what is drawn inside stays readable: every patch stands out from its surroundings
        core = ndimage.binary_erosion(np.pad(solid, 1), CROSS)[1:-1, 1:-1].astype(np.float32)
        share = np.maximum(ndimage.gaussian_filter(core, 1.6), 1e-3)[..., None]
        around = ndimage.gaussian_filter(rgb * core[..., None], (1.6, 1.6, 0)) / share
        change = np.clip(0.30 * (rgb - around).mean(-1, keepdims=True), -22, 16)
        rgb = np.clip(rgb + change * core[..., None] * rgb / np.maximum(rgb.max(-1, keepdims=True), 1), 0, 255)
    gap2, seg2 = twice(gap), twice(seg)

    # white metal is a light gray, black outlines are a dark metal
    top, span = rgb.max(-1), rgb.max(-1) - rgb.min(-1)
    if not block:
        own = solid & ~grip & (top > 90)
        usual = np.median(rgb[own], 0) if own.any() else np.full(3, 128.0)
        if usual.max() - usual.min() > 0.4 * usual.max():  # a glint on gold or diamond is a pale tone of it
            white = own & (span < 0.35 * top) & (top > 200)
            pure = own & (span > 0.45 * top)
            pure &= top >= (np.percentile(top[pure], 60) if pure.any() else 0)
            hue = np.median(rgb[pure], 0) if pure.any() else usual
            hues = rgb / np.maximum(top, 1)[..., None]
            same = own & ~white & (np.abs(hues - hue / hue.max()).max(-1) < 0.35)
            spots, count = ndimage.label(white, np.ones((3, 3)))
            for i in range(1, count + 1):  # a white part of its own stays white
                ring = ndimage.binary_dilation(spots == i, np.ones((3, 3))) & solid & ~white
                if not ring.any() or same[ring].mean() < 0.3:
                    white &= spots != i
            rgb[white] = 0.55 * rgb[white] + 0.45 * hue * 255 / hue.max()
        gray = np.clip(1.6 - 4.0 * span / np.maximum(top, 1), 0, 1) * (usual.max() - usual.min() < 0.3 * usual.max())
        limit = np.where(top > 140, 140 + (top - 140) * (0.55 * gray + 0.94 * (1 - gray)), top)
        rgb = rgb * (limit / np.maximum(top, 1))[..., None] + np.clip(34 - top, 0, 14)[..., None]

    # squares of one color take turns, a little lighter and darker
    turn = (np.add.outer(np.arange(n), np.arange(m)) % 2 - 0.5) * 2
    tone = 1 + (0.012 if block else 0.045 if tool else 0.018) * turn * (0.4 + 0.6 * rng(1).random((n, m))) + (0.03 if block else 0.05) * (rng(2).random((n, m)) - 0.5) * 2
    tone = np.where(gap2, 1.0, tone)
    if not block:  # every patch of color is a small body: light on its upper left, dark on its lower right
        level0 = rgb.max(-1)
        differs = lambda dy, dx: np.clip((np.abs(beside(rgb, dy, dx) - rgb).max(-1) - 14) / 40, 0, 1)
        inner = solid & (ndimage.distance_transform_cdt(np.pad(solid, 1), "taxicab")[1:-1, 1:-1] >= 2)
        lit = 0.5 * (differs(-1, 0) + differs(0, -1)) - 0.5 * (differs(1, 0) + differs(0, 1))
        tone = tone * (1 + (0.20 if tool else 0.12) * lit * inner + (0.03 if tool else 0.012) * turn * inner * (level0 > 60))
    if kind == "brick":  # a brick is one body: light above, dark below
        tone = 1 + 0.5 * (tone - 1)

    if kind == "metal":
        tone = 1 + 0.35 * (tone - 1)

    # how much of an edge there is between two squares
    base_edge = 0.16 if kind == "brick" else 0.12 if kind == "metal" else 0.22 if block else 0.28
    def edge(dy, dx):
        other = beside(rgb, dy, dx)
        e = np.clip(np.abs(other - rgb).max(-1) / (45 if block else 40), base_edge, 1)
        if not block:
            e = np.minimum(e, 0.75)
        e = np.where(beside(gap2, dy, dx) != gap2, 1.4, np.where(gap2, 0.0, e))
        if seg2.any():
            e = np.where(beside(seg2, dy, dx) != seg2, 1.3, e)
        if not block:
            out_ = np.pad(solid, 1)[1 + dy:1 + dy + n, 1 + dx:1 + dx + m]
            e = np.where(out_, e, 1.0)
        return up(e.astype(np.float32))
    e_up, e_low, e_left, e_right = edge(-1, 0), edge(1, 0), edge(0, -1), edge(0, 1)
    ty, tx = (np.arange(n * k) % k)[:, None], (np.arange(m * k) % k)[None]
    first_y, last_y, first_x, last_x = ty == 0, ty == k - 1, tx == 0, tx == k - 1
    real = lambda e: np.clip((e - 0.32) / 0.68, 0, 1.6)  # no relief between squares of one color
    bevel_y = last_y * real(e_low) - first_y * real(e_up)
    bevel_x = last_x * real(e_right) - first_x * real(e_left)
    rim = np.maximum(np.maximum(first_y * e_up, last_y * e_low), np.maximum(first_x * e_left, last_x * e_right))
    corner = np.maximum.reduce([np.minimum(a, b) for a, b in ((first_y * e_up, first_x * e_left), (first_y * e_up, last_x * e_right),
                                                              (last_y * e_low, first_x * e_left), (last_y * e_low, last_x * e_right))])
    corner = np.clip((corner - 0.45) / 0.55, 0, 1)  # squares of one color lie flat beside each other

    # every square is a small pillow, lighter above and left, darker below and right, darkest at its lower right corner
    pillow = np.zeros((n * k, m * k), np.float32)
    pillow += 0.55 * (first_y | first_x) - 0.75 * (last_y | last_x) - 0.6 * (last_y & last_x) - 0.35 * ((first_y & last_x) | (last_y & first_x))
    pillow *= up((~gap2).astype(np.float32)) * (0.015 if block else 0.13 if tool else 0.09) * up(0.5 + rng(13).random((n, m)).astype(np.float32))

    # the surface: grain of the material, fine noise and a few dark pits
    H, W = n * k, m * k
    px = 2.0 * k  # the grain is as coarse as on the original grid
    part = lambda p, i: (lambda g: g / max(float(g.std()), 1e-3))(eng._grain(p["grain"], rng(i), H, W, px))
    grip_, gap_, solid_ = up(grip), up(gap2), up(solid)
    grain = part(params, 3)
    if sub:
        grain = np.where(grip_, part(sub, 4), grain)
    much = 1.0 if block else up(coarse.astype(np.float32))  # how much of its grain a material shows
    fine = eng._value_noise(rng(5), H, W, 1, 1) + 0.8 * eng._value_noise(rng(6), H, W, 2.2, 2.2)
    fine /= fine.std()
    pits = (eng._value_noise(rng(7), H, W, 1.3, 1.3) > 0.62) * (rng(8).random((H, W)) < 0.75)
    surface = np.clip(1.1 * grain + 0.3 * fine, -2, 2) if kind in ("wood", "metal") else np.clip(0.55 * grain + 0.75 * fine, -2, 2)
    amount = {"item": 0.048, "brick": 0.040, "wood": 0.045, "metal": 0.007}.get(kind, 0.045)
    if not block and params["facet"] > 0:
        amount = np.where(grip_, 0.05, 0.045)
    pits = pits * np.minimum(much, 1)
    shade = up((1 + (tone - 1) * (1 if block else np.clip(coarse + 0.25, 0.4, 1))).astype(np.float32)) * (1 + amount * much * surface - (0.05 if block else 0.07) * pits * (0.3 if kind == "metal" else 1))
    shade *= 1 + (-0.04 if block else 0.08 if params["f0"] or params["facet"] > 0 else np.where(grip_, 0.07, -0.05)) * rim * (1 + 0.4 * (last_y | last_x)) - (0.05 if block else 0.20) * corner
    if block and (gap.any() or seg.any()):  # bricks, boards and crystals have a dark, worn rim
        which = gap2 if gap.any() else seg2
        far = ndimage.distance_transform_edt(np.tile(up(which) == gap.any(), (3, 3)) == 0)[H:2 * H, W:2 * W]
        amount_ = {"brick": 0.24, "wood": 0.07}.get(kind, 0.16)
        shade *= 1 - amount_ * np.clip(1.5 - far / 2, 0, 1) * (up(which) != gap.any())
    if gap.any():  # the gap lies in the shadow of the piece above and beside it
        shade *= np.where(gap_, np.where(up(~beside(gap2, -1, 0)), 0.80, np.where(up(~beside(gap2, 0, -1)), 0.90, 1.0)), 1.0)
    shade *= 1 + pillow * (1 if block else np.clip(much + 0.3, 0.35, 1)) * {"metal": 0.5, "brick": 0.5}.get(kind, 1)
    metal = (kind == "metal") if block else bool(params["f0"]) and params["facet"] == 0
    if not block:  # polished metal and crystal have streaks along the diagonal, not dots
        streak = rng(12).standard_normal((H, W)).astype(np.float32)
        streak = np.mean([np.roll(streak, (-i, i), (0, 1)) for i in range(-5, 6)], 0)
        streak /= streak.std()
        shade *= 1 + np.where(grip_, 0.03, 0.03 if metal else 0.07) * np.clip(streak, -1.2, 2.4) * (tool or params["facet"] > 0)
    # use leaves its marks: soft smudges and a few long scratches on metal
    if metal:
        smudge = eng._value_noise(rng(14), H, W, 3.5 * k, 3.5 * k) + 0.6 * eng._value_noise(rng(15), H, W, 1.6 * k, 1.6 * k)
        smudge = (smudge - smudge.mean()) / max(float(smudge.std()), 1e-3)
        marks = np.zeros((H, W), np.float32)
        dice = rng(16)
        for _ in range(H * W // (420 if block else 260)):
            a, b, long = dice.integers(H), dice.integers(W), dice.integers(k, 4 * k)
            t = np.arange(long)
            lean = dice.choice([-1, 1]) if not block else dice.choice([0, 0, 1])
            a, b = (a + (t * lean if not block else t * lean // 3)) % H, (b + t) % W
            marks[a, b] += dice.choice([-1.0, 0.8]) * np.sin(np.pi * (t + 0.5) / long)
        shade *= 1 + np.where(grip_, 0, (0.022 if block else 0.055) * np.clip(smudge, -2, 2) + (0.045 if block else 0.09) * np.clip(marks, -1, 1))
    flat = np.where(grip_, sub["facet"] if sub else 0, params["facet"]) * solid_
    fx = fy = np.zeros((H, W), np.float32)
    if np.any(flat):
        fx, fy = eng._facets(rng(9), H, W, 1.3 * k)
        vein = (np.abs(fx - np.roll(fx, 1, 1)) + np.abs(fx - np.roll(fx, 1, 0)) > 1e-6) * (eng._value_noise(rng(17), H, W, 2.0 * k, 2.0 * k) > 0.5)
        shade *= (1 + 0.15 * (fx + fy) * (flat > 0)) * (1 + 0.16 * vein * (flat > 0))  # each facet faces its own way, with bright edges

    worn = eng._value_noise(rng(10), H, W, 5, 5) + 0.7 * eng._value_noise(rng(11), H, W, 2.6, 2.6)  # dents and scratches
    level = eng._lum(rgb)
    lift = np.clip((level - np.percentile(level[solid], 5)) / max(np.ptp(np.percentile(level[solid], (5, 95))), 50), 0, 1).astype(np.float32)
    u = k / 4
    if block:
        # plates, stones, bricks and boards are bodies with a rounded edge; the gaps between them are deep
        if kind == "metal":
            plate = blocks._frame(frame[..., :3].astype(np.float32), kind)
            pieces = join_plates(pieces, eng._lum(frame[..., :3].astype(np.float32)), plate if plate.any() else np.zeros((h, w), bool))
        body = np.where(gap2, 0, twice(pieces) + 1) if kind != "rock" else np.where(seg2, 2, 1)
        far = joints(np.where(gap2, 1, body + 1), k, True)
        depth = {"brick": 3.0, "wood": 3.4}.get(kind, 2.6)
        height = np.where(gap_, 0, depth) * u
        height = height + np.where(gap_, 0, {"metal": 0.9, "brick": 1.2, "wood": 1.5}.get(kind, 0.9) * u * np.minimum(far / ((0.35 if kind == "metal" else 0.9) * k), 1))
        if kind == "metal":
            height = height - 1.2 * u * np.exp(-far / (0.18 * k))  # a groove between plates
        steps = np.rint(3 * lift) / 3 if kind == "rock" else lift  # stones lie in ledges
        height = height + {"rock": 3.6, "metal": 1.0, "brick": 0.5, "wood": 0.3}.get(kind, 1.6) * u * up(steps) * ~gap_ * ~up(seg2)
        if seg.any():
            height = height + 2.4 * u * up(seg2) * np.minimum(far / (0.8 * k), 1) + 0.8 * u * up(seg2)
        ribs = np.zeros((H, W), np.float32)
        far = np.full((H, W), 99.0)
    else:
        height, ribs = construct(parts, roles, k, name)
        far = joints(parts, k)
        height = height + (0.9 if tool else 1.2) * u * up(lift)
        height = np.where(solid_, height - 1.3 * u * np.exp(-far / (0.35 * k)), 0)
    dark, light, shadow = occlusion(height, solid_, k, block)
    grit = {"rock": 0.45, "metal": 0.30, "brick": 0.65, "wood": 0.15}.get(kind, 0.75 if block else 0.12 if "orb" in roles.values() else 0.30 if tool or params["f0"] or params["facet"] > 0 else 0.75)
    fine_h = much * grit * worn + 0.22 * much * surface * params["grain_normal"] / 0.4 * (2.2 if kind == "wood" else 1) - 0.6 * pits * (0.3 if kind == "metal" else 1)
    # the slope of the form is the same all over one square, as in pixel art; edges and grain are finer
    def slopes(q, wide):
        if not wide:  # beyond the outline the surface goes on falling, so edges are rounded off
            iy, ix = ndimage.distance_transform_edt(~solid_, return_distances=False, return_indices=True)
            q = np.where(solid_, q, q[iy, ix] - 1.2 * u)
        return eng._scharr(q.astype(np.float32), wide)
    gx, gy = slopes(height, block)
    square = lambda q: up(q.reshape(n, k, m, k).mean((1, 3)))
    gx, gy = 0.5 * gx + 0.5 * square(gx), 0.5 * gy + 0.5 * square(gy)
    tx_, ty_ = eng._scharr(fine_h.astype(np.float32), block)
    small = 0.03 if block else 0.055
    sharp = -np.where(up(seg2), 0.55, 0.30)  # crystals have clear facets
    nx = -0.85 * gx - 0.35 * tx_ + sharp * fx * (flat > 0) + 0.25 * bevel_x + small * (last_x * 1.0 - first_x) * ~gap_
    ny = -0.85 * gy - 0.35 * ty_ + sharp * fy * (flat > 0) + 0.25 * bevel_y + small * (last_y * 1.0 - first_y) * ~gap_
    long = np.sqrt(1 + gx * gx + gy * gy)
    lamp = np.clip((0.50 * gx + 0.62 * gy) / long, -0.8, 0.8)  # light from above and the left
    if not block:  # the outline is dark already, and so is what is dark by nature
        rand = solid & (ndimage.distance_transform_cdt(np.pad(solid, 1), "taxicab")[1:-1, 1:-1] < 2)
        calm = np.where(up(rand), 0.4, 1) * up(np.clip(rgb.max(-1) / 130, 0.4, 1).astype(np.float32))
        cord = up(np.isin(parts, [i for i, q in roles.items() if q == "string"]))
        calm = np.where(cord, 0.12, calm)  # a string lies on top
        lamp = np.where(cord, 0.4 * lamp, lamp)
        shade *= (1 - 0.62 * dark * calm) * (1 + 0.16 * light) * (1 - 0.42 * shadow * calm) * (1 + 0.50 * lamp) * (1 - 0.30 * ribs)
        shade *= 1 - 0.30 * np.exp(-far / (0.25 * k)) * calm
        shade *= 1 + up(gleam.astype(np.float32)) * np.clip((lamp - 0.18) / 0.22, 0, 1) * up((rgb.max(-1) > 70).astype(np.float32))  # polished things catch the light
    else:
        shade *= (1 - {"metal": 0.30, "wood": 0.35, "brick": 0.42}.get(kind, 0.50) * dark) * (1 + 0.08 * light) * (1 - 0.22 * shadow) * (1 + 0.16 * lamp)
    dark = np.maximum(dark, 0.7 * shadow)

    alpha = up(art[..., 3]).copy()
    if not block:  # the corners of the outline are worn off by one texel
        free = np.pad(~solid_, 1, constant_values=True)
        a, b, c, d = free[:-2, 1:-1], free[2:, 1:-1], free[1:-1, :-2], free[1:-1, 2:]
        big = np.pad(twice(frame[..., 3] > 8), 1)
        alone = ~(big[:-2, 1:-1] | big[2:, 1:-1]) | ~(big[1:-1, :-2] | big[1:-1, 2:])
        if form is not None:  # everything else keeps its corners: thin slanted lines hang together by them
            alpha[solid_ & (a | b) & (c | d) & ~up(alone)] = 0
        solid_ = alpha > 8
    base = up(rgb)
    bright = np.clip((eng._lum(base) - stats["lo"]) / (stats["hi"] - stats["lo"]), 0, 1)
    hollow = np.maximum(np.maximum(gap_ * 0.9, dark), 0.35 * np.clip(rim - 0.3, 0, 1) * (last_y | last_x) + 0.4 * pits)
    out = list(gear._maps(base * shade[..., None], base, nx, ny, alpha, solid_, grip_ if sub else np.zeros((H, W), bool), params, sub, stats,
                          hollow, 0.35 + 0.45 * bright + 0.12 * surface * 0.5 + 0.12 * rim - 0.3 * hollow))
    if block:
        level = np.where(gap_, 0.0, np.where(up(seg2), 1.0, 0.45 if seg.any() else 0.9))
        out[1][..., 3] = np.clip(np.rint(255 - params["pom"] * (1 - level)), 1, 255)
    else:
        shine = np.clip(0.35 + 0.45 * bright + 0.25 * light - 0.5 * hollow - 0.12 * np.abs(surface) * much, 0, 1)
        for i, (m, f0) in made.items():
            q = up(parts == i) & solid_
            kind_ = SURFACE[m]
            if kind_["smooth"] is not None:
                lo, hi = kind_["smooth"]
                out[2][q, 0] = np.rint(lo + (hi - lo) * shine[q])
            out[2][q, 1] = f0
            if kind_["blue"] is not None:
                out[2][q, 2] = kind_["blue"]
        if line.any():
            draw_cord(out, ways, hair, k)
        if halo is not None:
            q = (out[0][..., 3] <= 8) & up(twice(halo[..., 3] > 0))
            out[0][q] = up(twice(halo))[q]
            out[2][q] = (0, 10, 0, 255)
    if block:  # nothing reflects no light at all
        out[2][..., 1] = np.maximum(out[2][..., 1], 10)
    return tuple(out)


def process(rgba, namespace, rel_path, spec, target: int, meta, kind: str):
    """Same contract as pixlli_engine.process_texture, for square frames of up to a quarter of the target size."""
    h, w = rgba.shape[:2]
    fw, fh, animated = eng._frame_layout(w, h, meta)
    _, params, sub = eng.resolve_params(spec, namespace, rel_path, kind, rgba)
    stats = eng._global_stats(rgba, params, sub)
    seed = zlib.crc32(f"{namespace}:{rel_path}".encode())
    rows = h // fh
    out = [np.empty((rows * target, target, 4), np.uint8) for _ in range(3)]
    for j in range(rows):
        maps = render(rgba[j * fh:(j + 1) * fh], target, params, sub, stats, seed, kind == "block", rel_path.rsplit("/", 1)[-1], "/".join(rel_path.split("/")[-2:]))
        for o, q in zip(out, maps):
            o[j * target:(j + 1) * target] = q
    return (*out, dict(frame=(fw, fh), out_frame=(target, target), frames=rows, animated=animated))
