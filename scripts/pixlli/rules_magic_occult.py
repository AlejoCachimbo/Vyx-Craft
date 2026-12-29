"""Pixlli PBR material rules for the arcane / occult / alchemy domain (``magic_occult``).

Run with ``/tmp/vyx-pbr-venv/bin/python scripts/pixlli/rules_magic_occult.py``.

Rules are matched against "<kind>/<path without .png>", first match wins, so the
specific rules of a namespace must stay above its broad ones. A texture no rule
claims goes to the engine's ``classify_default``.
"""

from __future__ import annotations

import os
import re
import sys

try:
    from . import pixlli_engine as E
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pixlli_engine as E

NAMESPACES = ["malum", "thaumaturge", "ars_nouveau", "forbidden_arcanus", "occultism", "evilcraft",
              "irons_spellbooks", "cataclysm_spellbooks"]

SKIP = object()  # rule result: leave this texture out of the pack


# The engine's "brass" mask also marks every pale grey pixel as iron, which turns white
# otherstone, sourcestone trim hosts, ore-cluster rock and glass into steel. These two
# extra modes mark the warm trim only. Added here so the shared engine file stays as is.
_WARM_HUES = {"warm": (22, 58), "warm_copper": (8, 45)}

if not getattr(E, "_magic_warm_masks", False):
    _engine_metal_mask = E._metal_mask

    def _metal_mask(frame, mode):
        if mode not in _WARM_HUES:
            return _engine_metal_mask(frame, mode)
        hue, sat, val = E._hsv(frame[..., :3].astype("float32"))
        lo, hi = _WARM_HUES[mode]
        return (hue >= lo) & (hue <= hi) & (sat > 0.36) & (val > 115), None

    E._metal_mask = _metal_mask
    E._magic_warm_masks = True


# ----------------------------------------------------------------- spec builders

def S(preset, **over):
    return {"preset": preset, **over} if over else preset


def _emit(v=100, s=0.0, white=230, q=0, floor=70, mx=200):
    return E._emit(v=v, s=s, white=white, q=q, floor=floor, mx=mx)


def glow(preset="magic_stone_glow", **kw):
    """``preset`` with a custom emission window (see ``_emit``)."""
    over = {k: kw.pop(k) for k in list(kw) if k not in ("v", "s", "white", "q", "floor", "mx")}
    return S(preset, emit=_emit(**kw), **over)


# Glow layers and glowmasks: emission only, no added relief, so they stay aligned with their base.
LAYER_GLOW = S("emissive_crystal", facet=0.0, bevel=0.0, crevice=0.0, highlight=0.0, level=0.0, grain="none",
               grain_normal=0.0, grain_color=0.0, ao=0.0, smooth=(90, 140), force=True,
               emit=_emit(v=60, white=200, floor=90, mx=230))


def ore(f0=None, emit=None, host=None, gem_preset="ore_gem"):
    """Host rock + segmented vein; f0 and emit apply to the vein only."""
    spec = {"preset": "ore_metal" if f0 else gem_preset}
    if f0:
        spec["f0"] = f0
    if emit:
        spec["emit"] = emit
    if host:
        spec["host"] = host
    return spec


def metal(preset, f0=None, **over):
    if f0:
        over["f0"] = f0
    return S(preset, **over)


def ingot(f0=E.IRON, **over):
    return S("item_ingot_metal", f0=f0, **over)


def gilded(f0=E.GOLD, **over):
    """Stone / wood / cloth carrying gold or copper trim: only the warm pixels turn metallic."""
    over.setdefault("metal_mask", "warm_copper" if f0 == E.COPPER else "warm")
    return S("machine_brass", f0=f0, **over)


def brass_machine(**over):
    """Brass apparatus with real steel fittings."""
    return S("machine_brass", **over)


def trim_glass(f0=E.GOLD):
    return S("glass", f0=f0, metal_mask="warm")


def trim_item(preset, f0=E.GOLD, **over):
    return S(preset, f0=f0, metal_mask="brass", **over)


# Recurring materials
LOG_TOP = S("wood_log", grain="mineral", grain_normal=0.30)
WOOD_METAL = S("machine_metal", grain="wood_h", grain_color=0.09, blue=8)  # iron-bound boards
BOOKSHELF = S("wood_planks", seams=False, merge=10)
WAX = S("slime_gel", smooth=(105, 165), blue=190)
FLESH = S("mushroom_organic", smooth=(120, 185), blue=170)
GLAZED = S("terracotta", smooth=(140, 200))
POLISHED = S("stone", smooth=(120, 185), grain_normal=0.18, grain_color=0.06)
PAPER = S("item_fabric", grain="fine", grain_normal=0.18, grain_color=0.04)
DUST = S("item_generic", grain="fine", grain_normal=0.55, grain_color=0.09)
DISC = S("item_potion", smooth=(140, 190), blue=0)
ICON_FLAT = S("item_generic", grain="none", grain_normal=0.0, grain_color=0.0)
OBSIDIAN_ITEM = S("item_gem", facet=0.25, smooth=(90, 165), blue=0)
BONE_ITEM = S("item_generic", grain="mineral", merge=12, smooth=(80, 145), blue=12)

IESNIUM = E.PLATINUM  # 236: cold bright blue-white metal
MITHRIL = E.PLATINUM


# ------------------------------------------------------------------------- malum

_MALUM = [
    (r"^block/air$", SKIP),
    (r"_(cluster|ore)_glow$|brilliant_(stone|deepslate)_glow$", LAYER_GLOW),
    # ether flames and their tintable layers
    (r"(iridescent_)?ether(_(torch|brazier))?_overlay$", S("emissive_fire", force=True, emit=_emit(v=60, floor=130, mx=250))),
    (r"item/ether/(iridescent_)?ether$", glow("emissive_fire", v=60, floor=130, mx=250)),
    (r"ether_torch", glow("item_wood", v=190, s=0.4, white=240)),
    (r"ether_brazier", "stone"),
    (r"_overlay$", None),  # engine default: skipped
    # --- blocks: rock
    (r"runic_(small_)?(tainted|twisted)_rock", glow("brick", v=170, s=0.5, white=245)),
    (r"(chiseled|polished|smooth|cut)_(tainted|twisted)_rock", POLISHED),
    (r"(tainted|twisted)_rock_(bricks|tiles)|(small|checkered)_(tainted|twisted)_rock", "brick"),
    (r"block/arcane_rock/tainted/", "stone"),
    (r"block/arcane_rock/twisted/", "deepslate"),
    # --- blocks: flora and blight
    (r"block/banners/.*holder$", "wood_planks"),
    (r"block/banners/", "fabric_wool"),
    (r"block/.*strange_crystal", glow("emissive_crystal", v=130, s=0.2, white=220, floor=80)),
    (r"blightpearl|blightroot|strangeroot", glow("plant_cutout", v=170, s=0.4, white=225)),
    (r"blighted_earth", "soil_dirt"),
    (r"blighted_soulwood", "wood_log"),
    (r"scarstone", "stone"),
    (r"block/blight/", "sculk_organic"),
    # --- blocks: ores
    (r"blazing_quartz_cluster|natural_quartz_cluster", None),
    (r"blazing_quartz_ore", ore(emit=_emit(v=120, s=0.2, white=220, floor=90, mx=220), host="netherrack")),
    (r"deepslate_quartz_ore", ore(host="deepslate")),
    (r"natural_quartz_ore", "ore_gem"),
    (r"deepslate_soulstone_ore", ore(emit=_emit(v=80, s=0.25, floor=60, mx=170), host="deepslate")),
    (r"soulstone_ore", ore(emit=_emit(v=80, s=0.25, floor=60, mx=170))),
    (r"brilliant_deepslate", ore(emit=_emit(v=120, s=0.2, floor=65, mx=190), host="deepslate")),
    (r"brilliant_stone", ore(emit=_emit(v=120, s=0.2, floor=65, mx=190))),
    (r"cthonic_gold_cluster", metal("metal_gold", grain="mineral", facet=0.35)),
    (r"cthonic_gold_ore", ore(f0=E.GOLD, emit=_emit(v=200, s=0.5, white=245, floor=50, mx=130))),
    # --- blocks: wood
    (r"(azure_)?runewood_leaves|hanging_(azure_)?runewood_leaves|soulwood_leaves", "foliage_leaves"),
    (r"sapling", "plant_cutout"),
    (r"(exposed|revealed)_(runewood|soulwood)_log(_top)?$", glow("wood_log", v=150, s=0.5, white=240)),
    (r"stripped_(runewood|soulwood)_log", "wood_stripped"),
    (r"(runewood|soulwood)_log_top", LOG_TOP),
    (r"(runewood|soulwood)_log$", "wood_log"),
    (r"bolted_(runewood|soulwood)_.*(door|trapdoor)", WOOD_METAL),
    (r"runewood_obelisk|brilliant_obelisk", glow("magic_stone_glow", v=170, s=0.4, white=235)),
    (r"(totem_base|totem_poles)", "wood_stripped"),
    (r"(item_pedestal|item_stand)_(gilded|ornate)", gilded()),
    (r"runewood_frame|waveform_artifice/|wind_tunnel|gust_igniter|wave\w+_output", gilded(f0=E.COPPER)),
    (r"block/(runewood|soulwood)/", "wood_planks"),
    (r"soulwood_(plinth|fusion_plate)", "wood_planks"),
    # --- blocks: glass, ceramics, storage
    (r"spirited_glass", "stained_glass"),
    (r"varnished_terracotta", GLAZED),
    (r"block_of_hallowed_gold", "metal_gold"),
    (r"block_of_cthonic_gold", "metal_gold"),
    (r"block_of_soul_stained_steel", "metal_dark"),
    (r"block_of_malignant_pewter", "metal_silver"),
    (r"block_of_malignant_lead", metal("metal_dark", E.LEAD)),
    (r"block_of_null_slate", "deepslate"),
    (r"block_of_(arcane_charcoal)", "deepslate"),
    (r"block_of_(blazing_quartz|brilliance|warp_flux|mnemonic|auric_embers|soulstone)", "emissive_crystal"),
    (r"block_of_raw_soulstone", "crystal_gem"),
    (r"block_of_astral_weave", "fabric_wool"),
    (r"block_of_(living_flesh|foul_flesh)|mass_of_blighted_gunk", FLESH),
    (r"block_of_(grim_talc)", "bone_fossil"),
    (r"block_of_(rotting_essence)", "mushroom_organic"),
    (r"block_of_", "sand_gravel"),
    # --- blocks: magic apparatus
    (r"spirit_jar|soul_vial", glow("glass", v=200, s=0.5, white=240)),
    (r"spirit_mote", LAYER_GLOW),
    (r"primordial_soup", glow("fluid_water", v=40, floor=50, mx=130)),
    (r"weeping_well", "stone"),
    (r"(runic_|weavers_)workbench", gilded(grain="wood_h", emit=_emit(v=200, s=0.45, white=245, floor=50, mx=150))),
    (r"(spirit_altar|soulbinding_brazier)", gilded(emit=_emit(v=215, s=0.45, white=245, floor=60, mx=170))),
    (r"block/(spirit_crucible|spirit_catalyzer|repair_pylon|arcana_pylon|alteration_plinth|ritual_plinth)$",
     glow(v=190, s=0.4, white=240)),
    (r"block/(rite_|the_device|the_vessel)", glow(v=140, s=0.4, white=235)),
    # --- items
    (r"item/impetus/(aluminum|aluminium|zinc|nickel|tin)", ingot(E.ALUMINUM)),
    (r"item/impetus/copper", ingot(E.COPPER)),
    (r"item/impetus/gold", ingot(E.GOLD)),
    (r"item/impetus/silver", ingot(E.SILVER)),
    (r"item/impetus/lead", ingot(E.LEAD)),
    (r"item/impetus/(iron|cobalt|osmium|uranium)", ingot(E.IRON)),
    (r"item/impetus/(alchemical|zephyr)", "item_magic_glow"),
    (r"item/cosmetic/armor_icons/ancient_soul_stained_steel|item/cosmetic/armor_icons/v[12]_", "item_armor_metal"),
    (r"item/cosmetic/armor_icons/commando", "item_armor_leather"),
    (r"item/cosmetic/|soulwoven_|astral_weave|esoteric_spool", "item_fabric"),
    (r"item/(geas|runes)/|runic_brooch", "item_magic_glow"),
    (r"encyclopedia|_tablet$|void_tablet", "item_magic_glow"),
    (r"soul_stained_steel_(sword|cleaver|knife|scythe)|edge_of_deliverance|weight_of_worlds", "item_sword_metal"),
    (r"crude_scythe|tyrving", "item_sword_metal"),
    (r"soul_stained_steel_(axe|pickaxe|shovel|hoe)|lamplighters_tongs", "item_tool_metal"),
    (r"spellweaving_(axe|pickaxe)", glow("item_tool_metal", v=170, s=0.45, white=240)),
    (r"(soul_stained_steel|malignant_stronghold)_(helmet|chestplate|leggings|boots)", "item_armor_metal"),
    (r"soul_stained_steel_(ingot|nugget|plating)", "item_ingot_metal"),
    (r"hallowed_gold|cthonic_gold", ingot(E.GOLD)),
    (r"gilded_(ring|belt)$", trim_item("item_ingot_metal")),
    (r"malignant_pewter", ingot(E.SILVER)),
    (r"malignant_lead", ingot(E.LEAD)),
    (r"copper_nugget", ingot(E.COPPER)),
    (r"soul_hunter_", "item_fabric"),
    (r"belt_of_|ravenous_pouch|tophat|poppet", "item_armor_leather"),
    (r"music_disc", DISC),
    (r"(charcoal|coal|_gunk|rotting_essence|hex_ash|alchemical_calx|void_salts|crushed_(soulstone|brilliance)|calcified)", DUST),
    (r"(living_flesh|imitation_flesh|imitation_heart|sapball)", "item_food"),
    (r"_sap$|concentrated_gluttony|splash_of_gluttony", "item_potion"),
    (r"runewood_(boat|chest_boat|sign|door|boards_door)|soulwood_(boat|chest_boat|sign|door|boards_door|stave)", "item_wood"),
    (r"quartz|brilliance|soulstone|brooch|necklace_|ornate_|_lens$|grim_talc|large_strange_crystal|strange_crystal", "item_gem"),
    (r"ether/|ring_of_|ritual_shard|spirit_shard|soul_of_|scepter|staff|catalyst|flame|embers|consciousness|"
     r"mnemonic|null_slate|warp_flux|unwinding_chaos|wind_nucleus|totemic|resonance|design|diode|mote", "item_magic_glow"),
    (r"inlay|apparatus|assembly|mechanism|diffuser|stabilizer|relay|drive|device|engine|tuning_fork|lobber|claw|"
     r"anchor|token_of_gratitude", trim_item("item_ingot_metal")),
]


# ------------------------------------------------------------------- thaumaturge

_THAUM_CAP = {"copper": E.COPPER, "gold": E.GOLD, "iron": E.IRON, "silver": E.SILVER, "thaumium": E.IRON,
              "void": E.IRON}

_THAUM = [
    (r"block/ore_(amber|cinnabar|quartz)_overlay$", S("crystal_gem", facet=0.35, force=True)),
    (r"cloth_\w+_over$|void_robe_\w+_over$|crimson_\w+_cloth$", "item_fabric"),
    (r"phial_overlay|label_overlay|research_note\w*_overlay", None),
    # --- ores and crystals
    (r"block/ore_amber", ore(emit=_emit(v=150, s=0.5, floor=50, mx=130))),
    (r"block/ore_cinnabar", ore(f0=None)),
    (r"block/ore_quartz", "ore_gem"),
    (r"block/(crystal|vcrystal|animatedglow|crystalizer_crystal)$", glow("emissive_crystal", v=60, floor=80, mx=220)),
    (r"block/matrix_(cost|speed)", glow("emissive_crystal", v=160, s=0.35, white=225)),
    (r"block/amber_(block|brick)", "crystal_gem"),
    # --- wood
    (r"block/leaves_", "foliage_leaves"),
    (r"block/sapling_", "plant_cutout"),
    (r"block/stripped_log_", "wood_stripped"),
    (r"block/log_\w+_top", LOG_TOP),
    (r"block/log_", "wood_log"),
    (r"block/(plank_|door_(great|silver)wood|trapdoor_)", "wood_planks"),
    (r"block/(base_wood|table_wood|research_table|arcane_workbench_side|arcane_workbench_top|loot_crate|pattern_crafter$)",
     "wood_planks"),
    (r"block/(arcane_door|arcane_pressure_plate)", gilded(grain="wood_h")),
    (r"block/arcane_workbench_charger", gilded(grain="wood_h")),
    (r"block/smelter_basic_(front_off|side)", gilded()),
    (r"block/smelter_basic_front_on", gilded(emit=_emit(v=200, s=0.55, white=250, floor=70, mx=220))),
    # --- taint and flux
    (r"block/taint_(rock|log|soil|crust|fibre|geyser|growth|spore)", "sculk_organic"),
    (r"block/flux_goo", "slime_gel"),
    (r"block/flux_gas", "fluid_water"),
    (r"block/(flesh_block|mana_pod_bean)", FLESH),
    (r"block/tallow|block/candle$|block/candlestub", WAX),
    # --- plants
    (r"block/vishroom", glow("mushroom_organic", v=170, s=0.4)),
    (r"block/(cinderpearl|ethereal_bloom|shimmerleaf)", glow("plant_cutout", v=200, s=0.3, white=225, floor=50, mx=160)),
    (r"block/mana_pod_stem", "plant_cutout"),
    # --- glass
    (r"block/ward/|block/warded_glass", trim_glass()),
    (r"block/jar_", "glass"),
    (r"block/mirrorpane", "glass"),
    # --- metals
    (r"block/(metal_brass|inlay_under|inlay_connect_under$|mirrorframe$|candle_holder_brass)", "metal_brass"),
    (r"block/(metal_thaumium|metal_void|base_metal|candle_holder_(thaumium|void)|crucible_|mirrorframe2|item_grate|"
     r"inlay_connect_under2)", "metal_dark"),
    (r"block/metal_alchemical", metal("machine_metal", metal_mask="neutral")),
    # --- glowing states
    (r"block/(lamp_\w*on)$", glow("emissive_lamp", v=190, s=0.3, white=235, floor=90, mx=240)),
    (r"block/(smelter_\w+_on|infernal_furnace)$", gilded(emit=_emit(v=200, s=0.55, white=250, floor=70, mx=220))),
    (r"block/(advanced_alchemical_\w+_on|vis_battery_[34]|levitator_\w+_on|dioptra_side_on)$",
     glow("machine_tech_glow", v=170, s=0.4)),
    (r"block/(golem_fetter_active|redstone_relay_on)", glow(v=170, s=0.65, white=256, floor=50, mx=140)),
    (r"block/(arcane_ear_on|arcane_ear_toggle_on|activator_rail_on)",
     brass_machine(emit=_emit(v=170, s=0.65, white=250, floor=50, mx=140))),
    (r"block/(node_\w+_over|recharge_pedestal_gem|nitor_core)", glow("emissive_crystal", v=120, s=0.3)),
    (r"block/recharge_pedestal_top", gilded(emit=_emit(v=180, s=0.4, white=245, floor=60, mx=190))),
    (r"block/nitor$", glow("emissive_fire", v=60, floor=150, mx=250)),
    (r"block/eldritch_crust_glowing", glow(v=60, s=0.3, floor=50, mx=150)),
    # --- stone
    (r"block/obsidian_", "obsidian"),
    (r"block/(arcane_brick|ancient_rock|ancient_tile|paving_stone)", "brick"),
    (r"block/(ancient_glyph|eldritch_stone_crystal|eldritch_trap|eldritch_altar|eldritch_lock|inlay_(rune|connect))",
     glow(v=140, s=0.55, white=240)),
    (r"block/(arcane_stone|ancient_stone|eldritch_|porous|base_stone|table_stone|stone_\w+_pillar|pillar_|pedestal_|"
     r"infuser_|spa_|golem_fetter|redstone_relay)", "stone"),
    (r"block/(everfull_urn|loot_urn)", "terracotta"),
    (r"block/bellows", "leather_hide"),
    # --- apparatus
    (r"block/(activator_rail|flux_scrubber|essentia_reservoir|advanced_alchemical|al_furnace|thaumatorium|stabilizer|"
     r"node_|vis_battery|levitator)", "machine_metal"),
    (r"block/(alchemical_construct|alchemy_fittings|arcane_ear|brain_box|condenser|dioptra|potion_sprayer|smelter_|"
     r"tube_|vis_generator|void_siphon|pattern_crafter_modes|wand_workbench|recharge_pedestal|lamp_)", brass_machine()),
    # --- items: tools, weapons, armor
    (r"item/(elemental_sword|crimson_blade)", "item_sword_gem"),
    (r"item/elemental_", glow("item_sword_gem", v=200, s=0.5, white=245)),
    (r"item/(thaumium|void)_sword", "item_sword_metal"),
    (r"item/(thaumium|void)_(axe|pickaxe|shovel|hoe)|item/primal_crusher$", "item_tool_metal"),
    (r"item/primal_crusher_edge", "item_magic_glow"),
    (r"item/(thaumium|void)_(helm|chest|legs|boots|shield)|item/(mirror_shield)", "item_armor_metal"),
    (r"item/(void_robe|crimson_robe|cloth_)", "item_fabric"),
    (r"item/(crimson_|fortress_)", trim_item("item_armor_metal")),
    (r"item/(traveller_boots|thaumostatic_harness|girdle_|curiosity_band|focus_pouch)", "item_armor_leather"),
    # --- items: wands, staves, caps
    (r"item/(wand|staff)_rod_(greatwood|silverwood|reed)|item/wand$|item/banner_stand", "item_wood"),
    (r"item/(wand|staff)_rod_bone", BONE_ITEM),
    (r"item/(wand|staff)_rod_obsidian", OBSIDIAN_ITEM),
    (r"item/(wand|staff)_rod_(ice|quartz)", "item_gem"),
    (r"item/(wand|staff)_rod_|item/pech_wand", "item_magic_glow"),
    *[(rf"item/wand_cap_{name}", ingot(f0)) for name, f0 in _THAUM_CAP.items()],
    # --- items: materials
    (r"item/(ingot|nugget|plate)_brass", ingot(E.GOLD)),
    (r"item/(ingot|nugget|plate)_(thaumium|void|iron)|item/arcane_key_iron", ingot(E.IRON)),
    (r"item/arcane_key_gold", ingot(E.GOLD)),
    (r"item/(nugget_quicksilver|quicksilver)$", metal("item_ingot_metal", E.SILVER, grain="none", smooth=(200, 245))),
    (r"item/cluster_(brass|gold)", ingot(E.GOLD, grain="mineral", metal_mask="warm")),
    (r"item/cluster_copper", ingot(E.COPPER, grain="mineral", metal_mask="warm_copper")),
    (r"item/cluster_(iron|lead|silver|thaumium|tin)", ingot(E.IRON, grain="mineral", smooth=(100, 160))),
    (r"item/(cluster_|cinnabar|raw_cinnabar|amber|nugget_quartz|essentia_crystal|primordial_pearl|crystal_planter)",
     "item_gem"),
    (r"item/mechanism_|item/(grapple_gun|scanner|sanity_checker|module_|morphic|turret_|vis_resonator|resonator|"
     r"goggles|jar_brace|mind_(biothaumic|clockwork)|arcane_bore|hand_mirror)", trim_item("item_ingot_metal")),
    (r"item/(ring_|amulet_|charm_|verdant_charm|voidseer|cloud_ring)", ingot(E.GOLD, metal_mask="brass")),
    (r"item/tube", ingot(E.IRON, metal_mask="neutral")),
    (r"item/seal_", trim_item("item_armor_leather", grain="fine")),
    # --- items: paper, cloth, books, containers
    (r"item/(celestial_notes|research_note|label|scanscreen)", PAPER),
    (r"item/(fabric$|banner_|loot_bag|golem_(bowtie|fez|top_hat))", "item_fabric"),
    (r"item/golem_", trim_item("item_ingot_metal")),
    (r"item/\w+_bucket", ingot(E.IRON, metal_mask="neutral")),
    (r"item/(phial|bottle_taint|mirrored_glass|filter)", "item_potion"),
    (r"item/(door_|arcane_door)", "item_wood"),
    (r"item/(curio_knowledge)", PAPER),
    (r"item/(thaumonomicon|primal_charm|curio_|runed_tablet|eldritch_eye|alumentum|causality|creative_|focus_|salis_mundus|void_seed|"
     r"\w+_smithing_template|mana_bean)", "item_magic_glow"),
    (r"item/(taint_|tainted_|brain)", FLESH),
    (r"item/(chunk_|triple_meat|\w+_spawn_egg|tallow)", "item_food"),
    (r"item/(bath_salts|sanity_soap|rare_earth)", DUST),
    (r"item/scribing_tools", "item_tool_wood"),
]


# ------------------------------------------------------------------- ars_nouveau

_ARS = [
    (r"block/empty$", SKIP),
    (r"flask_overlay", None),
    # --- nature
    (r"archwood_leaves", "foliage_leaves"),
    (r"archwood_sapling|manabloom|block/manabloom/|block/sourceberry/|block/archfruit/|decor_blossom", "plant_cutout"),
    (r"whirlisprig_\w*blossom$", "plant_cutout"),
    (r"block/stripped_\w*archwood_log", "wood_stripped"),
    (r"block/(\w*archwood_log_top|log_oak_top)", LOG_TOP),
    (r"block/\w*archwood_log", "wood_log"),
    (r"block/(archwood_(planks|door|trapdoor)|scribes_table|alteration_table|book_wyrm_lectern)", "wood_planks"),
    # --- weaves, beds, cloth
    (r"(falseweave|ghostweave|mirrorweave|magebloom_block|sky_block|_sbed|sourceberry_sack|starbuncle_plush|tophat)",
     "fabric_wool"),
    # --- light, fire, fluids
    (r"block/fire_\d", "emissive_fire"),
    (r"source_gem_lamp_on", glow("emissive_lamp", v=150, s=0.3, white=225, floor=100, mx=245)),
    (r"source_gem_lamp_off", "crystal_gem"),
    (r"source_gem_block", "emissive_crystal"),
    (r"magelight_torch", "emissive_lamp"),
    (r"block/(mana16|mana64|mana_still|source_still|potion_still)", glow("fluid_water", v=120, s=0.4, floor=60, mx=170)),
    (r"block/warp_portal", "emissive_fire"),
    (r"block/(mage_block|mage_block_transparent)", glow(v=130, floor=50, mx=160)),
    (r"block/runes/|greater_rune", glow(v=90, floor=80, mx=200)),
    # --- sourcestone
    (r"gilded_sourcestone", gilded()),
    (r"block/grate_gold", "metal_gold"),
    (r"block/grate_archwood", "wood_planks"),
    (r"(smooth|polished)_sourcestone$|smooth_sourcestone_sconce", POLISHED),
    (r"sourcestone_(alternating|basketweave|large_bricks|mosaic|small_bricks)", "brick"),
    (r"block/(sourcestone|grate_\w*sourcestone|drygmy_stone|polished_sourcestone_sconce)", "stone"),
    # --- jars, crystals, apparatus
    (r"block/archwood_sconce", gilded(grain="wood_h")),
    (r"block/(source_jar|mob_jar|potion_jar|potion_diffuser|item_detector)", trim_glass()),
    (r"block/scry(ers_eye|_crystal)", gilded(emit=_emit(v=230, s=0.0, white=245, floor=40, mx=120))),
    (r"block/(spell_sensor\w*|spell_prism_target)", gilded(emit=_emit(v=170, s=0.55, white=256, floor=50, mx=140))),
    (r"block/void_prism", gilded(facet=0.2)),
    (r"block/(\w*sourcelink|alteration_apparatus|arcane_(core|pedestal|platform)|enchanting_apparatus|"
     r"imbuement_chamber|brazier_relay|ritual_brazier|source_(collector|deposit|relay|splitter|warp)|mana_(relay|splitter)|"
     r"basic_spell_turret|spell_(turret|prism)\w*|redstone_relay|planarium|potion_(melder|stirrer)|sconce|"
     r"archwood_sconce|wixie_cauldron|repository|storage_catalog)", gilded()),
    # --- items: armor layers (tint = dyeable cloth or plate, gold = trim)
    (r"item/\w+_armor/\w+_gold$", ingot(E.GOLD)),
    (r"item/heavy_armor/heavy_armor_(white|gray|light_gray)$|item/heavy_armor/\w+_tint$", "item_armor_metal"),
    (r"item/heavy_armor/heavy_armor_", trim_item("item_armor_metal")),
    (r"item/(light|medium)_armor/(light|medium)_armor_(white|gray|light_gray)$|item/(light|medium)_armor/\w+_tint$",
     "item_fabric"),
    (r"item/(light|medium)_armor/", trim_item("item_fabric")),
    # --- items: paper and glyphs
    (r"item/(allow|deny|mimic|mod)_scroll|item/(blank_parchment|ars_stencil)", PAPER),
    (r"item/(blank_thread|thread_|magebloom_fiber|end_fiber|sorcerers|arcanists|battlemages)", "item_fabric"),
    (r"item/(archwood_(boat|door|sign|hanging_sign)|dowsing_rod)", "item_wood"),
    (r"item/enchanters_sword", "item_sword_gem"),
    (r"item/enchanters_shield", trim_item("item_armor_metal")),
    (r"item/(enchanters_mirror|jar_of_)", "item_potion"),
    (r"item/music_disc", DISC),
    (r"item/(belt_of|mundane_belt|wilden_(wing|horn|spike)|witch_hat|worn_notebook|tattered_tome)", "item_armor_leather"),
    (r"item/(spell_crossbow|spellbow)", glow("item_wood", v=190, s=0.4, white=240)),
    (r"item/(amulet_|ring_|jump_ring|dull_trinket|\w+_charm|\w+_token|alchemists_crown)", trim_item("item_gem")),
    (r"item/(source_gem|experience_gem|greater_experience_gem)", glow("item_gem", v=150, s=0.3, floor=50, mx=150)),
    (r"item/(\w+_shards?)$", "item_gem"),
    (r"item/(source_berry|\w+_pod$|magebloom_seed)", "item_food"),
    (r"item/(source_bucket|potion_flask|\w+_flask_cannon)", "item_potion"),
    # glyph tablets, rituals, familiars, essences, spell books, foci, wands
    (r"^item/", "item_magic_glow"),
]


# ------------------------------------------------------------- forbidden_arcanus

_FA = [
    (r"boots_overlay|chestplate_overlay|helmet_overlay|leggings_overlay|aureal_overlay", None),
    # --- ores and runes
    (r"arcane_crystal_ore_layer", glow("emissive_crystal", v=100, floor=70, mx=200)),
    (r"deepslate_arcane_crystal_ore", ore(emit=_emit(v=100, s=0.2, floor=60, mx=180), host="deepslate")),
    (r"arcane_crystal_ore", ore(emit=_emit(v=100, s=0.2, floor=60, mx=180))),
    (r"runic_\w*(stone|deepslate)_layer", glow("emissive_crystal", v=100, floor=70, mx=200)),
    (r"block/runic_stone/runic_deepslate", ore(emit=_emit(v=130, s=0.15, floor=60, mx=170), host="deepslate")),
    (r"block/runic_stone/runic_darkstone", ore(emit=_emit(v=130, s=0.15, floor=60, mx=170), host="deepslate")),
    (r"block/runic_stone/runic_stone", ore(emit=_emit(v=130, s=0.15, floor=60, mx=170))),
    (r"block/stella_arcanum", ore(emit=_emit(v=165, s=0.0, floor=55, mx=170))),
    # --- wood and plants
    (r"edelwood_log_leaves|block/(aurum_leaves|nuggety_aurum_leaves)", "foliage_leaves"),
    (r"(orchid|sapling|nipa$|growing_edelwood|block/fungyss$|edelwood_branch)", "plant_cutout"),
    (r"stripped_aurum_log", "wood_stripped"),
    (r"(aurum_log_top|edelwood_log_top|fungyss_stem_top)", LOG_TOP),
    (r"block/(aurum_log|fungyss_stem$)|block/edelwood_log/", "wood_log"),
    (r"block/fungyss_block", "mushroom_organic"),
    (r"block/(\w*(edelwood|aurum|fungyss)_(planks|door|trapdoor|ladder)\w*|desk/|forbiddenomicon/)", "wood_planks"),
    # --- soils and fluids
    (r"block/liquid/experience", glow("fluid_water", v=120, s=0.3, floor=60, mx=170)),
    (r"block/liquid/aureal", glow("fluid_water", v=150, floor=50, mx=140)),
    (r"block/liquid/", "fluid_water"),
    (r"block/(magical_(dirt|farmland))", "soil_dirt"),
    (r"block/soulless_sand$", "sand_gravel"),
    (r"soulless_sandstone", "stone"),
    # --- metals and glass
    (r"block/(deorum_(soul_)?lantern)", gilded(emit=_emit(v=235, s=0.0, white=248, floor=110, mx=240))),
    (r"(dark_runic_glass|runic_glass)", "glass"),
    (r"block/deorum_glass", trim_glass()),
    (r"block/(deorum_(block|chain|door\w*|trapdoor))", "metal_gold"),
    (r"block/obsidiansteel_block", "metal_dark"),
    (r"block/stellarite_block", metal("metal_dark", facet=0.2)),
    (r"block/utrem_jar", "glass"),
    # --- crystal and magic fixtures
    (r"block/(arcane_crystal_block|corrupted_arcane_crystal_block|obelisk/)", "emissive_crystal"),
    (r"block/black_hole_aura", glow("emissive_fire", v=90, floor=80, mx=220)),
    (r"block/black_hole$", "obsidian"),
    (r"block/hephaestus_forge/\w+/(side|top)_layer", glow("emissive_crystal", v=80, floor=90, mx=220)),
    (r"block/hephaestus_forge/\w+/cloth_side", "fabric_wool"),
    (r"block/hephaestus_forge/", glow(v=190, s=0.55, white=240, floor=60, mx=170, grain="mineral")),
    (r"block/clibano/\w*fire/", glow("machine_tech_glow", v=130, s=0.4, floor=80, mx=230)),
    (r"block/clibano/", "machine_metal"),
    (r"block/(quantum_(core|injector)|rune_block|dark_rune_block)", glow(v=150, s=0.35, white=225)),
    (r"block/whirlwind", LAYER_GLOW),
    (r"block/(aurealic|eternal)_obsidian_skull|block/obsidian_skull/(aurealic|eternal)",
     glow("obsidian", v=180, s=0.45, white=240)),
    (r"obsidian_skull", "obsidian"),
    (r"block/arcane_dragon_egg", "obsidian"),
    # --- darkstone
    (r"block/gilded_darkstone", ore(f0=E.GOLD, host="deepslate")),
    (r"(gilded_chiseled|chiseled_arcane|arcane)_\w*polished_darkstone|block/arcane_polished_darkstone", gilded()),
    (r"block/(obelisk_(base|lower)|pedestal/\w*pedestal|pedestal_bottom|\w*darkstone_pedestal)", gilded()),
    (r"(polished_darkstone_bricks|tiled_polished_darkstone)", "brick"),
    (r"(darkstone|mortar)", "deepslate"),
    # --- items
    (r"item/draco_arcanus_arrow|item/boom_arrow", "item_magic_glow"),
    (r"item/tool/draco_arcanus_(sword|axe|pickaxe|shovel|hoe)", "item_sword_gem"),
    (r"item/tool/(draco_arcanus_(staff|scepter))", "item_magic_glow"),
    (r"item/armor/draco_arcanus", "item_armor_metal"),
    (r"item/armor/tyr_", trim_item("item_armor_metal")),
    (r"item/armor/mortem_", "item_armor_leather"),
    (r"item/tool/reinforced_deorum_sword", trim_item("item_sword_metal")),
    (r"item/tool/reinforced_deorum_", trim_item("item_tool_metal")),
    (r"item/tool/golden_", metal("item_tool_metal", E.GOLD)),
    (r"item/tool/diamond_", "item_sword_gem"),
    (r"item/tool/(iron|netherite)_", "item_tool_metal"),
    (r"item/tool/wooden_|item/wand/wooden", "item_tool_wood"),
    (r"item/tool/stone_", S("item_tool_metal", f0=0, smooth=(60, 125), grain="mineral")),
    (r"item/blacksmith_gavel_head", "item_ingot_metal"),
    (r"item/deorum_(soul_)?lantern", trim_item("item_ingot_metal", emit=_emit(v=235, white=248, floor=110, mx=240))),
    (r"item/deorum_", ingot(E.GOLD)),
    (r"item/obsidiansteel_ingot", ingot(E.IRON)),
    (r"item/(aureal_tank|blood_test_tube|test_tube|\w*aureal_bottle|edelwood_oil)", "item_potion"),
    (r"item/edelwood_\w*bucket", "item_wood"),
    (r"(arcane_edelwood_door|item/(aurum|edelwood|fungyss)_(boat|chest_boat|door|sign|stick))", "item_wood"),
    (r"item/(arcane_crystal|corrupted_arcane_crystal|wand/pommel)", glow("item_gem", v=130, s=0.2, floor=50, mx=160)),
    (r"item/(\w*dragon_scale|dragon_scale)", "item_armor_leather"),
    (r"item/(arcane_dragon_egg|dark_rune)$", OBSIDIAN_ITEM),
    (r"item/(\w+_prism|sea_prism|stellarite_piece|soul_binding_crystal|ender_pearl_fragment|crimson_stone|"
     r"enhancer/\w*stone)", "item_gem"),
    (r"item/(arcane_bone_meal|corrupti_dust|mundabitur_dust|ferrognetic)", DUST),
    (r"item/(bat_soup|cooked_tentacle|tentacle|golden_orchid_seeds|nipa|wax|bat_wing)", "item_food"),
    (r"item/(spectral_eye_amulet|sanity_meter|omega_arcoin|lens_of|spawner_scrap)", trim_item("item_ingot_metal")),
    (r"item/soul_extractor", "item_wood"),
    # souls, runes, relics, pacts, stella, orbs, quantum catchers, templates
    (r"^item/", "item_magic_glow"),
]


# --------------------------------------------------------------------- occultism

_OCC = [
    (r"item/advancement/|item/(repair|resurrect|mysterious_egg)_icon", SKIP),
    # --- chalk, fire, portals
    (r"block/chalk_glyph/", glow(v=60, white=200, floor=60, mx=150, grain="fine", bevel=0.2, crevice=0.05, pom_flat=True)),
    (r"block/spirit_fire_2", glow("emissive_fire", v=30, floor=90, mx=200)),
    (r"block/(spirit_fire|spirit_campfire_fire)", glow("emissive_fire", v=90, floor=130, mx=250)),
    (r"block/spirit_campfire_log_lit", glow("wood_log", v=170, white=215, floor=60, mx=200)),
    (r"block/(spirit_lantern|spirit_torch)", gilded(emit=_emit(v=170, white=215, floor=90, mx=235))),
    (r"block/lamp", gilded(emit=_emit(v=235, white=248, floor=70, mx=180))),
    (r"block/dimensional_mineshaft_portal", glow(v=60, white=120, floor=80, mx=220, grain="none")),
    (r"block/(dimensional_|stable_wormhole_center)", glow(v=170, s=0.45, white=235)),
    (r"block/spirit_attuned_crystal", "emissive_crystal"),
    # --- metals
    (r"block/iesnium_ore", ore(f0=IESNIUM)),
    (r"block/silver_ore_deepslate", ore(f0=E.SILVER, host="deepslate")),
    (r"block/silver_ore", ore(f0=E.SILVER)),
    (r"block/raw_iesnium_block", metal("metal_chrome", IESNIUM, grain="mineral", grain_normal=0.45, smooth=(110, 165))),
    (r"block/raw_silver_block", metal("metal_silver", grain="mineral", grain_normal=0.45, smooth=(105, 160))),
    (r"block/iesnium_", metal("metal_chrome", IESNIUM)),
    (r"block/silver_block", "metal_silver"),
    (r"block/old_gold", "metal_gold"),
    # --- ritual fixtures (stone or wood with a metal band)
    (r"sacrificial_bowl_golden|_gold$|block/(pedestal_base|dimensional_extractor|ol$)", gilded()),
    (r"sacrificial_bowl_copper|_copper$", gilded(f0=E.COPPER)),
    (r"sacrificial_bowl_iesnium|actuator_top_iesnium", brass_machine(f0=IESNIUM, metal_mask="neutral")),
    (r"actuator_top|chalice", brass_machine()),
    (r"wormhole_frame\w*", gilded()),
    (r"(otherrock|otherstone)_eldritch", glow(v=170, s=0.45, white=245)),
    (r"(dark_)?sacrificial_bowl|(otherrock|otherstone)_(silver|platinum)", "stone"),
    (r"skull$", "bone_fossil"),
    (r"large_candle", WAX),
    (r"block/tallow_block", WAX),
    # --- otherworld
    (r"block/otherworld_leaves", "foliage_leaves"),
    (r"block/(crop/|otherflower|otherworld_sapling)", "plant_cutout"),
    (r"block/stripped_otherworld_log", "wood_stripped"),
    (r"block/otherworld_log_top", LOG_TOP),
    (r"block/otherworld_log", "wood_log"),
    (r"block/otherplanks", "wood_planks"),
    (r"block/otherglass", "glass"),
    (r"block/othercobble", "cobble"),
    (r"_bricks$", "brick"),
    (r"polished_otherstone", POLISHED),
    (r"polished_otherrock|block/otherrock", "deepslate"),
    (r"block/(otherstone|spirit_grindstone)", "stone"),
    # --- items
    (r"item/\w*iesnium\w*_(butcher_)?knife", metal("item_sword_metal", IESNIUM)),
    (r"item/iesnium_pickaxe", metal("item_tool_metal", IESNIUM)),
    (r"item/(iesnium|raw_iesnium)", ingot(IESNIUM)),
    (r"item/(silver_|raw_silver)", ingot(E.SILVER)),
    (r"item/gold_dust", ingot(E.GOLD, grain="fine", grain_normal=0.55)),
    (r"item/copper_(dust|nugget)", ingot(E.COPPER)),
    (r"item/iron_dust", ingot(E.IRON, grain="fine", grain_normal=0.55)),
    (r"item/butcher_knife", "item_sword_metal"),
    (r"item/(infused_pickaxe|spirit_attuned_pickaxe_head)", "item_sword_gem"),
    (r"item/(\w+_essence)$", "item_magic_glow"),
    (r"item/(amethyst|emerald|lapis|echo)_dust|item/(spirit_attuned_gem|\w*soul_gem\w*|trinity_gem\w*|soul_shard|soul_shattered)",
     glow("item_gem", v=190, s=0.45, floor=40, mx=130)),
    (r"item/(\w*_dust|crushed_|gray_paste|nature_paste|otherworld_ashes|burnt_|demons_dream)", DUST),
    (r"item/(datura\w*|demonic_meat|beaver_nugget|cursed_honey|sweet_honey_heart|tallow)$", "item_food"),
    (r"item/(satchel|ender_satchel|ritual_satchel)", "item_armor_leather"),
    (r"item/purified_ink", "item_potion"),
    (r"item/(otherplanks|otherworld_log|otherworld_sapling|otherworld_leaves|brush)", "item_wood"),
    (r"item/(magic_lamp|familiar_ring|lens_frame|storage_remote|armor/otherworld_goggles|mining_dim_core)",
     trim_item("item_ingot_metal")),
    (r"item/(otherrock_frame|otherstone_frame|otherstone_tablet|knowledge_tablet)", BONE_ITEM),
    (r"item/awakened_feather", "item_fabric"),
    # books of binding/calling, chalk, divination rod, true sight staff, compass, lenses, spirit items
    (r"item/(boo|gk)$", ICON_FLAT),
    (r"^item/", "item_magic_glow"),
]


# --------------------------------------------------------------------- evilcraft

_EVIL = [
    (r"biome_extract_overlay|promise_overlay|weather_container_overlay|bowl_of_promises_active_overlay", None),
    (r"block/(blood|poison)_(still|flow)", "fluid_water"),
    (r"block/blood_stain", "slime_gel"),
    (r"block/undead_leaves", "foliage_leaves"),
    (r"block/undead_sapling", "plant_cutout"),
    (r"block/undead_log_(stripped|top_stripped)", "wood_stripped"),
    (r"block/undead_log_top", LOG_TOP),
    (r"block/undead_log", "wood_log"),
    (r"block/(reinforced_)?undead_planks|block/(colossal_blood_chest|large_door_|environmental_accumulator_)", "wood_planks"),
    (r"block/dark_ore_deepslate", ore(emit=_emit(v=60, s=0.5, floor=50, mx=140), host="deepslate")),
    (r"block/dark_ore", ore(emit=_emit(v=60, s=0.5, floor=50, mx=140))),
    (r"block/dark_blood_brick_on", glow("brick", v=60, s=0.6, floor=60, mx=160)),
    (r"block/(dark_blood_brick|dark_brick)", "brick"),
    (r"block/(hardened_blood|blood_waxed_coal)", "obsidian"),
    (r"block/bloody_cobblestone", "cobble"),
    (r"block/dark_power_gem_block", glow("emissive_crystal", v=40, s=0.3, floor=40, mx=120)),
    (r"block/(dark_(block|border|corner|inner_corner|inventory)|gem$)", "crystal_gem"),
    (r"block/gem_stone_torch", glow("emissive_crystal", v=170, white=215, floor=100, mx=240)),
    (r"block/obscured_glass", "glass"),
    (r"block/(blood_infuser_\w*on|spirit_reanimator_\w*on|sanguinary_environmental_accumulator_up_on)",
     glow(v=170, s=0.55, white=245)),
    (r"block/spirit_furnace_\w+_on", glow("machine_tech_glow", v=100, s=0.6, floor=60, mx=170)),
    (r"block/(blood_infuser|spirit_reanimator|sanguinary_)", "stone"),
    (r"block/spiked_plate", "metal_dark"),
    (r"block/(spirit_furnace|purifier_|dark_tank|lightning_bomb)", "machine_metal"),
    (r"block/spirit_portal", "emissive_fire"),
    (r"block/(box_of_eternal_closure|eternal_water_block)", glow(v=150, s=0.6, white=245)),
    (r"block/entangled_chalice", "metal_gold"),
    # --- items
    (r"item/(vein_sword|dark_spike|spikey_claws)", "item_sword_metal"),
    (r"item/(mace_of_|vengeance_pickaxe)", "item_tool_metal"),
    (r"item/(sceptre|necromancer_staff|kineticator)", "item_magic_glow"),
    (r"item/(dark_power_gem|blood_orb|potentia_sphere|inverted_potentia|burning_gem_stone|lightning_grenade)",
     glow("emissive_crystal", v=130, s=0.35, white=225)),
    (r"item/dark_gem$", "item_gem"),
    (r"item/(\w*blood_drop|corrupted_tear|ender_tear)", "item_gem"),
    (r"item/bucket_", ingot(E.IRON, metal_mask="neutral")),
    (r"item/(weather_container|biome_extract|blood_extractor)", "item_potion"),
    (r"item/(dull_dust|dark_gem_crushed|blood_potash|garmonbozia|vengeance_essence\w*|blood_stain|condensed_blood)", DUST),
    (r"item/(flesh_|poison_sac|darkened_apple)", "item_food"),
    (r"item/werewolf_fur", "item_armor_leather"),
    (r"item/werewolf_bone", BONE_ITEM),
    (r"item/(dark_stick|large_door_item|exalted_crafter_wooden)", "item_wood"),
    (r"item/hardened_blood_shard", OBSIDIAN_ITEM),
    (r"item/(golden_string|\w*pendant\w*)", trim_item("item_gem")),
    (r"item/(spectral_glasses|promise$|promise_acceptor|redstone_grenade|blood_wand_cap)", "item_ingot_metal"),
    (r"item/veined_scribing_tools", "item_tool_wood"),
    (r"item/bowl_of_promises", "item_wood"),
    (r"^item/", "item_magic_glow"),
]


# ------------------------------------------------- irons / cataclysm spellbooks

_IRONS_CLOTH_ARMOR = (r"(wizard|priest|pumpkin|cryomancer|pyromancer|electromancer|cultist|archevoker|shadowwalker|"
                      r"plagued|wandering_magician|infernal_sorcerer|netherite_mage)")

_IRONS = [
    (r"netherite_mage_\w+_overlay|wizard_\w+_overlay", "item_fabric"),
    # --- blocks
    (r"block/deepslate_mithril_ore", ore(f0=MITHRIL, host="deepslate")),
    (r"block/(mithril_ore|arcane_debris)", ore(f0=MITHRIL)),
    (r"block/(blood|timeless_slurry)$", "fluid_water"),
    (r"block/wisewood_\w*bookshelf", BOOKSHELF),
    (r"block/(wisewood_planks|inscription_table(_side|_top)?$)", "wood_planks"),
    (r"block/inscription_table_ink", "item_potion"),
    (r"block/(book_stack|inscription_table_book|scroll_forge_paper)", "fabric_wool"),
    (r"block/(bone_vault)", "bone_fossil"),
    (r"block/cinderous_vault_\w*(ejecting|unlocking)", glow("metal_dark", v=180, s=0.55, white=240)),
    (r"block/cinderous_vault", "metal_dark"),
    (r"block/(alchemist_cauldron)", "metal_dark"),
    (r"block/brazier", "machine_metal"),
    (r"block/armor_pile", "metal_rusted"),
    (r"block/arcane_anvil_side", "machine_metal"),
    (r"block/arcane_anvil", glow(v=190, s=0.3, white=235)),
    (r"block/(cinderous_soul_rune|scroll_forge_(side|bottom))", glow(v=110, s=0.6, white=240)),
    (r"block/(pocket_dimension_)?portal_frame", glow(v=150, s=0.2, white=215)),
    (r"block/firefly_jar", "glass"),
    (r"block/cooked_ice_spider_egg_garnish", "plant_cutout"),
    (r"block/ice_spider_egg", "ice_packed"),
    (r"block/cooked_ice_spider_egg", FLESH),
    (r"block/(grimy_tiles|nether_brick)", "brick"),
    (r"block/voidstone_trim", "metal_dark"),
    (r"block/(voidstone|scroll_forge_top|pedestal_)", "stone"),
    # --- weapons, staves
    (r"item/(amethyst_rapier|ice_greatsword)", "item_sword_gem"),
    (r"item/(claymore|dreadsword|fiery_dagger|obsidian_katana|keeper_flamberge|legionnaire_flamberge|magehunter|"
     r"misery|spellbreaker|truthseeker|twilight_gale|hellrazor|decrepit_scythe|stone_scythe|firebrand|sabermore|"
     r"weapon_parts)", "item_sword_metal"),
    (r"item/autoloader_crossbow", "item_tool_wood"),
    (r"item/(\w*staff\w*|\w*wand|artificer_cane|lightning_rod|cinderous_soulcaller|frosted_helve)", "item_magic_glow"),
    # --- armor and jewellery
    (rf"item/{_IRONS_CLOTH_ARMOR}_(helmet|helmet_hat|helmet_hood|chestplate|leggings|boots)", "item_fabric"),
    (r"item/(paladin|speed)_|item/(gold_crown|tarnished_crown)", trim_item("item_armor_metal")),
    (r"item/(\w+_ring|silver_ring|\w+_amulet\w*|\w*talisman|amethyst_resonance_charm|teleportation_amulet\w*)",
     trim_item("item_gem")),
    # --- potions and inks
    (r"item/(\w*_ink|\w*elixir|\w*potion|\w*_vial|lightning_bottle|netherward_tincture|tincture_|casters_tea|fire_ale|"
     r"ice_spider_pheromones|timeless_slurry)", "item_potion"),
    # --- materials
    (r"item/(mithril_ingot|mithril_scrap|raw_mithril)", ingot(MITHRIL)),
    (r"item/(mithril_weave)", metal("item_armor_metal", MITHRIL, grain="woven")),
    (r"item/(arcane_ingot|pyrium_ingot)", ingot(E.IRON, emit=_emit(v=235, s=0.35, white=250, floor=40, mx=110))),
    (r"item/bone_key", BONE_ITEM),
    (r"item/(\w*_key$|heavy_chain|compass/)", ingot(E.IRON, metal_mask="neutral")),
    (r"item/(\w*cloth|hogskin|dragonskin$|bloody_vellum)", "item_fabric"),
    (r"item/(furled_map\w*|weapon_schematics|ancient_knowledge|eldritch_manuscript)", PAPER),
    (r"item/(frozen_bone|icy_fang)", BONE_ITEM),
    (r"item/(permafrost_shard|divine_pearl|divine_soulshard|shriving_stone|dead_king_phylactery_shard)", "item_gem"),
    (r"item/(cinder_essence|arcane_salvage)", DUST),
    (r"item/(cooked_ice_spider_egg|prepared_ice_spider_egg|root)$", "item_food"),
    (r"item/music_disc|disc_fragment", DISC),
    # runes, scrolls, upgrade orbs, spell books, essences
    (r"^item/", "item_magic_glow"),
]

_CATACLYSM = [
    (r"_glowmask$", LAYER_GLOW),
    (r"monstrous_wizard_hat_overlay", "item_fabric"),
    (r"item/(monstrous_flamberge|murasama|burst_sheath|spirit_sunderer|spellstealer|the_berserker|the_combuster|"
     r"the_nightstalker)", glow("item_sword_metal", v=200, s=0.65, white=250, floor=40, mx=140)),
    (r"item/spell_books/|_spell_book$", "item_magic_glow"),
    (r"item/\w*staff$", "item_magic_glow"),
    (r"item/(gauntlet_of_|engineers_power_glove|hellfire_forge|soul_brazier)",
     glow("item_armor_metal", v=200, s=0.6, white=250, floor=50, mx=170)),
    (r"item/engineer_", "item_armor_leather"),
    (r"item/(abyssal_warlock|monstrous_wizard_hat|cursium_mage_(elytra|skirt))|item/bloom_stone_(hat|skirt)", "item_fabric"),
    (r"item/(excelsius_|pharaoh_|ignis_(boots|chestplate|helmet|leggings)|cursium_mage_|nameless_sorcerer_)",
     trim_item("item_armor_metal")),
    (r"item/bloom_stone_", S("item_armor_metal", f0=0, grain="mineral", smooth=(70, 135))),
    (r"item/(necklace_|affinity_ring_)", trim_item("item_gem")),
    (r"item/(arcane_cog|adapter|mechanical_|excel_upgrade)", trim_item("item_ingot_metal")),
    (r"item/(\w*amber)", glow("item_gem", v=200, s=0.6, floor=40, mx=120)),
    (r"item/strange_disc", DISC),
    (r"item/(hieroglyph_|oracle_|\w*manuscript|\w*_print$|\w*_fragment$)", PAPER),
    (r"item/(frozen_tablet)", "item_gem"),
    (r"^item/", "item_magic_glow"),
]

_RULES = {
    ns: [(re.compile(pattern), spec) for pattern, spec in rules]
    for ns, rules in {
        "malum": _MALUM, "thaumaturge": _THAUM, "ars_nouveau": _ARS, "forbidden_arcanus": _FA,
        "occultism": _OCC, "evilcraft": _EVIL, "irons_spellbooks": _IRONS, "cataclysm_spellbooks": _CATACLYSM,
    }.items()
}


def match(namespace, rel_path):
    """(matched, spec) from this module's rules; spec None means "use the engine default"."""
    stem = rel_path.rsplit(".", 1)[0]
    for pattern, spec in _RULES.get(namespace, ()):
        if pattern.search(stem):
            return True, spec
    return False, None


def classify(namespace, rel_path, kind):
    matched, spec = match(namespace, rel_path)
    if spec is SKIP:
        return None
    if matched and spec is not None:
        return dict(spec) if isinstance(spec, dict) else spec
    return E.classify_default(namespace, rel_path, kind)


def run(output_dir="/tmp/vyx-pixlli-staging/magic_occult",
        contact_sheet_path="/tmp/vyx-pbr-samples/sheet_magic_occult.png"):
    summary = E.process_domain("magic_occult", NAMESPACES, output_dir, classifier=classify, max_workers=2,
                               contact_sheet_path=contact_sheet_path, contact_sheet_rows=36)
    count = summary["count"]
    generic = summary["presets"].get("item_generic", 0)
    summary["item_generic_pct"] = 100.0 * generic / count if count else 0.0
    print(f"  item_generic: {generic}/{count} ({summary['item_generic_pct']:.1f}%)")
    return summary


if __name__ == "__main__":
    result = run()
    sys.exit(1 if result["errors"] else 0)
