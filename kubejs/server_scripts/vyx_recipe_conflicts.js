// Preserve one recipe for equivalent results and distinct grids for different ones.
// Remove by ID only. Never remove every recipe for a shared output here.
ServerEvents.recipes(event => {
  const drop = id => event.remove({ id: id })
  for (let id of [
    // Almost Unified runs first and already merges identical block/ingot/nugget/raw/dust recipes into one.
    // Never list a recipe here unless another one still makes the same conversion, or both copies disappear.
    'iceandfire:copper_nuggets_to_ingot',
    'twilightforest:copper_nuggets_to_ingot',
    'iceandfire:silver_ingot_to_silver_block',
    'iceandfire:silver_nugget_to_silver_ingot',
    'iceandfire:raw_silver_to_raw_silver_block',
    'stellaris:misc/raw_uranium_block',
    'stellaris:misc/steel_nugget_to_steel_ingot',
    'stellaris:misc/uranium_block',
    'mobs_of_mythology:bronze_block',
    // Four crafting grids for the same steel block. The Stellaris one stays.
    'immersiveengineering:crafting/ingot_steel_to_storage_steel', 'mekanism:storage_blocks/steel', 'createbigcannons:steel_block',
    'mekanism:processing/uranium/raw_storage_blocks/from_raw',

    // Duplicate ingot/block/nugget/raw conversions from newly added mods (keep canonical owners:
    // Create copper/brass, CreateAddition electrum, Oritech steel/nickel/raw_uranium, Mekanism lead/uranium/bronze/steel_nuggets,
    // Occultism silver, Immersive Engineering aluminum/constantan, Stellaris desh block/ingot/raw, Ad Astra ostrum/calorite/desh_nugget).

    'werewolves:raw_silver_block_from_raw_silver_ingot',
    'werewolves:silver_block_from_silver_ingot',
    'werewolves:silver_ingot_from_nuggets',
    'mekmm:processing/silver/ingot/from_nuggets',
    'mekmm:processing/silver/raw_storage_blocks/from_raw', 'mekmm:processing/silver/storage_blocks/from_ingots',
    'moremekanismprocessing:processing/aluminum/ingot/from_nugget', 'moremekanismprocessing:processing/aluminum/nugget/from_ingot',
    'moremekanismprocessing:processing/azure_silver/ingot/from_nugget', 'moremekanismprocessing:processing/azure_silver/nugget/from_ingot',
    'moremekanismprocessing:processing/desh/nugget/from_ingot',
    'moremekanismprocessing:processing/nickel/ingot/from_nugget',
    'moremekanismprocessing:processing/silver/ingot/from_nugget',
    'createbigcannons:bronze_block',
    'createbigcannons:bronze_ingot_from_nuggets',
    'createbigcannons:steel_ingot_from_nuggets',
    'ad_astra:steel_block', 'ad_astra:steel_ingot',
    'ad_astra:desh_block', 'ad_astra:desh_ingot_from_desh_block', 'ad_astra:raw_desh', 'ad_astra:raw_desh_block',
    'immersiveengineering:crafting/ingot_electrum_to_nugget_electrum', 'immersiveengineering:crafting/ingot_electrum_to_storage_electrum',
    'immersiveengineering:crafting/nugget_electrum_to_ingot_electrum', 'immersiveengineering:crafting/storage_electrum_to_ingot_electrum',
    'immersiveengineering:crafting/ingot_lead_to_storage_lead',
    'immersiveengineering:crafting/nugget_lead_to_ingot_lead',
    'immersiveengineering:crafting/raw_lead_to_raw_block_lead',
    'immersiveengineering:crafting/ingot_nickel_to_storage_nickel',
    'immersiveengineering:crafting/nugget_nickel_to_ingot_nickel',
    'immersiveengineering:crafting/raw_nickel_to_raw_block_nickel',
    'immersiveengineering:crafting/ingot_silver_to_storage_silver',
    'immersiveengineering:crafting/nugget_silver_to_ingot_silver',
    'immersiveengineering:crafting/raw_silver_to_raw_block_silver',
    'immersiveengineering:crafting/nugget_steel_to_ingot_steel',
    'immersiveengineering:crafting/ingot_uranium_to_storage_uranium',
    'immersiveengineering:crafting/nugget_uranium_to_ingot_uranium',
    'immersiveengineering:crafting/raw_uranium_to_raw_block_uranium',

    // Mirrored stairs/chalk and redundant building recipes.
    'legendary_monsters:ancient_dripstone_brick_stairs_left',
    'legendary_monsters:ancient_dripstone_tile_stairs_left',
    'occultism:crafting/chalk_white_impure2', 'stellaris:misc/vertical_mercury_stone_slab',
    'enderscape:purpur_slab', 'enderscape:purpur_stairs',
    'aether:holystone_stonecutter',
    'deep_aether:skyroot_crafting_table',
    'aether:mossy_holystone_with_moss', 'aether:mossy_holystone_with_vine', 'aether:poison_dart',
    'minecraft:mossy_stone_bricks_from_moss_block', 'minecraft:mossy_stone_bricks_from_vine',
    'minecraft:mossy_cobblestone_from_moss_block', 'minecraft:mossy_cobblestone_from_vine',

    // One egg/milk recipe covers the original cake and pie variants.
    'aether:moa_egg_cake', 'aether:skyroot_milk_bucket_cake', 'aether:skyroot_milk_bucket_moa_egg_cake',
    'aether:moa_egg_pumpkin_pie', 'naturalist:cake', 'naturalist:pumpkin_pie',
    'deep_aether:cake', 'deep_aether:pumpkin_pie', 'farmersdelight:cake_from_milk_bottle',
    'minecraft:cake', 'minecraft:pumpkin_pie',
  ]) drop(id)

  for (let name of ['dispenser', 'dropper', 'lever', 'observer', 'piston']) {
    drop('terralith:' + name + '_alt')
    event.replaceInput({ id: 'minecraft:' + name }, 'minecraft:cobblestone', '#minecraft:stone_crafting_materials')
  }
  for (let name of [
    'piston', 'gravitite_jukebox', 'zanite_vanilla_shield', 'beehive', 'grindstone', 'jukebox',
    'loom', 'iron_vanilla_shield', 'smithing_table', 'tripwire_hook', 'barrel', 'cartography_table',
    'chest', 'crafting_table', 'fletching_table', 'note_block',
  ]) drop('aether:skyroot_' + name)

  for (let name of ['grindstone', 'tripwire_hook']) {
    event.replaceInput({ id: 'minecraft:' + name }, 'minecraft:stick', '#c:rods/wooden')
  }
  event.shaped('minecraft:cake', ['MMM', 'SES', 'WWW'], {
    M: '#vyx:baking_milk', S: 'minecraft:sugar', E: '#c:eggs', W: '#c:crops/wheat',
  }).id('minecraft:cake')
  event.shapeless('minecraft:pumpkin_pie', ['minecraft:pumpkin', 'minecraft:sugar', '#c:eggs']).id('minecraft:pumpkin_pie')

  // Horizontal bottles make feta, vertical bottles make yogurt.
  drop('minecolonies:yogurt')
  event.shaped('minecolonies:yogurt', ['M', 'M'], { M: 'minecolonies:large_milk_bottle' }).id('minecolonies:yogurt')
  drop('easy_mob_farm:consumable/milk_bottle_from_bucket')
  event.shapeless('easy_mob_farm:milk_bottle', ['farmersdelight:milk_bottle']).id('vyx:bottled_milk')
  event.replaceInput({ id: 'farmersdelight:milk_bottle' }, 'minecraft:milk_bucket', '#c:buckets/milk')

  // The original diagonal stays with the spear. Add a redstone grip to the build tool.
  drop('structurize:sceptersteel')
  event.shaped('structurize:sceptersteel', ['  I', ' S ', 'SR '], {
    I: 'minecraft:iron_ingot', S: '#c:rods/wooden', R: 'minecraft:redstone',
  }).id('structurize:sceptersteel')
  drop('forbidden_arcanus:utrem_jar')
  event.shaped('forbidden_arcanus:utrem_jar', [' P ', 'G G', 'GGG'], {
    P: 'forbidden_arcanus:edelwood_planks', G: '#c:glass_blocks/colorless',
  }).id('forbidden_arcanus:utrem_jar')

  for (let suffix of ['', '_stripped']) {
    let wood = 'evilcraft:undead_wood' + suffix
    drop('evilcraft:crafting/undead_wood' + suffix)
    event.shaped('3x ' + wood, ['LL', 'LL'], { L: 'evilcraft:undead_log' + suffix })
      .id('evilcraft:crafting/undead_wood' + suffix)
  }
  // Vertical honeycomb selects a wood-specific hive. Horizontal stays generic.
  for (let wood of ['acacia', 'bamboo', 'birch', 'cherry', 'crimson', 'dark_oak', 'jungle', 'mangrove', 'spruce', 'warped']) {
    let hive = 'friendsandfoes:' + wood + '_beehive'
    drop(hive)
    event.shaped(hive, ['PHP', 'PHP', 'PHP'], {
      P: 'minecraft:' + wood + '_planks', H: 'minecraft:honeycomb',
    }).id(hive)
  }
  drop('graveyard:charred_planks')
  event.shaped('8x graveyard:charred_planks', ['PPP', 'PCP', 'PPP'], {
    P: '#c:planks/scorched', C: 'minecraft:coal',
  }).id('graveyard:charred_planks')

  // Special Skyroot outputs use the same woods as the vanilla recipes.
  for (let item of ['stick', 'bed', 'bucket', 'bookshelf']) drop('aether:skyroot_' + item)
  event.shaped('4x aether:skyroot_stick', ['P ', ' P'], { P: '#aether:skyroot_stick_crafting' }).id('aether:skyroot_stick')
  event.shaped('aether:skyroot_bucket', [' S ', 'P P', ' P '], {
    P: '#aether:skyroot_tool_crafting', S: 'aether:skyroot_stick',
  }).id('aether:skyroot_bucket')
  event.shaped('aether:skyroot_bed', ['WWW', 'PPP', 'S S'], {
    W: '#minecraft:wool', P: '#aether:planks_crafting', S: 'aether:skyroot_stick',
  }).id('aether:skyroot_bed')
  event.shaped('aether:skyroot_bookshelf', ['PBP', 'PBP', 'PBP'], {
    P: '#aether:planks_crafting', B: 'minecraft:book',
  }).id('aether:skyroot_bookshelf')

  for (let rock of ['tainted', 'twisted']) {
    for (let block of [rock + '_rock_bricks', 'small_' + rock + '_rock_bricks', rock + '_rock_tiles']) {
      let base = 'malum:runic_' + block
      drop(base + '_wall')
      event.shaped('6x ' + base + '_wall', ['BBB', 'BBB'], { B: base }).id(base + '_wall')
    }
  }
  drop('stellaris:misc/venus_smooth_sandstone')
  event.shaped('4x stellaris:venus_smooth_sandstone', ['SSS', ' S '], {
    S: 'stellaris:venus_sandstone',
  }).id('stellaris:misc/venus_smooth_sandstone')
  drop('enderscape:polished_end_stone')
  event.shaped('4x enderscape:polished_end_stone', ['SSS', ' S '], {
    S: 'minecraft:end_stone',
  }).id('enderscape:polished_end_stone')
  drop('enderscape:chiseled_purpur')
  event.shaped('enderscape:chiseled_purpur', ['SS'], { S: 'minecraft:purpur_slab' }).id('enderscape:chiseled_purpur')
  drop('cataclysm:purpur_wall')
  event.shaped('6x cataclysm:purpur_wall', ['PP', 'PP', 'PP'], {
    P: 'minecraft:purpur_block',
  }).id('cataclysm:purpur_wall')

  // Keep the helmet grid for MekanismTools Steel Helmet; give Stellaris Rocket Fin a fin silhouette.
  drop('stellaris:misc/rocket_fin')
  event.shaped('stellaris:rocket_fin', [' S ', 'SSS', 'S S'], {
    S: '#c:ingots/steel',
  }).id('stellaris:misc/rocket_fin')
})

// Other vanilla workstations.
ServerEvents.recipes(event => {
  // Occultism's recipes already accept both mods through c:ores and c:raw_materials.
  for (let id of [
    'iceandfire:furnace/deepslate_silver_ingot', 'iceandfire:furnace/deepslate_silver_ingot_blasting',
    'iceandfire:furnace/silver_ingot', 'iceandfire:furnace/silver_ingot_blasting',
    'malum:natural_quartz_from_smelting', 'malum:natural_quartz_from_deepslate_smelting',
    'malum:natural_quartz_from_blasting', 'malum:natural_quartz_from_deepslate_blasting',
    'minecraft:quartz', 'minecraft:quartz_from_blasting',
    'naturalist:cooked_egg', 'naturalist:cooked_egg_from_smoking', 'naturalist:cooked_egg_from_campfire_cooking',
    'cataclysm:stonecutting/azure_seastone_wall_from_stonecutting',
    'cataclysm_spellbooks:smithing/abyssal_warloock_leggings_smithing',
    // Duplicate dust/raw smelting & blasting from newly added mods

    'mekmm:processing/silver/ingot/from_dust_smelting', 'mekmm:processing/silver/ingot/from_dust_blasting',
    'immersiveengineering:smelting/ingot_lead_from_dust', 'immersiveengineering:smelting/ingot_lead_from_dust_from_blasting',
    'immersiveengineering:smelting/ingot_nickel3', 'immersiveengineering:smelting/ingot_nickel_from_blasting3',
    'immersiveengineering:smelting/ingot_nickel_from_dust', 'immersiveengineering:smelting/ingot_nickel_from_dust_from_blasting',
    'immersiveengineering:smelting/ingot_silver_from_dust', 'immersiveengineering:smelting/ingot_silver_from_dust_from_blasting',
    'immersiveengineering:smelting/ingot_steel_from_dust', 'immersiveengineering:smelting/ingot_steel_from_dust_from_blasting',
    'immersiveengineering:smelting/ingot_uranium3', 'immersiveengineering:smelting/ingot_uranium_from_blasting3',
    'immersiveengineering:smelting/ingot_uranium_from_dust', 'immersiveengineering:smelting/ingot_uranium_from_dust_from_blasting',
    'immersiveengineering:smelting/ingot_electrum_from_dust', 'immersiveengineering:smelting/ingot_electrum_from_dust_from_blasting',
    'ad_astra:smelting/desh_ingot_from_smelting_raw_desh', 'ad_astra:blasting/desh_ingot_from_blasting_raw_desh',
  ]) event.remove({ id: id })
  for (let method of ['smelting', 'blasting']) {
    event.remove({ id: 'stellaris:misc/uranium_from_' + method })
    event.remove({ id: 'stellaris:misc/uranium_from_' + method + '_raw_uranium' })
    event.remove({ id: 'mekanism:processing/uranium/ingot/from_ore_' + method })
    event.remove({ id: 'mekanism:processing/uranium/ingot/from_raw_' + method })
  }
  event.custom({
    type: 'minecraft:smelting',
    category: 'misc',
    cookingtime: 200,
    experience: 0.6,
    ingredient: { tag: 'c:ores/uranium' },
    result: { id: 'mekanism:ingot_uranium', count: 1 },
  }).id('mekanism:processing/uranium/ingot/from_ore_smelting')
  event.custom({
    type: 'minecraft:blasting',
    category: 'misc',
    cookingtime: 100,
    experience: 0.6,
    ingredient: { tag: 'c:ores/uranium' },
    result: { id: 'mekanism:ingot_uranium', count: 1 },
  }).id('mekanism:processing/uranium/ingot/from_ore_blasting')
  event.custom({
    type: 'minecraft:smelting',
    category: 'misc',
    cookingtime: 200,
    experience: 0.6,
    ingredient: { tag: 'c:raw_materials/uranium' },
    result: { id: 'mekanism:ingot_uranium', count: 1 },
  }).id('mekanism:processing/uranium/ingot/from_raw_smelting')
  event.custom({
    type: 'minecraft:blasting',
    category: 'misc',
    cookingtime: 100,
    experience: 0.6,
    ingredient: { tag: 'c:raw_materials/uranium' },
    result: { id: 'mekanism:ingot_uranium', count: 1 },
  }).id('mekanism:processing/uranium/ingot/from_raw_blasting')
  for (let suffix of ['', '_from_smoking', '_from_campfire_cooking']) {
    event.replaceInput({ id: 'farmersdelight:fried_egg' + suffix }, 'minecraft:egg', '#c:eggs')
  }
  event.shapeless('naturalist:cooked_egg', ['farmersdelight:fried_egg']).id('vyx:cooked_egg')
  event.stonecutting('cataclysm:azure_seastone_wall', 'cataclysm:azure_seastone')
    .id('cataclysm:stonecutting/azure_seastone_wall_from_stonecutting')
  event.custom({
    type: 'minecraft:smithing_transform',
    template: { item: 'cataclysm_spellbooks:abyssal_rune' },
    base: { tag: 'irons_spellbooks:wizard_base_leggings' },
    addition: { item: 'irons_spellbooks:arcane_essence' },
    result: { id: 'cataclysm_spellbooks:abyssal_warlock_leggings', count: 1 },
  }).id('cataclysm_spellbooks:smithing/abyssal_warloock_leggings_smithing')

  // Multi-tools can be in several vanilla tags. Only the material-swap template
  // uses this precedence. Combat, mining and enchantment tags stay intact.
  const exclusions = {
    axe: ['pickaxes'],
    shovel: ['pickaxes', 'axes'],
    sword: ['pickaxes', 'axes', 'shovels', 'hoes'],
  }
  for (let metal of ['iron', 'golden', 'diamond', 'poseidite', 'totemic_gold', 'sculkium', 'shulkerate']) {
    let vanilla = ['iron', 'golden', 'diamond'].includes(metal)
    let prefix = vanilla ? 'minecraft:' : 'l2complements:'
    let folder = vanilla ? 'vanilla' : 'generated_tools/' + metal
    for (let tool of Object.keys(exclusions)) {
      let name = metal + '_' + tool
      let id = 'l2complements:' + folder + '/upgrade/' + name
      event.remove({ id: id })
      event.custom({
        type: 'minecraft:smithing_transform',
        'neoforge:conditions': [{
          type: 'l2core:bool_config', expected: true, line: ['recipe', 'enableToolRecraftRecipe'],
          path: 'l2configs/l2complements-common.toml',
        }],
        template: { item: 'l2complements:material_swap_smithing_template' },
        addition: { item: prefix + (metal === 'golden' ? 'gold' : metal) + '_block' },
        base: {
          type: 'neoforge:difference', base: { tag: 'minecraft:' + tool + 's' },
          subtracted: exclusions[tool].map(name => ({ tag: 'minecraft:' + name })),
        },
        result: { id: prefix + name, count: 1 },
      }).id(id)
    }
  }
})

// The scribe selects a glyph explicitly, but these two pairs also shared
// identical materials and XP. Keep their XP and give each a distinct focus.
ServerEvents.recipes(event => {
  event.remove({ id: 'ars_nouveau:glyph_pantomime' })
  event.custom({
    type: 'ars_nouveau:glyph', exp: 27,
    inputs: [
      { tag: 'c:glass_blocks' }, { tag: 'c:glass_blocks' }, { tag: 'c:glass_blocks' },
      { tag: 'c:glass_blocks' }, { tag: 'c:glass_blocks' }, { tag: 'c:glass_blocks' },
      { tag: 'c:glass_blocks' }, { item: 'irons_spellbooks:arcane_essence' },
    ],
    output: { id: 'ars_nouveau:glyph_pantomime', count: 1 },
  }).id('ars_nouveau:glyph_pantomime')
  event.remove({ id: 'ars_nouveau:glyph_linger' })
  event.custom({
    type: 'ars_nouveau:glyph', exp: 160,
    inputs: [
      { item: 'ars_nouveau:manipulation_essence' }, { item: 'minecraft:dragon_breath' },
      { tag: 'c:storage_blocks/diamond' }, { tag: 'c:rods/blaze' }, { item: 'minecraft:clock' },
    ],
    output: { id: 'ars_nouveau:glyph_linger', count: 1 },
  }).id('ars_nouveau:glyph_linger')

  // Separate Jewelry (RPG Series) base rings from Aether's 4-ingot rings using a matching center nugget
  event.remove({ id: 'jewelry:iron_ring' })
  event.shaped('jewelry:iron_ring', [' I ', 'INI', ' I '], {
    I: '#c:ingots/iron',
    N: '#c:nuggets/iron',
  }).id('jewelry:iron_ring')
  event.remove({ id: 'jewelry:gold_ring' })
  event.shaped('jewelry:gold_ring', [' G ', 'GNG', ' G '], {
    G: '#c:ingots/gold',
    N: '#c:nuggets/gold',
  }).id('jewelry:gold_ring')
})
