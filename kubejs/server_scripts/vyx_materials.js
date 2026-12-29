// Shared utility ingredients. Preserve species, dimensions and decorative variants.
ServerEvents.tags('item', event => {
  // c:ores already references the vanilla tags. Add missing blocks directly
  // to vanilla tags so the two naming schemes agree without a circular tag.
  event.add('minecraft:iron_ores', ['stellaris:mars_iron_ore', 'stellaris:mercury_iron_ore', 'stellaris:moon_iron_ore'])
  event.add('minecraft:diamond_ores', ['stellaris:mars_diamond_ore', 'stellaris:venus_diamond_ore'])
  event.add('minecraft:gold_ores', 'stellaris:venus_gold_ore')
  event.add('minecraft:coal_ores', 'stellaris:venus_coal_ore')
  event.add('minecraft:redstone_ores', [
    'eternal_starlight:eternal_ice_redstone_ore', 'eternal_starlight:grimstone_redstone_ore',
    'eternal_starlight:haze_ice_redstone_ore', 'eternal_starlight:voidstone_redstone_ore',
  ])
  event.remove('c:ingots/steel', 'oritech:biosteel_ingot')
  event.add('vyx:baking_milk', ['#c:drinks/milk', '#c:buckets/milk'])
  event.add('minecraft:planks', [
    '#aether:planks_crafting', 'graveyard:charred_planks', 'graveyard:scorched_planks',
    'irons_spellbooks:wisewood_planks',
  ])
  event.add('minecraft:logs', ['#graveyard:scorched_logs', '#graveyard:charred_logs'])
  event.add('c:planks/mangrove', ['minecraft:mangrove_planks', 'twilightforest:mangrove_planks'])
  event.add('c:planks/scorched', ['graveyard:scorched_planks', 'born_in_chaos_v1:scorched_planks'])
  event.add('c:stones/polished_end_stone', ['cataclysm:polished_end_stone', 'enderscape:polished_end_stone'])

  const cobbles = [
    'stellaris:moon_cobblestone', 'stellaris:mercury_cobblestone',
    'stellaris:mars_cobblestone', 'stellaris:venus_cobblestone',
    'eternal_starlight:cobbled_radianite', 'iceandfire:chared_cobblestone',
    'iceandfire:crackled_cobblestone', 'iceandfire:frozen_cobblestone',
  ]
  event.add('minecraft:stone_crafting_materials', cobbles)
  event.add('minecraft:stone_tool_materials', cobbles)
  event.add('c:cobblestones', cobbles)
  // c:stones also contains ice and infested blocks. Use only solid stone for machinery.
  const stone = [
    'minecraft:stone', 'minecraft:deepslate', 'minecraft:andesite', 'minecraft:diorite',
    'minecraft:granite', 'minecraft:tuff', 'aether:holystone',
    'deeperdarker:sculk_stone', 'deeperdarker:gloomslate',
    'stellaris:moon_stone', 'stellaris:mercury_stone', 'stellaris:mars_stone', 'stellaris:venus_stone',
    'eternal_starlight:grimstone', 'eternal_starlight:radianite', 'eternal_starlight:voidstone',
    '#c:stones/polished_end_stone',
  ]
  event.add('vyx:solid_stone', stone)
  event.add('c:stones', stone)
})

ServerEvents.recipes(event => {
  // Broaden utility inputs only. Keep wood furniture and stone finishes specific.
  for (let id of ['minecraft:stonecutter', 'minecraft:repeater', 'minecraft:comparator', 'ftbquests:screen_1']) {
    event.replaceInput({ id: id }, 'minecraft:stone', '#vyx:solid_stone')
  }
  for (let mod of ['computercraft', 'oritech', 'draconicevolution']) {
    event.replaceInput({ mod: mod, type: 'minecraft:crafting_shaped' }, 'minecraft:stone', '#vyx:solid_stone')
  }
  for (let id of ['immersive_aircraft:engine', 'create:crafting/logistics/redstone_contact',
    'minecolonies:blockhutcrusher', 'minecolonies:blockhutgraveyard', 'multipiston:multiblock']) {
    event.replaceInput({ id: id }, 'minecraft:cobblestone', '#minecraft:stone_crafting_materials')
  }

  // Same-name decorative sets remain available even where their native grids are identical.
  // A stonecutter has an explicit result selector, so it supports both directions safely.
  const pairs = [['cataclysm:polished_end_stone', 'enderscape:polished_end_stone']]
  for (let form of ['planks', 'log', 'wood', 'stripped_log', 'stripped_wood']) {
    let stripped = form.startsWith('stripped_') ? 'stripped_' : ''
    let suffix = form.replace('stripped_', '')
    let mangrove = stripped + 'mangrove_' + suffix
    let scorched = stripped + 'scorched_' + suffix
    pairs.push(['minecraft:' + mangrove, 'twilightforest:' + mangrove])
    pairs.push(['graveyard:' + scorched, 'born_in_chaos_v1:' + scorched])
  }
  for (let pair of pairs) {
    for (let item of pair) {
      let other = item === pair[0] ? pair[1] : pair[0]
      event.stonecutting(item, other).id('vyx:swap/' + item.replace(':', '/'))
    }
  }
})
