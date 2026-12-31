// Vyx-Craft Tiered Domain Tags, Boss Remembrance Tags, Realm Tags, and Portal Activator Tags
// All item IDs verified against the installed NeoForge 1.21.1 mod jars.

ServerEvents.tags('item', event => {
  // === Portal Activator Gate: Twilight Forest requires vyx:twilight_key ===
  event.removeAll('twilightforest:portal/activator')
  event.add('twilightforest:portal/activator', 'vyx:twilight_key')

  // === BOSS REMEMBRANCE TAGS (Tiers 1-4) ===
  // Recipes consume a listed trophy. A boss's combat rating can differ from its trophy tier.
  event.add('vyx:boss_t1', [
    'mowziesmobs:wrought_helmet',
    'mowziesmobs:ice_crystal',
    'mowziesmobs:sol_visage',
    'mobs_of_mythology:automaton_head',
    'bosses_of_mass_destruction:void_thorn',
    'graveyard:corruption',
    'block_factorys_bosses:ice_gauntlet',
    'twilightforest:lich_trophy',
  ])
  event.add('vyx:boss_t2', [
    'twilightforest:hydra_trophy',
    'aether:victory_medal',
    'deep_aether:medal_of_honor',
    'bosses_of_mass_destruction:blazing_eye',
    'bosses_of_mass_destruction:obsidian_heart',
    'aquamirae:abyssal_amethyst',
    'block_factorys_bosses:underworld_arena_key',
    'vyx:remembrance_briar_king',
    'vyx:remembrance_tempest_wyrm',
    'vyx:remembrance_cinderlord',
    'vyx:remembrance_drowned_regent',
    'divinerpg:fury_fire',
    'goety:ravaging_scroll',
    'vampirism:pure_blood_3',
  ])
  event.add('vyx:boss_t3', [
    'iceandfire:fire_dragon_heart',
    'iceandfire:ice_dragon_heart',
    'iceandfire:lightning_dragon_heart',
    'darkdoppelganger:shadow_orb',
    'legendary_monsters:corrupted_soul',
    'legendary_monsters:withered_horn',
    'block_factorys_bosses:dragon_skull',
    'bosses_of_mass_destruction:ancient_anima',
    'minecraft:nether_star',
    'vyx:remembrance_rotking',
    'vyx:remembrance_fallen_constellation',
    'vyx:remembrance_sanguine_sovereign',
    'divinerpg:eden_heart',
    'divinerpg:wildwood_heart',
    'divinerpg:apalachia_heart',
    'goety:forbidden_fragment',
    'vampirism:pure_blood_4',
  ])
  event.add('vyx:boss_t4', [
    'deeperdarker:heart_of_the_deep',
    'cataclysm:ignitium_ingot',
    'cataclysm:witherite_ingot',
    'cataclysm:void_core',
    'cataclysm:cursium_ingot',
    'vyx:remembrance_outer_warden',
    'vyx:remembrance_hollow_choir',
    'vyx:remembrance_void_herald',
    'divinerpg:skythern_heart',
    'divinerpg:mortum_heart',
    'divinerpg:arksiane_lump',
    'goety:void_echo',
  ])

  // === TECH DOMAIN TAGS (any advanced Tech mod in the tier works) ===
  event.add('vyx:tech_t1', [
    'create:precision_mechanism',
    '#c:ingots/brass',
    'create:electron_tube',
    'powah:steel_energized',
    'ae2:logic_processor',
    'immersive_aircraft:engine',
    'sophisticatedstorage:upgrade_base',
    'mobs_of_mythology:gear',
    'mekanism:basic_control_circuit',
    'mekanism:alloy_infused',
    'mekanism:ingot_osmium',
    'immersiveengineering:component_iron',
    'pneumaticcraft:ingot_iron_compressed',
    'enderio:conductive_alloy_ingot',
  ])
  event.add('vyx:tech_t2', [
    'create:sturdy_sheet',
    'powah:crystal_blazing',
    'powah:dielectric_casing',
    'ae2:calculation_processor',
    'ae2:engineering_processor',
    'ae2:fluix_pearl',
    'oritech:biosteel_ingot',
    'oritech:machine_core_2',
    'mekanism:advanced_control_circuit',
    'mekanism:alloy_reinforced',
    'mekanism:steel_casing',
    'immersiveengineering:component_electronic',
    'pneumaticcraft:printed_circuit_board',
    'enderio:energetic_alloy_ingot',
    'aeronautics:levitite',
  ])
  event.add('vyx:tech_t3', [
    // Not fluxite: one charged amethyst makes it, and this tag feeds the Tier 4 gates.
    'oritech:enderic_compound',
    'oritech:adamant_ingot',
    'oritech:duratium_ingot',
    'oritech:machine_core_4',
    'powah:crystal_niotic',
    'powah:ender_core',
    'hostilenetworks:prediction_matrix',
    'computercraft:wireless_modem_advanced',
    'mekanism:elite_control_circuit',
    'mekanism:alloy_atomic',
    'mekanism:ingot_refined_obsidian',
    'mekanism:hdpe_pellet',
    'appmek:chemical_cell_housing',
    'immersiveengineering:component_electronic_adv',
    'enderio:vibrant_alloy_ingot',
    'enderio:end_steel_ingot',
    'pneumaticcraft:advanced_pressure_tube',
    'aeronautics:gyroscopic_propeller_bearing',
  ])
  event.add('vyx:tech_t4', [
    'powah:crystal_spirited',
    'powah:crystal_nitro',
    'ae2:quantum_entangled_singularity',
    'oritech:prometheum_ingot',
    'oritech:plutonium_pellet',
    'oritech:machine_core_6',
    'mekanism:ultimate_control_circuit',
    'mekanism:pellet_polonium',
    'mekanism:pellet_plutonium',
    'mekanism:pellet_antimatter',
    'enderio:octadic_capacitor',
    'appliedas:astral_processor',
  ])

  // === WIZARDRY DOMAIN TAGS ===
  event.add('vyx:wizardry_t1', [
    'ars_nouveau:source_gem',
    'ars_nouveau:magebloom_fiber',
    'thaumaturge:alumentum',
    'thaumaturge:essentia_crystal',
    'irons_spellbooks:arcane_essence',
    'astralsorcery:rock_crystal',
    'hexerei:infused_fabric',
    'hexalia:salt',
  ])
  event.add('vyx:wizardry_t2', [
    'ars_nouveau:source_gem_block',
    'thaumaturge:ingot_thaumium',
    'irons_spellbooks:cinder_essence',
    'irons_spellbooks:arcane_ingot',
    'irons_spellbooks:epic_ink',
    'astralsorcery:starmetal_ingot',
    'astralsorcery:resonating_gem',
    'hexerei:moon_dust',
    'hexalia:mutavis',
  ])
  event.add('vyx:wizardry_t3', [
    'ars_nouveau:wilden_tribute',
    'thaumaturge:ingot_void',
    'irons_spellbooks:legendary_ink',
    'irons_spellbooks:upgrade_orb',
    'arseng:source_acceptor',
    'astralsorcery:celestial_crystal',
    'astralsorcery:lumen_crystal',
    'hexalia:celestial_crystal',
    'hexerei:crystal_ball',
  ])
  event.add('vyx:wizardry_t4', [
    'irons_spellbooks:eldritch_manuscript',
    'cataclysm_spellbooks:ignis_spell_book',
    'cataclysm_spellbooks:desert_spell_book',
    'cataclysm_spellbooks:codex_of_malice_spell_book',
    'cataclysm_spellbooks:technomancy_upgrade_orb',
    'astralsorcery:attuned_celestial_crystal',
  ])

  // === DARK MAGIC DOMAIN TAGS ===
  event.add('vyx:dark_t1', [
    'evilcraft:dark_gem',
    'evilcraft:condensed_blood',
    'malum:wicked_spirit',
    'malum:arcane_spirit',
    'malum:hex_ash',
    'occultism:spirit_attuned_gem',
    'graveyard:dark_iron_ingot',
    'graveyard:corruption',
    'neovitae:tabula_rasa',
    'neovitae:blood_orb_weak',
    'tombstone:grave_dust',
    'tombstone:dark_marble',
    'goety:ectoplasm',
    'vampirism:blood_infused_iron_ingot',
  ])
  event.add('vyx:dark_t2', [
    'evilcraft:dark_power_gem',
    'malum:soul_stained_steel_ingot',
    'malum:hallowed_gold_ingot',
    'forbidden_arcanus:arcane_crystal',
    'forbidden_arcanus:mundabitur_dust',
    'occultism:burnt_otherstone',
    'neovitae:tabula_robur',
    'neovitae:blood_orb_apprentice',
    'neovitae:blood_orb_magician',
    'tombstone:essence_of_undeath',
    'tombstone:impregnated_diamond',
    'goety:cursed_ingot',
    'vampirism:blood_infused_enhanced_iron_ingot',
    'werewolves:dark_pelt',
  ])
  event.add('vyx:dark_t3', [
    'occultism:iesnium_ingot',
    'occultism:afrit_essence',
    'malum:malignant_pewter_ingot',
    'forbidden_arcanus:stellarite_piece',
    'forbidden_arcanus:aureal_bottle',
    'evilcraft:vengeance_essence',
    'neovitae:tabula_animata',
    'neovitae:tabula_spiritus',
    'neovitae:blood_orb_master',
    'neovitae:ingot_hellforged',
    'tombstone:receptacle_of_soul',
    'tombstone:book_of_soulbound',
    'goety:dark_ingot',
    'goety:forbidden_fragment',
    'vampirism:pure_blood_4',
  ])
  event.add('vyx:dark_t4', [
    'forbidden_arcanus:eternal_stella',
    'forbidden_arcanus:dark_nether_star',
    'occultism:marid_essence',
    'malum:void_salts',
    'neovitae:tabula_aetherea',
    'neovitae:blood_orb_archmage',
    'neovitae:blood_orb_transcendent',
    'goety:void_echo',
  ])

  // === BRUISER / BOSS / MARTIAL DOMAIN TAGS ===
  event.add('vyx:bruiser_t1', [
    'silentgear:crimson_iron_ingot',
    'silentgear:blaze_gold_ingot',
    'apotheosis:gem_dust',
    'mowziesmobs:wrought_helmet',
    'born_in_chaos_v1:dark_metal_ingot',
    'born_in_chaos_v1:ethereal_spirit',
    '#c:ingots/bronze',
    'divinerpg:realmite_ingot',
    'divinerpg:arlemite_ingot',
    'divinerpg:rupee_ingot',
    'werewolves:pelt',
  ])
  event.add('vyx:bruiser_t2', [
    'silentgear:crimson_steel_ingot',
    'simplyswords:runic_tablet',
    'iceandfire:dragonbone',
    'aquamirae:abyssal_amethyst',
    'aquamirae:ship_graveyard_echo',
    'apotheosis:sigil_of_socketing',
    'relics:relic_experience_bottle',
    'neovitae:sentient_sword',
    'divinerpg:shadow_bar',
    'divinerpg:torridite_ingot',
    'createbigcannons:nethersteel_ingot',
  ])
  event.add('vyx:bruiser_t3', [
    'iceandfire:dragonsteel_fire_ingot',
    'iceandfire:dragonsteel_ice_ingot',
    'iceandfire:dragonsteel_lightning_ingot',
    'silentgear:azure_electrum_ingot',
    'cataclysm:ancient_metal_ingot',
    'legendary_monsters:corrupted_soul',
    'legendary_monsters:withered_horn',
    'darkdoppelganger:shadow_orb',
    'neovitae:ingot_hellforged',
    'divinerpg:hellstone_ingot',
    'divinerpg:bloodgem',
  ])
  event.add('vyx:bruiser_t4', [
    'cataclysm:ignitium_ingot',
    'cataclysm:cursium_ingot',
    'cataclysm:witherite_ingot',
    'cataclysm:void_core',
    'silentgear:tyrian_steel_ingot',
    'apotheosis:godforged_pearl',
  ])

  // === COLONY & EXPEDITION DOMAIN TAGS ===
  event.add('vyx:colony_t1', [
    'farmersdelight:roast_chicken_block',
    'farmersdelight:shepherds_pie_block',
    'farmersdelight:honey_glazed_ham_block',
    'farmersdelight:stuffed_pumpkin_block',
    'waystones:warp_dust',
    'domum_ornamentum:architectscutter',
  ])
  event.add('vyx:colony_t2', [
    // Not warp_stone: the starter pack holds one, and this tag opens the Tier 3 dimension gates.
    'minecolonies:ancienttome',
    'immersive_aircraft:hull_reinforcement',
    'immersive_aircraft:enhanced_propeller',
    'immersive_machinery:copperfin',
  ])

  // === REALM MATERIAL TAGS (Tiers 1-5) ===
  event.add('vyx:realm_t1', [
    'twilightforest:naga_scale',
    'twilightforest:ironwood_ingot',
    'twilightforest:steeleaf_ingot',
    'minecraft:blaze_rod',
    'aether:zanite_gemstone',
  ])
  event.add('vyx:realm_t2', [
    'twilightforest:fiery_ingot',
    'twilightforest:carminite',
    'aether:zanite_gemstone',
    'aether:enchanted_gravitite',
    'aether:victory_medal',
    'deep_aether:skyjade',
    'deep_aether:bio_crystal',
    'deep_aether:medal_of_honor',
    'minecraft:netherite_scrap',
    'divinerpg:snowflake',
    'divinerpg:ice_shards',
  ])
  event.add('vyx:realm_t3', [
    'undergarden:cloggrum_ingot',
    'undergarden:froststeel_ingot',
    'undergarden:utherium_crystal',
    'undergarden:forgotten_ingot',
    'eternal_starlight:aethersent_ingot',
    'eternal_starlight:thermal_springstone',
    'divinerpg:eden_gem',
    'divinerpg:wildwood_gem',
    'divinerpg:arcanium',
  ])
  event.add('vyx:realm_t4', [
    'deeperdarker:heart_of_the_deep',
    'deeperdarker:reinforced_echo_shard',
    'deeperdarker:warden_carapace',
    'enderscape:nebulite',
    'minecraft:dragon_breath',
    'divinerpg:apalachia_gem',
    'divinerpg:skythern_gem',
    'divinerpg:mortum_gem',
  ])
  event.add('vyx:realm_t5', [
    // Not heavy_metal_ingot: that is just smelted iron.
    'stellaris:desh_ingot',
    'stellaris:corronium_ingot',
    'stellaris:neptunium_ingot',
    'stellaris:plutonium_ingot',
    'ad_astra:desh_ingot',
    'ad_astra:ostrum_ingot',
    'ad_astra:calorite_ingot',
    'divinerpg:arksiane_lump',
    'divinerpg:heliosis_lump',
    'divinerpg:quadrotic_lump',
  ])

  // === CONVERGENCE TIER CATALYST TAGS ===
  // Accepts BOTH the crafted vyx:tier_X_catalyst OR direct advanced domain milestones
  event.add('vyx:tier_1_catalyst', [
    'vyx:tier_1_catalyst',
    '#vyx:tech_t1',
    '#vyx:wizardry_t1',
    '#vyx:dark_t1',
    '#vyx:bruiser_t1',
    '#vyx:colony_t1',
  ])
  event.add('vyx:tier_2_catalyst', [
    'vyx:tier_2_catalyst',
    '#vyx:tech_t2',
    '#vyx:wizardry_t2',
    '#vyx:dark_t2',
    '#vyx:bruiser_t2',
    '#vyx:colony_t2',
  ])
  event.add('vyx:tier_3_catalyst', [
    'vyx:tier_3_catalyst',
    '#vyx:tech_t3',
    '#vyx:wizardry_t3',
    '#vyx:dark_t3',
    '#vyx:bruiser_t3',
  ])
  event.add('vyx:tier_4_catalyst', [
    'vyx:tier_4_catalyst',
    '#vyx:tech_t4',
    '#vyx:wizardry_t4',
    '#vyx:dark_t4',
    '#vyx:bruiser_t4',
  ])
  event.add('vyx:tier_5_catalyst', [
    'vyx:tier_5_catalyst',
    'draconicevolution:awakened_core',
    'draconicevolution:chaos_shard',
    'stellaris:neptunium_ingot',
    'stellaris:corronium_ingot',
    'ad_astra:calorite_ingot',
    'divinerpg:arksiane_lump',
    'mekanism:pellet_antimatter',
  ])
})
