// Vyx-Craft Custom Boss & Dungeon Loot Tables (LootJS 3.7.0 · NeoForge 1.21.1)
// Injects guaranteed Tier Catalysts, Apotheosis upgrades, Relic XP, Spellbooks Inks,
// and Runic Tablets into every boss tier plus curated progression nudges into dungeon chests.

const VYX_LOOT_BOSS_T1 = [
  'mowziesmobs:ferrous_wroughtnaut',
  'mowziesmobs:umvuthi',
  'mobs_of_mythology:automaton',
  'bosses_of_mass_destruction:void_blossom',
  'block_factorys_bosses:pirate_captain',
  'block_factorys_bosses:yeti',
  'twilightforest:naga',
  'twilightforest:lich',
  'twilightforest:minoshroom',
  'aether:slider',
  'eternal_starlight:the_gatekeeper',
  'legendary_monsters:cloud_golem',
  'legendary_monsters:skeletosaurus',
  'legendary_monsters:dune_sentinel',
]

const VYX_LOOT_BOSS_T2 = [
  'mowziesmobs:frostmaw',
  'mowziesmobs:sculptor',
  'aquamirae:captain_cornelia',
  'aquamirae:maze_mother',
  'bosses_of_mass_destruction:lich',
  'block_factorys_bosses:sandworm',
  'block_factorys_bosses:kraken',
  'graveyard:lich',
  'born_in_chaos_v1:lord_pumpkinhead',
  'born_in_chaos_v1:krampus',
  'twilightforest:knight_phantom',
  'twilightforest:hydra',
  'twilightforest:ur_ghast',
  'twilightforest:alpha_yeti',
  'twilightforest:snow_queen',
  'aether:valkyrie_queen',
  'aether:sun_spirit',
  'deep_aether:eots_controller',
  'legendary_monsters:frostbitten_golem',
  'legendary_monsters:overgrown_colossus',
  'legendary_monsters:ancient_guardian',
  'legendary_monsters:posessed_paladin',
  'cataclysm:netherite_monstrosity',
]

const VYX_LOOT_BOSS_T3 = [
  'undergarden:forgotten_guardian',
  'eternal_starlight:starlight_golem',
  'eternal_starlight:lunar_monstrosity',
  'eternal_starlight:permafrost',
  'bosses_of_mass_destruction:gauntlet',
  'block_factorys_bosses:underworld_knight',
  'block_factorys_bosses:infernal_dragon',
  'darkdoppelganger:dark_doppelganger',
  'legendary_monsters:withered_abomination',
  'legendary_monsters:lava_eater',
  'legendary_monsters:shulker_mimic',
  'cataclysm:ancient_remnant',
  'cataclysm:maledictus',
  'cataclysm:the_leviathan',
  'cataclysm:scylla',
  'minecraft:wither',
  'iceandfire:fire_dragon',
  'iceandfire:ice_dragon',
  'iceandfire:lightning_dragon',
]

const VYX_LOOT_BOSS_T4 = [
  'minecraft:warden',
  'minecraft:ender_dragon',
  'bosses_of_mass_destruction:obsidilith',
  'cataclysm:the_harbinger',
]

const VYX_LOOT_BOSS_T5 = [
  'cataclysm:ignis',
  'cataclysm:ender_guardian',
  'draconicevolution:draconic_guardian',
]

LootJS.modifiers(event => {
  // === TIER 1 BOSS DROPS ===
  event.addEntityModifier(VYX_LOOT_BOSS_T1)
    .addLoot(LootEntry.of('vyx:tier_1_catalyst'))
    .addLoot(LootEntry.of('apotheosis:gem_dust').setCount([2, 4]))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([1, 2]).randomChance(0.75))
    .addLoot(LootEntry.of('irons_spellbooks:arcane_essence').setCount([3, 6]).randomChance(0.65))
    .addLoot(LootEntry.of('waystones:warp_dust').setCount([2, 4]).randomChance(0.50))

  // === TIER 2 BOSS DROPS ===
  event.addEntityModifier(VYX_LOOT_BOSS_T2)
    .addLoot(LootEntry.of('vyx:tier_2_catalyst'))
    .addLoot(LootEntry.of('apotheosis:gem_dust').setCount([4, 6]))
    .addLoot(LootEntry.of('apotheosis:sigil_of_socketing').randomChance(0.60))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([2, 4]).randomChance(0.85))
    .addLoot(LootEntry.of('simplyswords:runic_tablet').randomChance(0.45))
    .addLoot(LootEntry.of('irons_spellbooks:epic_ink').setCount([1, 2]).randomChance(0.50))

  // === TIER 3 BOSS DROPS (+ Wither Reincarnated & I&F Dragons) ===
  event.addEntityModifier(VYX_LOOT_BOSS_T3)
    .addLoot(LootEntry.of('vyx:tier_3_catalyst'))
    .addLoot(LootEntry.of('apotheosis:sigil_of_socketing').setCount([1, 2]))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([4, 6]))
    .addLoot(LootEntry.of('simplyswords:runic_tablet').setCount([1, 2]).randomChance(0.75))
    .addLoot(LootEntry.of('irons_spellbooks:legendary_ink').setCount([1, 2]).randomChance(0.70))
    .addLoot(LootEntry.of('forbidden_arcanus:stellarite_piece').randomChance(0.35))

  // === TIER 4 BOSS DROPS ===
  event.addEntityModifier(VYX_LOOT_BOSS_T4)
    .addLoot(LootEntry.of('vyx:tier_4_catalyst'))
    .addLoot(LootEntry.of('apotheosis:godforged_pearl').randomChance(0.85))
    .addLoot(LootEntry.of('irons_spellbooks:legendary_ink').setCount([2, 3]))
    .addLoot(LootEntry.of('irons_spellbooks:upgrade_orb').randomChance(0.55))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([6, 8]))
    .addLoot(LootEntry.of('simplyswords:runic_tablet').setCount(2).randomChance(0.80))

  // === TIER 5 BOSS DROPS ===
  event.addEntityModifier(VYX_LOOT_BOSS_T5)
    .addLoot(LootEntry.of('vyx:tier_5_catalyst'))
    .addLoot(LootEntry.of('apotheosis:godforged_pearl').setCount([2, 3]))
    .addLoot(LootEntry.of('irons_spellbooks:eldritch_manuscript').randomChance(0.60))
    .addLoot(LootEntry.of('draconicevolution:draconium_ingot').setCount([4, 8]))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([8, 12]))

  // === MOD-SPECIFIC BOSS BONUS DROPS (Deterministic Gate Insurance) ===
  event.addEntityModifier('graveyard:lich')
    .addLoot(LootEntry.of('graveyard:corruption').setCount([2, 4]))

  event.addEntityModifier('darkdoppelganger:dark_doppelganger')
    .addLoot(LootEntry.of('darkdoppelganger:shadow_orb').randomChance(0.50))

  event.addEntityModifier('deep_aether:eots_controller')
    .addLoot(LootEntry.of('deep_aether:skyjade').setCount([3, 6]))

  event.addEntityModifier('mobs_of_mythology:automaton')
    .addLoot(LootEntry.of('mobs_of_mythology:gear').setCount([2, 4]))

  // === GLOBAL DUNGEON CHEST PROGRESSION NUDGES (Applies to Lootr chests too!) ===
  event.addTableModifier(LootType.CHEST)
    .addLoot(LootEntry.of('waystones:warp_dust').setCount([1, 3]).randomChance(0.12))
    .addLoot(LootEntry.of('apotheosis:gem_dust').setCount([1, 3]).randomChance(0.12))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([1, 2]).randomChance(0.10))
    .addLoot(LootEntry.of('irons_spellbooks:arcane_essence').setCount([2, 4]).randomChance(0.10))
    .addLoot(LootEntry.of('ars_nouveau:source_gem').setCount([1, 2]).randomChance(0.08))
    .addLoot(LootEntry.of('irons_spellbooks:blank_rune').randomChance(0.07))
    .addLoot(LootEntry.of('evilcraft:dark_gem').setCount([1, 2]).randomChance(0.07))
    .addLoot(LootEntry.of('minecolonies:ancienttome').randomChance(0.05))
    .addLoot(LootEntry.of('simplyswords:runic_tablet').randomChance(0.03))
    .addLoot(LootEntry.of('apotheosis:sigil_of_socketing').randomChance(0.03))
})
