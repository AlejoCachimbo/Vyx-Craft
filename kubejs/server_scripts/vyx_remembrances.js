// Vyx-Craft Elden Ring-Style Boss Remembrance & Prestige Recipes
// Optional high-reward recipes locked behind defeating lethal Overworld & Dimension bosses.
// None of these block standard progression, but coming back to conquer a boss that
// crushed you on Day 1 unlocks prestige gear upgrades, relic boosts, and 3x shortcuts.

ServerEvents.recipes(event => {
  // 1. Ferrous Wroughtnaut (Overworld Day-1 Threat) -> Prestige Apotheosis Socketing Pack
  event.shapeless('4x apotheosis:sigil_of_socketing', [
    'mowziesmobs:wrought_helmet',
    'apotheosis:gem_dust',
    'minecraft:diamond',
  ]).id('vyx:remembrance_wroughtnaut_socketing')

  // 2. Frostmaw (Overworld Snow Threat) -> Prestige Relic XP & Cold Catalyst
  event.shapeless('8x relics:relic_experience_bottle', [
    'mowziesmobs:ice_crystal',
    'minecraft:experience_bottle',
    'minecraft:lapis_lazuli',
  ]).id('vyx:remembrance_frostmaw_relic_xp')

  // 3. Captain Cornelia (Frozen Ocean Ship Graveyard) -> Deterministic Sea-Shelf & Abyssal Upgrade
  event.shaped('2x apothic_enchanting:seashelf', [
    ' A ',
    'EBE',
    ' A ',
  ], {
    A: 'aquamirae:abyssal_amethyst',
    E: 'aquamirae:ship_graveyard_echo',
    B: 'minecraft:bookshelf',
  }).id('vyx:remembrance_cornelia_seashelf')

  // 4. Ice & Fire Dragon Hearts (Roaming Overworld Apex Threats) -> 3x Cross-Lane Overclock!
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
    'powah:steel_energized',
  ]).id('vyx:remembrance_lightning_dragon_niotic')

  // 5. Legendary Monsters (Corrupted Soul / Withered Horn) -> Prestige Dark & Bruiser Forge
  event.shapeless('2x simplyswords:runic_tablet', [
    'legendary_monsters:corrupted_soul',
    'legendary_monsters:withered_horn',
    'minecraft:diamond',
  ]).id('vyx:remembrance_legendary_runic_2x')

  // 6. Twilight Lich & Hydra Trophies -> Prestige Waystone & Ender Core Pack
  event.shapeless('4x waystones:warp_stone', [
    'twilightforest:lich_trophy',
    'minecraft:ender_pearl',
    'minecraft:amethyst_shard',
  ]).id('vyx:remembrance_lich_warp_stones')

  event.shapeless('4x powah:ender_core', [
    'twilightforest:hydra_trophy',
    'minecraft:blaze_rod',
    'minecraft:ender_eye',
  ]).id('vyx:remembrance_hydra_ender_cores')

  // 7. Aether Valkyrie Victory Medal -> Prestige Sky Aircraft & Spell Upgrade
  event.shapeless('2x irons_spellbooks:upgrade_orb', [
    'aether:victory_medal',
    'aether:enchanted_gravitite',
    'irons_spellbooks:blank_rune',
  ]).id('vyx:remembrance_valkyrie_upgrade_orb')

  // 8. Cataclysm Boss Remembrances -> Godforged Pearls & Endgame Fusion Accelerators
  event.shapeless('2x apotheosis:godforged_pearl', [
    'cataclysm:ignitium_ingot',
    'apotheosis:gem_dust',
    'minecraft:ender_pearl',
  ]).id('vyx:remembrance_ignis_godforged')

  event.shapeless('2x draconicevolution:wyvern_core', [
    'cataclysm:void_core',
    'cataclysm:witherite_ingot',
    'draconicevolution:draconium_core',
    '#vyx:realm_t5',
  ]).id('vyx:remembrance_cataclysm_wyvern_2x')

  // 9. Warden / Otherside Remembrance -> 2x Echoing Sculkshelf & Eternal Stella Shortcut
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
})
