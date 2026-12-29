"""Pixlli PBR rules for weapons, armor, gear and relics (15 namespaces).

Run: /tmp/vyx-pbr-venv/bin/python scripts/pixlli/rules_arsenal_relics.py
"""

from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pixlli_engine as engine  # noqa: E402
from pixlli_engine import ALUMINUM, COPPER, GOLD, IRON, LEAD, PLATINUM, SILVER  # noqa: E402

NAMESPACES = ["silentgear", "simplyswords", "spartan_weaponry_unofficial", "l2weaponry", "l2hostility",
              "l2complements", "simplybows", "simplycataclysm", "better_crossbows", "bettertridents",
              "musketmod", "immersive_armors", "jewelry", "relics", "artifacts"]

# ------------------------------------------------------------------- spec helpers


def S(preset, **over):
    return {"preset": preset, **over} if over else preset


def glow(floor=100, mx=220, v=0, s=0.0, white=256, **over):
    """Energy/effect layer: every pixel above (v, s) or ``white`` emits, no bevel or grain."""
    base = dict(emit=dict(v=v, s=s, white=white, q=0, floor=floor, max=mx), bevel=0.10, crevice=0.0,
                highlight=0.0, grain_normal=0.0, grain_color=0.0, ao=0.0)
    base.update(over)
    return {"preset": "item_magic_glow", **base}


def accent(v=150, s=0.45, floor=60, mx=200, white=256, q=55):
    """Emission only on the bright, saturated pixels of an otherwise solid texture."""
    return dict(v=v, s=s, white=white, q=q, floor=floor, max=mx)


# Silent Gear layers are tinted at runtime: keep them monochrome-clean so the tint stays even.
_CLEAN = dict(grain_color=0.015, grain_normal=0.05, crevice=0.05, highlight=0.025, ao=20.0, bevel=0.40)


def clean(preset, **over):
    return {"preset": preset, **{**_CLEAN, **over}}


def blade(f0, preset="item_sword_metal", **over):
    """Metal weapon. Cool metals keep brown wood and leather pixels out of the metal mask."""
    if f0 in (IRON, SILVER, ALUMINUM, LEAD, PLATINUM):
        over.setdefault("metal_mask", "rust")
    return {"preset": preset, "f0": f0, **over}


def gem_weapon(**over):
    return S("item_sword_gem", **over)


def ingot(f0, **over):
    return {"preset": "item_ingot_metal", "f0": f0, **over}


def armor(f0, **over):
    return {"preset": "item_armor_metal", "f0": f0, **over}


# Metal band or chain around a stone: no light scattering and only mild facets on the metal.
_SET_STONE = dict(blue=0, facet=0.20, smooth=(200, 245))

_STONE_TOOL = dict(f0=0, smooth=(60, 125), grain="mineral", grain_normal=0.35)

# ------------------------------------------------------------------- silentgear

_SG_TOOL_DIRS = {"sword", "dagger", "katana", "machete", "knife", "spear", "trident"}
_SG_ARMOR_DIRS = {"helmet", "chestplate", "leggings", "boots", "elytra", "armor", "shield"}
_SG_PLACEHOLDERS = {"todo", "error", "blank", "dummy_icon_main", "temp_model_overlay", "part_marker"}


def _silentgear_layer(parts, stem):
    """Tintable modular layers: <gear>/<layer>.png and part/<layer>.png."""
    gear = parts[0]
    if gear == "part":
        gear = parts[1] if len(parts) > 2 else "part"
    base = re.sub(r"_\d$", "", stem)  # bow/crossbow pull frames

    if gear == "fragment":
        return {"metal": clean("item_ingot_metal", f0=IRON), "wood": clean("item_wood"),
                "cloth": clean("item_fabric"), "dust": clean("item_gem", facet=0.30)}[stem]
    if base == "_highlight" or stem.endswith("_highlight"):
        return clean("item_gem", facet=0.0, crevice=0.0)
    if stem == "tip_shine" or base.startswith("tip") or stem in ("coating_material", "setting"):
        if stem == "tip_iron":
            return ingot(IRON)
        return clean("item_gem", facet=0.35)
    if stem == "coating_jar":
        return "item_potion"
    if stem in ("lining_slime",):
        return clean("item_potion")
    if base.startswith(("grip", "binding", "bowstring", "fletching")) or stem in ("lining_cloth", "cord", "line"):
        return clean("item_fabric", grain_normal=0.12)
    if base in ("rod_generic_lc", "rod") or stem == "rod":
        return clean("item_tool_wood", grain_normal=0.14, grain_color=0.035)
    if base == "rod_generic_hc":
        return clean("item_tool_metal", f0=IRON, segment=None)
    if base in ("guard_generic_hc", "rod_iron", "sight", "spoon", "wide_plate"):
        return clean("item_tool_metal", f0=IRON, segment=None)
    if base == "guard_generic_lc":
        return clean("item_tool_wood", grain_normal=0.14, grain_color=0.035)
    if base.startswith("adornment"):
        return clean("item_gem", facet=0.35)
    if base.startswith("arrow") or stem in ("charged_arrow", "road_maker"):
        return clean("item_tool_metal", f0=IRON)
    if stem == "charged_firework":
        return "item_fabric"
    if base.startswith("bobber"):
        return clean("item_potion")
    if stem == "turtle":
        return "item_armor_leather"

    # main_generic_hc is the metal/gem art, _lc and splotches the wood/leather/cloth art.
    high = base == "main_generic_hc" or stem == "main"
    if gear in _SG_ARMOR_DIRS:
        return clean("item_armor_metal", f0=IRON) if high else clean("item_armor_leather", grain_normal=0.14)
    if gear in ("bracelet", "ring", "necklace"):
        return clean("item_ingot_metal", f0=IRON if high else GOLD)
    if gear in ("bow", "crossbow", "slingshot", "fishing_rod"):
        return clean("item_tool_metal", f0=IRON, segment=None) if high else \
            clean("item_tool_wood", grain_normal=0.14, grain_color=0.035)
    if high:
        preset = "item_sword_metal" if gear in _SG_TOOL_DIRS else "item_tool_metal"
        return clean(preset, f0=IRON, segment=None)
    return clean("item_tool_wood", grain_normal=0.14, grain_color=0.035)


def _silentgear(rel, stem, kind):
    if stem in _SG_PLACEHOLDERS:
        return None
    parts = rel.split("/")[1:]

    if kind == "block":
        if stem.endswith("_ore"):
            # Host rock as drawn: crimson iron is a Nether ore, azure silver an End ore.
            host = "deepslate" if stem.startswith(("deepslate", "blackstone")) else \
                "netherrack" if "crimson_iron" in stem else "endstone" if "azure_silver" in stem else None
            if "bort" in stem:
                spec = {"preset": "ore_gem"}
            else:
                f0 = SILVER if "azure_silver" in stem else IRON
                spec = {"preset": "ore_metal", "f0": f0}
            if host:
                spec["host"] = host
            return spec
        if stem.endswith("_fluffy_block") or stem == "cloth":
            return "fabric_wool"
        if stem == "crimson_iron_block" or stem == "crimson_steel_block":
            return "metal_dark"
        if stem == "tyrian_steel_block":
            return "metal_iron"
        if stem == "blaze_gold_block":
            return "metal_gold"
        if stem == "azure_silver_block":
            return "metal_silver"
        if stem == "azure_electrum_block":
            return S("metal_silver", smooth=(150, 205))
        if stem == "raw_crimson_iron_block":
            return S("metal_iron", smooth=(90, 140), grain="mineral", grain_normal=0.45, bevel=0.75, level=0.32)
        if stem == "raw_azure_silver_block":
            return S("metal_silver", smooth=(100, 160), grain="mineral", grain_normal=0.45, bevel=0.75, level=0.32)
        if stem == "bort_block":
            return "crystal_gem"
        if stem.startswith("netherwood_log") or stem == "netherwood_log_top":
            return "wood_log"
        if stem.startswith("stripped_netherwood"):
            return "wood_stripped"
        if stem.startswith("netherwood_planks") or stem.startswith(("netherwood_door", "netherwood_trapdoor")):
            return "wood_planks"
        if stem == "netherwood_leaves":
            return "foliage_leaves"
        if stem == "netherwood_charcoal_block":
            return S("stone", smooth=(55, 130), grain_color=0.14)
        if stem.startswith(("netherwood_sapling", "flax_plant", "fluffy_plant")):
            return "plant_cutout"
        if stem in ("small", "glass_pieces", "glass_small"):
            return "glass"
        if stem == "crystal":
            return "crystal_gem"
        if stem == "metal":
            return "metal_iron"
        if stem.startswith("belt"):
            return "leather_hide"
        if stem == "stone_anvil":
            return "stone"
        if stem == "stone_torch":
            return "emissive_fire"
        if stem.startswith("gear_smithing_table"):
            return "wood_planks"
        if stem == "starlight_charger" or stem.endswith("_on") or stem.startswith("crystalizer_core"):
            return "machine_tech_glow"
        if stem.startswith("alloy_forge"):
            return "brick"
        return "machine_metal"

    if len(parts) > 1:
        return _silentgear_layer(parts, stem)

    if stem == "fragment":
        return clean("item_ingot_metal", f0=IRON)
    if stem.startswith("blueprint"):
        if stem.startswith("blueprint_book") or stem in ("blueprint", "blueprint_paper", "blueprint_package"):
            return "item_fabric"
        return clean("item_fabric")
    if stem in ("template", "template_board"):
        return "item_wood"  # the art is a carved wooden board, not paper
    if stem.endswith("smithing_template"):
        return "item_fabric"
    if stem == "upgrade_base" or stem == "advanced_upgrade_base":
        return "item_wood"
    if stem == "shield_base":
        return "item_wood"
    if stem in ("netherwood_stick", "rough_rod", "netherwood_door"):
        return "item_wood"
    if stem == "stone_rod":
        return S("item_tool_metal", segment=None, **_STONE_TOOL)
    if stem == "iron_rod":
        return ingot(IRON)
    if stem.endswith("_highlight"):
        return clean("item_gem", facet=0.0, crevice=0.0)
    if stem in ("crude_alloy", "super_alloy", "sheet_metal", "alloy_ingot"):
        return clean("item_ingot_metal", f0=IRON)
    if stem == "hybrid_gem":
        return clean("item_gem", facet=0.45)

    for word, f0 in (("azure_electrum", SILVER), ("azure_silver", SILVER), ("blaze_gold", GOLD),
                     ("bronze", COPPER), ("crimson_iron", IRON), ("crimson_steel", IRON), ("tyrian_steel", IRON)):
        if word in stem:
            if stem.startswith("raw_") or stem.endswith(("_chunks", "_dust")):
                return ingot(f0, smooth=(100, 160), grain="mineral", grain_normal=0.30)
            return ingot(f0)

    if stem.startswith("blazing") or stem in ("starmetal_dust", "glowing_dust", "phantom_light",
                                              "nether_star_fragment"):
        return S("item_magic_glow", emit=accent(v=140, s=0.25, white=230))
    if stem in ("bort", "diamond_shard", "emerald_shard"):
        return "item_gem"
    if stem.endswith("_dust") or stem in ("crushed_shulker_shell", "pebble", "netherwood_charcoal"):
        return S("item_generic", smooth=(60, 130), grain="fine", grain_normal=0.40)
    if stem in ("flax_seeds", "fluffy_seeds", "golden_nether_banana", "nether_banana"):
        return "item_food"
    if "fluffy" in stem or "silk" in stem or "fiber" in stem or "string" in stem or "sinew" in stem \
            or stem in ("mixed_fabric", "flax_flowers"):
        return "item_fabric"
    if stem.startswith("leather") or stem.startswith("quiver"):
        return "item_armor_leather"
    if stem in ("guide_book", "material_book"):
        return "item_armor_leather"
    if stem in ("paint", "paint_bucket"):
        return "item_potion"
    if stem in ("crude_hammer", "crude_knife", "crude_tool_parts"):
        return "item_tool_wood"
    if stem in ("jeweler_tools", "mod_kit"):
        return "item_wood"
    if stem.endswith("repair_kit"):
        return "item_armor_leather"
    if stem.endswith("_upgrade"):
        return ingot(IRON, metal_mask="rust")
    return None


# ------------------------------------------------- simplyswords / simplycataclysm

_SS_GLOW = re.compile(
    r"^(arcanethyst_(glow_)?layer|brimstone_layer|caelestis_blade_strip|emberblade_layer|emberlash_anim_\d+|"
    r"dreadtide_anim_0[2345]|enigma_(lightning|lights)|eyeblade_eyes|hearthflame_(flame_)?layer|"
    r"hiveheart_anim_01|icewhisper_layer|ion_stormscale_effect|lichblade_(aura|edge|eyes)|"
    r"(magiblade|magiscythe|magispear)_lights|mjolnir_layer|molten_edge_layer|runefused_gem_fg|"
    r"runic_\w+_layer|runic_tablet_layer|shadowsting_layer_32x32|soulkeeper_layer|soulpyre_glow_layer|"
    r"soulrender_layer(_variant)?|soulstealer_layer|stars_edge_anim_\d+|stormbringer_layer|storms_edge_layer|"
    r"stormscale_effect|tempest_anim_01|thunderbrand_layer(_2)?|toxic_blade_layer|unique_longsword_\w+_layer_32x32|"
    r"watcher_eyes|watching_warglaive_eyes|waxweaver_anim_02|whisperwind(_corrupted)?_effect_(above|below)|"
    r"wickpiercer_anim_02(_variant)?|(empowered|contained|tampered)_remnant(_inner)?|wraithfang(_corrupted)?_blade)$")

_MYTHIC_F0 = {"copper": COPPER, "bronze": COPPER, "orichalcum": COPPER, "mythril": PLATINUM,
              "star_platinum": PLATINUM, "celestium": GOLD, "carmot": GOLD, "aquarium": PLATINUM,
              "banglum": GOLD, "metallurgium": PLATINUM, "quadrillum": LEAD, "prometheum": PLATINUM,
              "palladium": SILVER, "kyber": SILVER, "runite": PLATINUM}


def _simply(ns, rel, stem, kind):
    if kind == "block":
        if stem.endswith("_e"):
            return S("magic_stone_glow", emit=dict(v=0, s=0.0, white=256, q=0, floor=100, max=230))
        return "magic_stone_glow"

    if stem.endswith("_e"):
        return glow(floor=130, mx=240)
    if _SS_GLOW.match(stem):
        return glow(floor=80, mx=215)

    if ns == "simplycataclysm":
        if stem.startswith("ancient_metal"):
            return blade(COPPER)
        if stem.startswith("black_steel"):
            return blade(IRON, smooth=(120, 180))
        if stem.startswith("cursium"):
            return blade(IRON, smooth=(150, 200), emit=accent(v=190, s=0.6, floor=40, mx=130, q=80))
        if stem.startswith("ignitium"):
            return blade(GOLD, emit=accent(v=190, s=0.6, floor=70, mx=200, q=55))
        if stem.startswith("witherite"):
            return blade(IRON, emit=accent(v=140, s=0.55, floor=80, mx=200, q=70), grain_color=0.085)

    m = re.match(r"^(iron|gold|diamond|netherite)_", stem)
    if m:
        tier = m.group(1)
        if tier == "diamond":
            return gem_weapon()
        if tier == "gold":
            return blade(GOLD)
        if tier == "netherite":
            return blade(IRON, smooth=(115, 170), grain_color=0.085)
        return blade(IRON)

    if "mythicmetals_compat/" in rel:
        material = next((w for w in sorted(_MYTHIC_F0, key=len, reverse=True) if stem.endswith("_" + w)), None)
        return blade(_MYTHIC_F0.get(material, IRON))
    if "gobber_compat/" in rel:
        return gem_weapon(smooth=(160, 220))

    if stem.startswith("runic_") and "tablet" not in stem:
        return gem_weapon(emit=accent(v=185, s=0.20, floor=50, mx=170, white=242))
    if stem.startswith("runic_tablet"):
        return S("item_magic_glow", grain="mineral", grain_normal=0.30, emit=accent(v=170, s=0.35))
    if stem.startswith(("frostfall", "hearthflame_real", "hiveheart", "mjolnir", "soulkeeper")):
        # UV atlases for 3D models.
        if stem.startswith("frostfall"):
            return gem_weapon(segment=None, emit=accent(v=200, s=0.20, floor=40, mx=110, white=245))
        if stem == "mjolnir":
            return blade(IRON, segment=None)
        if stem == "hearthflame_real_empty":
            return blade(IRON, segment=None, smooth=(115, 170))
        if stem == "hiveheart":
            return S("item_magic_glow", emit=accent(v=200, s=0.45, floor=50, mx=150))
        return S("item_magic_glow", smooth=(110, 180), emit=accent(v=170, s=0.45, floor=70, mx=210))
    if stem.startswith("contained_remnant_outer") or stem.startswith("tampered_remnant_outer"):
        return S("item_potion", emit=accent(v=220, s=0.20, floor=40, mx=120, white=250))
    if stem == "chompolotl_sheet":
        return "item_food"
    if stem in ("gem", "runefused_gem", "runefused_gem_bg"):
        return "item_gem"
    if stem == "sword_on_a_stick":
        return blade(IRON)
    if stem.startswith(("flamewind_anim", "eyeblade_lids")):
        return "item_armor_leather"
    if stem == "dreadtide_grip" or stem.startswith("dreadtide"):
        return S("item_magic_glow", grain="organic", emit=accent(v=200, s=0.45))
    if stem in ("bramblethorn", "bramblethorn_layer", "bramblethorn_layer_old"):
        return S("item_wood", emit=accent(v=200, s=0.55, floor=40, mx=120, q=85))
    if stem == "caelestis_hilt_strip":
        return blade(GOLD, segment=None)
    if stem == "decaying_relic":
        return blade(GOLD, preset="item_tool_metal", smooth=(90, 150), grain="mineral")
    if stem in ("blue_greatsword_blade", "white_greatsword_blade"):
        return gem_weapon(emit=accent(v=210, s=0.15, floor=40, mx=120, white=248))
    if stem.startswith(("soulpyre_base", "soulpyre_accent", "watching_warglaive", "watcher_")):
        return blade(IRON, preset="item_sword_metal", grain_color=0.085)

    # Remaining legendary uniques: forged metal with glowing gems, runes and edges.
    f0 = GOLD if stem in ("blue_greatsword_hilt", "waxweaver", "wickpiercer", "magiblade_base",
                          "magispear_base") else IRON
    bright = stem.startswith(("lichblade", "brimstone", "molten", "stars_edge", "arcanethyst", "icewhisper",
                              "unique_longsword_holy", "magi", "enigma", "bloodwake", "waxweaver"))
    emit = accent(v=165 if bright else 185, s=0.45, floor=55, mx=190, q=60 if bright else 75)
    return {"preset": "item_sword_metal", "f0": f0, "emit": emit}


# ---------------------------------------------------- spartan_weaponry_unofficial

_SPARTAN_F0 = {"copper": COPPER, "bronze": COPPER, "constantan": COPPER, "golden": GOLD, "electrum": GOLD,
               "silver": SILVER, "tin": ALUMINUM, "aluminum": ALUMINUM, "lead": LEAD, "platinum": PLATINUM,
               "iron": IRON, "steel": IRON, "invar": IRON, "nickel": IRON, "netherite": IRON}


def _spartan(rel, stem):
    if "coating/" in rel:
        return clean("item_potion", grain_normal=0.04)
    if stem.startswith("empty_"):
        return None  # slot outline icons
    if "quiver" in stem:
        return "item_armor_leather"
    if stem in ("handle", "simple_handle", "pole", "simple_pole", "wooden_club"):
        return "item_tool_wood"
    if stem == "studded_club":
        return S("item_tool_wood", f0=IRON, metal_mask="neutral")
    if stem in ("cestus", "studded_cestus"):
        if stem == "studded_cestus":
            return S("item_armor_leather", f0=IRON, metal_mask="neutral")
        return "item_armor_leather"
    if stem == "grease_ball":
        return S("item_potion", smooth=(150, 210))
    if stem == "dynamite":
        return "item_fabric"
    if stem == "explosive_charge":
        return ingot(IRON, metal_mask="neutral", grain="mineral", smooth=(95, 165))
    if stem.startswith("weapon_oil"):
        if stem.endswith("overlay"):
            return {"preset": "item_potion", "force": True}
        return "item_potion"
    if stem == "tipped_arrow_head" or stem == "tipped_bolt_head":
        return clean("item_potion")
    if stem == "spectral_bolt":
        return S("item_magic_glow", emit=accent(v=170, s=0.35, floor=60, mx=170, q=40))
    if stem == "explosive_arrow":
        return "item_tool_wood"
    if stem in ("bolt", "tipped_bolt_base"):
        return blade(IRON, preset="item_tool_metal")

    if "_longbow_" in stem or "_heavy_crossbow_" in stem:
        return "item_armor_leather" if stem.startswith("leather_") else "item_tool_wood"

    m = re.match(r"^tipped_([a-z]+)_(arrow|bolt)_base$", stem)
    material = m.group(1) if m else stem.split("_", 1)[0]
    if material == "wooden":
        return "item_tool_wood"
    if material == "stone":
        return S("item_tool_metal", **_STONE_TOOL)
    if material == "diamond":
        return gem_weapon()
    f0 = _SPARTAN_F0.get(material)
    if f0 is None:
        return None
    short = re.search(r"(dagger|knife|sword|katana|saber|rapier|glaive|scythe|spear|pike|lance|halberd)$", stem)
    preset = "item_sword_metal" if short else "item_tool_metal"
    extra = {"netherite": dict(smooth=(115, 170), grain_color=0.085),
             "lead": dict(smooth=(90, 140)),
             "platinum": dict(smooth=(155, 205)),
             "silver": dict(smooth=(150, 205))}.get(material, {})
    return blade(f0, preset=preset, **extra)


# ------------------------------------------- l2weaponry / l2complements tiers

# tier -> (kind, f0, overrides); kind is "metal" or "gem".
_L2_TIERS = {
    "iron": ("metal", IRON, {}),
    "gold": ("metal", GOLD, {}),
    "diamond": ("gem", 0, {}),
    "netherite": ("metal", IRON, dict(smooth=(115, 170), grain_color=0.085)),
    "totemic_gold": ("metal", GOLD, dict(emit=accent(v=190, s=0.6, floor=30, mx=100, q=88))),
    "poseidite": ("metal", PLATINUM, {}),
    "shulkerate": ("metal", ALUMINUM, dict(metal_mask="all", smooth=(110, 170))),
    "sculkium": ("metal", IRON, dict(emit=accent(v=150, s=0.55, floor=50, mx=170, q=75))),
    "eternium": ("metal", PLATINUM, dict(smooth=(160, 205), metal_mask="all")),
    "allthemodium": ("metal", GOLD, dict(emit=accent(v=220, s=0.5, floor=40, mx=130, q=75))),
    "vibranium": ("metal", PLATINUM, dict(metal_mask="all", emit=accent(v=200, s=0.45, floor=40, mx=140, q=75))),
    "unobtainium": ("metal", PLATINUM, dict(metal_mask="all", emit=accent(v=200, s=0.45, floor=40, mx=140, q=75))),
    "ancient_metal": ("metal", COPPER, {}),
    "black_steel": ("metal", IRON, dict(smooth=(120, 180))),
    "cursium": ("metal", IRON, dict(emit=accent(v=190, s=0.6, floor=40, mx=130, q=80))),
    "ignitium": ("metal", GOLD, dict(emit=accent(v=190, s=0.6, floor=70, mx=200))),
    "witherite": ("metal", IRON, dict(emit=accent(v=150, s=0.6, floor=70, mx=190, q=75))),
    "lunar": ("metal", SILVER, dict(metal_mask="rust")),
    "arsonist": ("metal", GOLD, dict(emit=accent(v=190, s=0.65, floor=80, mx=210))),
    "ironwood": ("metal", IRON, dict(metal_mask="rust", smooth=(90, 150))),
    "steeleaf": ("metal", IRON, dict(smooth=(90, 150), grain="organic")),
    "fiery": ("metal", IRON, dict(emit=accent(v=190, s=0.6, floor=90, mx=230, q=55))),
    "knightmetal": ("metal", IRON, dict(metal_mask="rust")),
    "forgotten": ("metal", IRON, {}),
    "cloggrum": ("metal", IRON, dict(smooth=(90, 140), grain="mineral")),
    "utherium": ("gem", 0, {}),
    "froststeel": ("metal", SILVER, dict(metal_mask="rust")),
    "volucite": ("gem", 0, {}),
    "ruby": ("gem", 0, {}),
    "fire_dragonsteel": ("metal", IRON, {}),
    "ice_dragonsteel": ("metal", SILVER, dict(metal_mask="rust")),
    "lightning_dragonsteel": ("metal", IRON, dict(emit=accent(v=200, s=0.35, floor=40, mx=130, q=85))),
}


def _tiered(tier, piece, atlas=False):
    kind, f0, over = _L2_TIERS[tier]
    over = dict(over)
    if atlas:
        over["segment"] = None  # UV atlas: no diagonal handle to find
    if piece == "ingot" or piece == "nugget":
        over.pop("metal_mask", None)
        over.pop("segment", None)
        return ingot(f0, **over) if f0 else "item_gem"
    if piece in ("helmet", "chestplate", "leggings", "boots"):
        over.pop("metal_mask", None)
        return armor(f0, **over) if f0 else S("item_gem", **over)
    if piece.endswith("shield"):
        over["segment"] = None
    if kind == "gem":
        return gem_weapon(**over)
    preset = "item_tool_metal" if piece in ("pickaxe", "axe", "shovel", "hoe", "hammer", "battle_axe",
                                            "throwing_axe") else "item_sword_metal"
    mask = over.pop("metal_mask", None)
    spec = blade(f0, preset=preset, **over)
    if mask:
        spec["metal_mask"] = mask
    return spec


def _l2weaponry(rel, stem):
    parts = rel.split("/")[1:]
    if stem == "reinforced_handle":
        return "item_tool_wood"
    group = parts[0]
    if group in ("generated", "icon"):
        tier = parts[1]
        if tier != "legendary":
            return _tiered(tier, stem)
    elif group == "3d" and parts[1] != "legendary":
        return _tiered(stem, parts[1], atlas=True)

    # Legendary uniques.
    if stem == "snow":
        return glow(floor=60, mx=160)
    atlas = group == "3d"
    over = dict(segment=None) if atlas else {}
    gold = stem.startswith(("dogmatic", "barbaric", "ancient_traveller", "axe_of_cursed", "hammer_of"))
    return {"preset": "item_sword_metal", "f0": GOLD if gold else IRON,
            "emit": accent(v=170, s=0.45, floor=65, mx=200, q=68, white=246), **over}


def _l2complements(rel, stem, kind):
    if kind == "block":
        if stem == "eternal_anvil":
            return S("metal_chrome", f0=PLATINUM)
        tier = stem[:-len("_block")]
        _, f0, over = _L2_TIERS[tier]
        preset = "metal_gold" if f0 == GOLD else "metal_chrome" if f0 == PLATINUM else "metal_iron"
        spec = {"preset": preset, "f0": f0}
        if tier == "sculkium":
            spec["emit"] = accent(v=150, s=0.55, floor=50, mx=170, q=80)
        return spec

    parts = rel.split("/")[1:]
    if parts[0] == "generated":
        return _tiered(parts[1], stem)
    if stem.endswith("smithing_template"):
        return S("item_generic", smooth=(70, 140), emit=accent(v=170, s=0.45))
    if "apple" in stem or "carrot" in stem:
        return "item_food"
    if stem in ("totem_of_dream", "totem_of_the_sea", "eternal_totem_of_dream"):
        return S("item_magic_glow", emit=accent(v=190, s=0.35, floor=40, mx=150, q=75))
    if stem == "wind_capture_bottle":
        return "item_potion"
    if stem in ("hard_ice", "space_shard", "heirophant_green", "storm_core", "guardian_eye", "void_eye"):
        return S("item_gem", emit=accent(v=190, s=0.45, floor=40, mx=140, q=80)) \
            if stem in ("storm_core", "void_eye") else "item_gem"
    if stem == "warden_bone_shard":
        return S("item_generic", grain="mineral", smooth=(85, 150), blue=12)
    if stem == "sun_membrane":
        return "item_armor_leather"
    if stem == "explosion_shard":
        return ingot(IRON, smooth=(90, 150), grain="mineral")
    if stem == "resonant_feather":
        return "item_fabric"
    if stem.startswith("sonic_shooter"):
        return S("item_sword_metal", f0=IRON, segment=None, emit=accent(v=150, s=0.5, q=80))
    return S("item_magic_glow", emit=accent(v=160, s=0.30, floor=60, mx=200, q=55, white=240))


# ------------------------------------------------------------------ l2hostility


def _l2hostility(rel, stem, kind):
    if kind == "block":
        if stem == "beacon_glass":
            return "stained_glass"
        if stem == "beacon":
            return "emissive_lamp"
        if stem in ("chaos_block", "miracle_block"):
            return S("emissive_crystal", emit=accent(v=180, s=0.3, floor=50, mx=170, q=55, white=235))
        if stem == "hostility_spawner":
            return S("machine_metal", metal_mask="all", f0=IRON)
        return S("machine_tech_glow", emit=accent(v=110, s=0.5, floor=90, mx=220, q=85))

    if "curio/" in rel:
        if stem.startswith("ring_of"):
            over = dict(f0=GOLD, metal_mask="brass", **_SET_STONE) \
                if stem in ("ring_of_divinity", "ring_of_healing") else {}
            return S("item_gem", emit=accent(v=200, s=0.4, floor=40, mx=130, q=80), **over)
        if stem.startswith("charm_of"):
            return S("item_gem", emit=accent(v=180, s=0.45, floor=40, mx=140, q=70))
        if stem in ("triple_strip_cape",):
            return "item_fabric"
        if stem == "oddeyes_glasses":
            return "item_gem"
        if stem.startswith("pocket_of"):
            return "item_armor_leather"
        return S("item_magic_glow", emit=accent(v=190, s=0.4, floor=50, mx=180, q=72, white=240))
    if "trait/" in rel:
        return S("item_magic_glow", emit=accent(v=190, s=0.5, floor=40, mx=130, q=80))
    if stem.endswith("_wand"):
        return S("item_tool_metal", f0=IRON, metal_mask="neutral", segment=None)
    if stem.startswith("book"):
        return "item_armor_leather"
    if stem.endswith("_potion") or stem.startswith("bottle_of"):
        return "item_potion"
    if stem.endswith("_ingot"):
        return ingot(IRON, smooth=(150, 200), emit=accent(v=190, s=0.5, floor=40, mx=120, q=80))
    if stem == "detector_glasses":
        return S("item_gem", f0=0)
    if stem in ("bg", "sealed_item"):
        return S("item_generic", grain="mineral", smooth=(70, 130))
    return S("item_magic_glow", emit=accent(v=160, s=0.35, floor=50, mx=180, q=60, white=240))


# ------------------------------------------- bows, crossbows, tridents, muskets


def _simplybows(rel, stem):
    if stem.endswith("_e"):
        return glow(floor=120, mx=235)
    if stem.endswith(("_lights", "_lights_strip")) or "_lights_pulling" in stem:
        return glow(floor=90, mx=220)
    if stem == "rune_grass":
        return "item_food"
    if "runes/" in rel:
        return S("item_generic", grain="mineral", grain_normal=0.35, smooth=(70, 140))
    if stem == "reinforced_bow_frame":
        return ingot(COPPER, smooth=(100, 160))
    if stem == "enchanted_bow_string":
        return glow(floor=70, mx=190, v=150)
    if stem.startswith(("ice_bow", "echo_bow", "cosmic_bow", "bubble_bow")) or stem.startswith("echo-bow"):
        return S("item_magic_glow", emit=accent(v=190, s=0.20, floor=50, mx=170, q=65, white=240))
    if stem.startswith("bee_bow"):
        return S("item_sword_metal", f0=GOLD, segment=None)
    return "item_tool_wood"


def _better_crossbows(stem):
    if stem.endswith("_esp"):
        return None  # unreferenced 480x480 nearest-neighbour copies of the 16x textures
    return "item_tool_wood"


def _musketmod(stem):
    if stem.startswith("empty_slot"):
        return None
    if stem == "cartridge":
        return "item_fabric"
    if stem.endswith("smithing_template"):
        return S("item_generic", grain="mineral", smooth=(80, 150))
    # Steel barrel and lock, brass fittings on a brown wooden stock.
    return S("item_tool_metal", f0=IRON, metal_mask="rust", smooth=(120, 180))


# ------------------------------------------- armor, jewelry, relics, artifacts


def _immersive_armors(stem):
    force = stem.endswith("_overlay")
    material = stem.split("_", 1)[0]
    spec = {
        "bone": S("item_armor_leather", grain="mineral", smooth=(80, 145), blue=12),
        "divine": armor(GOLD) if force else armor(SILVER),
        "emerald": S("item_gem"),
        "heavy": armor(IRON),
        "prismarine": S("item_gem", smooth=(150, 215)),
        "robe": armor(GOLD) if force else S("item_fabric"),
        "slime": S("item_potion", smooth=(170, 225), blue=200),
        "steampunk": armor(GOLD, metal_mask="brass"),  # brass fittings over leather
        "warrior": armor(IRON, metal_mask="rust"),
        "wither": S("item_armor_leather", grain="mineral", smooth=(75, 140), blue=10),
        "wooden": S("item_wood"),
    }.get(material)
    if force and spec is not None:
        spec = {"preset": spec, "force": True} if isinstance(spec, str) else {**spec, "force": True}
    return spec


def _jewelry(rel, stem, kind):
    if kind == "block":
        if stem == "jewelers_kit":
            return "wood_planks"
        if stem.endswith("_e"):
            return S("emissive_crystal", emit=dict(v=0, s=0.0, white=256, q=0, floor=50, max=150))
        spec = {"preset": "ore_gem", "emit": accent(v=200, s=0.45, floor=30, mx=100, q=70)}
        if "deepslate" in stem:
            spec["host"] = "deepslate"
        return spec
    if stem == "copper_ring":
        return ingot(COPPER)
    if stem == "gold_ring":
        return ingot(GOLD)
    if stem == "iron_ring":
        return ingot(IRON)
    if stem == "socket_mount":
        return ingot(SILVER)
    if stem.startswith("unique_"):
        f0 = SILVER if "frost" in stem else GOLD
        return S("item_gem", f0=0, emit=accent(v=185, s=0.45, floor=50, mx=170, q=65)) \
            if "soul" in stem else ingot(f0, emit=accent(v=185, s=0.6, floor=45, mx=160, q=72))
    if stem.endswith(("_ring", "_necklace")):
        # Metal band/chain plus stone: warm pixels are gold, netherite settings stay dark metal.
        if stem.startswith("netherite_"):
            return ingot(IRON, smooth=(140, 205))
        return S("item_gem", f0=GOLD, metal_mask="brass", **_SET_STONE)
    return "item_gem"  # loose and cut stones


def _relics(rel, stem, kind):
    if kind == "block":
        return "magic_stone_glow"
    name = stem.replace("_flawless", "")
    model = "model/" in rel

    if "glow" in name or "_stars_" in name or "_arc_" in name or name.startswith("midnight_mantle_moon") \
            or name == "kinetic_belt_wings":
        return glow(floor=80, mx=210)
    if "meatball" in name:
        return "item_food"
    if name == "pet_bone":
        return S("item_generic", grain="mineral", smooth=(85, 145), blue=12)
    if name == "relic_experience_bottle":
        return S("item_potion", emit=accent(v=190, s=0.45, floor=60, mx=170, q=50))
    if name == "golden_tooth":
        return ingot(GOLD)
    if name.startswith(("ghostly_mantle", "glitchy_mantle", "leafy_mantle", "midnight_mantle")):
        return S("item_fabric", emit=accent(v=210, s=0.45, floor=35, mx=110, q=90, white=250))
    if name == "chef_hat":
        return "item_fabric"
    if name in ("astral_satchel", "hunting_belt", "hunter_belt"):
        return S("item_armor_leather", emit=accent(v=200, s=0.55, floor=40, mx=120, q=90))
    if name in ("roller_skate", "springy_boot"):
        return "item_armor_leather"
    if name == "cut_glass_boot":
        return S("item_gem", smooth=(200, 245))
    if name.startswith(("jellyfish_necklace", "reflective_necklace", "kinetic_belt")):
        return S("item_gem", emit=accent(v=190, s=0.45, floor=40, mx=150, q=70))
    if name.startswith("piglin_mask"):
        return ingot(GOLD) if not model else S("item_armor_leather", smooth=(70, 140))
    if name.startswith("shield_of_retaliation"):
        return armor(IRON, smooth=(110, 170), emit=accent(v=150, s=0.65, floor=60, mx=170, q=85))
    return S("item_magic_glow", emit=accent(v=165, s=0.45, floor=55, mx=185, q=70, white=242))


_ARTIFACTS = {
    "item_fabric": ("anglers_hat", "cowboy_hat", "lucky_scarf", "scarf_of_invisibility", "superstitious_hat",
                    "villager_hat", "umbrella_gui", "umbrella_held"),
    "item_armor_leather": ("aqua_dashers", "bunny_hoppers", "kitty_slippers", "rooted_boots", "running_shoes",
                           "strider_shoes", "vampiric_glove", "flippers", "digging_claws", "feral_claws",
                           "helium_flamingo", "whoopee_cushion"),
    "item_wood": ("snowshoes",),
    "item_food": ("eternal_steak", "everlasting_beef", "onion_ring"),
    "item_potion": ("cloud_in_a_bottle",),
}


def _artifacts(stem):
    for preset, names in _ARTIFACTS.items():
        if stem in names:
            return preset
    if stem in ("cross_necklace", "golden_hook"):
        return ingot(GOLD)
    if stem == "power_glove":
        return ingot(GOLD, metal_mask="brass")
    if stem.endswith(("_pendant", "_necklace")):
        return S("item_gem", f0=SILVER, metal_mask="neutral", emit=accent(v=190, s=0.7, floor=40, mx=130, q=85),
                 **_SET_STONE)
    if stem.startswith("charm_of"):
        return "item_gem"
    if stem in ("crystal_heart",):
        return S("item_gem", emit=accent(v=190, s=0.45, floor=40, mx=130, q=70))
    if stem == "fire_gauntlet":
        return armor(IRON, metal_mask="neutral", emit=accent(v=180, s=0.7, floor=80, mx=200, q=50))
    if stem in ("pickaxe_heater", "steadfast_spikes"):
        return armor(IRON, metal_mask="neutral")
    if stem in ("pocket_piston",):
        return S("item_wood", f0=IRON, metal_mask="neutral")
    if stem == "universal_attractor":
        return ingot(IRON, smooth=(120, 180))
    if stem in ("antidote_vessel", "warp_drive"):
        return ingot(COPPER, emit=accent(v=190, s=0.6, floor=40, mx=130, q=80))
    if stem in ("night_vision_goggles", "snorkel", "novelty_drinking_hat", "plastic_drinking_hat"):
        return S("item_potion", smooth=(130, 215), blue=0)
    if stem == "withered_bracelet":
        return ingot(IRON, smooth=(90, 140))
    if stem == "obsidian_skull":
        return S("item_gem", smooth=(150, 215), blue=0)
    if stem == "thorn_pendant" or stem == "chorus_totem":
        return S("item_magic_glow", emit=accent(v=190, s=0.45, floor=40, mx=130, q=80))
    return None


# -------------------------------------------------------------------- classifier


def classify(namespace, rel_path, kind):
    """Engine classifier. ``None`` skips a texture; "auto" falls back to the engine heuristics."""
    rel = rel_path
    stem = rel.rsplit("/", 1)[-1][:-4]
    if namespace == "silentgear":
        spec = _silentgear(rel, stem, kind)
        if spec is None and stem in _SG_PLACEHOLDERS:
            return None
    elif namespace in ("simplyswords", "simplycataclysm"):
        spec = _simply(namespace, rel, stem, kind)
    elif namespace == "spartan_weaponry_unofficial":
        spec = _spartan(rel, stem)
        if spec is None and stem.startswith("empty_"):
            return None
    elif namespace == "l2weaponry":
        spec = _l2weaponry(rel, stem)
    elif namespace == "l2complements":
        spec = _l2complements(rel, stem, kind)
    elif namespace == "l2hostility":
        spec = _l2hostility(rel, stem, kind)
    elif namespace == "simplybows":
        spec = _simplybows(rel, stem)
    elif namespace == "better_crossbows":
        return _better_crossbows(stem)
    elif namespace == "bettertridents":
        spec = S("item_gem", smooth=(150, 210), facet=0.35)  # pale prismarine-bright trident shard
    elif namespace == "musketmod":
        return _musketmod(stem)
    elif namespace == "immersive_armors":
        spec = _immersive_armors(stem)
    elif namespace == "jewelry":
        spec = _jewelry(rel, stem, kind)
    elif namespace == "relics":
        spec = _relics(rel, stem, kind)
    elif namespace == "artifacts":
        spec = _artifacts(stem)
    else:
        return None
    return "auto" if spec is None else spec


# --------------------------------------------------------------------------- run


def run(output_dir="/tmp/vyx-pixlli-staging/arsenal_relics",
        contact_sheet_path="/tmp/vyx-pbr-samples/sheet_arsenal_relics.png"):
    summary = engine.process_domain("arsenal_relics", NAMESPACES, output_dir, classifier=classify,
                                    max_workers=2, contact_sheet_path=contact_sheet_path,
                                    contact_sheet_rows=36)
    count = summary["count"]
    generic = summary["presets"].get("item_generic", 0)
    print(f"  item_generic: {generic}/{count} ({100.0 * generic / max(1, count):.2f}%)")
    return summary


if __name__ == "__main__":
    sys.exit(1 if run()["errors"] else 0)
