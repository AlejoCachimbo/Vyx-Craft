// Vyx-Craft Grand Cross-Mod Integrations (NeoForge 1.21.1 · KubeJS 7 · Create 6)
// Deeply interconnects Tech, Magic, Dark Arts, RPG/Forging, Exploration, Colony, and Space
// with rewarding automation & multi-mod shortcuts while strictly preserving every Tier 2-5
// dimension & boss progression gate from vyx_intertwined_recipes.js and vyx_dimension_gates.js.
// Solo/single-discipline players are never soft-locked: every recipe here is an additive shortcut.

ServerEvents.tags('item', function (event) {
  // Unified Ice & Fire dragon scale tag (all 12 natural dragon scale variants)
  event.add('vyx:dragon_scales', [
    'iceandfire:dragonscales_red',
    'iceandfire:dragonscales_green',
    'iceandfire:dragonscales_bronze',
    'iceandfire:dragonscales_gray',
    'iceandfire:dragonscales_blue',
    'iceandfire:dragonscales_white',
    'iceandfire:dragonscales_sapphire',
    'iceandfire:dragonscales_silver',
    'iceandfire:dragonscales_electric',
    'iceandfire:dragonscales_amethyst',
    'iceandfire:dragonscales_copper',
    'iceandfire:dragonscales_black',
  ])
})

ServerEvents.recipes(function (event) {
  // =========================================================================
  // PILLAR 1: CREATE + TECH AUTOMATION BRIDGES (17 Recipes)
  // Create / Create Crafts & Additions <-> Powah / Oritech / Mekanism / AE2 / AppMek
  // =========================================================================

  // 1. Brass + Electrum -> Batch Powah Energized Steel via Heated Create Mixing
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'heated',
    ingredients: [
      { item: 'create:brass_ingot' },
      { item: 'createaddition:electrum_ingot' },
      { item: 'minecraft:redstone' },
    ],
    results: [
      { id: 'powah:steel_energized', count: 3 },
    ],
  }).id('vyx:gi_cca_electrum_brass_energized')

  // 2. Create Additions Biomass -> Bulk Powah Dielectric Paste via Create Mixing
  event.custom({
    type: 'create:mixing',
    ingredients: [
      { item: 'createaddition:biomass' },
      { item: 'minecraft:coal' },
      { item: 'minecraft:clay_ball' },
    ],
    results: [
      { id: 'powah:dielectric_paste', count: 16 },
    ],
  }).id('vyx:gi_cca_powah_dielectric_paste')

  // 3. Create Additions Capacitor + Copper Wire -> 2x Powah Basic Capacitor
  event.shaped('2x powah:capacitor_basic', [
    ' P ',
    'WCW',
    ' P ',
  ], {
    P: 'powah:dielectric_paste',
    W: 'createaddition:copper_wire',
    C: 'createaddition:capacitor',
  }).id('vyx:gi_cca_powah_capacitor_basic')

  // 4. Create Additions Iron Rod + Copper Wire -> 2x Oritech Magnetic Coil via Deploying
  event.custom({
    type: 'create:deploying',
    ingredients: [
      { item: 'createaddition:iron_rod' },
      { item: 'createaddition:copper_wire' },
    ],
    results: [
      { id: 'oritech:magnetic_coil', count: 2 },
    ],
  }).id('vyx:gi_cca_oritech_magnetic_coil')

  // 5. Create Additions Electric Motor + Spool -> 2x Oritech Motor
  event.shaped('2x oritech:motor', [
    'SCS',
    'OMO',
    'SPS',
  ], {
    S: '#c:ingots/steel',
    C: 'createaddition:copper_spool',
    O: 'oritech:magnetic_coil',
    M: 'createaddition:electric_motor',
    P: 'create:brass_sheet',
  }).id('vyx:gi_cca_oritech_motor')

  // 6. Create Heated Mixing -> 2x Powah Blazing Crystal
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'heated',
    ingredients: [
      { item: 'minecraft:blaze_powder' },
      { item: 'minecraft:blaze_powder' },
      { item: 'create:cinder_flour' },
      { item: 'powah:dielectric_paste' },
    ],
    results: [
      { id: 'powah:crystal_blazing', count: 2 },
    ],
  }).id('vyx:gi_create_powah_blazing')

  // 7. Create Superheated Mixing -> 3x Powah Niotic Crystal (honors Eternal Starlight + Tech T2 gate)
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'superheated',
    ingredients: [
      { item: 'powah:crystal_blazing' },
      { item: 'eternal_starlight:aethersent_ingot' },
      { item: 'minecraft:diamond' },
      { tag: 'vyx:tech_t2' },
    ],
    results: [
      { id: 'powah:crystal_niotic', count: 3 },
    ],
  }).id('vyx:gi_create_powah_niotic')

  // 8. Create Superheated Mixing -> 2x Powah Spirited Crystal (via Niotic + Oritech Fluxite)
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'superheated',
    ingredients: [
      { item: 'powah:crystal_niotic' },
      { item: 'minecraft:emerald' },
      { item: 'oritech:fluxite' },
      { item: 'create:experience_nugget' },
    ],
    results: [
      { id: 'powah:crystal_spirited', count: 2 },
    ],
  }).id('vyx:gi_create_powah_spirited')

  // 9. Create Heated Mixing -> 2x Mekanism Infused Alloy
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'heated',
    ingredients: [
      { item: 'minecraft:iron_ingot' },
      { item: 'create:brass_ingot' },
      { item: 'minecraft:redstone' },
      { item: 'minecraft:redstone' },
    ],
    results: [
      { id: 'mekanism:alloy_infused', count: 2 },
    ],
  }).id('vyx:gi_create_mek_alloy_infused')

  // 10. Create Heated Mixing -> 3x Mekanism Reinforced Alloy (using CCA Diamond Grit)
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'heated',
    ingredients: [
      { item: 'mekanism:alloy_infused' },
      { item: 'mekanism:alloy_infused' },
      { item: 'createaddition:diamond_grit' },
      { item: 'create:precision_mechanism' },
    ],
    results: [
      { id: 'mekanism:alloy_reinforced', count: 3 },
    ],
  }).id('vyx:gi_create_mek_alloy_reinforced')

  // 11. Create Superheated Mixing -> 3x Mekanism Atomic Alloy
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'superheated',
    ingredients: [
      { item: 'mekanism:alloy_reinforced' },
      { item: 'mekanism:alloy_reinforced' },
      { item: 'create:powdered_obsidian' },
      { item: 'create:powdered_obsidian' },
      { item: 'mekanism:dust_refined_obsidian' },
    ],
    results: [
      { id: 'mekanism:alloy_atomic', count: 3 },
    ],
  }).id('vyx:gi_create_mek_alloy_atomic')

  // 12. Create Deploying -> AE2 Printed Silicon (reusable Silicon Press)
  event.custom({
    type: 'create:deploying',
    ingredients: [
      { item: 'ae2:silicon' },
      { item: 'ae2:silicon_press' },
    ],
    keep_held_item: true,
    results: [
      { id: 'ae2:printed_silicon' },
    ],
  }).id('vyx:gi_create_ae2_printed_silicon')

  // 13. Create Deploying -> AE2 Printed Logic Circuit (reusable Logic Press)
  event.custom({
    type: 'create:deploying',
    ingredients: [
      { item: 'minecraft:gold_ingot' },
      { item: 'ae2:logic_processor_press' },
    ],
    keep_held_item: true,
    results: [
      { id: 'ae2:printed_logic_processor' },
    ],
  }).id('vyx:gi_create_ae2_printed_logic')

  // 14. Create Deploying -> AE2 Printed Calculation Circuit (reusable Calculation Press)
  event.custom({
    type: 'create:deploying',
    ingredients: [
      { item: 'ae2:certus_quartz_crystal' },
      { item: 'ae2:calculation_processor_press' },
    ],
    keep_held_item: true,
    results: [
      { id: 'ae2:printed_calculation_processor' },
    ],
  }).id('vyx:gi_create_ae2_printed_calc')

  // 15. Create Deploying -> AE2 Printed Engineering Circuit (reusable Engineering Press)
  event.custom({
    type: 'create:deploying',
    ingredients: [
      { item: 'minecraft:diamond' },
      { item: 'ae2:engineering_processor_press' },
    ],
    keep_held_item: true,
    results: [
      { id: 'ae2:printed_engineering_processor' },
    ],
  }).id('vyx:gi_create_ae2_printed_eng')

  // 16. Applied Mekanistics: AE2 Fluid Cell Housing -> Chemical Cell Housing
  event.shapeless('appmek:chemical_cell_housing', [
    'ae2:fluid_cell_housing',
    'mekanism:ingot_osmium',
    'createaddition:connector',
  ]).id('vyx:gi_appmek_fluid_to_chem_housing')

  // 17. Applied Mekanistics: Chemical Cell Housing -> AE2 Fluid Cell Housing
  event.shapeless('ae2:fluid_cell_housing', [
    'appmek:chemical_cell_housing',
    'minecraft:copper_ingot',
    'create:copper_sheet',
  ]).id('vyx:gi_appmek_chem_to_fluid_housing')

  // =========================================================================
  // PILLAR 2: CREATE + MAGIC & ALCHEMY BRIDGES (15 Recipes)
  // Create <-> Ars Nouveau / Thaumaturge / Iron's Spellbooks / Malum /
  //            EvilCraft / Neo Vitae / Corail Tombstone / Forbidden & Arcanus
  // =========================================================================

  // 18. Create Mixing -> 2x Ars Nouveau Source Gem
  event.custom({
    type: 'create:mixing',
    ingredients: [
      { item: 'minecraft:amethyst_shard' },
      { item: 'minecraft:lapis_lazuli' },
      { item: 'create:experience_nugget' },
    ],
    results: [
      { id: 'ars_nouveau:source_gem', count: 2 },
    ],
  }).id('vyx:gi_create_ars_source_gem')

  // 19. Create Pressing -> 4x Ars Nouveau Magebloom Fiber (automated, same yield as the shapeless craft)
  event.custom({
    type: 'create:pressing',
    ingredients: [
      { item: 'ars_nouveau:magebloom' },
    ],
    results: [
      { id: 'ars_nouveau:magebloom_fiber', count: 4 },
    ],
  }).id('vyx:gi_create_ars_magebloom_fiber')

  // 20. Create Thaumaturgy: Brass + Salis Mundus + Essentia -> 2x Thaumium Ingot
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'heated',
    ingredients: [
      { item: 'create:brass_ingot' },
      { item: 'thaumaturge:salis_mundus' },
      { item: 'thaumaturge:essentia_crystal' },
    ],
    results: [
      { id: 'thaumaturge:ingot_thaumium', count: 2 },
    ],
  }).id('vyx:gi_create_thaum_thaumium')

  // 21. Create Mixing -> 4x Iron's Spellbooks Arcane Essence (unheated alternative to the vanilla superheated mixing recipe)
  event.custom({
    type: 'create:mixing',
    ingredients: [
      { item: 'minecraft:amethyst_shard' },
      { item: 'minecraft:lapis_lazuli' },
      { item: 'create:experience_nugget' },
      { type: 'neoforge:single', fluid: 'minecraft:water', amount: 250 },
    ],
    results: [
      { id: 'irons_spellbooks:arcane_essence', count: 4 },
    ],
  }).id('vyx:gi_create_irons_arcane_essence')

  // 22. Create Heated Mixing -> 2x Iron's Spellbooks Rare Ink
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'heated',
    ingredients: [
      { item: 'irons_spellbooks:uncommon_ink' },
      { item: 'irons_spellbooks:uncommon_ink' },
      { item: 'ars_nouveau:source_gem' },
      { item: 'irons_spellbooks:arcane_essence' },
    ],
    results: [
      { id: 'irons_spellbooks:rare_ink', count: 2 },
    ],
  }).id('vyx:gi_create_irons_rare_ink')

  // 23. Create Haunting -> Malum Hex Ash from Cinder Flour
  event.custom({
    type: 'create:haunting',
    ingredients: [
      { item: 'create:cinder_flour' },
    ],
    results: [
      { id: 'malum:hex_ash', count: 1 },
    ],
  }).id('vyx:gi_create_malum_hex_ash')

  // 24. Create Heated Mixing -> 2x Malum Soul Stained Steel Ingot
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'heated',
    ingredients: [
      { tag: 'c:ingots/steel' },
      { item: 'malum:arcane_spirit' },
      { item: 'malum:wicked_spirit' },
      { item: 'malum:hex_ash' },
    ],
    results: [
      { id: 'malum:soul_stained_steel_ingot', count: 2 },
    ],
  }).id('vyx:gi_create_malum_soul_steel')

  // 25. Create Compacting -> 2x EvilCraft Condensed Blood from Neo Vitae Blood
  event.custom({
    type: 'create:compacting',
    ingredients: [
      { type: 'neoforge:single', fluid: 'neovitae:essentia_vitae_source', amount: 1000 }, // 500 mB each, the same as going back
      { item: 'minecraft:sugar' },
    ],
    results: [
      { id: 'evilcraft:condensed_blood', count: 2 },
    ],
  }).id('vyx:gi_create_evilcraft_condensed_blood')

  // 26. Create Compacting -> 2x EvilCraft Dark Gem from Crushed Dark Gem + Blood
  event.custom({
    type: 'create:compacting',
    ingredients: [
      { item: 'evilcraft:dark_gem_crushed' },
      { item: 'evilcraft:dark_gem_crushed' },
      { item: 'minecraft:coal' },
      { type: 'neoforge:single', fluid: 'evilcraft:blood', amount: 250 },
    ],
    results: [
      { id: 'evilcraft:dark_gem', count: 2 },
    ],
  }).id('vyx:gi_create_evilcraft_dark_gem')

  // 27. Create Spout Filling -> Neo Vitae Tabula Rasa (Blank Slate) via Essentia Vitae
  event.custom({
    type: 'create:filling',
    ingredients: [
      { item: 'minecraft:smooth_stone' },
      { type: 'neoforge:single', fluid: 'neovitae:essentia_vitae_source', amount: 500 },
    ],
    results: [
      { id: 'neovitae:tabula_rasa' },
    ],
  }).id('vyx:gi_create_neovitae_tabula_rasa')

  // 28. Create Spout Filling -> Neo Vitae Tabula Robur (Reinforced Slate) via EvilCraft Blood
  event.custom({
    type: 'create:filling',
    ingredients: [
      { item: 'neovitae:tabula_rasa' },
      { type: 'neoforge:single', fluid: 'evilcraft:blood', amount: 1000 },
    ],
    results: [
      { id: 'neovitae:tabula_robur' },
    ],
  }).id('vyx:gi_create_neovitae_tabula_robur')

  // 29. Create Haunting -> 2x Corail Tombstone Grave's Dust from Bone Meal
  event.custom({
    type: 'create:haunting',
    ingredients: [
      { item: 'minecraft:bone_meal' },
    ],
    results: [
      { id: 'tombstone:grave_dust', count: 2 },
    ],
  }).id('vyx:gi_create_tombstone_grave_dust')

  // 30. Create Deploying -> 2x Corail Tombstone Magic Scroll
  event.custom({
    type: 'create:deploying',
    ingredients: [
      { item: 'minecraft:paper' },
      { item: 'tombstone:grave_dust' },
    ],
    results: [
      { id: 'tombstone:magic_scroll', count: 2 },
    ],
  }).id('vyx:gi_create_tombstone_magic_scroll')

  // 31. Create Mixing -> 4x Forbidden & Arcanus Mundabitur Dust
  event.custom({
    type: 'create:mixing',
    ingredients: [
      { item: 'forbidden_arcanus:arcane_crystal_dust' },
      { item: 'minecraft:redstone' },
      { item: 'minecraft:blaze_powder' },
      { item: 'minecraft:bone_meal' },
      { item: 'create:cinder_flour' },
    ],
    results: [
      { id: 'forbidden_arcanus:mundabitur_dust', count: 4 },
    ],
  }).id('vyx:gi_create_fa_mundabitur_dust')

  // 32. Create Heated Mixing -> Forbidden & Arcanus Deorum Ingot (gold-heavy trade for the vanilla charcoal-heavy recipe)
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'heated',
    ingredients: [
      { item: 'minecraft:gold_ingot' },
      { item: 'minecraft:gold_ingot' },
      { item: 'forbidden_arcanus:arcane_crystal_dust' },
      { item: 'forbidden_arcanus:mundabitur_dust' },
    ],
    results: [
      { id: 'forbidden_arcanus:deorum_ingot', count: 1 },
    ],
  }).id('vyx:gi_create_fa_deorum_ingot')

  // =========================================================================
  // PILLAR 3: CROSS-MOD MAGIC CONVERGENCE (10 Recipes)
  // Wizardry (Ars <-> Iron's <-> Thaumaturge <-> Cataclysm Spellbooks)
  // Dark Arts Cycle (EvilCraft <-> Neo Vitae <-> Malum <-> Occultism <-> Tombstone <-> F&A)
  // =========================================================================

  // 33. Ars Nouveau + Iron's Spellbooks -> 2x Thaumaturge Essentia Crystal
  // Yields here and in recipe 34 are deliberately lossy in both directions: converting
  // Source Gem -> Essentia Crystal -> Source Gem must never return more than it cost.
  event.shapeless('2x thaumaturge:essentia_crystal', [
    'ars_nouveau:source_gem',
    'irons_spellbooks:arcane_essence',
    'minecraft:quartz',
  ]).id('vyx:gi_magic_ars_to_thaum_essentia')

  // 34. Thaumaturge -> Ars Nouveau Source Gem
  event.shapeless('ars_nouveau:source_gem', [
    'thaumaturge:essentia_crystal',
    'thaumaturge:essentia_crystal',
    'thaumaturge:salis_mundus',
    'minecraft:amethyst_shard',
  ]).id('vyx:gi_magic_thaum_to_ars_source')

  // 35. Ars Nouveau + Iron's + Thaumaturge -> 2x Spell Parchment
  event.shapeless('2x ars_nouveau:spell_parchment', [
    'ars_nouveau:blank_parchment',
    'irons_spellbooks:arcane_essence',
    'thaumaturge:salis_mundus',
  ]).id('vyx:gi_magic_spell_parchment_bridge')

  // 36. Tri-Wizardry Blank Rune Forging (Ars + Thaumaturge + Iron's -> 3x Blank Rune)
  event.shaped('3x irons_spellbooks:blank_rune', [
    'S A',
    'DTD',
    'A S',
  ], {
    S: 'ars_nouveau:source_gem',
    A: 'irons_spellbooks:arcane_essence',
    D: 'minecraft:deepslate',
    T: 'thaumaturge:ingot_thaumium',
  }).id('vyx:gi_magic_blank_rune_tri_wizard')

  // 37. Cataclysm Spellbooks Technomancy Rune (Iron's + Create + Oritech + Wizardry T2)
  event.shaped('2x cataclysm_spellbooks:technomancy_rune', [
    ' W ',
    'PFB',
    ' W ',
  ], {
    W: '#vyx:wizardry_t2',
    P: 'create:precision_mechanism',
    F: 'oritech:fluxite',
    B: 'irons_spellbooks:blank_rune',
  }).id('vyx:gi_magic_cataclysm_techno_rune')

  // 38. Dark Arts Cycle: Blood + Spirit + Arcane Dust -> 2x Forbidden & Arcanus Aureal Bottle
  event.shapeless('2x forbidden_arcanus:aureal_bottle', [
    'evilcraft:condensed_blood',
    'forbidden_arcanus:arcane_crystal_dust',
    'malum:arcane_spirit',
    'minecraft:glass_bottle',
  ]).id('vyx:gi_dark_blood_to_aureal')

  // 39. Dark Arts Cycle: Aureal + Grave's Dust -> 4x Occultism Spirit Attuned Gem
  event.shapeless('4x occultism:spirit_attuned_gem', [
    'forbidden_arcanus:aureal_bottle',
    'tombstone:grave_dust',
    'minecraft:diamond',
  ]).id('vyx:gi_dark_aureal_to_spirit_gem')

  // 40. Dark Arts Cycle: Occultism + Malum + EvilCraft + Neo Vitae -> 2x Raw Demonite
  event.shaped('2x neovitae:raw_demonite', [
    ' S ',
    'DTD',
    ' I ',
  ], {
    S: 'occultism:spirit_attuned_gem',
    D: 'evilcraft:dark_gem',
    T: 'neovitae:tabula_robur',
    I: 'malum:infernal_spirit',
  }).id('vyx:gi_dark_spirit_to_demonite')

  // 41. Deterministic Corail Tombstone Impregnated Diamond (Tombstone + Malum + Neo Vitae)
  event.shaped('2x tombstone:impregnated_diamond', [
    ' G ',
    'WDT',
    ' G ',
  ], {
    G: 'tombstone:grave_dust',
    W: 'malum:wicked_spirit',
    D: 'minecraft:diamond',
    T: 'neovitae:tabula_rasa',
  }).id('vyx:gi_dark_impregnated_diamond')

  // 42. The Book of Soulbound needs the Necrotic Core Keystone: see vyx_new_integrations.js.

  // =========================================================================
  // PILLAR 4: RPG, FORGING, DRAGONS & RELICS INTEGRATIONS (11 Recipes)
  // Ice & Fire + Create + Silent Gear + Apotheosis + Simply Swords/Bows + Relics
  // =========================================================================

  // 43. Fire Dragonblood-Infused Silent Gear Crimson Steel (Create Heated Mixing)
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'heated',
    ingredients: [
      { item: 'silentgear:crimson_iron_ingot' },
      { item: 'silentgear:crimson_iron_ingot' },
      { item: 'iceandfire:fire_dragon_blood' },
      { item: 'create:cinder_flour' },
    ],
    results: [
      { id: 'silentgear:crimson_steel_ingot', count: 3 },
    ],
  }).id('vyx:gi_rpg_dragonblood_crimson_steel')

  // 44. Lightning Dragonblood-Infused Silent Gear Azure Electrum (Create Heated Mixing)
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'heated',
    ingredients: [
      { item: 'silentgear:azure_silver_ingot' },
      { item: 'silentgear:azure_silver_ingot' },
      { item: 'iceandfire:lightning_dragon_blood' },
      { item: 'createaddition:electrum_ingot' },
    ],
    results: [
      { id: 'silentgear:azure_electrum_ingot', count: 3 },
    ],
  }).id('vyx:gi_rpg_dragonblood_azure_electrum')

  // 45. Ice & Fire Dragonscales + Dragonbone -> 8x Apotheosis Gem Dust (Create Mixing)
  event.custom({
    type: 'create:mixing',
    ingredients: [
      { tag: 'vyx:dragon_scales' },
      { item: 'iceandfire:dragonbone' },
      { item: 'minecraft:amethyst_shard' },
    ],
    results: [
      { id: 'apotheosis:gem_dust', count: 8 },
    ],
  }).id('vyx:gi_rpg_dragonscales_gem_dust')

  // 46. Dragonbone + Dragonscales + Silent Gear -> 2x Apotheosis Sigil of Enhancement
  event.shaped('2x apotheosis:sigil_of_enhancement', [
    'SDS',
    'GCG',
    'SBS',
  ], {
    S: '#vyx:dragon_scales',
    D: 'iceandfire:dragonbone',
    G: 'apotheosis:gem_dust',
    C: 'silentgear:crimson_steel_ingot',
    B: 'minecraft:amethyst_shard',
  }).id('vyx:gi_rpg_dragonbone_sigil_enhance')

  // 47. Create Superheated Fire Dragonsteel (requires authentic Fire Dragon Blood + Dragon Bone + Boss T2)
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'superheated',
    ingredients: [
      { item: 'minecraft:iron_ingot' },
      { item: 'minecraft:iron_ingot' },
      { item: 'iceandfire:fire_dragon_blood' },
      { item: 'iceandfire:dragonbone' },
      { tag: 'vyx:boss_t2' },
    ],
    results: [
      { id: 'iceandfire:dragonsteel_fire_ingot', count: 2 },
    ],
  }).id('vyx:gi_rpg_dragonsteel_fire_mix')

  // 48. Create Superheated Ice Dragonsteel (requires authentic Ice Dragon Blood + Dragon Bone + Boss T2)
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'superheated',
    ingredients: [
      { item: 'minecraft:iron_ingot' },
      { item: 'minecraft:iron_ingot' },
      { item: 'iceandfire:ice_dragon_blood' },
      { item: 'iceandfire:dragonbone' },
      { tag: 'vyx:boss_t2' },
    ],
    results: [
      { id: 'iceandfire:dragonsteel_ice_ingot', count: 2 },
    ],
  }).id('vyx:gi_rpg_dragonsteel_ice_mix')

  // 49. Create Superheated Lightning Dragonsteel (requires authentic Lightning Dragon Blood + Dragon Bone + Boss T2)
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'superheated',
    ingredients: [
      { item: 'minecraft:iron_ingot' },
      { item: 'minecraft:iron_ingot' },
      { item: 'iceandfire:lightning_dragon_blood' },
      { item: 'iceandfire:dragonbone' },
      { tag: 'vyx:boss_t2' },
    ],
    results: [
      { id: 'iceandfire:dragonsteel_lightning_ingot', count: 2 },
    ],
  }).id('vyx:gi_rpg_dragonsteel_lightning_mix')

  // 50. Cross-Forged Simply Bows Enchanted Bow-String (Ars + Silent Gear + Apotheosis)
  event.shaped('simplybows:upgrades/enchanted_bow_string', [
    'MGS',
    'GCG',
    'SGM',
  ], {
    M: 'ars_nouveau:magebloom_fiber',
    G: 'apotheosis:gem_dust',
    S: 'minecraft:string',
    C: 'silentgear:crimson_steel_ingot',
  }).id('vyx:gi_rpg_simplybows_string')

  // 51. Cross-Forged Simply Bows Reinforced Bow-Frame (Dragonbone + Create + Silent Gear + Apotheosis)
  event.shaped('simplybows:upgrades/reinforced_bow_frame', [
    'DCD',
    'SKS',
    'DCD',
  ], {
    D: 'iceandfire:dragonbone',
    C: 'silentgear:crimson_steel_ingot',
    S: 'create:sturdy_sheet',
    K: 'apotheosis:sigil_of_socketing',
  }).id('vyx:gi_rpg_simplybows_frame')

  // 52. Simply Swords Runic Tablet <-> Simply Bows Chaos Rune Etching
  event.shaped('simplybows:upgrades/rune_etching_chaos', [
    ' B ',
    'ETE',
    ' D ',
  ], {
    B: '#vyx:bruiser_t2',
    E: 'apotheosis:sigil_of_enhancement',
    T: 'simplyswords:runic_tablet',
    D: 'iceandfire:dragonbone',
  }).id('vyx:gi_rpg_simplybows_rune_chaos')

  // 53. Relics XP Bottle Brewing from Boss + Magic/Tech Catalysts (Create Mixing)
  // A relic bottle grants far more XP than a vanilla bottle, so this converts 2 to 2
  // and consumes a real Tier 1 Catalyst plus a boss item instead of multiplying bottles.
  event.custom({
    type: 'create:mixing',
    ingredients: [
      { item: 'minecraft:experience_bottle' },
      { item: 'minecraft:experience_bottle' },
      { item: 'create:experience_nugget' },
      { item: 'create:experience_nugget' },
      { item: 'vyx:tier_1_catalyst' },
      { tag: 'vyx:boss_t1' },
    ],
    results: [
      { id: 'relics:relic_experience_bottle', count: 2 },
    ],
  }).id('vyx:gi_rpg_relic_xp_bottle')

  // =========================================================================
  // PILLAR 5: SANGUINE NETWORKS, ARS ENG, COLONY & SPACE ENDGAME (16 Recipes)
  // Sanguine Networks <-> HNN / Neo Vitae / AE2
  // MineColonies <-> Create / Ars / Occultism / Waystones
  // Stellaris <-> Mekanism / Oritech / Powah / Draconic Evolution / Vyx Catalysts
  // =========================================================================

  // 54. Sanguine Networks Custom Catalyst: EvilCraft Dark Power Gem (2.5x LP, 40 uses)
  event.custom({
    type: 'sanguine_networks:catalyst',
    catalyst: { item: 'evilcraft:dark_power_gem' },
    multiplier: 2.5,
    uses: 40,
  }).id('vyx:gi_sanguine_catalyst_dark_power')

  // 55. Sanguine Networks Custom Catalyst: Vyx Tier 3 Catalyst (3.5x LP, 80 uses)
  event.custom({
    type: 'sanguine_networks:catalyst',
    catalyst: { item: 'vyx:tier_3_catalyst' },
    multiplier: 3.5,
    uses: 80,
  }).id('vyx:gi_sanguine_catalyst_tier3')

  // 56. Sanguine + AE2 + Neo Vitae -> Hostile Neural Networks Blank Data Model (max stack 1)
  event.shaped('hostilenetworks:blank_data_model', [
    'GTG',
    'PCP',
    'GBG',
  ], {
    G: 'minecraft:gold_ingot',
    T: 'neovitae:tabula_robur',
    P: 'ae2:calculation_processor',
    C: 'minecraft:clay_ball',
    B: 'evilcraft:condensed_blood',
  }).id('vyx:gi_sanguine_hnn_blank_model')

  // 57. Ars Energistique: AE2 Item Cell Housing + Ars + Create -> 2x Source Cell Housing
  event.shaped('2x arseng:source_cell_housing', [
    'MSM',
    'BHB',
    'MSM',
  ], {
    M: 'ars_nouveau:magebloom_fiber',
    S: 'ars_nouveau:source_gem',
    B: 'create:brass_sheet',
    H: 'ae2:item_cell_housing',
  }).id('vyx:gi_arseng_source_cell_housing')

  // 58. MineColonies Ancient Tome deterministic cross-craft (Create + Ars + Occultism + Waystones)
  event.shaped('2x minecolonies:ancienttome', [
    'SWS',
    'PBO',
    'SWS',
  ], {
    S: 'ars_nouveau:source_gem',
    W: 'waystones:warp_dust',
    P: 'create:precision_mechanism',
    B: 'minecraft:book',
    O: 'occultism:spirit_attuned_gem',
  }).id('vyx:gi_colony_ancient_tome')

  // 59. MineColonies Supply Camp cross-craft (Create + Waystones + Ars)
  event.shaped('minecolonies:supplycampdeployer', [
    'MWM',
    'CBC',
    'MMM',
  ], {
    M: 'ars_nouveau:magebloom_fiber',
    W: 'waystones:warp_dust',
    C: 'minecraft:chest',
    B: 'create:brass_casing',
  }).id('vyx:gi_colony_supply_camp_bridge')

  // 60. MineColonies Colony Teleportation Scroll batching (Waystones + Ars + Create)
  event.shapeless('4x minecolonies:scroll_tp', [
    'waystones:warp_dust',
    'ars_nouveau:source_gem',
    'minecraft:paper',
    'create:brass_sheet',
  ]).id('vyx:gi_colony_tp_scrolls')

  // 61. Stellaris Rocket Fuel 2x Refining (Stellaris Oil + CCA Biomass Pellet + Oritech Fluxite)
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'superheated',
    ingredients: [
      { type: 'neoforge:single', fluid: 'stellaris:oil', amount: 500 },
      { item: 'createaddition:biomass_pellet' },
      { item: 'oritech:fluxite' },
    ],
    results: [
      { id: 'stellaris:fuel', amount: 500 },
    ],
  }).id('vyx:gi_space_rocket_fuel_mix')

  // 62. Stellaris Heavy Metal 4x Alloying (Steel + Mekanism Refined Obsidian + Oritech Duratium)
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'superheated',
    ingredients: [
      { tag: 'c:ingots/steel' },
      { tag: 'c:ingots/steel' },
      { item: 'mekanism:ingot_refined_obsidian' },
      { item: 'oritech:duratium_ingot' },
    ],
    results: [
      { id: 'stellaris:heavy_metal_ingot', count: 4 },
    ],
  }).id('vyx:gi_space_heavy_metal_mix')

  // 63. Draconic Evolution 2x Draconium Ingot Refinement (Stellaris Desh + Mekanism Atomic Alloy)
  event.custom({
    type: 'create:mixing',
    heat_requirement: 'superheated',
    ingredients: [
      { item: 'draconicevolution:draconium_dust' },
      { item: 'draconicevolution:draconium_dust' },
      { item: 'stellaris:desh_ingot' },
      { item: 'mekanism:alloy_atomic' },
    ],
    results: [
      { id: 'draconicevolution:draconium_ingot', count: 4 },
    ],
  }).id('vyx:gi_space_draconium_refinement')

  // 64. Antimatter-Assisted Wyvern Core (honors Space #vyx:realm_t5 + #vyx:boss_t4 + #vyx:tier_4_catalyst gate)
  event.shaped('draconicevolution:wyvern_core', [
    'RCR',
    'DAD',
    'NBN',
  ], {
    R: '#vyx:realm_t5',
    C: '#vyx:tier_4_catalyst',
    D: 'draconicevolution:draconium_core',
    A: 'mekanism:pellet_antimatter',
    N: 'powah:crystal_nitro',
    B: '#vyx:boss_t4',
  }).id('vyx:gi_space_wyvern_core_antimatter')

  // 65. Multi-Path Tier 1 Catalyst Synthesis (Tech + Wizardry + Dark -> T1 Catalyst)
  event.shapeless('vyx:tier_1_catalyst', [
    '#vyx:tech_t1',
    '#vyx:wizardry_t1',
    '#vyx:dark_t1',
  ]).id('vyx:gi_catalyst_t1_convergence')

  // 66. Multi-Path Tier 2 Catalyst Synthesis (honors #vyx:realm_t1 + #vyx:boss_t1 gate)
  event.shaped('vyx:tier_2_catalyst', [
    'RTR',
    'WDB',
    'KMK',
  ], {
    R: '#vyx:realm_t1',
    T: '#vyx:tech_t1',
    W: '#vyx:wizardry_t1',
    D: 'minecraft:diamond_block',
    B: '#vyx:dark_t1',
    K: '#vyx:boss_t1',
    M: '#vyx:bruiser_t1',
  }).id('vyx:gi_catalyst_t2_convergence')

  // 67. Multi-Path Tier 3 Catalyst Synthesis (honors #vyx:realm_t2 + #vyx:boss_t2 gate)
  event.shaped('vyx:tier_3_catalyst', [
    'RTR',
    'WNB',
    'KMK',
  ], {
    R: '#vyx:realm_t2',
    T: '#vyx:tech_t2',
    W: '#vyx:wizardry_t2',
    N: 'minecraft:netherite_ingot',
    B: '#vyx:dark_t2',
    K: '#vyx:boss_t2',
    M: '#vyx:bruiser_t2',
  }).id('vyx:gi_catalyst_t3_convergence')

  // 68. Multi-Path Tier 4 Catalyst Synthesis (honors #vyx:realm_t3 + #vyx:boss_t3 + T3 Catalyst gate)
  // Center slot is the Tier 3 Catalyst item itself, not the tier_3_catalyst tag:
  // the tag also holds cheap ore items such as fluxite, which must not satisfy this gate.
  event.shaped('vyx:tier_4_catalyst', [
    'RTR',
    'WCB',
    'KMK',
  ], {
    R: '#vyx:realm_t3',
    T: '#vyx:tech_t3',
    W: '#vyx:wizardry_t3',
    C: 'vyx:tier_3_catalyst',
    B: '#vyx:dark_t3',
    K: '#vyx:boss_t3',
    M: '#vyx:bruiser_t3',
  }).id('vyx:gi_catalyst_t4_convergence')

  // 69. Antimatter-Assisted Multi-Path Tier 5 Cosmic Catalyst (honors #vyx:realm_t4 + #vyx:boss_t4 gate)
  event.shaped('vyx:tier_5_catalyst', [
    'RTR',
    'WAB',
    'KMK',
  ], {
    R: '#vyx:realm_t4',
    T: '#vyx:tech_t4',
    W: '#vyx:wizardry_t4',
    A: 'mekanism:pellet_antimatter',
    B: '#vyx:dark_t4',
    K: '#vyx:boss_t4',
    M: '#vyx:bruiser_t4',
  }).id('vyx:gi_catalyst_t5_convergence')
})
