"""Made by items_layers.py: the outline of a whole stack (16 rows of 16 bits) -> the layers in it."""
FITS = {
    "0000 0000 07e0 0ff0 1ff8 1ff8 3ffc 3ffc 3ffc 3ffc 1ff8 1ff8 0ff0 07e0 0000 0000":
        "ad_astra:item/advanced_visor ad_astra:item/jet_suit_helmet",
    "0000 0000 07e0 0ff0 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 0ff0 07e0 0000 0000":
        "ad_astra:item/netherite_space_helmet",
    "0000 0000 0000 3ffc 7ffe 7ffe 7f0e 7f0e 7ffe 7ffe 7ffe 7ffe 3ffc 0000 0000 0000":
        "ae2:item/memory_card_base ae2:item/memory_card_led",
    "01c0 07e0 1ff0 7ff8 fffc fffe ffff ffff ffff ffff 7fff 3fff 1ffe 0ff8 07e0 0380":
        "ae2:item/portable_cell_fluid_housing ae2:item/portable_cell_item_housing ae2:item/portable_cell_led ae2:item/portable_cell_screen ae2:item/portable_cell_side_16k "
        "ae2:item/portable_cell_side_1k ae2:item/portable_cell_side_256k ae2:item/portable_cell_side_4k ae2:item/portable_cell_side_64k appliedpneumatics:item/led/portable_cell_led "
        "appliedpneumatics:item/led/portable_cell_screen appliedpneumatics:item/portable_cell_air_housing appliedpneumatics:item/portable_cell_side_16k appliedpneumatics:item/portable_cell_side_16m "
        "appliedpneumatics:item/portable_cell_side_1k appliedpneumatics:item/portable_cell_side_1m appliedpneumatics:item/portable_cell_side_256k appliedpneumatics:item/portable_cell_side_256m "
        "appliedpneumatics:item/portable_cell_side_4k appliedpneumatics:item/portable_cell_side_4m appliedpneumatics:item/portable_cell_side_64k appliedpneumatics:item/portable_cell_side_64m "
        "appliedpneumatics:item/portable_mega_cell_air_housing appmek:item/portable_chemical_cell_16k appmek:item/portable_chemical_cell_1k appmek:item/portable_chemical_cell_256k "
        "appmek:item/portable_chemical_cell_4k appmek:item/portable_chemical_cell_64k appmek:item/portable_chemical_cell_housing arseng:item/portable_source_cell_housing "
        "megacells:item/portable_cell_chemical_housing megacells:item/portable_cell_experience_housing megacells:item/portable_cell_fluid_housing megacells:item/portable_cell_item_housing "
        "megacells:item/portable_cell_mana_housing megacells:item/portable_cell_side_16m megacells:item/portable_cell_side_1m megacells:item/portable_cell_side_256m "
        "megacells:item/portable_cell_side_4m megacells:item/portable_cell_side_64m megacells:item/portable_cell_source_housing",
    "0000 0380 07c0 0fe0 1ff0 1ff8 1ffc 3ffe 7ffe 7ffe 3ffc 1ff8 0ff0 0780 0300 0000":
        "aether:item/accessories/leather_gloves aether:item/accessories/leather_gloves_overlay",
    "0000 0fc0 1060 2010 4008 4008 4008 40f8 21f8 13fc 0ffc 03fc 03fc 01f8 00f0 0000":
        "apotheosis:items/potion_charm apotheosis:items/potion_charm_glow apotheosis:items/potion_charm_static",
    "0000 0000 0ff0 7ffe ffff ffff ffff ffff ffff ffff ffff ffff 7ffe 1ff8 0ff0 0000":
        "ars_nouveau:item/heavy_armor/battlemages_gambeson_gold ars_nouveau:item/heavy_armor/battlemages_gambeson_tint",
    "0000 0000 0000 0000 0000 3ff0 7ff8 7ffc 7ffe 7fff 3fff 1fff 0fff 07fe 0000 0000":
        "ars_nouveau:item/light_armor/sorcerers_collar_gold ars_nouveau:item/light_armor/sorcerers_collar_tint",
    "0000 0000 0000 0e00 1f00 0f80 0fc0 1ff8 3ffc 7ffe 7ffe 7ffe 3ffc 1ff8 0000 0000":
        "ars_nouveau:item/medium_armor/arcanists_hat_gold ars_nouveau:item/medium_armor/arcanists_hat_tint",
    "0000 0000 1c38 7ffe ffff ffff ffff ffff ffff ffff 7ffe 1ff8 1ff8 1c38 1818 0000":
        "ars_nouveau:item/medium_armor/arcanists_robes_gold ars_nouveau:item/medium_armor/arcanists_robes_tint",
    "0000 0000 03c0 03c0 03c0 05a0 0b10 0ff0 0ff0 0ff0 0ff0 0ff0 0ff0 0ff0 0000 0000":
        "astralsorcery:item/stardew_flask astralsorcery:item/stardew_overlay_4",
    "0000 0000 03c0 03c0 03c0 05a0 0b10 0e10 0c10 0ff0 0ff0 0ff0 0ff0 0ff0 0000 0000":
        "astralsorcery:item/stardew_overlay_3",
    "01e0 03f0 07f8 6ffe 7ffe 7ffe 7ffe 7ffe ffff 7ffe 3ffc 0ff0 0ff0 07e0 0000 0000":
        "cataclysm_spellbooks:item/monstrous_wizard_hat cataclysm_spellbooks:item/monstrous_wizard_hat_overlay",
    "0000 07e0 1ff8 3ffc 3ffc 3ffc 3ffc 3ffc 3ffc 3ffc 3ffc 1ff8 1ff8 0ff0 07e0 0000":
        "create_dragons_plus:item/dye_bucket create_dragons_plus:item/dye_bucket_overlay",
    "0000 0060 00f0 01f8 03fc 03f8 01fc 00fc 01f8 0380 0700 0e00 1c00 3800 3000 0000":
        "create_sa:item/blazing_axe create_sa:item/blazing_axe_glow",
    "0000 0000 03ee 07fe 03fe 007c 00fe 00fe 01ee 038e 070e 0e04 1c00 3800 3000 0000":
        "create_sa:item/blazing_pickaxe create_sa:item/blazing_pickaxe_glow",
    "0000 0000 003c 007e 00fe 01fe 01fe 00fc 01f8 03b0 0700 0e00 3c00 3800 1800 0000":
        "create_sa:item/blazing_shovel create_sa:item/blazing_shovel_glow",
    "0000 001f 003f 007e 00fc 01f8 03f0 37e0 3fc0 3f80 1f00 1f00 3f80 f380 e000 e000":
        "create_sa:item/blazing_sword create_sa:item/blazing_sword_glow",
    "0000 0000 01c0 03e0 03e0 01c0 07f0 1ffc 3ffe 3ffe 3ffe 3ffe 1ffc 0ff8 03e0 0000":
        "evilcraft:item/biome_extract evilcraft:item/biome_extract_overlay",
    "0000 0000 0000 0000 0000 07e0 1ff8 3ffc 3ffc 3ffc 1ff8 0ff0 03c0 0000 0000 0000":
        "evilcraft:item/bowl_of_promises_active evilcraft:item/bowl_of_promises_active_overlay",
    "0000 0000 01c0 07f0 0ff8 1ffc 1ffc 3ffe 3ffe 3ffe 1ffc 1ffc 0ff8 07f0 01c0 0000":
        "evilcraft:item/promise evilcraft:item/promise_overlay",
    "0000 0000 01c0 03e0 03e0 0140 0140 0220 07f0 0ff8 0ff8 0ff8 0ff8 0ff8 03e0 0000":
        "evilcraft:item/weather_container evilcraft:item/weather_container_overlay",
    "0003 0007 000e 001c 0038 00f0 01e0 01c0 03c0 0f80 0f00 1e00 3800 f000 e000 e000":
        "forbidden_arcanus:item/wand/pommel/arcane_crystal forbidden_arcanus:item/wand/wooden_magic_wand",
    "781e ffff ffff ffff ffff 5ffa 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 0db0":
        "goety:item/nameless_cape_colorless goety:item/nameless_cape_colorless_layer",
    "0240 2664 7ffe 7ffe 7ffe 7ffe 3ffc 3ffc 3ffc 3ffc 3ffc 3ffc 1c38 0810 0000 0000":
        "goety:item/nameless_crown_colorless goety:item/nameless_crown_colorless_layer",
    "0700 0f80 1fc0 1fe0 1ff0 1ff8 1ff8 1ff8 0ff8 0ff8 0ff0 0ff0 0ff0 07f0 03e0 01c0":
        "immersive_aircraft:item/airship immersive_aircraft:item/airship_color",
    "0700 0f80 1fc0 1fe0 1ff0 1ff8 1ff8 1ffc 1ffe 3ffe 7ffe 7ffe 7ffc 7ff0 3fe0 1dc0":
        "immersive_aircraft:item/cargo_airship immersive_aircraft:item/cargo_airship_color",
    "000e 007f 01ff 07ff 3fff 7fff 7fff ffff ffff fffe fffc fffe 7ffe 3ffe 0ffc 0778":
        "immersive_aircraft:item/warship immersive_aircraft:item/warship_color",
    "0000 0000 7c3e 7c3e 7e7e 7ffe 7ffe 7ffe 1ff8 1ff8 1ff8 1ff8 1ff8 0ff0 07e0 0000":
        "immersive_armors:item/divine_chestplate immersive_armors:item/divine_chestplate_overlay silentgear:item/chestplate/binding_generic silentgear:item/chestplate/tip_sharp "
        "silentgear:item/chestplate/tip_smooth",
    "1000 3800 7c00 fe00 7f00 3f80 1fc0 0fe0 07f0 03f8 01fc 00fe 007f 003e 001c 0008":
        "immersiveengineering:item/bullet_flare immersiveengineering:item/bullet_flare_layer",
    "0000 0000 0000 0600 0f00 1f80 1fc0 0fe0 07f0 03f8 01fc 00fe 007f 003e 001c 0008":
        "immersiveengineering:item/bullet_potion immersiveengineering:item/bullet_potion_layer",
    "0000 0000 0a50 1ff8 3ffc 1ff8 3ffc 1ff8 1ff8 3ffc 1ff8 3ffc 1ff8 0a50 0000 0000":
        "immersiveengineering:item/shader_0 immersiveengineering:item/shader_1 immersiveengineering:item/shader_2",
    "0000 0000 0000 1818 1c38 1e78 1e78 1e78 1e78 3e7c 7e7e 7e7e 781e 0000 0000 0000":
        "irons_spellbooks:item/netherite_mage_boots irons_spellbooks:item/netherite_mage_boots_overlay",
    "0000 3c3c 7ffe ffff ffff ffff 3ffc 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 0ff0 0660 0000":
        "irons_spellbooks:item/netherite_mage_chestplate irons_spellbooks:item/netherite_mage_chestplate_overlay",
    "01e0 03f0 07f8 0ffc 0ffe 0ffe 0ff8 7ffe ffff 7ffe 3ffc 1ff8 1e78 0e70 0660 0000":
        "irons_spellbooks:item/netherite_mage_helmet irons_spellbooks:item/netherite_mage_helmet_overlay",
    "0000 1e78 3ffc 7ffe 7ffe 3ffc 1ff8 1e78 1e78 1e78 1e78 1e78 1e78 1e78 0000 0000":
        "irons_spellbooks:item/netherite_mage_leggings irons_spellbooks:item/netherite_mage_leggings_overlay",
    "0000 0000 0000 1e78 3e7c 3e7c 3e7c 3e7c 7e7e 7e7e 7c3e 781e 0000 0000 0000 0000":
        "irons_spellbooks:item/wizard_boots irons_spellbooks:item/wizard_boots_overlay",
    "0000 0000 1c38 3ffc 7ffe 7ffe 7ffe 7ffe ffff ffff ffff ffff 3ffc 1ff8 0e70 0000":
        "irons_spellbooks:item/wizard_chestplate irons_spellbooks:item/wizard_chestplate_overlay",
    "0000 0000 01e0 03f0 07f8 0ffc 0ffe 0ffe 0ff8 7ffe ffff 7ffe 3ffc 03c0 0000 0000":
        "irons_spellbooks:item/wizard_helmet_hat irons_spellbooks:item/wizard_helmet_hat_overlay",
    "0000 07c0 07e0 03f0 03f0 07e0 07f0 1ffc 1ffc 1ffc 0ff8 0ff8 0ff8 07f0 07f0 0000":
        "malum:item/ether/ether_brazier_overlay",
    "0340 03e0 07f0 0ff8 0ff8 07f8 0ff8 0ff0 0ff8 1ff8 3ffc 7ffc 7ffc 7ff8 3ff0 1fe0":
        "malum:item/ether/iridescent_ether malum:item/ether/iridescent_ether_overlay",
    "0300 0760 0e70 0ff8 0ff8 0ff8 07f8 1ffc 1ffc 1ffc 0ff8 0ff8 0ff8 07f0 07f0 0000":
        "malum:item/ether/iridescent_ether_brazier malum:item/ether/iridescent_ether_brazier_overlay",
    "0300 07e0 0ff0 0ff8 0ff8 0ff8 07f8 1ffc 1ffc 1ffc 0ff8 0ff8 0ff8 07f0 07f0 0000":
        "malum:item/ether/tainted_ether_brazier malum:item/ether/twisted_ether_brazier",
    "0000 003f 007f 00fe 01fc 03fc 07fc 0ffc 07f8 1ff0 3fe0 3fc0 7f80 7b00 7000 0000":
        "malum:item/sundering_anchor malum:item/sundering_anchor_overlay",
    "001f 003f 007f 00ff 01fe 0fff 0fff 0fff 07ff 07fc 1ffc 1ffc 7f3c fc00 f800 e000":
        "malum:item/unwinding_chaos malum:item/unwinding_chaos_overlay",
    "0020 0078 003e 307f fc7e ffff fff2 fff0 fffc 7fff 3fff 3ffe 3fff 3e7f 3e1e 0c04":
        "man_of_many_planes:item/economy_plane man_of_many_planes:item/economy_plane_color",
    "0024 007e 007e 003f 307f 7cff fff8 7ff0 3ff0 3ffc 1fff 3fff 3ffe 7e64 1c00 1000":
        "man_of_many_planes:item/scarlet_biplane man_of_many_planes:item/scarlet_biplane_color",
    "0000 0000 0c30 3e7c 7e7e 7ffe 7ffe 3ffc 3ffc 1ff8 1ff8 1ff8 1ff8 0ff0 07e0 0000":
        "mekanism:item/mekasuit_bodyarmor mekanism:item/mekasuit_bodyarmor_tint_layer",
    "0000 0000 0000 0e70 1e78 1e78 1e78 1e78 1e78 3e7c 7e7e 7c3e 781e 0000 0000 0000":
        "mekanism:item/mekasuit_boots mekanism:item/mekasuit_boots_tint_layer",
    "0000 0000 0000 07e0 0ff0 1ff8 1ff8 1ff8 1ff8 1ff8 0ff0 07e0 03c0 0000 0000 0000":
        "mekanism:item/mekasuit_helmet mekanism:item/mekasuit_helmet_tint_layer",
    "0000 0000 1ff8 1ff8 1ff8 1ff8 1ff8 1e78 1e78 1e78 1e78 1e78 1e78 1e78 1e78 0000":
        "mekanism:item/mekasuit_pants mekanism:item/mekasuit_pants_tint_layer",
    "0000 0000 0180 07e0 0ff0 1ff8 1ff8 3ffc 3ffc 1ff8 1ff8 0ff0 07e0 0180 0000 0000":
        "minecraft:item/firework_star minecraft:item/firework_star_overlay",
    "0000 0000 0000 0e70 1e78 1e78 1e78 1e78 1e78 3e7c 7e7e 7e7e 781e 0000 0000 0000":
        "minecraft:item/leather_boots minecraft:item/leather_boots_overlay silentgear:item/boots/binding_generic silentgear:item/boots/tip_sharp silentgear:item/boots/tip_smooth"
        "",
    "0000 0000 0000 07e0 0ff0 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 0c30 0000 0000 0000 0000":
        "minecraft:item/leather_helmet minecraft:item/leather_helmet_overlay silentgear:item/helmet/binding_generic silentgear:item/helmet/tip_sharp silentgear:item/helmet/tip_smooth"
        "",
    "0000 0000 0180 07e0 0ff0 0ff0 1ff8 1ff8 3ffc 3ffc 3ffc 1ff8 1ff8 0ff0 03c0 0000":
        "minecraft:item/spawn_egg minecraft:item/spawn_egg_overlay mutantmonsters:item/spawn_egg mutantmonsters:item/spawn_egg_overlay",
    "0000 000c 003e 003e 007c 00fc 0138 03f8 07f8 0fb8 1f28 3e00 7c00 7800 3000 0000":
        "neovitae:item/alchemic_liquid neovitae:item/alchemic_ribbon neovitae:item/alchemic_vial",
    "0000 0000 0000 0038 0cf8 03f8 2ff0 0ff0 0fe0 0fe0 0fd0 1fd0 7800 7040 7000 0000":
        "neovitae:item/amethyst_throwing_dagger_partial neovitae:item/dagger_potion",
    "0000 03c0 07e0 07e0 0240 03c0 0240 0240 07e0 07e0 0ff0 0ff0 1ff8 1ff8 0ff0 0000":
        "neovitae:item/potionflask_outline neovitae:item/potionflask_overlay",
    "0000 0000 0000 0240 07e0 0660 0240 03c0 07e0 07e0 0ff0 0ff0 1ff8 1ff8 0ff0 0000":
        "neovitae:item/potionflask_outline_lingering neovitae:item/potionflask_overlay_lingering",
    "0000 0000 0030 0070 01f0 01f0 0220 03c0 07e0 07e0 0ff0 0ff0 1ff8 1ff8 0ff0 0000":
        "neovitae:item/potionflask_outline_throwable neovitae:item/potionflask_overlay_throwable",
    "0000 03c0 07f0 07f0 07f0 07f0 0260 03c0 07e0 07e0 0ff0 0ff0 1ff8 1ff8 0ff0 0000":
        "neovitae:item/potionflask_underlay neovitae:item/potionflask_underlay_top",
    "0000 0000 000e 003e 003c 003c 0068 00c0 0180 0300 0600 0400 0000 0000 0000 0000":
        "silentgear:item/arrow/binding_generic silentgear:item/arrow/main_generic_hc silentgear:item/arrow/main_generic_lc silentgear:item/arrow/rod_generic_hc "
        "silentgear:item/arrow/rod_generic_lc silentgear:item/arrow/tip_sharp",
    "0000 0060 00f0 01f0 03f8 03f8 01fc 00fc 01d8 0380 0700 0e00 1c00 3800 3000 0000":
        "silentgear:item/axe/binding_generic silentgear:item/axe/grip_wool silentgear:item/axe/main_generic_hc silentgear:item/axe/main_generic_lc silentgear:item/axe/rod_generic_hc "
        "silentgear:item/axe/rod_generic_lc silentgear:item/axe/tip_sharp silentgear:item/axe/tip_smooth",
    "0000 0000 0000 0070 0078 00f8 00fc 00fc 01d8 0380 0700 0e00 1c00 3800 3000 0000":
        "silentgear:item/axe/broken/main_generic_hc silentgear:item/axe/broken/main_generic_lc silentgear:item/axe/broken/tip_sharp silentgear:item/axe/broken/tip_smooth"
        "",
    "0007 01ff 02fd 07fe 0ffc 0ffe 3ffe fffe fffe 7ffc 3ff8 7ff0 7fc0 fec0 f000 e000":
        "silentgear:item/blueprint",
    "0000 00e0 03f0 0ff8 3ffc fffe ffff ffff ffff ffff 7fff 3ffc 1ff0 0fc0 0700 0000":
        "silentgear:item/blueprint_book_cover silentgear:item/blueprint_book_deco silentgear:item/blueprint_book_pages tombstone:item/book_part1 tombstone:item/book_part2"
        "",
    "0000 001e 00e1 03fe 07f4 0ff8 3ffc fffe fffe 7ff8 3ff0 5fe0 5f80 5e00 5000 2000":
        "silentgear:item/blueprint_bow",
    "0000 0000 00c0 01f8 03f8 0ff8 3ffc fffe fffe 7ff8 3ff0 1fe0 2f80 5600 6000 0000":
        "silentgear:item/blueprint_dagger",
    "0000 0180 02c0 05f8 0bf8 0ff8 3ffc fffe fffe 7ffc 3ff8 1ff0 2f80 5600 6000 0000":
        "silentgear:item/blueprint_hammer",
    "0000 0000 00fc 01e4 03f8 0ff8 3ffc fffe fffe 7ff8 3ff0 1fe0 2f80 3600 0000 0000":
        "silentgear:item/blueprint_knife",
    "0000 0000 00f8 01f4 03fc 0ffc 3ffc fffe fffe 7ff8 3ff0 3fe0 2f80 1e00 0000 0000":
        "silentgear:item/blueprint_shears",
    "0007 0009 00d1 01e2 03f4 0ff8 3ffc fffe fffe 7ff8 3ff0 1fe0 2fc0 d6c0 a000 e000":
        "silentgear:item/blueprint_sword",
    "0000 0060 00ec 01f4 03f8 0ffe 3ffe fffe fffe 7ff8 3ff0 1fe0 2f80 5600 a000 c000":
        "silentgear:item/blueprint_trident",
    "0000 001f 00ff 03fe 07e0 0f00 1c00 1c00 3800 3800 3800 7000 7000 7000 7000 6000":
        "silentgear:item/bow/binding_generic silentgear:item/bow/binding_generic_1 silentgear:item/bow/binding_generic_2 silentgear:item/bow/broken/bowstring_string "
        "silentgear:item/bow/grip_wool silentgear:item/bow/grip_wool_1 silentgear:item/bow/grip_wool_2 silentgear:item/bow/main_generic_hc silentgear:item/bow/main_generic_hc_1 "
        "silentgear:item/bow/main_generic_hc_2 silentgear:item/bow/main_generic_lc silentgear:item/bow/main_generic_lc_1 silentgear:item/bow/main_generic_lc_2 silentgear:item/bow/rod_generic_hc "
        "silentgear:item/bow/rod_generic_hc_1 silentgear:item/bow/rod_generic_hc_2 silentgear:item/bow/rod_generic_lc silentgear:item/bow/rod_generic_lc_1 silentgear:item/bow/rod_generic_lc_2 "
        "silentgear:item/bow/tip_sharp silentgear:item/bow/tip_sharp_1 silentgear:item/bow/tip_sharp_2 silentgear:item/bow/tip_smooth silentgear:item/bow/tip_smooth_1 "
        "silentgear:item/bow/tip_smooth_2",
    "0000 0000 00ff 03ff 07fe 0f00 1c00 1c00 3800 3800 3800 3800 3800 3800 3800 3000":
        "silentgear:item/bow/binding_generic_3 silentgear:item/bow/grip_wool_3 silentgear:item/bow/main_generic_hc_3 silentgear:item/bow/main_generic_lc_3 silentgear:item/bow/rod_generic_hc_3 "
        "silentgear:item/bow/rod_generic_lc_3 silentgear:item/bow/tip_sharp_3 silentgear:item/bow/tip_smooth_3",
    "0000 001f 00ff 03fe 07e4 0f08 1c10 1c20 3840 3880 3900 7200 7400 7800 7000 6000":
        "silentgear:item/bow/bowstring_string",
    "0000 001f 00ff 03fe 07e2 0f04 1c04 1c08 3810 3810 3820 70c0 7100 7600 7800 6000":
        "silentgear:item/bow/bowstring_string_1",
    "0000 001f 00ff 03fe 07e2 0f02 1c04 1c04 3808 3808 3800 7020 70c0 7300 7c00 6000":
        "silentgear:item/bow/bowstring_string_2",
    "0000 0000 00ff 03ff 07fe 0f02 1c02 1c04 3804 3804 3804 3800 3810 39e0 3e00 3000":
        "silentgear:item/bow/bowstring_string_3",
    "0000 0000 00f8 03f8 07e0 0f00 1c00 1c00 3800 3800 3800 7000 6000 0000 0000 0000":
        "silentgear:item/bow/broken/main_generic_hc silentgear:item/bow/broken/main_generic_lc silentgear:item/bow/broken/tip_sharp silentgear:item/bow/broken/tip_smooth"
        "",
    "0000 0000 01f0 0ff8 1ffc 1ffc 1f3c 3e38 3c30 3c00 3f80 3f80 1f00 0e00 0000 0000":
        "silentgear:item/bracelet/adornment_generic silentgear:item/bracelet/main_generic_hc silentgear:item/bracelet/main_generic_lc",
    "0008 00fc 1bfc 27e0 2f00 1f80 3fc0 3fe0 77f0 73f8 61f8 60fc e07e 601f 000f 0006":
        "silentgear:item/crossbow/binding_generic silentgear:item/crossbow/binding_generic_1 silentgear:item/crossbow/binding_generic_2 silentgear:item/crossbow/binding_generic_3 "
        "silentgear:item/crossbow/broken/bowstring_string silentgear:item/crossbow/grip_wool silentgear:item/crossbow/grip_wool_1 silentgear:item/crossbow/grip_wool_2 "
        "silentgear:item/crossbow/grip_wool_3 silentgear:item/crossbow/main_generic_hc silentgear:item/crossbow/main_generic_hc_1 silentgear:item/crossbow/main_generic_hc_2 "
        "silentgear:item/crossbow/main_generic_hc_3 silentgear:item/crossbow/main_generic_lc silentgear:item/crossbow/main_generic_lc_1 silentgear:item/crossbow/main_generic_lc_2 "
        "silentgear:item/crossbow/main_generic_lc_3 silentgear:item/crossbow/rod_generic_hc silentgear:item/crossbow/rod_generic_hc_1 silentgear:item/crossbow/rod_generic_hc_2 "
        "silentgear:item/crossbow/rod_generic_hc_3 silentgear:item/crossbow/rod_generic_lc silentgear:item/crossbow/rod_generic_lc_1 silentgear:item/crossbow/rod_generic_lc_2 "
        "silentgear:item/crossbow/rod_generic_lc_3 silentgear:item/crossbow/rod_iron silentgear:item/crossbow/tip_sharp silentgear:item/crossbow/tip_sharp_1 silentgear:item/crossbow/tip_sharp_2 "
        "silentgear:item/crossbow/tip_sharp_3 silentgear:item/crossbow/tip_smooth silentgear:item/crossbow/tip_smooth_1 silentgear:item/crossbow/tip_smooth_2 silentgear:item/crossbow/tip_smooth_3"
        "",
    "0008 00fc 1bfc 27e8 2f10 1fa0 3fc0 3fe0 77f0 73f8 65f8 68fc f07e 601f 000f 0006":
        "silentgear:item/crossbow/bowstring_string",
    "0008 00fc 1bfc 27e8 2f08 1f90 3fe0 3fe0 77f0 73f8 63f8 64fc f87e 601f 000f 0006":
        "silentgear:item/crossbow/bowstring_string_1",
    "0008 00fc 1bfc 27e8 2f08 1f88 3fd0 3ff0 77f0 73f8 61f8 63fc fc7e 601f 000f 0006":
        "silentgear:item/crossbow/bowstring_string_2",
    "0008 00fc 1bfc 27e8 2f08 1f88 3fc8 3fe8 77f8 73f8 61f8 60fc fffe 601f 000f 0006":
        "silentgear:item/crossbow/bowstring_string_3",
    "0000 00e0 1be0 27c0 2f00 1f80 3fc0 3fe0 77f0 73f8 61f8 00fc 007e 001f 000f 0006":
        "silentgear:item/crossbow/broken/main_generic_hc silentgear:item/crossbow/broken/main_generic_lc silentgear:item/crossbow/broken/tip_sharp silentgear:item/crossbow/broken/tip_smooth"
        "",
    "0000 0000 0000 0038 0078 00f8 01f0 0be0 1fc0 1f80 0f00 1f80 3b00 7000 6000 0000":
        "silentgear:item/dagger/binding_generic silentgear:item/dagger/grip_wool silentgear:item/dagger/main_generic_hc silentgear:item/dagger/main_generic_lc silentgear:item/dagger/rod_generic_hc "
        "silentgear:item/dagger/rod_generic_lc silentgear:item/dagger/tip_sharp silentgear:item/dagger/tip_smooth",
    "0000 0000 0000 0000 0000 0000 0100 0b80 1fc0 1f80 0f00 1f80 3b00 7000 6000 0000":
        "silentgear:item/dagger/broken/main_generic_hc silentgear:item/dagger/broken/main_generic_lc silentgear:item/dagger/broken/tip_sharp silentgear:item/dagger/broken/tip_smooth"
        "",
    "0000 0000 0ff0 3ffc 7e7e 7e7e 7e7e 7e7e 7e7e 7e7e 3e7c 3e7c 1c38 1818 0000 0000":
        "silentgear:item/elytra/binding_generic",
    "0000 0000 0ff0 3ffc 7e7e 7e7e 7e76 3e70 7e78 3e7c 1e7c 0e7c 1c28 1800 0000 0000":
        "silentgear:item/elytra/broken/binding_generic silentgear:item/elytra/broken/main_generic_hc silentgear:item/elytra/broken/main_generic_lc",
    "0000 0010 0038 007c 00fe 01ff 01fe 00fc 01f8 03b0 0700 0e00 3c00 3800 1800 0000":
        "silentgear:item/excavator/binding_generic silentgear:item/excavator/grip_wool silentgear:item/excavator/main_generic_hc silentgear:item/excavator/main_generic_lc "
        "silentgear:item/excavator/rod_generic_hc silentgear:item/excavator/rod_generic_lc silentgear:item/excavator/tip_sharp silentgear:item/excavator/tip_smooth"
        "",
    "0000 0000 0000 0040 00f8 01fc 01fc 00fc 01f8 03b0 0700 0e00 3c00 3800 1800 0000":
        "silentgear:item/excavator/broken/main_generic_hc silentgear:item/excavator/broken/main_generic_lc silentgear:item/excavator/broken/tip_sharp silentgear:item/excavator/broken/tip_smooth"
        "",
    "0000 0000 0006 000e 001c 0038 0070 00e0 01c0 0380 0700 0f80 1f80 3b20 3030 0000":
        "silentgear:item/fishing_rod/binding_generic silentgear:item/fishing_rod/grip_wool silentgear:item/fishing_rod/main_generic_hc silentgear:item/fishing_rod/main_generic_lc "
        "silentgear:item/fishing_rod/rod_generic_hc silentgear:item/fishing_rod/rod_generic_lc silentgear:item/fishing_rod/tip_sharp silentgear:item/fishing_rod/tip_smooth"
        "",
    "0000 0006 000e 001e 003c 0078 00f0 01e0 03c0 0780 0700 0f80 1f80 3b20 3030 0000":
        "silentgear:item/fishing_rod/bowstring_string silentgear:item/fishing_rod/cast/bowstring_string",
    "0000 0006 000e 001e 003e 007a 00f1 01e0 03c0 0780 0700 0f80 1f80 3b20 3030 0000":
        "silentgear:item/fishing_rod/broken/bowstring_string",
    "0000 0000 0006 000e 001c 0038 0070 00e0 01c0 0380 0700 0f80 1f80 3b00 3000 0000":
        "silentgear:item/fishing_rod/broken/main_generic_hc silentgear:item/fishing_rod/broken/main_generic_lc silentgear:item/fishing_rod/broken/tip_sharp silentgear:item/fishing_rod/broken/tip_smooth "
        "silentgear:item/fishing_rod/cast/main_generic_hc silentgear:item/fishing_rod/cast/main_generic_lc silentgear:item/fishing_rod/cast/tip_sharp silentgear:item/fishing_rod/cast/tip_smooth"
        "",
    "0000 0000 0006 000e 001e 003a 0072 00e2 01c2 0382 0704 0f84 1f88 3b20 3030 0000":
        "silentgear:item/fishing_rod/line",
    "0180 03c0 07e0 0ffc 0ffc 07fc 03fe 01fe 01fe 03fc 0738 0e00 1c00 3800 3000 0000":
        "silentgear:item/hammer/binding_generic silentgear:item/hammer/grip_wool silentgear:item/hammer/main_generic_hc silentgear:item/hammer/main_generic_lc silentgear:item/hammer/rod_generic_hc "
        "silentgear:item/hammer/rod_generic_lc silentgear:item/hammer/tip_sharp silentgear:item/hammer/tip_smooth",
    "0000 0000 0020 007c 007c 00fc 00fe 01fe 01fe 03dc 0700 0e00 1c00 3800 3000 0000":
        "silentgear:item/hammer/broken/main_generic_hc silentgear:item/hammer/broken/main_generic_lc silentgear:item/hammer/broken/tip_sharp silentgear:item/hammer/broken/tip_smooth"
        "",
    "0000 01c0 03e0 01fc 007c 003c 0078 00e0 01c0 0380 0700 0e00 1c00 3800 3000 0000":
        "silentgear:item/hoe/binding_generic silentgear:item/hoe/grip_wool silentgear:item/hoe/main_generic_hc silentgear:item/hoe/main_generic_lc silentgear:item/hoe/rod_generic_hc "
        "silentgear:item/hoe/rod_generic_lc silentgear:item/hoe/tip_sharp silentgear:item/hoe/tip_smooth",
    "0000 0000 0020 00fc 007c 003c 0078 00e0 01c0 0380 0700 0e00 1c00 3800 3000 0000":
        "silentgear:item/hoe/broken/main_generic_hc silentgear:item/hoe/broken/main_generic_lc silentgear:item/hoe/broken/tip_sharp silentgear:item/hoe/broken/tip_smooth"
        "",
    "0007 000f 001e 003c 0078 00f0 01e0 03c0 0780 2f00 1e00 1c00 3c00 7200 e000 c000":
        "silentgear:item/katana/binding_generic silentgear:item/katana/grip_wool silentgear:item/katana/main_generic_hc silentgear:item/katana/main_generic_lc silentgear:item/katana/rod_generic_hc "
        "silentgear:item/katana/rod_generic_lc silentgear:item/katana/tip_sharp silentgear:item/katana/tip_smooth",
    "0000 0000 0000 0000 0000 0000 0180 0380 0780 2f00 1e00 1c00 3c00 7200 e000 c000":
        "silentgear:item/katana/broken/main_generic_hc silentgear:item/katana/broken/main_generic_lc silentgear:item/katana/broken/tip_sharp silentgear:item/katana/broken/tip_smooth"
        "",
    "0000 0000 003c 00fc 01f8 03f0 07e0 0fc0 0f80 0700 0e00 1c00 3800 3000 0000 0000":
        "silentgear:item/knife/binding_generic silentgear:item/knife/grip_wool silentgear:item/knife/main_generic_hc silentgear:item/knife/main_generic_lc silentgear:item/knife/rod_generic_hc "
        "silentgear:item/knife/rod_generic_lc silentgear:item/knife/tip_sharp silentgear:item/knife/tip_smooth",
    "0000 0000 011e 007e 01bc 03d8 07d0 0fc0 0f90 0700 0e00 1c00 3800 3000 0000 0000":
        "silentgear:item/knife/broken/main_generic_hc silentgear:item/knife/broken/main_generic_lc silentgear:item/knife/broken/tip_sharp silentgear:item/knife/broken/tip_smooth"
        "",
    "0000 0000 0ff0 1ff8 1ff8 1ff8 1ff8 1e78 1e78 1e78 1e78 1e78 1e78 1e78 0000 0000":
        "silentgear:item/leggings/binding_generic silentgear:item/leggings/tip_sharp silentgear:item/leggings/tip_smooth",
    "0060 00f6 01fe 03fc 07fe 07ff 03ff 01fe 03fc 0778 0e30 1c00 3800 f000 e000 e000":
        "silentgear:item/mace/binding_generic silentgear:item/mace/grip_wool silentgear:item/mace/main_generic_hc silentgear:item/mace/main_generic_lc silentgear:item/mace/rod_generic_hc "
        "silentgear:item/mace/rod_generic_lc silentgear:item/mace/tip_sharp silentgear:item/mace/tip_smooth",
    "0000 0010 001e 001c 017e 01fe 03f8 01f8 03e0 0740 0e00 1c00 3800 7000 c000 6000":
        "silentgear:item/mace/broken/main_generic_hc silentgear:item/mace/broken/main_generic_lc silentgear:item/mace/broken/tip_sharp silentgear:item/mace/broken/tip_smooth"
        "",
    "001f 003f 007f 00fe 00fc 01f8 01f0 03e0 07c0 0f80 1f00 1e00 3c00 7800 f000 6000":
        "silentgear:item/machete/binding_generic silentgear:item/machete/grip_wool silentgear:item/machete/main_generic_hc silentgear:item/machete/main_generic_lc "
        "silentgear:item/machete/rod_generic_hc silentgear:item/machete/rod_generic_lc silentgear:item/machete/tip_sharp silentgear:item/machete/tip_smooth",
    "0000 0000 0000 0000 0000 0000 0100 0380 0780 0f80 1f00 1e00 3c00 7800 f000 6000":
        "silentgear:item/machete/broken/main_generic_hc silentgear:item/machete/broken/main_generic_lc silentgear:item/machete/broken/tip_sharp silentgear:item/machete/broken/tip_smooth"
        "",
    "0040 00e0 01f0 01fc 00fc 003e 007f 00e7 01c7 0382 0700 0e00 1c00 3800 3000 0000":
        "silentgear:item/mattock/binding_generic silentgear:item/mattock/grip_wool silentgear:item/mattock/main_generic_hc silentgear:item/mattock/main_generic_lc "
        "silentgear:item/mattock/rod_generic_hc silentgear:item/mattock/rod_generic_lc silentgear:item/mattock/tip_sharp silentgear:item/mattock/tip_smooth",
    "0000 0020 0070 007c 007c 003e 007f 00e7 01c3 0380 0700 0e00 1c00 3800 3000 0000":
        "silentgear:item/mattock/broken/main_generic_hc silentgear:item/mattock/broken/main_generic_lc silentgear:item/mattock/broken/tip_sharp silentgear:item/mattock/broken/tip_smooth"
        "",
    "0000 0000 0000 4002 6006 700e 700e 381c 1e78 1ff8 0ff0 07e0 03c0 0000 0000 0000":
        "silentgear:item/necklace/adornment_generic silentgear:item/necklace/main_generic_hc silentgear:item/necklace/main_generic_lc",
    "0000 0000 07e0 0ff0 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 0ff0 07e0 0000":
        "silentgear:item/paint silentgear:item/paint_bucket",
    "0000 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 0000":
        "silentgear:item/part/tip_shine sophisticatedbackpacks:item/sleeping_upgrade sophisticatedbackpacks:item/sleeping_upgrade_tint",
    "0000 00c0 01e0 03fc 07fc 03fc 007c 00ee 01ce 038e 070e 0e1e 1c3c 3838 3010 0000":
        "silentgear:item/paxel/binding_generic silentgear:item/paxel/grip_wool silentgear:item/paxel/main_generic_hc silentgear:item/paxel/main_generic_lc silentgear:item/paxel/rod_generic_hc "
        "silentgear:item/paxel/rod_generic_lc silentgear:item/paxel/tip_sharp silentgear:item/paxel/tip_smooth",
    "0000 0000 0000 001c 003c 007c 007c 00ee 01cc 0380 0700 0e00 1c00 3800 3000 0000":
        "silentgear:item/paxel/broken/main_generic_hc silentgear:item/paxel/broken/main_generic_lc silentgear:item/paxel/broken/tip_sharp silentgear:item/paxel/broken/tip_smooth"
        "",
    "0000 0000 03e0 07fc 0ffc 003c 007e 00ee 01ce 038e 070e 0e0c 1c08 3800 3000 0000":
        "silentgear:item/pickaxe/binding_generic silentgear:item/pickaxe/grip_wool silentgear:item/pickaxe/main_generic_hc silentgear:item/pickaxe/main_generic_lc "
        "silentgear:item/pickaxe/rod_generic_hc silentgear:item/pickaxe/rod_generic_lc silentgear:item/pickaxe/tip_sharp silentgear:item/pickaxe/tip_smooth",
    "0000 0000 0020 007c 007c 003c 007e 00ee 01cc 0380 0700 0e00 1c00 3800 3000 0000":
        "silentgear:item/pickaxe/broken/main_generic_hc silentgear:item/pickaxe/broken/main_generic_lc silentgear:item/pickaxe/broken/tip_sharp silentgear:item/pickaxe/broken/tip_smooth"
        "",
    "0000 00c0 01e0 01f0 00f8 007c 007e 00ee 01ce 038e 0704 0e00 1c00 3800 3000 0000":
        "silentgear:item/prospector_hammer/binding_generic silentgear:item/prospector_hammer/grip_wool silentgear:item/prospector_hammer/main_generic_hc silentgear:item/prospector_hammer/main_generic_lc "
        "silentgear:item/prospector_hammer/rod_generic_hc silentgear:item/prospector_hammer/rod_generic_lc silentgear:item/prospector_hammer/tip_sharp silentgear:item/prospector_hammer/tip_smooth"
        "",
    "0000 0000 0020 0070 0070 003c 007e 00ee 01cc 0380 0700 0e00 1c00 3800 3000 0000":
        "silentgear:item/prospector_hammer/broken/main_generic_hc silentgear:item/prospector_hammer/broken/main_generic_lc silentgear:item/prospector_hammer/broken/tip_sharp "
        "silentgear:item/prospector_hammer/broken/tip_smooth",
    "0000 03c0 07e0 07e0 07e0 0ff0 1ff8 1e78 1e78 1ff8 0ff0 07e0 03c0 0000 0000 0000":
        "silentgear:item/ring/adornment_generic silentgear:item/ring/main_generic_hc silentgear:item/ring/main_generic_lc",
    "0000 2000 7000 f800 7e00 7f80 1fe0 1ff8 07fc 07fe 01fb 01fb 007e 0074 0000 0000":
        "silentgear:item/saw/binding_generic silentgear:item/saw/grip_wool silentgear:item/saw/main_generic_hc silentgear:item/saw/main_generic_lc silentgear:item/saw/rod_generic_hc "
        "silentgear:item/saw/rod_generic_lc silentgear:item/saw/tip_sharp silentgear:item/saw/tip_smooth",
    "0000 2000 7000 f800 7e00 3f80 1fe0 0ff8 07fc 03fe 01fb 00fb 007e 0034 0000 0000":
        "silentgear:item/saw/broken/main_generic_hc silentgear:item/saw/broken/main_generic_lc silentgear:item/saw/broken/tip_sharp silentgear:item/saw/broken/tip_smooth"
        "",
    "0000 0000 00f8 01f4 03ec 07dc 0fbc 0e7c 1c78 1cf0 1fe0 27c0 2700 1800 0000 0000":
        "silentgear:item/shears/binding_generic silentgear:item/shears/grip_wool silentgear:item/shears/main_generic_hc silentgear:item/shears/main_generic_lc silentgear:item/shears/rod_generic_hc "
        "silentgear:item/shears/rod_generic_lc silentgear:item/shears/tip_sharp silentgear:item/shears/tip_smooth",
    "0000 0000 00f8 01c4 03c4 078c 0f9c 0e5c 1c78 1cf0 1fe0 27c0 2700 1800 0000 0000":
        "silentgear:item/shears/broken/main_generic_hc silentgear:item/shears/broken/main_generic_lc silentgear:item/shears/broken/tip_sharp silentgear:item/shears/broken/tip_smooth"
        "",
    "0180 03c0 3ffc 3ffc 3ffc 7ffe 7ffe 7ffe 7ffe 3ffc 3ffc 3ffc 3ffc 1ff8 1ff8 0ff0":
        "silentgear:item/shield/main_generic_hc silentgear:item/shield/main_generic_lc silentgear:item/shield/rod_generic_lc",
    "0000 0000 001c 003e 007e 00fe 007c 00f8 01d0 0380 0700 0e00 3c00 3800 1800 0000":
        "silentgear:item/shovel/binding_generic silentgear:item/shovel/grip_wool silentgear:item/shovel/main_generic_hc silentgear:item/shovel/main_generic_lc silentgear:item/shovel/rod_generic_hc "
        "silentgear:item/shovel/rod_generic_lc silentgear:item/shovel/tip_sharp silentgear:item/shovel/tip_smooth",
    "0000 0000 0000 0000 0060 00e0 0078 00f8 01d0 0380 0700 0e00 3c00 3800 1800 0000":
        "silentgear:item/shovel/broken/main_generic_hc silentgear:item/shovel/broken/main_generic_lc silentgear:item/shovel/broken/tip_sharp silentgear:item/shovel/broken/tip_smooth"
        "",
    "0070 00f8 007c 001c 001e 000e 000e 040e 0e1e 0ffc 07f8 0ff0 1c00 3800 3000 0000":
        "silentgear:item/sickle/binding_generic silentgear:item/sickle/grip_wool silentgear:item/sickle/main_generic_hc silentgear:item/sickle/main_generic_lc silentgear:item/sickle/rod_generic_hc "
        "silentgear:item/sickle/rod_generic_lc silentgear:item/sickle/tip_sharp silentgear:item/sickle/tip_smooth",
    "0000 0000 0000 0000 0000 0000 0000 0400 0e10 0ff8 07f8 0ff0 1c00 3800 3000 0000":
        "silentgear:item/sickle/broken/main_generic_hc silentgear:item/sickle/broken/main_generic_lc silentgear:item/sickle/broken/tip_sharp silentgear:item/sickle/broken/tip_smooth"
        "",
    "0000 180c 180c 180c 1c1c 0e38 07f0 03e0 01c0 01c0 01c0 01c0 01c0 01c0 0080 0000":
        "silentgear:item/slingshot/binding_generic silentgear:item/slingshot/binding_generic_1 silentgear:item/slingshot/binding_generic_2 silentgear:item/slingshot/binding_generic_3 "
        "silentgear:item/slingshot/bowstring_string_3 silentgear:item/slingshot/broken/bowstring_string silentgear:item/slingshot/grip_wool silentgear:item/slingshot/grip_wool_1 "
        "silentgear:item/slingshot/grip_wool_2 silentgear:item/slingshot/grip_wool_3 silentgear:item/slingshot/main_generic_hc silentgear:item/slingshot/main_generic_hc_1 "
        "silentgear:item/slingshot/main_generic_hc_2 silentgear:item/slingshot/main_generic_hc_3 silentgear:item/slingshot/main_generic_lc silentgear:item/slingshot/main_generic_lc_1 "
        "silentgear:item/slingshot/main_generic_lc_2 silentgear:item/slingshot/main_generic_lc_3 silentgear:item/slingshot/rod_generic_hc silentgear:item/slingshot/rod_generic_hc_1 "
        "silentgear:item/slingshot/rod_generic_hc_2 silentgear:item/slingshot/rod_generic_hc_3 silentgear:item/slingshot/rod_generic_lc silentgear:item/slingshot/rod_generic_lc_1 "
        "silentgear:item/slingshot/rod_generic_lc_2 silentgear:item/slingshot/rod_generic_lc_3 silentgear:item/slingshot/tip_sharp silentgear:item/slingshot/tip_sharp_1 "
        "silentgear:item/slingshot/tip_sharp_2 silentgear:item/slingshot/tip_sharp_3 silentgear:item/slingshot/tip_smooth silentgear:item/slingshot/tip_smooth_1 "
        "silentgear:item/slingshot/tip_smooth_2 silentgear:item/slingshot/tip_smooth_3",
    "0000 180c 1ffc 180c 1c1c 0e38 07f0 03e0 01c0 01c0 01c0 01c0 01c0 01c0 0080 0000":
        "silentgear:item/slingshot/bowstring_string",
    "0000 180c 1c1c 1bec 1c1c 0e38 07f0 03e0 01c0 01c0 01c0 01c0 01c0 01c0 0080 0000":
        "silentgear:item/slingshot/bowstring_string_1",
    "0000 180c 180c 1e3c 1ddc 0e38 07f0 03e0 01c0 01c0 01c0 01c0 01c0 01c0 0080 0000":
        "silentgear:item/slingshot/bowstring_string_2",
    "0000 0000 1000 1808 1c1c 0e38 07f0 03e0 01c0 01c0 01c0 01c0 01c0 01c0 0080 0000":
        "silentgear:item/slingshot/broken/main_generic_hc silentgear:item/slingshot/broken/main_generic_lc silentgear:item/slingshot/broken/tip_sharp silentgear:item/slingshot/broken/tip_smooth"
        "",
    "0000 000e 001e 007e 003c 0078 00e8 01c0 0380 0700 0e00 1c00 3800 7000 6000 0000":
        "silentgear:item/spear/binding_generic silentgear:item/spear/grip_wool silentgear:item/spear/main_generic_hc silentgear:item/spear/main_generic_lc silentgear:item/spear/rod_generic_hc "
        "silentgear:item/spear/rod_generic_lc silentgear:item/spear/tip_iron silentgear:item/spear/tip_sharp silentgear:item/spear/tip_smooth",
    "0000 0000 0010 007c 003c 0078 00e8 01c0 0380 0700 0e00 1c00 3800 7000 6000 0000":
        "silentgear:item/spear/broken/main_generic_hc silentgear:item/spear/broken/main_generic_lc silentgear:item/spear/broken/tip_sharp silentgear:item/spear/broken/tip_smooth"
        "",
    "0007 000f 001f 003e 007c 00f8 31f0 3be0 1fc0 1f80 0f00 1f80 3bc0 f0c0 e000 e000":
        "silentgear:item/sword/binding_generic silentgear:item/sword/grip_wool silentgear:item/sword/guard_generic_hc silentgear:item/sword/guard_generic_lc silentgear:item/sword/main_generic_hc "
        "silentgear:item/sword/main_generic_lc silentgear:item/sword/rod_generic_hc silentgear:item/sword/rod_generic_lc silentgear:item/sword/tip_sharp silentgear:item/sword/tip_smooth"
        "",
    "0000 0000 0000 0000 0000 0000 3100 3b00 1f80 1f80 0f00 1f80 3bc0 f0c0 e000 e000":
        "silentgear:item/sword/broken/main_generic_hc silentgear:item/sword/broken/main_generic_lc silentgear:item/sword/broken/tip_sharp silentgear:item/sword/broken/tip_smooth"
        "",
    "0000 0060 00ec 01dc 01b8 01f6 01ee 01fc 03f8 0700 0e00 1c00 3800 7000 e000 c000":
        "silentgear:item/trident/binding_generic silentgear:item/trident/grip_wool silentgear:item/trident/main_generic_hc silentgear:item/trident/main_generic_lc "
        "silentgear:item/trident/rod_generic_hc silentgear:item/trident/rod_generic_lc silentgear:item/trident/tip_sharp silentgear:item/trident/tip_smooth",
    "0000 0000 0000 0100 01b0 01f0 01e8 01f8 03f8 0700 0e00 1c00 3800 7000 e000 c000":
        "silentgear:item/trident/broken/main_generic_hc silentgear:item/trident/broken/main_generic_lc silentgear:item/trident/broken/tip_sharp silentgear:item/trident/broken/tip_smooth"
        "",
    "0000 03c0 0ff0 0ff0 0ff0 0ff0 0ff0 0ff0 0ff0 1ff8 1ff8 1ff8 1ff8 0ff0 03c0 0000":
        "species:item/speclight species:item/speclight_overlay",
    "0000 0000 781e 7c3e 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 7ffe 0ff0 07e0 0000":
        "stellaris:item/spacesuit_chestplate stellaris:item/spacesuit_chestplate_overlay",
    "0000 0000 1ff8 1ff8 1ff8 1ff8 1ff8 1e78 1e78 1e78 1e78 1e78 1e78 1e78 0000 0000":
        "stellaris:item/spacesuit_leggings stellaris:item/spacesuit_leggings_overlay",
    "0000 0180 07e0 3ffc 3ffc 0ff0 0ff0 0ff0 0ff0 0ff0 0ff0 0ff0 07e0 0180 03c0 0000":
        "thaumaturge:item/banner_cloth thaumaturge:item/banner_cultist thaumaturge:item/banner_stand thaumaturge:item/banner_symbol",
    "0000 0000 7c3e 7c3e 7e7e 7ffe 7ffe 7ffe 1ff8 1ff8 1ff8 1ff8 3ffc 3ffc 0000 0000":
        "thaumaturge:item/cloth_chest thaumaturge:item/cloth_chest_over",
    "0000 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1e78 3e7c 3e7c 3e7c 0000 0000":
        "thaumaturge:item/cloth_legs thaumaturge:item/cloth_legs_over",
    "0000 0e00 1f00 3f80 7f80 7f80 7ff0 3ff8 1ffc 0ffe 07fe 03fe 01fc 00f8 0070 0000":
        "thaumaturge:item/research_note_complete thaumaturge:item/research_note_complete_overlay",
    "000e 603e 787e 7cfc 3ef8 1fe0 03c0 0ff0 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 0ff0 03c0":
        "thaumaturge:item/verdant_charm thaumaturge:item/verdant_charm_over_0 thaumaturge:item/verdant_charm_over_1 thaumaturge:item/verdant_charm_over_2",
    "0000 7c3e 7c3e 7e7e 7ffe 7ffe 7ffe 1ff8 1ff8 1ff8 1ff8 1ff8 3ffc 7ffe 700e 0000":
        "thaumaturge:item/void_robe_chest thaumaturge:item/void_robe_chest_over",
    "0000 0000 0ff0 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 3ffc 7c3e 7c3e 781e 0000 0000":
        "thaumaturge:item/void_robe_legs thaumaturge:item/void_robe_legs_over",
    "0000 0000 003c 007c 00f8 01f0 03e0 07c0 0f80 0700 0e00 1d00 3800 3000 0000 0000":
        "twilightdelight:item/ice_knife_clear twilightdelight:item/ice_knife_solid",
    "0000 0000 781e fc3f fe7f ffff ffff ffff 1ff8 1ff8 1ff8 0ff0 0ff0 0b50 0000 0000":
        "twilightforest:item/arctic_chestplate twilightforest:item/arctic_chestplate_0",
    "0000 0000 0ff0 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 0e70 0000":
        "twilightforest:item/arctic_leggings twilightforest:item/arctic_leggings_0",
    "0000 03c0 07e0 07e0 02c0 0d30 1168 16a8 1d18 1ff8 1ff8 1ff8 1ff8 1ff8 0ff0 0000":
        "twilightforest:item/brittle_potion_flask_2",
    "0000 03c0 07e0 07e0 02c0 0d30 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 0ff0 0000":
        "twilightforest:item/brittle_potion_flask_3 twilightforest:item/brittle_potion_flask_damaged",
    "0000 03c0 07e0 07e0 0240 0c30 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 1ff8 0ff0 0000":
        "twilightforest:item/brittle_potion_flask_labelled twilightforest:item/brittle_potion_flask_splintered",
    "0100 0180 03a0 0bb0 0bd0 1ff8 1ff8 1ff8 3ffc 3ffc 3ffc 1ff8 0ff0 03c0 0000 0000":
        "twilightforest:item/exanimate_flames twilightforest:item/exanimate_powder",
    "0000 03c0 03c0 07e0 0240 1c38 3ffc 3ffc 3ffc 1ff8 1ff8 1ff8 1ff8 0ff0 0ff0 07e0":
        "twilightforest:item/greater_potion_flask twilightforest:item/greater_potion_flask_3",
    "0000 03c0 03c0 07e0 0240 1c38 2004 2604 2404 1ff8 1ff8 1ff8 1ff8 0ff0 0ff0 07e0":
        "twilightforest:item/greater_potion_flask_2",
    "4000 6006 30ff 1bfe 0ffa 0704 1f04 1d88 38d0 3870 3820 38c0 3900 7600 7800 2000":
        "twilightforest:item/ice_bow_clear_pulling_0 twilightforest:item/ice_bow_solid_pulling_0",
    "0000 2000 301e 1bff 0ffe 07e2 1f02 1d84 1cc4 1c68 1c38 3810 3860 3980 3e00 1000":
        "twilightforest:item/ice_bow_clear_pulling_1 twilightforest:item/ice_bow_solid_pulling_1",
    "0000 0000 1000 1b86 0fff 07fe 1f7a 1d82 1cc4 0e64 0e34 0e18 0e10 1ce0 1f00 0800":
        "twilightforest:item/ice_bow_clear_pulling_2 twilightforest:item/ice_bow_solid_pulling_2",
    "0007 001f 003f 007e 00fe 01fc 03f8 07f0 07e0 0fc0 0f80 1e00 3800 f000 e000 e000":
        "twilightforest:item/ice_sword_clear twilightforest:item/ice_sword_solid",
    "0000 0000 0000 1ff8 3ffc 3ffc 3ffc 3ffc 3ffc 3ffc 1ff8 1ff8 0ff0 07e0 0180 0000":
        "twilightforest:item/lich_shield_fill twilightforest:item/lich_shield_frame",
    "0000 0000 3e7c 7ffe ffff ffff ffff 7ffe bffd 5ffa 1ff8 1ff8 1e78 1c38 0810 0000":
        "vampirism:item/armor_of_swiftness_chest_enhanced vampirism:item/armor_of_swiftness_chest_enhanced_overlay vampirism:item/armor_of_swiftness_chest_ultimate "
        "vampirism:item/armor_of_swiftness_chest_ultimate_overlay",
    "0000 0000 3e7c 7ffe ffff ffff ffff 3ffc 1ff8 1ff8 1ff8 1ff8 1e78 1c38 0810 0000":
        "vampirism:item/armor_of_swiftness_chest_normal vampirism:item/armor_of_swiftness_chest_normal_overlay",
    "0000 0000 0ff0 1ff8 1ff8 1ff8 1ff8 1e78 1e78 1e78 1e78 1e78 3e7c 3e7c 3e7c 0000":
        "vampirism:item/armor_of_swiftness_legs_ultimate vampirism:item/armor_of_swiftness_legs_ultimate_overlay",
    "0000 03f0 0ff8 1ffc 3c0e 398e 1ffe 0ffc 1ff8 3fc0 3fc0 3fc0 3fc0 1f80 0f00 0600":
        "vampirism:item/vampire_amulet_layer0 vampirism:item/vampire_amulet_layer1",
    "0000 0ff0 1ff8 1ff8 1ff8 0ff0 1ff8 1ff8 3ffc 1ff8 0ff0 07e0 0660 0660 0240 0000":
        "vampirism:item/vampire_obi_belt_layer0 vampirism:item/vampire_obi_belt_layer1",
    "0000 0000 0000 00f0 07f8 0ffc 0ffc 0fbc 1f7c 1efc 1ff8 1ff0 0fe0 07c0 0000 0000":
        "vampirism:item/vampire_ring_layer0 vampirism:item/vampire_ring_layer1",
}
