"""Material rules for the new engineering, tech and space mods (``tech_new`` domain).

Immersive Engineering, Ender IO, PneumaticCraft, the AE2 and Mekanism add-ons, Ad Astra
and the leftovers of the older tech mods. Shared materials are taken from
rules_tech_space (AE2, Stellaris) and rules_neovitae_mekanism (Mekanism) so the add-ons
match their base mod.

    VYX_MODS_DIR=... uv run --with pillow --with numpy --with scipy python scripts/pixlli/rules_tech_new.py

Rules are (regex, spec) lists searched against the path without ".png"; the first hit wins.
"""

from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pixlli_engine as engine  # noqa: E402
import rules_neovitae_mekanism as mk  # noqa: E402
from pixlli_engine import ALUMINUM, CHROME, COPPER, GOLD, IRON, LEAD, SILVER  # noqa: E402
from rules_neovitae_mekanism import (ACTIVE, AE2_DEVICE, AE2_TECH, CASING, DARK, DUST, LED, PLASTIC,  # noqa: E402
                                     POLISHED, SCREEN, SKIP, SOLAR, E, S, device, gem_ore, glow_gem, ingot,
                                     layer, mixed_item, ore, raw_block, raw_item)

NAMESPACES = [
    "immersiveengineering", "enderio", "eio_pressure_conduits", "eio_source_conduits", "pneumaticcraft",
    "appliedpneumatics", "mekmm", "mekanism_extras", "mekanismadditions", "mekanism_lasers", "mekanismaaa",
    "mekanismcovers", "mekanism_turrets", "moremekanismprocessing", "moremekasuitmodules", "extendedae",
    "megacells", "appliedas", "ad_astra", "ad_astra_giselle_addon", "tmted", "cyclopscore", "ae2", "mekanism",
    "computercraft", "oritech", "stellaris", "sophisticatedstorage", "sophisticatedbackpacks",
    "sophisticatedcore",
]


def force(spec):
    """Process a texture the engine would drop because its name says "overlay"."""
    spec = {"preset": spec} if isinstance(spec, str) else dict(spec)
    spec["force"] = True
    return spec


def with_(spec, **over):
    spec = {"preset": spec} if isinstance(spec, str) else dict(spec)
    return {**spec, **over}


# ------------------------------------------------------------------ shared materials

# No relief at all: tint layers, decals, shader paint drawn over another model.
_FLAT = mk._FLAT
# Connected-texture sheets: nearly flat so tile borders do not show.
_SEAM = dict(bevel=0.16, crevice=0.04, highlight=0.012, level=0.03, ao=10.0, pom_flat=True, corner=0.0,
             grain_normal=0.08, grain_color=0.025)

STEEL = "metal_iron"
STEEL_DARK = "metal_dark"
ALU = S("metal_silver", f0=ALUMINUM)
SILV = S("metal_silver", f0=SILVER)
COPP = "metal_copper"
BRASS_BLOCK = "metal_gold"
LEADM = S("metal_dark", f0=LEAD)
CHROMEM = "metal_chrome"
BRASS = "machine_brass"
TECH = "machine_tech_glow"

# Grey parts are metal, wood and paint stay matte.
NEUTRAL = S("machine_metal", metal_mask="neutral")
# Everything except brown wood is metal: held tools, engineering sheets with wooden parts.
TOOLSHEET = S("machine_metal", metal_mask="rust", merge=6, bevel=0.50, level=0.18, smooth=(105, 170))
# Compressed iron: dark forged steel.
PNC = S("metal_dark", metal_mask="rust", merge=7, smooth=(90, 145))
PLASTIC_BLOCK = S("terracotta", grain_normal=0.10, smooth=(120, 175))
PAINT_FLAT = S("item_potion", smooth=(105, 165), blue=0, **_FLAT)
METAL_FLAT = S("item_ingot_metal", f0=IRON, smooth=(120, 180), **_FLAT)
CLOTH_FLAT = S("item_fabric", **_FLAT)

PLANKS = "wood_planks"
PLANKS_V = S("wood_planks", seams=False, grain="wood_v", merge=7, bevel=0.62, level=0.40)
PANEL_WOOD = S("wood_planks", seams=False, merge=14)
# Treated-wood devices with grey iron fittings.
WOODDEV = S("wood_planks", seams=False, merge=11, f0=IRON, metal_mask="neutral")
CERAMIC = S("terracotta", smooth=(130, 195), f0=IRON, metal_mask="neutral")
CONCRETE = "terracotta"
FLUID = "fluid_water"
MOLTEN = "fluid_lava"
GLOW_FLUID = S("fluid_water", emit=E(v=110, s=0.30, floor=60, mx=170))
FRAMED_GLASS = S("glass", f0=IRON, metal_mask="neutral")


def lamp(v=170, s=0.35, white=232, floor=80, mx=220, **over):
    """Metal fitting whose bright or saturated part shines."""
    return S("machine_tech_glow", emit=E(v=v, s=s, white=white, floor=floor, mx=mx), **over)


def fire(base="brick", v=170, s=0.60, mx=230):
    """Masonry or metal with a lit firebox."""
    return with_(base, emit=E(v=v, s=s, floor=90, mx=mx))


def material_f0(name):
    for word, f0 in (("constantan", COPPER), ("electrum", GOLD), ("aluminum", ALUMINUM), ("copper", COPPER),
                     ("gold", GOLD), ("silver", SILVER), ("lead", LEAD), ("nickel", IRON), ("steel", IRON),
                     ("uranium", IRON), ("netherite", IRON), ("iron", IRON)):
        if word in name:
            return f0
    return IRON


_URAN = dict(emit=E(v=110, s=0.25, q=65, floor=30, mx=90))


# ------------------------------------------------------------ immersive engineering

def _ie_metal(m):
    """Storage block and sheetmetal by material word."""
    kind, mat = m["kind"], m["mat"]
    mat = re.sub(r"_(side|top)$", "", mat)
    paint = ("black", "blue", "brown", "cyan", "gray", "green", "light_blue", "light_gray", "lime", "magenta",
             "orange", "pink", "purple", "red", "white", "yellow")
    if mat in paint:  # painted corrugated steel
        return S("machine_metal", metal_mask="neutral" if "gray" in mat else "rust", smooth=(115, 175)) \
            if mat in ("gray", "light_gray") else S("terracotta", grain="brushed", grain_normal=0.10,
                                                     smooth=(115, 170), merge=6, bevel=0.5)
    if mat == "uranium":  # only the storage block is raw uranium; the sheet is painted
        return S("metal_dark", **(_URAN if kind == "storage" else {}))
    f0 = material_f0(mat)
    base = {ALUMINUM: ALU, SILVER: SILV, COPPER: COPP, GOLD: BRASS_BLOCK, LEAD: LEADM}.get(f0, STEEL)
    return base if kind == "storage" else with_(base, merge=11)  # wide tiles keep the corrugation whole


def _ie_item_metal(m):
    form, mat = m["form"], m["mat"]
    f0 = material_f0(mat)
    over = _URAN if mat == "uranium" else {}
    if form == "dust":
        if mat == "quartz":
            return "item_gem"
        return raw_item(f0, grain="fine", grain_normal=0.50, **over)
    if form == "raw":
        return raw_item(f0, **over)
    return ingot(f0, **over)


def _ie_wirecoil(m):
    name = m["name"]
    if name.endswith("_ins") or name == "structure_rope":
        return "item_fabric"
    return ingot({"copper": COPPER, "electrum": GOLD}.get(name, IRON), smooth=(105, 165))


def _ie_ore(m):
    host = "deepslate" if m["deep"] else None
    if m["mat"] == "uranium":
        return gem_ore(host, emit=E(v=120, s=0.30, floor=50, mx=170))
    return ore(material_f0(m["mat"]), host)


_IE = [
    # --- not drawn in the world
    (r"item/(fake_icon_\w+|white)$|^models/white$", SKIP),
    # --- shader paint layers (tinted, drawn over the tool or cart)
    (r"^item/(shaders|revolvers/shaders)/|^item/shader_(\d|bag|slot)$|^models/shaders/", METAL_FLAT),
    (r"^block/shaders/greyscale_fire$", layer(mx=200, floor=90)),
    (r"^block/shaders/", CLOTH_FLAT),
    # --- 3D sheets: held tools and contraptions
    (r"^item/revolvers/|^item/(chemthrower|drill_diesel|buzzsaw_diesel|railgun|powerpack|shield|skyhook)$",
     TOOLSHEET),
    (r"^item/drill_iron$|^item/drillhead_iron$", STEEL),
    (r"^item/drillhead_steel$", STEEL_DARK),
    (r"^item/toolbox$|^block/metal_decoration/toolbox$", S("machine_brass", metal_mask="brass")),
    (r"^models/glider$|^item/glider$", "item_fabric"),
    (r"^models/armor/faraday", S("item_armor_metal", f0=ALUMINUM, metal_mask="neutral")),
    (r"^models/armor/steel", S("item_armor_metal", f0=IRON, metal_mask="rust")),
    (r"^models/(connector|connector_hv|relay_hv|transformer|transformer_hv)$", CERAMIC),
    (r"^models/(wallmount_wood|watermill|windmill)$", PANEL_WOOD),
    (r"^models/windmill_advanced$", S("fabric_wool", merge=8)),
    (r"^models/blueprint_frame$|^block/multiblocks/autoworkbench_blueprint$", "item_fabric"),
    (r"earmuffs_overlay$", force(CLOTH_FLAT)),  # the dyeable layer
    (r"^models/earmuffs", "item_fabric"),
    (r"^models/", TOOLSHEET),
    # --- ores and metals
    (r"block/metal/(?P<deep>deepslate_)?ore_(?P<mat>\w+)$", _ie_ore),
    (r"block/metal/raw_(?P<mat>\w+)$", lambda m: raw_block(material_f0(m["mat"]),
                                                          **(_URAN if m["mat"] == "uranium" else {}))),
    (r"block/metal/(?P<kind>sheetmetal|storage)_(?P<mat>\w+)$", _ie_metal),
    # --- coils, scaffolding, signs
    (r"metal_decoration/coil_lv", COPP),
    (r"metal_decoration/coil_mv", BRASS_BLOCK),
    (r"metal_decoration/coil_hv", STEEL_DARK),
    (r"metal_decoration/sign/base_front$", PAINT_FLAT),
    (r"metal_decoration/sign/icon_", PAINT_FLAT),
    (r"wooden_top$", PLANKS),
    (r"metal_decoration/aluminum_", ALU),
    (r"metal_decoration/(steel_|metal_ladder|razor_wire|radiator|sign/base_back)", STEEL_DARK),
    (r"metal_decoration/cagelamp_on$", lamp(v=190, s=0.40)),
    (r"metal_decoration/lantern$", lamp(v=190, s=0.45)),
    (r"metal_decoration/redstone_engineering$", lamp(v=150, s=0.80, white=256)),
    (r"metal_decoration/resonanz_engineering$", lamp(v=150, s=0.80, white=256)),
    (r"metal_decoration/", with_(NEUTRAL, f0=IRON)),
    # --- metal devices
    (r"metal_device/capacitor_", WOODDEV),
    (r"metal_device/(electric_lantern_on|floodlight_on)$", lamp(v=180, s=0.30, white=225, metal_mask="neutral")),
    (r"metal_device/furnace_heater_active_overlay$", force(layer(mx=220, floor=120))),
    (r"metal_device/furnace_heater_overlay$", force(with_(STEEL_DARK, **_FLAT))),
    (r"metal_device/furnace_heater_active$", lamp(v=200, s=0.75, white=256)),
    (r"metal_device/(charging_station|cloche)$", TOOLSHEET),
    (r"metal_device/dynamo_side$", with_(COPP, metal_mask="rust", smooth=(90, 160))),
    (r"metal_device/(teslacoil|dynamo_front|electromagnet_top|thermoelectric_gen_top)", STEEL),
    (r"metal_device/", NEUTRAL),
    # --- connectors
    (r"connector/balloon$", "fabric_wool"),
    (r"connector/metal2_floodlight_glass$", "stained_glass"),
    (r"connector/(connector_(lv|mv|hv)|relay_(lv|mv))$", CERAMIC),
    (r"connector/relay_hv$", "stained_glass"),
    (r"connector/transformer|connector/(connector_structural|breaker|redstone_breaker|energy_meter)", NEUTRAL),
    (r"block/connector/", with_(NEUTRAL, f0=IRON)),
    # --- conveyors: rubber belts in iron frames
    (r"conveyor/casing_", STEEL_DARK),
    (r"conveyor/colour$", CLOTH_FLAT),
    (r"block/conveyor/", S("leather_hide", f0=IRON, metal_mask="neutral")),
    (r"block/fluid/(hot_metal)", MOLTEN),
    (r"block/fluid/", FLUID),
    (r"block/hemp/", "plant_cutout"),
    # --- multiblocks
    (r"multiblocks/(alloy_smelter|blast_furnace|coke_oven)_on$", fire()),
    (r"multiblocks/(alloy_smelter|blast_furnace|coke_oven)(_off|_side|_top|_bottom)?$", "brick"),
    (r"multiblocks/blast_furnace_advanced$", TOOLSHEET),
    (r"multiblocks/chunk_loader_paper$", "item_fabric"),
    (r"multiblocks/shelf_crate$", PANEL_WOOD),
    (r"multiblocks/shelf", WOODDEV),
    (r"multiblocks/blast_furnace_preheater$|multiblocks/(silo|tank|refinery|fermenter|bottling_machine|crusher|"
     r"bucket_wheel)$", with_(NEUTRAL, f0=IRON)),
    (r"block/multiblocks/", TOOLSHEET),
    # --- masonry and concrete
    (r"clinker_brick/quoin_overlay", force("brick")),
    (r"(clinker_brick|slag_brick|concrete_brick|hempcrete_brick|concrete_tile)/|"
     r"stone_decoration/(alloybrick|blastbrick|cokebrick|blastbrick_reinforced|concrete_brick_cracked|"
     r"hempcrete_brick_cracked|concrete_reinforced_tile)", "brick"),
    (r"stone_decoration/(grit_sand|slag_gravel)/", "sand_gravel"),
    (r"stone_decoration/coke$", S("obsidian", smooth=(60, 140))),
    (r"stone_decoration/(insulating_glass|slag_glass)$|block/panzerglass$", "stained_glass"),
    (r"block/window_glass$", FRAMED_GLASS),
    (r"stone_decoration/duroplast$", PLASTIC_BLOCK),
    (r"block/stone_decoration/", CONCRETE),
    (r"block/stripcurtain$", PLASTIC_BLOCK),
    (r"block/cushion$", "fabric_wool"),
    (r"block/wire$", S("metal_iron", **_SEAM)),
    # --- wood (creosote treated) and wooden devices
    (r"wooden_decoration/treated_wood_vertical$|treated_wood_packaged$", PLANKS_V),
    (r"wooden_decoration/treated_wood(_horizontal)?$|scaffolding_top$", PLANKS),
    (r"wooden_decoration/treated_(door|trapdoor)", WOODDEV),
    (r"wooden_decoration/sawdust$", "sand_gravel"),
    (r"wooden_decoration/fiberboard$", S("wood_stripped", grain="fine", smooth=(55, 100))),
    (r"wooden_decoration/post$", WOODDEV),
    (r"block/wooden_decoration/", PANEL_WOOD),
    (r"wooden_device/blueprint_roll$", "item_fabric"),
    (r"wooden_device/windmill", S("fabric_wool", merge=8)),
    (r"wooden_device/(watermill|wallmount|barrel_side|craftingtable|crate)", PANEL_WOOD),
    (r"wooden_device/(sorter|fluid_sorter)_", WOODDEV),
    (r"block/wooden_device/", WOODDEV),
    # --- items: metals
    (r"item/metal_(?P<form>ingot|nugget|plate|dust|raw)_(?P<mat>\w+)$", _ie_item_metal),
    (r"item/wirecoil_(?P<name>\w+)$", _ie_wirecoil),
    (r"item/material_wire_(?P<mat>\w+)$", lambda m: ingot(material_f0(m["mat"]))),
    (r"item/material_stick_treated$|item/material_(wooden_grip|waterwheel_segment|windmill_blade)$|"
     r"item/(door_treated\w*|sign_treated\w*)$", "item_wood"),
    (r"item/material_stick_(?P<mat>\w+)$", lambda m: ingot(material_f0(m["mat"]))),
    (r"item/(mold_\w+|material_component_iron|material_gunpart_\w+|door_steel|sign_steel\w*|sawblade\w*)$",
     ingot(IRON)),
    (r"item/material_component_steel$|item/revolver_speedloader$", ingot(IRON, smooth=(100, 165))),
    (r"item/sign_aluminum", ingot(ALUMINUM)),
    (r"item/(graphite_electrode|material_ingot_hop_graphite|material_plate_hop_graphite)$",
     S("item_generic", grain="brushed", smooth=(110, 175))),
    (r"item/(grindingdisk\w*)$", S("item_generic", grain="fine", grain_normal=0.5, smooth=(60, 110))),
    (r"item/rockcutter_blade$", "item_gem"),
    (r"item/rockcutter$", ingot(IRON)),
    # --- items: ammunition (brass casings, coloured shells)
    (r"item/bullet_(potion|flare)_layer$", PAINT_FLAT),
    (r"item/bullet_", S("item_ingot_metal", f0=GOLD, metal_mask="brass")),
    # --- items: tools and armour
    (r"item/armor_faraday", S("item_armor_metal", f0=ALUMINUM, metal_mask="neutral")),
    (r"item/armor_steel", S("item_armor_metal", f0=IRON)),
    (r"item/tool_sword_steel$", S("item_sword_metal", f0=IRON)),
    (r"item/tool_manual$", "item_armor_leather"),
    (r"item/tool_voltmeter$", S("item_ingot_metal", f0=GOLD, metal_mask="brass")),
    (r"item/tool_|item/toolupgrade_(revolver_bayonet|skyhook_mace)$",
     S("item_tool_metal", f0=IRON)),
    (r"item/toolupgrade_", mixed_item()),
    (r"item/(maneuver_gear|material_ersatz_leather)$", "item_armor_leather"),
    (r"item/(earmuffs\w*|material_hemp_\w+|material_windmill_sail|blueprint|banner_pattern_\w+|survey_tools|"
     r"maintenance_kit)$", "item_fabric"),
    (r"item/(fluid_containers_bottle_\w+|material_electron_tube|material_light_bulb|fluorescent_tube)$",
     "item_potion"),
    (r"item/material_dust_|item/(fertilizer|material_slag)$", DUST),
    (r"item/material_coal_coke$", S("item_generic", smooth=(80, 150))),
    (r"item/material_plate_duroplast$", PLASTIC),
    (r"item/seed_hemp$", "item_food"),
    (r"item/(material_circuit_board|logic_circuit|material_component_electronic\w*)$", mixed_item(GOLD)),
    (r"item/(minecart_\w+|robot_wolf|jerrycan|fluorescent_tube_rod|fluid_containers_bucket_\w+)$", mixed_item()),
]


# ------------------------------------------------------------------------- ender io

# Ender IO alloys, same in blocks, ingots, nuggets, grinding balls and gear.
_EIO_F0 = (("copper_alloy", COPPER), ("conductive_alloy", COPPER), ("redstone_alloy", COPPER),
           ("energetic_alloy", GOLD), ("vibrant_alloy", GOLD), ("pulsating_alloy", SILVER),
           ("end_steel", GOLD), ("dark_steel", IRON), ("soularium", GOLD), ("copper", COPPER), ("gold", GOLD),
           ("tin", ALUMINUM), ("iron", IRON))


def _eio_f0(name):
    return next((f for w, f in _EIO_F0 if w in name), IRON)


_EIO_DARK = S("metal_dark", smooth=(95, 150))
_EIO_ACTIVE = lamp(v=150, s=0.30, white=225, mx=200)
_EIO_EMBERS = lamp(v=100, s=0.65, white=256, mx=200)

_EIO = [
    (r"item/paint_overlay$|block/conduit_facade_overlay$", force(METAL_FLAT)),
    (r"^item/(empty_capacitor_slot|creative_tab_icon|item_conduit_\w+)$|^block/(item_conduit_(in|out)\w*|"
     r"tintable|travel_anchor_backdrop)$|^block/overlay/", SKIP),
    # --- armour and shield sheets
    (r"^models/armor/elytra$", "item_fabric"),
    (r"^models/armor/dark_steel", S("item_armor_metal", f0=IRON, smooth=(100, 165))),
    (r"^models/armor/end_steel", S("item_armor_metal", f0=GOLD, smooth=(100, 165))),
    # --- fluids
    (r"block/(glowstone|xp_juice)_(still|flowing)$", GLOW_FLUID),
    (r"_(still|flowing)$", FLUID),
    (r"block/vacuum_portal$", layer(mx=190, floor=60)),
    # --- conduits (in world)
    (r"block/conduit/redstone_active$", lamp(v=140, s=0.70, white=256, metal_mask="neutral")),
    (r"block/conduit(/|_box$|_connector$)", NEUTRAL),
    # --- connected capacitor banks and glass
    (r"block/ctm/(clear_glass|fused_quartz)/", S("glass", **_SEAM)),
    (r"block/(clear_glass|fused_quartz)$", "glass"),
    (r"block/ctm/|capacitor_additionals/(corner|side|small|full|1x1)", with_(_EIO_DARK, **_SEAM)),
    (r"capacitor_bank_bar_energy$", layer(mx=200, floor=100)),
    (r"capacitor_additionals/", with_(_EIO_DARK, **_FLAT)),
    (r"block/(fluid_tank|pressurized_fluid_tank)$", FRAMED_GLASS),
    # --- alloy blocks
    (r"block/(?P<mat>copper_alloy|conductive_alloy|redstone_alloy|energetic_alloy|vibrant_alloy|pulsating_alloy|"
     r"end_steel|soularium)_(block|pressure_plate|bars)$",
     lambda m: S("metal_iron", f0=_eio_f0(m["mat"]))),
    (r"block/(energetic|pulsating|vibrant)_(top|side)$",
     lambda m: S("metal_iron", f0=_eio_f0(m[1] + "_alloy"), grain_color=0.04)),
    (r"block/end_steel", S("metal_iron", f0=GOLD)),
    (r"block/dark_steel", _EIO_DARK),
    (r"block/glazed_nether_brick$", S("brick", smooth=(130, 200))),
    (r"block/reinforced_obsidian_block$", "obsidian"),
    (r"block/industrial_insulation$", "fabric_wool"),
    (r"block/(enderface|cloud_seed\w*)$", "stone"),
    (r"block/enchanter$", "item_fabric"),
    (r"block/(dish\d)$", STEEL),
    # --- machines
    (r"block/(stirling_generator|soul_engine|alloy_smelter)_front_active$", _EIO_EMBERS),
    (r"block/\w+_front_active$|block/block_detector_back_on$|block/dialing_device_button$|"
     r"block/powered_spawner_front_active$", _EIO_ACTIVE),
    (r"^block/", _EIO_DARK),
    # --- items: tools and gear
    (r"item/(dark|end)_steel_sword$", lambda m: S("item_sword_metal", f0=_eio_f0(m[1] + "_steel"))),
    (r"item/(dark|end)_steel_(axe|pickaxe|bow\w*|crook|hand|shears|treetap)",
     lambda m: S("item_tool_metal", f0=_eio_f0(m[1] + "_steel"))),
    (r"item/(dark|end)_steel_(helmet|chestplate|leggings|boots)$",
     lambda m: S("item_armor_metal", f0=_eio_f0(m[1] + "_steel"))),
    (r"item/yeta_wrench$", S("item_tool_metal", f0=IRON)),
    (r"item/(staff_of_\w+|rod_of_return|experience_rod|cold_fire_igniter)$", device(E(v=170, s=0.45, floor=60,
                                                                                    mx=180))),
    (r"item/(dark_steel_upgrade|item_dark_steel_upgrade)", mixed_item()),
    (r"item/(?P<mat>\w+?_(alloy|steel)|soularium|copper_alloy)_(ingot|nugget|grinding_ball)$",
     lambda m: ingot(_eio_f0(m["mat"]))),
    (r"item/(\w*gear|infinity_rod|enhanced_machine_parts|spare_keys)$",
     lambda m: ingot(GOLD if re.search("energized|vibrant|keys", m[1]) else IRON)),
    (r"item/(silicon|ingot_combustive_metal)$", ingot(IRON, smooth=(105, 170))),
    (r"item/powdered_(copper|gold|iron|tin)$",
     lambda m: raw_item(_eio_f0(m[1]), grain="fine", grain_normal=0.50)),
    (r"item/(powdered_(ender_pearl|lapis_lazuli|quartz)|\w+_powder(?<!soul_powder))$", "item_gem"),
    (r"item/(powdered_coal|powdered_obsidian|withering_powder|soul_powder|grains_of_infinity|"
     r"clayed_glowstone|confusing_powder|conduit_binder\w*|infinity_goop)$", DUST),
    (r"item/(weather|vibrant|ender|enticing|pulsating|prescient)_crystal$", glow_gem(120, v=190, s=0.20, q=75)),
    (r"item/(plant_matter_\w+|suspicious_seed|nutritious_stick|enderios|soiredne)$", "item_food"),
    (r"item/(soul_vial\w*|void_vial\w*)$", "item_potion"),
    (r"item/(glider\w*|location_printout)$", "item_fabric"),
    (r"item/death_pouch$", "item_armor_leather"),
    (r"item/(\w+_token)$", "item_generic"),
    (r"item/photovoltaic_", S("item_ingot_metal", f0=IRON, metal_mask="neutral", grain="none",
                              smooth=(180, 232))),
    (r"^item/", mixed_item()),  # filters, capacitors, conduit items, probes, charger gadgets
]


# ------------------------------------------------------------------- pneumaticcraft

_PNC = [
    (r"^render/", SKIP),  # laser beams, crosshair and blur sprites
    # --- armour sheets
    (r"armor/pneumatic_layer_\d_translucent$", "glass"),
    (r"armor/pneumatic_layer_\d_eyepiece$", S("item_gem", emit=E(v=170, s=0.45, floor=70, mx=190))),
    (r"^models/armor/", with_(PNC, preset="item_armor_metal", f0=IRON)),
    # --- machine model sheets
    (r"pnc_model/logistics_frame_", S("machine_metal", metal_mask="neutral", smooth=(110, 170))),
    (r"pnc_model/(advanced_air_compressor|air_compressor)_active$", fire(PNC, v=150, s=0.70)),
    (r"pnc_model/(flux_compressor_on|pneumatic_dynamo_on)$", lamp(v=190, s=0.60, white=256, f0=IRON,
                                                                  metal_mask="rust")),
    (r"pnc_model/(pressure_chamber_interface|creative_compressor|transfer_gadget_\w+)$",
     lamp(v=200, s=0.55, white=256, mx=170, metal_mask="rust")),
    (r"pnc_model/tag_workbench_", PLANKS),
    (r"pnc_model/heat_pipe(_end)?$", S("leather_hide", smooth=(50, 100))),
    (r"pnc_model/(solar_compressor)$", with_(PNC, smooth=(120, 200))),
    (r"^pnc_model/", PNC),
    # --- item model sheets (held tools)
    (r"^item/model/", S("machine_metal", metal_mask="neutral", merge=6, smooth=(100, 170))),
    # --- blocks
    (r"block/fluid/", FLUID),
    (r"block/aphorism_tile", S("stone", smooth=(120, 185), grain_normal=0.12, grain_color=0.03)),
    (r"block/plastic_brick_", S("brick", smooth=(125, 190), grain_normal=0.10, grain_color=0.03)),
    (r"block/thermal_lagging$", "fabric_wool"),
    (r"block/compressed_iron_block$|block/creative_compressed_iron_block$", S("metal_dark", metal_mask="rust")),
    (r"block/compressed_brick|block/reinforced_(brick|stone)\w*(_pillar\w*|_tile\w*|bricks\w*)?$",
     S("brick", smooth=(65, 140))),
    (r"block/compressed_stone", "stone"),
    (r"pressure_chamber/window", FRAMED_GLASS),
    (r"block/drone_interface_front_on$", lamp(v=170, s=0.45, white=256, f0=IRON, metal_mask="neutral")),
    (r"^block/", PNC),
    # --- items
    (r"item/pneumatic_(boots|chestplate|helmet|leggings)_(overlay(_\d)?)$", force(METAL_FLAT)),
    (r"item/pneumatic_helmet_eyepiece$", S("item_gem", emit=E(v=170, s=0.40, floor=70, mx=190))),
    (r"item/(compressed_iron|pneumatic)_(boots|chestplate|helmet|leggings)$",
     S("item_armor_metal", f0=IRON, smooth=(95, 160))),
    (r"item/upgrades/upgrade_frame_\d$", PAINT_FLAT),
    (r"item/upgrades/", PLASTIC),
    (r"item/memory_stick_layer", PAINT_FLAT),
    (r"item/drill_bit_diamond$", "item_gem"),
    (r"item/(drill_bit\w*|compressed_iron_gear|ingot_iron_compressed|turbine_\w+|pneumatic_cylinder|"
     r"air_canister\w*|reinforced_air_canister\w*|unassembled_netherite_drill_bit)$", ingot(IRON, smooth=(100, 170))),
    (r"item/copper_nugget$", ingot(COPPER)),
    (r"item/gun_ammo", S("item_ingot_metal", f0=IRON, metal_mask="neutral")),
    (r"item/(manometer|pressure_gauge)$", S("item_ingot_metal", f0=GOLD, metal_mask="brass")),
    (r"item/(amadron_tablet|gps\w*_tool|gps_area_tool|seismic_sensor|remote)$",
     device(E(v=190, s=0.45, floor=60, mx=170))),
    (r"item/network_components/", device(E(v=170, s=0.50, floor=50, mx=150))),
    (r"item/(solar_cell|solar_wafer)$", S("item_ingot_metal", f0=IRON, grain="none", smooth=(185, 235))),
    (r"item/(chips|cod_n_chips|\w*salmon_tempura|sourdough\w*|wheat_flour)$", "item_food"),
    (r"item/(glycerol)$", "item_potion"),
    (r"item/(bandage|manual)$", "item_fabric"),
    (r"item/(\w*pcb\w*|printed_circuit_board|module_expansion_card|programming_puzzle|plastic|capacitor|"
     r"transistor|pcb_blueprint|tag_filter|classify_filter|wip)$|item/programs/", PLASTIC),
    (r"^item/", mixed_item()),
]


# ------------------------------------------------------------- AE2 and its add-ons

# Screens and channel lines drawn over a part: white and saturated pixels shine.
_AE_SCREEN = S("emissive_lamp", smooth=(190, 232), emit=E(v=120, white=200, floor=80, mx=200), **_FLAT)
_AE_COVER = S("item_potion", smooth=(100, 160), blue=40, bevel=0.30, crevice=0.08, ao=18.0)
_AE_GLASS_CABLE = S("stained_glass", blue=0)


def _ae_part(name, path):
    if "/channels_" in path:
        return _AE_SCREEN
    if "cable/" in path:
        if "/glass/" in path:
            return _AE_GLASS_CABLE
        return _AE_COVER
    if re.search(r"(monitor_(bright|medium|dark_locked)|terminal_(bright|medium|dark)|monitor_(colored|light)|"
                 r"sides_status\w*)$", name) and name != "monitor_sides":
        return _AE_SCREEN
    if re.search(r"formation_plane|annihilation_plane(_on)?$|translucent_facade", name):
        return FRAMED_GLASS
    if name == "quartz_fiber":
        return "crystal_gem"
    if name == "p2p_tunnel_light":
        return "emissive_lamp"
    if name.startswith("pattern_provider") or name.startswith(("ex_pattern_provider", "mega_pattern_provider")):
        return BRASS
    if name.startswith("p2p_tunnel_"):
        return NEUTRAL
    return AE2_TECH if re.search(r"(_bus|interface|emitter|_on)$", name) else CASING


_AE2 = [
    (r"/(debug|unused)/|item/(debug_card|empty_slot_block)$", SKIP),
    (r"^part/(?P<p>.*)$", lambda m: _ae_part(m["p"].rsplit("/", 1)[-1], m.string)),
]

_EXTENDEDAE = [
    (r"^part/(?P<p>.*)$", lambda m: _ae_part(m["p"].rsplit("/", 1)[-1], m.string)),
    (r"block/(fishbig|mddyue)/", "fabric_wool"),
    (r"assembler_matrix/glass/", S("glass", **_SEAM)),
    (r"block/entro_block$|block/entro_cluster$|_entro_bud$", S("emissive_crystal",
                                                              emit=E(v=150, s=0.30, q=55, floor=40, mx=110))),
    (r"block/entro_budding", "crystal_gem"),
    (r"block/silicon_block$", STEEL_DARK),
    (r"block/(ex_)?pattern_provider|block/ex_pattern_provider", BRASS),
    (r"block/(wireless_connector|wireless_hub)/", AE2_TECH),
    (r"block/drive/", AE2_TECH),
    (r"(_on|frame_column_on|speed_core|pattern_core|crafter_core|/on)$", AE2_TECH),
    (r"^block/", CASING),
    (r"item/(concurrent_processor\w*)$", ingot(IRON, smooth=(120, 190))),
    (r"item/(entro_crystal|entro_seed|entro_shard|entro_dust)$", "item_gem"),
    (r"item/entro_ingot$", S("item_gem", facet=0.2, smooth=(150, 210))),
    (r"item/quartz_blend$", DUST),
    (r"item/package$", "item_fabric"),
    (r"item/(infinity_\w*cell\w*|void_cell)$", AE2_DEVICE),
    (r"item/(wireless_tool|wireless_ex_pat)$", AE2_DEVICE),
    (r"^item/", mixed_item()),
]

_MEGACELLS = [
    (r"_light$", _AE_SCREEN),
    (r"^part/(?P<p>.*)$", lambda m: _ae_part(m["p"].rsplit("/", 1)[-1], m.string)),
    (r"block/sky_bronze_block$", COPP),
    (r"block/sky_osmium_block$", CHROMEM),
    (r"block/sky_steel_block$", STEEL_DARK),
    (r"block/mega_pattern_provider", BRASS),
    (r"block/(mega_energy_cell|mega_emc_interface|mega_interface)|block/drive/|crafting/(\w+_storage|accelerator|"
     r"monitor)$", AE2_TECH),
    (r"^block/", CASING),
    (r"item/sky_bronze_ingot$", ingot(COPPER)),
    (r"item/sky_osmium_ingot$", ingot(CHROME)),
    (r"item/sky_steel_ingot$", ingot(IRON, smooth=(105, 165))),
    (r"item/(\w*processor\w*)$", ingot(IRON, smooth=(120, 190))),
    (r"item/(cell_component|storage_cell_side|portable_cell_side)|item/\w+_component$|item/(bulk_item_cell|"
     r"radioactive_chemical_cell)$", AE2_DEVICE),
    (r"^item/", mixed_item()),
]

_APPLIEDPNEUMATICS = [
    (r"item/led/", _AE_SCREEN),
    (r"^part/", CASING),
    (r"^block/", AE2_TECH),
    (r"item/(air_cell_shell|mega_air_cell_shell|portable_\w*housing)$", mixed_item()),
    (r"item/(air_cell_|portable_cell_side_)", AE2_DEVICE),
    (r"item/amadron_wireless_terminal$", AE2_DEVICE),
    (r"^item/", mixed_item()),
]

# Applied Astral Sorcery: white marble machines with gold trim around starlight.
_MARBLE_GOLD = S("machine_brass", metal_mask="brass", smooth=(110, 175))

_APPLIEDAS = [
    (r"block/\w+_glow(_tint)?(_steady)?$", layer(mx=200, floor=80)),
    (r"block/\w+_glass$", "glass"),
    (r"block/astral_fluix_cluster_|block/lumen_crystal_block$",
     S("emissive_crystal", emit=E(v=150, s=0.30, q=55, floor=40, mx=130))),
    (r"block/me_lumen_alchemy_array_starlight(_steady)?$", layer(mx=200, floor=80)),
    (r"^block/", _MARBLE_GOLD),
    (r"_led$", _AE_SCREEN),
    (r"item/astral_fluix_crystal$", glow_gem(120, v=190, s=0.30, q=75)),
    (r"item/(\w*processor\w*)$", ingot(IRON, smooth=(120, 190))),
    (r"item/(lumen_storage|starlight_acceleration_card)", AE2_DEVICE),
    (r"item/me_resonating_wand|item/constellation_core$", device(E(v=190, s=0.40, floor=60, mx=170), f0=GOLD)),
    (r"^item/", mixed_item()),
]


# ------------------------------------------------------------------ mekanism add-ons

_MEK_EXTRA_ITEMS = [
    (r"item/\w+_control_circuit$", device(E(v=185, s=0.50, q=65, floor=50, mx=160))),
    (r"item/\w+_tier_installer$", mixed_item()),
    (r"item/(upgrade_|module_|qio_drive_)", device(E(v=200, s=0.55, floor=60, mx=190))),
    (r"item/alloy_", S("item_ingot_metal", f0=IRON, emit=E(v=200, s=0.40, q=65, floor=40, mx=130))),
    (r"item/dust_radiance$", "item_magic_glow"),
    (r"item/enriched_(lead|osmium)$", lambda m: raw_item(LEAD if m[1] == "lead" else mk.OSMIUM)),
    (r"item/enriched_", glow_gem(120, v=190, s=0.30, q=75)),
    (r"item/(ingot|nugget)_(?P<mat>\w+)$", lambda m: ingot(SILVER if m["mat"] == "silver" else IRON)),
    (r"item/(dust|dirty_dust)_(?P<mat>\w+)$",
     lambda m: raw_item(SILVER if m["mat"] == "silver" else IRON, grain="fine", grain_normal=0.50)),
    (r"item/(clump|raw)_(?P<mat>\w+)$", lambda m: raw_item(SILVER if m["mat"] == "silver" else IRON)),
    (r"item/(shard|crystal)_(?P<mat>\w+)$",
     lambda m: ingot(SILVER if m["mat"] == "silver" else IRON, facet=0.40, smooth=(140, 200))),
]

_MEK_EXTRAS = [
    (r"block/(naquadah_ore|end_naquadah_ore)$",
     lambda m: ore(IRON, "endstone" if m[1].startswith("end") else None)),
    (r"block/block_naquadah$", STEEL_DARK),
    (r"block/block_raw_naquadah$", raw_block(IRON)),
    (r"block/\w+_induction_(cell|provider)$", lamp(v=190, s=0.45, white=256, mx=180, metal_mask="all", f0=IRON)),
    (r"naquadah_reactor_controller_on$", lamp(v=160, s=0.45, white=250, mx=220)),
    (r"block/models/chemical_tank_\w+_valve$", CASING),
    (r"block/models/radioactive_waste_barrel/", CASING),
    *_MEK_EXTRA_ITEMS,
]

_MEKMM = [
    (r"block/(deepslate_)?silver_ore$", lambda m: ore(SILVER, "deepslate" if m[1] else None)),
    (r"block/storage/silver$", SILV),
    (r"block/storage/raw_silver$", raw_block(SILVER)),
    (r"block/models/(author|modeler)_doll$", "fabric_wool"),
    (r"large_machine/(.*/)?screen_", SCREEN),
    (r"(light_on|laser_on)$", layer(mx=215, floor=100)),
    (r"coil_on$", lamp(v=170, s=0.25, white=235, mx=190)),
    (r"meters_(on|off)$", NEUTRAL),
    (r"block/(cnc_\w+/(front|side)_active|presser/(front|side)_active|recycler/front_active|"
     r"factory/(painting|pigment_extracting)/\w+_active)$", ACTIVE),
    (r"^block/", CASING),
    (r"item/connector_", mixed_item()),
    (r"item/uu_matter$", "item_magic_glow"),
    (r"item/empty_crystal$", "item_gem"),
    (r"item/reflector$", S("item_gem", facet=0.0, grain="none")),
    (r"item/enriched_silver$", raw_item(SILVER)),
    (r"item/scrap(_box)?$", raw_item(IRON)),
    (r"item/(advanced_electrolysis_core)$", mixed_item()),
    *_MEK_EXTRA_ITEMS,
]

_MEKADD = [
    (r"glow_panel$|plastic_glow_block$", S("emissive_lamp", smooth=(110, 170),
                                             emit=E(v=120, white=200, floor=90, mx=220))),
    (r"transparent_plastic_block$", "stained_glass"),
    (r"block/(plastic|reinforced_plastic|slick_plastic)", PLASTIC_BLOCK),
    (r"obsidian_tnt$", "obsidian"),
    (r"item/walkie_talkie", device(E(v=170, s=0.30, floor=60, mx=170))),
]


def _mekaaa(m):
    mat = m["mat"]
    if mat == "uranium":
        return gem_ore(None, emit=E(v=120, s=0.30, floor=50, mx=170))
    if mat == "fluorite":
        return gem_ore(None, emit=E(v=200, s=0.20, white=240, q=70, floor=40, mx=120))
    return ore(mk._METAL_F0[mat])


_MEKAAA = [(r"_(?P<mat>fluorite|lead|osmium|tin|uranium)_ore$", _mekaaa)]

_LASERS = [
    (r"block/cell/outer$", layer(mx=200, floor=80)),
    (r"block/interface_block/", layer(mx=170, floor=60)),
    (r"block/ore_generator/glass$", "glass"),
    (r"block/splitter/full$|block/\w*laser$", lamp(v=170, s=0.70, white=256, metal_mask="neutral", f0=IRON)),
    (r"^block/", CASING),
    (r"^item/", mixed_item()),
]

_TURRETS = [(r"electric_fence$", STEEL), (r"^block/", CASING)]
_COVERS = [(r"^block/", CASING)]
_PROCESSING = [(r"overlay", SKIP), (r"item/gem$", "item_gem"), (r"item/ingot$", ingot(IRON))]
_SUITMODS = [(r"^item/", device(E(v=200, s=0.55, floor=60, mx=190)))]

_MEKANISM = [
    (r"^block/overlay/|^item/empty$|_overlay$|_tint_layer$|_tint_led$", SKIP),
    (r"^models/armor/hazmat", "fabric_wool"),
]


# ------------------------------------------------------------------------- ad astra

_AA_F0 = (("aerolyte", GOLD), ("calorite", IRON), ("desh", COPPER), ("ostrum", CHROME), ("etrium", ALUMINUM),
          ("steel", IRON), ("netherite", IRON), ("iron", IRON), ("vesnium", IRON))


def _aa_f0(name):
    return next((f for w, f in _AA_F0 if w in name), IRON)


def _aa_metal(mat):
    f0 = _aa_f0(mat)
    return {GOLD: BRASS_BLOCK, COPPER: COPP, CHROME: CHROMEM, ALUMINUM: ALU}.get(f0, STEEL)


def _aa_ore(m):
    mat, host = m["mat"], "deepslate" if m["planet"] == "deepslate_" else None
    if mat in ("coal", "diamond", "lapis", "ice_shard", "cheese"):
        return gem_ore(host)
    f0 = {"gold": GOLD, "copper": COPPER, "iron": IRON}.get(mat) or _aa_f0(mat)
    return ore(f0, host)


_AA_GLOW_PILLAR = lamp(v=170, s=0.20, white=215, mx=210, metal_mask="all", f0=IRON)
_AA_ON = lamp(v=165, s=0.45, white=240, mx=215)
_AA_LAMP = S("machine_tech_glow", metal_mask="neutral", emit=E(v=150, s=0.35, white=222, floor=110, mx=240))
_AA_ICE_BRICK = S("brick", smooth=(150, 220), blue=180, mortar=False, merge=22)
_AA_BRICK = S("brick", merge=18)

_ADASTRA = [
    (r"^item/icons/|^block/ctm/empty$", SKIP),
    # --- ores on planet rock
    (r"block/(?P<planet>deepslate_|glacio_|mars_|mercury_|moon_|venus_)(?P<mat>\w+)_ore$", _aa_ore),
    # --- alien wood and plants
    (r"block/(aeronos|strophar|glacian)_planks$", PLANKS),
    (r"block/(aeronos|strophar|glacian)_(door_\w+|trapdoor|ladder)$", PANEL_WOOD),
    (r"block/stripped_glacian_log|_stem_inside$", "wood_stripped"),
    (r"block/(aeronos_stem|strophar_stem|glacian_log|glacian_log_top)$", "wood_log"),
    (r"(block|item)/(aeronos|strophar)_(cap|mushroom)$", "mushroom_organic"),
    (r"block/glacian_leaves$", "foliage_leaves"),
    (r"block/glacian_fur$", "fabric_wool"),
    (r"(item)/(aeronos|strophar|glacian)_door$", "item_wood"),
    # --- planet rock
    (r"block/cheese_block$", "mushroom_organic"),
    (r"block/(moon|mars)_sand$|block/venus_sand$", S("sand_gravel", merge=18, bevel=0.22, crevice=0.06)),
    (r"block/permafrost(_top)?$", S("ice_packed", bevel=0.55, level=0.28)),
    (r"block/(permafrost_(bricks|tiles)|(cracked|chiseled)_permafrost_bricks)$", _AA_ICE_BRICK),
    (r"block/(permafrost_pillar\w*|polished_permafrost)$", S("ice_packed", smooth=(170, 225))),
    (r"block/(chiseled|cracked)_\w+_bricks$|_stone_bricks$|_sandstone_bricks$", _AA_BRICK),
    (r"_cobblestone$|block/conglomerate$", "cobble"),
    (r"block/sky_stone$|block/moon_deepslate\w*$", "deepslate"),
    (r"block/infernal_spire_block", "netherrack"),
    (r"block/polished_|block/(glacio|mars|mercury|moon|venus)_pillar", S("stone", smooth=(75, 160),
                                                                        grain_normal=0.22)),
    (r"block/venus_sandstone$", S("stone", grain="fine", smooth=(40, 105))),
    (r"block/(glacio|mars|mercury|moon|venus)_stone$", "stone"),
    # --- lamps, flags, globes
    (r"block/lamp/", _AA_LAMP),
    (r"block/flag/", "fabric_wool"),
    (r"block/globe/", S("machine_brass", metal_mask="brass")),
    # --- connected factory panels
    (r"block/ctm/(?P<mat>\w+?)_factory_block/", lambda m: with_(_aa_metal(m["mat"]), **_SEAM)),
    # --- transmitters and doors
    (r"(block/pipe|item)/(?P<mat>desh|ostrum|steel)_(cable|fluid_pipe)", lambda m: _aa_metal(m["mat"])),
    (r"block/sliding_door/(airlock|reinforced_door)$", STEEL_DARK),
    (r"block/sliding_door/(?P<mat>\w+?)_sliding_door$", lambda m: _aa_metal(m["mat"])),
    # --- metal blocks
    (r"block/raw_(?P<mat>\w+)_block$", lambda m: raw_block(_aa_f0(m["mat"]))),
    (r"block/glowing_\w+_pillar", _AA_GLOW_PILLAR),
    (r"block/marked_iron_pillar", CASING),
    (r"block/encased_", STEEL_DARK),
    (r"block/(?P<mat>calorite|desh|etrium|ostrum|steel|iron)_(block|factory_block|panel|pillar\w*|plateblock|"
     r"plating|door_\w+|trapdoor)$", lambda m: _aa_metal(m["mat"])),
    # --- machines
    (r"_on$", _AA_ON),
    (r"block/energizer_side_(blue|green|orange|red|yellow)$", lamp(v=130, s=0.60, white=256, mx=190)),
    (r"block/(energizer_ring|gravity_normalizer|cryo_freezer)$", lamp(v=190, s=0.35, white=245, mx=180)),
    (r"block/solar_panel$", SOLAR),
    (r"block/nasa_workbench$", TOOLSHEET),
    (r"block/(vent|vent_back)$", STEEL_DARK),
    (r"^block/", CASING),
    # --- items: space suits
    (r"item/armor/aerolyte", S("item_armor_metal", f0=GOLD, smooth=(100, 175))),
    (r"item/(space_suit|space_pants)$", S("item_fabric", smooth=(80, 140))),
    (r"item/space_helmet$", S("item_potion", smooth=(180, 232), blue=0)),
    (r"item/space_boots$", "item_armor_leather"),
    (r"item/(netherite_space|jet_suit|aerolyte_space)", lambda m: S("item_armor_metal", f0=_aa_f0(m.string))),
    # --- items
    (r"item/(\w+_bucket)$", mixed_item()),
    (r"item/raw_(?P<mat>\w+)$", lambda m: raw_item(_aa_f0(m["mat"]))),
    (r"item/cheese$", "item_food"),
    (r"item/ice_shard$", "item_gem"),
    (r"item/(hammer|wrench)$", S("item_tool_metal", f0=IRON)),
    (r"item/zip_gun$", TOOLSHEET),
    (r"item/wheel$", S("item_armor_leather", f0=IRON, metal_mask="neutral")),
    (r"item/(astrodux|space_painting)$", "item_fabric"),
    (r"item/photovoltaic_", S("item_ingot_metal", f0=IRON, grain="none", smooth=(185, 235))),
    (r"item/(etrionic_\w+|ti-69/ti_69)$", device(E(v=185, s=0.45, floor=60, mx=180))),
    (r"item/advanced_visor$", S("item_gem", facet=0.0, grain="none", f0=GOLD)),
    (r"item/(gas_tank|large_gas_tank|oxygen_gear|fan|engine_frame|rocket_\w+)$", mixed_item()),
    (r"^item/", lambda m: ingot(_aa_f0(m.string))),  # ingots, nuggets, plates, rods, engines, tanks, doors
]

_GISELLE = [
    (r"block/tile_surface$", SKIP),
    (r"^block/", CASING),
    (r"item/pneumatic_", PLASTIC),
    (r"item/module_", device(E(v=170, s=0.45, floor=60, mx=170))),
    (r"^item/", mixed_item()),
]


# ------------------------------------------------------------- leftovers and small

_STELLARIS = [
    (r"block/flag/flag_overlay$", force(CLOTH_FLAT)),
    (r"block/fluids/", force(FLUID)),
    (r"item/spacesuit_\w+_overlay$", force(S("item_armor_metal", f0=IRON, metal_mask="neutral", **_FLAT))),
    (r"models/armor/jetsuit", S("item_armor_metal", f0=IRON)),
    (r"models/armor/spacesuit\w*_overlay$", force(S("item_armor_metal", f0=IRON, metal_mask="neutral", **_FLAT))),
    (r"models/armor/spacesuit", S("item_fabric", smooth=(80, 140))),
]

_COMPUTERCRAFT = [(r"block/turtle_\w*overlay", force(S("item_fabric", grain_normal=0.3)))]

_SOPHISTICATED = [
    (r"^item/|backpack_display_item_anchor$", SKIP),  # empty GUI slot icons, debug tool
    (r"overlay", force(with_(STEEL_DARK, **_FLAT))),
]

_TMTED = [
    (r"^block/", FLUID),
    (r"item/steel_knife$", S("item_sword_metal", f0=IRON)),
    (r"item/wheat_flour$", "item_food"),
    (r"item/wodka_bottle$", "item_potion"),
]


def _compile(rules):
    return [(re.compile(p), spec) for p, spec in rules]


_RULES = {ns: _compile(rules) for ns, rules in {
    "immersiveengineering": _IE,
    "enderio": _EIO,
    "eio_pressure_conduits": [(r"^block/", NEUTRAL)],
    "eio_source_conduits": [(r"^block/", NEUTRAL)],
    "pneumaticcraft": _PNC,
    "appliedpneumatics": _APPLIEDPNEUMATICS,
    "ae2": _AE2,
    "extendedae": _EXTENDEDAE,
    "megacells": _MEGACELLS,
    "appliedas": _APPLIEDAS,
    "mekanism": _MEKANISM,
    "mekanism_extras": _MEK_EXTRAS,
    "mekmm": _MEKMM,
    "mekanismadditions": _MEKADD,
    "mekanismaaa": _MEKAAA,
    "mekanism_lasers": _LASERS,
    "mekanism_turrets": _TURRETS,
    "mekanismcovers": _COVERS,
    "moremekanismprocessing": _PROCESSING,
    "moremekasuitmodules": _SUITMODS,
    "ad_astra": _ADASTRA,
    "ad_astra_giselle_addon": _GISELLE,
    "stellaris": _STELLARIS,
    "computercraft": _COMPUTERCRAFT,
    "sophisticatedstorage": _SOPHISTICATED,
    "sophisticatedbackpacks": _SOPHISTICATED,
    "sophisticatedcore": _SOPHISTICATED,
    "tmted": _TMTED,
    "cyclopscore": [(r"/empty$", SKIP)],
}.items()}

# Add-on block faces without a rule of their own follow Mekanism's (LED layers, bins, factories, casing).
_MEK_FAMILY = ("mekanism", "mekanism_extras", "mekanismadditions")

fallbacks: list[str] = []  # textures that reached the engine's name guess


def classify(namespace, rel_path, kind):
    """``rel_path`` is relative to textures/, e.g. "block/metal/storage_steel.png"."""
    if namespace not in NAMESPACES:
        return None
    stem = rel_path.rsplit(".", 1)[0]
    for pattern, spec in _RULES.get(namespace, ()):
        m = pattern.search(stem)
        if m:
            if callable(spec):
                spec = spec(m)
            break
    else:
        if namespace in _MEK_FAMILY and kind == "block":
            spec, _ = mk.match("mekanism", rel_path, kind)
        else:
            fallbacks.append(f"{namespace}:{stem}")
            spec = engine.classify_default(namespace, rel_path, kind)
    if spec is SKIP:
        return None
    return dict(spec) if isinstance(spec, dict) else spec


def run(output_dir=os.path.expanduser("~/.cache/vyx-pixlli/staging/tech_new"), max_workers=3,
        contact_sheet_path=None):
    return engine.process_domain("tech_new", NAMESPACES, output_dir, classifier=classify,
                                 max_workers=max_workers, contact_sheet_path=contact_sheet_path,
                                 contact_sheet_rows=40)


if __name__ == "__main__":
    summary = run()
    print(f"  name-guess fallbacks: {len(fallbacks)}")
    for entry in fallbacks:
        print("   ", entry)
    sys.exit(1 if summary["errors"] else 0)
