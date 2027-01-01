#!/usr/bin/env python3
"""Lists every texture the packs cover, which family draws it and how large it gets. Writes ~/.cache/vyxpack/{textures.pkl,plan.json}.

Covered: all block, item and part textures of the game, every mod and our own scripts, plus what is drawn by code for blocks
and worn gear (chests, beds, signs, machine models, armor). Not covered: mobs, menus, particles, paintings and sounds.

Usage: uv run -q --with pillow --with numpy --with scipy python -m scripts.vyxpack.plan
"""
from __future__ import annotations

import io
import json
import pickle
import re
import struct
import sys
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

from scripts.pixlli import pixlli_engine as eng
from scripts.pixlli import refresh_gear_and_parts as old

CACHE = Path.home() / ".cache/vyxpack"
TEXTURES, PLAN = CACHE / "textures.pkl", CACHE / "plan.json"
ENTITIES = Path.home() / ".cache/vyx-pixlli/block_entities.json"
ATLAS = re.compile(r"^(blocks?|items?|part|fluid|module|pnc_model)/")
MODELS = re.compile(r"^(model|models|render|special|tile|ctm)/")
BY_CODE = re.compile(r"^entity/(.*/)?(\w*chest\w*|\w*bed|beds?|signs?|hanging_signs?|shulker\w*|decorated_pot|conduit|bell\w*|enchanting_table\w*|lectern\w*|\w*altar\w*"
                     r"|\w*pedestal\w*|\w*banner_base|shield\w*|trident\w*|elytra|armor|equipment|campfire|minecart|cushions?)(/|\.|_|$)")
WORN = re.compile(r"(^|/)(armou?r|armors)(/|_)|_layer_[12]($|_)|^entity/(horse/armor|elytra)")
MOBS = re.compile(r"armou?r_?stand|(^|/)(mobs?|boss(es)?)/")
# exact colors are keys for the game (armor trims, color palettes), or the file is not a picture of anything
NEVER = re.compile(r"(^|[:/])(trims?|color_palettes|colormap)/|^(?!immersiveengineering)[^:]+:(.*/)?shaders?/|:(textures/)?palettes?/|^(?!create|railways)[^:]+:(block|item)/palettes?/|^minecraft:block/(missingno|debug\d?)$|^thaumaturge:item/cluster_tin$|(^|/)empty$")
MAX_SIDE = 256  # longest side of a sheet that holds several faces
# the game's own work stations and redstone parts, whatever material the old rules saw in them
STATION = re.compile(r"^minecraft:block/((crafting|cartography|smithing|fletching|enchanting)_table|loom|barrel|bookshelf|chiseled_bookshelf|beehive|bee_nest|jukebox|lectern|note_block|tnt"
                     r"|furnace|blast_furnace|smoker|dispenser|dropper|observer|crafter|lodestone|target|stonecutter|grindstone|repeater|comparator|(\w+_)?rail|trial_spawner|spawner|vault"
                     r"|composter|cauldron|hopper|(chipped_|damaged_)?anvil|brewing_stand|piston|daylight_detector|respawn_anchor|beacon|lever|redstone_(lamp|torch)|(soul_)?campfire"
                     r"|(chain_|repeating_)?command_block|structure_block|jigsaw|conduit|end_portal_frame|sculk_sensor_base)(_|$)")
PLANT = re.compile(r"(?<![a-z])(flower|lupine|shrub|sapling|bush|grass|fern|vines?|lily|rose|tulip|orchid|daisy|crop|stage_?\d+|sprouts?|roots?|leaves|petals?|moss|reeds?|kelp|coral|lotus|ivy"
                   r"|blossom|bloom|berry|berries|mushroom|fungus|plant|cactus|snowbelle|hibiscus|thistle|clover|dandelion|aster|violet|iris|weed|seagrass|lichen|herb|stalk|stem)s?(?![a-z])")
VARIANT = re.compile(r"(?<![a-z])(light_gray|light_blue|white|gray|black|brown|red|orange|yellow|lime|green|cyan|blue|purple|magenta|pink|maroon|ochre|navy|teal|olive_green|pine_green|sea_green|royal_blue"
                     r"|turquoise|vermilion|chartreuse|exposed|weathered|oxidized|waxed|dark_oak|pale_oak|oak|spruce|birch|jungle|acacia|mangrove|cherry|bamboo|crimson|warped"
                     r"|granite|diorite|andesite|tuff|calcite|dripstone|deepslate|limestone|scoria|scorchia|asurine|crimsite|ochrum|veridium)(?![a-z])_?")
# one sheet with many 16 x 16 faces that join up in the world, so each face needs the size of a normal block
JOINED = re.compile(r"connected|/ctm/|_ctm?$")
# sheets that come in dozens of colors get half the size, or everything together would not fit in the game's texture sheet
HALF = re.compile(r"^(railways|hexerei):.*connected$|^(goety|oritech|born_in_chaos_v1):block/")
FAMILIES = ("terrain", "built", "plants", "machines", "items", "models")
# more things that code draws: block entities, what players wear, vehicles and arrows
DRAWN = re.compile("|".join(r"""
^lootr:(old_)?(chest|shulker)\w*$ ^lootr:entity/loot_pot :entity/banner/ ^wildernature:banner/
^thaumaturge:entity/(arcanebore|banner_\w+|crossbow\w*|decontable|dioptra_side|golembuilder|jarbrine|label|obelisk_\w+|research_inkwell|restable2?|tablequill|thaumaturge_cape)$
^iceandfire:entity/(pixie/house|skulls)/ ^goety:entity/statue/ ^irons_(spellbooks|lib):entity/statue/ ^createoreexcavation:entity/drill/ ^species:fossil_stand/
^simplyswords:entity/battlestandard/ ^forbidden_arcanus:entity/(quantum_injector_layer|forbiddenomicon)$ ^apothic_enchanting:entity/\w+_book$
^evilcraft:(entity/enchanted_book$|broom_part/) ^sophisticatedbackpacks:entity/tank_glass$ ^computercraft:entity/pocket_computer
^create:entity/(blueprint_\w+|coupling|super_glue/\w+|\w+_hat)$ ^block_factorys_bosses:entities/(cage|crate|skellycage\w*|underworldcage)$ ^malum:vfx/totem_poles/
^minecraft:entity/(armorstand|end_crystal)/ ^twilightforest:entity/casket/ ^naturalist:entity/tortoise_egg/
^artifacts:entity/wearable/ ^curios:entity/(amulet|crown|knuckles)$ ^relics:parts/ ^(?!.*:gui/).*elytra\w*$ ^create_sa:entities/\w*jetpack/ ^railways:entity/(caps|steamcart)
^vampirism:entity/(hunter_cloak|vampire_baron_cloak|wings)$ ^goety:entity/(grand_robe_armor|haunted_armor) ^placebo:wings/ ^(malum|forbidden_arcanus):cosmetic/
^eternal_starlight:accessory/ ^cataclysm:curiositem/ ^farmers_spell:entity/hat\d ^enderscape:entity/cape$ ^create_sa:capes/ ^species:entity/capes/ ^subtle_effects:entity/party_hat/
^twilightforest:entity/(knightmetal_shield|block_and_chain|charm_of_life_necklace)$ ^neovitae:entity/blood_shield_overlay$ ^minecraft:entity/llama/decor/ ^(?!.*:gui/).*_saddle$
:entity/(miscellaneous/)?boat/ ^immersive_(aircraft|machinery):entity/ ^man_of_many_planes:entity/ ^stellaris:vehicle/ ^ad_astra:entity/(lander|rocket|rover)/
^create_sa:entities/brass_(rover|drone)/ ^tombstone:entity/flying_carpet ^hexerei:entity/(\w*broom\w*|\w+_brush)$
^(minecraft|spartan_weaponry_unofficial):entity/projectiles/\w*(arrow|bolt) ^(silentgear|eternal_starlight):entity/\w*arrow$
""".split()))
TERRAIN = set("stone deepslate cobble obsidian netherrack endstone soil_dirt sand_gravel grass_top snow ice_packed ore_gem ore_metal crystal_gem emissive_crystal bone_fossil magic_stone_glow".split())
BUILT = set("brick terracotta wood_planks wood_log wood_stripped glass stained_glass fabric_wool leather_hide metal_iron metal_gold metal_copper metal_brass metal_silver metal_chrome metal_dark metal_rusted".split())
PLANTS = set("foliage_leaves plant_cutout mushroom_organic sculk_organic slime_gel emissive_fire fluid_lava fluid_water".split())


def read_cached() -> tuple[dict[str, tuple[bytes, bytes | None, str]], dict[str, float]]:
    """read_all and how many pixels of each texture cover 1/16 block, but the jars are only opened again when one of them changed."""
    root = Path(__file__).resolve().parents[2] / "kubejs/assets"
    stamp = sorted((p.name, p.stat().st_mtime_ns, p.stat().st_size) for p in [Path(eng.VANILLA_JAR), *Path(eng.MODS_DIR).glob("*.jar"), *root.rglob("*.png*")])
    store = CACHE / "raw.pkl"
    if store.exists():
        was, *found = pickle.loads(store.read_bytes())
        if was == stamp and len(found) == 2:
            return tuple(found)
    out, density = read_all(), dict(old.densities(old.Assets(Path(eng.MODS_DIR))))
    store.write_bytes(pickle.dumps((stamp, out, density)))
    return out, density


def read_all() -> dict[str, tuple[bytes, bytes | None, str]]:
    """id -> (png, mcmeta, jar). The game's own textures win over mods that replace them."""
    out: dict[str, tuple[bytes, bytes | None, str]] = {}

    def walk(z: zipfile.ZipFile, label: str) -> None:
        names = set(z.namelist())
        for n in sorted(names):
            if n.endswith(".jar"):
                walk(zipfile.ZipFile(io.BytesIO(z.read(n))), label)
                continue
            m = re.match(r"assets/([^/]+)/textures/(.+)\.png$", n)
            if not m or re.search(r"_[ns]$", m[2]) and f"assets/{m[1]}/textures/{m[2][:-2]}.png" in names:
                continue
            k = f"{m[1]}:{m[2]}"
            if k in out and out[k][2] == "vanilla":
                continue
            out[k] = (z.read(n), z.read(n + ".mcmeta") if n + ".mcmeta" in names else None, label)

    walk(zipfile.ZipFile(eng.VANILLA_JAR), "vanilla")
    for jar in sorted(Path(eng.MODS_DIR).glob("*.jar")):
        walk(zipfile.ZipFile(jar), jar.name)
    root = Path(__file__).resolve().parents[2] / "kubejs/assets"
    for p in sorted(root.rglob("textures/**/*.png")):
        ns, _, rel = p.relative_to(root).as_posix().partition("/")
        meta = p.with_name(p.name + ".mcmeta")
        out[f"{ns}:{rel[9:-4]}"] = (p.read_bytes(), meta.read_bytes() if meta.exists() else None, "kubejs")
    return out


def picture(data: bytes) -> np.ndarray:
    """RGBA pixels of a PNG. Only the parts with the picture are read: odd notes in some files stop Pillow, but not the game."""
    out, at = [data[:8]], 8
    while at < len(data):
        end = at + 12 + int.from_bytes(data[at:at + 4], "big")
        if data[at + 4:at + 8] in (b"IHDR", b"PLTE", b"tRNS", b"IDAT", b"IEND"):
            out.append(data[at:end])
        at = end
    return np.array(Image.open(io.BytesIO(b"".join(out))).convert("RGBA"))


def covered(t: str, block_names: set[str]) -> bool:
    path = t.split(":", 1)[1]
    if NEVER.search(t):
        return False
    if ATLAS.match(path) or MODELS.match(path) or DRAWN.search(t):
        return True
    if MOBS.search(path) or path.startswith(("gui/", "particle/", "mob_effect/", "painting/")):
        return False
    if BY_CODE.match(path) or WORN.search(path):
        return True
    return path.startswith("entity/") and any(q in block_names for q in path.split("/")[1:])


def family(t: str, spec, w: int, h: int, sheet: bool) -> str:
    ns, path = t.split(":", 1)
    if path.startswith(("item/", "items/")):
        return "items"
    if not ATLAS.match(path) or path.startswith(("module/", "pnc_model/")):
        return "models"
    if STATION.search(t):
        return "machines"
    preset = eng.resolve_params(spec, ns, path + ".png", "block", None)[0] if spec != "auto" else None
    preset = preset or "none"
    if preset in ("none", "machine_metal", "item_generic", "plant_cutout", "foliage_leaves") and PLANT.search(path) and not re.search("track|generator|addon|rack|jar|lantern|pod", path):
        return "plants"
    if sheet or path.startswith("part/"):
        return "machines"
    return "terrain" if preset in TERRAIN else "built" if preset in BUILT else "plants" if preset in PLANTS else "machines"


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    every, density = read_cached()
    blocks = {b.split("|")[0].split(":")[1] for b in json.loads(ENTITIES.read_text())["blocks"]}
    rules = old.classifiers()
    plan, keep, skipped, never = {}, {}, Counter(), []
    for t, (data, raw, jar) in sorted(every.items()):
        if not covered(t, blocks):
            top = t.split(":")[1].split("/")[0]
            skipped[top] += 1
            if re.match("blocks?$|items?$|part$", top):
                never.append(t)
            continue
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            skipped["broken picture"] += 1
            continue
        w, h = struct.unpack(">II", data[16:24])
        meta = eng._parse_meta(raw) if raw else None
        fw, fh, animated = eng._frame_layout(w, h, meta)
        ns, path = t.split(":", 1)
        atlas, item = bool(ATLAS.match(path)), path.startswith(("item/", "items/"))
        d = density.get(t, max(fw, 16) / 16) if atlas else 1.0
        d = min(d, max(fw, fh, 16) / 16)  # a small face on a tiny part is still drawn at 64
        # texels per pixel: 64 for one block face, and never more than MAX_SIDE for a sheet
        c, side = 4, max(fw, fh)
        joined = atlas and not item and JOINED.search(path) and fw == fh and 16 < fw <= 128 and fw % 16 == 0
        if joined:
            d = 1.0
        while c > 1 and (c * 16 * d > 64 * 1.01 or c * side > (512 if joined else MAX_SIDE if side > 16 else 64)):
            c //= 2
        if HALF.search(t) and (side == 128 if joined else side >= 64):
            c = max(c // 2, 1)
        elif atlas and ns != "minecraft" and not joined and (c == 2 and side == 128 and d > 1.5 or item and side >= 64):
            c = max(c // 2, 1)  # sheets that are large already
        kind = "item" if item else "block"
        try:
            spec = (rules[ns](ns, path + ".png", kind) if ns in rules else None) or "auto"
        except (KeyError, IndexError):  # the old rules never saw some files that only code uses
            spec = "auto"
        try:
            rgba = picture(data)
        except (OSError, SyntaxError, ValueError):  # a few mods ship a broken image; the game shows none either
            skipped["broken picture"] += 1
            continue
        if spec == "auto" and not item:
            spec = eng.resolve_params("auto", ns, path + ".png", kind, rgba)[0]
        sheet = atlas and not item and d < fw / 16 * 0.75 and fw > 16
        keep[t] = (data, raw)
        plan[t] = {"c": c, "family": family(t, spec, fw, fh, sheet and not joined), "spec": spec, "frame": [fw, fh], "size": [w, h], "animated": animated, "atlas": atlas, "jar": jar}
    sets: dict[str, list[str]] = {}
    for t, p in plan.items():  # all colors (woods, copper ages, stones) of one thing are drawn by one family
        if p["family"] not in ("items", "models"):
            sets.setdefault(VARIANT.sub("*", t), []).append(t)
    for name, all_of in sets.items():
        if "*" in name and len(all_of) > 2:
            votes = Counter(plan[t]["family"] for t in all_of)
            known = Counter({f: n for f, n in votes.items() if f != "machines"})  # machines is also the place for what no rule knows
            most = (known if known and not STATION.search(all_of[0]) else votes).most_common(1)[0][0]
            for t in all_of:
                plan[t]["family"] = most
    for t, p in plan.items():  # a joined sheet is drawn by the family of its plain block
        plain = plan.get(re.sub(r"_(connected|ctm?)$", "", t))
        if JOINED.search(t) and plain and p["family"] not in ("items", "models"):
            p["family"] = plain["family"]
    sets = {}
    for t, p in plan.items():  # the lit and the unlit face, and all colors of one thing, get the same size
        sets.setdefault((VARIANT.sub("*", re.sub(r"_(on|off|lit|unlit|active|inactive|powered|open|closed)$", "", t)), tuple(p["frame"])), []).append(p)
    for all_of in sets.values():
        for p in all_of:
            p["c"] = max(q["c"] for q in all_of)
    TEXTURES.write_bytes(pickle.dumps(keep))
    PLAN.write_text(json.dumps(plan, indent=0))
    area = sum(p["c"] ** 2 * p["frame"][0] * p["frame"][1] for p in plan.values() if p["atlas"]) / 1e6
    print(f"{len(plan)} textures of {len({t.split(':')[0] for t in plan})} mods; on the big texture sheet: {area:.0f} of 268 megapixels")
    print("by family:", dict(Counter(p["family"] for p in plan.values())))
    print(len(never), "block and item pictures left as they are because their colors are keys:", never[:: max(len(never) // 60, 1)])
    print("left out:", dict(skipped.most_common(30)))


if __name__ == "__main__":
    sys.exit(main())
