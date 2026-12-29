// Vyx-Craft Branching Dimension Gates & Tier Catalyst Recipes
// Philosophy:
// - NOT every dimension is required for Main World Progression (choose your route!).
// - Boss kills (#vyx:boss_t1..t4) gate key tier transitions across Main Progression.
// - Every individual dimension unlocks specific mod progression lines (see vyx_intertwined_recipes.js).

ServerEvents.recipes(event => {
  // =========================================================================
  // 1. SYNTHESIZING TIER CATALYSTS (Craftable Backup — Bosses also drop these!)
  // =========================================================================
  event.shaped('vyx:tier_1_catalyst', [
    ' G ',
    'GDG',
    ' G ',
  ], {
    G: 'minecraft:gold_ingot',
    D: 'minecraft:diamond',
  }).id('vyx:tier_1_catalyst_fallback')

  event.shaped('vyx:tier_2_catalyst', [
    'RBR',
    'BDB',
    'RBR',
  ], {
    R: '#vyx:realm_t1',
    B: '#vyx:boss_t1',
    D: 'minecraft:diamond_block',
  }).id('vyx:tier_2_catalyst_fallback')

  event.shaped('vyx:tier_3_catalyst', [
    'RNR',
    'NCN',
    'RNR',
  ], {
    R: '#vyx:realm_t2',
    N: 'minecraft:netherite_ingot',
    C: '#vyx:boss_t2',
  }).id('vyx:tier_3_catalyst_fallback')

  event.shaped('vyx:tier_4_catalyst', [
    'RSR',
    'SCS',
    'RSR',
  ], {
    R: '#vyx:realm_t3',
    S: '#vyx:boss_t3',
    C: '#vyx:tier_3_catalyst',
  }).id('vyx:tier_4_catalyst_fallback')

  event.shaped('vyx:tier_5_catalyst', [
    'RCR',
    'CEC',
    'RCR',
  ], {
    R: '#vyx:realm_t4',
    C: '#vyx:boss_t4',
    E: 'minecraft:dragon_egg',
  }).id('vyx:tier_5_catalyst_fallback')

  // =========================================================================
  // 2. TIER 1 -> TIER 2 BRANCH A: THE TWILIGHT FOREST (vyx:twilight_key)
  //    Parallel to Incendium Nether & Aether+Deep Aether — pick >= 1 of 3!
  //    Requires any Tier 1 Overworld Boss Trophy (#vyx:boss_t1).
  // =========================================================================
  event.shaped('vyx:twilight_key', [
    ' B ',
    'EDE',
    ' C ',
  ], {
    B: '#vyx:boss_t1',
    C: '#vyx:tier_1_catalyst',
    E: 'minecraft:ender_pearl',
    D: 'minecraft:diamond',
  }).id('vyx:twilight_key_boss_gated')

  // =========================================================================
  // 3. TIER 2 -> TIER 3 PARALLEL BRANCH A: THE UNDERGARDEN (undergarden:catalyst)
  //    Requires any Tier 2 Realm material + any Tier 2 Boss Trophy + Tier 2 Catalyst.
  // =========================================================================
  event.remove({ output: 'undergarden:catalyst', not: { id: /^vyx:/ } })
  event.shaped('undergarden:catalyst', [
    'RBR',
    'GCG',
    'RDR',
  ], {
    R: '#vyx:realm_t2',
    B: '#vyx:boss_t2',
    C: '#vyx:tier_2_catalyst',
    G: 'minecraft:gold_ingot',
    D: 'minecraft:diamond',
  }).id('vyx:undergarden_catalyst_gated')

  // =========================================================================
  // 4. TIER 2 -> TIER 3 PARALLEL BRANCH B: ETERNAL STARLIGHT (seeking_eye)
  //    Decoupled from Undergarden! Players can choose Undergarden OR Eternal Starlight
  //    (or both) to enter Tier 3.
  // =========================================================================
  event.remove({ output: 'eternal_starlight:seeking_eye', not: { id: /^vyx:/ } })
  event.shaped('eternal_starlight:seeking_eye', [
    'RBR',
    'AEA',
    'RCR',
  ], {
    R: '#vyx:realm_t2',
    B: '#vyx:boss_t2',
    C: '#vyx:tier_2_catalyst',
    A: 'minecraft:amethyst_shard',
    E: 'minecraft:ender_eye',
  }).id('vyx:eternal_starlight_seeking_eye_gated')

  // =========================================================================
  // 5. TIER 3 -> TIER 4 PARALLEL BRANCH A: THE OTHERSIDE (Heart of the Deep)
  //    Warden drops Heart of the Deep naturally; this deterministic backup
  //    requires any Tier 3 Realm + Tier 3 Boss Trophy + Tier 3 Catalyst.
  // =========================================================================
  event.shaped('deeperdarker:heart_of_the_deep', [
    'EBE',
    'RCR',
    'ESE',
  ], {
    E: 'minecraft:echo_shard',
    B: '#vyx:boss_t3',
    C: '#vyx:tier_3_catalyst',
    R: '#vyx:realm_t3',
    S: 'minecraft:sculk_catalyst',
  }).id('vyx:heart_of_the_deep_craftable')

  // =========================================================================
  // 6. TIER 4 CONVERGENCE: THE END (End Remastered — Any 12 Unique Eyes)
  //    Vanilla structure loot remains 100% intact; these 8 deterministic recipes
  //    reward your chosen realms & playstyles without forcing every dimension.
  // =========================================================================
  event.shaped('endrem:magical_eye', [
    ' W ',
    'WEW',
    ' W ',
  ], {
    W: '#vyx:wizardry_t3',
    E: 'minecraft:ender_eye',
  }).id('vyx:endrem_magical_eye_wizardry')

  event.shaped('endrem:evil_eye', [
    ' D ',
    'DED',
    ' D ',
  ], {
    D: '#vyx:dark_t3',
    E: 'minecraft:ender_eye',
  }).id('vyx:endrem_evil_eye_dark')

  event.shaped('endrem:nether_eye', [
    ' B ',
    'FEF',
    ' B ',
  ], {
    B: 'minecraft:blaze_rod',
    F: 'twilightforest:fiery_ingot',
    E: 'minecraft:ender_eye',
  }).id('vyx:endrem_nether_eye_realm')

  event.shaped('endrem:cold_eye', [
    ' F ',
    'IEI',
    ' F ',
  ], {
    F: 'undergarden:froststeel_ingot',
    I: 'minecraft:blue_ice',
    E: 'minecraft:ender_eye',
  }).id('vyx:endrem_cold_eye_realm')

  event.shaped('endrem:cursed_eye', [
    ' U ',
    'CEU',
    ' C ',
  ], {
    U: 'undergarden:utherium_crystal',
    C: 'twilightforest:carminite',
    E: 'minecraft:ender_eye',
  }).id('vyx:endrem_cursed_eye_realm')

  event.shaped('endrem:exotic_eye', [
    ' G ',
    'AEA',
    ' G ',
  ], {
    G: 'aether:enchanted_gravitite',
    A: 'aquamirae:abyssal_amethyst',
    E: 'minecraft:ender_eye',
  }).id('vyx:endrem_exotic_eye_realm')

  event.shaped('endrem:lost_eye', [
    ' S ',
    'RER',
    ' S ',
  ], {
    S: 'eternal_starlight:aethersent_ingot',
    R: 'deeperdarker:reinforced_echo_shard',
    E: 'minecraft:ender_eye',
  }).id('vyx:endrem_lost_eye_realm')

  event.shaped('endrem:wither_eye', [
    ' T ',
    'SES',
    ' T ',
  ], {
    T: '#vyx:boss_t3',
    S: 'minecraft:nether_star',
    E: 'minecraft:ender_eye',
  }).id('vyx:endrem_wither_eye_catalyst')

  // =========================================================================
  // 7. TIER 5 -> SPACE (Stellaris) & CHAOS (Draconic Evolution)
  // =========================================================================
  // Gate Stellaris Rocket Station behind Tier 4 Realm (Otherside OR End) + Tier 4 Boss + Tier 4 Catalyst
  event.remove({ output: 'stellaris:rocket_station', not: { id: /^vyx:/ } })
  event.shaped('stellaris:rocket_station', [
    'SCS',
    'RBR',
    'SWS',
  ], {
    S: 'stellaris:steel_ingot',
    C: '#vyx:tier_4_catalyst',
    R: '#vyx:realm_t4',
    B: '#vyx:boss_t4',
    W: 'minecraft:crafting_table',
  }).id('vyx:stellaris_rocket_station_gated')

  // Gate Draconic Evolution Wyvern Core & Fusion Crafting Core behind Space (#vyx:realm_t5) + Tier 4 Boss + Catalyst
  event.remove({ output: 'draconicevolution:wyvern_core', not: { id: /^vyx:/ } })
  event.shaped('draconicevolution:wyvern_core', [
    'RCR',
    'DBD',
    'RNR',
  ], {
    R: '#vyx:realm_t5',
    C: '#vyx:tier_4_catalyst',
    D: 'draconicevolution:draconium_core',
    B: '#vyx:boss_t4',
    N: 'minecraft:nether_star',
  }).id('vyx:draconic_wyvern_core_gated')

  event.remove({ output: 'draconicevolution:crafting_core', not: { id: /^vyx:/ } })
  event.shaped('draconicevolution:crafting_core', [
    'DCD',
    'RWR',
    'DBD',
  ], {
    D: 'draconicevolution:draconium_ingot',
    C: '#vyx:tier_4_catalyst',
    R: '#vyx:realm_t4',
    B: '#vyx:boss_t4',
    W: 'draconicevolution:wyvern_core',
  }).id('vyx:draconic_crafting_core_gated')
})
