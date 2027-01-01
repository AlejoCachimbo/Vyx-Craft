"""Family plants: leaves, flowers, crops, mushrooms, coral, sculk, slime, fluids and fire.

look_of() sorts a texture by its name (sort_of) and its colors (pieces), plants_draw.frame() draws one frame.
Everything that depends on a whole texture is worked out once, so that the frames of an animation agree.
"""
from __future__ import annotations

import re
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy import ndimage

from scripts.vyxpack import core
from scripts.vyxpack import family as F
from scripts.vyxpack.core import CLEAR, LUM, Look, Mat
from scripts.vyxpack.families import plants_draw as D

# The first pattern that fits the id decides. What fits none goes by the material preset of the old rules.
SORTS = [(s, re.compile(p)) for s, p in (
    ("crack", r"destroy_stage"),
    ("fluid", r"soft_fluids/|(^|/)liquid/|(^|/)fluids?/|soup$"),
    ("crust", r"(^|/)magma$|log_magma$"),
    ("ice", r"icicle"),
    ("crystal", r"sensor_amethyst$"),
    ("cloth", r"(^|/)rope(_|$)|webbing"),
    ("metal", r"spawner$|chain|bell_buoy|tesseract|(^|/)blocks/off$|display_item_anchor|cursed_ingot"),
    ("copper", r"lightning_rod"),
    ("stone", r"(furnace|blast_furnace|furnator|magmator)\w*_(on|lit)$|furnace_front|trial_spawner|(?<!red)stone|fossil|hydrothermal|taint_rock|void_shale|nebulite"
              r"|dragonforge|brazier(?!.*fire)|end_mineral|augmenting/|tables/|blazing_crystal"),
    ("wood", r"smoker_front|crate|bamboo_(door|trapdoor|mosaic|block)|stripped_|bioshroom_(door|trapdoor)|tower_?dev|wood/door"
             r"|beehive|bee_nest|cursed_infuser|soul_(absorber|mender)|pedestal/|_bundle|herb_jar"),
    ("bark", r"(crimson|warped)_stem|_log(_|\d|$)|log_magma|mangrove_roots|campfire_log|(^|/)slider|mangrove_root$|(^|/)root$|taint_log|edelwood_log"),
    ("wax", r"candle(?!_herb|_flame)|tallow_block|wax"),
    ("torch", r"torch(?!flower|berr)"),
    ("pot", r"flower_pot|sniffer_egg|wraptor_egg"),
    ("food", r"cake|pie(_|\d|$)|pie/|tart|ice_cream|_bag$|snap_unholy|can_of_candy|roast|wellington|crab|saucy_grilled|borscht"
             r"|feast|stuffed|experiment\d|chicken|cheese|helmet|food|biomass|garnish|snake|laowang"),
    ("flesh", r"flesh|gibs|remains|(^|/)mother|spider|rotting|blighted_gunk|cicada|firefly|moonworm|chrysalis|ticwa|trooper"),
    ("gourd", r"pumpkin(?!_stem)|melon(?!_stem)|squash|gourd|cactus|fruit(?!_(leaves|vines|pod))|berry_block|honeycomb"),
    ("dirt", r"_dirt|_path$|grass_block(?!.*(top|slab))|clump_soil|quicksand|taint_(crust|soil)"),
)]
BY_PRESET = {"foliage_leaves": "leaf", "plant_cutout": "plant", "mushroom_organic": "mushroom", "sculk_organic": "sculk", "slime_gel": "slime",
             "emissive_fire": "fire", "fluid_lava": "fluid", "fluid_water": "fluid"}
PLANTLIKE = re.compile(r"leaves|sapling|grass|flower|mushroom|vine|roots_(top|side)_|moss|strangeroot|stonett")
CRATE = re.compile(r"crate|_bag(_|$)|_bundle")
CORAL = re.compile(r"coral|anemone|sponge|clams|mussels|hive_wall")
LEAVES = re.compile(r"leaves|leaf_(pile|litter|block)|blossom_block|chorus_blossom|vine_block|moss|thornbloom|blossom$")
THICK = re.compile(r"cement|concrete|slurry|mud|amalgam|plastic|goo|tar(_|$)|resin|batter|soup|chocolate")
MILKY = re.compile(r"milk|honey|cream|tallow|potion|cement|concrete|slime|essence|goo")
GREEN = (62, 172)
GLOWS = re.compile(r"glow(ing|bone|mask)|_glow(_|$)|shimmerweed|face_lit$")  # must give light even if the old rules found none
BOXES = set((Path(__file__).with_name("plants_boxes.txt")).read_text().split())  # see plants_boxes.py
SOFT = {"leaf", "plant", "coral", "mushroom", "sculk", "slime", "fire", "crack", "fluid", "cloth", "ice"}  # shapes that get finer steps on the 32 grid


def sort_of(t: F.Tex) -> str:
    preset = t.spec if isinstance(t.spec, str) else t.spec["preset"]
    if preset.startswith("fluid_") and not re.search(r"biomass|magma$", t.path) or t.name.endswith(("_still", "_flow", "_flowing", "water_overlay")):
        return "fluid"
    for sort, pattern in SORTS:
        if pattern.search(t.path) and not (sort in ("bark", "stone", "gourd") and PLANTLIKE.search(t.name)):
            return sort
    if CORAL.search(t.path):
        return "coral"
    if LEAVES.search(t.name):
        return "leaf"
    return BY_PRESET.get(preset, "plant")


def pieces(rgb: np.ndarray, solid: np.ndarray, sort: str) -> np.ndarray:
    """1 green (or what the plant is mostly made of), 2 wood, 3 petals and everything of another color, 4 berries."""
    hue, sat, val = F.eng._hsv(rgb.astype(np.float32))
    part = solid.astype(int)
    if not solid.any() or np.median(sat[solid]) < 0.07 and np.percentile(sat[solid], 95) < 0.2:
        return part  # a gray texture that the game tints
    green = solid & (hue > GREEN[0]) & (hue < GREEN[1]) & (sat > 0.16)
    brown = solid & (hue > 8) & (hue < 50) & (sat > 0.22) & (val < 150)
    if green.sum() < 0.1 * solid.sum():  # not a green plant: its own color is that of its foot
        low = np.nonzero(solid.any(-1))[0][-1]
        foot = solid.copy()
        foot[:max(low - 3, 0)] = False
        c = np.median(rgb[foot if sort == "plant" else solid], 0).astype(np.float32)
        h0, s0, v0 = (float(q) for q in F.eng._hsv(c))
        turn = np.abs((hue - h0 + 180) % 360 - 180)
        green = solid & (((turn < 34) | (sat < 0.12)) if s0 > 0.15 else (sat < 0.3)) & (np.abs(val - v0) < 130)
        brown &= False
    part[solid & ~green] = 3
    part[brown & ~green] = 2
    return part


def berries(part: np.ndarray) -> np.ndarray:
    """Small round spots of another color are berries (or fruit): they get their own number."""
    spots, n = ndimage.label(part == 3)
    for i, box in enumerate(ndimage.find_objects(spots), 1):
        h, w = (q.stop - q.start for q in box)
        area = (spots[box] == i).sum()
        if h <= 4 and w <= 4 and abs(h - w) <= 1 and 3 <= area <= 16 and area >= 0.7 * h * w:
            part[spots == i] = 4
    return part


def raised(frame: np.ndarray, part: np.ndarray, mats: dict, want: dict) -> np.ndarray:
    """Lift of every pixel, so that part i lies want[i] texels above part 1 whatever its tone is."""
    lum = frame[..., :3].astype(np.float32) @ LUM
    out = np.zeros(part.shape, np.float32)
    base = part == 1
    for i, up in want.items():
        q = part == i
        if q.any():
            low = np.median(lum[base]) - np.median(lum[q]) if base.any() else 0  # what the tones would do on their own
            a, b = core.value(mats[i], 1), core.value(mats[i], 2)
            own = np.sign(low) * ((mats[i].step or a) + (mats[i].more or b) * min(abs(low) / 90, 1)) if abs(low) > 8 else 0
            out[q] = up + own
    return out


def inside_crate(frame: np.ndarray) -> np.ndarray:
    """1 the wood of a crate (or the cloth of a bag), 2 what lies in it: everything that has another color than the rim."""
    rgb = frame[..., :3].astype(np.float32)
    hue, sat, _ = F.eng._hsv(rgb)
    rim = np.ones(hue.shape, bool)
    rim[1:-1, 1:-1] = False
    rim &= frame[..., 3] > CLEAR
    if not rim.any():
        return (frame[..., 3] > CLEAR).astype(int)
    h0, s0, _ = (float(q) for q in F.eng._hsv(np.median(rgb[rim], 0)))
    turn = np.abs((hue - h0 + 180) % 360 - 180)
    other = (turn > 22) & (sat > 0.12) | (np.abs(sat - s0) > 0.33)
    return np.where(frame[..., 3] > CLEAR, 1 + (other & ~rim), 0)


def frames_of(t: F.Tex):
    fw, fh, _ = F.frames(t)
    h, w = t.rgba.shape[:2]
    return [(y, x, t.rgba[y:y + fh, x:x + fw]) for y in range(0, h - fh + 1, fh) for x in range(0, w - fw + 1, fw)]


def _sat(frame: np.ndarray) -> np.ndarray:
    return F.eng._hsv(frame[..., :3].astype(np.float32))[1]


def smooth_of(t: F.Tex):
    return None if isinstance(t.spec, str) else t.spec.get("smooth")


def look_maker(t: F.Tex):
    """A function frame -> (Look, Style) for one texture."""
    sort = sort_of(t)
    every = frames_of(t)
    moving = len(every) > 1 and isinstance(t.meta, dict) and "animation" in t.meta
    first = every[0][2]
    full = bool((t.rgba[..., 3] > 250).all())
    cut = bool((t.rgba[..., 3] <= CLEAR).any())
    wrap = D.meets(first, sort)
    base = F.default_look(t, first)
    gloss = smooth_of(t)
    soft = (sort == "leaf" or sort in SOFT and t.id not in BOXES) and not re.search(r"dripleaf_(side|top|tip)", t.name)
    style = D.Style(sort, moving=moving, soft=soft)
    params = F.eng.resolve_params(t.spec, t.ns, t.path + ".png", "block", t.rgba)[1]
    shiny = None if isinstance(t.spec, str) else t.spec.get("f0")

    strip = None

    def parts(frame, at, kind):  # the parts of a plant; for an animation worked out over all frames together, so that they stay the same
        nonlocal strip
        if not moving:
            return pieces(frame[..., :3], frame[..., 3] > CLEAR, kind)
        if strip is None:
            strip = pieces(t.rgba[..., :3], t.rgba[..., 3] > CLEAR, kind)
        return strip[at[0]:at[0] + frame.shape[0], at[1]:at[1] + frame.shape[1]].copy()

    def one(mat: Mat, frame, **more):
        return Look(mats={1: mat}, wrap=wrap, parallax=full, glow=F.glow_of(t, frame, params), **more)

    if sort == "fluid":
        hot = bool(re.search(r"lava|magma|molten|hot_metal|plasma", t.path))
        glow = params.get("emit") if not hot else None
        mat = Mat("metal", f0=shiny, step=0.03, more=0.06, grain=0, jitter=0, gloss=(238, 238)) if shiny else \
            Mat("fluid", step=0.16 if hot else 0.03, more=0.30 if hot else 0.05, grain=0, jitter=0,
                gloss=(70, 70) if hot else (140, 140) if THICK.search(t.path) else (236, 236), sss=130 if MILKY.search(t.path) else 0)
        style.fluid = True

        def look(frame, at=(0, 0)):
            out = Look(mats={1: mat}, wrap=True, parallax=False, glow=F.glow_of(t, frame, params) if glow else None)
            if hot:  # light follows the heat
                lum = frame[..., :3].max(-1) * 0.4 + frame[..., :3] @ LUM * 0.6
                out.glow = np.where(frame[..., 3] > CLEAR, np.clip(70 + 0.85 * lum, 90, 250), 0).astype(np.float32)
            return out
    elif sort == "fire":
        style.fluid = True
        mat = Mat("fire", step=0.06, more=0.10, grain=0, jitter=0, gloss=(40, 40))

        def look(frame, at=(0, 0)):
            top = frame[..., :3].max(-1).astype(np.float32)
            glow = np.where(frame[..., 3] > CLEAR, np.clip(60 + 0.74 * top, 90, 250), 0).astype(np.float32)
            return Look(mats={1: mat}, wrap=wrap, parallax=False, glow=glow)
    elif sort == "crack":
        style.fluid = True
        look = lambda frame, at=(0, 0): one(Mat("fluid", step=0, more=0, grain=0, jitter=0, gloss=(40, 40)), frame)
    elif sort in ("leaf", "plant", "torch", "bark", "pot", "gourd", "coral", "dirt"):
        still = 0 if moving and cut else None  # single squares must not change from frame to frame
        leaf = Mat("leaf", tol=11, step=0.62, more=0.85, sss=170, gloss=gloss or (60, 128), jitter=still, grain=0.8)
        plant = Mat("plant", tol=9, step=0.42, more=0.60, sss=160, gloss=gloss or (56, 116), jitter=still, grain=0.8)
        wood = Mat("bark", tol=8, step=0.40, jitter=still, grain=0.8)
        petal = Mat("plant", tol=10, step=0.36, more=0.45, sss=210, gloss=gloss or (72, 132), jitter=still, grain=0.45)
        berry = Mat("flesh", tol=10, step=0.34, sss=120, gloss=(140, 205), jitter=still, grain=0.4)
        body = {"leaf": leaf, "torch": wood, "bark": wood, "pot": Mat("brick"), "gourd": Mat("flesh", sss=90, gloss=(84, 148), grain=0.6, jitter=0.010), "dirt": Mat("soil"),
                "coral": Mat("flesh", tol=8, step=0.48, more=0.75, sss=100, gloss=gloss or (70, 140), grain=0.7, jitter=still)}.get(sort, plant)
        if re.search(r"(^|[/_])dead|withered", t.path) and sort in ("coral", "plant"):
            body = Mat("bone" if sort == "coral" else "bark", tol=8, step=0.42, more=0.60, gloss=(24, 64), sss=20 if sort == "coral" else 70, jitter=still)
        pieced = sort in ("leaf", "plant")

        def look(frame, at=(0, 0)):
            out = one(body, frame)
            if sort == "bark" and re.search(r"(crimson|warped)_stem$", t.name) and full:  # glowing veins in the bark
                hue, sat, _ = F.eng._hsv(frame[..., :3].astype(np.float32))
                out.part = 1 + (sat > 0.62).astype(int)
                out.mats = {1: body, 2: Mat("flesh", tol=8, step=0.3, sss=90, gloss=(90, 150), jitter=0, grain=0.5)}
                out.lift = raised(frame, out.part, out.mats, {2: -0.9})
            if not pieced:
                return out
            part = berries(parts(frame, at, sort))
            if sort == "leaf" and not (part == 1).any():
                part[part == 3] = 1
            out.mats, out.part = {1: body, 2: wood, 3: petal, 4: berry}, part
            out.lift = raised(frame, part, out.mats, {2: -0.4, 3: 0.7, 4: 1.0})
            return out
    elif sort == "crust":  # dark crust with glowing cracks in it
        heat = lambda a: a[..., :3].max(-1).astype(np.float32)
        solid_heat = heat(t.rgba)[t.rgba[..., 3] > CLEAR]
        border = float(np.percentile(solid_heat, 12) + solid_heat.max()) / 2
        rock = Mat("bark" if "log" in t.name else "stone", step=0.4, jitter=0)
        cleft = Mat("fluid", step=0.10, more=0.2, grain=0.3, jitter=0, gloss=(60, 60))

        def look(frame, at=(0, 0)):
            out = one(rock, frame)
            lit = (heat(frame) > border) & (_sat(frame) > 0.35)
            out.part = np.where(frame[..., 3] > CLEAR, 1 + lit, 0)
            out.mats = {1: rock, 2: cleft}
            out.lift = raised(frame, out.part, out.mats, {2: -1.2})
            out.glow = np.where(lit, np.clip(heat(frame) * 0.95 - 10, 60, 250), 0).astype(np.float32)
            return out
    elif sort == "mushroom" and cut:  # the cap lies over the stem
        cap = Mat("flesh", tol=6, step=0.42, more=0.70, sss=120, gloss=gloss or (78, 146), grain=0.8)
        stem = Mat("flesh", tol=6, step=0.34, more=0.50, sss=150, gloss=(50, 104), grain=0.6)

        def look(frame, at=(0, 0)):
            out = one(stem, frame)
            part = parts(frame, at, "plant")
            if (part == 3).any():
                out.part, out.mats = np.where(part == 2, 3, part), {1: stem, 3: cap}
                out.lift = raised(frame, out.part, out.mats, {3: 0.8})
            return out
    else:
        mat = {"mushroom": Mat("flesh", tol=6, step=0.42, more=0.70, sss=100, gloss=gloss or (70, 138), grain=0.8, jitter=0.010),
               "sculk": Mat("flesh", jitter=0.012, tol=4, step=0.45, more=0.9, sss=70, gloss=gloss or (70, 150), grain=0.8),
               "slime": Mat("slime", tol=10, step=0.28, more=0.5, gloss=gloss or (190, 240), sss=200),
               "wax": Mat("flesh", tol=6, step=0.34, more=0.5, sss=190, gloss=(100, 156), grain=0.35, jitter=0.005),
               "food": Mat("soil", tol=6, step=0.40, more=0.6, gloss=gloss or (50, 112), sss=40, grain=0.6, jitter=0.010),
               "flesh": Mat("flesh", tol=6, step=0.42, more=0.65, sss=130, gloss=gloss or (80, 160), jitter=0.012),
               "ice": Mat("ice"), "crystal": Mat("crystal"), "cloth": Mat("cloth"), "stone": Mat("stone"), "wood": Mat("wood"), "metal": Mat("metal", f0=230),
               "copper": Mat("metal", f0=234)}[sort]
        if moving and not full:
            mat.jitter = 0

        def look(frame, at=(0, 0)):
            out = one(mat, frame, square=sort in ("stone", "wood", "metal", "copper") and not moving)
            if CRATE.search(t.name):
                out.part = inside_crate(frame)
                out.mats = {1: Mat("cloth") if "bag" in t.name else mat, 2: Mat("flesh", tol=7, step=0.5, sss=70, gloss=(90, 165), grain=0.5)}
            if sort in ("metal", "wood") and len(base.mats) > 1:
                out.mats, out.part = base.mats, F.default_look(t, frame).part
            return out
    if style.fluid:
        return look, style, every
    lum = (t.rgba[..., :3].astype(np.float32) @ LUM)[t.rgba[..., 3] > CLEAR]
    weak = float(np.clip(np.ptp(np.percentile(lum, (5, 95))) / 55, 0.35, 1)) if len(lum) else 1  # dark and even drawings: smaller steps of tone count too

    top = t.rgba[..., :3].max(-1)[t.rgba[..., 3] > CLEAR].astype(np.float32)
    low = float(np.percentile(top, 60)) if len(top) else 0

    def finer(frame, at=(0, 0)):
        out = look(frame, at)
        if GLOWS.search(t.name) and (out.glow is None or not out.glow.any()):  # the lighter spots, softly on a full face
            val = frame[..., :3].max(-1).astype(np.float32)
            on = (frame[..., 3] > CLEAR) & (val >= low)
            out.glow = np.where(on, (40 if full else 70) + (60 if full else 110) * np.clip((val - low) / max(float(top.max()) - low, 8), 0, 1), 0).astype(np.float32)
        out.mats = {i: replace(m, tol=max((core.value(m, 0) if m.tol is None else m.tol) * weak, 2.5)) for i, m in out.mats.items()}
        return out
    return finer, style, every


def render(t: F.Tex):
    look, style, every = look_maker(t)
    out = [np.zeros((t.rgba.shape[0] * t.c, t.rgba.shape[1] * t.c, 4), np.uint8) for _ in range(3)]
    for y, x, frame in every:
        h, w = frame.shape[:2]
        for o, m in zip(out, D.frame(t, frame, look(frame, (y, x)), style)):
            o[y * t.c:(y + h) * t.c, x * t.c:(x + w) * t.c] = m
    return tuple(out)
