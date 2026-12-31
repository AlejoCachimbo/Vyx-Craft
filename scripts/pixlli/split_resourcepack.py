#!/usr/bin/env python3
"""Split the combined Pixlli pack into four packs players can switch on and off on their own.

    Essentials Blocks          the base game and every mod with its own quest page
    Essentials Tools & Items   the same mods: tools, weapons, armor, wands, trinkets
    Add-ons Blocks             add-on and extra creature mods
    Add-ons Tools & Items      the same mods, plus the extra weapon and trinket collections

Only the textures listed in keep.txt are packed (see pick_textures.py); everything else uses the mod's own texture.
Oversized textures are packed smaller (see SHRINK and smaller()): all blocks and items share one big texture sheet,
and the sheet doubles in size (and in video memory) at 134 and again at 268 megapixels.
Textures in hires.txt (tools, weapons, moving block parts, see refresh_gear_and_parts.py) always keep their full size.
A texture and its _n, _s and .mcmeta files always land in the same pack. A mod that is not listed in
ESSENTIALS or ADDONS stops the build, so a new mod has to be sorted on purpose.

Usage: uv run --with pillow --with numpy --with scipy python scripts/pixlli/split_resourcepack.py <combined.zip> <out dir> <mods dir>
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.pixlli.build_resourcepack import make_pack_icon  # noqa: E402

ESSENTIALS = set("""
minecraft vyx
create simulated aeronautics createbigcannons
mekanism mekanismgenerators mekanismtools immersiveengineering oritech enderio pneumaticcraft powah
ae2 computercraft draconicevolution
stellaris ad_astra astralsorcery
ars_nouveau irons_spellbooks occultism goety hexerei hexalia malum neovitae thaumaturge forbidden_arcanus
evilcraft vampirism werewolves tombstone
eternal_starlight twilightforest divinerpg aether undergarden deeperdarker enderscape
cataclysm iceandfire legendary_monsters block_factorys_bosses bosses_of_mass_destruction mowziesmobs
born_in_chaos_v1 mutantmonsters aquamirae
silentgear relics artifacts apotheosis apothic_enchanting
minecolonies domum_ornamentum farmersdelight sophisticatedstorage sophisticatedbackpacks
waystones lootr quark
""".split())

ADDONS = set("""
railways copycats extra_gauges
createaddition createdieselgenerators createpropulsion create_submarine create_radar create_thaumaturgy
create_sa create_connected create_wizardry create_high_seas create_vampirism create_enchantment_industry
createrailwaysnavigator create_factory_logistics createadditionallogistics
create_central_kitchen create_abyss create_integrated_farming
createoreexcavation create_avionics create_mobile_packages
cbc_at tracks
trackwork offroad aeroworks sliceanddice
foundation bmaddon pandora
mekmm mekanism_extras mekanism_lasers mekanismaaa
moremekanismprocessing moremekasuitmodules appmek ad_astra_giselle_addon
extendedae megacells appliedas appliedpneumatics ae2wtlib arseng pipez eio_pressure_conduits
eio_source_conduits immersive_machinery immersive_aircraft man_of_many_planes
goety_cataclysm goetyiron darkermagic sanguine_networks ars_creo
cataclysm_spellbooks l2magic
deep_aether graveyard species naturalist wildernature friendsandfoes illagerinvasion crittersandcompanions
endermanoverhaul creeperoverhaul mobs_of_mythology darkdoppelganger
spartan_weaponry_unofficial l2weaponry l2complements l2hostility simplyswords simplycataclysm simplybows
better_crossbows bettertridents musketmod jewelry immersive_armors reliquified_irons_spells_and_spellbooks
reliquified_ars_nouveau endrem
explorerscompass naturescompass goetydelight
twilightdelight arsdelight aethersdelight undergardendelight eternal_starlight_delight
vampiresdelight farmers_spell structurize aeroclaims bellsandwhistles cccbridge
create_aquatic_ambitions create_dragons_plus create_hypertube create_jetpack
create_mechanical_extruder create_pattern_schematics create_power_loader
create_simulated_additions create_tweaked_controllers createcasing createdeco
creategoggles deployer dndecor eccentrictome escalated interiors mechanicals
mekanism_turrets mekanismadditions mowzies_cataclysm reliquified_artifacts
simulatedcoasters tmted trading_floor aces_spell_utils
""".split())

# (file name, title, one line shown in the resource pack screen, ribbon color)
PACKS = {
    ("essentials", "blocks"): ("Vyx-Craft-Pixlli-1-Essentials-Blocks.zip", "Essentials: Blocks",
                               "Base game and main mods, blocks and machines", (68, 224, 245)),
    ("essentials", "tools"): ("Vyx-Craft-Pixlli-2-Essentials-Tools-Items.zip", "Essentials: Tools & Items",
                              "Base game and main mods, tools, weapons and armor", (255, 214, 102)),
    ("addons", "blocks"): ("Vyx-Craft-Pixlli-3-Addons-Blocks.zip", "Add-ons: Blocks",
                           "Add-on mods, blocks and machines", (170, 120, 245)),
    ("addons", "tools"): ("Vyx-Craft-Pixlli-4-Addons-Tools-Items.zip", "Add-ons: Tools & Items",
                          "Extra weapon collections, trinkets and add-on gear", (240, 120, 150)),
}
# Mod textures far bigger than anything around them. We pack a smaller copy: (path, longest side allowed)
SHRINK = [
    (re.compile(r"assets/mobs_of_mythology/textures/item/\w+_head\.png"), 128),
    (re.compile(r"assets/mekmm/textures/block/large_machine/\w+/screen_\w+\.png"), 128),
    (re.compile(r"assets/mekmm/textures/block/large_machine/\w+/(?!screen_)\w+\.png"), 256),
    (re.compile(r"assets/oritech/textures/block/models/colored/\w+\.png"), 128),
    (re.compile(r"assets/goetydelight/textures/block/boat_stuffed_roasted_warden_block\d?\.png"), 128),
    (re.compile(r"assets/copycats/textures/block/(copycat_slope|copycat_slope_layer|identifiable_texture)\.png"), 64),
    (re.compile(r"assets/create_vampirism/textures/item/logo\.png"), 64),
    (re.compile(r"assets/better_crossbows/textures/item/golden_crossbow_\w+_esp\.png"), 120),
    (re.compile(r"assets/astralsorcery/textures/item/lumen_crystal(_prismatic)?\.png"), 120),
]
HIRES = set((Path(__file__).parent / "hires.txt").read_text().split())
MODEL_ITEMS = re.compile(r"textures/models?/(armor|curios|devhats|shaders)/")


def texture_id(name: str) -> str | None:
    m = re.match(r"assets/([^/]+)/textures/(.+?)(_[ns])?\.png(\.mcmeta)?$", name)
    return m and f"{m[1]}:{m[2]}"


def sort_entry(name: str) -> tuple[str, str]:
    m = re.match(r"assets/([^/]+)/textures/(?:([^/]+)/)?[^/]+", name)
    if not m:
        raise SystemExit(f"Unexpected file in the combined pack: {name}")
    ns, folder = m.groups()
    if (ns in ESSENTIALS) == (ns in ADDONS):
        raise SystemExit(f"Sort the mod '{ns}' into ESSENTIALS or ADDONS")
    items = folder == "item" or MODEL_ITEMS.search(name)
    return ("essentials" if ns in ESSENTIALS else "addons"), ("tools" if items else "blocks")


def halve(data: bytes, limit: int, smooth: bool = True) -> bytes:
    """Halve a texture until no side is longer than limit (or it cannot be halved evenly)."""
    img = Image.open(io.BytesIO(data))
    w, h = img.size
    f = 1
    while max(w, h) / f > limit and w % (f * 2) == 0 and h % (f * 2) == 0:
        f *= 2
    if f == 1:
        return data
    img = img.convert("RGBA")
    if smooth:
        hard = not any(img.getchannel("A").histogram()[1:255])
        small = img.convert("RGBa").reduce(f).convert("RGBA")  # premultiplied, so clear pixels do not bleed in
        if hard:
            small.putalpha(small.getchannel("A").point(lambda a: 255 if a >= 128 else 0))
    else:
        small = img.resize((w // f, h // f), Image.NEAREST)
    buf = io.BytesIO()
    small.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def smaller(name: str, data: bytes, animated: bool) -> bytes:
    """Model sheets that were already big come out of the Pixlli step far too big; items never need more than 64."""
    m = re.match(r"assets/([^/]+)/textures/(?:([^/]+)/)?", name)
    if re.match(r"assets/irons_spellbooks/textures/models/armor/", name):  # this mod puts its armor in the sheet too
        return halve(data, 192, smooth=not re.search(r"_[ns]\.png$", name))
    if animated or MODEL_ITEMS.search(name) or texture_id(name) in HIRES:
        return data
    limit = 64 if m[2] == "item" and "/item/model" not in name else 256 if m[2] in ("block", "part") else 512
    if m[1] == "pneumaticcraft" and m[2] == "pnc_model":
        limit = 256
    if m[1] == "neovitae" and m[2] == "models":
        limit = 256
    if name.startswith(("assets/born_in_chaos_v1/textures/block/", "assets/oritech/textures/block/models/")):
        limit = 128
    if m[1] == "minecraft" and m[2] in ("block", "item"):
        limit = 64
    # Normal and material maps are data, not pictures: take single pixels instead of mixing them.
    return halve(data, limit, smooth=not re.search(r"_[ns]\.png$", name))


def shrunk_originals(mods: Path) -> dict[str, bytes]:
    found = {}
    for jar in sorted(mods.glob("*.jar")):
        with zipfile.ZipFile(jar) as z:
            names = set(z.namelist())
            for n in names:
                for rule, limit in SHRINK:
                    if rule.fullmatch(n) and n + ".mcmeta" not in names:
                        data = z.read(n)
                        small = halve(data, limit)
                        if small != data:
                            found[n] = small
    for rule, _ in SHRINK:
        if not any(rule.fullmatch(n) for n in found):
            raise SystemExit(f"No mod texture matches {rule.pattern} anymore")
    return found


def icon(color: tuple[int, int, int], blocks: bool) -> bytes:
    """The Vyx-Craft emblem with a colored frame and a block or a sword in the corner."""
    img = Image.open(io.BytesIO(make_pack_icon())).convert("RGBA")
    px = img.load()
    for i in range(4):
        for k in range(128):
            for x, y in ((k, i), (k, 127 - i), (i, k), (127 - i, k)):
                px[x, y] = (*color, 255)
    art = (["########", "#++++++#", "#+....+#", "#+....+#", "#+....+#", "#+....+#", "#++++++#", "########"] if blocks
           else ["......##", ".....#+#", "....#+#.", "#..#+#..", "##+#+...", ".###....", "#+###...", "##..#..."])
    for y in range(40):
        for x in range(40):
            c = art[(y // 4) - 1][(x // 4) - 1] if 4 <= x < 36 and 4 <= y < 36 else "."
            px[80 + x, 80 + y] = {"#": (*color, 255), "+": (245, 245, 250, 255)}.get(c, (16, 14, 24, 255))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def write_pack(job: tuple[str, str, tuple[str, str], list[str], dict[str, bytes]]) -> dict:
    src, out_dir, key, names, extra = job
    file, title, line, color = PACKS[key]
    out = Path(out_dir) / file
    tmp = out.with_suffix(".tmp")
    meta = {"pack": {"pack_format": 34, "supported_formats": {"min_inclusive": 16, "max_inclusive": 999},
                     "description": f"\u00a7b\u00a7lVyx-Craft \u00a7f{title}\n\u00a77{line}"}}
    stamp = (2026, 1, 1, 0, 0, 0)  # fixed, so the same textures always give the same file
    atlas = 0
    with zipfile.ZipFile(src) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zo:
        def put(name: str, data: bytes) -> None:
            info = zipfile.ZipInfo(name, stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            zo.writestr(info, data)
        put("pack.mcmeta", (json.dumps(meta, indent=2) + "\n").encode())
        put("pack.png", icon(color, key[1] == "blocks"))
        have = set(names)
        for name in names:
            data = zi.read(name)
            if name.endswith(".png"):
                main_png = re.sub(r"_[ns]\.png$", ".png", name)
                data = smaller(name, data, main_png + ".mcmeta" in have)
            put(name, data)
            if re.search(r"/textures/(block|item|part|blocks)/.*(?<!_[ns])\.png$", name):
                w, h = Image.open(io.BytesIO(data)).size
                atlas += w * (w if name + ".mcmeta" in have and h > w else h)
        for name, data in sorted(extra.items()):
            if name not in have:
                put(name, data)
    with zipfile.ZipFile(tmp) as zf:
        if zf.testzip() is not None:
            raise SystemExit(f"Damaged zip: {file}")
        for name in names:
            base = re.sub(r"(_[ns])?\.png(\.mcmeta)?$", "", name)
            if f"{base}.png" not in have:
                raise SystemExit(f"{file}: {name} has no main texture next to it")
    tmp.replace(out)
    return {"file": file, "title": title, "files": len(names), "extra": len(extra), "bytes": out.stat().st_size, "atlas_mpx": round(atlas / 1e6, 1),
            "sha512": hashlib.sha512(out.read_bytes()).hexdigest()}


def main() -> None:
    src, out_dir, mods = sys.argv[1:4]
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    groups: dict[tuple[str, str], list[str]] = {k: [] for k in PACKS}
    with zipfile.ZipFile(src) as z:
        keep = set((Path(__file__).parent / "keep.txt").read_text().split())
        names = sorted(n for n in z.namelist() if texture_id(n) in keep)
    for n in names:
        groups[sort_entry(n)].append(n)
    extra: dict[tuple[str, str], dict[str, bytes]] = {k: {} for k in PACKS}
    for n, data in shrunk_originals(Path(mods)).items():
        extra[sort_entry(n)][n] = data
    with ProcessPoolExecutor(4) as ex:
        results = list(ex.map(write_pack, [(src, out_dir, k, v, extra[k]) for k, v in groups.items()]))
    # ModernFix cannot index bigger zips, and the game then searches every file again for every mod.
    if max(r["files"] for r in results) > 65000:
        raise SystemExit("A pack has more than 65,000 files; the game would load it many times slower")
    assert sum(r["files"] for r in results) == len(names)
    for r in results:
        print(f"{r['file']:48} {r['files']:7,} files + {r['extra']:3} smaller originals {r['bytes'] / 2**20:6.1f} MiB  {r['atlas_mpx']:6.1f} Mpx of the atlas\n  {r['sha512']}")


if __name__ == "__main__":
    main()
