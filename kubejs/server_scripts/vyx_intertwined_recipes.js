// Vyx-Craft Intertwined Mod Crafting & Dimension/Boss-Gated Mod Progression
// Design Rules:
// 1. Every dimension is required for specific mid/late mod milestones (even if skippable for Main Campaign!).
// 2. Mods deeply intertwine across Tech, Wizardry, Dark Magic, Bruiser & Colony.
// 3. Cross-mod slots use tiered domain tags (#vyx:*_t*) so avoiding any one side mod never soft-locks the pack.
// 4. Every event.remove excludes /^vyx:/ so synergy 2x/3x shortcuts in vyx_synergies.js & vyx_remembrances.js remain intact!

ServerEvents.recipes(event => {
  // =========================================================================
  // A. BOSS- & DIMENSION-GATED MOD TIER UPGRADES (10 Core Milestones)
  // =========================================================================

  // 1. Oritech Machine Core 2 (Overworld Boss + Create + Powah)
  event.remove({ output: 'oritech:machine_core_2', not: { id: /^vyx:/ } })
  event.shaped('oritech:machine_core_2', [
    'PBP',
    'ECE',
    'PBP',
  ], {
    P: 'powah:dielectric_casing',
    B: 'create:brass_casing',
    E: '#vyx:boss_t1',
    C: 'oritech:machine_core_1',
  }).id('vyx:intertwined_oritech_core_2')

  // 2. Oritech Machine Core 4 (Undergarden + T2 Boss + Tech T2)
  event.remove({ output: 'oritech:machine_core_4', not: { id: /^vyx:/ } })
  event.shaped('oritech:machine_core_4', [
    'UTU',
    'BCB',
    'FTF',
  ], {
    U: 'undergarden:utherium_crystal',
    F: 'undergarden:forgotten_ingot',
    T: '#vyx:tech_t2',
    B: '#vyx:boss_t2',
    C: 'oritech:machine_core_2',
  }).id('vyx:intertwined_oritech_core_4')

  // 3. Oritech Machine Core 6 (Enderscape + T4 Boss + Tech T3)
  event.remove({ output: 'oritech:machine_core_6', not: { id: /^vyx:/ } })
  event.shaped('oritech:machine_core_6', [
    'NTN',
    'PCP',
    'NBN',
  ], {
    N: 'enderscape:nebulite',
    T: '#vyx:tech_t3',
    P: 'oritech:prometheum_ingot',
    C: 'oritech:machine_core_4',
    B: '#vyx:boss_t4',
  }).id('vyx:intertwined_oritech_core_6')

  // 4. Powah! Ender Core (Twilight Forest Carminite + T2 Boss)
  event.remove({ output: 'powah:ender_core', not: { id: /^vyx:/ } })
  event.shaped('powah:ender_core', [
    'CDC',
    'BEB',
    'CDC',
  ], {
    C: 'twilightforest:carminite',
    D: 'powah:dielectric_casing',
    B: '#vyx:boss_t2',
    E: 'minecraft:ender_eye',
  }).id('vyx:intertwined_powah_ender_core')

  // 5. Powah! Niotic Crystal (Eternal Starlight Aethersent + Tech T2)
  event.remove({ output: 'powah:crystal_niotic', not: { id: /^vyx:/ } })
  event.shaped('2x powah:crystal_niotic', [
    ' A ',
    'BTB',
    ' A ',
  ], {
    A: 'eternal_starlight:aethersent_ingot',
    B: 'powah:crystal_blazing',
    T: '#vyx:tech_t2',
  }).id('vyx:intertwined_powah_niotic')

  // 6. AE2 Quantum Entangled Singularity (Enderscape Nebulite + T3 Boss + Tech T3)
  event.remove({ output: 'ae2:quantum_entangled_singularity', not: { id: /^vyx:/ } })
  event.shaped('2x ae2:quantum_entangled_singularity', [
    'NTN',
    'FBF',
    'NTN',
  ], {
    N: 'enderscape:nebulite',
    T: '#vyx:tech_t3',
    F: 'ae2:fluix_pearl',
    B: '#vyx:boss_t3',
  }).id('vyx:intertwined_ae2_quantum_singularity')

  // 7. Thaumaturge Void Metal Ingot (Eternal Starlight + T2 Boss + Wizardry T2)
  event.remove({ output: 'thaumaturge:ingot_void', not: { id: /^vyx:/ } })
  event.shaped('2x thaumaturge:ingot_void', [
    'AWA',
    'TBT',
    'AWA',
  ], {
    A: 'eternal_starlight:aethersent_ingot',
    W: '#vyx:wizardry_t2',
    T: 'thaumaturge:ingot_thaumium',
    B: '#vyx:boss_t2',
  }).id('vyx:intertwined_thaumaturge_void')

  // 8. Iron's Eldritch Manuscript (The Otherside Echo + T3 Boss + Legendary Ink)
  event.remove({ output: 'irons_spellbooks:eldritch_manuscript', not: { id: /^vyx:/ } })
  event.shaped('irons_spellbooks:eldritch_manuscript', [
    'ERE',
    'IBI',
    'ERE',
  ], {
    E: 'deeperdarker:reinforced_echo_shard',
    R: 'minecraft:paper',
    I: 'irons_spellbooks:legendary_ink',
    B: '#vyx:boss_t3',
  }).id('vyx:intertwined_eldritch_manuscript')

  // 9. Occultism Marid Essence (The Otherside Soul Crystal & Carapace + Dark T3)
  event.remove({ output: 'occultism:marid_essence', not: { id: /^vyx:/ } })
  event.shaped('2x occultism:marid_essence', [
    'SDS',
    'AWA',
    'SDS',
  ], {
    S: 'deeperdarker:soul_crystal',
    D: '#vyx:dark_t3',
    A: 'occultism:afrit_essence',
    W: 'deeperdarker:warden_carapace',
  }).id('vyx:intertwined_occultism_marid')

  // 10. Forbidden & Arcanus Eternal Stella (The Otherside Heart of the Deep + Dark T3)
  event.remove({ output: 'forbidden_arcanus:eternal_stella', not: { id: /^vyx:/ } })
  event.shaped('forbidden_arcanus:eternal_stella', [
    'SDS',
    'EHE',
    'SDS',
  ], {
    S: 'forbidden_arcanus:stellarite_piece',
    D: '#vyx:dark_t3',
    E: 'deeperdarker:reinforced_echo_shard',
    H: 'deeperdarker:heart_of_the_deep',
  }).id('vyx:intertwined_eternal_stella')

  // =========================================================================
  // B. DEEP INTERTWINED CROSS-MOD RECIPES (11 Interlocking Bridges)
  // =========================================================================

  // 11. AE2 Fluix Pearl (Aether Gravitite + Tech T1 + Tier 1 Catalyst)
  event.remove({ output: 'ae2:fluix_pearl', not: { id: /^vyx:/ } })
  event.shaped('2x ae2:fluix_pearl', [
    'FGT',
    'GEG',
    'CGF',
  ], {
    F: 'ae2:fluix_crystal',
    G: 'aether:enchanted_gravitite',
    T: '#vyx:tech_t1',
    C: '#vyx:tier_1_catalyst',
    E: 'minecraft:ender_pearl',
  }).id('vyx:intertwined_ae2_fluix_pearl')

  // 12. Tesseract (Enderscape Nebulite + Powah Ender Core + Tech T3 + Tier 3 Catalyst)
  event.remove({ output: 'tesseract:tesseract', not: { id: /^vyx:/ } })
  event.shaped('tesseract:tesseract', [
    'NTN',
    'ECE',
    'NTN',
  ], {
    N: 'enderscape:nebulite',
    T: '#vyx:tech_t3',
    E: 'powah:ender_core',
    C: '#vyx:tier_3_catalyst',
  }).id('vyx:intertwined_tesseract')

  // 13. Hostile Neural Networks Prediction Matrix (Undergarden Cloggrum + Tech T2 + Tier 2 Catalyst)
  event.remove({ output: 'hostilenetworks:prediction_matrix', not: { id: /^vyx:/ } })
  event.shaped('4x hostilenetworks:prediction_matrix', [
    'CTC',
    'GKG',
    'CTC',
  ], {
    C: 'undergarden:cloggrum_ingot',
    T: '#vyx:tech_t2',
    G: 'minecraft:glass_pane',
    K: '#vyx:tier_2_catalyst',
  }).id('vyx:intertwined_hnn_matrix')

  // 14. Ars Energistique Source Acceptor (Eternal Starlight + Ars + Tech T2 + Wizardry T2)
  event.remove({ output: 'arseng:source_acceptor', not: { id: /^vyx:/ } })
  event.shaped('arseng:source_acceptor', [
    'STS',
    'WGW',
    'STS',
  ], {
    S: 'eternal_starlight:thermal_springstone',
    T: '#vyx:tech_t2',
    W: '#vyx:wizardry_t2',
    G: 'ars_nouveau:source_gem_block',
  }).id('vyx:intertwined_arseng_source_acceptor')

  // 15. Iron's Spellbooks Upgrade Orb (Deep Aether Skyjade + Aether Medal + Wizardry T2)
  event.remove({ output: 'irons_spellbooks:upgrade_orb', not: { id: /^vyx:/ } })
  event.shaped('irons_spellbooks:upgrade_orb', [
    'SWS',
    'WRW',
    'SMS',
  ], {
    S: 'deep_aether:skyjade',
    W: '#vyx:wizardry_t2',
    R: 'irons_spellbooks:blank_rune',
    M: 'aether:victory_medal',
  }).id('vyx:intertwined_irons_upgrade_orb')

  // 16. Cataclysm: Spellbooks Technomancy Upgrade Orb (Eternal Starlight + Tech T3 + Harbinger Witherite)
  event.remove({ output: 'cataclysm_spellbooks:technomancy_upgrade_orb', not: { id: /^vyx:/ } })
  event.shaped('cataclysm_spellbooks:technomancy_upgrade_orb', [
    'ATA',
    'WUW',
    'ATA',
  ], {
    A: 'eternal_starlight:aethersent_ingot',
    T: '#vyx:tech_t3',
    W: 'cataclysm:witherite_ingot',
    U: 'irons_spellbooks:upgrade_orb',
  }).id('vyx:intertwined_technomancy_orb')

  // 17. EvilCraft Dark Power Gem (Twilight Fiery Ingot + Graveyard Corruption + Dark T1)
  event.remove({ output: 'evilcraft:dark_power_gem', not: { id: /^vyx:/ } })
  event.shaped('evilcraft:dark_power_gem', [
    'FCF',
    'DGD',
    'FCF',
  ], {
    F: 'twilightforest:fiery_ingot',
    C: 'graveyard:corruption',
    D: '#vyx:dark_t1',
    G: 'evilcraft:dark_gem',
  }).id('vyx:intertwined_evilcraft_dark_power_gem')

  // 18. Malum Malignant Pewter (The Otherside Echo + Dark T2 + Bruiser T2)
  event.remove({ output: 'malum:malignant_pewter_ingot', not: { id: /^vyx:/ } })
  event.shaped('2x malum:malignant_pewter_ingot', [
    'EDE',
    'SBS',
    'EDE',
  ], {
    E: 'deeperdarker:reinforced_echo_shard',
    D: '#vyx:dark_t2',
    S: 'malum:soul_stained_steel_ingot',
    B: '#vyx:bruiser_t2',
  }).id('vyx:intertwined_malum_malignant_pewter')

  // 19. Immersive Aircraft Hull Reinforcement (Aether Zanite + Deep Aether Bio Crystal + Create + Colony T1)
  event.remove({ output: 'immersive_aircraft:hull_reinforcement', not: { id: /^vyx:/ } })
  event.shaped('immersive_aircraft:hull_reinforcement', [
    'SBS',
    'ZCZ',
    'SBS',
  ], {
    S: 'create:sturdy_sheet',
    B: 'deep_aether:bio_crystal',
    Z: 'aether:zanite_gemstone',
    C: '#vyx:colony_t1',
  }).id('vyx:intertwined_aircraft_hull')

  // 20. Simply Swords Runic Tablet (Undergarden Froststeel + Apotheosis Sigil + Bruiser T2 + Tier 2 Catalyst)
  event.remove({ output: 'simplyswords:runic_tablet', not: { id: /^vyx:/ } })
  event.shaped('simplyswords:runic_tablet', [
    'FBF',
    'CSC',
    'FBF',
  ], {
    F: 'undergarden:froststeel_ingot',
    B: '#vyx:bruiser_t2',
    C: '#vyx:tier_2_catalyst',
    S: 'apotheosis:sigil_of_socketing',
  }).id('vyx:intertwined_runic_tablet')

  // 21. Apotheosis Godforged Pearl (Stellaris Space Heavy Metal + T4 Boss + Bruiser T3 + Sigil)
  event.remove({ output: 'apotheosis:godforged_pearl', not: { id: /^vyx:/ } })
  event.shaped('apotheosis:godforged_pearl', [
    'HBH',
    'RSR',
    'HBH',
  ], {
    H: 'stellaris:heavy_metal_ingot',
    B: '#vyx:boss_t4',
    R: '#vyx:bruiser_t3',
    S: 'apotheosis:sigil_of_socketing',
  }).id('vyx:intertwined_godforged_pearl')

  // =========================================================================
  // C. MEKANISM, NEO VITAE & SANGUINE NETWORKS PROGRESSION GATES
  // (Tier 1 entry stays open: Metallurgic Infuser, Ara Vitae, Hellfire Forge,
  //  basic generators, basic slates & orbs are untouched.)
  // =========================================================================

  // 22. Mekanism Steel Casing (T2 Tech Bridge — any T1 Tech milestone works)
  event.remove({ output: 'mekanism:steel_casing', not: { id: /^vyx:/ } })
  event.shaped('mekanism:steel_casing', [
    'SGS',
    'TOT',
    'SGS',
  ], {
    S: '#c:ingots/steel',
    G: '#c:glass_blocks/cheap',
    O: '#c:ingots/osmium',
    T: '#vyx:tech_t1',
  }).id('vyx:intertwined_mekanism_steel_casing')

  // 23. Mekanism Digital Miner (T3 Undergarden Utherium + Boss T2)
  event.remove({ output: 'mekanism:digital_miner', not: { id: /^vyx:/ } })
  event.shaped('mekanism:digital_miner', [
    'ABA',
    'SRS',
    'UTU',
  ], {
    A: 'mekanism:alloy_atomic',
    B: '#vyx:boss_t2',
    S: 'mekanism:logistical_sorter',
    R: 'mekanism:robit',
    U: 'undergarden:utherium_crystal',
    T: 'mekanism:teleportation_core',
  }).id('vyx:intertwined_mekanism_digital_miner')

  // 24. Mekanism Fission Reactor Casing (T3 Eternal Starlight Aethersent, 4x output)
  event.remove({ output: 'mekanismgenerators:fission_reactor_casing', not: { id: /^vyx:/ } })
  event.shaped('4x mekanismgenerators:fission_reactor_casing', [
    'ALA',
    'LCL',
    'ALA',
  ], {
    A: 'eternal_starlight:aethersent_ingot',
    L: '#c:ingots/lead',
    C: 'mekanism:steel_casing',
  }).id('vyx:intertwined_mekanism_fission_casing')

  // 25. Mekanism QIO Drive Array (T4 Enderscape Nebulite + Boss T3)
  event.remove({ output: 'mekanism:qio_drive_array', not: { id: /^vyx:/ } })
  event.shaped('mekanism:qio_drive_array', [
    'NTN',
    'C#C',
    'TBT',
  ], {
    N: 'enderscape:nebulite',
    T: 'mekanism:teleportation_core',
    C: 'mekanism:ultimate_control_circuit',
    '#': '#mekanism:personal_storage',
    B: '#vyx:boss_t3',
  }).id('vyx:intertwined_mekanism_qio_drive_array')

  // 26. Mekanism SPS Casing (T4 Enderscape Nebulite + Boss T4, 2x output)
  event.remove({ output: 'mekanism:sps_casing', not: { id: /^vyx:/ } })
  event.shaped('2x mekanism:sps_casing', [
    'NPN',
    'A#A',
    'CBC',
  ], {
    N: 'enderscape:nebulite',
    P: 'mekanism:pellet_polonium',
    A: 'mekanism:hdpe_sheet',
    '#': 'mekanism:pellet_plutonium',
    C: 'mekanism:ultimate_control_circuit',
    B: '#vyx:boss_t4',
  }).id('vyx:intertwined_mekanism_sps_casing')

  // 27. Mekanism MekaSuit Armor & Meka-Tool (T4 Abyssal Apex — Otherside Echo + Boss T4)
  var mekasuitPieces = [
    ['mekanism:mekasuit_helmet', 'minecraft:netherite_helmet', 'helmet'],
    ['mekanism:mekasuit_bodyarmor', 'minecraft:netherite_chestplate', 'bodyarmor'],
    ['mekanism:mekasuit_pants', 'minecraft:netherite_leggings', 'pants'],
    ['mekanism:mekasuit_boots', 'minecraft:netherite_boots', 'boots'],
  ]
  for (var mi = 0; mi < mekasuitPieces.length; mi++) {
    var piece = mekasuitPieces[mi]
    event.remove({ output: piece[0], not: { id: /^vyx:/ } })
    event.shaped(piece[0], [
      'RCR',
      'P#P',
      'ABA',
    ], {
      R: 'deeperdarker:reinforced_echo_shard',
      C: 'mekanism:ultimate_control_circuit',
      P: 'mekanism:hdpe_sheet',
      '#': piece[1],
      A: 'mekanism:pellet_polonium',
      B: '#vyx:boss_t4',
    }).id('vyx:intertwined_mekasuit_' + piece[2])
  }

  event.remove({ output: 'mekanism:meka_tool', not: { id: /^vyx:/ } })
  event.shaped('mekanism:meka_tool', [
    'CRC',
    'o#P',
    'ABA',
  ], {
    C: 'mekanism:ultimate_control_circuit',
    R: 'deeperdarker:reinforced_echo_shard',
    o: 'mekanism:configurator',
    '#': 'mekanism:atomic_disassembler',
    P: 'mekanism:basic_induction_cell',
    A: 'mekanism:pellet_polonium',
    B: '#vyx:boss_t4',
  }).id('vyx:intertwined_meka_tool')

  // 28. Mekanism Fusion Reactor Controller (T5 Space Pinnacle — Stellaris + Antimatter + Boss T4)
  event.remove({ output: 'mekanismgenerators:fusion_reactor_controller', not: { id: /^vyx:/ } })
  event.shaped('mekanismgenerators:fusion_reactor_controller', [
    'CSC',
    'FAF',
    'FBF',
  ], {
    C: 'mekanism:ultimate_control_circuit',
    S: '#vyx:realm_t5',
    F: 'mekanismgenerators:fusion_reactor_frame',
    A: 'mekanism:pellet_antimatter',
    B: '#vyx:boss_t4',
  }).id('vyx:intertwined_mekanism_fusion_controller')

  // 29. Neo Vitae Master Ritual Stone (T2 Dark/Boss Bridge)
  event.remove({ output: 'neovitae:master_ritual_stone', not: { id: /^vyx:/ } })
  event.shaped('neovitae:master_ritual_stone', [
    'OTO',
    'RBR',
    'ODO',
  ], {
    O: 'minecraft:obsidian',
    T: 'neovitae:tabula_robur',
    R: 'neovitae:ritual_stone',
    B: '#vyx:boss_t1',
    D: '#vyx:dark_t1',
  }).id('vyx:intertwined_neovitae_master_ritual_stone')

  // 30. Neo Vitae Sanguine Crafter (T3 Undergarden Utherium)
  event.remove({ output: 'neovitae:sanguine_crafter', not: { id: /^vyx:/ } })
  event.shaped('neovitae:sanguine_crafter', [
    'CTC',
    'UXU',
    'CCC',
  ], {
    C: 'neovitae:sanguine_casing',
    T: 'neovitae:tabula_spiritus',
    U: 'undergarden:utherium_crystal',
    X: 'minecraft:crafter',
  }).id('vyx:intertwined_neovitae_sanguine_crafter')

  // 31. Sanguine Networks Virtual Sacrificer & Suffering Incorporated (T3 Dark + Tech HNN Bridge)
  event.remove({ output: 'sanguine_networks:virtual_sacrificer', not: { id: /^vyx:/ } })
  event.shaped('sanguine_networks:virtual_sacrificer', [
    'TDT',
    'SMS',
    'KCK',
  ], {
    T: '#vyx:tech_t2',
    D: 'neovitae:rune_sacrifice',
    S: 'neovitae:tabula_animata',
    M: 'hostilenetworks:prediction_matrix',
    K: '#vyx:dark_t2',
    C: 'minecraft:comparator',
  }).id('vyx:intertwined_sanguine_virtual_sacrificer')

  event.remove({ output: 'sanguine_networks:suffering_incorporated', not: { id: /^vyx:/ } })
  event.shaped('sanguine_networks:suffering_incorporated', [
    'GMG',
    'VSV',
    'KTK',
  ], {
    G: 'neovitae:blood_stained_glass',
    M: 'hostilenetworks:prediction_matrix',
    V: 'sanguine_networks:virtual_sacrificer',
    S: 'neovitae:tabula_spiritus',
    K: '#vyx:dark_t2',
    T: '#vyx:tech_t2',
  }).id('vyx:intertwined_sanguine_suffering_inc')
})
