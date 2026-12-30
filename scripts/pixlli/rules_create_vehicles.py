"""Material rules for the Create vehicle, aviation, naval and weapon addons (``create_vehicles``).

Rules follow the real texture names and art of the jars in the Vyx-Craft instance. Brass, andesite,
copper and iron parts use the same presets as the Create rules in ``rules_tech_space.py``.

    VYX_MODS_DIR=<mods> uv run --with pillow --with numpy --with scipy python scripts/pixlli/rules_create_vehicles.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pixlli_engine as engine  # noqa: E402
from pixlli_engine import IRON, GOLD, ALUMINUM, COPPER, PLATINUM  # noqa: E402

NAMESPACES = ['simulated', 'aeronautics', 'offroad', 'aeroworks', 'createpropulsion', 'create_submarine',
              'create_high_seas', 'create_abyss', 'simulatedcoasters', 'tracks', 'trackwork', 'create_avionics',
              'create_simulated_additions', 'create_radar', 'createbigcannons', 'cbc_at', 'create_sa',
              'createdieselgenerators', 'createoreexcavation', 'create_wizardry', 'create_vampirism', 'cccbridge',
              'aeroclaims', 'immersive_aircraft', 'man_of_many_planes', 'immersive_machinery']


# ------------------------------------------------------------------- spec helpers

def S(preset, **over):
    return {"preset": preset, **over} if over else preset


def E(v=150, s=0.0, white=236, q=50, floor=70, mx=230):
    return dict(v=v, s=s, white=white, q=q, floor=floor, max=mx)


def has(name, *words):
    return any(w in name for w in words)


def lit(spec, emit):
    """``spec`` with an emission rule added."""
    base = dict(spec) if isinstance(spec, dict) else {"preset": spec}
    base["emit"] = emit
    return base


# Shared with the Create rules.
CASING = "machine_metal"      # grey andesite/iron metallic, wood and paint matte
BRASS = "machine_brass"       # warm brass 231 + grey steel 230, dark wood matte
COPPERM = "metal_copper"
IRONM = "metal_iron"
WOOD = "wood_planks"
LOG = "wood_log"
# Small saturated redstone lamp on an otherwise unlit texture.
LED = E(v=150, s=0.82, white=256, q=0, floor=90, mx=220)
# Layers that are light only: every visible pixel glows.
GLOW = S("emissive_lamp", emit=E(v=60, white=200, q=0, floor=110, mx=235))

CLOTH = "fabric_wool"                                  # sails, envelopes, floats, bags
ROPE = S("fabric_wool", grain_normal=0.40)
RUBBER = S("leather_hide", smooth=(38, 86), grain_normal=0.24)
BELT = "leather_hide"                                  # same as Create belts
PLASTIC = S("terracotta", smooth=(125, 180), grain_normal=0.08, grain_color=0.025)
ENAMEL = S("terracotta", smooth=(105, 160), grain_normal=0.08, grain_color=0.025)
CHIPWOOD = S("wood_planks", seams=False, merge=8, bevel=0.40, level=0.16)

# Cannon metals.
CAST_IRON = S("metal_dark", grain="mineral", grain_normal=0.34, grain_color=0.06, smooth=(76, 128))
BRONZE = S("metal_copper", smooth=(112, 170))
STEEL = S("metal_iron", smooth=(128, 184), grain_normal=0.10)
NETHERSTEEL = S("metal_dark", smooth=(112, 172))
WROUGHT = S("metal_iron", grain="mineral", grain_normal=0.30, smooth=(88, 138))
PLATM = S("metal_iron", f0=PLATINUM, smooth=(122, 176))
MITHRIL = S("metal_chrome", f0=PLATINUM, smooth=(135, 190))


def cannon_metal(name):
    for word, spec in (("nethersteel", NETHERSTEEL), ("cast_iron", CAST_IRON), ("wrought_iron", WROUGHT),
                       ("steel", STEEL), ("bronze", BRONZE)):
        if word in name:
            return spec
    return None


def connected(spec):
    """Connected-texture sheets: same material, shallower edges so tiles join."""
    base = dict(spec) if isinstance(spec, dict) else {"preset": spec}
    base.update(bevel=0.34, crevice=0.09, level=0.10, ao=28.0)
    return base


def glass(**over):
    return S("glass", **over)


def ore(f0, host=None):
    spec = {"preset": "ore_metal", "f0": f0}
    if host:
        spec["host"] = host
    return spec


# ------------------------------------------------------------------ item helpers

def ingot(f0, **over):
    return S("item_ingot_metal", f0=f0, **over)


def raw_item(f0):
    return S("item_ingot_metal", f0=f0, grain="mineral", smooth=(100, 160))


def mixed_item(f0=IRON):
    """Grey metal body with painted, wooden or leather details."""
    return S("item_ingot_metal", f0=f0, metal_mask="neutral")


BRASS_ITEM = S("item_ingot_metal", f0=GOLD, metal_mask="brass")
DUST = S("item_generic", grain="fine", grain_normal=0.35, smooth=(55, 112))
ORGAN = S("item_food", smooth=(112, 188), grain_normal=0.18, grain_color=0.045)
RUBBER_ITEM = S("item_armor_leather", smooth=(45, 95))


def tool(f0, **over):
    return S("item_tool_metal", f0=f0, **over)


def sword(f0, **over):
    return S("item_sword_metal", f0=f0, **over)


def armor(f0, **over):
    return S("item_armor_metal", f0=f0, **over)


# ----------------------------------------------------------------- per namespace

def _simulated(root, sub, name):
    if root == "special":
        return None  # solid grey glue outline mask, tinted by the renderer
    if root == "item":
        if name == "contraption_diagram":
            return "item_fabric"
        if name == "honey_glue":
            return "item_potion"
        if name == "rope_coupling":
            return "item_fabric"
        if name == "zapper_staff":
            return S("item_magic_glow", f0=IRON, metal_mask="neutral")
        if name == "plungerlauncher":
            return tool(COPPER)
        if "gyroscopic" in name:
            return BRASS_ITEM
        return ingot(IRON)
    if "heated_overlay" in name:  # also superheated_overlay: the flames of the portable engine
        return S("emissive_fire", force=True)
    if sub == "symmetric_sail" or sub == "sail_flaps":
        return CLOTH
    if sub == "handle":
        return COPPERM if name.startswith("copper") else IRONM if name.startswith("iron") else CASING
    if sub == "nameplate" or sub.endswith("portable_engine"):
        return CASING
    if sub == "merging_glue":
        return "slime_gel"
    if sub == "spring" or name == "torsion_spring_inside":
        return IRONM
    if name in ("launched_rope", "rope_particle") or name.startswith("winch_coil"):
        return ROPE
    if sub == "absorber":
        return S(COPPERM, emit=LED) if "powered" in name else COPPERM
    if name == "fluid_nozzle" or name == "spool":
        return COPPERM
    if name.startswith("altitude_sensor_dial"):
        return ENAMEL
    if name == "plunger_wheel":
        return RUBBER
    if name in ("paddle", "castor_top", "block_inside_off", "block_inside_on"):
        return lit(WOOD, LED) if name == "block_inside_on" else WOOD
    if name == "fan_blades":
        return IRONM
    on = name.endswith("_on") or (name.endswith("powered") and not name.endswith("unpowered")) \
        or name.endswith("redstone_panel")
    brass = sub in ("analog_transmission", "linked_typewriter", "navigation_table", "optical_sensor",
                    "throttle_lever", "gimbal_sensor") or name in ("dock", "dock_powered",
                                                                   "modulating_directional_receiver")
    base = BRASS if brass else CASING
    if sub == "laser_pointer" and name.endswith("_on"):
        return S(base, emit=E(v=170, s=0.45, white=246, q=0, floor=80, mx=200))
    return S(base, emit=LED) if on else base


def _aeronautics(root, sub, name):
    if root == "special":
        return None  # shader noise and mask layers
    if root in ("model", "models"):
        return "item_armor_leather"
    if root == "item":
        if name == "aviators_goggles":
            return "item_armor_leather"
        if name == "end_stone_powder":
            return DUST
        if name.startswith("music_disc"):
            return "item_potion"
        return mixed_item()
    if sub == "envelope_block":
        return CASING if name.startswith("gearbox") else CLOTH
    if "levitite" in name:
        return connected("crystal_gem") if name.endswith("_connected") else "crystal_gem"
    if sub == "mounted_potato_cannon" or name == "steam_vent_base":
        return COPPERM
    if name == "steam_anim":
        return None  # soft white steam, a bevel would draw lines through it
    if name.startswith("redstone_"):
        return S(CASING, emit=LED) if name == "redstone_powered" else CASING
    if name == "steam_vent_head_brass" or has(name, "gyroscopic", "smart_propeller"):
        return BRASS
    return CASING


def _offroad(root, sub, name):
    if sub == "tire" or name == "wheel":
        return RUBBER
    return CASING


def _aeroworks(root, sub, name):
    if "indicators" == name:
        return S("emissive_lamp", emit=E(v=100, s=0.55, white=256, q=0, floor=90, mx=210))
    if name == "redstone_panel":
        return S(CASING, emit=LED)
    if "copper" in sub or name in ("copper", "copper_arm", "control_stand"):
        return COPPERM
    if name == "antenna":
        return WOOD
    if name == "flywheel":
        return "metal_brass"
    if name in ("controldesk", "mechanical_servo", "stepper_servo") or sub in ("gyroscope", "joystick/brass"):
        return BRASS
    return CASING


def _createpropulsion(root, sub, name):
    if root == "item":
        if "platinum" in name:
            return raw_item(PLATINUM) if "raw" in name else ingot(PLATINUM)
        if name == "super_bucket":
            return ingot(GOLD)
        if name == "pine_resin":
            return S("item_gem", facet=0.25)
        if name == "auto_glue":
            return "item_potion"
        if name == "cable":
            return RUBBER_ITEM
        return mixed_item()
    if name in ("deprecated", "lodestone_overlay", "transmission_overlays"):
        return None  # missing-texture checker and tint overlays
    if name.endswith("platinum_ore"):
        return ore(PLATINUM, "deepslate" if "deepslate" in name else None)
    if name == "raw_platinum_block":
        return S(PLATM["preset"], f0=PLATINUM, grain="mineral", grain_normal=0.45, facet=0.30, smooth=(105, 165))
    if name.startswith("coral_") and name != "coral_generator":
        return "fluid_water"
    if "window" in name:
        return glass(f0=PLATINUM, metal_mask="neutral")
    if name == "glass_platinum_pipe":
        return glass(f0=PLATINUM, metal_mask="neutral")
    if has(name, "platinum", "fluid_tank", "tempered_wing"):
        return connected(PLATM) if name.endswith("_connected") else PLATM
    if name.startswith("wing"):
        return connected(CLOTH) if name.endswith("_connected") else CLOTH
    if name in ("cogwheel", "wooden_blade"):
        return WOOD
    if name == "copper_blade":
        return COPPERM
    if name == "cable":
        return RUBBER
    if name.startswith("creative"):
        return S("metal_dark", emit=E(v=170, s=0.50, white=250, q=85, floor=60, mx=170))
    if name == "solid_burner_front_on":
        return S(CASING, emit=E(v=190, s=0.60, white=256, q=0, floor=100, mx=230))
    if name == "solid_burner_top" or name in ("liquid_burner", "liquid_vector_thruster", "stirling", "thruster") \
            or name.startswith(("thruster_multiblock", "solid_fuel_thruster")):
        return COPPERM
    if name.endswith("_on"):
        return S(CASING, emit=LED)
    if has(name, "ion_thruster", "ion_truster", "reaction_wheel"):
        return BRASS
    return CASING


def _submarine(root, sub, name):
    if root in ("model", "models"):
        return armor(COPPER)
    if root == "item":
        if sub == "submarine_staff":
            return S("item_magic_glow", f0=GOLD, metal_mask="brass",
                     emit=E(v=170, s=0.75, white=250, q=62, floor=50, mx=170))
        if name.startswith("icon_copper"):
            return armor(COPPER)
        if name == "pressure_goggles_lens":
            return S("item_potion")
        if name == "pressure_goggles_model":
            return "item_armor_leather"
        if name.startswith("pressure_goggles"):
            return armor(COPPER)
        if name == "phycological_membrane":
            return "item_armor_leather"
        if name == "steel_cable":
            return ingot(IRON)
        return mixed_item()
    if sub == "floats":
        return CLOTH
    if sub == "ballast":
        return connected(IRONM) if name.endswith("_connected") else IRONM
    if "steel_cable" in name or "steel_coil" in name or "steel_knot" in name:
        return S("metal_dark", grain_normal=0.22)
    if sub == "industrial_alarm":
        if name == "light_redstone":
            return "emissive_lamp"
        return "crystal_gem" if name == "light_redstone_off" else "metal_dark"
    if sub == "sonar":
        if name == "emissive":
            return S("emissive_lamp", emit=E(v=110, s=0.15, white=235, q=0, floor=80, mx=200))
        if name == "sonar_a":
            return S(CASING, emit=E(v=140, s=0.25, white=256, q=0, floor=60, mx=160))
        return CASING
    if sub == "pump_controller" or name in ("copper_pressurizer", "water_thruster", "bottom_pipe",
                                            "encased_chain_drive", "oxygene_diffuser", "electrolyzer"):
        return COPPERM
    if name == "iron_pressurizer":
        return IRONM
    if sub == "decompression_chamber" or name == "creative_oxygenator":
        return "metal_dark"
    if sub == "command_sub":
        return BRASS
    return CASING


def _high_seas(root, sub, name):
    if root == "item":
        if sub == "seaglide":
            if name == "water_thruster":
                return COPPERM
            return IRONM if name in ("fan_blades", "iron_handle") else mixed_item()
        return "item_potion"
    if sub == "sail":
        return CLOTH
    if sub == "anchor":
        return "metal_dark"
    if name == "oar" or name == "wind_vane_base":
        return WOOD
    if name == "wind_vane_rotor_vanilla_chicken":
        return COPPERM
    if name == "ring":
        return S("fabric_wool", grain_normal=0.30, smooth=(70, 120))
    if name.endswith("_glow"):
        return GLOW
    if name == "boat_engine_powered":
        return S(CASING, emit=E(v=180, s=0.65, white=256, q=0, floor=80, mx=190))
    return CASING


def _abyss(root, sub, name):
    if root == "item":
        return "item_potion"
    if name == "burning_sand":
        return "sand_gravel"
    if name.startswith("burning_wood"):
        return LOG
    if name == "creepvine_seed":
        return S("plant_cutout", emit=E(v=180, s=0.60, white=256, q=0, floor=60, mx=160))
    if name == "crown_stone":
        return "plant_cutout"
    if name == "magma_glow":
        return GLOW
    if name == "magma":
        return S("emissive_fire", emit=E(v=180, s=0.35, white=240, q=0, floor=100, mx=240))
    if name == "foam_rock":
        return "cobble"
    if name == "geothermal_deepslate":
        return "deepslate"
    return "stone"


def _coasters(root, sub, name):
    if root == "item":
        if name == "red_balloon":
            return S("item_potion", smooth=(150, 210))
        if name.startswith("tape_measure"):
            return mixed_item()
        return ingot(IRON)
    if sub == "balloon":
        return S("leather_hide", smooth=(130, 195), grain_normal=0.08, grain_color=0.025)
    if sub == "merging_glue":
        return "slime_gel"
    if name == "andesite_cut_polished":
        return S("stone", smooth=(70, 155), grain_normal=0.22)
    if sub == "chain_lift":
        return "metal_dark"
    if name.startswith("portal_track"):
        return S(CASING, emit=E(v=180, s=0.20, white=240, q=65, floor=70, mx=200))
    if sub == "rivet" or name.startswith(("standard_track", "middle_beam")):
        return IRONM
    return CASING


def _tracks(root, sub, name):
    if root == "item":
        return S("item_tool_metal", f0=GOLD, metal_mask="brass")
    return BELT if name.startswith("belt") else CASING


def _trackwork(root, sub, name):
    return WOOD if name == "cogwheel" else BELT


def _avionics(root, sub, name):
    if name == "almanac":
        return WOOD
    if name == "rain_gauge":
        return COPPERM
    if name == "transceiver_window":
        return S(BRASS, emit=LED)
    return BRASS


def _sim_additions(root, sub, name):
    if name == "cogwheel":
        return WOOD
    if name.endswith("_engine") or name == "andesite_casing":
        return CASING
    return S(BRASS, emit=LED)  # diode faces: dim red is off, bright red is on


_RADAR_BRASS = ("cannon_controller", "network_filter", "network_filtrator", "smart_cannon_mount", "swivel_controller",
                "weapon_link", "radar_link", "fire_controller", "3x3monitor", "monitor")


def _radar(root, sub, name):
    if root == "item":
        if name == "binoculars_scope":
            return "item_potion"
        if name.endswith(("filter_item", "_filter")):
            return "item_fabric"
        if name.endswith("_fuze"):
            return S("item_ingot_metal", f0=IRON, metal_mask="neutral")
        return mixed_item()
    if name.startswith("radar_command_guidance"):
        return S(CASING, emit=E(v=170, s=0.30, white=242, q=0, floor=70, mx=190))
    if name in ("headlight_on",):
        return S(CASING, emit=E(v=190, s=0.35, white=236, q=0, floor=130, mx=245))
    if name.endswith("_on"):
        return S(BRASS if name.startswith("fire") else CASING, emit=LED)
    if name in ("shield_jammer", "cannon_mount_radar_side", "cannon_mount_radar_top"):
        return ENAMEL  # white radome panels
    if name == "handles":
        return WOOD
    if name in ("siren",):
        return COPPERM
    if name == "grate_dish" or name.startswith("axis"):
        return IRONM
    if name.startswith("yaw_axis"):
        return "metal_dark"
    if name.startswith(_RADAR_BRASS):
        return BRASS
    return CASING


def _cbc_item(name):
    if name in ("fuze_base", "tracer_slot"):
        return None  # empty-slot outlines drawn in the GUI
    if name.startswith("molten_") or name.endswith("_bucket"):
        return mixed_item()
    if name.endswith(("_ingot", "_nugget", "_scrap")):
        f0 = COPPER if "bronze" in name else IRON
        if "cast_iron" in name:
            return raw_item(f0) if name.endswith("_scrap") else ingot(f0, smooth=(90, 140), grain="mineral")
        if "nethersteel" in name:
            return ingot(f0, smooth=(115, 172))
        return ingot(f0)
    if name in ("guncotton", "packed_guncotton", "empty_powder_charge", "packed_gunpowder"):
        return "item_fabric"
    if has(name, "gunpowder", "nitro"):
        return DUST
    if name == "gas_mask":
        return "item_armor_leather"
    if name == "pair_of_cannon_wheels":
        return "item_wood"
    if name in ("block_armor_inspection_tool", "cannon_crafting_wand", "cannon_welder"):
        return tool(GOLD if name == "cannon_welder" else IRON, metal_mask="brass" if name == "cannon_welder" else "neutral")
    if name == "tracer_tip":
        return S("item_magic_glow", emit=E(v=200, s=0.40, white=245, q=0, floor=70, mx=170))
    if name in ("shot_balls", "recoil_spring", "partial_recoil_spring", "quickfiring_mechanism"):
        return ingot(IRON)
    if name == "rocket_item" or name == "medium_rocket":
        return mixed_item()
    return BRASS_ITEM  # rounds, cartridges, fuzes, spring wire


def _cannons(root, sub, name):
    if root == "item":
        return _cbc_item(name)
    if "ammo_container" in name or "ammo_container" in sub or "ammo_box" in name:
        return BRASS if name == "top_filled" else CASING
    if sub == "projectile_cartridge" or sub == "projectile" or name in ("cluster_side", "cluster_top",
                                                                        "solid_shot_bottom", "medium_rocket"):
        if name.startswith("grapeshot"):
            return CLOTH
        if name.startswith("mortar_stone"):
            return "stone"
        if name.startswith(("solid_shot", "ap_shot_bottom")):
            return CAST_IRON
        return CASING
    if name.startswith("log_cannon"):
        return S("wood_stripped", merge=8) if name.endswith(("_end", "_bottom", "_top", "_knob")) else LOG
    spec = cannon_metal(name)
    if spec:
        return connected(spec) if name.endswith("_connected") else spec
    if sub == "cannon_end":  # wrought iron drop mortar spike
        return WROUGHT
    if sub == "cannon_carriage":
        if name == "saddle":
            return COPPERM
        return WOOD if name in ("block", "bottom", "side", "wheel") else CASING
    if name.startswith("basin_foundry") or name == "worm_head":
        return CAST_IRON
    if name.startswith(("cannon_cast", "casting_sand", "compact_casting_sand")):
        return "sand_gravel"
    if name == "cast_mould":
        return WOOD
    if name.startswith("big_cartridge"):
        return "metal_brass" if name.endswith("side") else BRASS
    if name.startswith("powder_charge"):
        return CLOTH
    if name == "traffic_cone":
        return PLASTIC
    if name == "cannon_drill_bit" or name == "quickfiring_breech_lever":
        return IRONM
    if name == "cannon_builder_side_activated":
        return S(CASING, emit=LED)
    return CASING  # mounts, pole contraption, builder, fuze, mask, ram head


_SA_F0 = (("zinc", ALUMINUM), ("brass", GOLD), ("copper", COPPER), ("netherite", IRON), ("andesite", IRON))
_XP_GLOW = E(v=170, s=0.35, white=246, q=55, floor=40, mx=130)
_TOOL_ENDS = ("_axe", "_pickaxe", "_shovel", "_hoe", "_sword")


def _sa_item(name):
    f0 = next((f for w, f in _SA_F0 if w in name), None)
    if name.startswith("blazing_"):
        if name.endswith("_glow"):
            return S("emissive_fire", emit=E(v=150, s=0.30, white=230, q=0, floor=130, mx=240))
        return tool(IRON, smooth=(105, 165))
    if name.endswith(_TOOL_ENDS):
        if name.startswith("experience"):
            return S("item_sword_gem", emit=_XP_GLOW)
        if name.startswith("rose_quartz"):
            return "item_sword_gem"
        if name in ("brass_hoe", "zinc_hoe"):
            # The head is too small for the engine's handle split: mask the wooden shaft out by colour.
            return tool(f0, metal_mask="brass" if name == "brass_hoe" else "neutral")
        return (sword if name.endswith("_sword") else tool)(f0 or IRON)
    if name.startswith("slime_"):
        return S("item_potion", smooth=(150, 210))
    if name == "andesite_jetpack" or name == "andesite_exoskeleton":
        return armor(IRON, metal_mask="neutral")
    if name in ("brass_jetpack", "curios_jetpack"):
        return armor(GOLD, metal_mask="brass")
    if name.endswith(("_helmet", "_chestplate", "_leggings", "_boots", "_exoskeleton", "_jetpack")):
        return armor(f0 or IRON)
    if name == "experience_heap":
        return S("item_gem", emit=_XP_GLOW)
    if name == "cookie_dough":
        return "item_food"
    if name == "incomplete_book":
        return "item_armor_leather"
    if name == "incomplete_web":
        return "item_fabric"
    if name == "creative_filling_tank":
        return S("item_magic_glow", f0=IRON, metal_mask="neutral")
    if name.endswith("_filling_tank") or "hydraulic_engine" in name or name == "copper_magnet":
        return ingot(COPPER)
    if name.endswith("_fueling_tank"):
        return ingot(IRON)
    if "steam_engine" in name or name.startswith("brass") or name == "drone_controller":
        return BRASS_ITEM
    if name == "flamethrower":
        return mixed_item()
    if name == "zinc_handle":
        return ingot(ALUMINUM)
    if name == "andesite_drone":
        return mixed_item()
    return mixed_item()


def _create_sa(root, sub, name):
    if root in ("model", "models"):
        if name.startswith("invisible"):
            return None
        if name.startswith("slime"):
            return "slime_gel"
        return armor(next(f for w, f in _SA_F0 if w in name))
    if root == "item":
        return _sa_item(name)
    if name.startswith("netherite"):
        return "metal_dark"
    if name == "flamethrower":
        return S(CASING, emit=E(v=190, s=0.65, white=256, q=0, floor=80, mx=190))
    if name in ("block_picker_handle", "block_picker_magnet"):
        return COPPERM
    if name == "stone_cog":
        return "stone"
    if name == "portable_drill_cog":
        return WOOD
    if name in ("chains", "grapplin_whisk_handle", "grapplin_whisk_hook"):
        return IRONM
    if name.startswith(("brass", "portable_drill")) or name in ("flywheel", "curios_jetpack",
                                                                "incomplete_curios_jetpack"):
        return BRASS
    return CASING


_PAINT_NEUTRAL = ("black_", "gray_", "light_gray_", "white_")


def _diesel_item(sub, name):
    if sub == "lighter" or name.startswith("lighter"):
        variant = name.replace("_ignited", "").replace("_open", "")
        if variant in ("diamond", "obsidian", "dragon"):
            spec = {"preset": "item_gem", "facet": 0.35}
        elif variant == "glass":
            spec = {"preset": "item_potion"}
        elif variant in ("lighter", "willows"):
            spec = ingot(GOLD)
        else:
            spec = mixed_item()
        if name.endswith("_ignited"):
            spec = lit(spec, E(v=225, s=0.55, white=256, q=0, floor=120, mx=220))
        return spec
    if sub == "mold" or name == "mold":
        return S("item_ingot_metal", f0=IRON, grain="mineral", smooth=(80, 135))
    if name in ("hammer", "wire_cutters", "wire_cutters_cut"):
        return tool(IRON)
    if name == "chemical_sprayer":
        return tool(COPPER)
    if name == "entity_filter":
        return "item_fabric"
    if name.startswith("track_layers_bag"):
        return "item_armor_leather"
    if name == "turret_operator_hat":
        return "item_fabric"
    if name == "kelp_handle":
        return "item_armor_leather"
    if name == "wood_chip":
        return "item_wood"
    return mixed_item()


def _diesel(root, sub, name):
    if root == "item":
        return _diesel_item(sub, name)
    if name.endswith(("_still", "_flow")):
        if sub == "cement":
            return S("fluid_water", smooth=(140, 190), grain_normal=0.28)
        return "fluid_water"
    if sub == "concrete":
        return S("terracotta", grain="fine", grain_normal=0.20, grain_color=0.035, smooth=(50, 100))
    if "asphalt" in name:
        return S("sand_gravel", smooth=(45, 100), grain_normal=0.42)
    if name.startswith("chip_wood"):
        return CHIPWOOD
    if sub.startswith("oil_barrel"):
        if name.startswith(("iron", "top")):
            return connected(IRONM) if name.endswith("connected") else IRONM
        paint = PLASTIC if name.startswith(_PAINT_NEUTRAL) else \
            {"preset": CASING, "smooth": (130, 190), "level": 0.12, "grain_normal": 0.08}
        return connected(paint) if name.endswith("_connected") else paint
    if sub == "distillation_tower":
        if name == "gauge":
            return BRASS
        return connected(COPPERM) if name.endswith("_connected") else COPPERM
    if sub.startswith("bulk_fermenter"):
        if name == "gauge":
            return CASING
        return connected(CASING) if name.endswith("_connected") else CASING
    if name.startswith("diesel_engine") or name in ("engine_piston_block", "gauge"):
        if name == "diesel_engine_base":
            return "metal_dark"
        return connected(BRASS) if name.endswith("_connected") else BRASS
    if name in ("engine_silencer", "engine_turbocharger", "sheet_metal", "canister"):
        return IRONM
    if name in ("chemical_sprayer_turret", "pumpjack_hole_base", "pumpjack_hole_pipe"):
        return COPPERM
    return CASING


def _excavation(root, sub, name):
    if root != "item":
        return COPPERM
    if name == "diamond_drill":
        return "item_sword_gem"
    if name.endswith("_drill"):
        return tool(IRON)
    if name.startswith("raw_"):
        return "item_gem"
    if name == "vein_atlas":
        return "item_armor_leather"
    return S("item_magic_glow", emit=E(v=170, s=0.35, white=240, q=80, floor=50, mx=150))  # vein finder


_MANA = E(v=150, s=0.25, white=230, q=55, floor=50, mx=150)


def _wizardry(root, sub, name):
    if root == "item":
        if name == "casters_scone":
            return "item_food"
        if name.endswith("_bucket"):
            return mixed_item()
        return ingot(PLATINUM)
    if sub.startswith("blaze_caster"):
        if name.endswith("_eyes"):
            return GLOW
        if sub.endswith("hats"):
            return CLOTH
        if sub.endswith("scroll"):
            return CLOTH
        if name == "blaze_caster_brazier":
            return MITHRIL
        if sub.endswith("supercharged"):
            if name.endswith("_layer") or "_null_" in name:
                return None  # flat tint layers and an empty file
            active = name.endswith("_active")
            if "ender" in name:
                return S("obsidian", emit=E(v=180, s=0.50, white=250, q=0, floor=110, mx=230)) if active else "obsidian"
            if "nature" in name:
                return lit(LOG, E(v=190, s=0.75, white=256, q=0, floor=100, mx=210)) if active else LOG
            eyes = E(v=220, s=0.35, white=256, q=0, floor=100, mx=210)
            return lit("bone_fossil", eyes) if active else "bone_fossil"
        if name == "blaze_caster_inert":
            return S("emissive_fire", emit=E(v=170, s=0.25, white=220, q=55, floor=50, mx=110))
        return S("emissive_fire", emit=E(v=170, s=0.25, white=225, q=45, floor=60, mx=170))
    if name == "arcane_block":
        return "crystal_gem"
    if name == "glass_arcane_pipe":
        return glass(f0=PLATINUM, metal_mask="neutral")
    if name.startswith("mana_"):
        if name == "mana_still":
            return S("fluid_water", emit=E(v=150, s=0.30, white=235, q=40, floor=40, mx=110))
        return S("emissive_crystal", emit=_MANA)
    if name == "lightning" or name.endswith("_powered"):
        return GLOW
    if name.startswith("smart_arcane"):
        return BRASS
    if name.startswith("channeler"):
        return "metal_dark" if name == "channeler_top" else COPPERM
    return connected(MITHRIL) if name.endswith("_connected") else MITHRIL


def _vampirism(root, sub, name):
    if root == "item":
        if sub == "weapon":
            if "griff" in name:
                return S("item_tool_metal", f0=GOLD, metal_mask="brass")
            if "lauf" in name:
                return tool(IRON)
            return S("item_magic_glow", f0=IRON, metal_mask="neutral",
                     emit=E(v=150, s=0.60, white=256, q=0, floor=80, mx=180))
        if name in ("arm", "leg", "logo"):
            return None  # hand-written placeholder words and the mod logo
        if name == "blood_feeder_texture":
            return mixed_item()
        if name == "salt":
            return DUST
        if name == "salty_bucket":
            return mixed_item()
        if name == "curse_of_vampire":
            return S("item_magic_glow", emit=E(v=170, s=0.60, white=256, q=75, floor=40, mx=110))
        if name.startswith("holy"):
            return S("item_magic_glow", emit=E(v=200, s=0.35, white=240, q=55, floor=60, mx=170))
        return ORGAN
    if sub == "blood_bottle_filler":
        return CASING
    # Dark painted box: a metal mask splits its near-black frame into patches, so it is paint throughout.
    return CASING if name == "blood_generator_legs" else ENAMEL


def _cccbridge(root, sub, name):
    if root == "item":
        return GLOW if name.startswith("face") else "item_fabric"
    if sub.endswith("face"):
        return GLOW
    if name == "demo_face":
        return S("emissive_lamp", emit=E(v=150, white=200, q=0, floor=100, mx=220))
    if name == "background":
        return glass()
    if name.startswith("redrouter") or name == "cage":
        return IRONM
    if name == "source_block_horizontal":
        return S(CASING, emit=E(v=150, s=0.45, white=236, q=60, floor=70, mx=190))
    return CASING


_RULES = {
    "simulated": _simulated,
    "aeronautics": _aeronautics,
    "offroad": _offroad,
    "aeroworks": _aeroworks,
    "createpropulsion": _createpropulsion,
    "create_submarine": _submarine,
    "create_high_seas": _high_seas,
    "create_abyss": _abyss,
    "simulatedcoasters": _coasters,
    "tracks": _tracks,
    "trackwork": _trackwork,
    "create_avionics": _avionics,
    "create_simulated_additions": _sim_additions,
    "create_radar": _radar,
    "createbigcannons": _cannons,
    "cbc_at": _cannons,
    "create_sa": _create_sa,
    "createdieselgenerators": _diesel,
    "createoreexcavation": _excavation,
    "create_wizardry": _wizardry,
    "create_vampirism": _vampirism,
    "cccbridge": _cccbridge,
    "aeroclaims": lambda root, sub, name: CASING,
}


# ---------------------------------------------------------------------- dispatcher

def classify(namespace, rel_path, kind):
    """``rel_path`` is relative to textures/, e.g. "block/envelope_block/envelope_red.png"."""
    parts = rel_path[:-4].split("/")
    root, name, sub = parts[0], parts[-1].lower(), "/".join(parts[1:-1]).lower()
    rule = _RULES.get(namespace)
    if rule is None:  # immersive vehicles: already covered by the pack, default for anything new
        return engine.classify_default(namespace, rel_path, kind)
    spec = rule(root, sub, name)
    return dict(spec) if isinstance(spec, dict) else spec


def run(output_dir=os.path.expanduser("~/.cache/vyx-pixlli/staging/create_vehicles"), max_workers=3,
        contact_sheet_path=None):
    return engine.process_domain("create_vehicles", NAMESPACES, output_dir, classifier=classify,
                                 max_workers=max_workers, contact_sheet_path=contact_sheet_path,
                                 contact_sheet_rows=40)


if __name__ == "__main__":
    summary = run()
    for ns in NAMESPACES:
        print(f"  {ns}: {sum(1 for r in summary['results'] if r['name'].split('/')[1] == ns and not r['error'])}")
    sys.exit(1 if summary["errors"] else 0)
