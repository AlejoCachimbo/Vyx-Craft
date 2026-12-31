// Vyx-Craft Expansion Integrations: 12 Path Keystones, Late-Game Keystone Upgrades,
// and cross-mod recipes joining the newly added mods to the pack.
// All item, fluid, tag, and recipe type IDs verified against the installed NeoForge 1.21.1 jars.

ServerEvents.recipes(event => {
  // =========================================================================
  // 1. THE 12 KEYSTONES (Tier 3-4, each uses mid/late items from every joined mod,
  //    crafted in a machine or ritual of one of those mods)
  // =========================================================================

  // 1. Starbound Alloy: Astral Sorcery + Stellaris + Ad Astra (Astral Resonating Altar)
  event.custom({
    type: 'astralsorcery:altar_crafting',
    base_focus_shatter_chance: 0.0,
    duration: 200,
    effects: [
      'astralsorcery:default_altar_sparkle',
      'astralsorcery:default_central_beam',
      'astralsorcery:default_lumen_input',
      'astralsorcery:default_relay_input',
    ],
    grid: {
      key: {
        S: { type: 'item', ingredient: { item: 'astralsorcery:starmetal_ingot' } },
        R: { type: 'item', ingredient: { item: 'astralsorcery:resonating_gem' } },
        H: { type: 'item', ingredient: { item: 'stellaris:heavy_metal_ingot' } },
        E: { type: 'item', ingredient: { item: 'ad_astra:etrionic_capacitor' } },
        C: { type: 'item', ingredient: { tag: 'vyx:tier_3_catalyst' } },
      },
      pattern: [
        'RHR',
        'SCS',
        'RER',
      ],
      relay_pattern: [
        '     ',
        ' H E ',
        '     ',
        ' S S ',
        '     ',
      ],
    },
    may_chain: false,
    only_night: true,
    output_modifiers: [],
    outputs: [{ count: 1, id: 'vyx:keystone_starbound' }],
    required_additional_inputs: [],
    required_fluid: [{ amount: 1000, id: 'astralsorcery:liquid_starlight' }],
    required_lumen: [],
    required_starlight: [],
    required_type: 'resonance',
  }).id('vyx:keystone_starbound')

  // 2. Celestial Circuit: Astral Sorcery + Applied Energistics 2 (AE2 Inscriber)
  // The catalyst slot keeps this gate at the same tier as the other keystones; a fluix pearl made it far cheaper than the Quantum Ring it locks.
  event.custom({
    type: 'ae2:inscriber',
    mode: 'press',
    ingredients: {
      top: { item: 'astralsorcery:resonating_gem' },
      middle: { tag: 'vyx:tier_3_catalyst' },
      bottom: { item: 'astralsorcery:starmetal_ingot' },
    },
    result: { count: 1, id: 'vyx:keystone_celestial' },
  }).id('vyx:keystone_celestial')

  // 3. Sanguine Silver: Vampirism + Werewolves + NeoVitae (NeoVitae Hellfire Forge)
  event.custom({
    type: 'neovitae:hellfire_forge',
    drain: 256.0,
    minDrain: 256.0,
    inputs: [
      { item: 'vampirism:blood_infused_enhanced_iron_ingot' },
      { item: 'werewolves:dark_pelt' },
      { item: 'neovitae:tabula_animata' },
      { item: 'vampirism:human_heart' },
    ],
    output: { count: 1, id: 'vyx:keystone_sanguine' },
  }).id('vyx:keystone_sanguine')

  // 4. Necrotic Core: Goety + Corail Tombstone + Malum (Malum Spirit Infusion)
  event.custom({
    type: 'malum:spirit_infusion',
    input: { count: 1, item: 'goety:dark_ingot' },
    extraInputs: [
      { count: 1, item: 'tombstone:impregnated_diamond' },
      { count: 1, item: 'tombstone:essence_of_undeath' },
      { count: 2, item: 'malum:soul_stained_steel_ingot' },
    ],
    spirits: [
      { type: 'malum:wicked', count: 16 },
      { type: 'malum:eldritch', count: 8 },
    ],
    result: { count: 1, id: 'vyx:keystone_necrotic' },
  }).id('vyx:keystone_necrotic')

  // 5. Coven's Concord: Hexerei + Hexalia + Farmer's Delight (Hexerei Mixing Cauldron)
  event.custom({
    type: 'hexerei:mixingcauldron',
    fluid: { id: 'minecraft:water', amount: 1000 },
    heatRequirement: 'heated',
    ingredients: [
      { item: 'hexerei:moon_dust' },
      { item: 'hexerei:infused_fabric' },
      { item: 'hexerei:dried_sage_bundle' },
      { item: 'hexalia:mutavis' },
      { item: 'hexalia:dream_paste' },
      { item: 'hexalia:tree_resin' },
      { item: 'farmersdelight:honey_glazed_ham_block' },
      { item: 'farmersdelight:roast_chicken_block' },
    ],
    output: { id: 'vyx:keystone_coven', count: 1 },
  }).id('vyx:keystone_coven')

  // 6. Thaumic Pact: Thaumaturge + Occultism (Thaumaturge Arcane Workbench)
  event.custom({
    type: 'thaumaturge:arcane_workbench_shaped',
    vis: 100,
    crystals: [
      { aspect: 'thaumaturge:ordo', amount: 25 },
      { aspect: 'thaumaturge:perditio', amount: 25 },
      { aspect: 'thaumaturge:ignis', amount: 25 },
      { aspect: 'thaumaturge:aer', amount: 25 },
    ],
    pattern: [
      'TSI',
      'ACA',
      'IST',
    ],
    key: {
      T: { item: 'thaumaturge:ingot_thaumium' },
      S: { item: 'thaumaturge:salis_mundus' },
      I: { item: 'occultism:iesnium_ingot' },
      A: { item: 'occultism:afrit_essence' },
      C: { item: 'occultism:spirit_attuned_crystal' },
    },
    result: { count: 1, id: 'vyx:keystone_thaumic' },
  }).id('vyx:keystone_thaumic')

  // 7. Skyforged Engine: Create Aeronautics + Immersive Engineering (IE Arc Furnace)
  event.custom({
    type: 'immersiveengineering:arc_furnace',
    input: { item: 'aeronautics:levitite' },
    additives: [
      { item: 'simulated:gyroscopic_mechanism' },
      { item: 'immersiveengineering:component_electronic_adv' },
      { tag: 'c:plates/aluminum' },
      { item: 'create:precision_mechanism' },
    ],
    energy: 102400,
    time: 200,
    results: [{ basePredicate: { item: 'vyx:keystone_skyforged' }, count: 1 }],
  }).id('vyx:keystone_skyforged')

  // 8. Pressure Lattice: PneumaticCraft + Mekanism + Ender IO (PneumaticCraft Pressure Chamber)
  event.custom({
    type: 'pneumaticcraft:pressure_chamber',
    pressure: 4.5,
    inputs: [
      { count: 1, item: 'pneumaticcraft:printed_circuit_board' },
      { count: 2, item: 'pneumaticcraft:advanced_pressure_tube' },
      { count: 1, item: 'mekanism:elite_control_circuit' },
      { count: 1, item: 'mekanism:alloy_atomic' },
      { count: 2, item: 'enderio:vibrant_alloy_ingot' },
      { count: 1, item: 'enderio:double_layer_capacitor' },
    ],
    results: [{ count: 1, id: 'vyx:keystone_pressure' }],
  }).id('vyx:keystone_pressure')

  // 9. Ballistic Core: Create Big Cannons + Immersive Engineering (Create Mechanical Crafting)
  event.custom({
    type: 'create:mechanical_crafting',
    accept_mirrored: false,
    pattern: [
      ' SNS ',
      'NCMCN',
      'SBPBS',
      'NCMCN',
      ' SNS ',
    ],
    key: {
      S: { tag: 'c:plates/steel' },
      N: { item: 'createbigcannons:nethersteel_ingot' },
      C: { item: 'immersiveengineering:component_steel' },
      M: { item: 'immersiveengineering:coil_mv' },
      B: { item: 'createbigcannons:big_cartridge_sheet' },
      P: { item: 'create:precision_mechanism' },
    },
    result: { id: 'vyx:keystone_ballistic', count: 1 },
  }).id('vyx:keystone_ballistic')

  // 10. Divine Relic: DivineRPG + Draconic Evolution (Draconic Fusion Crafting)
  event.custom({
    type: 'draconicevolution:fusion_crafting',
    catalyst: { item: 'draconicevolution:draconium_core' },
    ingredients: [
      { consume: true, ingredient: { item: 'divinerpg:eden_gem' } },
      { consume: true, ingredient: { item: 'divinerpg:wildwood_gem' } },
      { consume: true, ingredient: { item: 'divinerpg:apalachia_gem' } },
      { consume: true, ingredient: { item: 'divinerpg:arcanium' } },
      { consume: true, ingredient: { tag: 'c:ingots/draconium' } },
      { consume: true, ingredient: { tag: 'c:ingots/draconium' } },
      { consume: true, ingredient: { tag: 'vyx:tier_4_catalyst' } },
      { consume: true, ingredient: { tag: 'vyx:boss_t3' } },
    ],
    result: { count: 1, id: 'vyx:keystone_divine' },
    techLevel: 'wyvern',
    totalEnergy: 500000,
  }).id('vyx:keystone_divine')

  // 11. Spellsteel: Iron's Spells + Ars Nouveau + Silent Gear (Ars Enchanting Apparatus)
  event.custom({
    type: 'ars_nouveau:enchanting_apparatus',
    keepNbtOfReagent: false,
    reagent: { item: 'silentgear:azure_electrum_ingot' },
    pedestalItems: [
      { item: 'irons_spellbooks:arcane_ingot' },
      { item: 'irons_spellbooks:legendary_ink' },
      { item: 'ars_nouveau:source_gem_block' },
      { item: 'ars_nouveau:wilden_tribute' },
      { item: 'silentgear:crimson_steel_ingot' },
      { tag: 'vyx:tier_3_catalyst' },
    ],
    result: { count: 1, id: 'vyx:keystone_spellsteel' },
    sourceCost: 5000,
  }).id('vyx:keystone_spellsteel')

  // 12. Beastheart: Werewolves + Ice and Fire (Vampirism/Werewolves Hunter Weapon Table)
  event.custom({
    type: 'vampirism:shaped_crafting_weapontable',
    category: 'misc',
    lava: 1,
    pattern: [
      'SDS',
      'PBP',
      'TCT',
      'SLS',
    ],
    key: {
      S: { tag: 'vyx:dragon_scales' },
      D: { item: 'iceandfire:dragonbone' },
      P: { item: 'werewolves:dark_pelt' },
      B: { item: 'iceandfire:fire_dragon_blood' },
      T: { item: 'werewolves:werewolf_tooth' },
      C: { tag: 'vyx:tier_3_catalyst' },
      L: { item: 'werewolves:liver' },
    },
    result: { count: 1, id: 'vyx:keystone_beast' },
  }).id('vyx:keystone_beast')

  // Boss route: every Keystone can also be made from Tier 4 boss materials, so skipping a mod never
  // locks anything. It costs four catalysts, a trophy and a Nether Star; the real recipe is far cheaper.
  let bossRoute = {
    starbound: 'minecraft:end_crystal',
    celestial: 'minecraft:spyglass',
    sanguine: 'minecraft:redstone_block',
    necrotic: 'minecraft:wither_skeleton_skull',
    coven: 'minecraft:brewing_stand',
    thaumic: 'minecraft:lodestone',
    skyforged: 'minecraft:phantom_membrane',
    pressure: 'minecraft:piston',
    ballistic: 'minecraft:crossbow',
    divine: 'minecraft:golden_apple',
    spellsteel: 'minecraft:enchanting_table',
    beast: 'minecraft:saddle',
  }
  Object.keys(bossRoute).forEach(key => {
    event.shaped('vyx:keystone_' + key, [
      'CNC',
      ' X ',
      'CBC',
    ], {
      C: '#vyx:tier_4_catalyst',
      N: 'minecraft:nether_star',
      B: '#vyx:boss_t4',
      X: bossRoute[key],
    }).id('vyx:keystone_' + key + '_boss_route')
  })

  // =========================================================================
  // 2. LATE-GAME KEYSTONE CONSUMERS (1-3 real late upgrades in EACH mod of each keystone)
  // =========================================================================

  // --- 2.1 keystone_starbound (Astral Sorcery + Stellaris + Ad Astra) ---
  // Note: ad_astra:tier_3_rocket & tier_4_rocket also require keystone_starbound in vyx_dimension_gates.js.
  // Astral Sorcery: Iridescent Crafting Altar & Celestial Gateway
  event.remove({ id: 'astralsorcery:altar/altar_radiance' })
  event.custom({
    type: 'astralsorcery:altar_crafting',
    base_focus_shatter_chance: 1.0,
    duration: 100,
    effects: [
      'astralsorcery:default_altar_sparkle',
      'astralsorcery:default_central_beam',
      'astralsorcery:default_lumen_input',
      'astralsorcery:default_relay_input',
    ],
    focus_constellation: 'astralsorcery:armara',
    grid: {
      key: {
        C: { type: 'item', ingredient: { tag: 'astralsorcery:celestial_crystal' } },
        G: { type: 'item', ingredient: { item: 'astralsorcery:resonating_gem' } },
        L: { type: 'item', ingredient: { item: 'astralsorcery:glass_lens' } },
        M: { type: 'item', ingredient: { tag: 'c:ingots/starmetal' } },
        P: { type: 'item', ingredient: { item: 'astralsorcery:marble_pillar' } },
        R: { type: 'item', ingredient: { item: 'astralsorcery:marble_runed' } },
        S: { type: 'item', ingredient: { item: 'astralsorcery:sooty_marble_raw' } },
      },
      pattern: ['MLM', 'MCM', 'M M'],
      relay_pattern: ['G   G', 'P   P', 'P   P', 'PSSSP', 'PRRRP'],
    },
    may_chain: false,
    only_night: true,
    output_modifiers: [
      { type: 'astralsorcery:update_research_tier', tier: 'radiance' },
      { type: 'astralsorcery:set_block', block_states: [{ data: { Name: 'astralsorcery:altar_radiance' }, weight: 1 }] },
    ],
    outputs: [{ count: 1, id: 'astralsorcery:altar_radiance' }],
    required_additional_inputs: [
      { count: 1, ingredient: { item: 'vyx:keystone_starbound' } },
      { count: 1, ingredient: { item: 'astralsorcery:stardust' } },
      { count: 1, ingredient: { item: 'astralsorcery:nocturnal_powder' } },
      { count: 1, ingredient: { item: 'astralsorcery:illumination_powder' } },
    ],
    required_fluid: [
      { amount: 1000, id: 'astralsorcery:liquid_starlight' },
      { amount: 1000, id: 'astralsorcery:liquid_starlight' },
      { amount: 1000, id: 'astralsorcery:liquid_starlight' },
    ],
    required_lumen: [
      { amount: 200, lumen: 'astralsorcery:aevitas' },
      { amount: 200, lumen: 'astralsorcery:armara' },
      { amount: 200, lumen: 'astralsorcery:vicio' },
      { amount: 200, lumen: 'astralsorcery:discidia' },
      { amount: 200, lumen: 'astralsorcery:evorsio' },
    ],
    required_starlight: ['astralsorcery:armara'],
    required_type: 'luminance',
  }).id('vyx:ks_starbound_altar_radiance')

  event.remove({ id: 'astralsorcery:altar/celestial_gateway' })
  event.custom({
    type: 'astralsorcery:altar_crafting',
    base_focus_shatter_chance: 0.0,
    duration: 100,
    effects: [
      'astralsorcery:default_altar_sparkle',
      'astralsorcery:default_central_beam',
      'astralsorcery:default_lumen_input',
      'astralsorcery:default_relay_input',
    ],
    grid: {
      key: {
        C: { type: 'item', ingredient: { tag: 'astralsorcery:crystal' } },
        D: { type: 'item', ingredient: { item: 'astralsorcery:stardust' } },
        E: { type: 'item', ingredient: { tag: 'c:ender_pearls' } },
        G: { type: 'item', ingredient: { tag: 'c:ingots/gold' } },
        L: { type: 'item', ingredient: { item: 'astralsorcery:glass_lens' } },
        N: { type: 'item', ingredient: { item: 'astralsorcery:nocturnal_powder' } },
        R: { type: 'item', ingredient: { item: 'astralsorcery:marble_runed' } },
      },
      pattern: [' E ', 'LCL', 'RRR'],
      relay_pattern: ['D   D', ' NNN ', ' N N ', 'G   G', 'DG GD'],
    },
    may_chain: false,
    only_night: true,
    output_modifiers: [],
    outputs: [{ count: 1, id: 'astralsorcery:celestial_gateway' }],
    required_additional_inputs: [{ count: 1, ingredient: { item: 'vyx:keystone_starbound' } }],
    required_fluid: [
      { amount: 1000, id: 'astralsorcery:liquid_starlight' },
      { amount: 1000, id: 'astralsorcery:liquid_starlight' },
    ],
    required_lumen: [],
    required_starlight: [],
    required_type: 'resonance',
  }).id('vyx:ks_starbound_celestial_gateway')

  // Stellaris: Hydrogen Motor, Radioactive Motor, Jet Suit Chestplate
  event.remove({ id: 'stellaris:misc/hydrogen_motor' })
  event.shaped('stellaris:hydrogen_motor', [
    'sKs',
    'eii',
    'sms',
  ], {
    s: 'minecraft:diamond',
    K: 'vyx:keystone_starbound',
    e: '#c:storage_blocks/desh',
    i: 'stellaris:ice_shard',
    m: 'astralsorcery:starmetal_ingot',
  }).id('vyx:ks_starbound_hydrogen_motor')

  event.remove({ id: 'stellaris:misc/radioactive_motor' })
  event.shaped('stellaris:radioactive_motor', [
    'sKs',
    'eii',
    'sKs',
  ], {
    s: '#c:ingots/uranium',
    K: 'vyx:keystone_starbound',
    e: '#c:storage_blocks/desh',
    i: 'stellaris:ice_shard',
  }).id('vyx:ks_starbound_radioactive_motor')

  event.remove({ id: 'stellaris:armor/jet_suit_chestplate' })
  event.shaped('stellaris:jet_suit_chestplate', [
    'sKs',
    'coc',
    'crc',
  ], {
    s: '#c:ingots/steel',
    K: 'vyx:keystone_starbound',
    c: '#c:ingots/desh',
    o: 'stellaris:big_oxygen_tank',
    r: 'minecraft:redstone',
  }).id('vyx:ks_starbound_stellaris_jet_suit')

  // Ad Astra: Jet Suit (in addition to Tier 3 & Tier 4 Rockets in vyx_dimension_gates.js)
  event.remove({ id: 'ad_astra:jet_suit' })
  event.shaped('ad_astra:jet_suit', [
    '#K#',
    'TNT',
    'CEC',
  ], {
    '#': '#ad_astra:calorite_plates',
    K: 'vyx:keystone_starbound',
    T: 'ad_astra:calorite_tank',
    N: 'ad_astra:netherite_space_suit',
    C: 'ad_astra:etrionic_capacitor',
    E: 'ad_astra:calorite_engine',
  }).id('vyx:ks_starbound_ad_astra_jet_suit')

  // --- 2.2 keystone_celestial (Astral Sorcery + Applied Energistics 2) ---
  // Astral Sorcery: Lumen Crystallizer & Resplendent Prism (Enchantment Amulet)
  event.remove({ id: 'astralsorcery:altar/lumen_crystallizer' })
  event.custom({
    type: 'astralsorcery:altar_crafting',
    base_focus_shatter_chance: 0.0,
    duration: 100,
    effects: [
      'astralsorcery:default_altar_sparkle',
      'astralsorcery:default_central_beam',
      'astralsorcery:default_lumen_input',
      'astralsorcery:default_relay_input',
    ],
    grid: {
      key: {
        C: { type: 'item', ingredient: { tag: 'astralsorcery:crystal' } },
        F: { type: 'item', ingredient: { item: 'astralsorcery:lumen_filament' } },
        G: { type: 'item', ingredient: { tag: 'c:nuggets/gold' } },
        K: { type: 'item', ingredient: { item: 'vyx:keystone_celestial' } },
        R: { type: 'item', ingredient: { item: 'astralsorcery:marble_runed' } },
        S: { type: 'item', ingredient: { item: 'astralsorcery:sooty_marble_raw' } },
      },
      pattern: ['R R', 'RCR', ' K '],
      relay_pattern: ['     ', ' SSS ', '     ', '  F  ', 'GSSSG'],
    },
    may_chain: false,
    only_night: true,
    output_modifiers: [],
    outputs: [{ count: 1, id: 'astralsorcery:lumen_crystallizer' }],
    required_additional_inputs: [],
    required_fluid: [],
    required_lumen: [],
    required_starlight: [],
    required_type: 'resonance',
  }).id('vyx:ks_celestial_lumen_crystallizer')

  event.remove({ id: 'astralsorcery:altar/enchantment_amulet_initial' })
  event.custom({
    type: 'astralsorcery:altar_crafting',
    base_focus_shatter_chance: 0.0,
    duration: 100,
    effects: [
      'astralsorcery:default_altar_sparkle',
      'astralsorcery:default_central_beam',
      'astralsorcery:default_lumen_input',
      'astralsorcery:default_relay_input',
    ],
    grid: {
      key: {
        E: { type: 'item', ingredient: { item: 'minecraft:ender_eye' } },
        F: { type: 'item', ingredient: { tag: 'c:strings' } },
        G: { type: 'item', ingredient: { tag: 'c:ingots/gold' } },
        S: { type: 'item', ingredient: { item: 'astralsorcery:stardust' } },
        Z: { type: 'item', ingredient: { item: 'astralsorcery:shifting_star' } },
      },
      pattern: [' F ', 'GEG', ' Z '],
      relay_pattern: ['S   S', 'S   S', '     ', 'S   S', 'S   S'],
    },
    may_chain: false,
    only_night: true,
    output_modifiers: [],
    outputs: [{ count: 1, id: 'astralsorcery:enchantment_amulet' }],
    required_additional_inputs: [
      { count: 1, ingredient: { item: 'vyx:keystone_celestial' } },
      { count: 1, ingredient: { item: 'astralsorcery:stardust' } },
    ],
    required_fluid: [
      { amount: 1000, id: 'astralsorcery:liquid_starlight' },
      { amount: 1000, id: 'astralsorcery:liquid_starlight' },
    ],
    required_lumen: [],
    required_starlight: [],
    required_type: 'luminance',
  }).id('vyx:ks_celestial_enchantment_amulet')

  // AE2 (+ AppliedAS): Quantum Ring, Spatial Anchor, ME Celestial Gateway
  event.remove({ id: 'ae2:network/blocks/quantum_ring' })
  event.shaped('ae2:quantum_ring', [
    'aba',
    'cde',
    'aKa',
  ], {
    a: '#c:ingots/iron',
    b: 'ae2:logic_processor',
    c: 'ae2:engineering_processor',
    d: 'ae2:energy_cell',
    e: '#ae2:smart_dense_cable',
    K: 'vyx:keystone_celestial',
  }).id('vyx:ks_celestial_ae2_quantum_ring')

  event.remove({ id: 'ae2:network/blocks/spatial_anchor' })
  event.shaped('ae2:spatial_anchor', [
    'aaa',
    'bcb',
    'dKd',
  ], {
    a: 'ae2:spatial_pylon',
    b: 'ae2:fluix_glass_cable',
    c: 'ae2:spatial_cell_component_128',
    d: '#c:ingots/iron',
    K: 'vyx:keystone_celestial',
  }).id('vyx:ks_celestial_ae2_spatial_anchor')

  event.remove({ id: 'appliedas:me_celestial_gateway' })
  event.custom({
    type: 'astralsorcery:altar_crafting',
    base_focus_shatter_chance: 0.0,
    duration: 100,
    effects: [
      'astralsorcery:default_central_beam',
      'astralsorcery:default_altar_sparkle',
      'astralsorcery:default_lumen_input',
      'astralsorcery:default_relay_input',
    ],
    grid: {
      key: {
        C: { type: 'item', ingredient: { item: 'astralsorcery:celestial_gateway' } },
        D: { type: 'item', ingredient: { item: 'appliedas:astral_processor' } },
        E: { type: 'item', ingredient: { item: 'ae2:spatial_cell_component_128' } },
        G: { type: 'item', ingredient: { tag: 'c:ingots/gold' } },
        L: { type: 'item', ingredient: { item: 'ae2:fluix_block' } },
        N: { type: 'item', ingredient: { item: 'astralsorcery:nocturnal_powder' } },
        R: { type: 'item', ingredient: { item: 'astralsorcery:marble_runed' } },
      },
      pattern: [' E ', 'LCL', 'RRR'],
      relay_pattern: ['D   D', ' NNN ', ' N N ', 'G   G', 'DG GD'],
    },
    may_chain: false,
    only_night: true,
    output_modifiers: [],
    outputs: [{ count: 1, id: 'appliedas:me_celestial_gateway' }],
    required_additional_inputs: [{ count: 1, ingredient: { item: 'vyx:keystone_celestial' } }],
    required_fluid: [
      { amount: 1000, id: 'astralsorcery:liquid_starlight' },
      { amount: 1000, id: 'astralsorcery:liquid_starlight' },
    ],
    required_lumen: [{ lumen: 'astralsorcery:vicio', amount: 200 }],
    required_starlight: [],
    required_type: 'resonance',
  }).id('vyx:ks_celestial_me_gateway')

  // --- 2.3 keystone_sanguine (Vampirism + Werewolves + NeoVitae) ---
  // Vampirism: Ultimate Heart Seeker & Improved Garlic Diffuser
  event.remove({ id: 'vampirism:vampire/heart_seeker_ultimate' })
  event.shaped('vampirism:heart_seeker_ultimate', [
    'DED',
    'DKD',
    ' S ',
  ], {
    D: '#c:gems/diamond',
    E: 'vampirism:blood_infused_enhanced_iron_ingot',
    K: 'vyx:keystone_sanguine',
    S: '#c:rods/wooden',
  }).id('vyx:ks_sanguine_heart_seeker_ultimate')

  event.remove({ id: 'vampirism:hunter/garlic_diffuser_improved' })
  event.shaped('vampirism:garlic_diffuser_improved', [
    'XYX',
    'KZK',
    'OOO',
  ], {
    X: '#minecraft:planks',
    Y: '#c:gems/diamond',
    K: 'vyx:keystone_sanguine',
    Z: 'vampirism:garlic_diffuser_core_improved',
    O: '#c:obsidians',
  }).id('vyx:ks_sanguine_garlic_diffuser_improved')

  // Werewolves: White Pelt Upgrade Smithing Template
  event.remove({ id: 'werewolves:white_pelt_upgrade_smithing_template' })
  event.shaped('2x werewolves:white_pelt_upgrade_smithing_template', [
    '#S#',
    '#K#',
    '#C#',
  ], {
    '#': 'minecraft:diamond',
    S: 'werewolves:white_pelt_upgrade_smithing_template',
    K: 'vyx:keystone_sanguine',
    C: 'werewolves:werewolf_tooth',
  }).id('vyx:ks_sanguine_white_pelt_template')

  // NeoVitae: Archmage Blood Orb (Tier 4 Ara Vitae)
  event.remove({ id: 'neovitae:ara_vitae/archmage_blood_orb' })
  event.custom({
    type: 'neovitae:ara_vitae_recipe',
    bloodNeeded: 80000,
    craftSpeed: 50,
    drainSpeed: 100,
    input: { item: 'vyx:keystone_sanguine' },
    minTier: 4,
    output: { count: 1, id: 'neovitae:blood_orb_archmage' },
  }).id('vyx:ks_sanguine_archmage_blood_orb')

  // --- 2.4 keystone_necrotic (Goety + Corail Tombstone + Malum) ---
  // Goety: Philosopher's Stone & Abyss Crown
  event.remove({ id: 'goety:philosophers_stone' })
  event.custom({
    type: 'goety:ritual',
    ritual_type: 'goety:craft',
    activation_item: { item: 'goety:empty_focus' },
    craftType: 'magic',
    soulCost: 5,
    duration: 30,
    ingredients: [
      { item: 'vyx:keystone_necrotic' },
      { item: 'minecraft:crying_obsidian' },
      { item: 'goety:unholy_blood' },
      { item: 'minecraft:crying_obsidian' },
      { item: 'minecraft:dragon_breath' },
      { tag: 'c:gunpowder' },
      { item: 'minecraft:ender_eye' },
    ],
    result: { id: 'goety:philosophers_stone' },
  }).id('vyx:ks_necrotic_philosophers_stone')

  event.remove({ id: 'goety:abyss_crown' })
  event.custom({
    type: 'goety:ritual',
    ritual_type: 'goety:craft',
    activation_item: { item: 'goety:wild_crown' },
    craftType: 'deep',
    soulCost: 5,
    duration: 15,
    ingredients: [
      { item: 'vyx:keystone_necrotic' },
      { tag: 'c:dusts/prismarine' },
      { tag: 'c:dusts/prismarine' },
      { tag: 'c:gems/prismarine' },
      { tag: 'c:gems/prismarine' },
    ],
    result: { id: 'goety:abyss_crown' },
  }).id('vyx:ks_necrotic_abyss_crown')

  // Corail Tombstone: Book of Soulbound & Receptacle of Familiar
  // The Book of Recycling paid out the most expensive recipe of an item, so cheap Keystones became boss trophies.
  event.remove({ id: 'tombstone:book_of_recycling' })
  event.remove({ id: 'tombstone:book_of_soulbound' })
  event.shaped('tombstone:book_of_soulbound', [
    'GDG',
    'LBK',
    'GDG',
  ], {
    G: 'tombstone:grave_dust',
    D: '#c:gems/diamond',
    L: '#c:gems/lapis',
    B: 'minecraft:book',
    K: 'vyx:keystone_necrotic',
  }).id('vyx:ks_necrotic_book_of_soulbound')

  event.remove({ id: 'tombstone:receptacle_of_familiar' })
  event.shaped('tombstone:receptacle_of_familiar', [
    'GIG',
    'IDI',
    'GKG',
  ], {
    G: 'minecraft:ghast_tear',
    I: '#c:ingots/iron',
    D: 'tombstone:impregnated_diamond',
    K: 'vyx:keystone_necrotic',
  }).id('vyx:ks_necrotic_receptacle_of_familiar')

  // Malum: Tyrving & Edge of Deliverance
  event.remove({ id: 'malum:spirit_infusion/tyrving' })
  event.custom({
    type: 'malum:spirit_infusion',
    carryOverComponentData: true,
    input: { count: 1, item: 'malum:soul_stained_steel_sword' },
    extraInputs: [
      { count: 1, item: 'vyx:keystone_necrotic' },
      { count: 16, item: 'malum:twisted_rock' },
      { count: 8, item: 'malum:soulwood_planks' },
      { count: 1, item: 'malum:paracausal_flame' },
    ],
    spirits: [
      { type: 'malum:wicked', count: 32 },
      { type: 'malum:arcane', count: 16 },
      { type: 'malum:eldritch', count: 16 },
    ],
    result: { count: 1, id: 'malum:tyrving' },
  }).id('vyx:ks_necrotic_malum_tyrving')

  event.remove({ id: 'malum:spirit_infusion/edge_of_deliverance' })
  event.custom({
    type: 'malum:spirit_infusion',
    carryOverComponentData: true,
    input: { count: 1, item: 'malum:soul_stained_steel_scythe' },
    extraInputs: [
      { count: 1, item: 'vyx:keystone_necrotic' },
      { count: 2, item: 'malum:malignant_pewter_ingot' },
    ],
    spirits: [
      { type: 'malum:earthen', count: 32 },
      { type: 'malum:wicked', count: 32 },
      { type: 'malum:eldritch', count: 32 },
    ],
    result: { count: 1, id: 'malum:edge_of_deliverance' },
  }).id('vyx:ks_necrotic_edge_of_deliverance')

  // --- 2.5 keystone_coven (Hexerei + Hexalia + Farmer's Delight) ---
  // Hexerei: Netherite Broom Tip & Crystal Ball
  event.remove({ id: 'hexerei:broom_netherite_tip_from_mixing_cauldron' })
  event.custom({
    type: 'hexerei:mixingcauldron',
    fluid: { id: 'minecraft:lava', amount: 2000 },
    heatRequirement: 'heated',
    ingredients: [
      { item: 'vyx:keystone_coven' },
      { item: 'hexerei:selenite_shard' },
      { item: 'minecraft:netherite_ingot' },
      { item: 'minecraft:netherite_scrap' },
      { item: 'minecraft:netherite_scrap' },
      { item: 'minecraft:netherite_ingot' },
      { item: 'minecraft:netherite_scrap' },
      { item: 'minecraft:netherite_ingot' },
    ],
    output: { id: 'hexerei:broom_netherite_tip', count: 1 },
  }).id('vyx:ks_coven_broom_netherite_tip')

  event.remove({ id: 'hexerei:crystal_ball_from_mixing_cauldron' })
  event.custom({
    type: 'hexerei:mixingcauldron',
    fluid: { id: 'minecraft:lava', amount: 250 },
    heatRequirement: 'heated',
    ingredients: [
      { item: 'vyx:keystone_coven' },
      { item: 'minecraft:diamond' },
      { item: 'minecraft:glass' },
      { item: 'minecraft:glass' },
      { item: 'minecraft:stone' },
      { item: 'minecraft:glass' },
      { item: 'minecraft:glass' },
      { item: 'minecraft:glass' },
    ],
    output: { id: 'hexerei:crystal_ball', count: 1 },
  }).id('vyx:ks_coven_crystal_ball')

  // Hexalia: Morphora & Sage Pendant
  event.remove({ id: 'hexalia:morphora_from_ritual_table' })
  event.custom({
    type: 'hexalia:natures_ritual',
    ritual_kind: 'nature',
    center: { item: 'vyx:keystone_coven' },
    energy_cost: 7,
    offerings: [
      { item: 'hexalia:dream_paste' },
      { item: 'hexalia:earth_node' },
      { item: 'minecraft:fermented_spider_eye' },
      { item: 'hexalia:tree_resin' },
    ],
    output: 'hexalia:morphora',
  }).id('vyx:ks_coven_hexalia_morphora')

  event.remove({ id: 'hexalia:sage_pendant_from_ritual_table' })
  event.custom({
    type: 'hexalia:natures_ritual',
    ritual_kind: 'nature',
    center: { item: 'vyx:keystone_coven' },
    energy_cost: 6,
    offerings: [
      { item: 'minecraft:gold_ingot' },
      { item: 'minecraft:experience_bottle' },
      { item: 'hexalia:spirit_powder' },
      { item: 'hexalia:tree_resin' },
    ],
    output: 'hexalia:sage_pendant',
  }).id('vyx:ks_coven_hexalia_sage_pendant')

  // Farmer's Delight: Netherite Knife (top-tier culinary weapon/tool)
  event.remove({ id: 'farmersdelight:netherite_knife_smithing' })
  event.shaped('farmersdelight:netherite_knife', [
    ' N ',
    'DKC',
    ' T ',
  ], {
    N: 'minecraft:netherite_ingot',
    D: 'farmersdelight:diamond_knife',
    K: 'vyx:keystone_coven',
    C: 'minecraft:netherite_upgrade_smithing_template',
    T: 'minecraft:blaze_rod',
  }).id('vyx:ks_coven_fd_netherite_knife')

  // --- 2.6 keystone_thaumic (Thaumaturge + Occultism) ---
  // Thaumaturge: Thaumostatic Harness & Primal Crusher
  event.remove({ id: 'thaumaturge:infusion/thaumostatic_harness' })
  event.custom({
    type: 'thaumaturge:infusion',
    aspects: [
      { amount: 32, aspect: 'thaumaturge:volatus' },
      { amount: 32, aspect: 'thaumaturge:potentia' },
      { amount: 32, aspect: 'thaumaturge:machina' },
      { amount: 16, aspect: 'thaumaturge:motus' },
    ],
    catalyst: { item: 'minecraft:leather_chestplate' },
    components: [
      { item: 'vyx:keystone_thaumic' },
      { tag: 'c:planks/greatwood' },
      { tag: 'c:planks/greatwood' },
      { item: 'minecraft:comparator' },
      { tag: 'c:ingots/gold' },
      { tag: 'c:ingots/gold' },
      { tag: 'c:ingots/iron' },
      { tag: 'c:ingots/iron' },
    ],
    instability: 6,
    research: { entry: 'thaumaturge:thaumostatic_harness' },
    result: { count: 1, id: 'thaumaturge:thaumostatic_harness' },
  }).id('vyx:ks_thaumic_harness')

  event.remove({ id: 'thaumaturge:infusion/primal_crusher' })
  event.custom({
    type: 'thaumaturge:infusion',
    aspects: [
      { amount: 75, aspect: 'thaumaturge:terra' },
      { amount: 75, aspect: 'thaumaturge:instrumentum' },
      { amount: 50, aspect: 'thaumaturge:perditio' },
      { amount: 50, aspect: 'thaumaturge:vacuos' },
      { amount: 50, aspect: 'thaumaturge:aversio' },
      { amount: 50, aspect: 'thaumaturge:alienis' },
      { amount: 50, aspect: 'thaumaturge:desiderium' },
    ],
    catalyst: { item: 'thaumaturge:primordial_pearl' },
    components: [
      { item: 'vyx:keystone_thaumic' },
      { item: 'thaumaturge:void_pickaxe' },
      { item: 'thaumaturge:void_shovel' },
      { item: 'thaumaturge:elemental_pickaxe' },
      { item: 'thaumaturge:elemental_shovel' },
    ],
    instability: 6,
    research: { entry: 'thaumaturge:primal_crusher' },
    result: {
      components: { 'thaumaturge:infusion_enchantments': { destructive: 1, refining: 1 } },
      count: 1,
      id: 'thaumaturge:primal_crusher',
    },
  }).id('vyx:ks_thaumic_primal_crusher')

  // Occultism: Tier 4 Storage Stabilizer & Dimensional Mineshaft
  event.remove({ id: 'occultism:ritual/craft_stabilizer_tier4' })
  event.custom({
    type: 'occultism:ritual',
    ritual_type: 'occultism:craft',
    activation_item: { item: 'occultism:book_of_binding_bound_marid' },
    duration: 510,
    pentacle_id: 'occultism:craft_marid',
    ingredients: [
      { item: 'vyx:keystone_thaumic' },
      { item: 'occultism:storage_stabilizer_tier3' },
      { tag: 'c:storage_blocks/iesnium' },
      { item: 'minecraft:beacon' },
      { item: 'occultism:spirit_attuned_crystal' },
      { item: 'occultism:marid_essence' },
    ],
    result: { count: 1, id: 'occultism:storage_stabilizer_tier4' },
    ritual_dummy: { count: 1, id: 'occultism:ritual_dummy/craft_stabilizer_tier4' },
  }).id('vyx:ks_thaumic_occultism_stabilizer_t4')

  event.remove({ id: 'occultism:ritual/craft_dimensional_mineshaft' })
  event.custom({
    type: 'occultism:ritual',
    ritual_type: 'occultism:craft',
    activation_item: { item: 'occultism:book_of_binding_bound_djinni' },
    duration: 150,
    pentacle_id: 'occultism:craft_djinni',
    ingredients: [
      { item: 'vyx:keystone_thaumic' },
      { item: 'occultism:otherstone' },
      { item: 'occultism:otherstone' },
      { tag: 'c:ingots/gold' },
      { tag: 'c:storage_blocks/iesnium' },
      { item: 'occultism:spirit_attuned_crystal' },
    ],
    result: { count: 1, id: 'occultism:dimensional_mineshaft' },
    ritual_dummy: { count: 1, id: 'occultism:ritual_dummy/craft_dimensional_mineshaft' },
  }).id('vyx:ks_thaumic_occultism_mineshaft')

  // --- 2.7 keystone_skyforged (Create Aeronautics + Immersive Engineering) ---
  // Create Aeronautics: Gyroscopic Propeller Bearing & Smart Propeller
  event.remove({ id: 'aeronautics:gyroscopic_propeller_bearing' })
  event.shaped('aeronautics:gyroscopic_propeller_bearing', [
    ' A ',
    'KGM',
    ' B ',
  ], {
    A: '#minecraft:wooden_slabs',
    K: 'vyx:keystone_skyforged',
    G: 'simulated:gyroscopic_mechanism',
    M: '#c:plates/aluminum',
    B: 'create:brass_casing',
  }).id('vyx:ks_skyforged_gyro_bearing')

  event.remove({ id: 'aeronautics:smart_propeller' })
  event.shaped('2x aeronautics:smart_propeller', [
    ' P ',
    'KGK',
    ' B ',
  ], {
    P: 'create:propeller',
    K: 'vyx:keystone_skyforged',
    G: 'simulated:gyroscopic_mechanism',
    B: 'create:brass_casing',
  }).id('vyx:ks_skyforged_smart_propeller')

  // Immersive Engineering: HV Capacitor & Tesla Coil
  event.remove({ id: 'immersiveengineering:crafting/capacitor_hv' })
  event.shaped('immersiveengineering:capacitor_hv', [
    'eKe',
    'awc',
    'eee',
  ], {
    e: '#c:ingots/aluminum',
    K: 'vyx:keystone_skyforged',
    a: '#c:plates/aluminum',
    w: 'immersiveengineering:basic_engineering',
    c: '#c:plates/hop_graphite',
  }).id('vyx:ks_skyforged_ie_capacitor_hv')

  event.remove({ id: 'immersiveengineering:crafting/tesla_coil' })
  event.shaped('immersiveengineering:tesla_coil', [
    'iii',
    'KlK',
    'ehc',
  ], {
    i: '#c:plates/aluminum',
    K: 'vyx:keystone_skyforged',
    l: 'immersiveengineering:coil_mv',
    e: 'immersiveengineering:component_electronic_adv',
    h: 'immersiveengineering:capacitor_hv',
    c: 'immersiveengineering:component_iron',
  }).id('vyx:ks_skyforged_ie_tesla_coil')

  // --- 2.8 keystone_pressure (PneumaticCraft + Mekanism + Ender IO) ---
  // PneumaticCraft: Aerial Interface & Pneumatic Chestplate
  event.remove({ id: 'pneumaticcraft:aerial_interface' })
  event.shaped('pneumaticcraft:aerial_interface', [
    'WHW',
    'EKE',
    'WTW',
  ], {
    W: 'pneumaticcraft:pressure_chamber_wall',
    H: 'pneumaticcraft:omnidirectional_hopper',
    E: 'minecraft:ender_pearl',
    K: 'vyx:keystone_pressure',
    T: 'pneumaticcraft:advanced_pressure_tube',
  }).id('vyx:ks_pressure_aerial_interface')

  event.remove({ id: 'pneumaticcraft:pneumatic_chestplate' })
  event.custom({
    type: 'pneumaticcraft:crafting_shaped_pressurizable',
    category: 'misc',
    pattern: ['CPC', 'KAK', 'CCC'],
    key: {
      A: { item: 'pneumaticcraft:compressed_iron_chestplate' },
      C: { item: 'pneumaticcraft:air_canister' },
      P: { item: 'pneumaticcraft:printed_circuit_board' },
      K: { item: 'vyx:keystone_pressure' },
    },
    result: { count: 1, id: 'pneumaticcraft:pneumatic_chestplate' },
  }).id('vyx:ks_pressure_pneumatic_chestplate')

  // Mekanism: Quantum Entangloporter & Atomic Disassembler
  event.remove({ id: 'mekanism:quantum_entangloporter' })
  event.shaped('mekanism:quantum_entangloporter', [
    'ICI',
    'KTK',
    'ICI',
  ], {
    I: '#c:ingots/refined_obsidian',
    C: '#c:circuits/ultimate',
    K: 'vyx:keystone_pressure',
    T: 'mekanism:teleportation_core',
  }).id('vyx:ks_pressure_mek_entangloporter')

  event.remove({ id: 'mekanism:atomic_disassembler' })
  event.custom({
    type: 'mekanism:mek_data',
    category: 'equipment',
    pattern: ['AEA', 'AKA', ' I '],
    key: {
      A: { tag: 'mekanism:alloys/infused' },
      E: { item: 'mekanism:energy_tablet' },
      K: { item: 'vyx:keystone_pressure' },
      I: { tag: 'c:ingots/refined_obsidian' },
    },
    result: { count: 1, id: 'mekanism:atomic_disassembler' },
  }).id('vyx:ks_pressure_atomic_disassembler')

  // Ender IO: Octadic Capacitor & Staff of Travelling
  event.remove({ id: 'enderio:octadic_capacitor' })
  event.shaped('enderio:octadic_capacitor', [
    ' I ',
    'CKC',
    ' I ',
  ], {
    I: '#c:ingots/vibrant_alloy',
    C: 'enderio:double_layer_capacitor',
    K: 'vyx:keystone_pressure',
  }).id('vyx:ks_pressure_eio_octadic')

  event.remove({ id: 'enderio:staff_of_travelling' })
  event.shaped('enderio:staff_of_travelling', [
    ' KC',
    ' I ',
    'I  ',
  ], {
    K: 'vyx:keystone_pressure',
    C: '#c:gems/ender_crystal',
    I: '#c:ingots/dark_steel',
  }).id('vyx:ks_pressure_eio_staff_travelling')

  // --- 2.9 keystone_ballistic (Create Big Cannons + Immersive Engineering) ---
  // Create Big Cannons: Cannon Welder & Quick-Firing Mechanism
  event.remove({ id: 'createbigcannons:cannon_welder' })
  event.remove({ id: 'minecraft:cannon_welder_mirrored' })
  event.shaped('createbigcannons:cannon_welder', [
    'VI ',
    'BZB',
    ' K ',
  ], {
    V: '#create:valve_handles',
    I: '#c:plates/iron',
    B: '#c:plates/brass',
    Z: 'create:blaze_burner',
    K: 'vyx:keystone_ballistic',
  }).id('vyx:ks_ballistic_cannon_welder')

  event.remove({ id: 'createbigcannons:quickfiring_mechanism' })
  event.shaped('createbigcannons:quickfiring_mechanism', [
    ' KL',
    'cC ',
  ], {
    K: 'vyx:keystone_ballistic',
    L: 'minecraft:lever',
    c: 'create:cogwheel',
    C: 'create:large_cogwheel',
  }).id('vyx:ks_ballistic_quickfiring')

  // Immersive Engineering: Railgun & Gun Turret
  event.remove({ id: 'immersiveengineering:crafting/railgun' })
  event.shaped('immersiveengineering:railgun', [
    ' vg',
    'iKp',
    'ci ',
  ], {
    v: 'immersiveengineering:capacitor_hv',
    g: 'immersiveengineering:wooden_grip',
    i: '#c:ingots/steel',
    K: 'vyx:keystone_ballistic',
    p: 'immersiveengineering:component_electronic_adv',
    c: 'immersiveengineering:coil_mv',
  }).id('vyx:ks_ballistic_ie_railgun')

  event.remove({ id: 'immersiveengineering:crafting/turret_gun' })
  event.shaped('immersiveengineering:turret_gun', [
    ' s ',
    'Kgc',
    'bte',
  ], {
    s: 'immersiveengineering:toolupgrade_railgun_scope',
    K: 'vyx:keystone_ballistic',
    g: 'immersiveengineering:revolver',
    c: 'immersiveengineering:component_electronic_adv',
    b: 'immersiveengineering:toolupgrade_revolver_magazine',
    t: 'immersiveengineering:turntable',
    e: 'immersiveengineering:rs_engineering',
  }).id('vyx:ks_ballistic_ie_turret_gun')

  // --- 2.10 keystone_divine (DivineRPG + Draconic Evolution) ---
  // DivineRPG: Awakened Halite Chestplate & Helmet
  event.remove({ id: 'divinerpg:shaped/awakened_halite_chestplate' })
  event.shaped('divinerpg:awakened_halite_chestplate', [
    'DCD',
    'KHK',
    'AHA',
  ], {
    D: '#divinerpg:gems/divine',
    C: 'divinerpg:corrupted_chestplate',
    K: 'vyx:keystone_divine',
    H: 'divinerpg:halite_chestplate',
    A: '#divinerpg:gems/arcanium',
  }).id('vyx:ks_divine_awakened_halite_chest')

  event.remove({ id: 'divinerpg:shaped/awakened_halite_helmet' })
  event.shaped('divinerpg:awakened_halite_helmet', [
    'DCD',
    'KHK',
    'AHA',
  ], {
    D: '#divinerpg:gems/divine',
    C: 'divinerpg:corrupted_helmet',
    K: 'vyx:keystone_divine',
    H: 'divinerpg:halite_helmet',
    A: '#divinerpg:gems/arcanium',
  }).id('vyx:ks_divine_awakened_halite_helm')

  // Draconic Evolution: Awakened Core & Celestial Manipulator
  event.remove({ id: 'draconicevolution:components/awakened_core' })
  event.custom({
    type: 'draconicevolution:fusion_crafting',
    catalyst: { item: 'vyx:keystone_divine' },
    ingredients: [
      { consume: true, ingredient: { item: 'draconicevolution:wyvern_core' } },
      { consume: true, ingredient: { item: 'draconicevolution:wyvern_core' } },
      { consume: true, ingredient: { tag: 'c:ingots/draconium_awakened' } },
      { consume: true, ingredient: { tag: 'c:ingots/draconium_awakened' } },
      { consume: true, ingredient: { tag: 'c:ingots/draconium_awakened' } },
      { consume: true, ingredient: { tag: 'c:ingots/draconium_awakened' } },
      { consume: true, ingredient: { item: 'draconicevolution:wyvern_core' } },
      { consume: true, ingredient: { tag: 'c:nether_stars' } },
    ],
    result: { count: 1, id: 'draconicevolution:awakened_core' },
    techLevel: 'wyvern',
    totalEnergy: 1000000,
  }).id('vyx:ks_divine_draconic_awakened_core')

  event.remove({ id: 'draconicevolution:celestial_manipulator' })
  event.shaped('draconicevolution:celestial_manipulator', [
    'ABA',
    'KDK',
    'EFE',
  ], {
    A: '#c:storage_blocks/redstone',
    B: 'minecraft:clock',
    K: 'vyx:keystone_divine',
    D: 'minecraft:dragon_egg',
    E: '#c:ingots/iron',
    F: 'draconicevolution:wyvern_core',
  }).id('vyx:ks_divine_celestial_manipulator')

  // --- 2.11 keystone_spellsteel (Iron's Spells + Ars Nouveau + Silent Gear) ---
  // Iron's Spellbooks: Netherite Spell Book & Dragonskin Spell Book
  event.remove({ id: 'irons_spellbooks:netherite_spell_book' })
  event.custom({
    type: 'minecraft:crafting_shaped',
    category: 'misc',
    pattern: ['TNT', 'KRK', 'TLT'],
    key: {
      T: { item: 'irons_spellbooks:magic_cloth' },
      N: { tag: 'c:ingots/netherite' },
      K: { item: 'vyx:keystone_spellsteel' },
      R: { item: 'irons_spellbooks:ruined_book' },
      L: { item: 'irons_spellbooks:lightning_bottle' },
    },
    result: {
      id: 'irons_spellbooks:netherite_spell_book',
      count: 1,
      components: {
        'irons_spellbooks:spell_container': { data: [], maxSpells: 12, mustEquip: true, spellWheel: true },
      },
    },
  }).id('vyx:ks_spellsteel_netherite_spell_book')

  event.remove({ id: 'irons_spellbooks:dragonskin_spell_book' })
  // Create: Wizardry adds its own way to both books, which would skip the Keystone.
  event.remove({ id: 'irons_spellbooks:sequenced_assembly/dragonskin_spell_book' })
  event.remove({ id: 'irons_spellbooks:sequenced_assembly/netherite_spell_book' })
  event.custom({
    type: 'minecraft:crafting_shaped',
    category: 'misc',
    pattern: ['DOD', 'KRK', 'DOD'],
    key: {
      D: { item: 'irons_spellbooks:dragonskin' },
      O: { tag: 'c:obsidians' },
      K: { item: 'vyx:keystone_spellsteel' },
      R: { item: 'irons_spellbooks:ruined_book' },
    },
    result: {
      id: 'irons_spellbooks:dragonskin_spell_book',
      count: 1,
      components: {
        'irons_spellbooks:spell_container': { data: [], maxSpells: 12, mustEquip: true, spellWheel: true },
      },
    },
  }).id('vyx:ks_spellsteel_dragonskin_spell_book')

  // Ars Nouveau: Ring of Greater Discount & Casting Wand
  event.remove({ id: 'ars_nouveau:ring_of_greater_discount' })
  event.custom({
    type: 'ars_nouveau:enchanting_apparatus',
    keepNbtOfReagent: false,
    reagent: { item: 'ars_nouveau:ring_of_lesser_discount' },
    pedestalItems: [
      { item: 'vyx:keystone_spellsteel' },
      { tag: 'c:gems/diamond' },
      { tag: 'c:gems/diamond' },
      { tag: 'c:rods/blaze' },
      { tag: 'c:gems/source' },
      { tag: 'c:gems/source' },
    ],
    result: { count: 1, id: 'ars_nouveau:ring_of_greater_discount' },
    sourceCost: 2000,
  }).id('vyx:ks_spellsteel_ars_greater_discount')

  event.remove({ id: 'ars_nouveau:wand' })
  event.custom({
    type: 'ars_nouveau:enchanting_apparatus',
    keepNbtOfReagent: false,
    reagent: { tag: 'c:logs/archwood' },
    pedestalItems: [
      { item: 'vyx:keystone_spellsteel' },
      { tag: 'c:gems/source' },
      { tag: 'c:gems/source' },
      { tag: 'c:ingots/gold' },
      { item: 'ars_nouveau:air_essence' },
      { item: 'ars_nouveau:manipulation_essence' },
    ],
    result: { count: 1, id: 'ars_nouveau:wand' },
    sourceCost: 2000,
  }).id('vyx:ks_spellsteel_ars_wand')

  // Silent Gear: Starlight Charger & Recrystallizer
  event.remove({ id: 'silentgear:starlight_charger' })
  event.shaped('silentgear:starlight_charger', [
    'qgq',
    '#K#',
    '#/#',
  ], {
    q: 'minecraft:quartz_block',
    g: '#c:glass_blocks/colorless',
    '#': 'minecraft:polished_blackstone',
    K: 'vyx:keystone_spellsteel',
    '/': '#c:storage_blocks/blaze_gold',
  }).id('vyx:ks_spellsteel_sg_starlight_charger')

  event.remove({ id: 'silentgear:recrystallizer' })
  event.shaped('silentgear:recrystallizer', [
    '/e/',
    '/K/',
    '#g#',
  ], {
    '/': '#c:ingots/azure_electrum',
    e: '#c:gems/emerald',
    K: 'vyx:keystone_spellsteel',
    '#': 'minecraft:purpur_block',
    g: '#c:storage_blocks/gold',
  }).id('vyx:ks_spellsteel_sg_recrystallizer')

  // --- 2.12 keystone_beast (Werewolves + Ice and Fire) ---
  // Werewolves: Dark Pelt Chestplate
  event.remove({ id: 'werewolves:dark_pelt_chestplate' })
  event.shaped('werewolves:dark_pelt_chestplate', [
    'PKP',
    'PXP',
    'PPP',
  ], {
    P: 'werewolves:dark_pelt',
    K: 'vyx:keystone_beast',
    X: 'werewolves:pelt_chestplate',
  }).id('vyx:ks_beast_dark_pelt_chestplate')

  // Ice and Fire: Fire, Ice & Lightning Dragonforge Cores
  var dragonElements = ['fire', 'ice', 'lightning']
  for (var di = 0; di < dragonElements.length; di++) {
    var el = dragonElements[di]
    event.remove({ output: 'iceandfire:dragonforge_' + el + '_core_disabled', not: { id: /^vyx:/ } })
    event.custom({
      type: 'create:mechanical_crafting',
      accept_mirrored: false,
      pattern: [
        'BBBB',
        'BKHb',
        'BSVB',
        'BBBB',
      ],
      key: {
        B: { item: 'iceandfire:dragonforge_' + el + '_brick' },
        b: { item: 'iceandfire:dragonforge_' + el + '_brick' },
        K: { item: 'vyx:keystone_beast' },
        H: { item: 'iceandfire:' + el + '_dragon_heart' },
        S: { item: 'create:sturdy_sheet' },
        V: { item: 'iceandfire:' + el + '_dragon_blood' },
      },
      result: { id: 'iceandfire:dragonforge_' + el + '_core_disabled', count: 1 },
    }).id('vyx:ks_beast_dragonforge_' + el + '_core')
  }

  // =========================================================================
  // 3. CROSS-MOD INTEGRATION RECIPES (alternate routes at a similar cost to the original)
  // =========================================================================

  // --- A. Vampirism Blood <-> NeoVitae & EvilCraft (4 recipes) ---
  event.custom({
    type: 'create:mixing',
    ingredients: [{ type: 'neoforge:single', fluid: 'vampirism:blood', amount: 250 }],
    results: [{ id: 'neovitae:essentia_vitae_source', amount: 250 }],
  }).id('vyx:ni_vampirism_blood_to_neovitae')

  event.custom({
    type: 'create:mixing',
    ingredients: [{ type: 'neoforge:single', fluid: 'neovitae:essentia_vitae_source', amount: 250 }],
    results: [{ id: 'vampirism:blood', amount: 250 }],
  }).id('vyx:ni_neovitae_blood_to_vampirism')

  event.custom({
    type: 'evilcraft:blood_infuser',
    input_item: { item: 'vampirism:vampire_blood_bottle' },
    input_fluid: { id: 'evilcraft:blood', amount: 2000 },
    output_item: { id: 'vampirism:pure_blood_1', count: 1 },
    duration: 400,
    xp: 2,
    tier: 2,
  }).id('vyx:ni_vampirism_pure_blood_infuser')

  event.custom({
    type: 'neovitae:hellfire_forge',
    drain: 64.0,
    minDrain: 64.0,
    inputs: [
      { item: 'vampirism:blood_infused_iron_ingot' },
      { item: 'evilcraft:condensed_blood' },
      { item: 'neovitae:tabula_robur' },
      { item: 'vampirism:human_heart' },
    ],
    output: { count: 2, id: 'vampirism:blood_infused_enhanced_iron_ingot' },
  }).id('vyx:ni_vampirism_blood_iron_hellfire')

  // --- B. Goety <-> Occultism & Corail Tombstone (4 recipes) ---
  event.custom({
    type: 'occultism:spirit_fire',
    ingredient: { item: 'tombstone:grave_dust' },
    result: { count: 1, id: 'goety:ectoplasm' },
  }).id('vyx:ni_goety_ectoplasm_spirit_fire')

  event.custom({
    type: 'goety:brazier',
    soulCost: 1500,
    ingredients: [
      { item: 'occultism:iesnium_ingot' },
      { item: 'tombstone:essence_of_undeath' },
      { item: 'goety:cursed_ingot' },
    ],
    result: { id: 'goety:dark_ingot', count: 2 },
  }).id('vyx:ni_goety_brazier_dark_ingot')

  event.custom({
    type: 'goety:brazier',
    soulCost: 1000,
    ingredients: [
      { item: 'minecraft:diamond' },
      { item: 'tombstone:grave_dust' },
      { item: 'goety:ectoplasm' },
      { item: 'occultism:spirit_attuned_gem' },
    ],
    result: { id: 'tombstone:impregnated_diamond', count: 2 },
  }).id('vyx:ni_goety_brazier_impregnated_diamond')

  event.custom({
    type: 'goety:brazier',
    soulCost: 2000,
    ingredients: [
      { item: 'goety:dark_ingot' },
      { item: 'tombstone:essence_of_undeath' },
      { item: 'occultism:spirit_attuned_gem' },
      { item: 'minecraft:blaze_rod' },
    ],
    result: { id: 'occultism:afrit_essence', count: 2 },
  }).id('vyx:ni_goety_brazier_afrit_essence')

  // --- C. Hexerei & Hexalia Herbs <-> Farmer's Delight & Ars Nouveau (5 recipes) ---
  event.custom({
    type: 'hexerei:mixingcauldron',
    fluid: { id: 'minecraft:water', amount: 1000 },
    heatRequirement: 'heated',
    ingredients: [
      { item: 'hexalia:salt' },
      { item: 'hexalia:dream_paste' },
      { item: 'hexalia:spirit_powder' },
      { item: 'ars_nouveau:source_gem' },
      { item: 'hexerei:dried_sage' },
      { item: 'hexerei:dried_mugwort_leaves' },
      { item: 'minecraft:glowstone_dust' },
      { item: 'minecraft:amethyst_shard' },
    ],
    output: { id: 'hexerei:moon_dust', count: 4 },
  }).id('vyx:ni_hexerei_hexalia_moon_dust')

  event.custom({
    type: 'ars_nouveau:enchanting_apparatus', // uses up the pedestal items, unlike the Imbuement Chamber
    keepNbtOfReagent: false,
    reagent: { item: 'hexalia:salt' },
    pedestalItems: [
      { item: 'hexerei:dried_belladonna_flowers' },
      { item: 'hexalia:tree_resin' },
      { item: 'farmersdelight:rich_soil' },
    ],
    result: { count: 2, id: 'hexalia:mutavis' },
    sourceCost: 1500,
  }).id('vyx:ni_hexalia_ars_mutavis')

  event.custom({
    type: 'farmersdelight:cooking',
    cookingtime: 200,
    experience: 1.0,
    recipe_book_tab: 'meals',
    container: { id: 'minecraft:bowl' },
    ingredients: [
      { item: 'hexerei:dried_sage' },
      { item: 'hexalia:mandrake' },
      { item: 'hexalia:chillberries' },
      { item: 'ars_nouveau:magebloom' },
    ],
    result: { id: 'hexalia:mandrake_stew', count: 1 },
  }).id('vyx:ni_fd_hex_mandrake_stew')

  event.custom({
    type: 'hexerei:mixingcauldron',
    fluid: { id: 'minecraft:water', amount: 500 },
    heatRequirement: 'heated',
    ingredients: [
      { item: 'ars_nouveau:magebloom_fiber' },
      { item: 'ars_nouveau:magebloom_fiber' },
      { item: 'ars_nouveau:magebloom_fiber' },
      { item: 'ars_nouveau:magebloom_fiber' },
      { item: 'hexalia:salt' },
      { item: 'hexalia:salt' },
      { item: 'hexerei:dried_sage' },
      { item: 'hexerei:dried_sage' },
    ],
    output: { id: 'hexerei:infused_fabric', count: 4 },
  }).id('vyx:ni_hexerei_ars_infused_fabric')

  event.custom({
    type: 'hexalia:natures_ritual',
    ritual_kind: 'nature',
    center: { item: 'minecraft:amethyst_shard' },
    energy_cost: 4,
    offerings: [
      { item: 'hexerei:dried_sage' },
      { item: 'hexalia:tree_resin' },
      { item: 'hexalia:salt' },
      { item: 'minecraft:lapis_lazuli' },
    ],
    output: 'ars_nouveau:source_gem',
  }).id('vyx:ni_hexalia_ars_source_gem')

  // --- D. Thaumaturge <-> Occultism (3 recipes) ---
  event.custom({
    type: 'thaumaturge:arcane_workbench_shaped',
    vis: 25,
    crystals: [
      { aspect: 'thaumaturge:ignis', amount: 5 },
      { aspect: 'thaumaturge:terra', amount: 5 },
    ],
    pattern: ['OOO', 'OAO', 'OOO'],
    key: {
      O: { item: 'occultism:otherstone' },
      A: { item: 'thaumaturge:alumentum' },
    },
    result: { count: 8, id: 'occultism:burnt_otherstone' },
  }).id('vyx:ni_thaum_occultism_burnt_otherstone')

  event.custom({
    type: 'thaumaturge:arcane_workbench_shaped',
    vis: 50,
    crystals: [
      { aspect: 'thaumaturge:ordo', amount: 10 },
      { aspect: 'thaumaturge:ignis', amount: 10 },
      { aspect: 'thaumaturge:terra', amount: 10 },
    ],
    pattern: [' I ', 'NSN', ' I '],
    key: {
      I: { item: 'occultism:iesnium_ingot' },
      N: { tag: 'c:ingots/iron' },
      S: { item: 'thaumaturge:salis_mundus' },
    },
    result: { count: 2, id: 'thaumaturge:ingot_thaumium' },
  }).id('vyx:ni_thaum_occultism_thaumium')

  event.custom({
    type: 'thaumaturge:arcane_workbench_shaped',
    vis: 50,
    crystals: [
      { aspect: 'thaumaturge:aer', amount: 10 },
      { aspect: 'thaumaturge:ordo', amount: 10 },
    ],
    pattern: [' E ', 'GDG', ' E '],
    key: {
      E: { item: 'thaumaturge:essentia_crystal' },
      G: { item: 'occultism:spirit_attuned_gem' },
      D: { item: 'minecraft:diamond' },
    },
    result: { count: 1, id: 'occultism:spirit_attuned_crystal' },
  }).id('vyx:ni_thaum_occultism_spirit_crystal')

  // --- E. Ender IO & PneumaticCraft <-> Mekanism & AE2 (6 recipes) ---
  event.custom({
    type: 'enderio:alloy_smelting',
    energy: 4800,
    experience: 0.4,
    inputs: [
      { count: 1, tag: 'c:ingots/iron' },
      { count: 2, item: 'minecraft:redstone' },
      { count: 1, item: 'enderio:conductive_alloy_ingot' },
    ],
    output: { count: 2, id: 'mekanism:alloy_infused' },
  }).id('vyx:ni_eio_mek_alloy_infused')

  event.custom({
    type: 'pneumaticcraft:pressure_chamber',
    pressure: 3.0,
    inputs: [
      { count: 1, item: 'minecraft:end_stone' },
      { count: 1, item: 'enderio:dark_steel_ingot' },
      { count: 1, item: 'pneumaticcraft:ingot_iron_compressed' },
    ],
    results: [{ count: 2, id: 'enderio:end_steel_ingot' }],
  }).id('vyx:ni_pnc_eio_end_steel')

  event.custom({
    type: 'pneumaticcraft:pressure_chamber',
    pressure: 3.5,
    inputs: [
      { count: 1, item: 'ae2:engineering_processor' },
      { count: 1, item: 'pneumaticcraft:empty_pcb' },
      { count: 2, item: 'enderio:conductive_alloy_ingot' },
    ],
    results: [{ count: 2, id: 'pneumaticcraft:printed_circuit_board' }],
  }).id('vyx:ni_pnc_ae2_finished_pcb')

  event.custom({
    type: 'mekanism:combining',
    main_input: { count: 1, tag: 'c:ingots/steel' },
    extra_input: { count: 1, item: 'enderio:dark_steel_ingot' },
    output: { count: 2, id: 'pneumaticcraft:ingot_iron_compressed' },
  }).id('vyx:ni_mek_eio_compressed_iron')

  event.custom({
    type: 'ae2:inscriber',
    mode: 'press',
    ingredients: {
      top: { tag: 'c:plates/plastic' },
      middle: { item: 'ae2:fluix_dust' },
      bottom: { item: 'enderio:conduit_binder_composite' },
    },
    result: { count: 4, id: 'enderio:conduit_binder' },
  }).id('vyx:ni_ae2_eio_conduit_binder')

  event.custom({
    type: 'pneumaticcraft:pressure_chamber',
    pressure: 4.0,
    inputs: [
      { count: 2, item: 'mekanism:hdpe_pellet' },
      { count: 1, tag: 'c:plates/plastic' },
    ],
    results: [{ count: 1, id: 'mekanism:hdpe_sheet' }],
  }).id('vyx:ni_pnc_mek_hdpe_sheet')

  // --- F. Immersive Engineering <-> Create (3 recipes) ---
  // Treated wood by spout filling already exists in the Create jar compat recipes at the same cost, so no duplicate here.
  event.custom({
    type: 'immersiveengineering:arc_furnace',
    input: { tag: 'c:ingots/brass' },
    additives: [
      { item: 'create:electron_tube' },
      { item: 'immersiveengineering:component_electronic' },
    ],
    energy: 51200,
    time: 100,
    results: [{ basePredicate: { item: 'create:precision_mechanism' }, count: 1 }],
  }).id('vyx:ni_ie_create_precision_mechanism')

  event.custom({
    type: 'create:compacting',
    heat_requirement: 'superheated',
    ingredients: [
      { item: 'immersiveengineering:dust_coke' },
      { item: 'immersiveengineering:dust_coke' },
      { item: 'immersiveengineering:dust_coke' },
      { item: 'immersiveengineering:dust_coke' },
      { item: 'create:sturdy_sheet' },
    ],
    results: [{ id: 'immersiveengineering:ingot_hop_graphite', count: 2 }],
  }).id('vyx:ni_create_ie_hop_graphite')

  event.custom({
    type: 'create:mixing',
    heat_requirement: 'heated',
    ingredients: [
      { type: 'neoforge:single', fluid: 'immersiveengineering:phenolic_resin', amount: 250 },
      { item: 'create:cardboard' },
    ],
    results: [{ id: 'pneumaticcraft:plastic', count: 2 }],
  }).id('vyx:ni_create_ie_plastic_mix')

  // --- G. Astral Sorcery <-> Ars Nouveau & AE2 (4 recipes) ---
  event.custom({
    type: 'ars_nouveau:enchanting_apparatus', // uses up the pedestal items, unlike the Imbuement Chamber
    keepNbtOfReagent: false,
    reagent: { tag: 'c:ingots/iron' },
    pedestalItems: [
      { item: 'astralsorcery:stardust' },
      { item: 'astralsorcery:resonating_gem' },
      { item: 'ars_nouveau:source_gem' },
    ],
    result: { count: 2, id: 'astralsorcery:starmetal_ingot' },
    sourceCost: 3000,
  }).id('vyx:ni_astral_ars_starmetal')

  event.custom({
    type: 'astralsorcery:infusion',
    accept_chalice_input: true,
    consume_multiple_fluids: false,
    duration: 150,
    fluid_consumption_chance: 0.05,
    fluid_input: 'astralsorcery:liquid_starlight',
    item_input: { item: 'ae2:charged_certus_quartz_crystal' },
    output: { count: 2, id: 'ae2:fluix_crystal' },
  }).id('vyx:ni_astral_ae2_fluix')

  event.custom({
    type: 'ars_nouveau:enchanting_apparatus',
    keepNbtOfReagent: false,
    reagent: { item: 'ars_nouveau:source_gem_block' },
    pedestalItems: [
      { item: 'astralsorcery:stardust' },
      { item: 'astralsorcery:aquamarine' },
      { item: 'ae2:certus_quartz_crystal' },
      { item: 'ae2:fluix_crystal' },
    ],
    result: { count: 2, id: 'astralsorcery:resonating_gem' },
    sourceCost: 2000,
  }).id('vyx:ni_astral_ars_resonating_gem')

  event.custom({
    type: 'ae2:inscriber',
    mode: 'press',
    ingredients: {
      top: { item: 'astralsorcery:stardust' },
      middle: { item: 'ae2:fluix_crystal' },
      bottom: { item: 'astralsorcery:aquamarine' },
    },
    result: { count: 2, id: 'appliedas:astral_fluix_crystal' },
  }).id('vyx:ni_astral_ae2_aberrant_crystal')

  // --- H. Werewolves + Ice and Fire, Aeronautics + IE, CBC + IE, DivineRPG + Draconic (4 recipes) ---
  event.custom({
    type: 'vampirism:shaped_crafting_weapontable',
    category: 'misc',
    lava: 1,
    pattern: [
      ' S ',
      'PWP',
      ' S ',
    ],
    key: {
      S: { tag: 'vyx:dragon_scales' },
      P: { item: 'werewolves:pelt' },
      W: { item: 'iceandfire:witherbone' },
    },
    result: { count: 2, id: 'werewolves:dark_pelt' },
  }).id('vyx:ni_werewolves_iaf_dark_pelt')

  event.custom({
    type: 'immersiveengineering:arc_furnace',
    input: { item: 'aeronautics:end_stone_powder' },
    additives: [
      { tag: 'c:dusts/aluminum' },
      { item: 'minecraft:ender_pearl' },
    ],
    energy: 51200,
    time: 120,
    results: [{ basePredicate: { item: 'aeronautics:levitite' }, count: 2 }],
  }).id('vyx:ni_aeronautics_ie_levitite')

  event.custom({
    type: 'immersiveengineering:arc_furnace',
    input: { tag: 'c:ingots/steel' },
    additives: [
      { item: 'minecraft:netherite_scrap' },
      { tag: 'c:coal_coke' },
    ],
    energy: 102400,
    time: 160,
    results: [{ basePredicate: { item: 'createbigcannons:nethersteel_ingot' }, count: 4 }],
  }).id('vyx:ni_cbc_ie_nethersteel')

  event.custom({
    type: 'draconicevolution:fusion_crafting',
    catalyst: { item: 'divinerpg:eden_gem' },
    ingredients: [
      { consume: true, ingredient: { item: 'divinerpg:arcanium' } },
      { consume: true, ingredient: { item: 'divinerpg:divine_shards' } },
      { consume: true, ingredient: { item: 'draconicevolution:draconium_dust' } },
      { consume: true, ingredient: { item: 'draconicevolution:draconium_dust' } },
    ],
    result: { count: 4, id: 'draconicevolution:draconium_ingot' },
    techLevel: 'draconium',
    totalEnergy: 100000,
  }).id('vyx:ni_divinerpg_draconic_draconium')

  // --- I. New connections (2nd review pass): pairs that had no recipe yet ---
  // Ad Astra/Stellaris space metal replaces infused alloy as the base for Mekanism reinforced alloy.
  event.custom({
    type: 'mekanism:metallurgic_infusing',
    item_input: { tag: 'c:ingots/desh', count: 1 },
    chemical_input: { tag: 'mekanism:diamond', amount: 20 },
    output: { id: 'mekanism:alloy_reinforced', count: 1 },
    per_tick_usage: false,
  }).id('vyx:ni_mek_adastra_reinforced_alloy')

  // Ars source powers Iron's arcane essence, the same rate as the Create filling route.
  event.custom({
    type: 'ars_nouveau:enchanting_apparatus',
    keepNbtOfReagent: false,
    reagent: { item: 'ars_nouveau:source_gem' },
    pedestalItems: [
      { item: 'minecraft:amethyst_shard' },
      { item: 'minecraft:amethyst_shard' },
      { item: 'astralsorcery:stardust' },
      { item: 'ars_nouveau:magebloom_fiber' },
    ],
    result: { count: 2, id: 'irons_spellbooks:arcane_essence' },
    sourceCost: 1000,
  }).id('vyx:ni_ars_irons_arcane_essence')

  // EvilCraft blood lifts pure blood one tier, for players already running a blood infuser.
  event.custom({
    type: 'evilcraft:blood_infuser',
    input_item: { item: 'vampirism:pure_blood_1' },
    input_fluid: { id: 'evilcraft:blood', amount: 4000 },
    output_item: { id: 'vampirism:pure_blood_2', count: 1 },
    duration: 600,
    xp: 3,
    tier: 3,
  }).id('vyx:ni_evilcraft_vampirism_pure_blood_2')

  // Immersive Engineering steel tempers obsidian into Mekanism refined obsidian.
  event.custom({
    type: 'immersiveengineering:arc_furnace',
    input: { item: 'minecraft:obsidian' },
    additives: [
      { tag: 'c:ingots/steel' },
      { tag: 'c:dusts/diamond' },
    ],
    energy: 51200,
    time: 100,
    results: [{ basePredicate: { item: 'mekanism:ingot_refined_obsidian' }, count: 1 }],
  }).id('vyx:ni_ie_mek_refined_obsidian')

  // A Create spout fills the blood bottle the Vampirism altar normally fills by hand.
  event.custom({
    type: 'create:filling',
    ingredients: [
      { item: 'minecraft:glass_bottle' },
      { type: 'neoforge:single', fluid: 'vampirism:blood', amount: 250 },
    ],
    results: [{ id: 'vampirism:vampire_blood_bottle' }],
  }).id('vyx:ni_create_vampirism_blood_bottle')

  // Hexerei herbs brew Malum wicked spirits for players who hunt with herbs instead of a harvester.
  event.custom({
    type: 'hexerei:mixingcauldron',
    fluid: { id: 'minecraft:water', amount: 500 },
    heatRequirement: 'heated',
    ingredients: [
      { item: 'hexerei:dried_belladonna_flowers' },
      { item: 'hexerei:dried_belladonna_flowers' },
      { item: 'hexerei:dried_sage' },
      { item: 'hexerei:dried_sage' },
      { item: 'hexerei:dried_mugwort_leaves' },
      { item: 'hexerei:dried_mugwort_leaves' },
      { item: 'hexalia:salt' },
      { item: 'minecraft:glowstone_dust' },
    ],
    output: { id: 'malum:wicked_spirit', count: 2 },
  }).id('vyx:ni_hexerei_malum_wicked_spirit')
})
