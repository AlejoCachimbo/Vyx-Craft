"""Heads of the common tools, designed on a grid of 32 squares.

Most tools use the outline of the vanilla tool of their kind. Splitting those pixels only gives finer stairs, never a
good pickaxe, so these heads are drawn from what they are: an arched pickaxe with two points, an axe with a bowed edge
and a blunt back, a spade with a tip, a hoe with a flat blade. The colors come from the texture itself.

Coordinates: the shaft runs from the lower left to the upper right. d = x - y grows along it towards the head,
v = x + y - 33 runs across it (negative: upper left side).
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage

# the vanilla outlines, one number of 16 bits per row
OUTLINES = {
    "pick": (0, 0, 0x3E0, 0x7FC, 0x3FC, 0x3C, 0x7E, 0xEE, 0x1CE, 0x38E, 0x70E, 0xE04, 0x1C00, 0x3800, 0x3000, 0),
    "axe": (0, 0x60, 0xF0, 0x1F0, 0x3F8, 0x3F8, 0x1FC, 0xFC, 0x1D8, 0x380, 0x700, 0xE00, 0x1C00, 0x3800, 0x3000, 0),
    "shovel": (0, 0, 0x1C, 0x3E, 0x7E, 0xFE, 0x7C, 0xF8, 0x1D0, 0x380, 0x700, 0xE00, 0x3C00, 0x3800, 0x1800, 0),
    "hoe": (0, 0x1C0, 0x3E0, 0x1FC, 0x7C, 0x3C, 0x78, 0xE0, 0x1C0, 0x380, 0x700, 0xE00, 0x1C00, 0x3800, 0x3000, 0),
}
# left half of the pickaxe (the other one is its mirror image) and the hoe: row -> first and last square
PICK = {4: (16, 20), 5: (13, 22), 6: (11, 24), 7: (9, 25), 8: ((8, 11), (15, 25)), 9: (18, 25), 10: (20, 25), 11: (21, 25), 12: (22, 25)}
HOE = {3: (10, 18), 4: (9, 20), 5: (9, 22), 6: ((9, 16), (18, 23)), 7: ((9, 16), (19, 24)), 8: (20, 25), 9: (21, 25), 10: (22, 25), 11: (22, 24)}
STUB = {"pick": (26, 7), "hoe": (26, 7), "axe": (24, 9)}  # the end of the shaft that looks out behind the head
CROSS = ndimage.generate_binary_structure(2, 1)


def outline(kind: str) -> np.ndarray:
    return np.array([[row >> (15 - x) & 1 for x in range(16)] for row in OUTLINES[kind]], bool)


def _rows(rows: dict) -> np.ndarray:
    out = np.zeros((32, 32), bool)
    for y, spans in rows.items():
        for a, b in (spans if isinstance(spans[0], tuple) else (spans,)):
            out[y, a:b + 1] = True
    return out


def shape(kind: str) -> tuple[np.ndarray, np.ndarray]:
    """(squares of the head, brightness step 0 shade .. 3 glint) on the grid of 32."""
    y, x = np.mgrid[0:32, 0:32]
    d, v = (x - y).astype(float), (x + y - 33).astype(float)
    a = np.abs(v)
    tone = np.ones((32, 32), int)
    if kind == "pick":
        head = _rows(PICK) & (v <= 0)
        head |= np.pad(head, 2)[::-1, ::-1].T[0:32, 0:32]  # (x, y) -> (33 - y, 33 - x)
        depth = ndimage.distance_transform_cdt(np.pad(head, 1), "taxicab")[1:-1, 1:-1]
        outer = ndimage.distance_transform_cdt(np.pad(head | (d < 9), 1), "taxicab")[1:-1, 1:-1]
        tone = np.where(outer <= 2, 2, np.where(depth <= 2, 1, 2))
        tone[head & (a > 10)] = 3
        tone[head & (a < 3.1)] = 0
    elif kind == "axe":
        off = np.abs(d - 10)
        half = np.where(v < 0, np.minimum(3.9 + 5.2 * np.clip(-v / 12, 0, 1.2) ** 1.25, 8.0), 3.7)
        edge = -13.6 + 0.030 * off ** 2
        head = (off <= half) & (v >= edge) & (v <= 6.5)
        tone = np.where(v < edge + 3.2, 3, np.where(v < edge + 4.4, 1, np.where(d > 10, 2, 1)))
    elif kind == "shovel":
        # flat shoulders to step on, straight sides, a broad round front; dished, with a socket for the shaft
        half = np.minimum(6.6 * (1 - np.clip((d - 12.0) / 10.2, 0, 1) ** 2.0) ** 0.5, 4.6 + 0.7 * (d - 6))
        head = (d >= 6) & (d <= 22.5) & (a <= half)
        inner = 4.4 * (1 - np.clip((d - 12.0) / 7.6, 0, 1) ** 2.4) ** 0.6
        tone = np.where((a <= inner) & (d >= 9.5) & (d < 19.6), np.where(v > 0, 2, 1), np.where(v < 0, 3, 1))
        tone[head & (d >= 19.6)] = 3
        tone[head & (d < 9.5)] = 2
        tone[head & (a <= 1.1) & (d < 14)] = 3  # the socket runs out into the blade
    else:
        # a flat plate with a straight edge and a blunt end, on a bent neck
        head = _rows(HOE)
        tone = np.where(y <= 5, 2, 1)
        tone[head & (x <= 16)] = 2
        tone[head & (x == 17)] = 0  # the plate is a piece of its own
        tone[head & (x <= 16) & (y >= 6)] = 3  # the ground edge
        tone[head & (d >= 9) & (a < 3.1)] = 0
    for _ in range(2):  # no single squares on an edge; the two ends of a pickaxe may be one square wide
        full = np.pad(head, 1).astype(int)
        beside = full[:-2, 1:-1] + full[2:, 1:-1] + full[1:-1, :-2] + full[1:-1, 2:]
        head = head & ((beside >= 2) | ((kind == "pick") & (a > 14) & (beside == 1)))
    if kind == "axe":  # the upper corner of the edge is a corner, not a needle
        while 0 < head[np.argmax(head.any(1))].sum() < 3:
            head[np.argmax(head.any(1))] = False
    return head, tone


def _kind_of(solid: np.ndarray, kind: str | None) -> bool:
    return kind in OUTLINES and solid.shape == (16, 16) and int((solid ^ outline(kind)).sum()) <= 4


def redraw(kind: str | None, frame: np.ndarray, part0: np.ndarray, art: np.ndarray, part: np.ndarray, head: int, grip: int) -> bool:
    """Put the designed head on a tool with the vanilla outline (changes art and part, 32 x 32). Returns True if it did.

    head, grip: numbers of the two pieces in part0 (16 x 16) and part.
    """
    solid = frame[..., 3] > 8
    if art.shape[0] != 32 or not _kind_of(solid, kind):
        return False
    y, x = np.mgrid[0:32, 0:32]
    d, v = x - y, x + y - 33
    # the colors of the texture: the dark line above and below, and four steps of the metal
    py, px = np.mgrid[0:16, 0:16]
    rgb = frame[..., :3].astype(np.float32)
    own = (part0 == head) | (solid & (np.abs(px + py - 16) >= 2) & (px - py >= 2))  # with an outline as brown as the shaft
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    full = np.pad(solid, 1)
    over, below = ~full[:-2, 1:-1] | ~full[1:-1, :-2], ~full[2:, 1:-1] | ~full[1:-1, 2:]
    border, inside = own & (over | below), own & ~(over | below)
    if inside.sum() < 4 or border.sum() < 6:
        return False
    def dark_line(q):  # the outline that was drawn, without the light pixels that reach the edge
        c = rgb[q if q.sum() >= 2 else border]
        t = c @ np.array([0.299, 0.587, 0.114], np.float32)
        c = c[t <= max(np.percentile(t, 30), 0.7 * float(np.median(lum[inside])))]
        near = (np.abs(c[:, None] - c[None]).max(-1) < 14).sum(1)  # the color that most of the line has
        return np.median(c[np.abs(c - c[near.argmax()]).max(-1) < 14], 0)

    off = np.abs(px + py - 16) >= 3  # not the end of the shaft
    line_over, line_below = dark_line(border & over & ~below & off), dark_line(border & below & ~over & off)
    body = rgb[inside][np.argsort(lum[inside])]
    level = [body[int(f * (len(body) - 1))] for f in (0.10, 0.45, 0.75, 1.0)]
    middle = np.median(body, 0)  # one metal: a stray color only tints a step a little
    level = [w * c + (1 - w) * middle * c.mean() / max(middle.mean(), 1) for w, c in zip((0.3, 0.4, 0.75, 0.9), level)]
    strength = float(level[3].mean() / max(level[0].mean(), 1))
    if strength < 1.9:  # a flat drawing: spread the steps a little
        level = [np.clip(c * f, 0, 255) for c, f in zip(level, (0.76, 0.93, 1.06, 1.20))]

    shaft = (part == grip) & ((np.abs(v) <= 3) | (d <= 0))
    art[(part == grip) & ~shaft], part[(part == grip) & ~shaft] = 0, 0
    form, tone = shape(kind)
    art[part == head], part[part == head] = 0, 0
    keep = shaft & ((d <= 13) | ((np.abs(v) <= 2) & (d <= 16)))
    art[shaft & ~keep], part[shaft & ~keep] = 0, 0
    past = (part == grip) & (d > 11)
    art[past], part[past] = 0, 0
    # the shaft goes on up to the head, and its end looks out behind
    for k in np.argwhere((np.abs(v) <= 2) & (d > -12) & (d <= {"shovel": 8}.get(kind, 12)) & (part == 0) & ~form):
        for back in range(1, 12):
            a, b = k[0] + back, k[1] - back
            if a < 32 and b >= 0 and shaft[a, b]:
                art[k[0], k[1]], part[k[0], k[1]] = art[a, b], grip
                break
    if kind in STUB:
        cx, cy = STUB[kind]
        wood = rgb[part0 == grip]
        wood = wood[np.argsort(wood.sum(1))]
        end = (np.abs(x - cx) <= 1) & (np.abs(y - cy) <= 1)
        shade = np.where((x == cx + 1) | (y == cy + 1), 0.12, np.where((x == cx) & (y == cy), 0.9, 0.6))
        art[end, :3], art[end, 3], part[end] = wood[(shade[end] * (len(wood) - 1)).astype(int)], 255, grip
    if kind == "shovel":  # the solid knob at the end of the shaft stays as it was drawn
        big, own_ = np.repeat(np.repeat(frame, 2, 0), 2, 1), np.repeat(np.repeat(solid, 2, 0), 2, 1)
        end = d <= -17
        art[end], part[end] = big[end], np.where(own_, grip, 0)[end]
    form = form & (np.pad(form, 1)[2:, 1:-1] | np.pad(form, 1)[:-2, 1:-1] | np.pad(form, 1)[1:-1, 2:] | np.pad(form, 1)[1:-1, :-2])
    part[form], art[form, 3] = head, 255
    full = np.pad(part > 0, 1)
    up, left = form & ~full[:-2, 1:-1], form & ~full[1:-1, :-2]
    low = form & (~full[2:, 1:-1] | ~full[1:-1, 2:])
    art[form, :3] = np.clip(np.rint(np.array(level)[tone[form]]), 0, 255)
    art[up | left, :3] = np.rint(line_over)
    art[low & ~up, :3] = np.rint(line_below)
    if kind in ("axe", "hoe"):  # the ground edge itself is bright
        ground = (up | left) & (tone == 3) & (v < -11) if kind == "axe" else form & (tone == 3) & low
        art[ground, :3] = np.clip(np.rint(0.35 * line_over + 0.65 * level[2]), 0, 255)
    if kind == "pick":  # polished ends
        art[low & (np.abs(v) > 10), :3] = np.clip(np.rint(0.4 * line_below + 0.6 * level[0]), 0, 255)
        ends = form & (np.abs(v) > 15)
        art[ends, :3] = np.clip(np.rint(0.85 * level[3]), 0, 255)
    return True


def picture(kind: str) -> str:
    head, tone = shape(kind)
    full = np.pad(head, 1)
    rim = head & ~(full[:-2, 1:-1] & full[2:, 1:-1] & full[1:-1, :-2] & full[1:-1, 2:])
    return "\n".join("".join("." if not head[y, x] else "#" if rim[y, x] else "sml*"[tone[y, x]] for x in range(6, 31)) for y in range(0, 25))


if __name__ == "__main__":
    for rows in zip(*(picture(k).split("\n") for k in OUTLINES)):
        print("  ".join(rows))
