// Regions Unexplored and Hybrid Aquatic integration.
// Both mods already tag their logs, planks and most fish into the common tags, and
// Create cutting recipes are generated for their woods at runtime. What was missing:
// stripped Regions Unexplored logs in minecraft:logs, Mekanism sawing and Farmer's
// Delight cutting board stripping for their logs, 10 flowers in no flower tag at all,
// and cooked mussel/clam in no cooked fish tag.

ServerEvents.tags('item', event => {
  const ruWoods = [
    'baobab', 'blackwood', 'brimwood', 'cobalt', 'cypress', 'dead', 'eucalyptus', 'joshua',
    'kapok', 'larch', 'magnolia', 'maple', 'palm', 'pine', 'redwood', 'socotra', 'willow', 'wisteria',
  ]
  let strippedLogs = ruWoods.map(wood => 'regions_unexplored:stripped_' + wood + '_log')
  event.add('minecraft:logs', strippedLogs)
  event.add('minecraft:logs_that_burn', strippedLogs)

  // Small flowers and bioshrooms were in no flower tag, so bees, Create biomass mixing,
  // Hexalia nectar and Mekanism biofuel crushing skipped them.
  let smallFlowers = [
    'regions_unexplored:blue_bioshroom', 'regions_unexplored:green_bioshroom',
    'regions_unexplored:pink_bioshroom', 'regions_unexplored:yellow_bioshroom',
    'regions_unexplored:corpse_flower', 'regions_unexplored:saguaro_cactus_flower',
  ]
  let tallFlowers = [
    'regions_unexplored:tall_blue_bioshroom', 'regions_unexplored:tall_green_bioshroom',
    'regions_unexplored:tall_pink_bioshroom', 'regions_unexplored:tall_yellow_bioshroom',
  ]
  event.add('minecraft:small_flowers', smallFlowers)
  event.add('minecraft:tall_flowers', tallFlowers)
  event.add('minecraft:flowers', smallFlowers.concat(tallFlowers))

  // Cooked mussel and clam had no food tags at all.
  event.add('c:foods/cooked_fish', ['hybrid_aquatic:cooked_mussel', 'hybrid_aquatic:cooked_clam'])
  event.add('c:foods/cooked_fishes', ['hybrid_aquatic:cooked_mussel', 'hybrid_aquatic:cooked_clam'])
})

ServerEvents.recipes(event => {
  const woods = [
    'baobab', 'blackwood', 'brimwood', 'cobalt', 'cypress', 'dead', 'eucalyptus', 'joshua',
    'kapok', 'larch', 'magnolia', 'maple', 'palm', 'pine', 'redwood', 'socotra', 'willow', 'wisteria',
  ]
  // Farmer's Delight cutting board stripping, same shape as the vanilla log recipe.
  for (let wood of woods) {
    event.custom({
      type: 'farmersdelight:cutting',
      ingredients: [{ item: 'regions_unexplored:' + wood + '_log' }],
      tool: [
        { action: 'axe_strip', type: 'farmersdelight:item_ability' },
        { tag: 'minecraft:axes' },
      ],
      result: [
        { item: { id: 'regions_unexplored:stripped_' + wood + '_log', count: 1 } },
        { item: { id: 'farmersdelight:tree_bark', count: 1 } },
      ],
      sound: { sound_id: 'minecraft:item.axe.strip' },
    }).id('vyx:worldgen/fd_strip/ru_' + wood)
  }
  event.custom({
    type: 'farmersdelight:cutting',
    ingredients: [{ item: 'hybrid_aquatic:driftwood_log' }],
    tool: [
      { action: 'axe_strip', type: 'farmersdelight:item_ability' },
      { tag: 'minecraft:axes' },
    ],
    result: [
      { item: { id: 'hybrid_aquatic:stripped_driftwood_log', count: 1 } },
      { item: { id: 'farmersdelight:tree_bark', count: 1 } },
    ],
    sound: { sound_id: 'minecraft:item.axe.strip' },
  }).id('vyx:worldgen/fd_strip/hybrid_driftwood')

  // Mekanism sawing, same yield as the vanilla log recipe (6 planks, sawdust at 25%).
  for (let wood of woods) {
    event.custom({
      type: 'mekanism:sawing',
      input: { item: 'regions_unexplored:' + wood + '_log', count: 1 },
      main_output: { id: 'regions_unexplored:' + wood + '_planks', count: 6 },
      secondary_output: { id: 'mekanism:sawdust', count: 1 },
      secondary_chance: 0.25,
    }).id('vyx:worldgen/mek_sawing/ru_' + wood)
  }
  event.custom({
    type: 'mekanism:sawing',
    input: { item: 'hybrid_aquatic:driftwood_log', count: 1 },
    main_output: { id: 'hybrid_aquatic:driftwood_planks', count: 6 },
    secondary_output: { id: 'mekanism:sawdust', count: 1 },
    secondary_chance: 0.25,
  }).id('vyx:worldgen/mek_sawing/hybrid_driftwood')
})
