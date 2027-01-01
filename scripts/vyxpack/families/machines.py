"""Family machines: faces of machines, casings, furniture, crafting stations, pipes, lamps, redstone parts and model sheets.

A face is taken apart by what the drawing shows: housing, frame, openings, screens and bolts get heights as built things have
them, and every part gets its own material. A lit face is drawn on top of its unlit partner, and an animation frame on top of the
first frame, so only what really changed looks different. machines_draw.py draws the result.
"""
from __future__ import annotations

import json
import pickle
import re
import zlib
from functools import lru_cache

import numpy as np
from scipy import ndimage

from scripts.pixlli import pixlli_engine as eng
from scripts.vyxpack import core
from scripts.vyxpack import family as F
from scripts.vyxpack.core import CLEAR, LUM, Mat
from scripts.vyxpack.families import machines_draw as draw
from scripts.vyxpack.families.machines_draw import Part, Plan
from scripts.vyxpack.plan import CACHE, PLAN, TEXTURES

FACES = CACHE / "machines_faces.json"  # made by machines_faces.py

# ------------------------------------------------------------------ names

CREATE = re.compile(r"^(create|cbc|railways|simulated|aero|extra_gauges|createbigcannons|createaddition|createdieselgenerators|createpropulsion)")
LIT = r"(?:on|lit|active|powered|powering|activated|running|working|burning|superheated|seething|ejecting|charged|triggered|crafting|bloom|heated|glowing|hot)"
DARK = re.compile(r"(^|[_/])(off|unlit|inactive|unpowered|idle|empty|disabled|dead|extinguished|uncharged)(\d*)(_|/|$)")
LIT_WORD = re.compile(rf"(?:^|(?<=[_/])){LIT}(\d*)(?=_|/|$)")
LIT_RE = re.compile(rf"(^|[_/]){LIT}\d*(_|/|$)")
UNLIT_LAMP = re.compile(r"(redstone_lamp|lamp_off|bulb_off)$")
OVERLAY = re.compile(r"(^|[_/])(leds?|glow\w*|emissive|lights(_on)?|overlay_light|\w+_light)(_\w+|/|$)|_e$")
LAMP = re.compile(r"glowstone|sea_lantern|shroomlight|froglight|end_rod|jack_o_lantern|(^|_|/)beacon$|lantern|(^|_|/)lamp|glow_|glowing|"
                  r"respawn_anchor_(bottom|side|top$)|fairy_lights|candle_lit|neon|nixie|torch|portal|plasma|light_engineering|conduit")
GOLD = re.compile(r"powered_rail|gold|gilded")
WARM = re.compile(r"powered_rail|brass|bronze|copper|gold|gilded|rose_?quartz|electron|alchem")
WOODEN = re.compile(r"wood|plank|log|crate|barrel|track|oak|birch|spruce|acacia|jungle|mangrove|cherry|bamboo|table|desk|shelf|chair|stool|bench|cabinet|drawer|wardrobe|dresser|"
                    r"loom|lectern|beehive|nest|easel|"
                    r"coffin|composter|campfire|note_block|jukebox|rail$|rail_")
PALE = re.compile(r"light_(gray|grey|blue|green|red|brown|purple)")  # a color, not a light
CLOTH = re.compile(r"flag|banner|carpet|cloth|(^|[_/])sail|(^|[_/])seat|envelope|balloon|pillow|curtain|hammock|pennant|"
                   r"backpack|sbed|sofa|cushion|parachute|wool|dye_layer|linen|burlap|(^|_)sack|tapestry")
STONY = {"stone", "brick", "soil", "sand"}
LIVING = {"plant", "leaf", "flesh", "slime", "fluid", "bone", "ice", "snow", "bark", "fire"}
DYES = r"light_gray|light_blue|white|orange|magenta|yellow|lime|pink|gray|cyan|purple|blue|brown|green|red|black"

# where the old rules guess the wrong kind: pattern -> kind
KINDS = [(re.compile(q), k) for q, k in (
    (r"^minecraft:block/(tnt_|bookshelf|blast_furnace|command_block|(chain|repeating)_command|structure_block|jigsaw|daylight|brewing_stand$|.*_lantern$)", "machine"),
    (r"(^|/)tnt_|book_?shelf|(^|[/_])rail(_|$)", "machine"),
    (r"^minecraft:block/target_|:fluid/paint_blob", "cloth"), (r"^minecraft:block/(respawn_anchor|enchanting_table)", "crystal"), (r"^minecraft:block/stonecutter_saw", "metal"),
    (r"^create:block/(standard|portal)_track|/track/.*(ender|stone|brick|andesite|tuff)", "stone"), (r"/track/", "wood"),
    (r"^minecraft:block/(trial_spawner|vault|spawner)", "machine"),
    (r"^minecraft:block/(bee_nest|redstone_torch)", "wood"), (r"^minecraft:block/conduit", "bone"), (r"^[^:]+:fluid/", "fluid"))]

RAILS = re.compile(r"(^|/)(standard|portal)_track(?!_mip|_crossing)")  # Create draws the steel rails of every track in the same rows

# numbers of the materials in Plan.part
STEEL, BRASS, WOOD, POST, PAINT, HOLE, GLASS, LIGHT, BASE, CLOTHS = range(1, 11)


@lru_cache(1)
def known_faces() -> dict[str, list[list[int]]]:
    return json.loads(FACES.read_text()) if FACES.exists() else {}


@lru_cache(1)
def textures() -> dict:
    return pickle.loads(TEXTURES.read_bytes())


@lru_cache(1)
def specs() -> dict[str, object]:
    return {t: p["spec"] for t, p in json.loads(PLAN.read_text()).items()}


@lru_cache(64)
def image(t: str) -> np.ndarray:
    import io

    from PIL import Image
    return np.array(Image.open(io.BytesIO(textures()[t][0])).convert("RGBA"))


@lru_cache(4096)
def partner(t: str) -> str | None:
    """The unlit texture of a lit one."""
    ns, path = t.split(":", 1)
    if re.search(r"(^|/)powered_rail$", path):  # that is its name
        return None
    for m in reversed(list(LIT_WORD.finditer(path))):
        for new in ("off", "inactive", "unlit", "unpowered", "idle", "unheated", "empty", ""):
            q = path[:m.start()] + (new + m[1] if new else "") + path[m.end():]
            q = re.sub(r"_+(?=/|$)|(?<=/)_+", "", re.sub(r"_+", "_", q)).replace("//", "/").rstrip("/")
            if q != path and f"{ns}:{q}" in textures():
                return f"{ns}:{q}"
    return None


# ------------------------------------------------------------------ faces of a sheet

JOINED = re.compile(r"connected|/ctm/|_ctm?$")


def joins(t: F.Tex) -> bool:
    """A sheet of faces that join up in the world, or the plain face that lies next to them."""
    return bool(JOINED.search(t.path)) and t.rgba.shape[1] >= 16 or t.id + "_connected" in textures()


def layout(t: F.Tex, frame: np.ndarray):
    """(faces as [x0, y0, x1, y1], border to the right, border below, middle of the face of each pixel, whole): how a sheet is divided."""
    h, w = frame.shape[:2]
    solid = frame[..., 3] > CLEAR
    if JOINED.search(t.path) and w % 16 == 0 and h % 16 == 0 and w > 16:
        rects = [[x, y, x + 16, y + 16] for y in range(0, h, 16) for x in range(0, w, 16)]
        whole = False
    else:
        rects = known_faces().get(t.id, [])
        whole = [0, 0, w, h] in rects or (w <= 16 and not rects)
        if whole:
            rects = [[0, 0, w, h]]
        elif not rects:  # only code knows the faces: every island of pixels is one
            spots, n = ndimage.label(solid)
            rects = [[s[1].start, s[0].start, s[1].stop, s[0].stop] for s in ndimage.find_objects(spots)[:4000]] if n else []
            whole = n <= 1
    right, down = np.zeros((h, w), bool), np.zeros((h, w), bool)
    my, mx = np.full((h, w), h / 2, np.float32), np.full((h, w), w / 2, np.float32)
    rects = sorted(rects, key=lambda r: -(r[2] - r[0]) * (r[3] - r[1]))
    if not whole:
        seen = np.zeros((h, w), bool)
        join_r, join_d = np.zeros((h, w), bool), np.zeros((h, w), bool)
        for x0, y0, x1, y1 in rects:
            new = ~seen[y0:y1, x0:x1]  # the largest face counts
            my[y0:y1, x0:x1][new], mx[y0:y1, x0:x1][new] = (y0 + y1) / 2, (x0 + x1) / 2
            seen[y0:y1, x0:x1] = True
            join_r[y0:y1, x0:x1 - 1] = True
            join_d[y0:y1 - 1, x0:x1] = True
        right[:, :-1] = (seen[:, :-1] | seen[:, 1:]) & ~join_r[:, :-1]
        down[:-1] = (seen[:-1] | seen[1:]) & ~join_d[:-1]
    return rects, right, down, (my, mx), whole


# ------------------------------------------------------------------ materials

def kind_of(t: F.Tex) -> tuple[str, dict, str]:
    """(preset, its numbers, kind) from the rules of the old engine."""
    preset, params, _ = eng.resolve_params(t.spec, t.ns, t.path + ".png", "item" if t.path.startswith("item") else "block", t.rgba)
    metal = preset.startswith("metal_") or params.get("f0") and params.get("metal_mask")
    kind = F.PRESET.get(preset) or ("machine" if preset.startswith("machine_") else "metal" if metal else "plain")
    if CLOTH.search(t.path) and kind in ("machine", "plain") and not re.search(r"clip|frame", t.path):
        kind = "cloth"
    if preset == "emissive_lamp":
        kind = "machine"
    kind = next((k for q, k in KINDS if q.search(t.id)), kind)
    return preset, params, kind


def blobs(mask: np.ndarray, right: np.ndarray, down: np.ndarray) -> tuple[np.ndarray, int]:
    """Connected patches (by sides) that do not reach over the border of a face."""
    if not (right.any() or down.any()):
        return ndimage.label(mask)
    h, w = mask.shape
    big = np.zeros((2 * h - 1, 2 * w - 1), bool)
    big[::2, ::2] = mask
    big[::2, 1::2] = mask[:, :-1] & mask[:, 1:] & ~right[:, :-1]
    big[1::2, ::2] = mask[:-1] & mask[1:] & ~down[:-1]
    spots, n = ndimage.label(big)
    return spots[::2, ::2], n


def materials(t: F.Tex, frame: np.ndarray, right, down) -> tuple[np.ndarray, dict[int, Mat]]:
    """What each pixel is made of."""
    part, mats = sort_pixels(t, frame, right, down)
    if RAILS.search(t.path) and frame.shape[:2] == (32, 32):
        part[12:28][part[12:28] > 0] = STEEL
    if UNLIT_LAMP.search(t.path):  # the glass has the same low relief as when it is lit
        part[np.isin(part, (WOOD, POST, BRASS, PAINT)) & (frame[..., :3].max(-1) > 70)] = LIGHT
    return part, mats


def sort_pixels(t: F.Tex, frame: np.ndarray, right, down) -> tuple[np.ndarray, dict[int, Mat]]:
    preset, params, kind = kind_of(t)
    solid = frame[..., 3] > CLEAR
    rgb = frame[..., :3].astype(np.float32)
    hue, sat, val = eng._hsv(rgb)
    lum = rgb @ LUM
    create = bool(CREATE.match(t.ns))
    warm_f0 = 231 if GOLD.search(t.path) or (not create and preset in ("machine_brass", "metal_gold")) else 234
    f0 = params.get("f0") or 230
    if kind == "metal" and f0 == 231 and not GOLD.search(t.path):
        f0 = 234  # brass
    mats: dict[int, Mat] = {
        STEEL: Part("metal", f0=230, grain=0.65), BRASS: Part("metal", f0=warm_f0, grain=0.6, gloss=(118, 184)), WOOD: Part("wood"), POST: Part("wood", turn=True),
        PAINT: Part("plain", grain=0.55, gloss=(72, 130), jitter=0.014), HOLE: Part("plain", grain=0.5, gloss=(24, 60), jitter=0.0), GLASS: Part("glass", gloss=(205, 240), tol=7),
        LIGHT: Part("glass", gloss=(150, 210), step=0.08, more=0.1, grain=0.4), BASE: Part(kind if kind not in ("machine", "metal") else "plain"), CLOTHS: Part("cloth")}
    part = np.zeros(solid.shape, int)
    if not solid.any():
        return part, mats
    dark = (lum < 30) & (sat < 0.6) | (val < 26)
    if kind in LIVING | STONY | {"cloth", "leather", "crystal", "glass"}:
        part[solid] = BASE
        if kind in STONY and (t.ns == "minecraft" or not re.search(r"stone|ore|brick", t.name)):  # a machine of stone can have wood and openings
            part[solid & dark] = HOLE
            brown = solid & (hue >= 20) & (hue <= 46) & (sat > 0.34) & (val > 60) & ~dark
            if 8 <= brown.sum() < 0.5 * solid.sum():
                part[brown] = WOOD
        if kind == "cloth":
            mats[BASE] = mats[CLOTHS]
        return part, mats
    neutral = (sat < 0.22) | (hue >= 165) & (hue <= 262) & (sat < 0.38) & (val < 190)  # slate blue is the usual color of steel in drawings
    lilac = solid & (hue > 245) & (hue < 335)
    if (lilac & (sat > 0.35)).sum() > 0.15 * solid.sum():  # the light spots of something purple are purple too
        neutral &= ~(lilac & (sat > 0.08) & (val > 120))
    if kind == "metal":
        part[solid] = STEEL
        mats[STEEL] = Part("metal", f0=f0, grain=0.7, gloss=(118, 184) if f0 in (231, 234) else None)
        part[solid & (lum < 26)] = HOLE
        if f0 in (231, 234) and create:
            part[solid & neutral & (val > 60)] = BRASS
            mats[BRASS] = Part("metal", f0=230, grain=0.65)
        return part, mats
    wood_word = kind == "wood" or bool(WOODEN.search(t.path))
    warm = solid & (hue >= 9) & (hue <= 52) & (sat >= 0.22) & ~dark
    part[solid] = PAINT
    if kind == "wood":
        part[solid & ~(neutral & (val > 110) & (sat < 0.13))] = WOOD
        part[solid & neutral & (val > 110) & (sat < 0.13)] = STEEL
    elif not create and t.ns in ("ae2", "extendedae", "megacells", "appliedas") or np.median(val[solid & neutral]) > 212 if (solid & neutral).any() else False:
        part[solid & neutral & (val < 200)] = STEEL  # white housings are plastic or painted
    else:
        part[solid & neutral] = STEEL
    metal_ok = create and kind != "wood" or preset in ("machine_brass", "metal_brass") or bool(WARM.search(t.path))
    if warm.any():
        spots, n = blobs(warm, right, down)
        idx = np.arange(1, n + 1)
        area = ndimage.sum_labels(warm, spots, idx)
        bright = np.zeros(n + 1)
        order = ndimage.labeled_comprehension(val, spots, idx, lambda a: np.percentile(a, 88), float, 0.0)
        bright[1:] = order
        b = bright[spots]
        small = np.r_[0, area][spots] < 3
        shiny = warm & (b >= 205) & ((val >= 148) | (hue < 23)) & (sat > 0.3)
        woody = warm & ~shiny & (hue >= 14) & (val < 215) & (sat < 0.8)
        if metal_ok:
            part[shiny] = BRASS
            part[woody & ~small] = WOOD if (create or wood_word) else PAINT
            if not create:  # dark squares next to brass are its shade
                close = ndimage.binary_dilation(shiny, iterations=2)
                part[woody & close & ~wood_word] = BRASS
            if re.search(r"copper|bronze", t.path):
                part[warm & (hue < 30) & (sat > 0.3) & (b >= 150)] = BRASS
        elif kind != "wood":
            brown = warm & (val < 205) & (sat > 0.28) & (sat < 0.76) & (hue >= 17)
            if wood_word or brown.sum() > 0.10 * solid.sum():
                part[brown & ~small] = WOOD
    part[solid & dark & (part != WOOD)] = HOLE
    # squares alone inside a patch of wood or metal belong to it, unless they are bolts
    wood = part == WOOD
    if wood.any():
        part[along(lum, wood, right, down)] = POST
    return part, mats


def along(lum: np.ndarray, wood: np.ndarray, right, down) -> np.ndarray:
    """Patches of wood whose boards stand upright."""
    spots, n = blobs(wood, right, down)
    idx = np.arange(1, n + 1)
    upright = np.zeros(n + 1, bool)
    for i, s in zip(idx, ndimage.find_objects(spots)):
        me, a = spots[s] == i, lum[s]
        if min(me.shape) < 2 or me.sum() < 12:  # a thin strip: along its length
            upright[i] = me.shape[0] > 1.5 * me.shape[1]
            continue
        spread = []
        for q, v in ((me, a), (me.T, a.T)):  # seams between boards show in the means of the rows (or columns)
            count = q.sum(1)
            full = count >= 0.5 * count.max()
            means = (v * q).sum(1)[full] / count[full]
            spread.append(np.abs(np.diff(means)).mean() if len(means) > 1 else 0)
        upright[i] = spread[1] > 1.2 * spread[0]
    return wood & upright[spots]


# ------------------------------------------------------------------ zones: what lies higher and what is deep

def zones(t: F.Tex, frame: np.ndarray, part: np.ndarray, rects, right, down, joined: bool) -> tuple[np.ndarray, np.ndarray]:
    h, w = part.shape
    solid = part > 0
    lum = np.where(solid, frame[..., :3].astype(np.float32) @ LUM, 0)
    zone, level = np.zeros((h, w), int), np.zeros((h, w), np.float32)
    top = 0
    done = np.zeros((h, w), bool)
    wide = frame_width(t.id if JOINED.search(t.path) else t.id + "_connected") if joined else None
    for x0, y0, x1, y1 in rects[:600]:
        if min(x1 - x0, y1 - y0) < 6 or done[y0:y1, x0:x1].mean() > 0.3:
            continue
        s = (slice(y0, y1), slice(x0, x1))
        done[s] = True
        if solid[s].mean() > 0.6:
            top = frames_of(lum[s], solid[s], part[s], zone[s], level[s], top, joined, wide)
    top = openings(frame, lum, part, zone, level, right, down, top)
    return zone, level


def sides_with_frame(a: np.ndarray, ok: np.ndarray, k: int) -> list[bool]:
    """Whether the outer k rows at the top, bottom, left and right of a tile are a frame: a clear line, and another tone than the middle."""
    out = []
    middle = a[4:-4, 4:-4][ok[4:-4, 4:-4]]
    inside = float(np.median(middle)) if len(middle) else -1
    for q, o in ((a, ok), (a[::-1], ok[::-1]), (a.T, ok.T), (a.T[::-1], ok.T[::-1])):
        fine = o[k - 1, 3:-3] & o[k, 3:-3]
        if inside < 0 or fine.sum() < 8:
            out.append(False)
            continue
        d = (q[k - 1, 3:-3] - q[k, 3:-3])[fine]
        tone = float(np.median(q[:k, 3:-3]))
        out.append(max((d > 6).mean(), (d < -6).mean()) >= 0.85 and abs(tone - inside) > 8 + 0.15 * max(tone, inside))
    return out


@lru_cache(512)
def frame_width(sheet: str) -> int | None:
    """How wide the frame on a connected sheet is: the width that fits most tiles."""
    if sheet not in textures():
        return None
    a = image(sheet)
    lum, ok = a[..., :3].astype(np.float32) @ LUM, a[..., 3] > CLEAR
    h, w = lum.shape
    tiles = [(lum[y:y + 16, x:x + 16], ok[y:y + 16, x:x + 16]) for y in range(0, h - 15, 16) for x in range(0, w - 15, 16)]
    votes = {k: sum(sum(sides_with_frame(a, o, k)) for a, o in tiles) - 0.5 * k for k in (1, 2, 3, 4)}
    best = max(votes, key=votes.get)
    return best if votes[best] > 1 else None


def frames_of(lum, solid, part, zone, level, top: int, joined: bool, wide: int | None) -> int:
    """Finds frames that run around a face, one in another, and puts them into zones of their own (changes zone and level).
    On a connected sheet a tile may have the frame on some of its sides only; the frame is as wide on all tiles."""
    h, w = lum.shape
    y0, x0, y1, x1, now = 0, 0, h, w, 0.0
    kind = np.where(part == POST, WOOD, part)
    for depth in range(4):
        n, m = y1 - y0, x1 - x0
        if min(n, m) < 5:
            break
        inner_ = (slice(y0, y1), slice(x0, x1))
        a, ok, mat = lum[inner_], solid[inner_], kind[inner_]
        best = None
        for k in range(1, max(2, min(n, m) // 4 + 1)) if not joined else [wide] if wide else []:
            share, tones = [], []
            for q, o in ((a, ok), (a[::-1], ok[::-1]), (a.T, ok.T), (a.T[::-1], ok.T[::-1])):
                fine = o[k - 1, k:-k] & o[k, k:-k]
                d = (q[k - 1, k:-k] - q[k, k:-k])[fine]
                share.append(max((d > 6).mean(), (d < -6).mean()) * len(d) / len(fine) if len(d) > 2 else 0)
                tones.append(float(np.median(q[:k])))
            if joined:
                good = sides_with_frame(a, ok, k)
                score = sum(good) - 0.15 * k if any(good) else 0
            else:
                good = [True] * 4
                score = sum(share) - 0.15 * k if min(share) > 0.55 and sorted(share)[1] >= 0.8 and max(tones) - min(tones) < 90 else 0
            ring = np.zeros((n, m), bool)
            ring[:k] |= good[0]
            ring[n - k:] |= good[1]
            ring[:, :k] |= good[2]
            ring[:, m - k:] |= good[3]
            ring &= ok
            if score > 0 and ring.any() and np.bincount(mat[ring]).max() >= 0.7 * ring.sum() and (best is None or score > best[0]):
                best = (score, k, ring)
        if best is None:
            break
        _, k, ring = best
        rest = ok & ~ring
        if not rest.any():
            break
        out, inside = float(np.median(a[ring])), float(np.median(a[rest]))
        first = depth == 0
        # a wide outer frame stands up, unless it is a dark gap around a plate; for thin lines and further in, the tone decides
        lower = out < 0.5 * inside and out < 70 if first and k > 1 else out < 0.85 * inside if first else out < inside
        gap = (0.9 if first else 0.6) + 0.5 * min(abs(out - inside) / 90, 1)
        here = now
        now = now + gap if lower else now - gap
        zone[inner_][ring], level[inner_][ring] = top + 1, here
        zone[inner_][rest], level[inner_][rest] = top + 2, now
        top += 2
        if joined:
            break
        y0, x0, y1, x1 = y0 + k, x0 + k, y1 - k, x1 - k
    return top


def openings(frame, lum, part, zone, level, right, down, top: int) -> int:
    """Openings are deep, screens and colored windows are let in (changes zone, level and part)."""
    solid = part > 0
    if not solid.any():
        return top
    h, w = solid.shape
    usual = float(np.median(lum[solid]))
    hue, sat, val = eng._hsv(frame[..., :3].astype(np.float32))
    border = np.zeros((h, w), bool)  # squares where a face ends
    border[0] = border[-1] = border[:, 0] = border[:, -1] = True
    border[:, :-1] |= right[:, :-1]
    border[:, 1:] |= right[:, :-1]
    border[:-1] |= down[:-1]
    border[1:] |= down[:-1]
    tones = np.sort(lum[solid & (lum > 0.45 * usual)])
    tones = tones[:np.searchsorted(tones, max(0.9 * usual, 50)) + 1]  # with the first lighter one
    gap = np.diff(tones) if len(tones) > 1 else np.zeros(1)
    steps = sorted((float(tones[i] + gap[i] / 2) for i in np.argsort(-gap, kind="stable")[:4] if gap[i] > 1.5), reverse=True)
    tones = tones[tones < 0.76 * usual]
    gap = np.diff(tones) if len(tones) > 1 else np.zeros(1)  # the widest step between two dark tones divides the opening from the housing
    half = float(tones[gap.argmax()] + gap.max() / 2) if gap.max() > 3 else 0.58 * usual
    dim = lambda most, top=0.76: solid & ((sat < 0.6) | (lum < 24)) & (lum < min(max(34, most), top * usual, 72))
    found = np.zeros((h, w), bool)
    colored = solid & (sat > 0.5) & (val > 50) & (part == PAINT)
    tries = [(dim(s, 9), False, True) for s in steps if s != half]  # plain boxes at any dark tone, then any shape with its half dark inside, then only the black
    for mask, screen, box in (*tries, (dim(half), False, False), (dim(0.5 * usual), False, False), (colored, True, False)):
        mask = mask & ~found
        spots, n = blobs(mask, right, down)
        for i, s in enumerate(ndimage.find_objects(spots), 1):
            if i > 1500:
                break
            big = tuple(slice(max(q.start - 1, 0), q.stop + 1) for q in s)
            me = spots[big] == i
            area = int(me.sum())
            if area < (6 if screen else 3) or area > 0.6 * solid.sum():
                continue
            if box and (area < 8 or ndimage.binary_fill_holes(me).sum() < 0.9 * (s[0].stop - s[0].start) * (s[1].stop - s[1].start)):
                continue
            ring = ndimage.binary_dilation(me) & ~me & solid[big]
            if ring.sum() < 4 or (border[big] & me).sum() > (0.12 if screen else 0.25) * area + 1:
                continue
            thick = int(ndimage.distance_transform_cdt(np.pad(me, 1), "chessboard").max())
            around = float(lum[big][ring].mean())
            base = float(level[big][ring].mean())
            if screen:
                if thick < 2 or area < 0.75 * (s[0].stop - s[0].start) * (s[1].stop - s[1].start):
                    continue
                deep = 0.7
                if 80 < np.median(hue[big][me]) < 300 and area <= 0.3 * solid.sum():  # red and orange panels are paint
                    part[big][me] = GLASS
            else:
                inner = float(lum[big][me].mean())
                if (lum[big][ring] > (around + inner) / 2).mean() < 0.7:  # a hole has a rim on all sides
                    continue
                if around - inner < max(12, (0.28 if thick > 1 or area >= 16 else 0.38) * around):
                    continue
                deep = (0.8, 1.5, 2.3, 2.5)[min(thick, 4) - 1]
                if inner < 46:
                    part[big][me & (part[big] != GLASS)] = HOLE
            top += 1
            zone[big][me], level[big][me], found[big][me] = top, base - deep, True
    return top


# ------------------------------------------------------------------ light

def glow_of(t: F.Tex, frame: np.ndarray, off: np.ndarray | None) -> np.ndarray | None:
    """Light given off by each pixel. off: the unlit drawing of the same face."""
    preset, params, _ = kind_of(t)
    path = PALE.sub("pale", t.path)
    if DARK.search(path) and not LIT_RE.search(path):
        return None
    solid = frame[..., 3] > CLEAR
    rgb = frame[..., :3].astype(np.float32)
    _, sat, val = eng._hsv(rgb)
    lum = rgb @ LUM
    if off is not None:  # what got brighter when the machine went on
        rise = lum - np.where(off[..., 3] > CLEAR, off[..., :3].astype(np.float32) @ LUM, 0)
        new = np.abs(rgb - off[..., :3].astype(np.float32)).max(-1) > 12
        lit = solid & new & (rise > 4) & ((val > 100) & (sat > 0.45) | (val > 205))
        return np.where(lit, np.clip(1.1 * (val - 90) + 0.5 * np.maximum(lum - 120, 0), 10, 235), 0).astype(np.float32) if lit.any() else None
    if t.ns == "oritech" and "/models/" in path:
        return oritech_light(t, frame)
    if OVERLAY.search(path):
        return np.where(solid & (val > 70), np.clip(70 + 0.6 * val, 0, 215), 0).astype(np.float32)
    if partner_on(t) or t.ns == "lootr":  # there is a lit texture of this face, so this one is off
        return None
    if "/track/" in path and "portal" in path:  # the rail melts into the portal
        hue = eng._hsv(rgb)[0]
        return np.where(solid & ((hue > 255) & (hue < 312) & (sat > 0.32) & (val > 150) | (val > 244)), np.clip(0.9 * val - 60, 0, 200), 0).astype(np.float32)
    named = bool(LIT_RE.search(path) or LAMP.search(path))
    if not params.get("emit"):
        if not named:
            return None
        params = {"emit": {"v": 150, "s": 0.4, "white": 232, "q": 55, "floor": 70, "max": 215}}
    glow = F.glow_of(t, frame, params)
    if glow is not None and not named:  # white paint is not light
        glow = np.where(sat > 0.3, glow, 0)
    return glow


def oritech_light(t: F.Tex, frame: np.ndarray) -> np.ndarray:
    """Oritech draws its lamps as pale cyan, yellow, green and red plates and its heat in hot orange. A painted version has the
    lamps of the plain one: only what is the same on both can be a lamp."""
    base = re.sub(r"models/colored/(.+)_[a-z]+$", r"models/\1", t.id)
    hue, sat, val = eng._hsv(frame[..., :3].astype(np.float32))
    solid = frame[..., 3] > CLEAR
    mask = base + "_glowmask"  # the mod's own list of lamps
    if t.path.endswith("_glowmask") or mask in textures() and image(mask).shape == frame.shape:
        lit = solid if t.path.endswith("_glowmask") else solid & (image(mask)[..., 3] > CLEAR)
        return np.where(lit, np.clip(50 + 0.65 * val, 0, 215), 0).astype(np.float32)
    lit = (hue > 140) & (hue < 205) & (sat > 0.28) & (val > 205) | (hue > 40) & (hue < 65) & (sat > 0.3) & (val > 235) | (hue > 85) & (hue < 150) & (sat > 0.35) & (val > 225)
    lit |= ((hue < 18) | (hue > 345)) & (sat > 0.3) & (sat < 0.6) & (val > 235) | (hue < 40) & (sat > 0.7) & (val > 231)
    if base != t.id and base in textures() and image(base).shape == frame.shape:
        lit &= (image(base)[..., :3] == frame[..., :3]).all(-1)
    return np.where(lit & solid, np.clip(0.8 * val, 0, 205), 0).astype(np.float32)


@lru_cache(4096)
def _on(t: str) -> str | None:
    """The lit texture of an unlit one."""
    base = DARK.sub(lambda m: m[1] + "@" + m[3] + m[4], t, 1)
    names = [base.replace("@", q) for q in ("on", "lit", "active", "powered")] if base != t else [t + q for q in ("_on", "_lit", "_active", "_powered", "/on")]
    return next((q for q in names if q != t and q in textures()), None)


def partner_on(t: F.Tex) -> str | None:
    return _on(t.id)


# ------------------------------------------------------------------ putting it together

def is_flat(t: F.Tex, frame: np.ndarray) -> bool:
    """Masks and overlays of one tone that the game tints or lays over something else."""
    if isinstance(t.spec, dict) and t.spec.get("bevel") == 0.0:
        return True
    a = frame[frame[..., 3] > CLEAR]
    return bool(len(a)) and np.ptp(a[:, :3].astype(int), axis=0).max() < 3 and a[0, :3].min() > 245


def plan_of(t: F.Tex, frame: np.ndarray, lower: F.Tex | None = None) -> Plan:
    """lower: the unlit partner of a lit face. What the face is built of is read from it."""
    off = None if lower is None else lower.rgba
    rects, right, down, middle, whole = layout(t, frame)
    joined = joins(t)
    body = frame if off is None else off
    part, mats = materials(lower or t, body, right, down)
    solid = frame[..., 3] > CLEAR
    flat = is_flat(t, frame)
    see_through = bool((frame[..., 3] < F.OPAQUE_ALPHA).any())
    zone, level = np.zeros(part.shape, int), np.zeros(part.shape, np.float32)
    if not flat and kind_of(lower or t)[2] not in LIVING:
        zone, level = zones(t, body, part, rects, right, down, joined)
    if off is not None:
        now, _ = materials(t, frame, right, down)
        part = np.where(part == 0, now, part)
    glow = glow_of(t, frame, off)
    if glow is not None:
        part = np.where(solid & (glow >= 2), LIGHT, part)
    part = np.where(solid, np.maximum(part, 1), 0)
    wrap = whole and not see_through and not joined and F.repeats(frame) and not (level[0].any() or level[:, 0].any())
    return Plan(part, mats, zone, level, right, down, middle, wrap=wrap,
                edge=0.0 if joined or wrap else 0.35, glow=glow, parallax=whole and not see_through and not joined, flat=flat)


def draw_frame(t: F.Tex, frame: np.ndarray, p: Plan, seed: int):
    if t.c <= 2 or t.grid == 16:
        return draw.render(frame, p, t.c, seed, t.grid)
    art, fine = draw.redraw(frame, p, np.random.default_rng([seed, 32]))
    return draw.render(art, fine, t.c // 2, seed, t.grid)


def render(t: F.Tex):
    fw, fh, _ = F.frames(t)
    h, w = t.rgba.shape[:2]
    c = t.c
    other = partner(t.id)
    off = lower = None
    if other:
        q = image(other)
        k = fw // q.shape[1]  # the lit drawing may have twice as many pixels
        if k and q.shape[1] * k == fw and q.shape[0] * k >= fh and fh % k == 0:
            q = q[:fh // k]
            off = core.up(q, k)
            lower = F.Tex(other, off, None, t.grid, c, specs().get(other, t.spec))
    root = t.id
    while off is not None and partner(root):
        root = partner(root)
    seed = zlib.crc32(root.encode())
    out = [np.zeros((h * c, w * c, 4), np.uint8) for _ in range(3)]
    ground = None  # (drawing, its maps) that every frame is laid over
    if off is not None:
        ground = (off, render(F.Tex(other, q, None, t.grid, c * k, lower.spec)))
    made: dict[bytes, tuple] = {}
    for y in range(0, h - fh + 1, fh):
        for x in range(0, w - fw + 1, fw):
            frame = t.rgba[y:y + fh, x:x + fw]
            key = frame.tobytes()
            if key not in made:
                maps = draw_frame(t, frame, plan_of(t, frame, lower), seed)
                if ground is not None:  # only what changed is new
                    new = core.up((frame != ground[0]).any(-1), c)
                    maps = tuple(np.where(new[..., None], m, g) for m, g in zip(maps, ground[1]))
                    lit = maps[2][..., 3] != ground[1][2][..., 3]
                    maps[2][..., 3] = np.where(lit & ~new, ground[1][2][..., 3], maps[2][..., 3])
                made[key] = maps
            if ground is None:
                ground = (frame, made[key])
            sl = (slice(y * c, (y + fh) * c), slice(x * c, (x + fw) * c))
            for o, m in zip(out, made[key]):
                o[sl] = m
    return tuple(out)
