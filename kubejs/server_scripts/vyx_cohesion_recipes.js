// Vyx-Craft Cohesion Recipes & Tags (NeoForge 1.21.1 · KubeJS 7)
// Connects loosely linked mods, gives all 35 Path Emblems real crafting uses,
// integrates Mutant Monsters, Immersive Armors, unlinked Create add-ons,
// cross-path two-way bridges, and mid/late Joint Projects.
// Recipes and item tags only; all IDs verified against live catalog and mod jars.

ServerEvents.tags('item', function (event) {
  // === Mutant Monsters tier and domain tags (matches vyx_tags.js and vyx_boss_registry.js) ===
  event.add('vyx:bruiser_t1', [
    'mutantmonsters:hulk_hammer',
    'mutantmonsters:creeper_shard',
  ])
  event.add('vyx:boss_t1', [
    'mutantmonsters:hulk_hammer',
    'mutantmonsters:creeper_shard',
    'mutantmonsters:mutant_skeleton_skull',
  ])
  event.add('vyx:dark_t1', [
    'mutantmonsters:mutant_skeleton_skull',
  ])
  event.add('vyx:bruiser_t2', [
    'mutantmonsters:endersoul_hand',
  ])
  event.add('vyx:boss_t2', [
    'mutantmonsters:endersoul_hand',
  ])

  // === Create Central Kitchen deployer & belt tags for non-Create kitchen tools and feasts ===
  // create_central_kitchen 2.6.2b ships no items/recipes; it operates through these Create tags.
  event.add('create:handheld_in_deployer_use', [
    'hexalia:ladle',
    'hexalia:athame',
    'goety:cauldron_ladle',
  ])
  event.add('create:upright_on_belt', [
    'hexalia:mandrake_stew',
    'hexalia:chillberry_pie',
    'vampiresdelight:blood_pie',
  ])
})

ServerEvents.recipes(function (event) {
  // =========================================================================
  // 1. PATH EMBLEMS: CHEAPER CREST RECIPES (24) & SHARED PARTY CRAFTING (6)
  // =========================================================================

  // 1a. Emblem-catalyzed Crest recipes (kept next to vyx_crest_recipes.js).
  // Holding the first two parent path Emblems (kept on craft) cuts the Crest cost to two
  // representative parent materials plus a Tier 2 Catalyst. The retired legacy crests
  // (lichregent, railmagnate, hearthwitch) have no crest def and are skipped by the guard below.
  var crestCatalystMaterials = {
    technomancer: ['ae2:interface', 'ars_nouveau:rotating_spell_turret'],
    spellwright: ['create:mechanical_arm', 'apotheosis:gem_fused_slate'],
    soulmachinist: ['powah:ender_gate_hardened', 'goety:cursed_ingot'],
    bloodengineer: ['immersiveengineering:fluid_pump', 'neovitae:rune_dislocation'],
    siegemaster: ['create:rotation_speed_controller', 'createbigcannons:proximity_fuze'],
    powertrooper: ['pneumaticcraft:armor_upgrade', 'silentgear:blaze_gold_ingot'],
    thaumicwarrior: ['thaumaturge:plate_thaumium', 'silentgear:crimson_steel_ingot'],
    warlock: ['irons_spellbooks:arcane_ingot', 'occultism:afrit_essence'],
    moonseer: ['astralsorcery:resonating_gem', 'werewolves:dark_pelt'],
    plaguewitch: ['hexerei:infused_fabric', 'goety:cursed_ingot'],
    arcanearcher: ['ars_nouveau:magebloom_fiber', 'simplybows:upgrades/enchanted_bow_string'],
    astralnavigator: ['astralsorcery:resonating_gem', 'immersive_aircraft:gyroscope'],
    bloodknight: ['vampirism:blood_infused_iron_ingot', 'silentgear:crimson_steel_ingot'],
    beastrider: ['werewolves:dark_pelt', 'iceandfire:fire_dragon_blood'],
    gravehunter: ['malum:hallowed_gold_ingot', 'cataclysm:black_steel_ingot'],
    voidpilgrim: ['occultism:spirit_attuned_gem', 'twilightforest:carminite'],
    dragonsmith: ['immersiveengineering:plate_steel', 'iceandfire:dragonsteel_fire_ingot'],
    rocketeer: ['mekanism:alloy_atomic', 'stellaris:heavy_metal_ingot'],
    skyraider: ['create_radar:sky_radar', 'immersive_aircraft:bomb_bay'],
    godslayer: ['cataclysm:ancient_metal_ingot', 'divinerpg:shadow_bar'],
    treasurehunter: ['relics:relic_experience_bottle', 'twilightforest:steeleaf_ingot'],
    // The normal recipes of these three need Tier 4 or space loot, so the Emblem route is their Tier 3 way in.
    aegisvanguard: ['ae2:engineering_processor', 'draconicevolution:draconium_core'],
    starforged: ['powah:crystal_blazing', 'iceandfire:dragonsteel_fire_ingot'],
    chronoartificer: ['powah:ender_core', 'apothic_enchanting:ender_library'],
  }

  var crestSlugs = Object.keys(crestCatalystMaterials)
  for (var ci = 0; ci < crestSlugs.length; ci++) {
    var slug = crestSlugs[ci]
    var crestDef = global.VYX_CRESTS ? global.VYX_CRESTS[slug] : null
    if (!crestDef || !crestDef.parents || crestDef.parents.length < 2) continue
    var emblemA = 'vyx:emblem_' + crestDef.parents[0]
    var emblemB = 'vyx:emblem_' + crestDef.parents[1]
    var mats = crestCatalystMaterials[slug]
    event.shapeless('vyx:crest_' + slug, [
      emblemA,
      emblemB,
      mats[0],
      mats[1],
      'vyx:tier_2_catalyst',
    ])
      .keepIngredient(emblemA)
      .keepIngredient(emblemB)
      .id('vyx:cohesion/crest_' + slug + '_emblem_manual_only')
  }

  // IDs end in _manual_only so Create's Mechanical Mixer skips them: it would use up the kept Emblems.

  // 1b. Shared-crafting recipes pooling two different main-path Emblems (both kept).
  // Every output costs real mid/late materials and cannot be recycled into more inputs.

  // Engineer + Archmage -> 2x Mekanism Elite Control Circuit
  event.shapeless('2x mekanism:elite_control_circuit', [
    'vyx:emblem_engineer',
    'vyx:emblem_archmage',
    'mekanism:advanced_control_circuit',
    'ars_nouveau:source_gem_block',
    'enderio:energetic_alloy_ingot',
    'minecraft:diamond',
  ])
    .keepIngredient('vyx:emblem_engineer')
    .keepIngredient('vyx:emblem_archmage')
    .id('vyx:cohesion/shared_engineer_archmage_elite_circuit_manual_only')

  // Engineer + Voyager -> 2x PneumaticCraft Finished PCB
  event.shapeless('2x pneumaticcraft:printed_circuit_board', [
    'vyx:emblem_engineer',
    'vyx:emblem_voyager',
    'pneumaticcraft:empty_pcb',
    '#c:ingots/desh',
    'enderio:conductive_alloy_ingot',
    'minecraft:redstone_block',
  ])
    .keepIngredient('vyx:emblem_engineer')
    .keepIngredient('vyx:emblem_voyager')
    .id('vyx:cohesion/shared_engineer_voyager_pcb_manual_only')

  // Engineer + Occultist -> 2x Powah Ender Core (preserves Twilight Forest Carminite gate)
  event.shapeless('2x powah:ender_core', [
    'vyx:emblem_engineer',
    'vyx:emblem_occultist',
    'powah:dielectric_casing',
    'twilightforest:carminite',
    'goety:ectoplasm',
    'minecraft:ender_eye',
  ])
    .keepIngredient('vyx:emblem_engineer')
    .keepIngredient('vyx:emblem_occultist')
    .id('vyx:cohesion/shared_engineer_occultist_ender_core_manual_only')

  // Archmage + Occultist -> 2x Iron's Spellbooks Legendary Ink
  event.shapeless('2x irons_spellbooks:legendary_ink', [
    'vyx:emblem_archmage',
    'vyx:emblem_occultist',
    'irons_spellbooks:epic_ink',
    'goety:cursed_ingot',
    'hexerei:moon_dust',
    'minecraft:amethyst_shard',
  ])
    .keepIngredient('vyx:emblem_archmage')
    .keepIngredient('vyx:emblem_occultist')
    .id('vyx:cohesion/shared_archmage_occultist_legendary_ink_manual_only')

  // Warrior + Voyager -> 2x Draconic Evolution Draconium Core
  event.shapeless('2x draconicevolution:draconium_core', [
    'vyx:emblem_warrior',
    'vyx:emblem_voyager',
    'draconicevolution:draconium_ingot',
    'iceandfire:dragonbone',
    'divinerpg:eden_gem',
    'minecraft:diamond',
  ])
    .keepIngredient('vyx:emblem_warrior')
    .keepIngredient('vyx:emblem_voyager')
    .id('vyx:cohesion/shared_warrior_voyager_draconium_core_manual_only')

  // Warrior + Occultist -> 2x Apotheosis Sigil of Socketing
  event.shapeless('2x apotheosis:sigil_of_socketing', [
    'vyx:emblem_warrior',
    'vyx:emblem_occultist',
    'apotheosis:gem_dust',
    'malum:soul_stained_steel_ingot',
    'silentgear:crimson_steel_ingot',
    'minecraft:diamond',
  ])
    .keepIngredient('vyx:emblem_warrior')
    .keepIngredient('vyx:emblem_occultist')
    .id('vyx:cohesion/shared_warrior_occultist_sigil_socketing_manual_only')

  // =========================================================================
  // 2. MUTANT MONSTERS CROSS-MOD RECIPES (4 additive recipes)
  // =========================================================================

  // Hulk Hammer replaces the 5x5 Mechanical Crafter setup for Create Crushing Wheels.
  event.shaped('2x create:crushing_wheel', [
    'PAP',
    'AHA',
    'PAP',
  ], {
    P: '#minecraft:planks',
    A: 'create:andesite_alloy',
    H: 'mutantmonsters:hulk_hammer',
  }).id('vyx:cohesion/mutant_hulk_crushing_wheels')

  // Creeper Shard substitutes for Energizing Orb power and cinder flour to batch Powah Blazing Crystals.
  event.shapeless('2x powah:crystal_blazing', [
    'mutantmonsters:creeper_shard',
    'minecraft:blaze_powder',
    'minecraft:blaze_powder',
    'powah:dielectric_paste',
  ]).id('vyx:cohesion/mutant_creeper_blazing_crystal')

  // Endersoul Hand bypasses the Enderman Soul Binder step for Ender IO Ender Crystals.
  event.shapeless('enderio:ender_crystal', [
    'mutantmonsters:endersoul_hand',
    'enderio:vibrant_crystal',
    'minecraft:ender_pearl',
  ]).id('vyx:cohesion/mutant_endersoul_ender_crystal')

  // Mutant Skeleton Skull & Rib upgrade Werewolves Pelts into Dark Pelts (Alpha Werewolf path).
  event.shapeless('2x werewolves:dark_pelt', [
    'mutantmonsters:mutant_skeleton_skull',
    'mutantmonsters:mutant_skeleton_rib',
    'werewolves:pelt',
    'werewolves:pelt',
  ]).id('vyx:cohesion/mutant_skeleton_dark_pelt')

  // =========================================================================
  // 3. IMMERSIVE ARMORS LINKS (6 sets linked; heavy & prismarine chestplates
  //    stay untouched as they are already linked in vyx_path_links_warrior.js)
  // =========================================================================

  // Steampunk -> Create (precision mechanism in chestplate, electron tube in helmet)
  event.replaceInput(
    { id: 'immersive_armors:steampunk_chestplate' },
    'minecraft:clock',
    'create:precision_mechanism'
  )
  event.replaceInput(
    { id: 'immersive_armors:steampunk_helmet' },
    'minecraft:redstone_torch',
    'create:electron_tube'
  )

  // Robe -> Hexerei (infused fabric replaces blaze powder in chestplate and helmet)
  event.replaceInput(
    { id: 'immersive_armors:robe_chestplate' },
    'minecraft:blaze_powder',
    'hexerei:infused_fabric'
  )
  event.replaceInput(
    { id: 'immersive_armors:robe_helmet' },
    'minecraft:blaze_powder',
    'hexerei:infused_fabric'
  )

  // Wither -> Goety (ectoplasm in boots + Goety-forged alternate chestplate recipe)
  event.replaceInput(
    { id: 'immersive_armors:wither_boots' },
    'minecraft:nether_brick',
    'goety:ectoplasm'
  )
  event.shaped('immersive_armors:wither_chestplate', [
    'E E',
    'CBC',
    'ECE',
  ], {
    E: 'goety:ectoplasm',
    C: 'goety:cursed_ingot',
    B: 'immersive_armors:bone_chestplate',
  }).id('vyx:cohesion/immersive_wither_chestplate_goety')

  // Divine -> DivineRPG (Realmite in helmet + Arlemite/Rupee alternate chestplate skipping Totem)
  event.replaceInput(
    { id: 'immersive_armors:divine_helmet' },
    'minecraft:emerald',
    'divinerpg:realmite_ingot'
  )
  event.shaped('immersive_armors:divine_chestplate', [
    'G G',
    'ARG',
    'GUG',
  ], {
    G: 'minecraft:gold_ingot',
    A: 'divinerpg:arlemite_ingot',
    U: 'divinerpg:rupee_ingot',
    R: 'immersive_armors:robe_chestplate',
  }).id('vyx:cohesion/immersive_divine_chestplate_divinerpg')

  // Prismarine -> Aquamirae (helmet uses Aquamirae Fin; chestplate already linked in Warrior links)
  event.replaceInput(
    { id: 'immersive_armors:prismarine_helmet' },
    'minecraft:prismarine_crystals',
    'aquamirae:fin'
  )

  // Warrior -> Werewolves (chestplate uses Werewolf Pelt instead of plain leather)
  event.replaceInput(
    { id: 'immersive_armors:warrior_chestplate' },
    'minecraft:leather',
    'werewolves:pelt'
  )

  // =========================================================================
  // 4. CREATE ADD-ONS LINKED TO NON-CREATE MODS (11 recipes across 5 add-ons)
  // =========================================================================

  // --- 4a. Create Stuff & Additions (create_sa) -> PneumaticCraft & Mekanism ---
  event.shaped('pneumaticcraft:drone', [
    'T T',
    'CPC',
    ' B ',
  ], {
    T: 'pneumaticcraft:turbine_rotor',
    C: 'pneumaticcraft:ingot_iron_compressed',
    P: 'pneumaticcraft:printed_circuit_board',
    B: 'create_sa:brass_drone_item',
  }).id('vyx:cohesion/create_sa_pneumatic_drone')

  event.shaped('2x mekanism:electrolytic_core', [
    'AOA',
    'OHO',
    'AOA',
  ], {
    A: 'mekanism:alloy_infused',
    O: '#c:ingots/osmium',
    H: 'create_sa:hydraulic_engine',
  }).id('vyx:cohesion/create_sa_mek_electrolytic_core')

  // --- 4b. Create: Dragons Plus (create_dragons_plus) -> Ender IO & Iron's Spellbooks ---
  event.custom({
    type: 'create_dragons_plus:ending',
    ingredients: [
      { item: 'enderio:dark_steel_ingot' },
    ],
    results: [
      { id: 'enderio:end_steel_ingot' },
    ],
  }).id('vyx:cohesion/dragons_plus_ending_end_steel')

  event.custom({
    type: 'create_dragons_plus:freezing',
    ingredients: [
      { item: 'minecraft:bone' },
    ],
    results: [
      { id: 'irons_spellbooks:frozen_bone' },
    ],
  }).id('vyx:cohesion/dragons_plus_freezing_frozen_bone')

  event.custom({
    type: 'create:filling',
    ingredients: [
      { item: 'irons_spellbooks:blank_rune' },
      { type: 'neoforge:single', fluid: 'create_dragons_plus:dragon_breath', amount: 250 },
    ],
    results: [
      { id: 'irons_spellbooks:ender_rune' },
    ],
  }).id('vyx:cohesion/dragons_plus_filling_ender_rune')

  // --- 4c. Create Central Kitchen (automated FD Cooking Pot bridge using Create food + Hexalia) ---
  event.custom({
    type: 'farmersdelight:cooking',
    cookingtime: 200,
    experience: 0.5,
    recipe_book_tab: 'meals',
    ingredients: [
      { item: 'create:dough' },
      { item: 'create:bar_of_chocolate' },
      { item: 'hexalia:chillberries' },
      { item: 'farmersdelight:milk_bottle' },
    ],
    result: { id: 'hexalia:chillberry_pie', count: 2 },
  }).id('vyx:cohesion/cck_fd_hexalia_chillberry_pie')

  // --- 4d. Create: Vampirism (create_vampirism) -> NeoVitae, EvilCraft & Hexalia ---
  event.custom({
    type: 'neovitae:hellfire_forge',
    drain: 32.0,
    minDrain: 32.0,
    inputs: [
      { item: 'create_vampirism:bloody_mass' },
      { item: 'neovitae:tabula_rasa' },
      { item: 'evilcraft:dark_gem_crushed' },
    ],
    output: { count: 2, id: 'neovitae:tabula_robur' },
  }).id('vyx:cohesion/create_vampirism_neovitae_tabula_robur')

  event.custom({
    type: 'evilcraft:blood_infuser',
    input_item: { item: 'create_vampirism:bloody_mass' },
    input_fluid: { id: 'evilcraft:blood', amount: 500 },
    output_item: { id: 'evilcraft:condensed_blood', count: 2 },
    duration: 200,
    xp: 1,
    tier: 1,
  }).id('vyx:cohesion/create_vampirism_evilcraft_condensed_blood')

  event.shapeless('hexalia:purity_idol', [
    'create_vampirism:holy_pearl',
    'hexalia:salt',
    'minecraft:gold_ingot',
    'minecraft:gold_ingot',
  ]).id('vyx:cohesion/create_vampirism_hexalia_purity_idol')

  // --- 4e. Create: Wizardry (create_wizardry) -> Ars Nouveau & Thaumaturge ---
  event.custom({
    type: 'create:filling',
    ingredients: [
      { item: 'minecraft:amethyst_shard' },
      { type: 'neoforge:single', fluid: 'create_wizardry:mana', amount: 500 },
    ],
    results: [
      { id: 'ars_nouveau:source_gem' },
    ],
  }).id('vyx:cohesion/create_wizardry_ars_source_gem')

  event.custom({
    type: 'thaumaturge:arcane_workbench_shaped',
    vis: 30,
    crystals: [
      { aspect: 'thaumaturge:ordo', amount: 8 },
      { aspect: 'thaumaturge:terra', amount: 8 },
    ],
    pattern: [
      'ASA',
      ' E ',
    ],
    key: {
      A: { item: 'create_wizardry:arcane_sheet' },
      S: { item: 'thaumaturge:salis_mundus' },
      E: { item: 'thaumaturge:essentia_crystal' },
    },
    result: { count: 2, id: 'thaumaturge:plate_thaumium' },
  }).id('vyx:cohesion/create_wizardry_thaumaturge_plate')

  // =========================================================================
  // 5. TWO-WAY CROSS-PATH LINKS (37 recipes covering Ender IO, PneumaticCraft,
  //    Hexalia, Hexerei, Werewolves, Vampirism, Astral Sorcery & Goety)
  // =========================================================================

  // --- 5a. Ender IO (Engineer) <-> Goety (Occultist) & HNN ---
  event.shaped('hostilenetworks:blank_data_model', [
    ' C ',
    'VES',
    ' C ',
  ], {
    C: 'enderio:conductive_alloy_ingot',
    V: 'enderio:soul_vial',
    E: 'goety:ectoplasm',
    S: 'minecraft:clay_ball',
  }).id('vyx:cohesion/eio_goety_hnn_blank_model')

  event.custom({
    type: 'enderio:alloy_smelting',
    energy: 4800,
    experience: 0.4,
    inputs: [
      { count: 1, item: 'enderio:soul_powder' },
      { count: 1, tag: 'c:ingots/iron' },
      { count: 1, item: 'minecraft:lapis_lazuli' },
    ],
    output: { count: 2, id: 'goety:cursed_ingot' },
  }).id('vyx:cohesion/eio_to_goety_cursed_ingot')

  event.custom({
    type: 'goety:brazier',
    soulCost: 800,
    ingredients: [
      { item: 'goety:ectoplasm' },
      { item: 'minecraft:ender_pearl' },
      { item: 'minecraft:iron_ingot' },
    ],
    result: { id: 'enderio:pulsating_alloy_ingot', count: 2 },
  }).id('vyx:cohesion/goety_to_eio_pulsating_alloy')

  // --- 5b. Ender IO (Engineer) <-> Astral Sorcery (Archmage / Voyager) ---
  event.custom({
    type: 'enderio:alloy_smelting',
    energy: 6400,
    experience: 0.5,
    inputs: [
      { count: 1, item: 'astralsorcery:stardust' },
      { count: 1, item: 'enderio:energetic_alloy_ingot' },
      { count: 1, item: 'minecraft:ender_pearl' },
    ],
    output: { count: 2, id: 'enderio:vibrant_alloy_ingot' },
  }).id('vyx:cohesion/astral_to_eio_vibrant_alloy')

  event.custom({
    type: 'astralsorcery:infusion',
    accept_chalice_input: true,
    consume_multiple_fluids: false,
    duration: 180,
    fluid_consumption_chance: 0.1,
    fluid_input: 'astralsorcery:liquid_starlight',
    item_input: { item: 'enderio:basic_capacitor' },
    output: { count: 1, id: 'enderio:double_layer_capacitor' },
  }).id('vyx:cohesion/astral_infuse_eio_double_capacitor')

  event.custom({
    type: 'enderio:sag_milling',
    energy: 2400,
    input: { item: 'astralsorcery:aquamarine_shale' },
    outputs: [
      { item: { count: 3, id: 'astralsorcery:aquamarine' } },
      { chance: 0.5, item: { count: 1, id: 'astralsorcery:stardust' } },
    ],
  }).id('vyx:cohesion/eio_sagmill_astral_aquamarine')

  // --- 5c. Ender IO (Engineer) <-> Vampirism (Occultist) ---
  event.custom({
    type: 'enderio:alloy_smelting',
    energy: 4800,
    experience: 0.4,
    inputs: [
      { count: 1, item: 'vampirism:soul_orb_vampire' },
      { count: 1, tag: 'c:ingots/gold' },
    ],
    output: { count: 2, id: 'enderio:soularium_ingot' },
  }).id('vyx:cohesion/vampirism_to_eio_soularium')

  event.custom({
    type: 'enderio:alloy_smelting',
    energy: 6400,
    experience: 0.5,
    inputs: [
      { count: 1, item: 'enderio:dark_steel_ingot' },
      { count: 1, item: 'vampirism:blood_infused_iron_ingot' },
      { count: 1, item: 'vampirism:human_heart' },
    ],
    output: { count: 2, id: 'vampirism:blood_infused_enhanced_iron_ingot' },
  }).id('vyx:cohesion/eio_to_vampirism_enhanced_blood_iron')

  // --- 5d. PneumaticCraft (Engineer) <-> Immersive Engineering & Create ---
  event.custom({
    type: 'immersiveengineering:alloy',
    input0: { item: 'pneumaticcraft:ingot_iron_compressed' },
    input1: { item: 'immersiveengineering:coal_coke' },
    result: { basePredicate: { item: 'oritech:steel_ingot' }, count: 1 },
  }).id('vyx:cohesion/pnc_ie_compressed_steel')

  event.custom({
    type: 'pneumaticcraft:pressure_chamber',
    pressure: 3.0,
    inputs: [
      { count: 2, item: 'immersiveengineering:ingot_aluminum' },
      { count: 1, item: 'pneumaticcraft:plastic' },
      { count: 1, item: 'minecraft:redstone' },
    ],
    results: [{ count: 2, id: 'immersiveengineering:component_electronic' }],
  }).id('vyx:cohesion/pnc_to_ie_electronic_component')

  event.custom({
    type: 'create:compacting',
    heat_requirement: 'heated',
    ingredients: [
      { item: 'pneumaticcraft:ingot_iron_compressed' },
      { item: 'pneumaticcraft:ingot_iron_compressed' },
      { item: 'create:powdered_obsidian' },
    ],
    results: [{ id: 'create:sturdy_sheet', count: 2 }],
  }).id('vyx:cohesion/pnc_create_sturdy_sheet')

  event.custom({
    type: 'pneumaticcraft:pressure_chamber',
    pressure: 3.5,
    inputs: [
      { count: 2, item: 'create:brass_sheet' },
      { count: 2, item: 'create:cogwheel' },
      { count: 1, item: 'pneumaticcraft:transistor' },
    ],
    results: [{ count: 2, id: 'create:precision_mechanism' }],
  }).id('vyx:cohesion/pnc_to_create_precision_mechanism')

  // --- 5e. PneumaticCraft (Engineer) <-> Silent Gear (Warrior) ---
  event.custom({
    type: 'pneumaticcraft:pressure_chamber',
    pressure: 3.5,
    inputs: [
      { count: 2, item: 'silentgear:crimson_iron_ingot' },
      { count: 1, item: 'minecraft:blaze_powder' },
      { count: 1, item: 'pneumaticcraft:ingot_iron_compressed' },
    ],
    results: [{ count: 2, id: 'silentgear:crimson_steel_ingot' }],
  }).id('vyx:cohesion/pnc_to_silentgear_crimson_steel')

  event.custom({
    type: 'pneumaticcraft:pressure_chamber',
    pressure: 3.0,
    inputs: [
      { count: 1, item: 'silentgear:blaze_gold_ingot' },
      { count: 1, item: 'pneumaticcraft:plastic' },
      { count: 2, item: 'minecraft:redstone' },
    ],
    results: [
      { count: 2, id: 'pneumaticcraft:transistor' },
      { count: 2, id: 'pneumaticcraft:capacitor' },
    ],
  }).id('vyx:cohesion/silentgear_to_pnc_electronics')

  // --- 5f. PneumaticCraft (Engineer) <-> Hexerei (Archmage) ---
  event.custom({
    type: 'pneumaticcraft:thermo_plant',
    inputs: {
      fluid: { amount: 1000, fluid: 'hexerei:tallow_fluid' },
      item: { tag: 'c:dusts/redstone' },
    },
    outputs: {
      fluid_output: { amount: 1000, id: 'pneumaticcraft:lubricant' },
    },
    temperature: { min: 373 },
  }).id('vyx:cohesion/hexerei_tallow_to_pnc_lubricant')

  event.custom({
    type: 'hexerei:mixingcauldron',
    fluid: { id: 'minecraft:water', amount: 500 },
    heatRequirement: 'heated',
    ingredients: [
      { item: 'pneumaticcraft:plastic' },
      { item: 'pneumaticcraft:plastic' },
      { item: 'hexerei:dried_sage' },
      { item: 'hexerei:dried_sage' },
      { item: 'hexerei:selenite_shard' },
      { item: 'hexerei:selenite_shard' },
      { item: 'minecraft:lapis_lazuli' },
      { item: 'minecraft:lapis_lazuli' },
    ],
    output: { id: 'pneumaticcraft:upgrade_matrix', count: 4 },
  }).id('vyx:cohesion/hexerei_to_pnc_upgrade_matrix')

  // --- 5g. Hexalia (Archmage) <-> Goety (Occultist) ---
  event.custom({
    type: 'goety:brazier',
    soulCost: 600,
    ingredients: [
      { item: 'hexalia:ghost_fern' },
      { item: 'hexalia:spirit_bloom' },
      { item: 'hexalia:salt' },
    ],
    result: { id: 'goety:ectoplasm', count: 3 },
  }).id('vyx:cohesion/hexalia_to_goety_ectoplasm')

  event.custom({
    type: 'goety:brewing',
    ingredient: { item: 'hexalia:spirit_bloom' },
    effect: 'hexalia:brambleguard',
    soulCost: 25,
    capacityExtra: 1,
    duration: 1800,
  }).id('vyx:cohesion/hexalia_goety_brew_brambleguard')

  event.custom({
    type: 'goety:brewing',
    ingredient: { item: 'hexalia:siren_kelp' },
    effect: 'hexalia:siphon',
    soulCost: 25,
    capacityExtra: 1,
    duration: 1800,
  }).id('vyx:cohesion/hexalia_goety_brew_siphon')

  event.custom({
    type: 'hexalia:natures_ritual',
    ritual_kind: 'celestial',
    center: { item: 'goety:cursed_ingot' },
    energy_cost: 6,
    offerings: [
      { item: 'astralsorcery:aquamarine' },
      { item: 'hexalia:dream_paste' },
      { item: 'hexalia:mutavis' },
      { item: 'hexalia:salt' },
    ],
    output: 'hexalia:celestial_crystal',
  }).id('vyx:cohesion/goety_to_hexalia_celestial_crystal')

  // --- 5h. Hexalia (Archmage) <-> Ars Nouveau (Archmage) ---
  event.custom({
    type: 'ars_nouveau:enchanting_apparatus', // uses up the pedestal items, unlike the Imbuement Chamber
    keepNbtOfReagent: false,
    reagent: { item: 'ars_nouveau:source_gem' },
    pedestalItems: [
      { item: 'hexalia:siren_kelp' },
      { item: 'hexalia:chillberries' },
      { item: 'hexalia:salt' },
    ],
    result: { count: 2, id: 'ars_nouveau:water_essence' },
    sourceCost: 1500,
  }).id('vyx:cohesion/hexalia_to_ars_water_essence')

  event.custom({
    type: 'hexalia:small_cauldron',
    duration: 3600,
    ingredients: [
      { item: 'ars_nouveau:magebloom' },
      { item: 'hexalia:mandrake' },
      { item: 'hexalia:tree_resin' },
      { item: 'minecraft:sugar' },
    ],
    result: { item: 'hexalia:brew_of_bloodlust' },
  }).id('vyx:cohesion/ars_to_hexalia_brew_bloodlust')

  // --- 5i. Hexalia (Archmage) <-> Werewolves (Occultist) ---
  event.custom({
    type: 'hexalia:natures_ritual',
    ritual_kind: 'nature',
    center: { item: 'werewolves:werewolf_tooth' },
    energy_cost: 4,
    offerings: [
      { item: 'hexalia:tree_resin' },
      { item: 'hexalia:salt' },
      { item: 'minecraft:redstone' },
      { item: 'minecraft:spider_eye' },
    ],
    output: 'hexalia:brew_of_spikeskin',
  }).id('vyx:cohesion/werewolves_to_hexalia_spikeskin')

  event.custom({
    type: 'hexalia:natures_ritual',
    ritual_kind: 'nature',
    center: { item: 'minecraft:oxeye_daisy' },
    energy_cost: 3,
    offerings: [
      { item: 'hexalia:salt' },
      { item: 'hexalia:spirit_powder' },
      { tag: 'c:nuggets/silver' },
      { item: 'minecraft:bone_meal' },
    ],
    output: 'werewolves:wolfsbane',
  }).id('vyx:cohesion/hexalia_to_werewolves_wolfsbane')

  // --- 5j. Hexerei (Archmage) <-> Vampirism (Occultist) ---
  event.custom({
    type: 'hexerei:mixingcauldron',
    fluid: { id: 'hexerei:blood_fluid', amount: 1000 },
    heatRequirement: 'heated',
    ingredients: [
      { item: 'hexerei:dried_sage' },
      { item: 'hexerei:dried_belladonna_flowers' },
      { item: 'vampirism:vampire_fang' },
      { item: 'vampirism:vampire_fang' },
      { item: 'minecraft:iron_ingot' },
      { item: 'minecraft:iron_ingot' },
      { item: 'minecraft:iron_ingot' },
      { item: 'minecraft:iron_ingot' },
    ],
    output: { id: 'vampirism:blood_infused_iron_ingot', count: 4 },
  }).id('vyx:cohesion/hexerei_to_vampirism_blood_iron')

  event.custom({
    type: 'vampirism:alchemical_cauldron',
    cookTime: 200,
    experience: 0.3,
    fluid: { item: 'vampirism:pure_blood_0' },
    ingredient: { item: 'hexerei:selenite_shard' },
    result: { count: 2, id: 'hexerei:moon_dust' },
  }).id('vyx:cohesion/vampirism_to_hexerei_moon_dust')

  // --- 5k. Hexerei (Archmage) <-> Werewolves (Occultist) ---
  event.custom({
    type: 'hexerei:mixingcauldron',
    fluid: { id: 'minecraft:water', amount: 500 },
    heatRequirement: 'heated',
    ingredients: [
      { item: 'werewolves:pelt' },
      { item: 'werewolves:pelt' },
      { tag: 'c:nuggets/silver' },
      { tag: 'c:nuggets/silver' },
      { item: 'hexerei:dried_mugwort_leaves' },
      { item: 'hexerei:dried_mugwort_leaves' },
      { item: 'minecraft:string' },
      { item: 'minecraft:string' },
    ],
    output: { id: 'hexerei:infused_fabric', count: 4 },
  }).id('vyx:cohesion/werewolves_to_hexerei_infused_fabric')

  event.custom({
    type: 'vampirism:shaped_crafting_weapontable',
    category: 'equipment',
    lava: 1,
    pattern: [
      ' S ',
      'AMA',
      ' A ',
    ],
    key: {
      S: { tag: 'c:ingots/silver' },
      M: { item: 'hexerei:moon_dust' },
      A: { item: 'minecraft:arrow' },
    },
    result: { count: 16, id: 'werewolves:crossbow_arrow_silver_bolt' },
  }).id('vyx:cohesion/hexerei_to_werewolves_silver_bolts')

  // --- 5l. Werewolves (Occultist) <-> Astral Sorcery (Archmage / Voyager) ---
  event.custom({
    type: 'astralsorcery:infusion',
    accept_chalice_input: true,
    consume_multiple_fluids: false,
    duration: 200,
    fluid_consumption_chance: 0.1,
    fluid_input: 'astralsorcery:liquid_starlight',
    item_input: { item: 'werewolves:dark_pelt' },
    output: { count: 1, id: 'werewolves:white_pelt' },
  }).id('vyx:cohesion/astral_to_werewolves_white_pelt')

  event.shapeless('4x astralsorcery:nocturnal_powder', [
    'astralsorcery:stardust',
    'werewolves:werewolf_tooth',
    'minecraft:gunpowder',
  ]).id('vyx:cohesion/werewolves_to_astral_nocturnal_powder')

  // --- 5m. Vampirism (Occultist) <-> Silent Gear (Warrior) ---
  event.custom({
    type: 'vampirism:shaped_crafting_weapontable',
    category: 'misc',
    lava: 1,
    pattern: [
      ' B ',
      'CFC',
      ' B ',
    ],
    key: {
      B: { item: 'vampirism:blood_infused_iron_ingot' },
      C: { item: 'silentgear:crimson_iron_ingot' },
      F: { item: 'vampirism:vampire_fang' },
    },
    result: { count: 2, id: 'silentgear:crimson_steel_ingot' },
  }).id('vyx:cohesion/vampirism_to_silentgear_crimson_steel')

  event.custom({
    type: 'vampirism:alchemical_cauldron',
    cookTime: 200,
    experience: 0.3,
    fluid: { item: 'vampirism:holy_water_bottle_normal' },
    ingredient: { item: 'silentgear:blaze_gold_ingot' },
    result: { count: 1, id: 'vampirism:holy_water_bottle_enhanced' },
  }).id('vyx:cohesion/silentgear_to_vampirism_enhanced_holy_water')

  // --- 5n. Astral Sorcery (Archmage / Voyager) <-> AE2 (Engineer) & Silent Gear (Warrior) ---
  event.custom({
    type: 'ae2:inscriber',
    mode: 'press',
    ingredients: {
      top: { item: 'astralsorcery:stardust' },
      middle: { item: 'ae2:certus_quartz_crystal' },
      bottom: { item: 'ae2:printed_silicon' },
    },
    result: { count: 2, id: 'ae2:calculation_processor' },
  }).id('vyx:cohesion/astral_stardust_ae2_calc_processor')

  event.custom({
    type: 'astralsorcery:infusion',
    accept_chalice_input: true,
    consume_multiple_fluids: false,
    duration: 200,
    fluid_consumption_chance: 0.1,
    fluid_input: 'astralsorcery:liquid_starlight',
    item_input: { item: 'silentgear:azure_silver_ingot' },
    output: { count: 1, id: 'silentgear:azure_electrum_ingot' },
  }).id('vyx:cohesion/astral_to_silentgear_azure_electrum')

  event.custom({
    type: 'astralsorcery:lightwell',
    catalyst_color: -10053121,
    generated_fluid: 'astralsorcery:liquid_starlight',
    input: { item: 'silentgear:azure_silver_ingot' },
    production_multiplier: 0.6,
    shatter_multiplier: 0.1,
  }).id('vyx:cohesion/silentgear_to_astral_lightwell')

  // --- 5o. Goety (Occultist) <-> Apotheosis (Warrior / Archmage) ---
  event.custom({
    type: 'goety:brazier',
    soulCost: 1200,
    ingredients: [
      { item: 'goety:cursed_ingot' },
      { item: 'apotheosis:gem_dust' },
      { item: 'apotheosis:gem_dust' },
      { item: 'minecraft:amethyst_shard' },
    ],
    result: { id: 'apotheosis:sigil_of_socketing', count: 2 },
  }).id('vyx:cohesion/goety_to_apotheosis_sigil_socketing')

  event.custom({
    type: 'goety:brazier',
    soulCost: 800,
    ingredients: [
      { item: 'apotheosis:gem_fused_slate' },
      { item: 'goety:empty_focus' },
      { item: 'minecraft:lapis_lazuli' },
    ],
    result: { id: 'goety:mystic_core', count: 2 },
  }).id('vyx:cohesion/apotheosis_to_goety_mystic_core')

  // =========================================================================
  // 6. MID / LATE GAME JOINT PROJECTS (6 recipes, vyx_joint_projects.js style)
  //    Each combines outputs from two different main paths.
  // =========================================================================

  // Pressurized spellframe (Engineer + Archmage). Astral Processors are Tier 4, so it needs the End's Nebulite.
  event.shapeless('2x appliedas:astral_processor', [
    'pneumaticcraft:printed_circuit_board',
    'astralsorcery:resonating_gem',
    'enderscape:nebulite',
    'ae2:printed_silicon',
  ]).id('vyx:cohesion/joint_pressurized_spellframe')

  // Sanguine artillery foundry (Engineer + Occultist)
  event.shapeless('4x createbigcannons:nethersteel_ingot', [
    'immersiveengineering:component_steel',
    'goety:cursed_ingot',
    'minecraft:netherite_scrap',
    'immersiveengineering:coal_coke',
  ]).id('vyx:cohesion/joint_sanguine_artillery')

  // Starlight reactor core (Engineer + Voyager; preserves Eternal Starlight gate)
  event.shapeless('3x powah:crystal_niotic', [
    'mekanism:alloy_atomic',
    'eternal_starlight:aethersent_ingot',
    '#c:ingots/desh',
    'powah:crystal_blazing',
  ]).id('vyx:cohesion/joint_starlight_reactor')

  // Coven war forge (Archmage + Warrior)
  event.shapeless('3x apotheosis:sigil_of_enhancement', [
    'hexerei:moon_dust',
    'hexalia:mutavis',
    'silentgear:crimson_steel_ingot',
    'iceandfire:dragonbone',
  ]).id('vyx:cohesion/joint_coven_war_forge')

  // Shadowsteel foundry (Occultist + Warrior)
  event.shapeless('3x goety:dark_ingot', [
    'goety:cursed_ingot',
    'werewolves:dark_pelt',
    'cataclysm:black_steel_ingot',
    'minecraft:sculk',
  ]).id('vyx:cohesion/joint_shadowsteel_foundry')

  // Tombstone ships every magic scroll with a recipe except this one, and no loot table has it either.
  event.shapeless('tombstone:scroll_of_projectile_reflection', ['tombstone:strange_scroll', 'minecraft:shield'])
    .id('vyx:cohesion/scroll_of_projectile_reflection')

  // Apex paths need these exact relics, and Relics only puts them in random chests (Rider Flute: villages and caves,
  // Hunting Belt: villages, Ring of the Seven Deadly Sins: Nether). These recipes end the search for unlucky players at a fair price.
  event.shapeless('relics:rider_flute', [
    'minecraft:goat_horn',
    'minecraft:saddle',
    'minecraft:gold_block',
    'naturalist:antler',
    '2x relics:relic_experience_bottle',
  ]).id('vyx:cohesion/relic_rider_flute')
  event.shapeless('relics:hunting_belt', [
    'minecraft:leather',
    'minecraft:lead',
    'minecraft:gold_ingot',
    'naturalist:antler',
    '2x relics:relic_experience_bottle',
  ]).id('vyx:cohesion/relic_hunting_belt')
  // The mod adds this knife without any recipe. Same shape as its Zanite Knife.
  event.shaped('aethersdelight:arkenium_knife', [' A', 'S '], {
    A: 'aethersdelight:arkenium_ingot',
    S: 'aether:skyroot_stick',
  }).id('vyx:cohesion/arkenium_knife')
  event.shapeless('relics:ring_of_the_seven_deadly_sins', [
    'minecraft:netherite_ingot',
    'minecraft:nether_star',
    '#vyx:tier_4_catalyst',
    '4x relics:relic_experience_bottle',
  ]).id('vyx:cohesion/relic_seven_deadly_sins')

  // Dimensional simulation array (Voyager + Engineer + Occultist; preserves Undergarden gate)
  event.shapeless('6x hostilenetworks:prediction_matrix', [
    'undergarden:cloggrum_ingot',
    'enderio:pulsating_crystal',
    'pneumaticcraft:plastic',
    'goety:ectoplasm',
  ]).id('vyx:cohesion/joint_dimensional_simulation')
})
