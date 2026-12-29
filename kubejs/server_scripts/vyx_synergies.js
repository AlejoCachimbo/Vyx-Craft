// Vyx-Craft Cross-Mod Synergy Accelerators (All 12 Playstyles)
// GOLDEN RULE: Never delete base solo mod recipes here! Every recipe below is
// an OPTIONAL shortcut (2x yield, skipped intermediates, or deterministic
// RNG bypass) that rewards combining mods within or across lanes.

ServerEvents.recipes(event => {
  // =========================================================================
  // TECH LANE ACCELERATORS (Artificer / Industrial Governor / Mecha Warlord)
  // =========================================================================

  // Create -> AE2: Precision Mechanism accelerates Processor & Controller output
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

  // Create + Powah -> Oritech: 2x Machine Core 2 shortcut
  event.shaped('2x oritech:machine_core_2', [
    ' B ',
    'ECE',
    ' B ',
  ], {
    B: 'create:brass_casing',
    E: 'powah:steel_energized',
    C: 'oritech:machine_core_1',
  }).id('vyx:syn_create_powah_oritech_core')

  // Sophisticated Storage + Pipez -> AE2: 2x Storage Bus
  event.shapeless('2x ae2:storage_bus', [
    'sophisticatedstorage:upgrade_base',
    'pipez:improved_upgrade',
    'ae2:fluix_crystal',
  ]).id('vyx:syn_soph_pipez_ae2_bus')

  // Any Tech T3 + Powah Ender Core -> 2x Tesseract
  event.shaped('2x tesseract:tesseract', [
    'OTO',
    'TET',
    'OTO',
  ], {
    O: 'minecraft:obsidian',
    T: '#vyx:tech_t3',
    E: 'powah:ender_core',
  }).id('vyx:syn_tech_tesseract_2x')

  // AE2 + Oritech -> HNN Prediction Matrix 4x burst
  event.shapeless('4x hostilenetworks:prediction_matrix', [
    'ae2:fluix_crystal',
    'oritech:biosteel_ingot',
    'minecraft:glass_pane',
  ]).id('vyx:syn_ae2_oritech_hnn_matrix')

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

  // Wizardry T2 + Blank Rune -> 2x Upgrade Orb
  event.shaped('2x irons_spellbooks:upgrade_orb', [
    ' W ',
    'WRW',
    ' W ',
  ], {
    W: '#vyx:wizardry_t2',
    R: 'irons_spellbooks:blank_rune',
  }).id('vyx:syn_wizardry_upgrade_orb_2x')

  // Ars + Thaumaturge -> 2x Apothic Endshelf / Sculkshelf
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

  // EvilCraft + Malum -> 2x Wicked & Arcane Spirits
  event.shapeless('2x malum:wicked_spirit', [
    'evilcraft:dark_gem_crushed',
    'evilcraft:condensed_blood',
    'malum:hex_ash',
  ]).id('vyx:syn_evilcraft_malum_spirits')

  // EvilCraft + Malum + Occultism -> Deterministic Eternal Stella shortcut
  event.shaped('forbidden_arcanus:eternal_stella', [
    'IMI',
    'PDP',
    'AMA',
  ], {
    I: 'occultism:iesnium_ingot',
    M: 'malum:malignant_pewter_ingot',
    P: 'evilcraft:dark_power_gem',
    D: 'forbidden_arcanus:stellarite_piece',
    A: 'forbidden_arcanus:aureal_bottle',
  }).id('vyx:syn_dark_eternal_stella')

  // Malum + Occultism -> 2x Afrit Essence shortcut
  event.shapeless('2x occultism:afrit_essence', [
    'malum:infernal_spirit',
    'malum:hallowed_gold_ingot',
    'occultism:spirit_attuned_gem',
    'minecraft:blaze_rod',
  ]).id('vyx:syn_malum_occultism_afrit')

  // =========================================================================
  // BRUISER & COLONY ACCELERATORS (Warlord / Spellblade / Sky-Captain / Colonies)
  // =========================================================================

  // Boss Trophies / Bruiser T2 -> 2x Apotheosis Sigil of Socketing & Gem Dust
  event.shapeless('2x apotheosis:sigil_of_socketing', [
    '#vyx:bruiser_t2',
    'apotheosis:gem_dust',
    'minecraft:amethyst_shard',
  ]).id('vyx:syn_bruiser_sigil_socketing')

  event.shapeless('8x apotheosis:gem_dust', [
    '#vyx:bruiser_t1',
    'minecraft:amethyst_shard',
  ]).id('vyx:syn_bruiser_gem_dust')

  // Silent Gear + Wizardry/Bruiser -> Deterministic Simply Swords Runic Tablet
  event.shaped('simplyswords:runic_tablet', [
    'SAS',
    'ADA',
    'SAS',
  ], {
    S: 'minecraft:deepslate',
    A: '#vyx:bruiser_t2',
    D: 'minecraft:diamond',
  }).id('vyx:syn_bruiser_runic_tablet')

  // MineColonies Ancient Tome + Wizardry -> 4x Arcane Essence + Epic Ink
  event.shapeless('2x irons_spellbooks:epic_ink', [
    'minecolonies:ancienttome',
    '#vyx:wizardry_t1',
    'minecraft:ink_sac',
  ]).id('vyx:syn_colony_wizardry_ink')

  // MineColonies Ancient Tome + Dark Magic -> 2x Occultism Spirit Attuned Gem
  event.shapeless('4x occultism:spirit_attuned_gem', [
    'minecolonies:ancienttome',
    '#vyx:dark_t1',
    'minecraft:diamond',
  ]).id('vyx:syn_colony_dark_spirit_gem')

  // =========================================================================
  // HYBRID CROSS-LANE ACCELERATORS (Magic+Tech, Dark+Tech, Mecha, Sky-Captain)
  // =========================================================================

  // Techno-Arcanist: Wizardry + Tech -> 2x Ars Énergistique Source Acceptor & Fluix
  event.shaped('2x arseng:source_acceptor', [
    'WTW',
    'TCT',
    'WTW',
  ], {
    W: '#vyx:wizardry_t2',
    T: '#vyx:tech_t2',
    C: 'ae2:fluix_pearl',
  }).id('vyx:syn_magitek_source_acceptor')

  // Soulforge Mechanist: Dark T3 + Tech T2 -> 2x Oritech Machine Core 4
  event.shaped('2x oritech:machine_core_4', [
    ' D ',
    'TCT',
    ' D ',
  ], {
    D: '#vyx:dark_t3',
    T: '#vyx:tech_t2',
    C: 'oritech:machine_core_2',
  }).id('vyx:syn_soulforge_oritech_core4')

  // Soulforge Mechanist: Dark + Tech -> 4x HNN Prediction Matrix
  event.shapeless('4x hostilenetworks:prediction_matrix', [
    'evilcraft:condensed_blood',
    'malum:wicked_spirit',
    'minecraft:iron_ingot',
    'minecraft:glass_pane',
  ]).id('vyx:syn_soulforge_hnn_matrix')

  // Mecha Warlord: Tech T3 + Bruiser T2 -> 2x Oritech Exo Chestplate Catalyst / Enderic Compound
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
    'RTR',
    'IRI',
  ], {
    I: 'minecraft:iron_ingot',
    R: '#vyx:realm_t2',
    T: '#vyx:tech_t1',
  }).id('vyx:syn_skycaptain_hull_2x')

  // Waystones + Powah -> 2x Warp Stone
  event.shaped('2x waystones:warp_stone', [
    ' E ',
    'EAE',
    ' E ',
  ], {
    E: 'powah:ender_core',
    A: 'minecraft:amethyst_shard',
  }).id('vyx:syn_powah_warp_stone_2x')

  // Endgame Convergence (Any 2 Tier 4 Domains -> 2x Stellaris Rocket Engine)
  event.shaped('2x stellaris:rocket_engine', [
    'STS',
    'RCR',
    'S S',
  ], {
    S: 'stellaris:steel_ingot',
    T: '#vyx:tech_t4',
    R: '#vyx:realm_t4',
    C: '#vyx:tier_4_catalyst',
  }).id('vyx:syn_convergence_rocket_engine_2x')
})
