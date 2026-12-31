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
  // Chip wood block counted as planks, so 8 blocks made a chest that crushed back to
  // 63 wood chips (32 chips invested). It keeps its own block recipes, just not plank status.
  event.remove('minecraft:planks', 'createdieselgenerators:chip_wood_block')
  // Raw redstone block (4 redstone) sat in redstone_ores, so the oritech grinder turned
  // it into 12 redstone. It is a storage block decor piece, not an ore.
  event.remove('minecraft:redstone_ores', 'regions_unexplored:raw_redstone_block')
  event.add('vyx:baking_milk', ['#c:drinks/milk', '#c:buckets/milk'])

  // === Material unification tags for newly added mods (plastics, aluminum/aluminium, coal coke, space metals) ===
  const plastics = [
    'pneumaticcraft:plastic',
    'oritech:plastic_sheet',
    'immersiveengineering:plate_duroplast',
  ]
  event.add('c:plates/plastic', plastics)
  event.add('c:plastics', plastics)
  event.add('c:ingots/plastic', plastics)
  event.add('c:coal_coke', 'immersiveengineering:coal_coke')
  event.add('c:fuels/coal_coke', 'immersiveengineering:coal_coke')
  event.add('c:ingots/aluminium', 'immersiveengineering:ingot_aluminum')
  event.add('c:plates/aluminium', 'immersiveengineering:plate_aluminum')
  event.add('c:dusts/aluminium', 'immersiveengineering:dust_aluminum')
  event.add('c:raw_materials/aluminium', 'immersiveengineering:raw_aluminum')

  // Star Path: make Stellaris and Ad Astra metals & rocket fuel buckets interchangeable by tags
  event.add('c:ingots/desh', ['stellaris:desh_ingot', 'ad_astra:desh_ingot'])
  event.add('c:raw_materials/desh', ['stellaris:raw_desh_ingot', 'ad_astra:raw_desh'])
  event.add('c:storage_blocks/desh', ['stellaris:desh_block', 'ad_astra:desh_block'])
  event.add('c:storage_blocks/raw_desh', ['stellaris:raw_desh_block', 'ad_astra:raw_desh_block'])
  event.add('c:ores/desh', ['stellaris:moon_desh_ore', 'ad_astra:moon_desh_ore', 'ad_astra:deepslate_desh_ore'])
  event.add('c:ores/ostrum', ['stellaris:mars_ostrum_ore', 'ad_astra:mars_ostrum_ore', 'ad_astra:deepslate_ostrum_ore'])
  event.add('c:ingots/ostrum', 'ad_astra:ostrum_ingot')
  event.add('c:ingots/calorite', 'ad_astra:calorite_ingot')
  // Stellaris FuelType.getTypeBasedOnItem checks #c:fuels (TagRegistry.FUEL) for rocket fuel buckets
  event.add('c:fuels', ['stellaris:fuel_bucket', 'ad_astra:fuel_bucket', 'ad_astra:cryo_fuel_bucket'])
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

ServerEvents.tags('fluid', event => {
  // Star Path: unify Stellaris & Ad Astra oils and rocket fuels where each mod reads fluid tags
  event.add('c:fuel', ['stellaris:fuel', 'stellaris:diesel', 'ad_astra:fuel', 'ad_astra:cryo_fuel'])
  event.add('ad_astra:fuel', ['stellaris:fuel', 'stellaris:diesel'])
  event.add('stellaris:vehicle_fuel', ['stellaris:fuel', 'ad_astra:fuel', 'ad_astra:cryo_fuel'])
  event.add('c:oil', ['stellaris:oil', 'ad_astra:oil', 'pneumaticcraft:oil', 'createdieselgenerators:crude_oil'])
  event.add('ad_astra:oil', ['stellaris:oil', 'pneumaticcraft:oil', 'createdieselgenerators:crude_oil'])
  event.add('stellaris:oil', ['stellaris:oil', 'ad_astra:oil', 'pneumaticcraft:oil', 'createdieselgenerators:crude_oil'])

  // Unify Vampirism and Hexerei blood with EvilCraft / NeoVitae blood fluid tags
  event.add('c:blood', ['vampirism:blood', 'hexerei:blood_fluid'])
  event.add('neovitae:essentia_vitae', ['vampirism:blood', 'hexerei:blood_fluid'])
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

  // Broaden hardcoded rods and plastic sheets to unified tags so all mods interoperate cleanly
  event.replaceInput({ mod: 'ad_astra' }, 'ad_astra:steel_rod', '#c:rods/steel')
  event.replaceInput({ mod: 'ad_astra' }, 'ad_astra:iron_rod', '#c:rods/iron')
  event.replaceInput({ mod: 'pneumaticcraft' }, 'pneumaticcraft:plastic', '#c:plates/plastic')
  event.replaceInput({ mod: 'appliedpneumatics' }, 'pneumaticcraft:plastic', '#c:plates/plastic')
  event.replaceInput({ mod: 'oritech' }, 'oritech:plastic_sheet', '#c:plates/plastic')

  // Stellaris Mars Ostrum Ore had no smelting recipe; smelt/blast it to Ad Astra Ostrum Ingot
  event.smelting('ad_astra:ostrum_ingot', 'stellaris:mars_ostrum_ore', 0.7).id('vyx:smelt_stellaris_ostrum_ore')
  event.blasting('ad_astra:ostrum_ingot', 'stellaris:mars_ostrum_ore', 0.7).id('vyx:blast_stellaris_ostrum_ore')

  // Stellaris Fuel Refinery checks exact fluid match (not fluid tag); add Ad Astra Oil -> Stellaris Fuel/Diesel
  event.custom({
    type: 'stellaris:fuel_refinery',
    energyContainer: 100,
    ingredient: { fluid: 'ad_astra:oil', id: 'ad_astra:oil', amount: 10 },
    fuel: { fluid: 'stellaris:fuel', id: 'stellaris:fuel', amount: 5 },
    diesel: { fluid: 'stellaris:diesel', id: 'stellaris:diesel', amount: 5 },
  }).id('vyx:stellaris_refine_ad_astra_oil')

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
