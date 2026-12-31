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

// Duplication loops (confirmed in live recipes). One step of each loop is removed or rebalanced.
ServerEvents.recipes(event => {
  // Ladder (7 sticks -> 3) crushed to 8 wood chips, then chips pressed back to sticks at 1 chip per stick.
  event.remove({ id: 'createdieselgenerators:crushing/wood_chip_ladders' })

  // Horse armour: occultism ritual uses 4 ingots/diamonds, silentgear salvaging returned 6.
  for (let pair of [
    ['golden_horse_armor', 'minecraft:gold_ingot'],
    ['iron_horse_armor', 'minecraft:iron_ingot'],
    ['diamond_horse_armor', 'minecraft:diamond'],
  ]) {
    let salvageId = 'silentgear:salvaging/' + pair[0]
    event.remove({ id: salvageId })
    event.custom({
      type: 'silentgear:salvaging',
      ingredient: { item: 'minecraft:' + pair[0] },
      results: [{ id: pair[1], count: 4 }, { id: 'minecraft:leather', count: 1 }],
    }).id(salvageId)
  }

  // Obsidian: grinder/pulverizer/IE crusher turned 1 obsidian into 4 powdered obsidian,
  // and crystallize turns 1 powder back into 1 obsidian. Create crushing also returned the
  // obsidian itself at 75% next to the powder. All of them now give 1 powder and nothing back.
  for (let obs of [
    { id: 'oritech:grinder/compat/enderio/dust/obsidian', type: 'oritech:grinder', time: 170 },
    { id: 'oritech:pulverizer/compat/enderio/dust/obsidian', type: 'oritech:pulverizer', time: 140 },
  ]) {
    event.remove({ id: obs.id })
    event.custom({
      type: obs.type, time: obs.time,
      ingredients: [{ tag: 'c:obsidians' }],
      results: [{ id: 'create:powdered_obsidian', count: 1 }],
    }).id(obs.id)
  }
  event.remove({ id: 'engineeredcompatibility:crusher/create/obsidian' })
  event.remove({ id: 'create:crushing/obsidian' })
  event.custom({
    type: 'create:crushing',
    ingredients: [{ item: 'minecraft:obsidian' }],
    results: [{ id: 'create:powdered_obsidian', count: 1 }],
    processing_time: 500,
  }).id('create:crushing/obsidian')
  event.remove({ id: 'create_ultimate_factory:crushing_cryingobsidian' })
  event.custom({
    type: 'create:crushing',
    ingredients: [{ item: 'minecraft:crying_obsidian' }],
    results: [
      { id: 'create:powdered_obsidian', count: 1 },
      { id: 'minecraft:amethyst_shard', count: 1, chance: 0.375 },
    ],
    processing_time: 500,
  }).id('create_ultimate_factory:crushing_cryingobsidian')

  // Diffusion turns a storage block (9 gems/dust) into an ore in stone. Crushing that ore
  // gave 10 to 15 lapis or 12 redstone, so block -> ore -> block gained every cycle.
  for (let diffId of [
    'l2complements:diffusion/diffusion/lapis_ore',
    'l2complements:diffusion/diffusion/deepslate_lapis_ore',
    'l2complements:diffusion/diffusion/redstone_ore',
    'l2complements:diffusion/diffusion/deepslate_redstone_ore',
  ]) event.remove({ id: diffId })
})

// Confusing identical grids with unrelated results. Polymorph would hide one result
// behind a choice, so these get distinct grids instead. Same-theme duplicates
// (silver/copper armour sets, hazard stripes swap) are left to Polymorph on purpose.
ServerEvents.recipes(event => {
  // Plus grid of 5 iron ingots made both a cannonball and 8 shurikens. The cannonball now has a powder core.
  event.remove({ id: 'block_factorys_bosses:cannonball' })
  event.shaped('block_factorys_bosses:cannonball', [' I ', 'IGI', ' I '], {
    I: '#c:ingots/iron',
    G: 'minecraft:gunpowder',
  }).id('block_factorys_bosses:cannonball')

  // Full grid of iron plates made both 1 radar plate block and 64 ad_astra iron platings.
  event.remove({ id: 'create_radar:cutting/radar_plate' })
  event.shaped('create_radar:radar_plate_block', ['PPP', 'PIP', 'PPP'], {
    P: '#c:plates/iron',
    I: '#c:ingots/iron',
  }).id('create_radar:cutting/radar_plate')

  // Barrel between 2 iron plates made both an oil barrel and an item silo.
  // The item silo conversion from an item vault stays.
  event.remove({ id: 'create_connected:crafting/kinetics/item_silo' })

  // Two end stone bricks made both pillars, 1 from cataclysm and 2 from goety.
  event.remove({ id: 'goety:end/end_stone_pillar' })
  event.shaped('2x goety:end_stone_pillar', ['#', '#', '#'], {
    '#': 'minecraft:end_stone_bricks',
  }).id('goety:end/end_stone_pillar')
})

// Recipes that fail to parse at boot. Where the result and ingredients exist in the
// live pack, the recipe is restored below with the correct format. The removals here
// are for ids whose items do not exist at all, so nothing playable is lost.
ServerEvents.recipes(event => {
  for (let brokenId of [
    // cataclysm_spellbooks mechanical items (gauntlet_of_*, mechanical_scrap, murasama_blade...) are not registered.
    'cataclysm_spellbooks:the_subjugator_upgrade', 'cataclysm_spellbooks:the_ordeal_upgrade',
    'cataclysm_spellbooks:the_nightstalker_upgrade', 'cataclysm_spellbooks:the_combuster_upgrade',
    'cataclysm_spellbooks:the_berserker_upgrade', 'cataclysm_spellbooks:murasama',
    'cataclysm_spellbooks:mechanical_brace', 'cataclysm_spellbooks:excel_upgrade_mana',
    'cataclysm_spellbooks:excel_upgrade_resistence', 'cataclysm_spellbooks:excel_upgrade_cooldown',
    'cataclysm_spellbooks:engineers_power_glove',
    // mysticalagriculture essence items are not registered (no items in that namespace at all).
    'mysticalagriculture:arlemite_ingots_from_essence', 'mysticalagriculture:eden_fragments_from_essence',
    'mysticalagriculture:oxdrite_ingots_from_essence', 'mysticalagriculture:wildwood_fragments_from_essence',
    'mysticalagriculture:realmite_ingots_from_essence', 'mysticalagriculture:apalachia_fragments_from_essence',
    'mysticalagriculture:anthracite_from_essence', 'mysticalagriculture:torridite_ingots_from_essence',
    'mysticalagriculture:skythern_fragments_from_essence', 'mysticalagriculture:rupee_ingots_from_essence',
    'mysticalagriculture:bloodgems_from_essence', 'mysticalagriculture:mortum_fragments_from_essence',
    // ad_astra_recycling tiers 5-11 pour into ad_extendra ingots, which are not registered.
    'ad_astra_recycling:recyclingtier_5', 'ad_astra_recycling:recyclingtier_6',
    'ad_astra_recycling:recyclingtier_7', 'ad_astra_recycling:recyclingtier_8',
    'ad_astra_recycling:recyclingtier_9', 'ad_astra_recycling:recyclingtier_10',
    'ad_astra_recycling:recyclingtier_11',
    // moremekasuitmodules recipes reference tacz:attachment, which is not registered.
    'moremekasuitmodules:module_quick_aiming_unit', 'moremekasuitmodules:module_quick_sprintshoot_unit',
    'moremekasuitmodules:module_recoil_offset_unit', 'moremekasuitmodules:module_quick_reloading_unit',
    'moremekasuitmodules:thirst/crafting/module_automatic_drinking_unit',
    // engineeredcompatibility cloche recipes for hexalia plants that are not registered.
    'engineeredcompatibility:cloche/hexalia/duckweed', 'engineeredcompatibility:cloche/hexalia/hexed_bullrush',
    'engineeredcompatibility:cloche/hexalia/henbane',
    // create_vampirism blood_feeder item is not registered.
    'create_vampirism:vampire/blood_feeder',
  ]) event.remove({ id: brokenId })
})

// Restored recipes. Formats copied from working entries in the live pack.
ServerEvents.recipes(event => {
  // farmers_spell Create filling used an unknown fluid ingredient type. Working
  // filling recipes use neoforge:single with a fluid id and amount.
  for (let drink of ['catacombs_wine', 'amethyst_tequila', 'original_nectar', 'ice_venom_wine']) {
    let fillId = 'farmers_spell:create_compat/create_fill_' + drink
    event.remove({ id: fillId })
    event.custom({
      type: 'create:filling',
      ingredients: [
        { item: 'minecraft:glass_bottle' },
        { type: 'neoforge:single', fluid: 'farmers_spell:' + drink, amount: 250 },
      ],
      results: [{ id: 'farmers_spell:' + drink, count: 1 }],
    }).id(fillId)
  }

  // malum spirit repair compat recipes have no validItems key (and un-namespaced spirit
  // types for undergarden), so they never loaded. Restored with explicit item lists.
  function spiritRepair(repairId, repairMaterial, spirits, validItems, pct) {
    event.remove({ id: repairId })
    event.custom({
      type: 'malum:spirit_repair',
      durabilityPercentage: pct,
      repairMaterial: repairMaterial,
      spirits: spirits,
      validItems: validItems,
    }).id(repairId)
  }
  spiritRepair('malum:malum/spirit_repair/occultism/white_chalk',
    { item: 'occultism:burnt_otherstone', count: 1 },
    [{ type: 'malum:arcane', count: 8 }], ['occultism:chalk_white'], 1)
  spiritRepair('malum:malum/spirit_repair/occultism/red_chalk',
    { item: 'occultism:afrit_essence', count: 1 },
    [{ type: 'malum:arcane', count: 8 }], ['occultism:chalk_red'], 1)
  spiritRepair('malum:malum/spirit_repair/occultism/purple_chalk',
    { tag: 'c:dusts/obsidian', count: 2 },
    [{ type: 'malum:arcane', count: 8 }], ['occultism:chalk_purple'], 1)
  spiritRepair('malum:malum/spirit_repair/occultism/gold_chalk',
    { tag: 'c:dusts/gold', count: 1 },
    [{ type: 'malum:arcane', count: 8 }], ['occultism:chalk_gold'], 1)
  spiritRepair('malum:malum/spirit_repair/hexerei/broom',
    { item: 'hexerei:mandrake_root', count: 4 },
    [{ type: 'malum:arcane', count: 16 }, { type: 'malum:aerial', count: 16 }, { type: 'malum:eldritch', count: 16 }],
    ['hexerei:broom_brush', 'hexerei:herb_enhanced_broom_brush', 'hexerei:wet_broom_brush', 'hexerei:wet_herb_enhanced_broom_brush'], 1.0)
  spiritRepair('malum:malum/spirit_repair/hexerei/witch_armor',
    { item: 'hexerei:infused_fabric', count: 4 },
    [{ type: 'malum:arcane', count: 8 }, { type: 'malum:wicked', count: 8 }, { type: 'malum:eldritch', count: 8 }],
    ['hexerei:witch_boots', 'hexerei:witch_chestplate', 'hexerei:witch_helmet'], 0.5)
  function undergardenGear(prefix, tools) {
    return tools.map(suffix => 'undergarden:' + prefix + '_' + suffix)
  }
  let underTools = ['axe', 'boots', 'chestplate', 'helmet', 'hoe', 'leggings', 'pickaxe', 'shovel', 'sword']
  spiritRepair('malum:malum/spirit_repair/undergarden/utherium',
    { item: 'undergarden:utherium_crystal', count: 2 },
    [{ type: 'malum:arcane', count: 12 }, { type: 'malum:infernal', count: 12 }],
    undergardenGear('utherium', underTools), 0.5)
  spiritRepair('malum:malum/spirit_repair/undergarden/cloggrum',
    { item: 'undergarden:cloggrum_ingot', count: 2 },
    [{ type: 'malum:earthen', count: 12 }],
    undergardenGear('cloggrum', underTools.concat(['battleaxe'])), 0.5)
  spiritRepair('malum:malum/spirit_repair/undergarden/froststeel',
    { item: 'undergarden:froststeel_ingot', count: 2 },
    [{ type: 'malum:aqueous', count: 8 }, { type: 'malum:arcane', count: 4 }],
    undergardenGear('froststeel', underTools), 0.5)
  spiritRepair('malum:malum/spirit_repair/undergarden/forgotten',
    { item: 'undergarden:forgotten_ingot', count: 1 },
    [{ type: 'malum:earthen', count: 20 }, { type: 'malum:arcane', count: 12 }, { type: 'malum:eldritch', count: 2 }],
    undergardenGear('forgotten', ['axe', 'battleaxe', 'hoe', 'pickaxe', 'shovel', 'sword']), 0.75)
  spiritRepair('malum:malum/spirit_repair/undergarden/slingshot',
    { item: 'undergarden:twistytwig', count: 1 },
    [{ type: 'malum:earthen', count: 2 }], ['undergarden:slingshot'], 0.5)

  // malum grim talc milling used the old item/count result format. Live format uses id.
  event.remove({ id: 'malum:create/milling/grim_talc' })
  event.custom({
    type: 'create:milling',
    ingredients: [{ item: 'malum:grim_talc' }],
    results: [
      { id: 'minecraft:bone_meal', count: 6 },
      { id: 'minecraft:yellow_dye', count: 1, chance: 0.25 },
      { id: 'minecraft:bone_meal', count: 4, chance: 0.25 },
    ],
    processing_time: 100,
  }).id('malum:create/milling/grim_talc')

  // undergardendelight gloomgourd pattern referenced symbol G but the key defined 1.
  event.remove({ id: 'undergardendelight:gloomgourd_from_slices' })
  event.shaped('undergarden:gloomgourd', ['GG', 'GG'], {
    G: 'undergardendelight:gloomgourd_slice',
  }).id('undergardendelight:gloomgourd_from_slices')

  // farmersdelight silentgear netherwood cutting used string tool actions that do not parse.
  event.remove({ id: 'farmersdelight:integration/silentgear/cutting/netherwood' })
  event.custom({
    type: 'farmersdelight:cutting',
    ingredients: [{ item: 'silentgear:netherwood_log' }],
    tool: [
      { action: 'axe_strip', type: 'farmersdelight:item_ability' },
      { tag: 'minecraft:axes' },
    ],
    result: [
      { item: { id: 'silentgear:stripped_netherwood_log', count: 1 } },
      { item: { id: 'farmersdelight:tree_bark', count: 1 } },
    ],
    sound: { sound_id: 'minecraft:item.axe.strip' },
  }).id('farmersdelight:integration/silentgear/cutting/netherwood')
})
