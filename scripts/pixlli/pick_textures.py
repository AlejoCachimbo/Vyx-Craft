#!/usr/bin/env python3
"""Choose which textures of the master pack are worth shipping, and write them to keep.txt.

Kept: textures of blocks that a block model or renderer really uses, worn armor, and the textures of items you
hold, wear or fire (tools, weapons, armor, trinkets, wands, spellbooks).
Left out, so they use the mod's own texture: ingredients, food, spawn eggs, buckets, discs, cards, fluids,
color palettes, the SKIP_MODS below, and files no model uses.

Needs a list of every item with its properties. On a test server, dump it with testkit's zz_dump_items.js.

Usage: uv run --with pillow --with numpy --with scipy python scripts/pixlli/pick_textures.py <master.zip> <items.json> <mods dir> <vanilla client jar>
"""
from __future__ import annotations

import io
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]

# Food add-ons, books, libraries and small helpers: their original textures are fine.
SKIP_MODS = set("""
goetydelight twilightdelight arsdelight vampiresdelight eternal_starlight_delight aethersdelight
undergardendelight farmers_spell kubejs ftbquests ftblibrary patchouli modonomicon guideme fieldguide eccentrictome
moonlight sophisticatedcore dummmmmmy amendments bountiful aeroclaims irons_lib aces_spell_utils structurize
easy_mob_farm hostilenetworks create_dragons_plus deployer
""".split())
# Color sets, fluids, and a few sheets so large that they alone would double the size of the texture atlas.
# Hexerei's connected planks and windows are skipped together with the plain ones, so walls still match.
SKIP_BLOCKS = re.compile(
    r"^(hexerei:block/.*(_connected|infused_fabric|stone_window|(willow|witch_hazel|mahogany)_planks$)"
    r"|hexerei:block/polished_|mekmm:block/large_machine/|copycats:block/copycat_slope|railways:block/palettes/|createdieselgenerators:block/cement/|oritech:block/models/colored/"
    r"|(?!minecraft:)[^:]+:block/(.*/)?(fluids?/|[^/]*(_still|_flow|_flowing|_fluid)$))")
SKIP_ITEMS = re.compile(
    r"(_head$|binoculars_scope|spawn_egg|bucket|music_disc|_disc$|smithing_template|upgrade_template|_template$|_pattern$|schematic|banner|boat$|raft$"
    r"|minecart|_sign$|_bed$|_door$|capture_card|_map$|scroll|_cell(_|$)|storage_component|housing|_card$|_tier_installer|_bowl$|stew|soup|potion"
    r"|_book_\d|_note$|page|blueprint|_mold$|_module$|filter)")
# Drawn in parts, in several colors or frame by frame, so no single item points at them
KEEP_ALWAYS = re.compile(
    r"^(vyx:item/|silentgear:item/\w+/(?!broken/)|ars_nouveau:item/((heavy|medium|light)_armor/|spellbook)|\w+:item/(.*/)?\w*compass(_\d+)?$"
    r"|create:block/(belt|seat)/|\w+:block/(ctm|connected)/)")
EXTRA_ITEMS = re.compile(r"^\w+:\w*compass$|^minecraft:(\w*arrow|ender_pearl|ender_eye|wind_charge|firework_rocket|totem_of_undying|snowball|experience_bottle|compass\w*|clock\w*)$")


def walk_jars(mods: Path, vanilla: Path):
    def nested(z: zipfile.ZipFile):
        yield z
        for n in z.namelist():
            if n.endswith(".jar"):
                yield from nested(zipfile.ZipFile(io.BytesIO(z.read(n))))
    for p in [vanilla, *sorted(mods.glob("*.jar"))]:
        with zipfile.ZipFile(p) as z:
            yield from nested(z)


def full(ref: str, ns: str = "minecraft") -> str:
    return ref if ":" in ref else f"{ns}:{ref}"


def main() -> None:
    master, items_json, mods, vanilla = map(Path, sys.argv[1:5])
    with zipfile.ZipFile(master) as z:
        names = z.namelist()
    tex = {}  # "ns:block/foo" -> [files]
    for n in names:
        m = re.match(r"assets/([^/]+)/textures/(.+?)(_[ns])?\.png(\.mcmeta)?$", n)
        if m:
            tex.setdefault(f"{m[1]}:{m[2]}", []).append(n)
    models: dict[str, dict] = {}
    in_code: dict[str, set[str]] = defaultdict(set)
    want = {t.rsplit("/", 1)[-1]: t for t in tex}
    word = re.compile(rb"[a-z0-9_]{3,60}")
    basenames = {k.encode() for k in want}
    for jar in walk_jars(mods, vanilla):
        code: set[bytes] = set()
        spaces = set()
        for n in jar.namelist():
            m = re.match(r"assets/([^/]+)/(models|blockstates)/(.+)\.json$", n)
            if m:
                spaces.add(m[1])
                try:
                    models[f"{m[1]}:{'' if m[2] == 'models' else 'STATE/'}{m[3]}"] = json.loads(jar.read(n).decode("utf-8-sig"), strict=False)
                except Exception:  # broken files in mods are ignored by the game too
                    pass
            elif n.endswith(".class"):
                code.update(w for w in word.findall(jar.read(n)) if w in basenames)
        for ns in spaces:
            in_code[ns].update(w.decode() for w in code)
    for p in (REPO / "kubejs/assets").rglob("models/**/*.json"):
        rel = p.relative_to(REPO / "kubejs/assets").as_posix().split("/", 2)
        models[f"{rel[0]}:{rel[2][:-5]}"] = json.loads(p.read_text())

    def strings(o):
        if isinstance(o, str):
            yield o
        elif isinstance(o, dict):
            for v in o.values():
                yield from strings(v)
        elif isinstance(o, list):
            for v in o:
                yield from strings(v)

    memo: dict[str, set[str]] = {}

    def textures_of(model: str) -> set[str]:
        """Every texture a model uses, with its parents, overrides and nested models."""
        if model in memo:
            return memo[model]
        memo[model] = out = set()
        for s in strings(models.get(model, {})):
            s = full(s)
            if s in tex:
                out.add(s)
            elif s in models and s != model:
                out |= textures_of(s)
        return out

    used_blocks: set[str] = set()
    for name in models:
        if not re.match(r"[^:]+:item/", name):
            used_blocks |= textures_of(name)

    gear: set[str] = set()
    by_ns: dict[str, list[str]] = defaultdict(list)
    for t in tex:
        if t.split(":", 1)[1].startswith("item/"):
            by_ns[t.split(":", 1)[0]].append(t)
    items = 0
    for line in json.loads(items_json.read_text())["items"]:
        iid, stack, dmg, food, tool, attr, anim, kind, tags = line.split("|")
        ns, path = iid.split(":", 1)
        usable = int(dmg) > 0 or tool == "1" or attr == "1" or "curios:" in tags or "accessories:" in tags \
            or (food == "0" and (stack == "1" or anim.upper() not in ("NONE", "EAT", "DRINK")))
        if EXTRA_ITEMS.match(iid) or (kind == "item" and usable and not SKIP_ITEMS.search(path)):
            items += 1
            gear |= {t for t in textures_of(f"{ns}:item/{path}") if not t.split(":")[1].startswith("block/")}
            # frames and parts drawn by code: bow_pulling_0, foo_overlay, foo_handheld
            gear |= {t for t in by_ns[ns] if t.rsplit("/", 1)[-1] == path or t.rsplit("/", 1)[-1].startswith(path + "_")}

    def variant_of_used(t: str) -> bool:
        """foo_connected, foo_side_in and foo_2 are picked by code when foo is used."""
        if "/shaders/" in t:
            return False
        stem = t
        for _ in range(2):
            stem = stem.rpartition("_")[0]
            if "/" not in stem:
                return False
            if stem in used_blocks or f"{stem}_side" in used_blocks or f"{stem}_top" in used_blocks:
                return True
        return False

    keep, dropped = set(), Counter()
    for t in tex:
        ns, path = t.split(":", 1)
        if ns in SKIP_MODS:
            dropped["skipped mod"] += 1
        elif path.startswith("item/"):
            if t in gear or KEEP_ALWAYS.match(t):
                keep.add(t)
            else:
                dropped["not gear"] += 1
        elif path.startswith("block/"):
            if SKIP_BLOCKS.search(t):
                dropped["palette or fluid"] += 1
            elif t in used_blocks or path.rsplit("/", 1)[-1] in in_code[ns] or KEEP_ALWAYS.match(t) or variant_of_used(t):
                keep.add(t)
            else:
                dropped["unused block texture"] += 1
        else:
            keep.add(t)  # worn armor and machine models
    (HERE / "keep.txt").write_text("\n".join(sorted(keep)) + "\n")
    print(f"{items} usable items; keeping {len(keep)} of {len(tex)} textures; left out: {dict(dropped)}")
    for kind in ("block/", "item/"):
        have, kept = Counter(), Counter()
        for t in tex:
            if t.split(":")[1].startswith(kind):
                have[t.split(":")[0]] += 1
                kept[t.split(":")[0]] += t in keep
        print(kind, ", ".join(f"{n} {kept[n]}/{c}" for n, c in have.most_common(45)))


if __name__ == "__main__":
    main()
