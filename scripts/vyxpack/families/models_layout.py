"""Which rectangles of a model sheet are faces of boxes. A face is (top, left, height, width) in pixels of the original."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import ndimage

FACES = Path(__file__).with_name("models_faces.json")  # found by models_scan.py
CLEAR = 8


def box(u, v, w, h, d) -> list[tuple]:
    """The six faces of a box as the game unwraps it. Width, height and depth as in the code of the models."""
    w, h, d = abs(w), abs(h), abs(d)
    out = [(v, u + d, d, w), (v, u + d + w, d, w), (v + d, u, h, d), (v + d, u + d, h, w), (v + d, u + d + w, h, d), (v + d, u + d + w + d, h, w)]
    return [f for f in out if f[2] > 0 and f[3] > 0]


def boxes(*b) -> list[tuple]:
    return [f for q in b for f in box(*q)]


BODY = boxes((0, 0, 8, 8, 8), (32, 0, 8, 8, 8), (16, 16, 8, 12, 4), (40, 16, 4, 12, 4), (0, 16, 4, 12, 4))
BOAT = boxes((0, 0, 28, 16, 3), (0, 19, 18, 6, 2), (0, 27, 16, 6, 2), (0, 35, 28, 6, 2), (0, 43, 28, 6, 2),
             (62, 0, 2, 2, 18), (62, 20, 2, 2, 18), (62, 0, 1, 6, 7), (62, 20, 1, 6, 7), (0, 76, 12, 8, 12), (0, 59, 12, 4, 12), (0, 59, 2, 4, 1))
KNOWN = {  # name: (width, height of the sheet, faces)
    "armor": (64, 32, BODY),
    "skin": (64, 64, BODY + boxes((16, 48, 4, 12, 4), (32, 48, 4, 12, 4), (0, 32, 4, 12, 4), (16, 32, 8, 12, 4), (40, 32, 4, 12, 4), (0, 48, 4, 12, 4), (48, 48, 4, 12, 4))),
    "slim": (64, 64, BODY[:18] + boxes((40, 16, 3, 12, 4), (0, 16, 4, 12, 4), (16, 48, 4, 12, 4), (32, 48, 3, 12, 4), (0, 32, 4, 12, 4), (16, 32, 8, 12, 4), (40, 32, 3, 12, 4),
                                       (0, 48, 4, 12, 4), (48, 48, 3, 12, 4))),
    "chest": (64, 64, boxes((0, 0, 14, 5, 14), (0, 19, 14, 10, 14), (0, 0, 2, 4, 1))),
    "half": (64, 64, boxes((0, 0, 15, 5, 14), (0, 19, 15, 10, 14), (0, 0, 1, 4, 1))),
    "bed": (64, 64, boxes((0, 0, 16, 16, 6), (0, 22, 16, 16, 6), (50, 0, 3, 3, 3), (50, 6, 3, 3, 3), (50, 12, 3, 3, 3), (50, 18, 3, 3, 3))),
    "sign": (64, 32, boxes((0, 0, 24, 12, 2), (0, 14, 2, 14, 2))),
    "hanging": (64, 32, boxes((0, 12, 14, 10, 2), (0, 0, 16, 2, 4)) + [(6, 0, 6, 3), (6, 6, 6, 3), (6, 14, 6, 12)]),
    "shulker": (64, 64, boxes((0, 0, 16, 12, 16), (0, 28, 16, 8, 16), (0, 52, 6, 6, 6))),
    "pot": (32, 32, [(0, 8, 8, 8), (0, 16, 8, 8), (13, 0, 14, 14), (13, 14, 14, 14)] + [(8, x, 3, 8) for x in (0, 8, 16, 24)] + [(11, x, 1, 6) for x in (0, 6, 12, 18)]),
    "shield": (64, 64, boxes((0, 0, 12, 22, 1), (26, 0, 2, 6, 6))),
    "elytra": (64, 32, boxes((22, 0, 10, 20, 2), (0, 0, 10, 16, 1))),
    "banner": (64, 64, boxes((0, 0, 20, 40, 1), (44, 0, 2, 42, 2), (0, 42, 20, 2, 2))),
    "bell": (32, 32, boxes((0, 0, 6, 7, 6), (0, 13, 8, 2, 8))),
    "minecart": (64, 32, boxes((0, 10, 20, 16, 2), (0, 0, 16, 8, 2))),
    "conduit": (32, 16, boxes((0, 0, 6, 6, 6))),
    "cage": (32, 16, boxes((0, 0, 8, 8, 8))),
    "wind": (64, 32, boxes((0, 0, 16, 16, 16))),
    "book": (64, 32, [(0, 0, 10, 6), (0, 16, 10, 6), (0, 12, 10, 2), (10, 24, 8, 5)] + boxes((0, 10, 5, 8, 1), (12, 10, 5, 8, 1))),
    "trident": (32, 32, boxes((0, 6, 1, 25, 1), (4, 0, 3, 2, 1), (4, 3, 1, 4, 1), (0, 0, 1, 4, 1))),
    "horse": (64, 64, boxes((0, 32, 10, 10, 22), (0, 35, 4, 12, 7), (0, 13, 6, 5, 7), (56, 36, 2, 16, 2), (0, 25, 4, 5, 5), (19, 16, 2, 3, 1),
                              (48, 21, 4, 11, 4), (42, 36, 3, 14, 4))),
    "boat": (128, 128, BOAT),
    "raft": (128, 128, boxes((0, 0, 28, 20, 4), (0, 24, 2, 2, 18), (0, 44, 2, 2, 18), (0, 24, 1, 6, 7), (0, 44, 1, 6, 7),
                               (0, 76, 12, 8, 12), (0, 59, 12, 4, 12), (0, 59, 2, 4, 1))),
}
NAMES = [(re.compile(q), names) for q, names in (
    (r"/signs?/hanging/|hanging_signs?/", ("hanging",)), (r"/signs/", ("sign",)), (r"chest_boat/", ("boat", "raft")), (r"/bed/|_bed$", ("bed",)),
    (r"(^|[/_])(left|right)(_|$)", ("half",)), (r"chest", ("chest",)), (r"shulker", ("shulker",)), (r"decorated_pot_base", ("pot",)), (r"elytra|cape|wings", ("elytra",)),
    (r"shield", ("shield",)), (r"banner", ("banner",)), (r"bell", ("bell",)), (r"minecart", ("minecart",)),
    (r"conduit/wind", ("wind",)), (r"cage", ("cage",)), (r"conduit/base", ("conduit",)),
    (r"book|logbook", ("book",)), (r"trident", ("trident",)), (r"horse", ("horse",)), (r"armou?r|_layer|accessor|curios", ("armor", "skin", "slim")), (r".", ("armor",)))]


def scaled(w: int, h: int, faces, fw: int, fh: int) -> list[tuple]:
    """Faces of a sheet of w x h, in pixels of a picture of fw x fh, without doubles and clipped to the picture."""
    out = {}
    for y, x, a, b in faces:
        y0, x0, y1, x1 = (round(v) for v in (y * fh / h, x * fw / w, (y + a) * fh / h, (x + b) * fw / w))
        y0, x0, y1, x1 = max(y0, 0), max(x0, 0), min(y1, fh), min(x1, fw)
        if y1 > y0 and x1 > x0:
            out[y0, x0, y1 - y0, x1 - x0] = None
    return list(out)


def drawn(rgba: np.ndarray) -> np.ndarray:
    """Where there is a picture. A few sheets have a ground of one color instead of an empty one."""
    solid = rgba[..., 3] > CLEAR
    if solid.mean() > 0.97:
        code = rgba[..., :3].astype(int) @ (65536, 256, 1)
        ground, count = np.unique(code, return_counts=True)
        if count.max() > 0.3 * code.size:
            solid = solid & (code != ground[count.argmax()])
    return solid


def fit(rgba: np.ndarray, w: int, h: int, faces, least: float = 0.7, guess: bool = True) -> tuple[float, list[tuple]]:
    """How well these faces explain the picture (0 to about 1.2), and the faces in its pixels. least: share of the picture they must cover.
    guess: nothing but the picture says that the model belongs to this sheet."""
    fh, fw = rgba.shape[:2]
    if not faces or fw * h != fh * w or min(fw, w) * (max(fw, w) // min(fw, w)) != max(fw, w):
        return 0.0, []
    faces = scaled(w, h, faces, fw, fh)
    solid = drawn(rgba)
    if not solid.any():
        return 0.0, []
    inside = np.zeros((fh, fw), bool)
    line = [np.zeros((fh + 1, fw), bool), np.zeros((fh, fw + 1), bool)]  # borders between rows, and between columns
    for y, x, a, b in faces:
        if not solid[y:y + a, x:x + b].any():
            continue
        inside[y:y + a, x:x + b] = True
        line[0][[y, y + a], x:x + b] = True
        line[1][y:y + a, [x, x + b]] = True
    cover = (solid & inside).sum() / solid.sum()
    if cover < least:
        return 0.0, []
    filled = (solid & inside).sum() / inside.sum()
    rgb = rgba[..., :3].astype(np.float32)
    outline = hits = 0
    on, off = [], []
    for axis in (0, 1):
        at = line[axis][1:-1] if axis == 0 else line[axis][:, 1:-1]
        a, b = (solid[:-1], solid[1:]) if axis == 0 else (solid[:, :-1], solid[:, 1:])
        rim = a != b
        outline, hits = outline + rim.sum(), hits + (rim & at).sum()
        d = np.abs(np.diff(rgb, axis=axis)).max(-1)
        on.append(d[a & b & at])
        off.append(d[a & b & ~at])
    on, off = np.concatenate(on), np.concatenate(off)
    edge = float(np.clip((on.mean() + 2) / (off.mean() + 2) - 1, 0, 1.5) / 1.5) if len(on) > 7 and len(off) else 0.0
    align = hits / outline if outline > 11 else edge
    mark = cover ** 4 * (0.30 * filled + 0.70 * align + 0.2 * edge)
    if guess:  # many borders where the picture shows none: a model with other, smaller boxes
        idle = (on <= max(4, 1.5 * off.mean() if len(off) else 0)).sum() / solid.sum()
        mark -= 2 * max(idle - 0.2, 0)
    return max(float(mark), 0.0), faces


def known_for(t: str, rgba: np.ndarray) -> tuple[float, str | None]:
    """The layout of the game that the name of a sheet stands for, and how sure that is."""
    names = next(n for q, n in NAMES if q.search(t))
    mark, _, name = max((fit(rgba, *KNOWN[n], 0.8 if names[0] == "armor" else 0.5, False)[0], -i, n) for i, n in enumerate(names))
    if not mark:
        return 0.0, None
    return mark + (0.0 if names == ("armor",) else 0.5 if KNOWN[name][0] == rgba.shape[1] else 0.25), name


@lru_cache(1)
def found() -> dict:
    return json.loads(FACES.read_text()) if FACES.exists() else {}


def faces_of(t: str, rgba: np.ndarray) -> tuple[str | None, list[tuple], float]:
    """(name of the layout of the game or None, faces, pixels of the picture for one of the model) of one frame of a sheet."""
    q = found().get(t)
    if q is None:  # a texture that is newer than the last scan
        mark, name = known_for(t, rgba)
        q = name if mark > 0.5 else []
    if isinstance(q, str):
        return q, scaled(*KNOWN[q], rgba.shape[1], rgba.shape[0]), rgba.shape[1] / KNOWN[q][0]
    return None, [tuple(f) for f in q[1:]], q[0] if q else 0


def regions(faces, solid: np.ndarray) -> tuple[np.ndarray, list[tuple]]:
    """Number of the face of every pixel (0: empty), and the rectangle of face 1, 2, ... Of two faces that overlap, the larger one keeps the pixels."""
    at, rects = np.zeros(solid.shape, int), []
    for y, x, a, b in sorted(faces, key=lambda f: (-f[2] * f[3], f)):
        view = at[y:y + a, x:x + b]
        free = (view == 0) & solid[y:y + a, x:x + b]
        if not free.any():
            continue
        if (view == 0).all():
            rects.append((y, x, a, b))
            view[free] = len(rects)
            continue
        spots, _ = ndimage.label(free)
        for i, sl in enumerate(ndimage.find_objects(spots)):
            rects.append((y + sl[0].start, x + sl[1].start, sl[0].stop - sl[0].start, sl[1].stop - sl[1].start))
            view[spots == i + 1] = len(rects)
    rest, k = ndimage.label(solid & (at == 0))
    for i, sl in enumerate(ndimage.find_objects(rest)):
        q = rest[sl] == i + 1
        for y, x, a, b in single(q) or [(0, 0, *q.shape)]:
            rects.append((y + sl[0].start, x + sl[1].start, a, b))
            view = at[sl][y:y + a, x:x + b]
            view[q[y:y + a, x:x + b]] = len(rects)
    return at, rects


def single(q: np.ndarray) -> list[tuple]:
    """The faces of an unknown island, if it has the outline of one unwrapped box."""
    h, w = q.shape
    for d in range(1, min(h - 1, w // 2 - 1) + 1) if not w % 2 and w > 3 else ():
        want = np.zeros((h, w), bool)
        want[d:], want[:d, d:w - d] = True, True
        if (want == q).all():
            return box(0, 0, w // 2 - d, h - d, d)
    return []
