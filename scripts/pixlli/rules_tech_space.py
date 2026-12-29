"""Material rules for the tech, engineering and space mods (``tech_space`` domain).

Every rule was written against the real texture names (and, where the name is
ambiguous, the art) of the jars in the Vyx-Craft instance.

    /tmp/vyx-pbr-venv/bin/python scripts/pixlli/rules_tech_space.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pixlli_engine as engine  # noqa: E402
from pixlli_engine import IRON, GOLD, ALUMINUM, CHROME, COPPER, PLATINUM, SILVER  # noqa: E402

NAMESPACES = ['create', 'create_thaumaturgy', 'oritech', 'ae2', 'ae2wtlib', 'powah', 'stellaris',
              'draconicevolution', 'computercraft', 'hostilenetworks', 'pipez', 'arseng', 'ars_creo',
              'immersive_aircraft', 'immersive_machinery', 'man_of_many_planes']


# ------------------------------------------------------------------- spec helpers

def S(preset, **over):
    return {"preset": preset, **over} if over else preset


def E(v=150, s=0.0, white=236, q=50, floor=70, mx=230):
    return dict(v=v, s=s, white=white, q=q, floor=floor, max=mx)


def has(name, *words):
    return any(w in name for w in words)


# AE2 shells are near-white: the engine's "white pixels glow" rule must be off (white=256).
AE2_TECH = S("machine_tech_glow", emit=E(v=165, s=0.45, white=256, q=40, floor=80, mx=200))
AE2_DEVICE = S("item_magic_glow", f0=IRON, metal_mask="neutral",
               emit=E(v=150, s=0.45, white=256, q=50, floor=60, mx=180))
# Powah tier dots are small and dim (val ~150): glow on any saturated colour, never on the grey shell.
POWAH_TECH = S("machine_tech_glow", emit=E(v=100, s=0.55, white=256, q=0, floor=80, mx=180))
# Emissive overlay layers (indicator lights, glow masks): every visible pixel glows.
GLOW_LAYER = S("emissive_lamp", emit=E(v=60, white=200, q=0, floor=110, mx=235))
# Small saturated indicator lamp on an otherwise unlit machine texture.
LED = E(v=150, s=0.82, white=256, q=0, floor=90, mx=220)

CASING = "machine_metal"    # grey frames metallic, wood/paint matte
BRASS = "machine_brass"     # warm brass 231 + grey steel 230, dark wood matte
TECH = "machine_tech_glow"
# Coloured metal frame around a brown wood core: everything that is not brown is metal.
FRAME = S("machine_metal", metal_mask="rust")


def glass(**over):
    return S("glass", **over)


def raw_metal(f0):
    return S("metal_iron", f0=f0, grain="mineral", grain_normal=0.45, facet=0.30, smooth=(105, 165))


def ore(f0, host=None):
    spec = {"preset": "ore_metal", "f0": f0}
    if host:
        spec["host"] = host
    return spec


def gem_ore(host=None, glow=False, mx=170):
    spec = {"preset": "ore_gem"}
    if host:
        spec["host"] = host
    if glow:
        spec["emit"] = E(v=120, s=0.30, white=225, q=35, floor=45, mx=mx)
    return spec


def crystal(mx=200):
    return "emissive_crystal" if mx == 200 else S("emissive_crystal", emit=E(v=130, s=0.25, white=220, q=45,
                                                                             floor=40, mx=mx))


def ingot(f0, **over):
    return S("item_ingot_metal", f0=f0, **over)


def raw_item(f0):
    return S("item_ingot_metal", f0=f0, grain="mineral", smooth=(100, 160))


def mixed_item(f0=IRON):
    """Item with a grey metal body and coloured (painted or plastic) details."""
    return S("item_ingot_metal", f0=f0, metal_mask="neutral")


def device_item(f0=IRON):
    """Metal gadget with glowing coloured parts (cells, batteries, modules)."""
    return S("item_magic_glow", f0=f0, metal_mask="neutral")


def glow_gem(mx=170):
    return S("item_gem", emit=E(v=130, s=0.30, white=232, q=45, floor=45, mx=mx))


NONMETAL_DUST = S("item_generic", grain="fine", grain_normal=0.35, smooth=(60, 120))


# -------------------------------------------------------------------------- create

_CREATE_BRASS = ("content_observer", "smart_observer", "mechanical_arm", "clockwork_bearing", "crafter",
                 "sequenced_gearshift", "rotation_speed_controller", "gauge", "flywheel", "elevator",
                 "factory_panel", "stock_", "signal_box", "station", "threshold_switch", "redstone_requester",
                 "redstone_bridge", "link_", "placard", "desk_bell", "controls", "schematicannon",
                 "portable_storage_interface", "contact_", "analog_lever", "cam_linkage")
_CREATE_COPPER = ("fluid_tank", "fluid_valve", "pipes", "encased_pipe", "smart_pipe", "pump", "spout", "engine",
                  "item_drain", "valve_", "portable_fluid_interface", "fluid_chute")


def _metal_prefix(name):
    if name.startswith("brass"):
        return BRASS
    if name.startswith("copper"):
        return "metal_copper"
    if name.startswith("andesite"):
        return CASING
    return None


def _create_block(name, sub):
    if "stone_types" in sub:
        if has(name, "_brick", "_bond", "_basketweave", "_herring"):
            return "brick"
        if has(name, "_polished", "_pillar", "_indented"):
            return S("stone", smooth=(70, 155), grain_normal=0.22)
        return "stone"
    if sub == "palettes":
        if has(name, "iron_window"):
            if "pane_top" in name:
                return "metal_iron"
            return glass(f0=IRON, metal_mask="neutral")
        if has(name, "window", "glass"):
            return "glass"
        if "rose_quartz" in name:
            return "crystal_gem"
        if name == "limesand":
            return "sand_gravel"
        if name in ("mossy", "overgrown"):
            return "plant_cutout"
        return "cobble"
    if sub == "copper":
        if name.startswith("oxidized"):  # patina is a dielectric crust, not bare metal
            return S("terracotta", grain="mineral", smooth=(60, 115))
        if name.startswith("weathered"):
            return S("metal_copper", grain="mineral", smooth=(90, 140))
        return "metal_copper"
    if sub == "belt":
        if name.endswith("_belt_casing"):
            return _metal_prefix(name) or CASING
        return "leather_hide"
    if sub == "seat":
        return "wood_planks" if name == "bottom" else "fabric_wool"
    if sub == "sail":
        return "wood_planks" if name == "frame" else "fabric_wool"
    if sub == "table_cloth":
        if name in ("andesite", "brass", "copper"):
            return _metal_prefix(name)
        return "wood_planks" if name == "price_tag" else "fabric_wool"
    if sub == "post_box":
        return "wood_planks"
    if sub == "valve_handle":
        return "metal_copper" if name.endswith("copper") else CASING
    if sub in ("toolbox", "vault"):
        return CASING
    if sub == "diodes" or sub.startswith("diodes/"):
        return S(BRASS, emit=LED) if has(name, "powered", "powering") else BRASS
    if sub == "indicator":
        return S("emissive_lamp", emit=LED)
    if sub == "threshold_switch":
        return S(BRASS, emit=LED)
    if sub == "bogey":
        if name.startswith("belt"):
            return "leather_hide"
        return {"top": "wood_planks"}.get(name, CASING)
    if sub in ("bars", "funnel", "tunnel", "scaffold"):
        if name.startswith("funnel"):  # flap/back pieces shared by all funnels
            return "leather_hide"
        if name.endswith("_window"):
            return glass()
        return _metal_prefix(name) or CASING

    # --- plain block/ textures ------------------------------------------------
    if name.endswith("zinc_ore"):
        return ore(ALUMINUM, "deepslate" if "deepslate" in name else None)
    if name == "zinc_block":
        return S("metal_silver", f0=ALUMINUM)
    if name == "raw_zinc_block":
        return raw_metal(ALUMINUM)
    if name == "brass_block":
        return "metal_brass"
    if name == "andesite_block":
        return S("metal_iron", grain="mineral", smooth=(90, 145))
    if name.startswith("industrial_iron"):
        return "metal_iron"
    if name.startswith("weathered_iron"):
        return S("metal_dark", grain="mineral", grain_normal=0.40, smooth=(85, 140))
    if has(name, "dark_metal", "shadow_steel", "netherite", "railway_casing", "flap_display"):
        return "metal_dark"
    if name == "refined_radiance_block":
        return "emissive_lamp"
    if name.startswith("refined_radiance"):
        return "metal_silver"
    if name.startswith("creative"):
        return glass() if "window" in name else FRAME
    if "cardboard" in name:
        return S("fabric_wool", grain="mineral", grain_normal=0.30, smooth=(50, 90))
    if name.startswith("blaze"):
        if "brazier" in name:
            return "metal_dark"
        if name == "blaze_inert":
            return S("emissive_fire", emit=E(v=150, s=0.25, white=220, q=45, floor=60, mx=140))
        return "emissive_fire"
    if name.startswith("rose_quartz_lamp"):
        if name.endswith("powered"):
            return "emissive_crystal"
        return crystal(90) if name.endswith("dim") else "crystal_gem"
    if name == "nixie_tube":
        return S("emissive_lamp", emit=E(v=115, s=0.15, white=225, q=35, floor=80, mx=210))
    if name.startswith("signal_glow"):
        return GLOW_LAYER
    if name == "experience_block":
        return "emissive_crystal"
    if name in ("cogwheel", "large_cogwheel") or name.startswith(("crate_", "schematic_table", "clipboard_model",
                                                                  "cuckoo", "bracket_wooden", "bracket_plate_wooden",
                                                                  "bell_frame", "train_observer")):
        return "wood_planks"
    if name in ("cogwheel_axis", "smooth_dark_log_top"):
        return "wood_log"
    if name.startswith("waterwheel"):
        return "metal_iron"
    if has(name, "_encased_cogwheel", "_gearbox"):
        return _metal_prefix(name) or CASING
    if has(name, "glass_door", "glass_fluid_pipe", "_window") or name == "symmetry_mirror":
        return glass()
    if name in ("net", "pulley_rope", "rope_pulley_coil", "rope_pulley_coil_scroll"):
        return "fabric_wool"
    if "belt_cover" in name:
        return _metal_prefix(name) or CASING
    if name.startswith(("boiler_gauge", "froggles", "whistle_")):
        return BRASS
    if name.startswith("ladder_"):
        return _metal_prefix(name[len("ladder_"):]) or CASING
    if name == "hose_pulley":
        return "metal_copper"
    if name.startswith("belt") or has(name, "_belt", "hose_pulley_coil", "elevator_pulley_coil", "packager_iris"):
        return "leather_hide"
    if name == "hose":
        return "leather_hide"
    if name == "millstone" or name == "crushing_wheel_insert":
        return "stone"
    if has(name, "crushing_wheel_plates", "fan_blades", "saw", "roller_metal") and "mechanical_saw" not in name:
        return "metal_iron"
    if name in ("bell", "bell_anim", "whistle"):
        return "metal_brass"
    if name.startswith("portal_track"):
        return S(CASING, emit=E(v=180, s=0.20, white=240, q=65, floor=70, mx=200))

    powered = "unpowered" not in name and (name.endswith("_on") or has(name, "_powered"))
    prefix = _metal_prefix(name)
    if name.startswith(("train_door", "train_trapdoor", "train_controller")) or name.startswith("chute_smart"):
        prefix = BRASS
    if prefix is None and has(name, *_CREATE_COPPER):
        prefix = "metal_copper"
    if prefix is None and name.startswith(_CREATE_BRASS):
        prefix = BRASS
    prefix = prefix or CASING
    return S(prefix, emit=LED) if powered else prefix


def _create_item(name, sub):
    if sub == "package" or name.startswith("cardboard") and not name.startswith("cardboard_sword"):
        return "item_fabric"
    if name.startswith("cardboard_sword"):
        return "item_wood"
    if has(name, "diving_"):
        return S("item_armor_metal", f0=COPPER if name.startswith("copper") else IRON)
    metals = (("zinc", ALUMINUM), ("copper", COPPER), ("brass", GOLD), ("golden", GOLD), ("gold", GOLD),
              ("aluminum", ALUMINUM), ("nickel", IRON), ("lead", engine.LEAD), ("osmium", IRON),
              ("platinum", PLATINUM), ("quicksilver", SILVER), ("silver", SILVER), ("tin", ALUMINUM),
              ("iron", IRON), ("uranium", IRON))
    if name.startswith(("crushed_raw_", "raw_")):
        return raw_item(next(f for w, f in metals if w in name))
    if name == "lapis_sheet" or has(name, "rose_quartz"):
        return "item_gem"
    if name == "glass_door":
        return S("item_gem", facet=0.0, grain="none")
    if name.endswith("_bucket"):
        return mixed_item()
    if name in ("chromatic_compound_0", "chromatic_compound_1", "chromatic_compound_2", "refined_radiance",
                "blaze_cake", "creative_blaze_cake", "experience_nugget"):
        return "item_magic_glow"
    if name == "electron_tube":
        return device_item(COPPER)
    if has(name, "apple", "berries", "bar_of_chocolate", "blaze_cake_base", "dough", "flour", "roll", "pulp",
           "tree_fertilizer"):
        return "item_food"
    if has(name, "builders_tea", "antioxidant", "super_glue"):
        return "item_potion"
    if name == "powdered_obsidian":
        return NONMETAL_DUST
    if name == "unprocessed_obsidian_sheet":
        return S("item_gem", smooth=(120, 185))
    if has(name, "schematic", "schedule", "shopping_list", "filter", "blueprint", "clipboard", "sand_paper"):
        return "item_fabric"
    if name == "extendo_grip":
        return "item_tool_wood"
    if name in ("wrench", "potato_cannon"):
        return S("item_tool_metal", f0=GOLD if name == "wrench" else COPPER)
    if has(name, "mechanism", "goggles", "brass", "golden"):
        return ingot(GOLD)
    if has(name, "linked_controller", "contraption"):
        return mixed_item()
    for word, f0 in metals:
        if word in name:
            return ingot(f0)
    if name == "andesite_alloy" or name == "andesite_door":
        return ingot(IRON, smooth=(95, 150), grain="mineral")
    return ingot(IRON)  # couplings, tracks, propeller, whisk, shadow steel, sturdy sheet, circuits


# -------------------------------------------------------------- create_thaumaturgy

def _thaumaturgy_block(name, sub):
    if sub == "fluid":
        if "quicksilver" in name:
            return S("fluid_water", f0=SILVER)
        return S("fluid_water", emit=E(v=170, s=0.20, white=240, q=60, floor=40, mx=130))
    if sub == "funnel_mirror":
        return "leather_hide" if name == "flap" else BRASS
    if sub == "machine":
        if name.startswith("node_dynamo_crystal") or name == "arcane_projector_lit":
            return "emissive_crystal"
        if name.endswith("_glow"):
            return GLOW_LAYER
        if has(name, "_off", "_idle") or name.endswith(("_ports", "_turbine", "_projector")):
            return CASING
        return TECH
    if name == "jar_mouth" or has(name, "tank_glass", "_window"):
        return glass()
    if has(name, "gyroscopic", "difference_engine"):
        return BRASS
    if name.startswith("ignis_burner"):
        if "heated" in name:  # covers heated and superheated: flames are blue or orange
            return S(BRASS, emit=E(v=200, s=0.70, white=256, q=0, floor=120, mx=240))
        return BRASS
    if name.startswith("arcane_assembler_side"):
        return S(BRASS, emit=E(v=205, s=0.15, white=246, q=85, floor=80, mx=200)) if name.endswith("_on") else BRASS
    if name.startswith("arcane_assembler_top"):
        return S(TECH, emit=E(v=180, s=0.0, white=225, q=50, floor=80, mx=210)) if name.endswith("_on") else FRAME
    if name == "infernal_crusher_insert_on":
        return TECH
    if name.startswith("infernal_crusher"):
        return "metal_dark"
    if name.startswith("pressure_crucible"):
        return "metal_dark"
    if name.startswith("warded_tank"):
        return S("metal_iron", grain="mineral", smooth=(100, 160))
    return FRAME  # arcane casing, thaumium drill, warded pipes, relief valve, frogports


def _thaumaturgy_item(name, sub):
    if name.startswith("arcane_formula"):
        return "item_fabric"
    if name.startswith("seal_"):
        return S("item_ingot_metal", f0=GOLD, metal_mask="brass")
    if "mechanism" in name:
        return ingot(GOLD)
    if name == "flux_syringe_blade":
        return S("item_sword_metal", f0=IRON)
    return "item_magic_glow"


# ------------------------------------------------------------------------- oritech

_ORI_F0 = (("adamant", IRON), ("biosteel", IRON), ("duratium", IRON), ("electrum", GOLD), ("nickel", IRON),
           ("platinum", PLATINUM), ("steel", IRON), ("prometheum", IRON), ("promethium", IRON),
           ("copper", COPPER), ("gold", GOLD), ("iron", IRON))
_ORI_HOT = ("energite", "fluxite", "enderic", "plutonium", "uranium", "overcharged")


def _ori_f0(name):
    return next((f for w, f in _ORI_F0 if w in name), None)


def _oritech_block(name, sub):
    if sub == "fluid":
        return "fluid_lava" if has(name, "molten", "plasma") else "fluid_water"
    if sub.startswith("models"):
        if "glowmask" in name:
            return GLOW_LAYER
        if sub == "models/colored":  # paint jobs: saturated paint must not glow
            return CASING
        return S(TECH, emit=E(v=190, s=0.60, white=245, q=88, floor=70, mx=200))
    if sub == "industrial_glass_block":
        return glass()
    if sub == "carbon_plating_block":
        return "metal_dark"
    if sub in ("iron_plating_block", "machine_plating_block", "nickel_plating_block"):
        return "metal_iron"
    if sub == "reactor_wall":
        return "metal_dark"
    if sub == "capacitor_ctm":
        return CASING

    if name.endswith("_ore"):
        host = "deepslate" if "deepslate" in name else "endstone" if "endstone" in name else None
        if "uranium" in name:
            return gem_ore(host, glow=True)
        return ore(_ori_f0(name) or IRON, host)
    if name.startswith("resource_node_"):
        kind = name[len("resource_node_"):]
        if kind == "uranium":
            return gem_ore(glow=True)
        if kind == "redstone":
            return gem_ore(glow=True, mx=110)
        return ore(_ori_f0(kind)) if _ori_f0(kind) else gem_ore()
    if name in ("energite_block", "fluxite_block", "uranium_crystal"):
        return "emissive_crystal"
    if name in ("uranium_dust_block", "raw_uranium_block"):
        return crystal(130)
    if name.startswith("raw_"):
        return raw_metal(_ori_f0(name) or IRON)
    if name in ("silicon_block", "duratium_block", "spawner_cage_block"):
        return "metal_dark"
    if name == "platinum_block":
        return S("metal_chrome", f0=PLATINUM)
    if name == "electrum_block":
        return "metal_gold"
    if name in ("adamant_block", "biosteel_block", "nickel_block", "steel_block"):
        return "metal_iron"
    if name == "biomass_block":
        return "mushroom_organic"
    if name == "fertilizer_block":
        return "soil_dirt"
    if name.startswith("plastic_block"):
        return S("terracotta", grain_normal=0.10, smooth=(120, 175))
    if name in ("ceiling_light", "black_hole_block") or name.endswith("indicator_block"):
        return "emissive_lamp"
    if name.startswith("wither_crop"):
        return "plant_cutout"
    if name.startswith("machine_core_"):
        return TECH
    if "_addon" in name:
        return TECH if name.endswith(("_on", "_powered")) else CASING
    if name == "machine_extender" or name == "tech_lever_on":
        return TECH
    if name == "superconductor":
        return TECH
    if has(name, "pipe", "duct", "beam", "girder", "gantry", "trunk", "pole", "frame", "nuke", "motor"):
        return CASING
    if name in ("reactor_reflector", "reactor_vent"):
        return CASING
    if has(name, "reactor_", "accelerator_", "augment", "charger", "creative_", "destroyer", "particle_collector",
           "spawner_controller"):
        return TECH
    return CASING


def _oritech_item(name, sub):
    if sub == "models":
        if "glowmask" in name:
            return GLOW_LAYER
        return S("item_tool_metal", f0=IRON)
    if name.startswith("exo_") or name.startswith("jetpack"):
        return S("item_armor_metal", f0=IRON)
    if name in ("chainsaw", "electric_mace", "hand_drill", "wrench"):
        return S("item_tool_metal", f0=IRON)
    if name.endswith(("_bucket", "_paint")):
        if has(name, "molten_energite", "molten_fluxite", "sheol", "strange_matter"):
            return device_item()
        return mixed_item()
    if has(name, "banana", "wheat", "biomass", "biofuel", "biopolymer", "wither_crop"):
        return "item_food"
    if has(name, "weed_killer", "dubios", "resin", "catalyst_beads"):
        return "item_potion"
    if name.endswith("guide"):
        return "item_armor_leather"
    if name == "coal_dust":
        return NONMETAL_DUST
    if name == "quartz_dust":
        return "item_gem"
    if has(name, "silicon"):
        return ingot(IRON, smooth=(110, 180))
    if has(name, "carbon"):
        return ingot(IRON, smooth=(90, 145))
    if name == "enderic_lens":
        return glow_gem()
    if has(name, *_ORI_HOT):
        if has(name, "dust", "ingot"):
            return "item_magic_glow"
        return glow_gem()
    if has(name, "battery", "computing", "processing_unit", "ai_chip", "compensator", "intelligence",
           "designator", "thruster", "flux_gate", "superconductor"):
        return device_item()
    if has(name, "insulated_wire", "magnetic_coil"):
        return ingot(COPPER)
    f0 = _ori_f0(name)
    if f0:
        if has(name, "dust", "clump", "raw_", "_gem"):
            return raw_item(f0)
        return ingot(f0)
    return mixed_item()  # motor, hyper tensile filament, plastic sheet


# ----------------------------------------------------------- ae2, ae2wtlib, arseng

def _ae2_block(name, sub):
    if sub == "debug":
        return None
    if sub == "glass" or name == "sky_stone_tank":
        return glass()
    if (has(name, "_light", "lights_on", "cell_state", "controller_lights", "controller_column_lights")
            and name != "light_base"):
        return GLOW_LAYER
    if sub == "spatial_pylon":
        if name.startswith(("dim", "red")):
            return S("emissive_lamp", emit=E(v=90, s=0.20, white=220, q=25, floor=80, mx=200))
        return AE2_TECH if name == "spatial_pylon_item" else CASING
    if "sky_stone" in name or name in ("skychest", "skyblockchest"):
        if "brick" in name:
            return S("deepslate", bevel=0.70, level=0.34, pom=46, ao=68)
        return "obsidian" if name.startswith("smooth") else "deepslate"
    if name == "quartz_fixture":
        return "emissive_lamp"
    if name == "quartz_fixture_metal":
        return "metal_iron"
    if name.endswith(("_quartz_bud", "quartz_cluster")):
        return crystal(110)
    if name == "quartz_bricks":
        return S("brick", smooth=(140, 215), blue=180)
    if "fluix_block" in name:
        return crystal(90)
    if "quartz" in name:
        return "crystal_gem"
    if name.startswith("paint"):
        return "slime_gel"
    if name == "tiny_tnt":
        return "fabric_wool"
    if name == "crank":
        return "wood_planks"
    if name.startswith("mysterious_cube"):
        return "magic_stone_glow"
    if name.startswith("pattern_provider"):
        return BRASS
    if name.endswith("_off"):
        return CASING
    if name.endswith(("_on", "_powered")):
        return TECH
    if name.startswith(("controller", "dense_energy_cell", "energy_cell", "creative_energy", "energy_acceptor")):
        return TECH
    if sub == "crafting":
        return AE2_TECH if has(name, "storage", "accelerator", "monitor") else CASING
    if name in ("drive_cells", "condenser", "growth_accelerator_side", "growth_accelerator_top",
                "molecular_assembler", "quantum_link", "wireless_access_point", "charger"):
        return TECH
    return CASING


def _ae2_item(name, sub):
    if sub in ("debug", "unused"):
        return None
    if name.endswith("_led"):
        return GLOW_LAYER
    if has(name, "storage_cell", "cell_component", "portable_cell_side") or name == "view_cell":
        return AE2_DEVICE
    if "housing" in name or name.startswith("portable_cell"):
        return mixed_item()
    if name.endswith(("_sword",)):
        return "item_sword_gem"
    if has(name, "_quartz_", "fluix_") and name.endswith(("_axe", "_pickaxe", "_hoe", "_shovel", "_knife", "_wrench")):
        return S("item_sword_gem", facet=0.40)
    if name.startswith("fluix_") and name.endswith(("_axe", "_pickaxe", "_hoe", "_shovel")):
        return S("item_sword_gem", facet=0.40)
    if has(name, "charged", "entropy", "singularity", "matter_ball", "shimmer") or name.endswith("_core"):
        return "item_magic_glow"
    if name.startswith("wireless_") or has(name, "terminal", "network_tool", "meteorite_compass"):
        return AE2_DEVICE
    if has(name, "crystal", "pearl", "dust") and "card" not in name:
        return "item_gem"
    if name == "guide":
        return "item_armor_leather"
    if name == "paint_ball" or name.startswith("color_applicator"):
        return "item_potion"
    if has(name, "processor", "printed", "silicon", "press"):
        return ingot(IRON, smooth=(120, 190))
    return mixed_item()  # upgrade cards, patterns, memory card, tool base


def _arseng(name, kind):
    if kind == "block":
        if name == "source_drive_cell":
            return S("emissive_lamp", emit=E(v=120, s=0.30, white=225, q=20, floor=90, mx=220))
        return TECH
    if "storage_cell" in name:
        return device_item(GOLD)
    return ingot(GOLD)


# --------------------------------------------------------------------------- powah

_POWAH_HIGH = ("blazing", "niotic", "spirited", "nitro")


def _powah_block(name, sub):
    high = has(name, *_POWAH_HIGH)
    if "uraninite_ore" in name:
        return gem_ore("deepslate" if "deepslate" in name else None, glow=True)
    if "uraninite" in name:
        return crystal(140)
    if name == "blazing_crystal_block":
        return "emissive_fire"
    if name.endswith("_crystal_block"):
        return "emissive_crystal"
    if name == "dry_ice":
        return "ice_packed"
    if name == "energized_steel_block":
        return "metal_iron"
    if name.endswith("_ov"):  # tier trim drawn over the machine body
        return crystal(150) if high else "metal_iron"
    if name.endswith("_gem"):
        return "emissive_crystal" if high else "crystal_gem"
    if name in ("energizing_orb_glass",):
        return glass()
    if name == "ender_cell_core":
        return "emissive_crystal"
    if name.startswith("energy_cable"):
        return POWAH_TECH if high else CASING
    if name.startswith("solar_panel"):
        if name.endswith("_top"):
            return S("machine_metal", metal_mask="all", smooth=(195, 235), grain_normal=0.04)
        return CASING
    if name.endswith(("furnator_lit", "_face_lit")):
        return "emissive_fire"
    if name.startswith(("furnator", "magmator")):
        return "metal_dark"
    if name.startswith("thermo_generator"):
        if name.endswith("_core"):
            return TECH
        return "metal_copper" if name == "thermo_generator_heater" else CASING
    if name.startswith(("ender_cell", "ender_gate", "energy_cell", "player_transmitter")) and name != "energy_cell_core":
        return TECH
    if name == "energizing_orb":
        return TECH
    return CASING


def _powah_item(name, sub):
    if name.startswith("crystal_"):
        return glow_gem(200)
    if name.startswith("uraninite"):
        return glow_gem(140)
    if "pearl" in name or name in ("photoelectric_pane", "lens_of_ender"):
        return glow_gem(110)
    if name.startswith(("battery_", "capacitor_", "ender_gate_")) or name in ("ender_core", "charged_snowball"):
        return device_item()
    if name.startswith("dielectric"):
        return ingot(IRON, smooth=(90, 140), grain_color=0.085)
    if name == "steel_energized":
        return ingot(IRON)
    if name == "book":
        return "item_armor_leather"
    if name == "wrench":
        return S("item_tool_metal", f0=IRON)
    return mixed_item()  # binding cards, thermoelectric plate


# ----------------------------------------------------------------------- stellaris

_STELLAR_ORE = {"desh": COPPER, "ostrum": CHROME, "steel": IRON, "iron": IRON, "gold": GOLD, "neptunium": CHROME}


def _stellaris_block(name, sub):
    if sub == "fluids":
        return "fluid_water"
    if sub in ("crops",) or "vines" in name:
        if name.endswith("_lit"):
            return S("plant_cutout", emit=E(v=170, s=0.45, white=245, q=75, floor=80, mx=200))
        return "plant_cutout"
    if sub == "flag":
        return "fabric_wool"
    if sub == "globes" or name.endswith("_globe"):
        return BRASS
    if sub == "cable" or sub == "pipe":
        if "tier_2" in name:
            return "metal_copper"
        return "metal_gold" if name.startswith("cable_tier_3") else CASING
    if sub.startswith("machines"):
        if "_on" in name:
            return TECH
        if name == "solar_panel":
            return S("machine_metal", metal_mask="all", smooth=(195, 235), grain_normal=0.04)
        return CASING
    if name.endswith("_ore"):
        host = "deepslate" if "deepslate" in name else None
        if has(name, "plutonium", "uranium", "solerium"):
            return gem_ore(host, glow=True)
        for word, f0 in _STELLAR_ORE.items():
            if word in name:
                return ore(f0, host)
        return gem_ore(host)  # corronium, tharsite, ice shard, coal, diamond
    if name in ("uranium_block", "raw_uranium_block"):
        return crystal(140)
    if name == "plutonium_block":
        return crystal(110)
    if name == "raw_desh_block":
        return raw_metal(COPPER)
    if name == "raw_steel_block":
        return raw_metal(IRON)
    if name.startswith("desh_"):
        return "metal_copper"
    if name == "neptunium_block":
        return "metal_chrome"
    if name.startswith("heavy_metal"):
        return "metal_dark"
    if name.startswith(("iron_", "steel_")):
        return "metal_iron"
    if name == "coal_lantern":
        return S("emissive_lamp", emit=E(v=170, s=0.0, white=225, q=60, floor=100, mx=240))
    if name == "coal_torch":
        return S("emissive_fire", emit=E(v=200, s=0.25, white=235, q=50, floor=130, mx=245))
    if name == "cheese_block":
        return "mushroom_organic"
    if name == "upgrade_station":
        return TECH
    if has(name, "launch_pad", "water_pump", "cable"):
        return CASING
    if "permafrost" in name:
        return S("ice_packed", bevel=0.60, level=0.30)
    if "cobblestone" in name or name == "conglomorate":
        return "cobble"
    if has(name, "_sand", "dust") and "sandstone" not in name:
        return "sand_gravel"
    if "brick" in name:
        return "brick"
    if name == "moon_deepslate":
        return "deepslate"
    if name == "meteorite":
        return "obsidian"
    if has(name, "polished", "smooth", "pillar"):
        return S("stone", smooth=(75, 160), grain_normal=0.22)
    return "stone"


def _stellaris_item(name, sub):
    if sub == "module" or name in ("tablet", "oil_finder", "battery"):
        return device_item()
    if name.startswith(("spacesuit_", "jet_suit_")):
        return S("item_armor_metal", f0=IRON, metal_mask="neutral")
    if name.endswith("_spawn_egg") or has(name, "bread", "cheese", "fruit", "berries", "cosmo_coffee"):
        return "item_food"
    if name.endswith(("_sword",)):
        return S("item_sword_metal", f0=IRON)
    if name.endswith(("_axe", "_pickaxe", "_hoe", "_shovel")):
        return S("item_tool_metal", f0=IRON)
    if name.startswith("ice_shard"):
        return "item_gem"
    if name == "coal_lantern":
        return "item_magic_glow"
    if name == "coal_torch":
        return S("item_magic_glow", emit=E(v=200, s=0.25, white=240, q=60, floor=100, mx=220))
    if has(name, "uranium", "plutonium", "solerium"):
        return glow_gem(130)
    f0 = next((f for w, f in (("desh", COPPER), ("neptunium", CHROME), ("ostrum", CHROME), ("tharsite", GOLD),
                              ("corronium", IRON), ("steel", IRON), ("heavy_metal", IRON)) if w in name), None)
    if f0:
        return raw_item(f0) if name.startswith("raw_") else ingot(f0)
    return mixed_item()  # rocket parts, motors, cans, tanks, buckets, skins, upgrades


# --------------------------------------------------------------- draconicevolution

def _draconic_block(name, sub):
    if "draconium_ore" in name:
        host = ("deepslate" if "deepslate" in name else "netherrack" if "nether" in name
                else "endstone" if "end" in name else None)
        return gem_ore(host, glow=True, mx=190)
    if name.startswith("draconium_block"):
        return crystal(110)
    if name.startswith("awakened_draconium"):
        return crystal(190)
    if name.startswith("chaos_crystal"):
        return "emissive_crystal"
    if name == "infused_obsidian":
        return S("obsidian", emit=E(v=150, s=0.60, white=250, q=0, floor=70, mx=200))
    if sub == "crafting":
        if name == "fusion_particle":
            return GLOW_LAYER
        if name.startswith("injector_core"):
            return crystal(150)
        return TECH if name == "crafting_core" else CASING
    if sub == "energy_core" and name == "stabilizer_beam":
        return S("emissive_lamp", emit=E(v=120, s=0.20, white=220, q=20, floor=90, mx=220))
    if sub == "generator":
        return "emissive_fire" if name == "generator_flame" else CASING
    if sub == "parts":
        return "obsidian" if name == "black" else CASING
    if name == "reactor_core":
        return "emissive_fire"
    if name == "reactor_core_chaos":
        return "emissive_crystal"
    if name == "reactor_core_texture":
        return "emissive_lamp"
    if name in ("reactor_shield", "pylon_sphere_texture"):
        return glass()
    if name == "portal":
        return "magic_stone_glow"
    if name.endswith("_inactive") or name in ("potentiometer", "rain_sensor_side", "draconium_chest",
                                              "stabilized_spawner"):
        return CASING
    return TECH  # pylons, reactors, stabilisers, injectors, gates, transfuser, detectors


def _draconic_item(name, sub):
    trim = E(v=200, s=0.60, white=242, q=85, floor=60, mx=170)
    if sub == "armor" or has(name, "chestpiece", "chestpeice"):
        return S("item_armor_metal", f0=IRON, emit=trim)
    if name == "bow_string":
        return "item_fabric"
    if name.startswith(("shader_fallback", "chaos_shader")):
        return "item_magic_glow"
    if sub == "equipment":  # UV textures of the 3D tools: flat plates, so keep the glow faint
        return S("item_armor_metal", f0=IRON, emit=E(v=200, s=0.60, white=256, q=85, floor=30, mx=80))
    if sub == "module":
        return "item_magic_glow"
    if sub == "components":
        if has(name, "ingot", "nugget"):
            return S("item_magic_glow", f0=IRON, grain="brushed", smooth=(135, 200),
                     emit=E(v=190, s=0.45, white=240, q=75, floor=50, mx=150))
        return "item_magic_glow"
    if has(name, "bow", "staff", "capacitor"):
        return "item_magic_glow"
    if name.endswith(("_sword", "_axe", "_pickaxe", "_hoe", "_shovel")):
        return "item_sword_gem"
    if name == "ender_arrow":
        return "item_gem"
    if name == "info_tablet":
        return mixed_item()
    return "item_magic_glow"  # chaos crystal, magnets, dislocators, binder, exchanger


# ------------------------------------------------------------------- smaller mods

def _computercraft(name, sub, kind):
    if kind == "item":
        if name.startswith("printed"):
            return "item_fabric"
        if name.endswith(("_blink", "_light")):
            return GLOW_LAYER
        if name.endswith("_on"):
            return "item_magic_glow"
        if name == "disk_colour":
            return "item_potion"  # tinted glossy plastic
        if name == "pocket_computer_advanced":
            return ingot(GOLD)
        return mixed_item()
    if name in ("computer_blink", "computer_on"):
        return GLOW_LAYER
    # Advanced gold is too pale for the brass mask; its black screens stay black as metal too.
    base = "metal_gold" if "_advanced" in name else BRASS if "_command" in name else CASING
    if name.startswith("turtle_colour_frame"):
        return "metal_dark"
    if name.startswith("turtle_shulker"):
        return "terracotta"
    if name.endswith("_on") or name.endswith(("_accepted", "_rejected")) or name.startswith("redstone_relay"):
        return S(base, emit=LED)
    return base


def _hostile(name, kind):
    if kind == "block":
        return GLOW_LAYER if name == "color_stripes" else TECH
    if name == "empty_learner_slot":
        return None  # GUI placeholder
    if name == "polymer_clay":
        return "item_potion"
    if name in ("blank_data_model", "deep_learner"):
        return device_item()
    return "item_magic_glow"


def _pipez(name, kind):
    if kind == "block":
        return TECH if name == "energy_pipe" else CASING
    if name == "upgrade_slot":
        return None  # GUI placeholder
    if name in ("wrench", "filter_destination_tool"):
        return S("item_tool_metal", f0=IRON, metal_mask="neutral")
    if name == "infinity_upgrade":
        return device_item()
    return mixed_item()


def _vehicles(name):
    if name.endswith("_color") or name in ("sail", "redstone_sheep"):
        return "item_fabric"
    if name in ("airship", "cargo_airship", "warship", "biplane", "gyrodyne", "quadrocopter", "hull", "propeller",
                "bamboo_hopper", "bamboo_bee", "economy_plane", "scarlet_biplane"):
        return "item_wood"
    if name == "diamond_drill":
        return "item_sword_gem"
    if name.endswith("_drill") or name in ("rotary_cannon", "bomb_bay", "heavy_crossbow"):
        return S("item_tool_metal", f0=IRON)
    if name.startswith("gyroscope") or name == "telescope":
        return S("item_ingot_metal", f0=GOLD, metal_mask="brass")
    if name in ("sturdy_pipes", "copperfin", "boiler"):
        return ingot(COPPER)
    return mixed_item()  # engines, gears, steel boiler, reinforcements, tunnel digger


# ---------------------------------------------------------------------- dispatcher

_SPLIT = {
    "create": (_create_block, _create_item),
    "create_thaumaturgy": (_thaumaturgy_block, _thaumaturgy_item),
    "oritech": (_oritech_block, _oritech_item),
    "ae2": (_ae2_block, _ae2_item),
    "ae2wtlib": (_ae2_block, _ae2_item),
    "powah": (_powah_block, _powah_item),
    "stellaris": (_stellaris_block, _stellaris_item),
    "draconicevolution": (_draconic_block, _draconic_item),
}


def classify(namespace, rel_path, kind):
    """``rel_path`` is relative to textures/, e.g. "block/brass_casing.png"."""
    parts = rel_path[:-4].split("/")
    name, sub = parts[-1].lower(), "/".join(parts[1:-1]).lower()
    if namespace in _SPLIT:
        return _SPLIT[namespace][kind == "item"](name, sub)
    if namespace == "computercraft":
        return _computercraft(name, sub, kind)
    if namespace == "hostilenetworks":
        return _hostile(name, kind)
    if namespace == "pipez":
        return _pipez(name, kind)
    if namespace == "arseng":
        return _arseng(name, kind)
    if namespace == "ars_creo":
        return "wood_planks"  # starbuncle wheel
    if namespace in ("immersive_aircraft", "immersive_machinery", "man_of_many_planes"):
        return _vehicles(name)
    return "auto"


def run(output_dir='/tmp/vyx-pixlli-staging/tech_space',
        contact_sheet_path='/tmp/vyx-pbr-samples/sheet_tech_space.png'):
    return engine.process_domain("tech_space", NAMESPACES, output_dir, classifier=classify, max_workers=2,
                                 contact_sheet_path=contact_sheet_path, contact_sheet_rows=40)


if __name__ == "__main__":
    summary = run()
    total = summary["count"]
    generic = summary["presets"].get("item_generic", 0)
    print(f"item_generic: {generic}/{total} ({100.0 * generic / max(1, total):.2f}%)")
    sys.exit(1 if summary["errors"] else 0)
