// Vyx-Craft Progressive Dimension Gates & Tier Catalyst Recipes
// Philosophy: Any of the 12 playstyles (or a pricier pure-exploration fallback)
// can unlock every dimension—never hard-locking a player to a single mod.

ServerEvents.recipes(event => {
  // =========================================================================
  // 1. SYNTHESIZING TIER CATALYSTS (Playstyle & Pure-Exploration Options)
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
    B: 'minecraft:blaze_powder',
    D: 'minecraft:diamond_block',
  }).id('vyx:tier_2_catalyst_fallback')

  event.shaped('vyx:tier_3_catalyst', [
    'RNR',
    'NCN',
    'RNR',
  ], {
    R: '#vyx:realm_t2',
    N: 'minecraft:netherite_ingot',
    C: '#vyx:tier_2_catalyst',
  }).id('vyx:tier_3_catalyst_fallback')

  event.shaped('vyx:tier_4_catalyst', [
    'RSR',
    'SCS',
    'RSR',
  ], {
    R: '#vyx:realm_t3',
    S: 'minecraft:nether_star',
    C: '#vyx:tier_3_catalyst',
  }).id('vyx:tier_4_catalyst_fallback')

  event.shaped('vyx:tier_5_catalyst', [
    'RCR',
    'CEC',
    'RCR',
  ], {
    R: '#vyx:realm_t4',
    C: '#vyx:tier_4_catalyst',
    E: 'minecraft:dragon_egg',
  }).id('vyx:tier_5_catalyst_fallback')

  // =========================================================================
  // 2. TIER 1 -> THE TWILIGHT FOREST (vyx:twilight_key)
  // =========================================================================
  event.shaped('vyx:twilight_key', [
    ' C ',
    'EDE',
    ' C ',
  ], {
    C: '#vyx:tier_1_catalyst',
    E: 'minecraft:ender_pearl',
    D: 'minecraft:diamond',
  }).id('vyx:twilight_key_catalyst')

  // Pricier pure-exploration fallback (no side mods needed)
  event.shaped('vyx:twilight_key', [
    'DGD',
    'GEG',
    'DGD',
  ], {
    D: 'minecraft:diamond',
    G: 'minecraft:gold_block',
    E: 'minecraft:ender_pearl',
  }).id('vyx:twilight_key_exploration')

  // =========================================================================
  // 3. TIER 2 -> THE UNDERGARDEN (undergarden:catalyst)
  // =========================================================================
  event.remove({ output: 'undergarden:catalyst' })
  event.shaped('undergarden:catalyst', [
    'RCR',
    'GDG',
    'RCR',
  ], {
    R: '#vyx:realm_t2',
    C: '#vyx:tier_2_catalyst',
    G: 'minecraft:gold_ingot',
    D: 'minecraft:diamond',
  }).id('vyx:undergarden_catalyst_gated')

  // =========================================================================
  // 4. TIER 3 -> ETERNAL STARLIGHT (eternal_starlight:seeking_eye)
  // =========================================================================
  event.remove({ output: 'eternal_starlight:seeking_eye' })
  event.shaped('eternal_starlight:seeking_eye', [
    'RCR',
    'AEA',
    'RCR',
  ], {
    R: '#vyx:realm_t3',
    C: '#vyx:tier_3_catalyst',
    A: 'minecraft:amethyst_shard',
    E: 'minecraft:ender_eye',
  }).id('vyx:eternal_starlight_seeking_eye_gated')

  // =========================================================================
  // 5. TIER 4 -> THE OTHERSIDE (Deterministic Heart of the Deep backup)
  // =========================================================================
  // Warden still drops Heart of the Deep normally; this adds a Tier 3+ craftable path
  event.shaped('deeperdarker:heart_of_the_deep', [
    'ECE',
    'RSR',
    'ECE',
  ], {
    E: 'minecraft:echo_shard',
    C: '#vyx:tier_3_catalyst',
    R: '#vyx:realm_t3',
    S: 'minecraft:sculk_catalyst',
  }).id('vyx:heart_of_the_deep_craftable')

  // =========================================================================
  // 6. TIER 4 -> THE END (End Remastered Eyes Woven Across All Realms)
  //    Vanilla structure loot remains 100% intact; these reward exploring realms!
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
    T: '#vyx:tier_3_catalyst',
    S: 'minecraft:nether_star',
    E: 'minecraft:ender_eye',
  }).id('vyx:endrem_wither_eye_catalyst')

  // =========================================================================
  // 7. TIER 5 -> SPACE (Stellaris) & CHAOS (Draconic Evolution)
  // =========================================================================
  // Gate Stellaris Rocket Station behind Tier 4 Realm + Catalyst
  event.remove({ output: 'stellaris:rocket_station' })
  event.shaped('stellaris:rocket_station', [
    'SCS',
    'RWR',
    'SSS',
  ], {
    S: 'stellaris:steel_ingot',
    C: '#vyx:tier_4_catalyst',
    R: '#vyx:realm_t4',
    W: 'minecraft:crafting_table',
  }).id('vyx:stellaris_rocket_station_gated')

  // Gate Draconic Evolution Wyvern Core & Fusion Crafting Core behind Space/End + Tier 4 Catalyst
  event.remove({ output: 'draconicevolution:wyvern_core' })
  event.shaped('draconicevolution:wyvern_core', [
    'RCR',
    'DND',
    'RCR',
  ], {
    R: '#vyx:realm_t5',
    C: '#vyx:tier_4_catalyst',
    D: 'draconicevolution:draconium_core',
    N: 'minecraft:nether_star',
  }).id('vyx:draconic_wyvern_core_gated')

  event.remove({ output: 'draconicevolution:crafting_core' })
  event.shaped('draconicevolution:crafting_core', [
    'DCD',
    'RWR',
    'DCD',
  ], {
    D: 'draconicevolution:draconium_ingot',
    C: '#vyx:tier_4_catalyst',
    R: '#vyx:realm_t4',
    W: 'draconicevolution:wyvern_core',
  }).id('vyx:draconic_crafting_core_gated')
})
