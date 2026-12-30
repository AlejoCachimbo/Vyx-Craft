// Vyx-Craft Tiered Boss Drops, Anti-Endgame-Leak Guard & 4-Tier Dungeon Chest Loot
// (LootJS 3.7.0 · NeoForge 1.21.1 — applies cleanly to all Lootr per-player chests!)

// Boss ids and tiers come from startup_scripts/vyx_boss_registry.js so a new boss gets loot automatically.
function vyxLootBosses(tier, mini) {
  return Object.keys(global.VYX_BOSSES).filter(id => {
    let boss = global.VYX_BOSSES[id]
    return boss.tier === tier && !!boss.mini === mini
  })
}

const VYX_LOOT_BOSS_T1 = vyxLootBosses(1, false)
const VYX_LOOT_BOSS_T2 = vyxLootBosses(2, false)
const VYX_LOOT_BOSS_T3 = vyxLootBosses(3, false)
const VYX_LOOT_BOSS_T4 = vyxLootBosses(4, false)
const VYX_LOOT_BOSS_T5 = vyxLootBosses(5, false)

// =========================================================================
// CHEST TABLE TIER REGEXES (Matches Vanilla, YUNG's, Towns & Towers,
// When Dungeons Arise + Seven Seas, and all Dimension/Boss Mods — Lootr safe!)
// =========================================================================

// TIER 1: Safe / Early Overworld Structures (Villages, Camps, Ships, Mineshafts, Small Dungeons)
// Note: minecraft:chests/spawn_bonus_chest is intentionally excluded and curated in vyx_starter_chest.js
const VYX_CHEST_T1 = /^((minecraft:chests\/(village\/.*|shipwreck_.*|abandoned_mineshaft|simple_dungeon|buried_treasure|igloo_chest|underwater_ruin_.*|ruined_portal))|(kaisyn:.*)|(bettermineshafts:.*)|(betterwitchhuts:.*)|(betterdungeons:.*(small_dungeon|zombie_dungeon|spider_dungeon|skeleton_dungeon).*)|(dungeons_arise_seven_seas:.*)|(dungeons_arise:chests\/(bandit_village|fishing_hut|giant_mushroom|greenwood_pub|illager_campsite|illager_windmill|jungle_tree_house|lighthouse|merchant_campsite|mining_system|mushroom_house|mushroom_mines|mushroom_village|small_blimp|wishing_well|bathhouse|abandoned_temple)\/.*))$/

// TIER 2: Contested Mid-Game Dungeons & Tier 2 Realms (Temples, Strongholds, Mansions, Crypts, Twilight, Aether, Nether)
const VYX_CHEST_T2 = /^((minecraft:chests\/(desert_pyramid|jungle_temple|pillager_outpost|woodland_mansion|stronghold_.*|nether_bridge|bastion_.*|trial_chambers\/.*))|(betterdeserttemples:.*)|(betterjungletemples:.*)|(betterstrongholds:.*)|(betteroceanmonuments:.*)|(betterfortresses:.*)|(graveyard:.*)|(aquamirae:.*)|(twilightforest:.*)|(aether:.*)|(deep_aether:.*)|(incendium:.*)|(dungeons_arise:chests\/(bandit_towers|ceryneian_hind|coliseum|illager_corsair|illager_fort|illager_galley|kisegi_sanctuary|mechanical_nest|mining_complex|monastery|plague_asylum|shiraz_palace|thornborn_towers|typhon|undead_pirate_ship)\/.*))$/

// TIER 3: Perilous Mega-Dungeons & Tier 3 Realms (Undergarden, Eternal Starlight, Hard Dungeons Arise, Bosses' Rise)
const VYX_CHEST_T3 = /^((undergarden:.*)|(eternal_starlight:.*)|(block_factorys_bosses:.*)|(bosses_of_mass_destruction:.*)|(dungeons_arise:chests\/(aviary|foundry|heavenly_challenger|heavenly_conqueror|heavenly_rider|infested_temple|keep_kayra|scorched_mines)\/.*))$/

// TIER 4: Abyssal & Endgame Citadels (Ancient Cities, Otherside, End Cities, Enderscape, Cataclysm Arenas)
const VYX_CHEST_T4 = /^((minecraft:chests\/(ancient_city.*|end_city_treasure))|(deeperdarker:.*)|(enderscape:.*)|(cataclysm:.*))$/

// Structures of the newer mods, sorted by how hard the place is. Key = loot tier.
// DivineRPG's Vethea is left out on purpose: it swaps your inventory, so normal loot would be lost there.
const VYX_CHEST_MORE = {
  1: /^((terralith:(desert_outpost|village\/.*|underground\/chest|spire\/(common|junk)|ruin\/glacial\/junk))|(irons_spellbooks:chests\/(mangrove_hut.*|priest_house|impaled_icebreaker\/.*))|(goety:chests\/(shack_.*|blacksmith_.*))|(vampirism:chests\/(hunter_outpost_.*|vampire_hut|village\/.*))|(vampiresdelight:chests\/(cooking_spot|lost_carriage|vd_hunter_.*|vd_vampire_hut))|(divinerpg:chests\/overworld\/livestock_merchant_hut)|(iceandfire:chest\/village_scribe)|(hexalia:chests\/herbalist_hut_chest)|(hexerei:chests\/(nature_coven_.*|dark_coven_basic))|(friendsandfoes:(chests|barrels)\/illusioner_shack.*)|(illagerinvasion:chests\/(sorcerer_hut|labyrinth_map))|(explorify:chest\/.*)|(yungsextras:.*)|(stellaris:chests\/(earth_operation_base|meteor))|(minecolonies:chests\/.*)|(immersiveengineering:chests\/.*)|(pneumaticcraft:chests\/.*)|(wildernature:chests\/.*)|(goetydelight:chests\/.*)|(species:chests\/wraptor_coop_chest)|(perspatium:chests\/venera_lander))$/,
  2: /^((terralith:(spire\/(rare|treasure)|ruin\/glacial\/main_cs))|(irons_spellbooks:chests\/(battleground\/.*|catacombs\/.*|evoker_fort.*|mountain_tower\/.*|pyromancer_tower\/.*|sewer_loot))|(goety:chests\/(crypt_.*|graveyard_.*|dark_manor_.*|ruined_monastery_.*|spider_den_.*))|(vampirism:chests\/(crypt|dungeon\/.*|vampire_altar))|(vampiresdelight:chests\/(vd_altar|vd_crypt|vd_vampire_dungeon))|(divinerpg:chests\/(iceika\/.*|overworld\/(amethyst_geode|ancient_tomb)))|(iceandfire:chest\/(cyclops_cave|graveyard|mausoleum_chest))|(neovitae:chests\/simple_dungeon\/.*)|(thaumaturge:chests\/.*)|(create_thaumaturgy:chests\/.*)|(hexerei:chests\/dark_coven_coffer)|(friendsandfoes:(chests|barrels)\/iceologer_cabin)|(friendsandfoes:barrels\/citadel)|(illagerinvasion:chests\/(illager_fort_.*|illusioner_tower_.*|labyrinth))|(mowziesmobs:chests\/.*)|(species:chests\/libra_chest)|(apotheosis:chests\/tome_tower)|(betterdungeons:small_nether_dungeon\/.*)|(dungeons_arise:chests\/mines_treasure_.*)|(legendary_monsters:chests\/abandoned_crypt.*)|(perspatium:chests\/stone_fortress_.*))$/,
  3: /^((irons_spellbooks:chests\/(citadel\/.*|ice_spider_den\/.*))|(goety:chests\/(rich_crypt_loot|sorcerous_keep_.*|shrine_.*|wind_shrine_.*))|(divinerpg:chests\/(arcana\/.*|twilight\/(eden|wildwood)\/.*))|(iceandfire:chest\/(hydra_cave|.*_dragon_.*))|(neovitae:chests\/(standard_dungeon|mines|foreman)\/.*)|(legendary_monsters:chests\/(ancient_stronghold|cloudy_temple|collapsed_kingdom).*))$/,
  4: /^((thaumaturge:labyrinth\/reward\/.*)|(divinerpg:chests\/twilight\/skythern\/.*)|(legendary_monsters:chests\/space_station.*))$/,
  5: /^((stellaris:chests\/(earth_satellite|(moon|mars|venus|mercury)_.*))|(ad_astra:chests\/.*)|(ad_astra_more_structures:chests\/.*))$/,
}

// Overworld Dungeons Arise Mega-Dungeons still sit in the Overworld, so scrub raw Netherite gear/blocks!
const VYX_OVERWORLD_DA_SCRUB = /^dungeons_arise:chests\/.*$/

LootJS.modifiers(event => {
  // =========================================================================
  // 1. BOSS PROGRESSION DROPS (5 DANGER TIERS)
  // =========================================================================
  event.addEntityModifier(VYX_LOOT_BOSS_T1)
    .addLoot(LootEntry.of('vyx:tier_1_catalyst'))
    .addLoot(LootEntry.of('apotheosis:gem_dust').setCount([2, 4]))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([1, 2]).randomChance(0.75))
    .addLoot(LootEntry.of('irons_spellbooks:arcane_essence').setCount([3, 6]).randomChance(0.65))
    .addLoot(LootEntry.of('waystones:warp_dust').setCount([2, 4]).randomChance(0.50))

  event.addEntityModifier(VYX_LOOT_BOSS_T2)
    .addLoot(LootEntry.of('vyx:tier_2_catalyst'))
    .addLoot(LootEntry.of('apotheosis:gem_dust').setCount([4, 6]))
    .addLoot(LootEntry.of('apotheosis:sigil_of_socketing').randomChance(0.60))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([2, 4]).randomChance(0.85))
    .addLoot(LootEntry.of('simplyswords:runic_tablet').randomChance(0.45))
    .addLoot(LootEntry.of('irons_spellbooks:epic_ink').setCount([1, 2]).randomChance(0.50))

  event.addEntityModifier(VYX_LOOT_BOSS_T3)
    .addLoot(LootEntry.of('vyx:tier_3_catalyst'))
    .addLoot(LootEntry.of('apotheosis:sigil_of_socketing').setCount([1, 2]))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([4, 6]))
    .addLoot(LootEntry.of('simplyswords:runic_tablet').setCount([1, 2]).randomChance(0.75))
    .addLoot(LootEntry.of('irons_spellbooks:legendary_ink').setCount([1, 2]).randomChance(0.70))
    .addLoot(LootEntry.of('forbidden_arcanus:stellarite_piece').randomChance(0.35))

  event.addEntityModifier(VYX_LOOT_BOSS_T4)
    .addLoot(LootEntry.of('vyx:tier_4_catalyst'))
    .addLoot(LootEntry.of('apotheosis:godforged_pearl').randomChance(0.85))
    .addLoot(LootEntry.of('irons_spellbooks:legendary_ink').setCount([2, 3]))
    .addLoot(LootEntry.of('irons_spellbooks:upgrade_orb').randomChance(0.55))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([6, 8]))
    .addLoot(LootEntry.of('simplyswords:runic_tablet').setCount(2).randomChance(0.80))

  event.addEntityModifier(VYX_LOOT_BOSS_T5)
    .addLoot(LootEntry.of('vyx:tier_5_catalyst'))
    .addLoot(LootEntry.of('apotheosis:godforged_pearl').setCount([2, 3]))
    .addLoot(LootEntry.of('irons_spellbooks:eldritch_manuscript').randomChance(0.60))
    .addLoot(LootEntry.of('draconicevolution:draconium_ingot').setCount([4, 8]))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([8, 12]))

  // Mini-bosses: a chance at their tier's catalyst, not a guarantee, because they respawn naturally
  for (let tier = 1; tier <= 4; tier++) {
    let minis = vyxLootBosses(tier, true)
    if (minis.length === 0) continue
    event.addEntityModifier(minis)
      .addLoot(LootEntry.of('vyx:tier_' + tier + '_catalyst').randomChance(0.12))
      .addLoot(LootEntry.of('apotheosis:gem_dust').setCount([1, tier + 1]))
      .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([1, tier]).randomChance(0.40))
  }

  // Mod-specific boss drop guarantees
  event.addEntityModifier('graveyard:lich')
    .addLoot(LootEntry.of('graveyard:corruption').setCount([2, 4]))

  event.addEntityModifier('darkdoppelganger:dark_doppelganger')
    .addLoot(LootEntry.of('darkdoppelganger:shadow_orb').randomChance(0.50))

  event.addEntityModifier('deep_aether:eots_controller')
    .addLoot(LootEntry.of('deep_aether:skyjade').setCount([3, 6]))

  // The Gauntlet leaves its reward in a chest, so entity modifiers never reach it
  event.addTableModifier('bosses_of_mass_destruction:chests/gauntlet')
    .addLoot(LootEntry.of('vyx:tier_3_catalyst'))
    .addLoot(LootEntry.of('apotheosis:gem_dust').setCount([4, 8]))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([2, 5]))

  event.addEntityModifier('mobs_of_mythology:automaton')
    .addLoot(LootEntry.of('mobs_of_mythology:automaton_head'))
    .addLoot(LootEntry.of('mobs_of_mythology:gear').setCount([2, 4]))

  // =========================================================================
  // 2. ANTI-ENDGAME-LEAK GUARD FOR EARLY OVERWORLD LOOTR CHESTS
  //    Prevents finding free Netherite, Runic Tablets, Godforged Pearls,
  //    Legendary Ink, or Totems inside Day-1 villages, ships, or surface ruins!
  // =========================================================================
  ;[VYX_CHEST_T1, VYX_CHEST_MORE[1]].forEach(chests => event.addTableModifier(chests)
    .replaceLoot('minecraft:netherite_ingot', 'minecraft:diamond')
    .replaceLoot('minecraft:netherite_scrap', 'minecraft:gold_ingot')
    .replaceLoot('minecraft:netherite_helmet', 'minecraft:iron_helmet')
    .replaceLoot('minecraft:netherite_chestplate', 'minecraft:iron_chestplate')
    .replaceLoot('minecraft:netherite_leggings', 'minecraft:iron_leggings')
    .replaceLoot('minecraft:netherite_boots', 'minecraft:iron_boots')
    .replaceLoot('minecraft:netherite_sword', 'minecraft:iron_sword')
    .replaceLoot('minecraft:netherite_axe', 'minecraft:iron_axe')
    .replaceLoot('minecraft:netherite_pickaxe', 'minecraft:iron_pickaxe')
    .replaceLoot('minecraft:enchanted_golden_apple', 'minecraft:golden_apple')
    .replaceLoot('minecraft:diamond_block', 'minecraft:diamond')
    .removeLoot('minecraft:totem_of_undying')
    .removeLoot('simplyswords:runic_tablet')
    .removeLoot('apotheosis:godforged_pearl')
    .removeLoot('apotheosis:sigil_of_socketing')
    .removeLoot('irons_spellbooks:legendary_ink')
    .removeLoot('irons_spellbooks:upgrade_orb')
    .removeLoot('irons_spellbooks:eldritch_manuscript')
    .removeLoot('forbidden_arcanus:eternal_stella')
    .removeLoot('forbidden_arcanus:stellarite_piece'))

  // Downgrade Overworld When Dungeons Arise mega-chest Netherite & Notch Apple spam
  event.addTableModifier(VYX_OVERWORLD_DA_SCRUB)
    .replaceLoot('minecraft:netherite_ingot', 'minecraft:diamond')
    .replaceLoot('minecraft:netherite_block', 'minecraft:diamond_block')
    .replaceLoot('minecraft:netherite_helmet', 'minecraft:diamond_helmet')
    .replaceLoot('minecraft:netherite_chestplate', 'minecraft:diamond_chestplate')
    .replaceLoot('minecraft:netherite_leggings', 'minecraft:diamond_leggings')
    .replaceLoot('minecraft:netherite_boots', 'minecraft:diamond_boots')
    .replaceLoot('minecraft:netherite_sword', 'minecraft:diamond_sword')
    .replaceLoot('minecraft:netherite_axe', 'minecraft:diamond_axe')
    .replaceLoot('minecraft:enchanted_golden_apple', 'minecraft:golden_apple')

  // =========================================================================
  // 3. FIVE-TIER DUNGEON CHEST LOOT INJECTION (Matches Dungeon Difficulty!)
  //    Tuned so rare items stay genuinely exciting; bosses remain the main source.
  // =========================================================================

  // TIER 1 CHESTS — Frontier Explorer Nudges Only (No late-game items!)
  ;[VYX_CHEST_T1, VYX_CHEST_MORE[1]].forEach(chests => event.addTableModifier(chests)
    .addLoot(LootEntry.of('waystones:warp_dust').setCount([1, 2]).randomChance(0.08))
    .addLoot(LootEntry.of('apotheosis:gem_dust').setCount([1, 2]).randomChance(0.05))
    .addLoot(LootEntry.of('irons_spellbooks:arcane_essence').setCount([1, 2]).randomChance(0.05))
    .addLoot(LootEntry.of('ars_nouveau:source_gem').randomChance(0.04))
    .addLoot(LootEntry.of('evilcraft:dark_gem').randomChance(0.04))
    .addLoot(LootEntry.of('minecolonies:ancienttome').randomChance(0.03))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').randomChance(0.03)))

  // TIER 2 CHESTS — Contested Strongholds, Crypts, Temples & T2 Realms
  ;[VYX_CHEST_T2, VYX_CHEST_MORE[2]].forEach(chests => event.addTableModifier(chests)
    .addLoot(LootEntry.of('apotheosis:gem_dust').setCount([1, 3]).randomChance(0.10))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([1, 2]).randomChance(0.07))
    .addLoot(LootEntry.of('irons_spellbooks:blank_rune').randomChance(0.05))
    .addLoot(LootEntry.of('irons_spellbooks:epic_ink').randomChance(0.05))
    .addLoot(LootEntry.of('apotheosis:sigil_of_socketing').randomChance(0.03))
    .addLoot(LootEntry.of('vyx:tier_1_catalyst').randomChance(0.04))
    .addLoot(LootEntry.of('minecolonies:ancienttome').randomChance(0.04)))

  // TIER 3 CHESTS — Perilous Mega-Dungeons, Undergarden, Eternal Starlight & Bosses' Rise
  ;[VYX_CHEST_T3, VYX_CHEST_MORE[3]].forEach(chests => event.addTableModifier(chests)
    .addLoot(LootEntry.of('apotheosis:sigil_of_socketing').randomChance(0.08))
    .addLoot(LootEntry.of('simplyswords:runic_tablet').randomChance(0.05))
    .addLoot(LootEntry.of('irons_spellbooks:legendary_ink').randomChance(0.06))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([1, 2]).randomChance(0.10))
    .addLoot(LootEntry.of('forbidden_arcanus:stellarite_piece').randomChance(0.03))
    .addLoot(LootEntry.of('vyx:tier_2_catalyst').randomChance(0.05)))

  // TIER 4 CHESTS — Abyssal Citadels, Ancient Cities, Otherside, End Cities & Cataclysm
  ;[VYX_CHEST_T4, VYX_CHEST_MORE[4]].forEach(chests => event.addTableModifier(chests)
    .addLoot(LootEntry.of('simplyswords:runic_tablet').randomChance(0.08))
    .addLoot(LootEntry.of('irons_spellbooks:legendary_ink').setCount([1, 2]).randomChance(0.10))
    .addLoot(LootEntry.of('apotheosis:sigil_of_socketing').setCount([1, 2]).randomChance(0.10))
    .addLoot(LootEntry.of('apotheosis:godforged_pearl').randomChance(0.03))
    .addLoot(LootEntry.of('irons_spellbooks:upgrade_orb').randomChance(0.03))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([2, 3]).randomChance(0.12))
    .addLoot(LootEntry.of('vyx:tier_3_catalyst').randomChance(0.05)))

  // TIER 5 CHESTS — planets, orbits and space stations of Stellaris and Ad Astra
  event.addTableModifier(VYX_CHEST_MORE[5])
    .addLoot(LootEntry.of('irons_spellbooks:legendary_ink').setCount([1, 2]).randomChance(0.12))
    .addLoot(LootEntry.of('apotheosis:godforged_pearl').randomChance(0.05))
    .addLoot(LootEntry.of('irons_spellbooks:upgrade_orb').randomChance(0.05))
    .addLoot(LootEntry.of('irons_spellbooks:eldritch_manuscript').randomChance(0.03))
    .addLoot(LootEntry.of('relics:relic_experience_bottle').setCount([2, 4]).randomChance(0.14))
    .addLoot(LootEntry.of('vyx:tier_4_catalyst').randomChance(0.05))
})
