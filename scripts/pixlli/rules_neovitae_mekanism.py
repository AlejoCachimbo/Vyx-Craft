"""Pixlli PBR material rules for Mekanism, Applied Mekanistics, Neo Vitae and Sanguine Networks
(``neovitae_mekanism`` domain).

    /tmp/vyx-pbr-venv/bin/python scripts/pixlli/rules_neovitae_mekanism.py [--mods-dir DIR]

Jars are read from a Prism instance once all six mods are synced there, otherwise from
/tmp/vyx-new-mods.

Rules are matched against "<kind>/<path without .png>", first match wins, so the specific
rules of a namespace must stay above its broad ones. A texture no rule claims goes to the
engine's ``classify_default``.

Light layers: both tech mods and Neo Vitae draw their lights as separate textures
(``*_led``, ``*_glow``, ``*_e``) on top of the base art. Those layers carry the emission,
and a base texture with such a twin stays unlit.

Not covered: shields, MekaSuit armour and the Meka-Tool model are ``textures/entity`` art,
which the engine does not process.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import zipfile

try:
    from . import pixlli_engine as engine
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pixlli_engine as engine

IRON, GOLD, COPPER, LEAD, SILVER = engine.IRON, engine.GOLD, engine.COPPER, engine.LEAD, engine.SILVER
TIN, OSMIUM = engine.ALUMINUM, engine.PLATINUM

NAMESPACES = ["neovitae", "sanguine_networks", "mekanism", "mekanismgenerators", "mekanismtools", "appmek"]
STAGED_MODS_DIR = "/tmp/vyx-new-mods"
# The engine's instance path, plus the same Prism install's "Vyx Craft" instance.
PRISM_MODS_DIRS = [engine.MODS_DIR, os.path.join(os.path.dirname(os.path.dirname(engine.MC_DIR)), "Vyx Craft",
                                                 "minecraft", "mods")]

SKIP = object()  # rule result: leave this texture out of the pack


# ----------------------------------------------------------------- spec builders

def S(preset, **over):
    return {"preset": preset, **over} if over else preset


def E(v=150, s=0.0, white=256, q=0, floor=70, mx=200):
    """Emission window. ``white=256`` (default) means neutral pale pixels never glow."""
    return dict(v=v, s=s, white=white, q=q, floor=floor, max=mx)


_FLAT = dict(bevel=0.0, crevice=0.0, highlight=0.0, level=0.0, grain="none", grain_normal=0.0,
             grain_color=0.0, ao=0.0)


def layer(mx=235, floor=110):
    """A light layer: every visible pixel glows, no added relief so it stays on its base."""
    return S("emissive_lamp", smooth=(90, 160), emit=E(v=1, floor=floor, mx=mx), **_FLAT)


def ore(f0, host=None):
    spec = {"preset": "ore_metal", "f0": f0}
    if host:
        spec["host"] = host
    return spec


def gem_ore(host=None, emit=None):
    spec = {"preset": "ore_gem"}
    if host:
        spec["host"] = host
    if emit:
        spec["emit"] = emit
    return spec


def metal(preset, f0=None, **over):
    if f0:
        over["f0"] = f0
    return S(preset, **over)


def raw_block(f0, **over):
    return S("metal_iron", f0=f0, grain="mineral", grain_normal=0.45, facet=0.30, smooth=(105, 165), **over)


def ingot(f0=IRON, **over):
    return S("item_ingot_metal", f0=f0, **over)


def raw_item(f0, **over):
    over.setdefault("grain", "mineral")
    over.setdefault("smooth", (100, 160))
    return S("item_ingot_metal", f0=f0, **over)


def mixed_item(f0=IRON, **over):
    """Grey metal body with painted or plastic details."""
    return S("item_ingot_metal", f0=f0, metal_mask="neutral", **over)


def device(emit, f0=IRON, mask="neutral", **over):
    """Gadget or card: metal shell, glowing coloured parts."""
    return S("item_magic_glow", f0=f0, metal_mask=mask, emit=emit, **over)


def glow_gem(mx=170, v=140, s=0.30, q=55, floor=45, **over):
    return S("item_gem", emit=E(v=v, s=s, q=q, floor=floor, mx=mx), **over)


def stone_glow(v=150, s=0.45, mx=200, floor=70, white=256, q=0, **over):
    return S("magic_stone_glow", emit=E(v=v, s=s, white=white, q=q, floor=floor, mx=mx), **over)


DUST = S("item_generic", grain="fine", grain_normal=0.55, grain_color=0.09, smooth=(60, 120))
PLASTIC = S("item_potion", smooth=(110, 170), blue=40)
CASING = "machine_metal"  # grey frames metallic, paint and hazard stripes matte
DARK = "metal_dark"
POLISHED = S("stone", smooth=(120, 185), grain_normal=0.18, grain_color=0.06)

# Status lights on a machine face: only bright saturated pixels, never the grey casing.
LED = S("machine_tech_glow", emit=E(v=150, s=0.60, floor=90, mx=220))
# Running machines: green screens and bars are a little less saturated than pure LEDs.
ACTIVE = S("machine_tech_glow", emit=E(v=150, s=0.40, floor=80, mx=215))
SCREEN = S("emissive_lamp", smooth=(200, 235), emit=E(v=60, white=200, floor=60, mx=170), **_FLAT)
SOLAR = S("machine_metal", metal_mask="all", smooth=(195, 235), grain_normal=0.04)

# AE2 rules (copied values from rules_tech_space): pale shells must not glow.
AE2_TECH = S("machine_tech_glow", emit=E(v=165, s=0.45, q=40, floor=80, mx=200))
AE2_DEVICE = device(E(v=150, s=0.45, q=50, floor=60, mx=180))


# --------------------------------------------------------------------------- mekanism

# Material name -> F0 id, shared by ores, storage blocks and every item form.
_METAL_F0 = {"copper": COPPER, "gold": GOLD, "iron": IRON, "lead": LEAD, "osmium": OSMIUM, "tin": TIN,
             "bronze": COPPER, "steel": IRON}

_URANIUM_ITEM = dict(emit=E(v=150, s=0.20, q=55, floor=40, mx=120))
_GLOWSTONE = dict(emit=E(v=200, s=0.35, q=60, floor=45, mx=150))
_OBSIDIAN = dict(emit=E(v=75, s=0.35, q=80, floor=25, mx=90))  # faint purple speckle

_MEK_MACHINE_DIRS = (r"(chemical_injection_chamber|combiner|crusher|energized_smelter|enrichment_chamber|"
                     r"fuelwood_heater|osmium_compressor|painting_machine|pigment_extractor|precision_sawmill|"
                     r"purification_chamber|dimensional_stabilizer)")

_MEKANISM = [
    # --- GUI icons, placeholders and tint masks
    (r"^block/overlay/|^item/empty$|_overlay$|_tint_layer$|_tint_led$", SKIP),
    # --- light layers and screens
    (r"block/models/resistive_heater_led$", layer(mx=180, floor=80)),
    (r"block/.*(_leds?|_glow)$|block/factory/led$|block/models/leds$|block/models/energy_cube_\w+_corner$", layer()),
    (r"block/models/digital_miner_screen_", SCREEN),
    (r"block/laser$", layer(mx=240, floor=180)),
    (r"block/teleporter_portal$", layer(mx=200, floor=70)),
    (r"block/lit_redstone_torch$", S("emissive_fire", emit=E(v=170, s=0.60, floor=110, mx=240))),
    # --- storage blocks (ores and item forms: see _mek_material)
    (r"block/block_bronze$", "metal_copper"),
    (r"block/block_steel$", "metal_iron"),
    (r"block/block_tin$", metal("metal_silver", TIN)),
    (r"block/block_lead$", metal("metal_dark", LEAD)),
    (r"block/block_osmium$", metal("metal_chrome", OSMIUM)),
    (r"block/block_uranium$", S("emissive_crystal", emit=E(v=150, s=0.25, q=45, floor=40, mx=130))),
    (r"block/block_refined_glowstone$", S("metal_gold", **_GLOWSTONE)),
    (r"block/block_refined_obsidian$", S("metal_dark", facet=0.2, **_OBSIDIAN)),
    (r"block/block_fluorite$", "crystal_gem"),
    (r"block/block_salt$", S("sand_gravel", smooth=(75, 145), grain_color=0.05)),
    (r"block/block_charcoal$", "deepslate"),
    (r"block/block_raw_uranium$", raw_block(IRON, emit=E(v=150, s=0.30, q=65, floor=35, mx=100))),
    (r"block/block_raw_lead$", raw_block(LEAD)),
    (r"block/block_raw_osmium$", raw_block(OSMIUM)),
    (r"block/block_raw_tin$", raw_block(TIN)),
    (r"block/bio_fuel_block_top$", S("soil_dirt", grain="organic", blue=60)),
    (r"block/bio_fuel_block_", "wood_planks"),
    (r"block/cardboard_box_", S("fabric_wool", grain="mineral", grain_normal=0.30, smooth=(50, 90))),
    # --- glass
    (r"block/(glass|qio_drive_array/rack_glass)$|multipart/.*glass_colored$", "glass"),
    (r"block/structural_glass$", S("glass", f0=IRON)),
    # --- multiblock parts
    (r"block/thermal_evaporation_controller$", DARK),
    (r"block/thermal_evaporation_valve", S("machine_metal", f0=COPPER, metal_mask="all")),
    (r"block/thermal_evaporation_block", S("metal_copper", grain="mineral", smooth=(95, 155))),
    (r"block/superheating_element_on$",
     S("machine_tech_glow", emit=E(v=180, s=0.45, floor=110, mx=240))),
    (r"block/(dynamic_tank|dynamic_valve|bottom)$|block/teleporter(_frame)?$|block/base/", DARK),
    (r"block/nutritional_liquifier$", LED),
    # --- machine faces
    (r"block/(boiler_valve_\w+|induction_port\w*|sps_port\w*|\w+_induction_(cell|provider))$", CASING),  # lit by _led
    (r"block/(oredictionificator|personal_barrel)/|block/qio_drive_array/(side|top)$", LED),
    (r"block/formulaic_assemblicator/front$", S("machine_tech_glow", emit=E(v=170, s=0.30, floor=60, mx=180))),
    (rf"block/{_MEK_MACHINE_DIRS}/\w*(active)$|block/pigment_mixer/base_active$", ACTIVE),
    (r"block/factory/", CASING),  # yellow hazard stripes are paint, active faces show no lights
    (r"block/bin/", CASING),  # lights are the *_led layers
    # --- 3D model atlases
    (r"block/models/(laser_amplifier_side_full|laser_tractor_beam_side_\w+)$", LED),
    (r"block/models/supercharged_coil$", S("machine_metal", metal_mask="all", f0=COPPER)),
    (r"block/models/personal_chest$", S("machine_tech_glow", emit=E(v=190, s=0.55, floor=60, mx=180))),
    # --- items: tools and gadgets
    (r"item/configurator_", S("item_tool_metal", f0=IRON, metal_mask="neutral",
                              emit=E(v=200, s=0.65, floor=50, mx=150))),
    (r"item/electric_bow", device(E(v=180, s=0.55, floor=60, mx=180))),
    (r"item/mekasuit_", S("item_armor_metal", f0=IRON, smooth=(120, 185),
                          emit=E(v=140, s=0.55, floor=70, mx=200))),
    (r"item/(module_|upgrade_)", device(E(v=200, s=0.55, floor=60, mx=190))),
    (r"item/(basic|advanced|elite|ultimate)_control_circuit$", device(E(v=185, s=0.50, q=65, floor=50, mx=160))),
    (r"item/\w+_tier_installer$", mixed_item()),
    (r"item/(energy_tablet|portable_qio_dashboard|portable_teleporter|network_reader|seismic_reader|dictionary|"
     r"qio_drive_|configuration_card|crafting_formula)", device(E(v=150, s=0.60, floor=60, mx=180))),
    (r"item/geiger_counter|item/dosimeter", mixed_item()),
    (r"item/gauge_dropper$", "item_potion"),
    (r"item/canteen$", ingot(IRON)),
    # --- items: protective gear and plastic
    (r"item/hazmat_boots$", "item_armor_leather"),
    (r"item/hazmat_", "item_fabric"),
    (r"item/hdpe_\w*elytra$", S("item_fabric", grain="none", smooth=(100, 160))),
    (r"item/hdpe_", PLASTIC),
    # --- items: nuclear
    (r"item/pellet_antimatter$", S("item_magic_glow", emit=E(v=140, s=0.30, floor=80, mx=220))),
    (r"item/pellet_", glow_gem(150, v=150, q=40)),
    (r"item/yellow_cake_uranium$", raw_item(IRON, **_URANIUM_ITEM)),
    (r"item/teleportation_core$", glow_gem(170)),
    (r"item/(reprocessed_fissile_fragment|dirty_netherite_scrap)$", raw_item(IRON)),
    (r"item/electrolytic_core$", mixed_item()),
    # --- items: alloys and enriched materials
    (r"item/alloy_", S("item_ingot_metal", f0=IRON, emit=E(v=200, s=0.40, q=65, floor=40, mx=130))),
    (r"item/enriched_carbon$", S("item_gem", facet=0.35, smooth=(85, 150), blue=0)),
    (r"item/enriched_diamond$", "item_gem"),
    (r"item/enriched_gold$", raw_item(GOLD)),
    (r"item/enriched_iron$", raw_item(IRON)),
    (r"item/enriched_tin$", raw_item(TIN)),
    (r"item/enriched_redstone$", glow_gem(130, v=170, s=0.55)),
    (r"item/enriched_refined_obsidian$", S("item_gem", **_OBSIDIAN)),
    # --- items: non-metal powders and solids
    (r"item/fluorite_gem$", glow_gem(110, v=200, s=0.15, q=75)),
    (r"item/dust_(diamond|emerald|quartz|fluorite|lapis_lazuli)$", "item_gem"),
    (r"item/dust_(charcoal|coal|sulfur|lithium|obsidian)$|item/(salt|sawdust|dye_base|substrate)$", DUST),
    (r"item/bio_fuel$", "item_food"),
]


def _mek_material(stem):
    """Rules that depend on a material word in the name (ores and item forms)."""
    m = re.match(r"block/(deepslate_)?(osmium|tin|lead|uranium|fluorite)_ore$", stem)
    if m:
        host, mat = "deepslate" if m[1] else None, m[2]
        if mat == "uranium":
            return gem_ore(host, emit=E(v=120, s=0.30, floor=50, mx=170))
        if mat == "fluorite":
            return gem_ore(host, emit=E(v=170, s=0.15, white=225, q=35, floor=45, mx=140))
        return ore(_METAL_F0[mat], host)
    m = re.match(r"item/(ingot|nugget|dust|dirty_dust|clump|shard|crystal|raw)(?:_(\w+))?$", stem)
    if not m:
        return None
    form, mat = m[1], m[2]
    if mat == "netherite":
        return raw_item(IRON, smooth=(95, 155))
    if mat == "uranium":
        if form == "crystal":
            return glow_gem(140)
        return raw_item(IRON, **_URANIUM_ITEM)
    if mat == "refined_obsidian":
        return metal("item_ingot_metal", IRON, **_OBSIDIAN)
    if mat == "refined_glowstone":
        return S("item_ingot_metal", f0=GOLD, **_GLOWSTONE)
    f0 = _METAL_F0.get(mat, IRON)  # no suffix: the white base tinted for other mods' metals
    if form in ("ingot", "nugget"):
        return ingot(f0)
    if form == "crystal":
        return S("item_gem", f0=f0, smooth=(170, 225), blue=0)
    if form == "shard":
        return ingot(f0, facet=0.40, smooth=(140, 200))
    return raw_item(f0, grain="fine", grain_normal=0.50) if form.endswith("dust") else raw_item(f0)


# --------------------------------------------------------------- mekanism generators

_GENERATORS = [
    (r"_led$", layer(mx=180, floor=80)),
    (r"block/reactor_controller_on$", S("machine_tech_glow", emit=E(v=150, s=0.50, floor=90, mx=235))),
    (r"block/electromagnetic_coil$", S("machine_tech_glow", emit=E(v=170, s=0.45, floor=80, mx=210))),
    (r"block/(fission_reactor_port\w*|reactor_port\w*)$", LED),
    (r"block/reactor_glass$", "glass"),
    (r"block/(reactor_controller|reactor_frame|reactor_logic_adapter|bottom)$", DARK),
    (r"block/model/(solar_generator|advanced_solar_generator)$", SOLAR),
    (r"block/model/fuel_assembly/fuel_rod", DARK),
    (r"block/(model/fuel_assembly/control_rod|turbine_rotor)", "metal_iron"),
    (r"item/solar_panel$", S("item_ingot_metal", f0=IRON, grain="none", smooth=(185, 235))),
    (r"item/module_", device(E(v=200, s=0.55, floor=60, mx=190))),
    (r"item/hohlraum$", ingot(GOLD)),
    (r"item/turbine_blade$", ingot(IRON)),
    (r"^block/", CASING),
]


# -------------------------------------------------------------------- mekanism tools

_TOOL_METAL = {"bronze": COPPER, "steel": IRON, "osmium": OSMIUM, "iron": IRON, "gold": GOLD,
               "refined_glowstone": GOLD, "refined_obsidian": IRON, "netherite": IRON}


def _mek_tools(stem):
    m = re.match(r"item/(\w+?)[/_](sword|pickaxe|axe|shovel|hoe|paxel|helmet|chestplate|leggings|boots)$", stem)
    if not m:
        return None
    mat, part = m[1], m[2]
    armor = part in ("helmet", "chestplate", "leggings", "boots")
    if mat == "wood":
        return "item_tool_wood"
    if mat == "stone":
        return S("item_tool_metal", f0=0, smooth=(60, 125), grain="mineral")
    if mat in ("lapis_lazuli", "diamond"):
        return "item_gem" if armor else "item_sword_gem"
    over = {"f0": _TOOL_METAL[mat]}
    if mat == "refined_glowstone":
        over.update(_GLOWSTONE)
    elif mat == "refined_obsidian":
        over.update(_OBSIDIAN)
    elif mat == "netherite":
        over["smooth"] = (105, 170)
    preset = "item_armor_metal" if armor else "item_sword_metal" if part == "sword" else "item_tool_metal"
    return S(preset, **over)


# -------------------------------------------------------------- applied mekanistics

_APPMEK = [
    (r"^block/drive/", AE2_TECH),
    (r"item/(portable_)?chemical_cell_housing$", mixed_item()),
    (r"item/(portable_chemical_cell_|chemical_storage_cell_)", AE2_DEVICE),
]


# ------------------------------------------------------------------------ neo vitae

# Sentient gear is pale demon-will metal; only its brightest tinted pixels glow.
_SENTIENT = E(v=170, s=0.35, q=82, floor=40, mx=140)
# Hellforged / demonite art is a pale cyan metal (not a dark one).
_HELLFORGED = E(v=200, s=0.30, q=75, floor=35, mx=110)
_REAGENT = E(v=185, s=0.55, q=60, floor=50, mx=150)
_GLYPH = E(v=140, s=0.35, floor=70, mx=200)
SLATE = device(_GLYPH, f0=0, mask="all", grain="mineral", grain_normal=0.35, smooth=(60, 140), facet=0.0)

_NEOVITAE = [
    # --- placeholders and tint masks
    (r"^item/blood_orb_\w+_fill_\d$|^item/potionflask_(over|under)lay|^item/alchemic_liquid$|"
     r"^item/curios_empty_|^block/blood_light$", SKIP),
    # --- light layers
    (r"^block/.*(_e|_glow|_accent)$", layer(mx=215, floor=100)),
    # --- blocks: fluids
    (r"block/essentia_vitae_", "fluid_water"),
    (r"block/(animated_spiritus|liquified_experience)_",
     S("fluid_water", emit=E(v=120, s=0.35, floor=45, mx=140))),
    # --- blocks: ritual stones and runes (rune symbols are lit by their _e layer)
    (r"block/(master_)?ritual_stone$|block/(blankrune|rune_blank)$", "stone"),
    (r"block/\w+_ritual_stone$", stone_glow(v=150, s=0.45, mx=200)),
    (r"block/rune_", "stone"),
    # --- blocks: altar and alchemy apparatus
    (r"block/altar$", S("machine_brass", emit=E(v=225, s=0.60, floor=50, mx=130))),
    (r"block/altar_(corner|corner_decoration|edge)$", S("stone", smooth=(80, 160))),
    (r"block/altar_(inside|side)$", "stone"),
    (r"block/tabula_vitae$", S("machine_brass", emit=E(v=225, s=0.60, floor=40, mx=120))),
    (r"block/(crystallarium_maleficum|spira_infernalis|vas_maleficum)$", stone_glow(v=235, s=0.55, mx=110, floor=40)),
    (r"block/hellfireforge$", S("machine_tech_glow", emit=E(v=210, s=0.55, floor=60, mx=170))),
    (r"block/incense_altar$", S("wood_planks", seams=False, merge=10)),
    (r"block/athanor_(front|side)_\w+_lit$", stone_glow(v=200, s=0.45, mx=220, floor=100)),
    (r"block/athanor", "stone"),
    (r"block/blood_tank$", CASING),
    (r"block/(blood|demon)_lantern$",
     S("machine_tech_glow", emit=E(v=180, s=0.35, white=240, floor=100, mx=235))),
    (r"block/sanguine_crafter_front_(active|lit)$", S("machine_tech_glow", emit=E(v=180, s=0.60, floor=90, mx=220))),
    (r"block/sanguine_crafter_", CASING),
    (r"block/(sanguine_crafter/)?hellforged_sanguine_casing", metal("machine_metal", SILVER, metal_mask="all")),
    (r"block/(sanguine_crafter/)?(swift_)?sanguine_casing", CASING),
    (r"block/sanguine_deus_block$", S("machine_brass", emit=E(v=220, s=0.60, q=75, floor=50, mx=140))),
    (r"block/model\w*routingnode$", S("machine_tech_glow", emit=E(v=160, s=0.45, floor=70, mx=190))),
    (r"block/teleposer_", stone_glow(v=190, s=0.55, mx=190)),
    (r"block/orb_link_center$", stone_glow(v=80, s=0.55, mx=110, floor=40)),
    (r"block/ritual_anchor$", stone_glow(v=220, s=0.65, mx=140, floor=50)),
    (r"block/pillar_(base|mid)$", "stone"),
    # --- blocks: metals
    (r"block/hellforged_block$", S("metal_silver", emit=_HELLFORGED)),
    (r"block/raw_demonite_block$", S("crystal_gem", emit=_HELLFORGED)),
    (r"block/revenant_plat", S("metal_dark", emit=E(v=170, s=0.60, floor=60, mx=170))),
    (r"block/dungeon/dungeon_metal", metal("metal_silver", SILVER)),
    (r"block/dungeon/spikes$", "metal_iron"),
    (r"block/copper_trim$", "metal_copper"),
    (r"block/charge/charge_trim$", "metal_gold"),
    (r"block/charge/charge_casing$", DARK),
    (r"block/charge/charge_core_", "crystal_gem"),
    # --- blocks: crystals
    (r"block/(crystal_cluster\w*|spirit_accumulator)$",
     S("emissive_crystal", emit=E(v=150, s=0.35, q=60, floor=35, mx=110))),
    (r"block/(defaultcrystal|raw_spiritus_crystal|spiritus_\w+_spiritus_crystal)$",
     S("emissive_crystal", emit=E(v=150, s=0.20, q=45, floor=45, mx=170))),
    # --- blocks: demon dungeon
    (r"block/dungeon/(dungeon_ore|prismatic_demonite)$", ore(SILVER)),
    (r"block/dungeon/dungeon_eye_inert", POLISHED),
    (r"block/dungeon/dungeon_(eye|emitter|alternator$)", stone_glow(v=185, s=0.25, white=235, mx=220, floor=90)),
    (r"block/dungeon/dungeon_(tilespecial|pillarspecial)", stone_glow(v=195, s=0.25, white=240, mx=190)),
    (r"block/dungeon/dungeon_(brick|smallbrick|tile|cracked_brick|regular_cracked_brick)", "brick"),
    (r"block/dungeon/dungeon_polished", POLISHED),
    (r"block/dungeon/", "stone"),
    # --- blocks: building and plants
    (r"block/blood_stained_glass", "stained_glass"),
    (r"block/(bloodstone_brick|largebloodstonebrick)$", S("brick", smooth=(80, 165))),
    (r"block/bloodstone$", S("stone", smooth=(90, 175))),
    (r"block/obsidian_\w+_path$", "obsidian"),
    (r"block/wood_\w+_path$", S("wood_planks", seams=False, merge=14)),
    (r"block/(worn_)?stone_\w+_path$", "brick"),
    (r"block/sands_of_vitae$", "sand_gravel"),
    (r"block/strong_tau_[78]$", S("plant_cutout", emit=E(v=200, s=0.65, floor=60, mx=170))),
    (r"block/(weak|strong)_tau", "plant_cutout"),
    # --- items: lex vitae (crystal-bladed tools) and sentient gear
    (r"item/lex_vitae/base_dormant", "item_sword_metal"),
    (r"item/lex_vitae/base_", S("item_sword_metal", emit=E(v=180, s=0.35, q=80, floor=40, mx=130))),
    (r"item/lex_vitae/(sword|axe|pickaxe|shovel|hoe)_", S("item_sword_gem", emit=E(v=170, s=0.45, floor=45, mx=160))),
    (r"item/sentient_sword_deactivated$", S("item_sword_metal", f0=SILVER)),
    (r"item/sentient_sword", S("item_sword_metal", f0=SILVER, emit=_SENTIENT)),
    (r"item/sentient_(axe|pickaxe|shovel|scythe)", S("item_tool_metal", f0=SILVER, emit=_SENTIENT)),
    (r"item/sentient_", S("item_armor_metal", f0=SILVER, emit=_SENTIENT)),
    (r"item/amethyst_throwing_dagger", "item_sword_gem"),
    (r"item/(throwing_dagger|dagger_potion)", S("item_sword_metal", f0=IRON)),
    # --- items: orbs, slates, sigils
    (r"item/blood_orb_", glow_gem(170, v=150, s=0.40, q=65, facet=0.15, smooth=(190, 240))),
    (r"item/tabula_(?!ampoule|vial)", SLATE),
    (r"item/base_sigil$", S("item_generic", grain="mineral", grain_normal=0.35, smooth=(60, 130))),
    (r"item/sigil_", SLATE),
    (r"item/(air|water|earth|fire|arcane|deus|tenebrae)_scribe_tool$", device(_REAGENT)),
    # --- items: spiritus / demon will
    (r"item/spiritus_\w+_catalyst$", S("item_potion", emit=E(v=150, s=0.45, floor=50, mx=150))),
    (r"item/(spiritus_gem_|spiritus_\w+_shard|prismatic_spiritus_gem|base_spiritus_soul_|spirit_accumulator)",
     glow_gem(160, v=150, s=0.15, q=60)),
    (r"item/(animus_mote|animated_spiritus)$", S("item_magic_glow", emit=E(v=150, s=0.30, floor=70, mx=200))),
    (r"item/(activation_crystal_|deus_shard|lava_crystal|cinder_heart_fragment|corrupted_(tiny_)?dust)",
     glow_gem(160, v=170, s=0.45)),
    # --- items: hellforged and demonite
    (r"item/(ingot_hellforged|demonite_trim_ingot|hellforged_parts|demonite_fragment)$",
     ingot(SILVER, emit=_HELLFORGED)),
    (r"item/(raw_demonite|demonite_gravel|hellforged_dust)$", raw_item(SILVER, emit=_HELLFORGED)),
    (r"item/revenant_plat", S("item_armor_metal", f0=IRON, emit=E(v=170, s=0.60, floor=60, mx=170))),
    # --- items: ore processing
    (r"item/iron_(dust|fragment|gravel)$", raw_item(IRON)),
    (r"item/gold_(dust|fragment|gravel)$", raw_item(GOLD)),
    (r"item/copper_(dust|fragment|gravel)$", raw_item(COPPER)),
    (r"item/(netherite_scrap_(dust|fragment|gravel)|fragment_netherite_scrap|gravel_netherite_scrap)$",
     raw_item(IRON, smooth=(90, 150))),
    (r"item/base_(dust|fragment|gravel)$", raw_item(IRON)),
    (r"item/(saltpeter|sulfur)$", DUST),
    # --- items: liquids and vials
    (r"item/\w*anointment\w*$|item/\w*(cutting_fluid|alchemic_vial|alchemy_flask\w*)$|item/potionflask_|"
     r"item/(ampoule\w+|bottled_spite|plant_oil|tau_oil|tabula_ampoule|tabula_vial|glass_orb|ectoplasmic_residue)$",
     "item_potion"),
    (r"item/alchemic_ribbon", "item_fabric"),
    # --- items: tools, keys, devices
    (r"item/(ritual_(designer|diviner\w*|reader)|node_router|resonator|dungeon_tester|base_blood_lamp)$",
     device(E(v=170, s=0.45, floor=60, mx=180))),
    (r"item/\w*key$", ingot(GOLD, metal_mask="brass")),
    (r"item/(item_router_filter_\w+|component_frame_parts|spiritus_gauge)$", ingot(IRON, metal_mask="brass")),
    (r"item/training_bracelet$", ingot(SILVER)),
    (r"item/\w*teleposerfocus$", device(E(v=150, s=0.45, floor=50, mx=160), f0=GOLD, mask="brass")),
    (r"item/(blood|demon)_lantern$", device(E(v=180, s=0.35, white=240, floor=90, mx=220))),
    (r"item/(master_core\w*|furnacecell_primitive|\w+_(crystalline_)?resonator|\w+_hydration_cell|\w+_reverter)$",
     device(E(v=170, s=0.45, floor=50, mx=150), mask="brass", grain="mineral")),
    (r"item/(\w*book|ritual_ledger|experience_tome)$", "item_armor_leather"),
    (r"item/upgrade_tome$", "item_fabric"),
    # --- items: reagents, catalysts, monster drops
    (r"item/reagent", device(_REAGENT, f0=0, mask="all", grain="mineral", smooth=(90, 170))),
    (r"item/(\w+_catalyst|\w+_filling_agent|blight_whetstone|frozen_marrow_shard|permafrost_core|raw_crystal_shard)$",
     "item_gem"),
    (r"item/(weak_blood_shard|blood_pearl)$", glow_gem(140, v=170, s=0.55)),
    (r"item/(blight_marrow|hollow_gut|venomgland_sac|vitae_morsel|tainted_flesh|blood_sweat_and_tears|"
     r"(weak|strong)_tau|\w+_spawn_egg)$", "item_food"),
    (r"item/gore_clotted_fang$", S("item_food", smooth=(80, 145), blue=20)),
]


# ----------------------------------------------------------------- sanguine networks

def _crimson(v=120, floor=60, mx=200, white=240):
    return S("machine_tech_glow", emit=E(v=v, s=0.60, white=white, floor=floor, mx=mx))


_SANGUINE = [
    (r"block/color_stripes$", S("emissive_lamp", emit=E(v=110, s=0.55, floor=80, mx=210), **_FLAT)),
    (r"^block/", _crimson()),
    (r"item/wrench$", S("item_tool_metal", f0=IRON, emit=E(v=200, s=0.60, q=70, floor=40, mx=120))),
]


# ---------------------------------------------------------------------- dispatcher

def _compile(rules):
    return [(re.compile(pattern), spec) for pattern, spec in rules]


_RULES = {
    "mekanism": _compile(_MEKANISM),
    "mekanismgenerators": _compile(_GENERATORS),
    "appmek": _compile(_APPMEK),
    "neovitae": _compile(_NEOVITAE),
    "sanguine_networks": _compile(_SANGUINE),
}


def match(namespace, rel_path, kind):
    """(spec, source): source is "rule" or "default" (engine fallback)."""
    stem = rel_path.rsplit(".", 1)[0]
    if namespace == "mekanismtools":
        spec = _mek_tools(stem)
        if spec is not None:
            return spec, "rule"
    for pattern, spec in _RULES.get(namespace, ()):
        if pattern.search(stem):
            return spec, "rule"
    if namespace == "mekanism":
        spec = _mek_material(stem)
        if spec is not None:
            return spec, "rule"
        if kind == "block":  # every remaining Mekanism block face is machine casing
            return CASING, "rule"
    return engine.classify_default(namespace, rel_path, kind), "default"


def classify(namespace, rel_path, kind):
    if namespace not in NAMESPACES:
        return None
    spec, _ = match(namespace, rel_path, kind)
    if spec is SKIP:
        return None
    return dict(spec) if isinstance(spec, dict) else spec


# -------------------------------------------------------------------------- runner

def _namespaces_in(mods_dir):
    """Which of our namespaces the jars in ``mods_dir`` provide textures for."""
    found = set()
    if not os.path.isdir(mods_dir):
        return found
    for jar in os.listdir(mods_dir):
        if not jar.endswith(".jar"):
            continue
        with zipfile.ZipFile(os.path.join(mods_dir, jar)) as z:
            for name in z.namelist():
                parts = name.split("/", 3)
                if len(parts) == 4 and parts[0] == "assets" and parts[2] == "textures" and name.endswith(".png"):
                    if parts[1] in NAMESPACES and parts[3].startswith(("block/", "item/")):
                        found.add(parts[1])
    return found


def resolve_mods_dir(mods_dir=None):
    """An explicit directory, else the first of Prism / staged jars that has all six mods."""
    candidates = [mods_dir] if mods_dir else [*PRISM_MODS_DIRS, STAGED_MODS_DIR]
    for candidate in candidates:
        missing = set(NAMESPACES) - _namespaces_in(candidate)
        if not missing:
            return candidate
    raise FileNotFoundError(f"no mods directory with all of {NAMESPACES}; tried {candidates}, "
                            f"last one lacks {sorted(missing)}")


def run(output_dir="/tmp/vyx-pixlli-staging/neovitae_mekanism",
        contact_sheet_path="/tmp/vyx-pbr-samples/sheet_neovitae_mekanism.png", mods_dir=None):
    source = resolve_mods_dir(mods_dir)
    print(f"[pixlli:neovitae_mekanism] jars from {source}")
    previous = engine.MODS_DIR
    engine.MODS_DIR = source  # the engine reads this global when it collects sources
    try:
        summary = engine.process_domain("neovitae_mekanism", NAMESPACES, output_dir, classifier=classify,
                                        max_workers=2, contact_sheet_path=contact_sheet_path,
                                        contact_sheet_rows=48)
    finally:
        engine.MODS_DIR = previous
    count = summary["count"]
    generic = summary["presets"].get("item_generic", 0)
    summary["item_generic_pct"] = 100.0 * generic / count if count else 0.0
    print(f"  item_generic: {generic}/{count} ({summary['item_generic_pct']:.2f}%)")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mods-dir", help="directory holding the six mod jars")
    parser.add_argument("--out", default="/tmp/vyx-pixlli-staging/neovitae_mekanism")
    args = parser.parse_args()
    result = run(output_dir=args.out, mods_dir=args.mods_dir)
    sys.exit(1 if result["errors"] else 0)
