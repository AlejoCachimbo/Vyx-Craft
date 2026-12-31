// Vyx-Craft Cross-Mod Synergy Accelerators (All 12 Playstyles)
// These optional recipes support batch production and deterministic crafting
// that rewards combining sibling mods while still honoring realm & boss gates.

ServerEvents.recipes(event => {
  // =========================================================================
  // TECH LANE ACCELERATORS (Artificer / Industrial Governor / Mecha Warlord)
  // =========================================================================

  // Create -> AE2: Precision Mechanism stamps 2x Processors
  event.shapeless('2x ae2:logic_processor', [
    'create:precision_mechanism',
    'minecraft:gold_ingot',
    'minecraft:redstone',
  ]).id('vyx:syn_create_ae2_logic')

  event.shapeless('2x ae2:calculation_processor', [
    'create:precision_mechanism',
    'ae2:certus_quartz_crystal',
    'minecraft:redstone',
  ]).id('vyx:syn_create_ae2_calc')

  event.shapeless('2x ae2:engineering_processor', [
    'create:precision_mechanism',
    'minecraft:diamond',
    'minecraft:redstone',
  ]).id('vyx:syn_create_ae2_eng')

  // Create + Powah + Boss T1 -> Oritech: 2x Machine Core 2 shortcut
  event.shaped('2x oritech:machine_core_2', [
    ' B ',
    'ECE',
    ' K ',
  ], {
    B: 'create:brass_casing',
    E: 'powah:steel_energized',
    C: 'oritech:machine_core_1',
    K: '#vyx:boss_t1',
  }).id('vyx:syn_create_powah_oritech_core')

  // Sophisticated Storage + Pipez -> AE2: 2x Storage Bus
  event.shapeless('2x ae2:storage_bus', [
    'sophisticatedstorage:upgrade_base',
    'pipez:improved_upgrade',
    'ae2:fluix_crystal',
  ]).id('vyx:syn_soph_pipez_ae2_bus')

  // Any Tech T3 + Powah Ender Core + Enderscape Nebulite -> 2x Tesseract
  event.shaped('2x tesseract:tesseract', [
    'NTN',
    'AEC',
    'NTN',
  ], {
    N: 'enderscape:nebulite',
    T: '#vyx:tech_t3',
    A: 'ae2:engineering_processor',
    E: 'powah:ender_core',
    C: '#vyx:tier_3_catalyst',
  }).id('vyx:syn_tech_tesseract_2x')

  // AE2 + Oritech + Undergarden -> HNN Prediction Matrix 8x burst
  event.shapeless('8x hostilenetworks:prediction_matrix', [
    'ae2:fluix_crystal',
    'oritech:biosteel_ingot',
    'undergarden:cloggrum_ingot',
    '#vyx:tier_2_catalyst',
    'minecraft:glass_pane',
  ]).id('vyx:syn_ae2_oritech_hnn_matrix')

  // Create + Powah + Mekanism -> 2x Mekanism Steel Casing
  event.shaped('2x mekanism:steel_casing', [
    'SBP',
    'SOS',
    'PBS',
  ], {
    S: '#c:ingots/steel',
    B: 'create:brass_casing',
    P: 'powah:dielectric_casing',
    O: '#c:ingots/osmium',
  }).id('vyx:syn_create_powah_mek_steel_casing')

  // AE2 + Mekanism (Applied Mekanistics) -> 2x Chemical Cell Housing
  event.shapeless('2x appmek:chemical_cell_housing', [
    'ae2:item_cell_housing',
    'mekanism:alloy_infused',
    '#c:ingots/osmium',
  ]).id('vyx:syn_ae2_mek_chemical_housing')

  // Oritech + Mekanism -> 2x Reinforced Alloy
  event.shapeless('2x mekanism:alloy_reinforced', [
    'oritech:biosteel_ingot',
    'mekanism:alloy_infused',
    'minecraft:diamond',
  ]).id('vyx:syn_oritech_mek_reinforced_alloy')

  // =========================================================================
  // WIZARDRY LANE ACCELERATORS (Grand Archmage / Arcane Citadel / Techno-Arcanist)
  // =========================================================================

  // Ars Nouveau + Thaumaturge -> 4x Iron's Arcane Essence (skips salvage RNG)
  event.shapeless('4x irons_spellbooks:arcane_essence', [
    'ars_nouveau:source_gem',
    'thaumaturge:essentia_crystal',
  ]).id('vyx:syn_ars_thaum_arcane_essence')

  // Ars + Thaumaturge -> Deterministic Epic & Legendary Ink
  event.shapeless('2x irons_spellbooks:epic_ink', [
    'ars_nouveau:magebloom_fiber',
    'thaumaturge:ingot_thaumium',
    'minecraft:ink_sac',
    'irons_spellbooks:arcane_essence',
  ]).id('vyx:syn_ars_thaum_epic_ink')

  event.shapeless('2x irons_spellbooks:legendary_ink', [
    'ars_nouveau:wilden_tribute',
    'thaumaturge:ingot_void',
    'irons_spellbooks:epic_ink',
  ]).id('vyx:syn_ars_thaum_legendary_ink')

  // Wizardry T2 + Deep Aether Skyjade + Blank Rune -> 2x Upgrade Orb
  event.shaped('2x irons_spellbooks:upgrade_orb', [
    ' S ',
    'WRW',
    ' M ',
  ], {
    S: 'deep_aether:skyjade',
    W: '#vyx:wizardry_t2',
    R: 'irons_spellbooks:blank_rune',
    M: 'aether:victory_medal',
  }).id('vyx:syn_wizardry_upgrade_orb_2x')

  // Ars + Thaumaturge -> 2x Apothic Endshelf
  event.shaped('2x apothic_enchanting:endshelf', [
    'ATA',
    'SBS',
    'ATA',
  ], {
    A: 'ars_nouveau:source_gem',
    T: 'thaumaturge:ingot_thaumium',
    S: 'minecraft:end_stone_bricks',
    B: 'minecraft:bookshelf',
  }).id('vyx:syn_wizardry_apothic_endshelf')

  // =========================================================================
  // DARK MAGIC LANE ACCELERATORS (Dread Occultist / Sanguine Cult / Soulforge)
  // =========================================================================

  // EvilCraft + Malum -> 2x Wicked Spirits
  event.shapeless('2x malum:wicked_spirit', [
    'evilcraft:dark_gem_crushed',
    'evilcraft:condensed_blood',
    'malum:hex_ash',
  ]).id('vyx:syn_evilcraft_malum_spirits')

  // EvilCraft + Malum + Occultism + Otherside Echo -> alternate Eternal Stella recipe (max stack 1)
  event.shaped('forbidden_arcanus:eternal_stella', [
    'IMI',
    'PDP',
    'AEH',
  ], {
    I: 'occultism:iesnium_ingot',
    M: 'malum:malignant_pewter_ingot',
    P: 'evilcraft:dark_power_gem',
    D: 'forbidden_arcanus:stellarite_piece',
    A: 'forbidden_arcanus:aureal_bottle',
    E: 'deeperdarker:reinforced_echo_shard',
    H: 'deeperdarker:heart_of_the_deep',
  }).id('vyx:syn_dark_eternal_stella')

  // Malum + Occultism -> 2x Afrit Essence shortcut
  event.shapeless('2x occultism:afrit_essence', [
    'malum:infernal_spirit',
    'malum:hallowed_gold_ingot',
    'occultism:spirit_attuned_gem',
    'minecraft:blaze_rod',
  ]).id('vyx:syn_malum_occultism_afrit')

  // EvilCraft + Malum + Neo Vitae -> 2x Tabula Robur (Reinforced Slate)
  event.shapeless('2x neovitae:tabula_robur', [
    'neovitae:tabula_rasa',
    'evilcraft:condensed_blood',
    'malum:wicked_spirit',
  ]).id('vyx:syn_evilcraft_malum_tabula_robur')

  // Occultism + Neo Vitae -> 2x Rune of Sacrifice
  event.shapeless('2x neovitae:rune_sacrifice', [
    'occultism:spirit_attuned_gem',
    'neovitae:rune_blank',
    'neovitae:tabula_robur',
  ]).id('vyx:syn_occultism_neovitae_rune_sacrifice')

  // Malum + EvilCraft -> 4x Corail Tombstone Grave's Dust (renewable dark-magic path)
  event.shapeless('4x tombstone:grave_dust', [
    'malum:wicked_spirit',
    'evilcraft:dark_gem_crushed',
    'minecraft:bone_meal',
    'minecraft:soul_sand',
  ]).id('vyx:syn_dark_tombstone_grave_dust')

  // Dark Magic T1 + Grave's Dust -> Deterministic Essence of Undeath (skips undead drop RNG)
  event.shaped('tombstone:essence_of_undeath', [
    'GDG',
    'BCR',
    'GDG',
  ], {
    G: 'tombstone:grave_dust',
    D: '#vyx:dark_t1',
    B: 'minecraft:bone',
    C: '#vyx:tier_1_catalyst',
    R: 'minecraft:rotten_flesh',
  }).id('vyx:syn_dark_tombstone_essence_of_undeath')

  // =========================================================================
  // BRUISER & COLONY ACCELERATORS (Warlord / Spellblade / Sky-Captain / Colonies)
  // =========================================================================

  // Silent Gear alloys (exclude the output from its own ingredients) -> 2x Apotheosis Sigil of Socketing & 8x Gem Dust
  event.shapeless('2x apotheosis:sigil_of_socketing', [
    'silentgear:crimson_steel_ingot',
    'apotheosis:gem_dust',
    'minecraft:amethyst_shard',
  ]).id('vyx:syn_bruiser_sigil_socketing')

  event.shapeless('8x apotheosis:gem_dust', [
    'silentgear:crimson_iron_ingot',
    'minecraft:amethyst_shard',
  ]).id('vyx:syn_bruiser_gem_dust')

  // Silent Gear + Undergarden Froststeel + Bruiser -> 2x Simply Swords Runic Tablet
  event.shaped('2x simplyswords:runic_tablet', [
    'FSF',
    'ADA',
    'FCF',
  ], {
    F: 'undergarden:froststeel_ingot',
    S: 'apotheosis:sigil_of_socketing',
    C: '#vyx:tier_2_catalyst',
    A: '#vyx:bruiser_t2',
    D: 'minecraft:diamond',
  }).id('vyx:syn_bruiser_runic_tablet')

  // MineColonies Ancient Tome + Wizardry -> 2x Epic Ink
  event.shapeless('2x irons_spellbooks:epic_ink', [
    'minecolonies:ancienttome',
    '#vyx:wizardry_t1',
    'minecraft:ink_sac',
  ]).id('vyx:syn_colony_wizardry_ink')

  // MineColonies Ancient Tome + Dark Magic -> 4x Occultism Spirit Attuned Gem
  // Dark token is a fixed item, not #vyx:dark_t1: that tag contains the output
  // itself, which would let 1 gem + tome + diamond multiply into 4 gems.
  event.shapeless('4x occultism:spirit_attuned_gem', [
    'minecolonies:ancienttome',
    'evilcraft:dark_gem',
    'minecraft:diamond',
  ]).id('vyx:syn_colony_dark_spirit_gem')

  // =========================================================================
  // HYBRID CROSS-LANE ACCELERATORS (Magic+Tech, Dark+Tech, Mecha, Sky-Captain)
  // =========================================================================

  // Techno-Arcanist: Wizardry + Tech + Eternal Starlight -> 2x Ars Energistique Source Acceptor
  event.shaped('2x arseng:source_acceptor', [
    'WTW',
    'SCS',
    'WTW',
  ], {
    W: '#vyx:wizardry_t2',
    T: '#vyx:tech_t2',
    S: 'eternal_starlight:thermal_springstone',
    C: 'ae2:fluix_pearl',
  }).id('vyx:syn_magitek_source_acceptor')

  // Soulforge Mechanist: Dark T3 + Tech T2 + Undergarden -> 2x Oritech Machine Core 4
  event.shaped('2x oritech:machine_core_4', [
    ' B ',
    'TCT',
    'FUD',
  ], {
    D: '#vyx:dark_t3',
    F: 'undergarden:forgotten_ingot',
    B: '#vyx:boss_t2',
    T: '#vyx:tech_t2',
    C: 'oritech:machine_core_2',
    U: 'undergarden:utherium_crystal',
  }).id('vyx:syn_soulforge_oritech_core4')

  // Soulforge Mechanist: Dark + Undergarden -> 8x HNN Prediction Matrix
  event.shapeless('8x hostilenetworks:prediction_matrix', [
    'evilcraft:condensed_blood',
    'malum:wicked_spirit',
    'undergarden:cloggrum_ingot',
    '#vyx:tier_2_catalyst',
    'minecraft:glass_pane',
  ]).id('vyx:syn_soulforge_hnn_matrix')

  // Mecha Warlord: Tech T2 + Bruiser T2 -> 3x Oritech Enderic Compound
  event.shapeless('3x oritech:enderic_compound', [
    '#vyx:tech_t2',
    '#vyx:bruiser_t2',
    'minecraft:ender_pearl',
  ]).id('vyx:syn_mecha_enderic_compound')

  // Sky-Captain: Create / Tech T1 -> 2x Immersive Aircraft Engine & Hull Reinforcement
  event.shaped('2x immersive_aircraft:engine', [
    'PPP',
    'TBT',
    'PPP',
  ], {
    P: 'minecraft:iron_ingot',
    T: '#vyx:tech_t1',
    B: 'immersive_aircraft:boiler',
  }).id('vyx:syn_skycaptain_engine_2x')

  event.shaped('2x immersive_aircraft:hull_reinforcement', [
    'IRI',
    'BTB',
    'IRI',
  ], {
    I: 'minecraft:iron_ingot',
    R: 'aether:zanite_gemstone',
    B: 'deep_aether:bio_crystal',
    T: '#vyx:tech_t1',
  }).id('vyx:syn_skycaptain_hull_2x')

  // Warp Stones have a stack limit of one. Use one core per stone.
  event.shaped('waystones:warp_stone', [
    ' A ',
    'AEA',
    ' A ',
  ], {
    E: 'powah:ender_core',
    A: 'minecraft:amethyst_shard',
  }).id('vyx:syn_powah_warp_stone')

  // Endgame Convergence (Any Tier 4 Tech + Realm + Catalyst -> 2x Stellaris Rocket Engine)
  event.shaped('2x stellaris:rocket_engine', [
    'STS',
    'RCR',
    'S S',
  ], {
    S: '#c:ingots/steel',
    T: '#vyx:tech_t4',
    R: '#vyx:realm_t4',
    C: '#vyx:tier_4_catalyst',
  }).id('vyx:syn_convergence_rocket_engine_2x')
})
