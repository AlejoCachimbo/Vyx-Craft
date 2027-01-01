"""Family built: bricks, planks, logs, doors, metal blocks, glass, cloth and decorative blocks.

How a texture is drawn here:
  study()    what it is: materials, direction of the grain, and zones: joints (deep), rims (high), rings of a log (steps down), or only tones
  redraw()   the 32 grid: joints of one square, diagonals with half the step, wood and bark with finer strips
  relief()   height of every square. Each brick or board is solved alone, so all of them stand equally high above the joints
  bevel()    the sloped edge of bricks, boards and frames
  surface()  quiet grain: fibres along the board, brushed metal, woven cloth, pits in stone. It repeats from block to block
  core.render() then draws walls, light and shade.
"""
from __future__ import annotations

import functools
import io
import pickle
import re
import zlib
from dataclasses import dataclass, field, replace

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from scripts.pixlli import pixlli_engine as eng
from scripts.vyxpack import core, draw32
from scripts.vyxpack import family as F
from scripts.vyxpack.core import LUM, Look, Mat, up

PAD = 3
JOINT, RIM = 1, 2  # zones; 0 is the body


@dataclass
class Stuff:
    """One material: how its tones become height, how smooth it is, and its LabPBR numbers."""
    tol: float  # tones that differ by less are one plate
    step: float  # height of a small step
    more: float  # extra height for a large one
    gloss: tuple[float, float]
    grain: str  # a surface of surface()
    jitter: float = 0.0  # difference between single squares on the 32 grid
    f0: int = 10
    sss: int = 0


STUFF = {
    "stone": Stuff(7, 0.24, 0.45, (44, 92), "stone", 0.026), "brick": Stuff(8, 0.20, 0.40, (36, 84), "stone", 0.024), "tile": Stuff(7, 0.22, 0.45, (80, 136), "fine", 0.012),
    "wood": Stuff(7, 0.24, 0.62, (54, 104), "wood", 0.028), "bark": Stuff(6, 0.40, 0.85, (18, 58), "bark", 0.030), "end": Stuff(9, 0.16, 0.30, (48, 92), "stone", 0.020),
    "metal": Stuff(5, 0.26, 0.60, (132, 192), "metal", 0.010, 230), "rough": Stuff(7, 0.36, 0.60, (78, 140), "stone", 0.026, 230),
    "patina": Stuff(7, 0.22, 0.45, (46, 88), "stone", 0.018),
    "paint": Stuff(6, 0.24, 0.62, (112, 164), "fine", 0.014), "plain": Stuff(7, 0.28, 0.55, (62, 116), "fine", 0.014), "plaster": Stuff(3, 0.10, 0.30, (40, 66), "fine", 0.016),
    "glaze": Stuff(8, 0.14, 0.22, (206, 238), "none", 0.008), "glass": Stuff(10, 0.20, 0.40, (234, 252), "none"), "cloth": Stuff(4, 0.16, 0.40, (14, 38), "cloth", 0.010),
    "leather": Stuff(6, 0.30, 0.50, (48, 92), "leather", 0.016), "gem": Stuff(8, 0.34, 0.50, (180, 236), "none", 0.008),
}
KIND = {"brick": "brick", "terracotta": "plaster", "wood_planks": "wood", "wood_log": "bark", "wood_stripped": "wood", "glass": "glass", "stained_glass": "glass",
        "fabric_wool": "cloth", "leather_hide": "leather"}

SHEET = re.compile(r"connected|(^|/)ctm/|_ctm(_|$)")
ENDS = re.compile(r"_(log|wood|stem|hyphae|trunk|pole|post)\w*_(top|end|inner)|_top(_|$)|_end(_|$)|(log|stem)_(top|end)")
LEAF = re.compile(r"door|hatch|gate|shutter")
LAID = re.compile(r"brick|tile|plank|board|parquet|shingle|siding|floor|paving|pav(er|ing)|slab|cobble|masonry|herringbone|basketweave|ashlar|mosaic")
FITTED = re.compile(r"door|barrel|cabinet|chest|drawer|shel(f|ves)|hatch|gate|beehive|crate|lectern|table|storage")  # wooden things with iron fittings
WORN = re.compile(r"(?<=[/_])(cracked|mossy|overgrown|worn|damaged|infested|weathered|burnt)_|_(cracked|mossy|overgrown|worn|damaged)(?=_|$)")
ROUND = re.compile(r"cannon|barrel|breech|pillar|tank|shaft|pole|chamber|pipe")  # their dark sides are the shade of a round thing, not a frame
HOT = re.compile(r"smoldering|brimwood|molten|magma|lava|ember|blazing|infernal|scorch")
LIT = re.compile(r"(_|/)(on|lit|active|powered|burning)(_|$)|lantern|lamp|light(?!_|ning|blue|gray|er)|glow|runic|rune")


@dataclass
class Plan:
    """What study() found out about one drawing. All arrays have one value for each pixel."""
    part: np.ndarray
    stuff: dict[int, Stuff]
    zone: np.ndarray
    level: dict[int, float] = field(default_factory=dict)  # height of each zone
    lift: np.ndarray | None = None  # extra height
    axis: str = ""  # direction of the grain: h, v or nothing
    wrap: bool = False
    glow: np.ndarray | None = None
    laid: bool = False  # made of bricks or boards
    square: bool = True  # no half steps on diagonals
    strips: bool = False  # planks, bark and stripped logs: their strips may end anywhere
    power: float = 1.0  # dark drawings have small differences in tone, which count for more
    goes_on: int | None = None  # the row (0 or -1) where the other half of a door follows
    thin: np.ndarray | None = None  # joints one pixel wide that run sideways (1), up (2) or both (3)


# ---------------------------------------------------------------- reading the drawing

def at(a: np.ndarray, dy: int, dx: int, wrap: bool) -> np.ndarray:
    """The neighbor (dy, dx) of every place; over an edge that does not repeat, the place at the edge."""
    if wrap:
        return np.roll(a, (-dy, -dx), (0, 1))
    h, w = a.shape[:2]
    return a[np.clip(np.arange(h) + dy, 0, h - 1)][:, np.clip(np.arange(w) + dx, 0, w - 1)]


def pieces(free: np.ndarray, wrap: bool) -> np.ndarray:
    """Number of the connected piece each place belongs to, -1 outside. Pieces run on over the edge of a repeating face."""
    h, w = free.shape
    a = np.arange(h * w).reshape(h, w)
    i, j = [], []
    for dy, dx in ((0, 1), (1, 0)):
        keep = free & np.roll(free, (-dy, -dx), (0, 1))
        if not wrap:
            keep[h - 1 if dy else slice(None), w - 1 if dx else slice(None)] = False
        i.append(a[keep])
        j.append(np.roll(a, (-dy, -dx), (0, 1))[keep])
    i, j = np.concatenate(i), np.concatenate(j)
    _, n = connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(h * w, h * w)), directed=False)
    return np.where(free, n.reshape(h, w), -1)


def lines(q: np.ndarray, wrap: bool, least: int, cut: np.ndarray | None = None) -> np.ndarray:
    """Places on lines that run sideways, one pixel high, and lie lower in q than what is above and below. They end at the places of cut."""
    h, w = q.shape
    depth = np.minimum(at(q, -1, 0, wrap), at(q, 1, 0, wrap)) - q
    if not wrap:  # a line along the edge counts when it is lower than its one neighbor
        depth[0], depth[-1] = q[1] - q[0], q[-2] - q[-1]
    need = max(5.0, 0.35 * float(q.std()))
    deep = np.tile(depth, (1, 3)) if wrap else depth
    on = deep > 0.4 * need
    for gap in (1, 2):  # a small gap belongs to the line, if it is not a hill
        on |= ndimage.binary_closing(np.pad(on, ((0, 0), (3, 3))), np.ones((1, gap + 1)))[:, 3:-3] & (deep > (-0.8 if gap > 1 else -3.0) * need)
    if cut is not None:
        on &= ~(np.tile(cut, (1, 3)) if wrap else cut)
    runs, n = ndimage.label(on, [[0, 0, 0], [1, 1, 1], [0, 0, 0]])
    size = np.bincount(runs.ravel(), minlength=n + 1)
    mean = np.bincount(runs.ravel(), np.clip(deep, -50, 3 * need).ravel(), n + 1) / np.maximum(size, 1)
    keep = (size >= least) & (mean > need)
    keep[0] = False
    out = keep[runs]
    return out[:, w:2 * w] if wrap else out


def held(line: np.ndarray, other: np.ndarray, wrap: bool) -> np.ndarray:
    """The sideways lines whose two ends meet another line or the edge of the face. Loose ends are cracks or grain."""
    h, w = line.shape
    wide, ends = (np.tile(a, (1, 3)) if wrap else a for a in (line, other))
    runs, n = ndimage.label(wide, [[0, 0, 0], [1, 1, 1], [0, 0, 0]])
    keep = np.zeros(n + 1, bool)
    for i, (row, span) in enumerate(ndimage.find_objects(runs), 1):
        y, a, b = row.start, span.start, span.stop
        stop = lambda x: x < 0 or x >= wide.shape[1] or ends[y, x]
        keep[i] = (stop(a - 1) or stop(a - 2) or ends[y, a]) and (stop(b) or stop(b + 1) or ends[y, b - 1])
    out = keep[runs]
    return out[:, w:2 * w] if wrap else out


def joints(rgb: np.ndarray, lum: np.ndarray, solid: np.ndarray, wrap: bool, both: bool, boards: bool):
    """(places of the joints, 1 + 2 by direction) between bricks or boards, or None. both: the joints may be lighter than the bricks, too.
    boards: the seams of boards run through the whole face, and only butt joints are short."""
    best, top = None, 0.0
    views = [(lum, 1.25)] + [(-lum, 1.0)] * both  # what joints are low in, and how much we trust it
    pale = 170 * tint(rgb)[1]
    if both and pale[solid].std() > 14:  # gray mortar between red bricks: as bright as they are, but without color
        views += [(pale, 1.0), (-pale, 0.9)]
    for view, trust in views:
        q = np.where(solid, view, view[solid].mean()).astype(np.float32)
        side, high = lines(q, wrap, 3), lines(q.T, wrap, 3).T
        full = lambda a, axis: a & (a.mean(axis, keepdims=True) > 0.72)
        if boards:
            flip = full(high, 0).sum() > full(side, 1).sum()
            side, high = (side, full(high, 0)) if flip else (full(side, 1), high)
            long = high if flip else side
            short = lines(q, wrap, 2, long) if flip else lines(q.T, wrap, 2, long.T).T
            side, high = (short, long) if flip else (long, short)
        else:  # the main courses first; upright joints end at them
            main = full(side, 1)
            if main.any():
                high = lines(q.T, wrap, 2, main.T).T
                side = main | lines(q, wrap, 6)
        for _ in range(3):
            high = held(high.T, side.T, wrap).T
            side = held(side, high, wrap)
        net = (side | high) & solid
        if not 0.04 < net.sum() / solid.sum() < 0.5:
            continue
        p = pieces(solid & ~net, wrap)
        size = np.bincount(p[p >= 0].ravel())
        size = size[size > 0]
        whole = size[size >= 5]
        if len(whole) < 2 or whole.max() > 0.72 * solid.sum():
            continue
        small = size[size < 5].sum() / solid.sum()
        score = min(len(whole), 10) * (1 - 2 * small) * trust
        if score > top:
            best, top = (net, np.where(net, side + 2 * high, 0)), score
    return best


@functools.cache
def originals() -> dict:
    """All original pictures, for the few textures that take their joints from another one."""
    from scripts.vyxpack.plan import TEXTURES
    return pickle.loads(TEXTURES.read_bytes())


def face_of(t: F.Tex, sheet: np.ndarray) -> np.ndarray:
    """The plain block of a sheet of joined faces (or the first face), which the sheet is measured by, so that both come out alike."""
    plain = originals().get(re.sub("_connected$", "", t.id))
    if plain and t.id.endswith("_connected"):
        a = np.array(Image.open(io.BytesIO(plain[0])).convert("RGBA"))
        if a.shape == (16, 16, 4):
            return a
    return sheet[:16, :16] if (sheet[:16, :16, 3] > core.CLEAR).any() else sheet


def joints_of_sibling(t: F.Tex, main: str):
    """Cracked and mossy bricks have the joints of the whole ones. Their own are broken by the cracks."""
    whole = WORN.sub("", t.id)
    if whole == t.id or whole not in originals():
        return None
    a = np.array(Image.open(io.BytesIO(originals()[whole][0])).convert("RGBA"))
    if a.shape != t.rgba.shape:
        return None
    rgb = a[..., :3].astype(np.float32)
    return joints(rgb, rgb @ LUM, a[..., 3] > core.CLEAR, F.repeats(a), main != "wood", main == "wood")


def rim_of(lum: np.ndarray, solid: np.ndarray, alpha: np.ndarray, need: float) -> np.ndarray | None:
    """The border of one pixel all around, if it differs from what it encloses."""
    h, w = lum.shape
    if min(h, w) < 8 or not (solid[0].all() and solid[-1].all() and solid[:, 0].all() and solid[:, -1].all()):
        return None
    hits = [np.abs(a - b) > need for a, b in ((lum[0], lum[1]), (lum[-1], lum[-2]), (lum[:, 0], lum[:, 1]), (lum[:, -1], lum[:, -2]))]
    veil = [np.abs(a.astype(int) - b) > 20 for a, b in ((alpha[0], alpha[1]), (alpha[-1], alpha[-2]), (alpha[:, 0], alpha[:, 1]), (alpha[:, -1], alpha[:, -2]))]
    if min(float((a | b)[1:-1].mean()) for a, b in zip(hits, veil)) < 0.6:
        return None
    out = np.zeros((h, w), bool)
    out[0], out[-1], out[:, 0], out[:, -1] = True, True, True, True
    return out


def ring_steps(lum: np.ndarray, strict: float = 0.9) -> np.ndarray | None:
    """Steps down from the bark to the heart of a cut log, or None if the drawing has no rings."""
    h, w = lum.shape
    if h != w or h < 12:
        return None
    k = np.minimum.reduce([a for y, x in [np.mgrid[0:h, 0:w]] for a in (y, x, h - 1 - y, w - 1 - x)])
    mean = np.array([lum[k == i].mean() for i in range(h // 2)])
    even = np.array([lum[k == i].std() for i in range(h // 2)])
    if even[1:].mean() > strict * max(lum.std(), 4) or np.abs(np.diff(mean)).max() < 4:
        return None
    step = np.concatenate([[0], np.cumsum(np.abs(np.diff(mean)) > 3.5)])
    return -0.34 * step[k].astype(np.float32)


def grain_axis(lum: np.ndarray, solid: np.ndarray, usual: str) -> str:
    """The direction in which the drawing changes least."""
    if solid.sum() < 20:
        return usual
    down = np.abs(np.diff(lum, axis=0))[solid[1:] & solid[:-1]]
    side = np.abs(np.diff(lum, axis=1))[solid[:, 1:] & solid[:, :-1]]
    down, side = float(np.minimum(down, 40).mean()) if len(down) else 0, float(np.minimum(side, 40).mean()) if len(side) else 0
    return "h" if down > 1.2 * side else "v" if side > 1.2 * down else usual


def tint(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(hue in degrees, saturation)."""
    hi, lo = rgb.max(-1), rgb.min(-1)
    span = np.maximum(hi - lo, 1e-3)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.select([hi == r, hi == g], [(g - b) / span % 6, (b - r) / span + 2], (r - g) / span + 4) * 60
    return hue, (hi - lo) / np.maximum(hi, 1)


def materials(t: F.Tex, rgb: np.ndarray, solid: np.ndarray, lum: np.ndarray, preset: str, params: dict, usual: float, mid: float):
    """(part of each pixel, the stuff of each part, name of the main stuff). usual, mid: middle saturation and brightness of the block."""
    path, name = t.path, t.name
    part = solid.astype(int)
    hue, sat = tint(rgb)
    warm = (hue > 15) & (hue < 52) & (sat > 0.25)

    def made(main: str, **change) -> Stuff:
        return Stuff(**{**STUFF[main].__dict__, **change})

    if t.ns == "railways" and "/palettes/" in path and not re.search("paint_pitcher|flywheel", name):
        return locometal(rgb, solid, lum, hue, sat, name)
    if re.search("glazed", name):
        return part, {1: STUFF["glaze"]}, "glaze"
    if re.search("raw_\\w+", name) and preset.startswith("metal_"):
        return part, {1: made("rough", f0=params.get("f0") or 230)}, "rough"
    if re.search(r"concrete|terracotta|shulker|hempcrete", name) and preset in ("terracotta", "brick") and "brick" not in name:
        return part, {1: STUFF["plaster" if "shulker" not in name else "tile"]}, "plaster"
    if preset == "metal_rusted" or re.search("copper|verdigris", path) and preset.startswith("metal_"):
        age = 1 if "exposed" in path else 2 if re.search("weathered|oxidized", path) else 0
        green = solid & (rgb[..., 1] > 0.90 * rgb[..., 0]) & (sat > 0.10) & (hue > (40 if age == 1 else 56))  # the first oxide is tan
        f0 = params.get("f0") or 234
        f0 = 234 if "copper" in path else f0
        gloss = ((118, 178), (92, 142), (72, 116))[age]
        part = np.where(green, 2, part)
        gray = solid & (sat < 0.16) & (usual > 0.3)
        part = np.where(gray, 3, part)
        return part, {1: made("metal", f0=f0, gloss=gloss), 2: STUFF["patina"], 3: made("metal", f0=230, gloss=(90, 140))}, "metal"
    if preset.startswith("metal_"):
        f0 = params.get("f0") or 230
        if f0 == 230 and usual > 0.34:
            f0 = 255
        elif f0 == 230 and mid < 72:
            f0 = 255  # a dark alloy
        gloss = (100, 156) if preset == "metal_dark" else STUFF["metal"].gloss
        if usual < 0.22:  # colored things on gray metal are paint, glass or wood
            part = np.where(solid & (sat > usual + 0.30) & (lum > 24), 2, part)
            gold = (part == 2) & (hue > 34) & (hue < 54) & (sat > 0.45) & (lum > 120)
            if gold.any() and not re.search("hazard|strip|caution|warn", path):  # fittings of brass or gold, with their darker side
                part = np.where((part == 2) & (hue > 14) & (hue < 58) & ndimage.binary_dilation(gold, iterations=2), 3, part)
        if "brass" in path:
            f0 = 234
        return part, {1: made("metal", f0=f0, gloss=gloss), 2: STUFF["paint"], 3: made("metal", f0=234 if t.ns.startswith("create") or "brass" in path else 231)}, "metal"
    main = KIND.get(preset, "plain")
    if main == "bark" and (ENDS.search(name) or ring_steps(lum, 0.35) is not None):
        main = "end"
    if main == "wood" and re.search("_(log|stem)\\w*_(top|end)", name):
        main = "end"
    if main == "brick" and not re.search("brick|cobble|stone|slate|tuff|granite|diorite|andesite|rock", name) and re.search("tile|porcelain|marble|quartz|polished", name):
        main = "tile"
    if main == "glass":  # the frame of a window is wood, metal or stone; the glass in it is pale, blue or see-through
        pane = (t_alpha(rgb, solid) < 250) | ((hue > 165) & (hue < 250)) | (sat < 0.12) & (lum > 150)
        frame = solid & ~pane
        if re.search("window|door|framed|jar|tank|lamp", name) and frame.sum() > 0.12 * solid.sum():
            stuff = "wood" if F.PRESET and re.search("wood|oak|birch|spruce|jungle|acacia|cherry|mangrove|bamboo|crimson|warped|willow|mahogany|hazel|plank", path) else "metal"
            part = np.where(frame, 2, part)
            return part, {1: STUFF["glass"], 2: made(stuff, f0=(params.get("f0") or 230) if stuff == "metal" else 10)}, "glass"
        if params.get("f0"):
            metal = solid & (warm if params.get("metal_mask") == "warm" else ~pane)
            part = np.where(metal, 2, part)
            return part, {1: STUFF["glass"], 2: made("metal", f0=params["f0"])}, "glass"
        return part, {1: STUFF["glass"]}, "glass"
    if main == "wood" and (params.get("f0") or FITTED.search(path)) and usual > 0.2:  # hinges, locks, bands of iron; a knob of gold
        iron = solid & (sat < min(0.16, 0.55 * usual)) & (lum > 30) & (lum < 236)
        knob = solid & (sat > 0.62) & (lum > 1.9 * np.median(lum[solid])) & (hue > 34) & (hue < 54) & bool(LEAF.search(name))
        if iron.sum() < 0.4 * solid.sum():
            part = np.where(iron, 2, part)
        if knob.sum() <= 8:
            part = np.where(knob, 3, part)
        return part, {1: STUFF["wood"], 2: made("metal", gloss=(96, 150)), 3: made("metal", f0=231)}, "wood"
    if "timberframe" in path:  # white plaster between the beams
        part = np.where(solid & (sat < 0.14) & (lum > 150), 4, part)
        return part, {1: STUFF["wood"], 4: STUFF["plaster"]}, "wood"
    if params.get("f0"):
        bare, _ = eng._metal_mask(np.dstack([rgb, np.where(solid, 255, 0)]).astype(np.uint8), params.get("metal_mask") or "neutral")
        part = np.where(solid & bare, 2, part)
        return part, {1: STUFF[main], 2: made("metal", f0=params["f0"], gloss=(96, 150))}, main
    if main in ("brick", "tile") and not LAID.search(name) or "chiseled" in name:  # carved stone: its pattern stands out more
        return part, {1: made(main, step=0.32, more=0.62)}, main
    return part, {1: STUFF[main]}, main


def t_alpha(rgb: np.ndarray, solid: np.ndarray) -> np.ndarray:
    return rgb[..., 3] if rgb.shape[-1] == 4 else np.where(solid, 255, 0)


def locometal(rgb, solid, lum, hue, sat, name):
    """Steam 'n' Rails: painted steel with bands of bare metal and blue panes."""
    part = solid.astype(int)
    if re.search("window|pane", name):
        blue = solid & (hue > 168) & (hue < 212) & (sat > 0.08) & ((lum > 110) | (sat > 0.3))
        # the palette's own paint may be blue as well: a pane is what touches the clear middle
        near = ndimage.binary_dilation(~solid, np.ones((3, 3)), iterations=2)
        part = np.where(blue & near, 2, part)
    band = np.zeros_like(solid)
    f0 = 230
    if "wrapped" in name:
        if name.startswith("iron"):
            band = solid & (sat < 0.10) & (lum > 120)
        elif name.startswith("copper"):
            band, f0 = solid & (hue > 8) & (hue < 40) & (sat > 0.25) & (lum > 92), 234
        else:
            band, f0 = solid & (hue > 18) & (hue < 62) & (sat > 0.25) & (lum > 84), 234  # brass
        if max(lum.shape) == 16:  # bands lie at the border: a frame, or the two ends of a boiler
            y, x = np.mgrid[0:lum.shape[0], 0:lum.shape[1]]
            ends = np.minimum(y, lum.shape[0] - 1 - y)
            band &= np.minimum(ends, np.minimum(x, lum.shape[1] - 1 - x)) < 2 if "slashed" in name else ends < 2
        part = np.where(band, 3, part)
    m = STUFF["metal"].__dict__
    return part, {1: STUFF["paint"], 2: STUFF["glass"], 3: Stuff(**{**m, "f0": f0})}, "paint"


def glow(t: F.Tex, frame: np.ndarray, params: dict, rgb, solid, lum) -> np.ndarray | None:
    """Light: by the old rules, and embers in burnt wood."""
    out = F.glow_of(t, frame, params) if (LIT.search(t.path) or HOT.search(t.path) or params.get("emit")) else None
    if HOT.search(t.path) and not re.search("brick|ingot", t.path):
        hue, sat = tint(rgb)
        hot = solid & ((hue < 56) | (hue > 345)) & (sat > 0.62) & (rgb[..., 0] > 165)
        if hot.any() and hot.mean() < 0.6:
            light = np.where(hot, np.clip(60 + 0.9 * (lum - 60), 60, 220), 0).astype(np.float32)
            out = light if out is None else np.maximum(out, light)
    return out


def study(t: F.Tex, frame: np.ndarray, cells: bool) -> Plan:
    """Reads one drawing (a face or a whole sheet)."""
    preset, params, _ = eng.resolve_params(t.spec, t.ns, t.path + ".png", "block", t.rgba)
    if preset.startswith("wood") and "fabric" in t.name:
        preset = "fabric_wool"
    read = lambda a: (a[..., :3].astype(np.float32), a[..., 3] > core.CLEAR, np.where(a[..., 3] > core.CLEAR, a[..., :3].astype(np.float32) @ LUM, 0))
    rgb, solid, lum = read(frame)
    name = t.name
    face = read(face_of(t, frame)) if cells else (rgb, solid, lum)
    seen = face[1].any()
    usual, mid = (float(np.median(tint(face[0])[1][face[1]])), float(np.median(face[2][face[1]]))) if seen else (0, 99)
    part, stuff, main = materials(t, rgb, solid, lum, preset, params, usual, mid)
    of = materials(t, *face, preset, params, usual, mid)[0] if cells else part
    see_through = bool((frame[..., 3] < F.OPAQUE_ALPHA).any())
    joined = t.id + "_connected" in originals()  # a plain block is drawn like the faces of its sheet
    wrap = not cells and not joined and not see_through and (F.repeats(frame) or bool(LAID.search(name)) and not LEAF.search(name))
    zone = np.zeros(part.shape, int)
    p = Plan(part, stuff, zone, wrap=wrap, glow=glow(t, frame, params, rgb, solid, lum))
    if re.search("(?<!trap)door", name):
        p.goes_on = -1 if re.search("top|upper", name) else 0 if re.search("bottom|lower", name) else None
    p.square = main in ("wood", "bark", "end", "brick", "plaster")
    p.power = float(np.clip(105 / max(mid, 1), 1, 2.2)) if seen else 1.0
    if main == "wood" and not LAID.search(name):  # panels, frames and posts stand out more than the streaks of a board
        stuff[1] = replace(stuff[1], step=0.36, more=0.85)
    for i, s in stuff.items():  # soft shades on polished metal are light, not steps
        if s.grain == "metal" and (of == i).sum() > 8:
            stuff[i] = replace(s, tol=float(np.clip(0.30 * face[2][of == i].std(), 3.5, 7)))
    way = "v" if main == "bark" or preset == "wood_stripped" else "h" if re.search("plank", name) else ""
    p.axis = grain_axis(face[2], face[1], way) if main in ("wood", "bark", "metal", "paint") else ""
    p.strips = main == "bark" and not re.search("core|face|totem", name) or main == "wood" and (preset == "wood_stripped" or bool(LAID.search(name)))
    if cells or not solid.any() or joined:
        return p
    full = solid.all() or solid.mean() > 0.9
    if main == "end" and solid.all():
        p.lift = ring_steps(lum)
        if p.lift is not None:
            p.part = np.where(p.lift < 0, 1, 2)
            p.stuff = {1: STUFF["end"], 2: STUFF["bark"] if preset == "wood_log" else STUFF["wood"]}
            return p
    if full and not LEAF.search(name) and "chiseled" not in name and (main == "brick" or LAID.search(name)) and main not in ("glass", "cloth", "glaze"):
        tiled = bool(re.search("tile|mosaic|parquet|weave|herring", name))
        found = joints_of_sibling(t, main) or joints(rgb, lum, solid, wrap, main != "wood" or tiled, main == "wood" and not tiled)
        if found:
            net, p.thin = found
            p.zone = np.where(net, JOINT, 0)
            p.level = {JOINT: -1.15 if main == "wood" else -1.5}
            p.laid = True
            return p
    plate = main == "metal" and full and not ROUND.search(t.path) and not LAID.search(name)
    if plate and not re.search("(?<!trap)door", name) or main == "glass":  # the halves of a door go on into each other
        rim = rim_of(lum, solid, frame[..., 3], 3.5 if main == "metal" else 2.5)
        if rim is not None:
            p.zone = np.where(rim, RIM, 0)
            p.level = {RIM: 0.85}
    return p


# ---------------------------------------------------------------- the 32 grid

def redraw(p: Plan, frame: np.ndarray, rng) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(RGBA, index of the old pixel of each square, height of the finer plates) with twice as many squares each way."""
    h, w = frame.shape[:2]
    mode = "wrap" if p.wrap else "edge"
    a = np.pad(frame, ((PAD, PAD), (PAD, PAD), (0, 0)), mode=mode)
    part = np.pad(p.part + 100 * p.zone, PAD, mode=mode)
    index = np.pad(np.arange(h * w).reshape(h, w), PAD, mode=mode)
    solid = a[..., 3] > core.CLEAR
    lum = np.where(solid, a[..., :3] @ LUM, -999).astype(np.float32)
    H, W = lum.shape[0] * 2, lum.shape[1] * 2
    sy, sx = np.arange(H)[:, None].repeat(W, 1) // 2, np.arange(W)[None].repeat(H, 0) // 2
    if p.thin is not None:  # the joint keeps its lower (right) half, the brick above (left of it) grows
        thin = np.pad(p.thin, PAD, mode=mode)
        upper, left = sy * 2 == np.arange(H)[:, None], sx * 2 == np.arange(W)[None]
        fy, fx = sy.copy(), sx.copy()
        for _ in range(2):  # twice, because a square that left one joint may land on another
            sy = np.where(upper & ((thin[sy, sx] & 1) > 0) & (sy == fy), np.maximum(sy - 1, 0), sy)
            sx = np.where(left & ((thin[sy, sx] & 2) > 0) & (sx == fx), np.maximum(sx - 1, 0), sx)
    elif p.square:
        sy, sx = thin_lines(a, solid, lum, sy, sx, 1, True)
    else:
        ny, nx = half_steps(a, solid, sy, sx, p.wrap)
        zone = np.pad(p.zone, PAD, mode=mode)
        ok = zone[ny, nx] == zone[sy, sx]  # a frame keeps its straight edge
        sy, sx = np.where(ok, ny, sy), np.where(ok, nx, sx)
        if not any(s.grain in ("cloth", "none") for s in p.stuff.values()):  # grooves between plates
            sy, sx = thin_lines(a, solid, lum, sy, sx, 12, False)
    if p.axis and p.strips:
        sy, sx = strips(p, lum, part, sy, sx, rng)
    color = a[sy, sx, :3].astype(np.float32)
    big, new = solid[sy, sx], part[sy, sx]
    if not p.axis or not p.square:
        color = draw32.between(color, big, new, sy, sx, True)
    cut = (slice(2 * PAD, 2 * PAD + 2 * h), slice(2 * PAD, 2 * PAD + 2 * w))
    color, source, big = color[cut], index[sy, sx][cut], big[cut]
    own = p.part.reshape(-1)[source]
    small = np.zeros(own.shape, np.float32)
    for i, s in p.stuff.items():  # finer plates, so that the fine grid shows on even patches
        q = big & (own == i)
        if s.jitter and q.sum() > 3:
            much = s.jitter * float(np.clip(95 / max(np.median((color @ LUM)[q]), 1), 1, 1.7))
            plate = fine_plates(rng, q.shape, p.axis if s.grain in ("wood", "bark") else p.axis or "h" if s.grain == "metal" else "")
            color = np.where(q[..., None], color * (1 + much * plate)[..., None], color)
            small[q] = ((1.8 if s.grain in ("wood", "bark") else 4.5) * s.jitter * np.sign(plate) * (np.abs(plate) > 0.9))[q]
    shape = profile(p, frame)
    shape = np.where(source == np.arange(h * w).reshape(h, w).repeat(2, 0).repeat(2, 1), shape, 0)  # only squares that stayed where they were
    color, small = color * (1 + shape)[..., None], small + 4 * shape
    alpha = frame.reshape(-1, 4)[source, 3]
    out = np.dstack([np.clip(np.rint(color), 0, 255), np.where(big, alpha, 0)]).astype(np.uint8)
    out[~big] = 0
    return out, source, small


def profile(p: Plan, frame: np.ndarray) -> np.ndarray:
    """Tone of each square that gives bars, frames, hinges and bolts of one pixel a shape: 0.1 is 10 percent lighter."""
    h, w = p.part.shape
    out = np.zeros((2 * h, 2 * w), np.float32)
    smooth = [i for i, s in p.stuff.items() if s.grain in ("metal", "fine", "none") or s.grain == "wood" and not p.strips]
    able = np.isin(p.part, smooth) & (p.part > 0) & (frame[..., 3] > core.CLEAR)
    if p.laid or not able.any():
        return out
    lum = np.where(frame[..., 3] > core.CLEAR, frame[..., :3] @ LUM, -200).astype(np.float32)
    light, dark = np.zeros(out.shape, bool), np.zeros(out.shape, bool)
    for turn in (False, True):  # bars that run up, then bars that run sideways
        q, ok, zone = (lum.T, able.T, p.zone.T) if turn else (lum, able, p.zone)
        n = q.shape[1]
        over = np.minimum(q - at(q, 0, -1, False), q - at(q, 0, 1, False)) > 8
        need = np.full(q.shape, 4)
        for x, inner in ((0, 1), (n - 1, n - 2)):  # the frame of a face
            over[:, x] = (np.abs(q[:, x] - q[:, inner]) > 5) | (zone[:, x] == RIM)
            need[:, x] = 0.7 * len(q)
            if turn and p.goes_on is not None and x == p.goes_on % n:
                over[:, x] = False
        runs, _ = ndimage.label(over & ok, [[0, 1, 0]] * 3)
        bar = (runs > 0) & (np.bincount(runs.ravel())[runs] >= need)
        bar = bar.repeat(2, 0).repeat(2, 1)
        x = np.arange(2 * n)
        outer = np.where(x < n, x % 2 == 0, x % 2 == 1)[None]  # the side toward the border of the face
        a, b = bar & outer, bar & ~outer
        light |= a.T if turn else a
        dark |= b.T if turn else b
    out = np.where(light, 0.07, np.where(dark, -0.13, 0)).astype(np.float32)
    knob = np.zeros(p.part.shape, bool)
    near = np.stack([at(lum, dy, dx, False) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx])
    far = np.abs(lum - np.median(near, 0))
    knob[1:-1, 1:-1] = (able & (far > 12) & (far > 2 * np.ptp(near, 0)) & (far > 0.1 * lum))[1:-1, 1:-1]
    knob &= knob[:, ::-1] | knob[::-1]  # bolts sit in pairs, a single spot is a stain
    for i in p.stuff if len(p.stuff) > 1 else ():  # fittings: small patches of another material
        runs, n = ndimage.label((p.part == i) & able)
        count = np.bincount(runs.ravel(), minlength=n + 1)
        knob |= (runs > 0) & (count[runs] <= 4) & (count[runs] > 1)
    if knob.any():
        big = knob.repeat(2, 0).repeat(2, 1)
        top, left, low, right = (big & ~np.roll(big, *m) for m in ((1, 0), (1, 1), (-1, 0), (-1, 1)))
        out = np.where(big, 0.09 * (top + 0.0) + 0.04 * left - 0.16 * low - 0.07 * right, out).astype(np.float32)
    return out


def fine_plates(rng, shape: tuple[int, int], axis: str) -> np.ndarray:
    """Plates of a few squares, a tone up or down (about -1.5 to 1.5). On wood they are long and one square thin. They repeat from block to block."""
    n = 32
    out = np.zeros((n, n), np.float32)
    for _ in range(150 if axis else 110):
        y, x = rng.integers(0, n, 2)
        a, b = (1, rng.integers(3, 11)) if axis else rng.integers(1, 4, 2)
        out[np.ix_(np.arange(y, y + a) % n, np.arange(x, x + b) % n)] = rng.choice((-1.1, 1.1))
    out += 0.45 * rng.choice((-1, 0, 1), (n, n))
    out = out.T if axis == "v" else out
    return np.tile(out, (shape[0] // n + 1, shape[1] // n + 1))[:shape[0], :shape[1]]


def thin_lines(a, solid, lum, sy, sx, least: int, border: bool):
    """Dark lines of one pixel become one square wide if they are at least that many squares long. border: also those at the border of the face."""
    oy, ox = np.arange(len(sy))[:, None] // 2, np.arange(sy.shape[1])[None] // 2
    ny, nx = draw32.seams(a, solid)
    if not solid.any() or abs(float((lum[ny, nx] - lum[oy, ox])[solid[oy, ox]].mean())) >= 9:  # the slots of a grille stay as wide as its bars
        return sy, sx
    moved = []
    inner_y, inner_x = (border | (o != PAD) & (o != o.max() - PAD) for o in (oy, ox))
    for m, along in (((ny != oy) & inner_y, [[0, 0, 0], [1, 1, 1], [0, 0, 0]]), ((nx != ox) & inner_x, [[0, 1, 0]] * 3)):
        runs, _ = ndimage.label(m, along)
        moved.append(m & (np.bincount(runs.ravel())[runs] >= least))
    any_ = moved[0] | moved[1]
    return np.where(any_, np.where(moved[0], ny, oy), sy), np.where(any_, np.where(moved[1], nx, ox), sx)


def half_steps(a, solid, sy, sx, wrap: bool):
    """Slanted bands and round shapes get steps of half the size. Square corners stay as they are."""
    rgb = np.where(solid[..., None], a.astype(np.float32), -400)  # alpha counts too: a glint on stained glass has the color of the pane
    go = lambda dy, dx: at(rgb, dy, dx, False)
    far = lambda p, q: np.abs(p - q).max(-1)
    sy, sx = sy.copy(), sx.copy()
    slanted = np.zeros(solid.shape, bool)
    ring = np.zeros(solid.shape, bool)
    if not wrap:  # the border of a framed face stays straight
        ring[PAD], ring[-PAD - 1], ring[:, PAD], ring[:, -PAD - 1] = True, True, True, True
    up_ = go(-1, 0)
    for dx in (-1, 1):  # bands like / (-1) and like \ (1): each square in the upper corner goes to the band before, so every edge moves by one square
        side = go(0, dx)
        gap = np.minimum(far(rgb, side), far(rgb, up_))
        air = (side[..., 0] < 0) & (up_[..., 0] < 0) & solid  # a glint on clear glass: its pixels may differ in tone
        on = [np.where(air & (go(y, x)[..., 0] >= 0), 0, far(rgb, go(y, x))) for y, x in ((-1, -dx), (1, dx))]
        q = (gap > 6) & (far(side, up_) < 0.6 * gap) & (np.minimum(*on) < 0.6 * gap) & (far(rgb, go(-1, dx)) > 0.5 * gap)
        y, x = np.nonzero(q & ~slanted & ~ring)
        ok = (x + dx >= 0) & (x + dx < rgb.shape[1])
        y, x = y[ok], x[ok]
        sx[2 * y, 2 * x + (dx > 0)] = x + dx
        slanted |= q
    # flatter slopes: stairs that are two or three pixels long
    same = {(dy, dx): far(go(dy, dx), rgb) <= 13 for dy in range(-3, 4) for dx in range(-3, 4) if (dy or dx) and min(abs(dy), abs(dx)) <= 1}
    light = rgb.max(-1)
    for dy in (-1, 1):
        for dx in (-1, 1):
            v = go(dy, 0)
            corner = solid & ~slanted & ~ring & (light - v.max(-1) > 24) & (far(v, go(0, dx)) <= 13) & (far(v, go(dy, dx)) <= 13)
            left = same[0, -dx] & same[dy, -dx] | same[0, -dx] & same[0, -2 * dx] & same[dy, -2 * dx]
            down = same[-dy, 0] & same[-dy, dx] | same[-dy, 0] & same[-2 * dy, 0] & same[-2 * dy, dx]
            y, x = np.nonzero(corner & left & down)
            sy[2 * y + (dy > 0), 2 * x + (dx > 0)] = np.clip(y + dy, 0, len(rgb) - 1)
    return sy, sx


def strips(p: Plan, lum, part, sy, sx, rng):
    """Wood and brushed metal: the ends of strips move by half a pixel from one row of squares to the next."""
    if p.axis == "v":
        b, a = strips(Plan(p.part, p.stuff, p.zone, axis="h"), lum.T, part.T, sx.T, sy.T, rng)
        return a.T, b.T
    bark = any(s.grain == "bark" for s in p.stuff.values())
    H, W = sy.shape
    n = H - 4 * PAD
    off = np.where(np.arange(n) % 2 == 0, 1, -1) * rng.choice((1, 1, 0, -1), n)
    off = off[(np.arange(H) - 2 * PAD) % n]
    xs = np.clip(np.arange(W)[None] + off[:, None], 0, W - 1)
    nx = np.take_along_axis(sx, xs, 1)
    limit = 70 if bark else 22
    # an edge that runs straight across three or more strips is drawn on purpose: the side of a frame, a post
    step = np.diff(lum, axis=1, append=lum[:, -1:])
    sign = np.where(np.abs(step) > 5, np.sign(step), 0)
    a, b = at(sign, -1, 0, False), at(sign, 1, 0, False)
    straight = (sign != 0) & ((a == sign) & (b == sign) | (a == sign) & (at(sign, -2, 0, False) == sign) | (b == sign) & (at(sign, 2, 0, False) == sign))
    first = np.minimum(nx, sx)
    ok = (part[sy, nx] == part[sy, sx]) & (np.abs(lum[sy, nx] - lum[sy, sx]) < limit) & (bark | ~straight[sy, first])
    return sy, np.where(ok, nx, sx)


# ---------------------------------------------------------------- height

def relief(p: Plan, lum: np.ndarray, part: np.ndarray, zone: np.ndarray, lift: np.ndarray | None) -> np.ndarray:
    """Height of every square in texels."""
    mats = {i: Mat(tol=s.tol, step=s.step, more=s.more) for i, s in p.stuff.items()}
    out = np.zeros(lum.shape, np.float32)
    lum = lum * p.power
    for z in np.unique(zone[part > 0]):
        mine = np.where(zone == z, part, 0)
        if z == JOINT:
            out[mine > 0] = p.level[JOINT]
            continue
        own = core.heights(lum, mine, Look(mats=mats, wrap=p.wrap))
        if p.level:  # every brick and every board lies at the same height
            n = pieces(mine > 0, p.wrap).ravel()
            q = n >= 0
            count = np.bincount(n[q])
            middle = np.bincount(n[q], own.ravel()[q]) / np.maximum(count, 1)
            own = np.where(mine > 0, own - middle[np.maximum(n, 0)].reshape(own.shape), 0)
        out += np.where(mine > 0, own + p.level.get(z, 0), 0)
    return out if lift is None else out + lift


def bevel(p: Plan, zone: np.ndarray, solid: np.ndarray, c: int, fine: bool) -> np.ndarray | None:
    """The sloped edge of a brick, a board or a frame, in texels."""
    if not p.level or c * (2 if fine else 1) < 4:
        return None
    wood = p.laid and any(s.grain == "wood" for s in p.stuff.values())
    high = zone == (0 if p.laid else RIM)
    wide, steep = (2, 0.30) if wood else (3, 0.42) if p.laid else (3, 0.55)
    low = up(~high, c)
    if not low.any():
        return None
    k = 8 if p.wrap else 0
    d = ndimage.distance_transform_cdt(np.pad(~low, k, mode="wrap"), "chessboard")
    d = d[k:d.shape[0] - k, k:d.shape[1] - k] if k else d
    return -steep * np.maximum(wide + 1 - np.maximum(d, 1), 0).astype(np.float32)


# ---------------------------------------------------------------- surface

def noise(rng, n: int, long: float, thin: float) -> np.ndarray:
    """Noise that repeats, stretched sideways. Its spread is 1."""
    q = ndimage.gaussian_filter(rng.standard_normal((n, n)), (thin, long), mode="wrap")
    return (q / max(float(q.std()), 1e-6)).astype(np.float32)


def surface(rng, grain: str, n: int, axis: str):
    """(tone, relief in texels, gloss) on a square of n x n texels that repeats. tone: 0.01 is 1 percent lighter."""
    k = n / 64
    none = np.zeros((n, n), np.float32)
    if grain in ("wood", "bark"):
        fibre, pore = noise(rng, n, 7 * k, 0.55 * k), np.clip(noise(rng, n, 3.5 * k, 0.45 * k) - 1.5, 0, 1.2)
        much = 1.0 if grain == "wood" else 1.3
        out = (much * (0.026 * fibre - 0.07 * pore), much * (0.10 * fibre - 0.30 * pore), 4 * fibre)
        return tuple(a.T for a in out) if axis == "v" else out
    if grain == "metal":
        streak, patch = noise(rng, n, 11 * k, 0.5 * k), noise(rng, n, 5 * k, 5 * k)
        out = (0.008 * streak + 0.008 * patch, 0.025 * streak, 4 * streak + 4 * patch)
        return tuple(a.T for a in out) if axis == "v" else out
    if grain == "stone":
        speck, pit = noise(rng, n, 0.5 * k, 0.5 * k), np.clip(noise(rng, n, 0.9 * k, 0.9 * k) - 1.6, 0, 1)
        return 0.022 * speck + 0.014 * noise(rng, n, 4 * k, 4 * k) - 0.09 * pit, 0.07 * speck - 0.45 * pit, -10 * pit
    if grain == "fine":
        speck = noise(rng, n, 0.5 * k, 0.5 * k)
        return 0.009 * speck + 0.009 * noise(rng, n, 4 * k, 4 * k), 0.03 * speck, 2 * speck
    if grain == "cloth":  # short threads, two texels thick, each row set off against the last
        y, x = np.mgrid[0:n, 0:n]
        row = y // 2
        gap, seam = (x + 2 * row) % 4 == 0, y % 2 == 1
        return -0.055 * gap - 0.025 * seam + 0.016 + 0.012 * noise(rng, n, 1.0, 0.5), (-0.30 * gap - 0.16 * seam).astype(np.float32), none
    if grain == "leather":
        a, b = noise(rng, n, 2.2 * k, 2.2 * k), noise(rng, n, 1.6 * k, 1.6 * k)
        crease = np.maximum(np.clip(1 - np.abs(a) / 0.16, 0, 1), 0.7 * np.clip(1 - np.abs(b) / 0.14, 0, 1))
        return -0.045 * crease + 0.012 * noise(rng, n, 0.5, 0.5), -0.35 * crease, -8 * crease
    return none, none, none


# ---------------------------------------------------------------- putting it together

def draw(p: Plan, frame: np.ndarray, t: F.Tex, seed: int, cells: bool):
    """(color, normal, material) of one frame. cells: it is a sheet of 16 x 16 faces, and each is drawn alone.

    Every face that does not repeat gets a margin that goes on like its edge, so that no wall is drawn where the next block begins."""
    h, w = frame.shape[:2]
    side = 16 if cells else w
    fine = t.grid == 32 and (t.c == 4 or t.c == 2 and cells)
    c, k = (t.c // 2, 2) if fine else (t.c, 1)
    gap = 0 if p.wrap else 2
    fh, fw = (16, 16) if cells else (h, w)
    ch, cw = fh * k + 2 * gap, fw * k + 2 * gap
    rows, cols = h // fh, w // fw
    art = np.zeros((rows * ch, cols * cw, 4), np.uint8)
    part, zone = np.zeros(art.shape[:2], int), np.zeros(art.shape[:2], int)
    lie = np.zeros(art.shape[:2], np.float32)
    glows = None if p.glow is None else np.zeros(art.shape[:2], np.float32)
    for y in range(rows):
        for x in range(cols):
            sl = (slice(y * fh, (y + 1) * fh), slice(x * fw, (x + 1) * fw))
            face = frame[sl]
            if not (face[..., 3] > core.CLEAR).any():
                continue
            q = one_cell(p, sl) if cells else p
            if fine:
                a, source, small = redraw(q, face, np.random.default_rng([seed, 32]))
            else:
                a, source, small = face, np.arange(fh * fw).reshape(fh, fw), 0
            pick = lambda m: None if m is None else m.reshape(-1)[source]
            solid = a[..., 3] > core.CLEAR
            own, z = np.where(solid, np.maximum(pick(q.part), 1), 0), pick(q.zone)
            tint3 = face.reshape(-1, 4)[source, :3].astype(np.float32)  # without the finer plates, whose tones would run the steps together
            lum = np.where(solid, 0.65 * (tint3 @ LUM) + 0.35 * tint3.max(-1), 0)  # a red vein on dark bark is as dark as the bark, but stands out
            high = relief(q, lum, own, z, pick(q.lift)) + np.where(z == JOINT, 0, small)
            if not p.level and solid.any():
                high = np.where(solid, high - np.median(high[solid]), 0)
            to = (slice(y * ch, (y + 1) * ch), slice(x * cw, (x + 1) * cw))
            wide = lambda m: np.pad(m, ((gap, gap), (gap, gap)) + ((0, 0),) * (m.ndim - 2), mode="edge")
            art[to], part[to], zone[to], lie[to] = wide(a), wide(own), wide(z), wide(high)
            if glows is not None:
                glows[to] = wide(pick(q.glow))

    solid = art[..., 3] > core.CLEAR
    size = side * t.c
    rng = np.random.default_rng([seed, 7])
    P = up(part, c)
    tone, bump, shine = (np.zeros(P.shape, np.float32) for _ in range(3))

    def cover(a):  # the same tile of grain on every face
        a = np.tile(a, (fh * t.c // size + 1, 1))[:fh * t.c, :size]
        a = np.pad(a, gap * c, mode="wrap") if gap else a
        return np.tile(a, (rows, cols))

    for g in dict.fromkeys(s.grain for s in p.stuff.values()):
        q = np.isin(P, [i for i, s in p.stuff.items() if s.grain == g])
        if g == "none" or not q.any():
            continue
        for o, a in zip((tone, bump, shine), surface(rng, g, size, p.axis)):
            o[q] = cover(a)[q]
    form = bump if t.c > 1 else 0.5 * bump
    edge = bevel(p, zone, solid, c, fine)
    if edge is not None:
        form = form + edge
    mats = {i: Mat(step=0, more=0, grain=0, gloss=s.gloss) for i, s in p.stuff.items()}
    look = Look(mats=mats, part=part, wrap=p.wrap, lift=lie, form=form, glow=glows, parallax=False)
    color, normal, spec = core.render(art, look, c, seed, t.grid)
    big = up(solid, c)
    if not (frame[..., 3] < F.OPAQUE_ALPHA).any():  # height for the 3D effect of shaders, as in core.render
        z = up(lie, c) + form
        normal[..., 3] = np.rint(255 - np.clip((np.percentile(z, 99) - z) * 11, 0, 70))
    color[..., :3] = np.clip(np.rint(color[..., :3] * (1 + tone[..., None])), 0, 255)
    spec[..., 0] = np.where(big, np.clip(spec[..., 0] + shine, 4, 254), 0)
    f0, sss = np.zeros(max(p.stuff) + 1), np.zeros(max(p.stuff) + 1)
    for i, s in p.stuff.items():
        f0[i], sss[i] = s.f0, s.sss
    spec[..., 1], spec[..., 2] = f0[P], sss[P]
    if not gap:
        return color, normal, spec
    keep = [np.concatenate([np.arange(n * m * c + gap * c, (n + 1) * m * c - gap * c) for n in range(many)]) for many, m in ((rows, ch), (cols, cw))]
    return tuple(a[keep[0]][:, keep[1]] for a in (color, normal, spec))


def render(t: F.Tex):
    fw, fh, _ = F.frames(t)
    cells = bool(SHEET.search(t.path)) and max(fw, fh) > 16 and fw % 16 == 0 and fh % 16 == 0
    h, w = t.rgba.shape[:2]
    seed = zlib.crc32(re.sub(r"_(connected|top|bottom|upper|lower|side|front|end)(?=_|$)", "", t.id).encode())
    out = [np.zeros((h * t.c, w * t.c, 4), np.uint8) for _ in range(3)]
    out[1][:], out[2][..., 3] = (128, 128, 255, 255), 255
    for y in range(0, h - fh + 1, fh):
        for x in range(0, w - fw + 1, fw):
            frame = t.rgba[y:y + fh, x:x + fw]
            if not (frame[..., 3] > core.CLEAR).any():
                continue
            big = (slice(y * t.c, (y + fh) * t.c), slice(x * t.c, (x + fw) * t.c))
            for o, m in zip(out, draw(study(t, frame, cells), frame, t, seed, cells)):
                o[big] = m
    return tuple(out)


def one_cell(p: Plan, sl) -> Plan:
    """The part of a plan that belongs to one face of a sheet."""
    cut = lambda a: None if a is None else a[sl]
    return replace(p, part=p.part[sl], zone=p.zone[sl], lift=cut(p.lift), glow=cut(p.glow), thin=cut(p.thin), wrap=False)
