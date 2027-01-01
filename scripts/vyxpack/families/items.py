"""Family items: everything you hold.

  drawn      a 16 x 16 drawing: the approved style of pixlli_items.process, untouched
  sprites    a finer drawing (24 to 128 pixels): the same style on its own grid (sprite())
  sheets     pictures of 3D models and flat faces: built things, rendered by the shared core (sheet_look())
  layers     pictures that the game stacks and tints: they fit onto each other (fitted()) and keep their grays (keep_tones())
"""
from __future__ import annotations

import re
from contextlib import contextmanager
from dataclasses import replace
from functools import partial
from unittest import mock

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve

from scripts.pixlli import double_grid, grid32, smooth_gear
from scripts.pixlli import pixlli_engine as eng
from scripts.pixlli import pixlli_items as P
from scripts.vyxpack import core
from scripts.vyxpack import family as F
from scripts.vyxpack.core import Look, Mat
from scripts.vyxpack.families.items_fits import FITS

CLEAR = core.CLEAR
MAX_SPRITE = 128  # larger pictures have no squares to build from
LUM = core.LUM
# pictures of 3D models by name; the rest is told apart by its outline (is_sheet)
SHEET = re.compile(r"_3d|(^|/|_)3d(/|_|$)|model|/shaders/|/revolvers|/dev_caps/|hybrid_aquatic:item/armor/|(light|medium|heavy)_armor/(light|medium|heavy)_armor|/equipment/|/package/|mob_capture_card/|^cataclysm:item/(?!zweiender|final_fractal|ceraunus_chain)")
SHEET16 = re.compile(r"quantum_catcher/|/lootcrate/|/seaglide/|dowsing_rod_leaves|color_applicator_tip|weapon/\w+_mag|ti-69/|cbc_at:item/(ha|heavy|medium|rocket)_|:item/(extendo_grip|linked_controller\w*"
                     r"|meteorite_compass|star_cube\w*|cardboard_sword_in_hand|mobile_packager|binoculars|autocannon_cartridge|cannon_welder|turret_operator_hat|propulsion_core|unfinished_vector_core"
                     r"|broken_spawner|doomeden_rapier|orb_of_prophecy|lens_of_veritatis|soul_extractor_\w+|esoteric_tesseract_\w+|hurricane_core|shadow_crystal_candy|staff_of_the_nines_\w+"
                     r"|pharaohscepter|conductor_whistle|zapper_staff|(studded_)?cestus|spyglass_model|pressure_goggles_\w+|goggles_model|camo_applicator|logistics_configurator|pneumatic_wrench)$")
LIT = re.compile(r"_e$|glowmask|_glow(_layer|_flawless)?$|_lights(_|$)|_led$|simplyswords:item/\w+_(layer(_\d|_32x32)?|effect(_above|_below)?|aura|eyes|lightning)$")  # layers of what shines

# layers that get their color from the game
TINT = re.compile(r"overlay|_tint|_layer_?\d?$|colou?r(less|ed)?(_layer)?$|_fill_\d|satchel_dye|seat_(item_)?dye|_led$|_eyepiece$|_light$|potion_?flask|brittle_potion|tipped_\w+_(head|base)$|/coating/|silentgear:item/"
                  r"|minecraft:item/(leather_|spawn_egg|firework_star|bucket_fluid)|mekanism\w*:item/(clump|crystal|shard|dirty_dust|dust|ingot|nugget|gem)$|thaumaturge:item/\w*(cloth|_over)|immersive_armors:item/(robe|divine)"
                  r"|neovitae:item/(alchemic_liquid|dagger_potion|spiritus)|tombstone:item/(grave_dust_tint|rune|tablet|lollipop|book_part|grave_inscription|bone_needle)|immersiveengineering:item/(shader_\d|earmuffs|bullet_\w+_layer)"
                  r"|malum:item/ether/|aether:item/(accessories/leather_gloves|miscellaneous/moa_egg)|arctic_\w+_0$|mutantmonsters:item/spawn_egg|ender(io|stellar)\w*:item/paint|chalk_base|kubejs:item/bucket_(fluid|mask)|create:item/dye_|/shaders/|species:item/speclight")
SILENT = re.compile(r"silentgear:item/(\w+)(?:/broken|/cast)?/((?:main|rod|tip|guard|binding|grip|fletching|bowstring|line|_highlight|adornment)\w*)$")
SILENT_PARTS = (("main_splotches", "body", "plain"), ("main", "head", "metal"), ("tip", "head", "metal"), ("guard", "guard", "metal"), ("rod", "handle", "wood"), ("grip", "handle", "cloth"),
                ("binding", "guard", "leather"), ("fletching", "body", "cloth"), ("bowstring", "string", "cord"), ("line", "string", "cord"), ("_highlight", "body", "plain"), ("adornment", "gem", "crystal"))
WHOLE = {t: np.array([[int(row, 16) >> 15 - x & 1 for x in range(16)] for row in rows.split()], bool) for rows, ts in FITS.items() for t in ts.split()}

LETTER = re.compile(r":item/track(_incomplete)?/\w+_(narrow|wide)$")

LIVING = re.compile(r"^create_vampirism:item/.*(brain|guts|liver|lungs|stomach|bloody_mass)|^occultism:item/advancement/")  # nothing in it is metal
JAR = re.compile(r"^easy_mob_farm:item/.*frog_catalyst")  # gray glass, not iron
CARD = re.compile(r"/mob_capture_card/")  # a printed card: only gold is metal
# weapons of brown, yellow or pale metal, which the colors alone make wood or bone
ALLOY = re.compile(r"(?!.*bow)(simplyswords:item/mythicmetals_compat/.*_(banglum|palladium)$|spartan_weaponry_unofficial:item/(constantan|electrum|nickel|platinum|steel|tin|iron)_|l2weaponry:item/\w+/(cloggrum|ice_dragonsteel)/)")
ALLOY_F0 = (("electrum", 231), ("banglum", 255), ("palladium", 255), ("constantan", 255), ("cloggrum", 255), ("", 230))


def render(t: F.Tex):
    fw, fh, _ = F.frames(t)
    if not (t.rgba[..., 3] > 0).any():
        return F.render_all(t)
    small = (fw, fh, t.c) == (16, 16, 4)
    if SHEET16.search(t.id) or full(t) if small else is_sheet(t) or max(fw, fh) > MAX_SPRITE and blown_up(t) == 1:
        return F.render_all(t, sheet_look)
    k = 1 if small else blown_up(t)
    if k > 1:
        return enlarged(t, k)
    maps = drawn(t) if small else sprites(t)
    if is_tinted(t):
        maps = keep_tones(t, maps)
    return shine(t, maps) if LIT.search(t.id) else maps


def shine(t: F.Tex, maps):
    """A layer that only holds what shines: the brighter, the more light. Light is not metal."""
    color, normal, spec = maps
    spec = spec.copy()
    spec[..., 1] = np.where(spec[..., 1] >= 230, 10, spec[..., 1])
    spec[..., 3] = np.where(color[..., 3] > CLEAR, lit_up(color), 255)
    return color, normal, spec


def lit_up(rgba: np.ndarray) -> np.ndarray:
    light = 230 * (rgba[..., :3].max(-1) / 255.0) ** 1.5
    return np.where(light >= 2, light, 255).astype(np.float32)


# ---------------------------------------------------------------- 16 x 16 drawings, and layers
def drawn(t: F.Tex):
    """The approved style. A layer of a stack also gets the outline of the whole stack."""
    silent, name = SILENT.match(t.id), t.path
    if silent:  # the renderer goes by the name: "sword_main_generic_hc" is a part of a sword
        name = f"{silent[1]}_{t.name}"
    with mock.patch.object(P, "find_parts", partial(silent_parts, silent[1], t.name) if silent else finder(t.id)), \
            mock.patch.object(grid32, "outline", partial(fitted, WHOLE[t.id]) if t.id in WHOLE else grid32.outline):
        mask = t.spec.get("metal_mask") if isinstance(t.spec, dict) else None
        if max(t.rgba.shape[:2]) * 4 > eng.MAX_ATLAS_DIM or mask in ("warm", "warm_copper"):
            maps = sprites(t, name)  # the old engine makes long strips smaller, and does not know these masks
        else:
            maps = P.process(t.rgba, t.ns, name + ".png", t.spec, 64, t.meta, "item", t.grid)[:3]
    if t.grid == 32 and LETTER.search(t.id):
        letter(t, maps)
    return maps


def letter(t: F.Tex, maps) -> None:
    """The N or W in the corner of a track stays a letter: square, and without a surface (changes maps)."""
    spots, _ = ndimage.label(t.rgba[:16, :16, 3] > CLEAR, np.ones((3, 3)))
    i = spots[:3, :3].max()
    if not i or (spots == i).sum() > 20:
        return
    area = spots == i
    here = np.pad(core.up(area, 4), 4)
    here = ndimage.binary_dilation(here, np.ones((3, 3)), 2)[4:-4, 4:-4] & ~core.up((spots > 0) & ~area, 4)
    alone = np.where(area[..., None], t.rgba[:16, :16], 0).astype(np.uint8)
    for m, q in zip(maps, core.render(alone, Look(mats={1: Mat("plain", grain=0.3, jitter=0)}, wrap=False, parallax=False), 4, t.seed)):
        m[:64, :64][here] = q[here]


def fitted(whole: np.ndarray, frame: np.ndarray, name: str, string: np.ndarray, outline=grid32.outline) -> np.ndarray:
    """The squares of one layer: what belongs to it in the outline of the whole stack."""
    solid = frame[..., 3] > CLEAR
    whole = whole | solid
    stack = np.zeros_like(frame)
    stack[whole] = 255
    big = outline(stack, name, string)
    y, x = ndimage.distance_transform_edt(~core.up(whole, 2), return_distances=False, return_indices=True)
    return big & solid[y // 2, x // 2]


def silent_parts(tool: str, name: str, frame: np.ndarray, *_):
    """find_parts for a layer of Silent Gear: the file name says what it is. Metal parts get any tint, so they are iron only until keep_tones."""
    solid = (frame[..., 3] > CLEAR).astype(int)
    role, kind = next((r, k) for q, r, k in SILENT_PARTS if name.startswith(q))
    if role == "head":
        role = "blade" if grid32.BLADE.search(tool) else "body" if P.ARMOR.search(tool) or tool in ("elytra", "ring", "necklace", "bracelet", "shield") else "head"
    return solid, {1: role}, {1: (kind, 230 if kind == "metal" else P.LOOK[kind][2])}


def is_tinted(t: F.Tex) -> bool:
    """Whether the game gives this picture its color: gray, and named like a layer."""
    if not (SILENT.match(t.id) or TINT.search(t.id)):
        return False
    rgb = t.rgba[t.rgba[..., 3] > CLEAR][:, :3].astype(int)
    return bool(np.percentile(np.ptp(rgb, 1), 98) <= 10)


def keep_tones(t: F.Tex, maps):
    """Brings the squares back to the grays they had, so that the tint comes out as bright as before. Metal takes its color from the tint."""
    color, normal, spec = (m.copy() for m in maps)
    solid, on = t.rgba[..., 3] > CLEAR, color[..., 3] > 0
    c, (h, w) = t.c, solid.shape
    lum = color[..., :3].astype(np.float32) @ LUM
    sums = lambda a: a.reshape(h, c, w, c).sum((1, 3))
    there = solid & (sums(on) > c * c / 2)
    if there.any():
        was, now = (t.rgba[..., :3].astype(np.float32) @ LUM)[there], sums(lum * on)[there] / sums(on)[there]
        k = np.cov(now, was)[0, 1] / max(now.var(), 1e-3) if now.std() > 4 and len(now) > 3 else 1.0
        k = float(np.clip(k, 0.7, 2.0))
        lum = np.clip(was.mean() + k * (lum - now.mean()), 0, 255)
    color[..., :3] = np.where(on, np.rint(lum), 0).astype(np.uint8)[..., None]
    spec[..., 1] = np.where(spec[..., 1] >= 230, 255, spec[..., 1])
    return color, normal, spec


def first(t: F.Tex) -> np.ndarray:
    """Everything that is covered in any frame."""
    fw, fh, _ = F.frames(t)
    h, w = t.rgba.shape[0] // fh * fh, t.rgba.shape[1] // fw * fw
    return (t.rgba[:h, :w, 3] > CLEAR).reshape(h // fh, fh, w // fw, fw).any((0, 2))


def full(t: F.Tex) -> bool:
    return bool((t.rgba[..., 3] > CLEAR).all())


def is_sheet(t: F.Tex) -> bool:
    """Whether a picture is cut up for a 3D model: boxes that stand in the corner of the picture, or many pieces with straight edges."""
    if SHEET.search(t.id):
        return True
    on = first(t)
    if on.all():
        return True
    h, w = on.shape
    touch = (on[0].mean() + on[:, 0].mean()) / 2
    out = np.pad(on, 1)
    sides = [on & ~out[:-2, 1:-1], on & ~out[2:, 1:-1], on & ~out[1:-1, :-2], on & ~out[1:-1, 2:]]
    corners = sum((a & b).sum() for a in sides[:2] for b in sides[2:])
    straight = sum(q.sum() for q in sides) / max(corners, 1) * 16 / max(h, w)
    y, x = np.nonzero(on)
    left = x.mean() < 0.45 * w
    if x.mean() < 0.42 * w and y.mean() < 0.42 * h:
        return True
    return bool(touch > 0.3 or ndimage.label(on, np.ones((3, 3)))[1] >= 3 and straight > 2.2 and not touch == 0 or straight > 3.5 and touch > 0.15 and left)


def blown_up(t: F.Tex) -> int:
    """How many pixels wide each square of the drawing is: some mods save a 16 x 16 drawing as a large picture."""
    fw, fh, _ = F.frames(t)
    for k in range(min(fw, fh) // 16, 1, -1):
        if fw % k == fh % k == 0 and np.array_equal(t.rgba, core.up(t.rgba[::k, ::k], k)):
            return k
    return 1


def enlarged(t: F.Tex, k: int):
    """Draws the real drawing of a blown-up picture, and brings the result to the size of that picture."""
    small = replace(t, rgba=t.rgba[::k, ::k], c=4, meta=None)
    fw, fh, _ = F.frames(t)
    small.meta = {"animation": {"width": fw // k, "height": fh // k}} if t.rgba.shape[:2] != (fh, fw) else None
    small.c = max(4 * 16 // (max(fw, fh) // k), 2)
    maps = render(small)
    h, w = t.rgba.shape[0] * t.c, t.rgba.shape[1] * t.c
    y, x = np.arange(h) * maps[0].shape[0] // h, np.arange(w) * maps[0].shape[1] // w
    return tuple(m[y][:, x] for m in maps)


# ---------------------------------------------------------------- finer sprites
def sprites(t: F.Tex, name: str = ""):
    """Every frame of a drawing with more than 16 pixels, in the style of the 16 x 16 ones. Also 16 x 16 strips that are too long for the old engine."""
    fw, fh, _ = F.frames(t)
    _, params, sub = eng.resolve_params(t.spec, t.ns, t.path + ".png", "item", t.rgba)
    stats = eng._global_stats(t.rgba, params, sub)
    h, w = t.rgba.shape[:2]
    out = [np.zeros((h * t.c, w * t.c, 4), np.uint8) for _ in range(3)]
    done = {}
    for y in range(0, h - fh + 1, fh):
        for x in range(0, w - fw + 1, fw):
            frame = t.rgba[y:y + fh, x:x + fw]
            key = frame.tobytes()
            if key not in done:
                done[key] = sprite(t, frame, name or t.path, params, sub, stats)
            for o, m in zip(out, done[key]):
                o[y * t.c:(y + fh) * t.c, x * t.c:(x + fw) * t.c] = m
    return tuple(out)


def sprite(t: F.Tex, frame: np.ndarray, name: str, params: dict, sub, stats):
    """One frame: the renderer of the 32 grid takes the drawing as it is. Drawings with one texel per pixel are rendered
    at twice the size and made smaller again, so that they get the same forms, joints and edges."""
    h, w = frame.shape[:2]
    if not (frame[..., 3] > CLEAR).any():
        return [np.zeros((h * t.c, w * t.c, 4), np.uint8), np.full((h * t.c, w * t.c, 4), (128, 128, 255, 255), np.uint8), np.full((h * t.c, w * t.c, 4), (0, 0, 0, 255), np.uint8)]
    n = -(-max(h, w, 16) // 8) * 8  # the renderer wants a square
    art = np.zeros((n, n, 4), np.uint8)
    art[:h, :w] = frame
    c = max(t.c, 2)
    size = n * c
    glow = np.zeros((size, size, 4), np.float32)
    lit = F.glow_of(t, art, params)
    glow[..., 3] = 255 if lit is None else core.up(np.where(lit >= 2, np.minimum(lit, 254), 255), c)
    file = name.rsplit("/", 1)[-1] + ".png"
    if (h, w) == (16, 16):
        return P.render(art, file, name + ".png", params, sub, stats, glow, t.seed, size, t.grid)
    with fine_grid(size, shades(art)), mock.patch.object(P, "find_parts", finder(t.id)):
        maps = P.render(art, file, name + ".png", params, sub, stats, glow, t.seed, size, 32)
    if c > t.c:
        maps = half(maps)
    return [m[:h * t.c, :w * t.c] for m in maps]


def finder(tid: str):
    """find_parts for this item, with the materials that its name tells better than its colors."""
    if not (LIVING.search(tid) or JAR.search(tid) or ALLOY.match(tid)):
        return P.find_parts

    def find(*args, old=P.find_parts):
        part, roles, made = old(*args)
        if ALLOY.match(tid):
            if not any(made[i][0] == "metal" for i, role in roles.items() if role in ("blade", "head", "body")):
                f0 = next(v for name, v in ALLOY_F0 if name in tid)
                made = {i: m if roles[i] in ("handle", "gem", "string") else ("metal", f0) for i, m in made.items()}
        else:
            kind = "food" if LIVING.search(tid) else "glass"
            made = {i: (kind, P.LOOK[kind][2]) if m[0] == "metal" else m for i, m in made.items()}
        return part, roles, made
    return find


@contextmanager
def fine_grid(size: int, soft: float):
    """Lets pixlli_items.render (grid 32) draw on a grid of any size: the drawing is taken as it is, and large systems are solved sparse.
    soft: tones that differ by less are one plate."""
    n = size * P.FINE * max(128 // size, 1)  # samples the renderer expects back
    facets, pool = P._facets, P._pool

    def cut(rng, mask, cell, tall):
        k = mask.shape[0] // n  # it asks with a mask that fits 32 squares
        return facets(rng, mask[::k, ::k], cell * n / 256, tall)

    with mock.patch.multiple(P, _facets=cut, _pool=lambda a, f: pool(a, f) if f else a, levels=partial(levels, soft=soft), tone_step=partial(tone_step, soft=soft)), \
            mock.patch.object(grid32, "draw", lambda frame, name, part, roles, made, seed=0: (frame, part)):
        yield


def shades(art: np.ndarray) -> float:
    """Smallest difference of tone that is drawn on purpose: 2 levels, more in a picture full of soft gradients."""
    solid = art[..., 3] > CLEAR
    lum = art[..., :3].astype(np.float32) @ LUM
    near = np.abs(np.diff(lum, axis=1))[solid[:, 1:] & solid[:, :-1]]
    near = near[near > 0.5]
    return float(np.clip(0.8 * np.median(near), 2, 7)) if len(near) > 0.6 * solid.sum() else 2.0


def tone_step(d, sort, grid=16, soft=2.0):
    """pixlli_items.tone_step with a threshold that fits the drawing."""
    base, more, _ = P.STEPS[sort]
    return np.sign(d) * np.clip((np.abs(d) - soft) / (2 * soft), 0, 1) * (base + more * np.clip(np.abs(d) / 90, 0, 1))


def levels(lum, part, roles, sort, grid=16, soft=2.0):
    """pixlli_items.levels for drawings with thousands of plates."""
    h, w = lum.shape
    rank = np.zeros((h, w))
    for i, role in roles.items():
        rank[part == i] = P.RANK[role]
    a = np.arange(h * w).reshape(h, w)
    i, j = np.concatenate([np.stack([a[:, :-1].ravel(), a[:, 1:].ravel()]), np.stack([a[:-1].ravel(), a[1:].ravel()])], 1)
    both = (part.ravel()[i] > 0) & (part.ravel()[j] > 0)
    i, j = i[both], j[both]
    d, over = lum.ravel()[i] - lum.ravel()[j], rank.ravel()[i] - rank.ravel()[j]
    one = (np.abs(d) <= soft) & (over == 0)
    _, plate = connected_components(coo_matrix((np.ones(one.sum()), (i[one], j[one])), shape=(h * w, h * w)), directed=False)
    step = np.where(over != 0, np.sign(over) * P.STEPS[sort][2], tone_step(d, sort, grid, soft))[~one]
    force = np.where(over != 0, 4.0, 1.0)[~one]
    i, j, n = plate[i[~one]], plate[j[~one]], plate.max() + 1
    k = np.arange(n)
    m = coo_matrix((np.concatenate([force, force, -force, -force, np.full(n, 1e-3)]), (np.concatenate([i, j, i, j, k]), np.concatenate([i, j, j, i, k]))), shape=(n, n))
    v = np.bincount(i, force * step, n) - np.bincount(j, force * step, n)
    return np.asarray(spsolve(m.tocsc(), v))[plate].reshape(h, w).astype(np.float32)


def half(maps):
    """Two by two texels become one. Metal numbers and light are never mixed."""
    color, normal, spec = (m.reshape(m.shape[0] // 2, 2, m.shape[1] // 2, 2, 4) for m in maps)
    small = [np.rint(m.astype(np.float32).mean((1, 3))) for m in (color, normal, spec)]
    small[2][..., 1:] = spec[:, 0, :, 0, 1:]
    return [m.astype(np.uint8) for m in small]


# ---------------------------------------------------------------- sheets
def sheet_look(t: F.Tex, frame: np.ndarray) -> Look:
    """A picture of a 3D model: each material in it by its color and the name of the thing."""
    solid = frame[..., 3] > CLEAR
    _, params, _ = eng.resolve_params(t.spec, t.ns, t.path + ".png", "item", t.rgba)
    part, mats = solid.astype(int), {1: Mat()}
    if solid.any():
        part, mats = stuff(t, frame, solid, params)
    opaque = not (frame[..., 3] < F.OPAQUE_ALPHA).any()
    glow = F.glow_of(t, frame, params)
    if LIT.search(t.id):
        glow = np.where(solid, lit_up(frame), 0)
    if is_tinted(t):  # metal that the game colors
        mats = {i: replace(m, f0=255) if m.kind == "metal" else m for i, m in mats.items()}
    return Look(mats=mats, part=part, wrap=opaque and F.repeats(frame), parallax=opaque, glow=glow, square=True)


def stuff(t: F.Tex, frame: np.ndarray, solid: np.ndarray, params: dict):
    """(number of the material of each pixel, {number: Mat}): colors of one hue are one material."""
    label, mean = smooth_gear._merge_colors(frame[..., :3], solid, 12.0)
    part = smooth_gear._materials(mean)[label]
    size = np.bincount(part.ravel())
    size[0] = 0
    few = np.isin(part, np.nonzero(size < 0.02 * solid.sum())[0]) & solid
    if few.any() and (solid & ~few).any():  # single pixels go with what surrounds them
        near = ndimage.distance_transform_edt(~(solid & ~few), return_distances=False, return_indices=True)
        part = np.where(few, part[tuple(near)], part)
    ids = [int(i) for i in np.unique(part[solid])]
    roles = {i: "body" for i in ids}
    made = double_grid.materials(core.up(part, 2), roles, core.up(frame, 2), params, t.name + ".png", t.path + ".png")
    mats = {}
    for i, (kind, f0) in made.items():
        kind = {"cord": "cloth", "food": "flesh"}.get(kind, kind)
        if kind == "metal" and f0 != 231 and CARD.search(t.id):
            kind = "plain"
        if kind == "crystal" and ALLOY.match(t.id):
            kind, f0 = "metal", 230
        if kind == "metal" and "netherite" in t.name:
            f0 = 255
        mats[i] = Mat(kind, f0=f0 if kind == "metal" else None)
    return part, mats
