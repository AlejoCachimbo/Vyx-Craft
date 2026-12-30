// Vyx-Craft Elden Ring-Style Boss Remembrance & Prestige Recipes
// Optional high-reward recipes locked behind defeating lethal Overworld & Dimension bosses.
// Coming back to conquer a boss that crushed you earlier unlocks prestige upgrades & 3x shortcuts.

ServerEvents.recipes(event => {
  // 1. Ferrous Wroughtnaut (Overworld Day-1 Threat) -> Prestige Apotheosis Socketing Pack
  event.shapeless('4x apotheosis:sigil_of_socketing', [
    'mowziesmobs:wrought_helmet',
    'apotheosis:gem_dust',
    'minecraft:diamond',
  ]).id('vyx:remembrance_wroughtnaut_socketing')

  // 2. Frostmaw (Overworld Snow Threat) -> Prestige Relic XP Pack
  event.shapeless('8x relics:relic_experience_bottle', [
    'mowziesmobs:ice_crystal',
    'minecraft:experience_bottle',
    'minecraft:lapis_lazuli',
  ]).id('vyx:remembrance_frostmaw_relic_xp')

  // 3. Mobs of Mythology Automaton -> 3x Create Precision Mechanisms
  event.shapeless('3x create:precision_mechanism', [
    'mobs_of_mythology:automaton_head',
    'mobs_of_mythology:gear',
    'minecraft:gold_ingot',
  ]).id('vyx:remembrance_automaton_precision')

  // 4. Bosses of Mass Destruction Void Blossom & Night Lich -> Arcane & Soul Accelerators
  event.shapeless('4x ars_nouveau:source_gem_block', [
    'bosses_of_mass_destruction:void_thorn',
    'ars_nouveau:source_gem',
    'minecraft:amethyst_shard',
  ]).id('vyx:remembrance_void_blossom_source')

  event.shapeless('4x irons_spellbooks:legendary_ink', [
    'bosses_of_mass_destruction:ancient_anima',
    'irons_spellbooks:epic_ink',
    'minecraft:diamond',
  ]).id('vyx:remembrance_night_lich_ink')

  // 5. The Graveyard Corrupted Champion (Lich) -> Dark Magic Accelerator
  event.shapeless('4x malum:soul_stained_steel_ingot', [
    'graveyard:corruption',
    'graveyard:dark_iron_ingot',
    'minecraft:iron_ingot',
  ]).id('vyx:remembrance_graveyard_lich_soulsteel')

  // 6. Bosses' Rise Yeti & Infernal Dragon -> Frost & Dragonsteel Forging Shortcuts
  event.shapeless('4x silentgear:crimson_steel_ingot', [
    'block_factorys_bosses:ice_gauntlet',
    'silentgear:crimson_iron_ingot',
    'minecraft:blaze_powder',
  ]).id('vyx:remembrance_yeti_crimson_steel')

  event.shapeless('3x iceandfire:dragonsteel_fire_ingot', [
    'block_factorys_bosses:dragon_skull',
    'minecraft:netherite_ingot',
    'minecraft:blaze_rod',
  ]).id('vyx:remembrance_infernal_dragon_steel')

  // 7. Dark Doppelganger -> Eldritch & Occultism Surge
  event.shapeless('2x irons_spellbooks:eldritch_manuscript', [
    'darkdoppelganger:shadow_orb',
    'deeperdarker:reinforced_echo_shard',
    'irons_spellbooks:legendary_ink',
    'minecraft:book',
  ]).id('vyx:remembrance_doppelganger_eldritch')

  // 8. Captain Cornelia (Frozen Ocean Ship Graveyard) -> Deterministic Sea-Shelf Upgrade
  event.shaped('2x apothic_enchanting:seashelf', [
    ' A ',
    'EBE',
    ' A ',
  ], {
    A: 'aquamirae:abyssal_amethyst',
    E: 'aquamirae:ship_graveyard_echo',
    B: 'minecraft:bookshelf',
  }).id('vyx:remembrance_cornelia_seashelf')

  // 9. Ice & Fire Dragon Hearts (Roaming Overworld Apex Threats) -> 3x Cross-Lane Overclock!
  event.shapeless('3x oritech:fluxite', [
    'iceandfire:fire_dragon_heart',
    '#vyx:tech_t2',
  ]).id('vyx:remembrance_fire_dragon_fluxite')

  event.shapeless('3x irons_spellbooks:legendary_ink', [
    'iceandfire:ice_dragon_heart',
    '#vyx:wizardry_t2',
    'minecraft:ink_sac',
  ]).id('vyx:remembrance_ice_dragon_ink')

  event.shapeless('3x powah:crystal_niotic', [
    'iceandfire:lightning_dragon_heart',
    'eternal_starlight:aethersent_ingot',
    'powah:steel_energized',
  ]).id('vyx:remembrance_lightning_dragon_niotic')

  // 10. Legendary Monsters (Corrupted Soul / Withered Horn) -> 2x Simply Swords Runic Tablets
  event.shapeless('2x simplyswords:runic_tablet', [
    'legendary_monsters:corrupted_soul',
    'undergarden:froststeel_ingot',
    'legendary_monsters:withered_horn',
    'minecraft:diamond',
  ]).id('vyx:remembrance_legendary_runic_2x')

  // 11. Twilight Lich & Hydra Trophies -> Prestige Waystone & Ender Core Pack
  event.shapeless('waystones:warp_stone', [
    'twilightforest:lich_trophy',
    'minecraft:ender_pearl',
    'minecraft:amethyst_shard',
  ]).id('vyx:remembrance_lich_warp_stones')

  event.shapeless('4x powah:ender_core', [
    'twilightforest:hydra_trophy',
    'minecraft:blaze_rod',
    'minecraft:ender_eye',
  ]).id('vyx:remembrance_hydra_ender_cores')

  // 12. Aether Valkyrie & Deep Aether Eye of the Storm -> Prestige Upgrade Orbs
  event.shapeless('2x irons_spellbooks:upgrade_orb', [
    'aether:victory_medal',
    'deep_aether:skyjade',
    'aether:enchanted_gravitite',
    'irons_spellbooks:blank_rune',
  ]).id('vyx:remembrance_valkyrie_upgrade_orb')

  event.shapeless('3x irons_spellbooks:upgrade_orb', [
    'deep_aether:medal_of_honor',
    'deep_aether:skyjade',
    'irons_spellbooks:blank_rune',
  ]).id('vyx:remembrance_eots_upgrade_orb')

  // 13. Cataclysm Boss Remembrances -> Godforged Pearls & Endgame Fusion Accelerators
  event.shapeless('2x apotheosis:godforged_pearl', [
    'cataclysm:ignitium_ingot',
    '#c:ingots/desh',
    'apotheosis:gem_dust',
    'minecraft:ender_pearl',
  ]).id('vyx:remembrance_ignis_godforged')

  event.shapeless('2x draconicevolution:wyvern_core', [
    'cataclysm:void_core',
    'cataclysm:witherite_ingot',
    '#vyx:tier_4_catalyst',
    'draconicevolution:draconium_core',
    '#vyx:realm_t5',
  ]).id('vyx:remembrance_cataclysm_wyvern_2x')

  // 14. Warden / Otherside Remembrance -> 2x Echoing Sculkshelf
  event.shaped('2x apothic_enchanting:echoing_sculkshelf', [
    ' E ',
    'RBR',
    ' W ',
  ], {
    E: 'deeperdarker:reinforced_echo_shard',
    R: 'deeperdarker:soul_crystal',
    B: 'minecraft:bookshelf',
    W: 'deeperdarker:warden_carapace',
  }).id('vyx:remembrance_warden_sculkshelf')

  // 15. DivineRPG Twilight Hearts -> Prestige Draconium & Celestial Accelerators
  event.shapeless('6x draconicevolution:draconium_ingot', [
    'divinerpg:mortum_heart',
    'divinerpg:skythern_gem',
    'minecraft:netherite_ingot',
  ]).id('vyx:remembrance_divinerpg_mortum_draconium')

  event.shapeless('astralsorcery:celestial_crystal', [
    'divinerpg:eden_heart',
    'astralsorcery:starmetal_ingot',
    'astralsorcery:resonating_gem',
  ]).id('vyx:remembrance_divinerpg_eden_celestial')

  // 16. Goety Apostle & Ender Keeper Remembrances -> Dark & Arcane Prestige Packs
  event.shapeless('4x occultism:marid_essence', [
    'goety:forbidden_fragment',
    'occultism:afrit_essence',
    'tombstone:impregnated_diamond',
  ]).id('vyx:remembrance_goety_apostle_marid')

  event.shapeless('3x enderio:octadic_capacitor', [
    'goety:void_echo',
    'enderio:double_layer_capacitor',
    'enderio:end_steel_ingot',
  ]).id('vyx:remembrance_goety_keeper_octadic')
})
