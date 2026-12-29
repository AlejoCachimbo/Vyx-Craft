// Vyx-Craft Smart-Mob Anti-Grief & Base Protection Rules
// Keeps Enhanced AI's smart combat tactics (sniping, strafing, webbing, flanking,
// leaping, coordinated mobs) while preventing excessive block-breaking & wall-breaching
// against player bases and MineColonies. Pair with FTB Chunks claims for full protection.

ServerEvents.tags('block', event => {
  // Prevent Enhanced AI Miner Mobs from tunneling through player builds & colonies
  event.add('enhancedai:miner_blacklist', [
    '#minecraft:mineable/pickaxe',
    '#minecraft:mineable/axe',
    '#minecraft:mineable/shovel',
    '#minecraft:mineable/hoe',
    '#minecraft:planks',
    '#minecraft:logs',
    '#minecraft:stone_bricks',
    '#minecraft:doors',
    '#minecraft:trapdoors',
    '#minecraft:fences',
    '#minecraft:walls',
  ])

  // Prevent Enhanced AI Ravagers from smashing base blocks
  event.removeAll('enhancedai:breakable_by_ravager')
})

ServerEvents.tags('entity_type', event => {
  // Disable Enhanced AI wall-breaching / ignore-walls creeper swelling
  // (Creepers still ambush and fight normally in the open; FTB Chunks protects claimed land)
  event.removeAll('enhancedai:creeper/change_swell')
  event.removeAll('enhancedai:creeper/tnt_like')
})
