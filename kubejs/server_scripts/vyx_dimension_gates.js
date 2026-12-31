// Vyx-Craft Branching Dimension Gates & Tier Catalyst Recipes
// Philosophy:
// - NOT every dimension is required for Main World Progression (choose your route!).
// - Boss kills (#vyx:boss_t1..t4) gate key tier transitions across Main Progression.
// - Every individual dimension unlocks specific mod progression lines (see vyx_intertwined_recipes.js).

ServerEvents.recipes(event => {
  // =========================================================================
  // 1. SYNTHESIZING TIER CATALYSTS (Craft-only — see EMI for solo & multi-path recipes)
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
  })
    // There is only one egg in the world until Tier 5 antimatter, and other recipes need it too.
    .keepIngredient('minecraft:dragon_egg')
    .id('vyx:tier_5_catalyst_fallback')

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

  event.remove({ output: 'endrem:exotic_eye', not: { id: /^vyx:/ } })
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
  // 7. TIER 5 -> SPACE (Star Path: Stellaris + Ad Astra + Astral Sorcery) & CHAOS (Draconic Evolution)
  // =========================================================================
  // Gate Stellaris Rocket Station behind Tier 4 Realm + Tier 4 Boss + Tier 4 Catalyst + Astral Starmetal
  event.remove({ output: 'stellaris:rocket_station', not: { id: /^vyx:/ } })
  event.shaped('stellaris:rocket_station', [
    'SCS',
    'RBR',
    'MWT',
  ], {
    S: '#c:ingots/steel',
    C: '#vyx:tier_4_catalyst',
    R: '#vyx:realm_t4',
    B: '#vyx:boss_t4',
    M: 'astralsorcery:starmetal_ingot',
    W: 'minecraft:crafting_table',
    T: ['astralsorcery:resonating_gem', 'minecraft:nether_star'],
  }).id('vyx:stellaris_rocket_station_gated')

  // Boss route for Starmetal, so space stays open to players who skip Astral Sorcery
  event.shapeless('4x astralsorcery:starmetal_ingot', [
    '#vyx:tier_4_catalyst',
    '4x minecraft:iron_ingot',
    'minecraft:amethyst_shard',
  ]).id('vyx:starmetal_boss_route')

  // Gate Ad Astra NASA Workbench & Launch Pad identically behind Tier 4 + Astral Sorcery Starmetal
  event.remove({ output: 'ad_astra:nasa_workbench', not: { id: /^vyx:/ } })
  event.shaped('ad_astra:nasa_workbench', [
    'PCP',
    'RBR',
    'MWT',
  ], {
    P: '#c:plates/steel',
    C: '#vyx:tier_4_catalyst',
    R: '#vyx:realm_t4',
    B: '#vyx:boss_t4',
    M: 'astralsorcery:starmetal_ingot',
    W: 'minecraft:crafting_table',
    T: '#c:storage_blocks/steel',
  }).id('vyx:ad_astra_nasa_workbench_gated')

  event.remove({ output: 'ad_astra:launch_pad', not: { id: /^vyx:/ } })
  event.shaped('ad_astra:launch_pad', [
    'PMP',
    'RCR',
    'PMP',
  ], {
    P: '#c:plates/steel',
    M: 'astralsorcery:starmetal_ingot',
    R: '#c:rods/steel',
    C: '#vyx:tier_4_catalyst',
  }).id('vyx:ad_astra_launch_pad_gated')

  // Star Path Later Rockets: require Starmetal (Tier 2) and vyx:keystone_starbound (Tiers 3 & 4)
  event.remove({ id: 'ad_astra:nasa_workbench/tier_2_rocket_from_nasa_workbench' })
  event.custom({
    type: 'ad_astra:nasa_workbench',
    ingredients: [
      { item: 'ad_astra:rocket_nose_cone' },
      { tag: 'ad_astra:desh_blocks' },
      { tag: 'ad_astra:desh_blocks' },
      { item: 'astralsorcery:starmetal_ingot' },
      { item: 'astralsorcery:starmetal_ingot' },
      { tag: 'ad_astra:desh_blocks' },
      { tag: 'ad_astra:desh_blocks' },
      { item: 'ad_astra:rocket_fin' },
      { item: 'ad_astra:desh_tank' },
      { item: 'ad_astra:desh_tank' },
      { item: 'ad_astra:rocket_fin' },
      { item: 'ad_astra:rocket_fin' },
      { item: 'ad_astra:desh_engine' },
      { item: 'ad_astra:rocket_fin' },
    ],
    result: { count: 1, id: 'ad_astra:tier_2_rocket' },
  }).id('vyx:ad_astra_tier_2_rocket_starpath')

  event.remove({ id: 'ad_astra:nasa_workbench/tier_3_rocket_from_nasa_workbench' })
  event.custom({
    type: 'ad_astra:nasa_workbench',
    ingredients: [
      { item: 'ad_astra:rocket_nose_cone' },
      { tag: 'ad_astra:ostrum_blocks' },
      { tag: 'ad_astra:ostrum_blocks' },
      { item: 'vyx:keystone_starbound' },
      { item: 'vyx:keystone_starbound' },
      { tag: 'ad_astra:ostrum_blocks' },
      { tag: 'ad_astra:ostrum_blocks' },
      { item: 'ad_astra:rocket_fin' },
      { item: 'ad_astra:ostrum_tank' },
      { item: 'ad_astra:ostrum_tank' },
      { item: 'ad_astra:rocket_fin' },
      { item: 'ad_astra:rocket_fin' },
      { item: 'ad_astra:ostrum_engine' },
      { item: 'ad_astra:rocket_fin' },
    ],
    result: { count: 1, id: 'ad_astra:tier_3_rocket' },
  }).id('vyx:ad_astra_tier_3_rocket_starpath')

  event.remove({ id: 'ad_astra:nasa_workbench/tier_4_rocket_from_nasa_workbench' })
  event.custom({
    type: 'ad_astra:nasa_workbench',
    ingredients: [
      { item: 'ad_astra:rocket_nose_cone' },
      { tag: 'ad_astra:calorite_blocks' },
      { tag: 'ad_astra:calorite_blocks' },
      { item: 'vyx:keystone_starbound' },
      { item: 'astralsorcery:celestial_crystal' },
      { tag: 'ad_astra:calorite_blocks' },
      { tag: 'ad_astra:calorite_blocks' },
      { item: 'ad_astra:rocket_fin' },
      { item: 'ad_astra:calorite_tank' },
      { item: 'ad_astra:calorite_tank' },
      { item: 'ad_astra:rocket_fin' },
      { item: 'ad_astra:rocket_fin' },
      { item: 'ad_astra:calorite_engine' },
      { item: 'ad_astra:rocket_fin' },
    ],
    result: { count: 1, id: 'ad_astra:tier_4_rocket' },
  }).id('vyx:ad_astra_tier_4_rocket_starpath')

  // =========================================================================
  // 8. DIVINERPG REALM PORTAL GATES (Iceika T2 -> Eden/Arcana/Wildwood T3 ->
  //    Apalachia/Skythern/Mortum T4 -> Vethea T4-T5)
  // =========================================================================
  // Iceika (Tier 2): gate both Snow Globe and Ice Stone (which also lights Iceika via icy_fire)
  event.remove({ output: 'divinerpg:snow_globe', not: { id: /^vyx:/ } })
  event.shaped('divinerpg:snow_globe', [
    'GCG',
    'RSR',
    'DBD',
  ], {
    G: '#c:glass_blocks/colorless',
    C: '#vyx:tier_1_catalyst',
    R: '#vyx:realm_t1',
    S: 'minecraft:snow_block',
    D: 'minecraft:diamond',
    B: '#vyx:boss_t1',
  }).id('vyx:divinerpg_snow_globe_gated')

  event.remove({ id: 'divinerpg:shaped/ice_stone' })
  event.shaped('divinerpg:ice_stone', [
    'III',
    'IBI',
    'ICI',
  ], {
    I: 'divinerpg:ice_shards',
    B: '#vyx:boss_t1',
    C: '#vyx:tier_1_catalyst',
  }).id('vyx:divinerpg_ice_stone_gated')

  // Arcana (Tier 3): gate Arcana Portal Frame behind Tier 2 Realm + Boss + Catalyst
  event.remove({ id: 'divinerpg:shaped/arcana_portal_frame' })
  event.shaped('12x divinerpg:arcana_portal_frame', [
    'RCR',
    'ISI',
    'GBG',
  ], {
    R: '#vyx:realm_t2',
    C: '#vyx:tier_2_catalyst',
    I: '#c:storage_blocks/iron',
    S: '#divinerpg:gems/soulfire',
    G: 'divinerpg:shadow_bar',
    B: '#vyx:boss_t2',
  }).id('vyx:divinerpg_arcana_frame_gated')

  // Eden (Tier 3): Divine Stone creates Divine Flame -> Eden Rift/Portal; gate to Tier 3 entry
  event.remove({ id: 'divinerpg:shaped/divine_stone' })
  event.shaped('divinerpg:divine_stone', [
    'DRD',
    'DBD',
    'DCD',
  ], {
    D: 'divinerpg:divine_shards',
    R: '#vyx:realm_t2',
    B: '#vyx:boss_t2',
    C: '#vyx:tier_2_catalyst',
  }).id('vyx:divinerpg_divine_stone_gated')

  event.remove({ id: 'divinerpg:shaped/eden_block' })
  event.shaped('divinerpg:eden_block', [
    'EEE',
    'ECE',
    'EEE',
  ], {
    E: 'divinerpg:eden_chunk',
    C: '#vyx:tier_2_catalyst',
  }).id('vyx:divinerpg_eden_block_gated')

  // Wildwood (Tier 3): frame requires Wildwood Chunks + Tier 3 Catalyst
  event.remove({ id: 'divinerpg:shaped/wildwood_block' })
  event.shaped('divinerpg:wildwood_block', [
    'WWW',
    'WCW',
    'WWW',
  ], {
    W: 'divinerpg:wildwood_chunk',
    C: '#vyx:tier_3_catalyst',
  }).id('vyx:divinerpg_wildwood_block_gated')

  // Apalachia (Tier 3->4): frame requires Apalachia Chunks + Tier 3 Boss + Tier 3 Catalyst
  event.remove({ id: 'divinerpg:shaped/apalachia_block' })
  event.shaped('divinerpg:apalachia_block', [
    'AAA',
    'ABA',
    'ACA',
  ], {
    A: 'divinerpg:apalachia_chunk',
    B: '#vyx:boss_t3',
    C: '#vyx:tier_3_catalyst',
  }).id('vyx:divinerpg_apalachia_block_gated')

  // Skythern (Tier 4): frame requires Skythern Chunks + Tier 4 Realm + Tier 4 Catalyst
  event.remove({ id: 'divinerpg:shaped/skythern_block' })
  event.shaped('divinerpg:skythern_block', [
    'SSS',
    'SRS',
    'SCS',
  ], {
    S: 'divinerpg:skythern_chunk',
    R: '#vyx:realm_t4',
    C: '#vyx:tier_4_catalyst',
  }).id('vyx:divinerpg_skythern_block_gated')

  // Mortum (Tier 4): frame requires Mortum Chunks + Tier 4 Boss + Tier 4 Catalyst
  event.remove({ id: 'divinerpg:shaped/mortum_block' })
  event.shaped('divinerpg:mortum_block', [
    'MMM',
    'MBM',
    'MCM',
  ], {
    M: 'divinerpg:mortum_chunk',
    B: '#vyx:boss_t4',
    C: '#vyx:tier_4_catalyst',
  }).id('vyx:divinerpg_mortum_block_gated')

  // Vethea (Tier 4->5): Nightmare Bed requires Mortum Heart + Mortum Block + Tier 4 Boss + Realm + Catalyst
  event.remove({ id: 'divinerpg:shaped/nightmare_bed' })
  event.shaped('divinerpg:nightmare_bed', [
    'HCH',
    'RBR',
    'MMM',
  ], {
    H: 'divinerpg:mortum_heart',
    C: '#vyx:tier_4_catalyst',
    R: '#vyx:realm_t4',
    B: '#vyx:boss_t4',
    M: 'divinerpg:mortum_block',
  }).id('vyx:divinerpg_nightmare_bed_gated')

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
