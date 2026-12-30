// Vyx-Craft Ascendant Sigil & Remembrance Cross-Mod Recipes
// Every sigil uses ingredients from its home dimension + a second mod + its matching vyx:tier_N_catalyst.
// Every remembrance has 1-2 worthwhile crafting uses bridging two different mods.

ServerEvents.recipes(event => {
  // =========================================================================
  // 1. ASCENDANT SIGILS (15)
  // =========================================================================

  // T2: Briar King (Twilight Forest + Ars Nouveau + Tier 2 Catalyst)
  event.shaped('vyx:sigil_briar_king', [
    'ISI',
    'GCG',
    'ISI',
  ], {
    I: 'twilightforest:steeleaf_ingot',
    S: 'twilightforest:carminite',
    G: 'ars_nouveau:source_gem',
    C: 'vyx:tier_2_catalyst',
  }).id('vyx:sigil_briar_king')

  // T2: Briar King alt (Twilight Forest + Hexerei + Tier 2 Catalyst)
  event.shaped('vyx:sigil_briar_king', [
    'ISI',
    'GCG',
    'ISI',
  ], {
    I: 'twilightforest:steeleaf_ingot',
    S: 'twilightforest:carminite',
    G: 'hexerei:moon_dust',
    C: 'vyx:tier_2_catalyst',
  }).id('vyx:sigil_briar_king_hexerei')

  // T2: Tempest Wyrm (Aether/Deep Aether + Create + Tier 2 Catalyst)
  event.shaped('vyx:sigil_tempest_wyrm', [
    'GSG',
    'PCP',
    'GSG',
  ], {
    G: 'aether:enchanted_gravitite',
    S: 'deep_aether:skyjade',
    P: 'create:precision_mechanism',
    C: 'vyx:tier_2_catalyst',
  }).id('vyx:sigil_tempest_wyrm')

  // T2: Tempest Wyrm alt (Aether/Deep Aether + PneumaticCraft + Tier 2 Catalyst)
  event.shaped('vyx:sigil_tempest_wyrm', [
    'GSG',
    'PCP',
    'GSG',
  ], {
    G: 'aether:enchanted_gravitite',
    S: 'deep_aether:skyjade',
    P: 'pneumaticcraft:printed_circuit_board',
    C: 'vyx:tier_2_catalyst',
  }).id('vyx:sigil_tempest_wyrm_pneumatic')

  // T2: Cinderlord Azhgar (Nether + Iron's Spellbooks / Powah + Tier 2 Catalyst)
  event.shaped('vyx:sigil_cinderlord', [
    'BFB',
    'ICI',
    'BFB',
  ], {
    B: 'minecraft:blaze_rod',
    F: 'powah:crystal_blazing',
    I: 'irons_spellbooks:cinder_essence',
    C: 'vyx:tier_2_catalyst',
  }).id('vyx:sigil_cinderlord')

  // T2: Drowned Regent (Overworld Ocean/Aquamirae + Apotheosis + Tier 2 Catalyst)
  event.shaped('vyx:sigil_drowned_regent', [
    'PAP',
    'GCG',
    'PAP',
  ], {
    P: 'minecraft:prismarine_crystals',
    A: 'aquamirae:abyssal_amethyst',
    G: 'apotheosis:gem_dust',
    C: 'vyx:tier_2_catalyst',
  }).id('vyx:sigil_drowned_regent')

  // T3: Morgrath, the Rotking (Undergarden + Malum + Tier 3 Catalyst)
  event.shaped('vyx:sigil_rotking', [
    'UFU',
    'MCM',
    'UFU',
  ], {
    U: 'undergarden:utherium_crystal',
    F: 'undergarden:froststeel_ingot',
    M: 'malum:soul_stained_steel_ingot',
    C: 'vyx:tier_3_catalyst',
  }).id('vyx:sigil_rotking')

  // T3: Morgrath, the Rotking alt (Undergarden + Hexalia + Tier 3 Catalyst)
  event.shaped('vyx:sigil_rotking', [
    'UFU',
    'MCM',
    'UFU',
  ], {
    U: 'undergarden:utherium_crystal',
    F: 'undergarden:froststeel_ingot',
    M: 'hexalia:mutavis',
    C: 'vyx:tier_3_catalyst',
  }).id('vyx:sigil_rotking_hexalia')

  // T3: Astraea, the Fallen Constellation (Eternal Starlight + Forbidden & Arcanus + Tier 3 Catalyst)
  event.shaped('vyx:sigil_fallen_constellation', [
    'ADA',
    'FCF',
    'ADA',
  ], {
    A: 'eternal_starlight:aethersent_ingot',
    D: 'eternal_starlight:starlit_diamond',
    F: 'forbidden_arcanus:arcane_crystal',
    C: 'vyx:tier_3_catalyst',
  }).id('vyx:sigil_fallen_constellation')

  // T3: Astraea, the Fallen Constellation alt (Eternal Starlight + Astral Sorcery + Tier 3 Catalyst)
  event.shaped('vyx:sigil_fallen_constellation', [
    'ADA',
    'FCF',
    'ADA',
  ], {
    A: 'eternal_starlight:aethersent_ingot',
    D: 'astralsorcery:starmetal_ingot',
    F: 'astralsorcery:resonating_gem',
    C: 'vyx:tier_3_catalyst',
  }).id('vyx:sigil_fallen_constellation_astral')

  // T3: Haemarch, the Sanguine Sovereign (Neo Vitae + Iron's Spellbooks + Tier 3 Catalyst)
  event.shaped('vyx:sigil_sanguine_sovereign', [
    'BDB',
    'ICI',
    'BDB',
  ], {
    B: 'neovitae:weak_blood_shard',
    D: 'neovitae:demonite_fragment',
    I: 'irons_spellbooks:arcane_ingot',
    C: 'vyx:tier_3_catalyst',
  }).id('vyx:sigil_sanguine_sovereign')

  // T3: Haemarch, the Sanguine Sovereign alt (Vampirism + Iron's Spellbooks + Tier 3 Catalyst)
  event.shaped('vyx:sigil_sanguine_sovereign', [
    'BDB',
    'ICI',
    'BDB',
  ], {
    B: 'vampirism:blood_infused_enhanced_iron_ingot',
    D: 'vampirism:pure_blood_3',
    I: 'irons_spellbooks:arcane_ingot',
    C: 'vyx:tier_3_catalyst',
  }).id('vyx:sigil_sanguine_sovereign_vampirism')

  // T4: Yth'agul, Warden Between (Thaumaturge + Oritech + Tier 4 Catalyst)
  event.shaped('vyx:sigil_outer_warden', [
    'VEV',
    'OCO',
    'VEV',
  ], {
    V: 'thaumaturge:ingot_void',
    E: 'thaumaturge:eldritch_eye',
    O: 'oritech:fluxite',
    C: 'vyx:tier_4_catalyst',
  }).id('vyx:sigil_outer_warden')

  // T4: Yth'agul, Warden Between alt (Thaumaturge + Goety + Tier 4 Catalyst)
  event.shaped('vyx:sigil_outer_warden', [
    'VEV',
    'OCO',
    'VEV',
  ], {
    V: 'thaumaturge:ingot_void',
    E: 'thaumaturge:eldritch_eye',
    O: 'goety:dark_ingot',
    C: 'vyx:tier_4_catalyst',
  }).id('vyx:sigil_outer_warden_goety')

  // T4: The Hollow Choir (Deeper & Darker + Mekanism + Tier 4 Catalyst)
  event.shaped('vyx:sigil_hollow_choir', [
    'ESE',
    'MCM',
    'ESE',
  ], {
    E: 'deeperdarker:reinforced_echo_shard',
    S: 'deeperdarker:soul_crystal',
    M: 'mekanism:alloy_atomic',
    C: 'vyx:tier_4_catalyst',
  }).id('vyx:sigil_hollow_choir')

  // T4: The Hollow Choir alt (Deeper & Darker + Goety + Tier 4 Catalyst)
  event.shaped('vyx:sigil_hollow_choir', [
    'ESE',
    'MCM',
    'ESE',
  ], {
    E: 'deeperdarker:reinforced_echo_shard',
    S: 'deeperdarker:soul_crystal',
    M: 'goety:dark_ingot',
    C: 'vyx:tier_4_catalyst',
  }).id('vyx:sigil_hollow_choir_goety')

  // T4: Vesper, Herald of the Void (End / Enderman Overhaul + AE2 + Tier 4 Catalyst)
  event.shaped('vyx:sigil_void_herald', [
    'PEP',
    'ACA',
    'PEP',
  ], {
    P: 'endermanoverhaul:ancient_pearl',
    E: 'endermanoverhaul:corrupted_pearl',
    A: 'ae2:fluix_pearl',
    C: 'vyx:tier_4_catalyst',
  }).id('vyx:sigil_void_herald')

  // T4: Vesper, Herald of the Void alt (End / Enderman Overhaul + Ender IO + Tier 4 Catalyst)
  event.shaped('vyx:sigil_void_herald', [
    'PEP',
    'ACA',
    'PEP',
  ], {
    P: 'endermanoverhaul:ancient_pearl',
    E: 'endermanoverhaul:corrupted_pearl',
    A: 'enderio:end_steel_ingot',
    C: 'vyx:tier_4_catalyst',
  }).id('vyx:sigil_void_herald_enderio')

  // T5: Ares Prime, the Red Brood (Stellaris Mars + Draconic Evolution + Tier 5 Catalyst)
  event.shaped('vyx:sigil_mars_broodmother', [
    'DHD',
    'GCG',
    'DHD',
  ], {
    D: 'stellaris:desh_ingot',
    H: 'stellaris:heavy_metal_ingot',
    G: 'draconicevolution:draconium_ingot',
    C: 'vyx:tier_5_catalyst',
  }).id('vyx:sigil_mars_broodmother')

  // T5: Ares Prime, the Red Brood alt (Ad Astra Mars + Draconic Evolution + Tier 5 Catalyst)
  event.shaped('vyx:sigil_mars_broodmother', [
    'DHD',
    'GCG',
    'DHD',
  ], {
    D: 'ad_astra:desh_ingot',
    H: 'ad_astra:ostrum_ingot',
    G: 'draconicevolution:draconium_ingot',
    C: 'vyx:tier_5_catalyst',
  }).id('vyx:sigil_mars_broodmother_ad_astra')

  // T5: Ishtar, Matriarch of Sulphur (Stellaris Venus + Powah + Tier 5 Catalyst)
  event.shaped('vyx:sigil_venus_matriarch', [
    'PHP',
    'NCN',
    'PHP',
  ], {
    P: 'stellaris:plutonium_ingot',
    H: 'stellaris:heavy_metal_ingot',
    N: 'powah:crystal_nitro',
    C: 'vyx:tier_5_catalyst',
  }).id('vyx:sigil_venus_matriarch')

  // T5: Ishtar, Matriarch of Sulphur alt (Ad Astra Venus + Powah + Tier 5 Catalyst)
  event.shaped('vyx:sigil_venus_matriarch', [
    'PHP',
    'NCN',
    'PHP',
  ], {
    P: 'ad_astra:calorite_ingot',
    H: 'ad_astra:ostrum_ingot',
    N: 'powah:crystal_nitro',
    C: 'vyx:tier_5_catalyst',
  }).id('vyx:sigil_venus_matriarch_ad_astra')

  // T5: Hermaion, the Ashen Courier (Stellaris Mercury + Oritech + Tier 5 Catalyst)
  event.shaped('vyx:sigil_mercury_courier', [
    'USU',
    'OCO',
    'USU',
  ], {
    U: '#c:ingots/uranium',
    S: 'stellaris:solerium',
    O: 'oritech:prometheum_ingot',
    C: 'vyx:tier_5_catalyst',
  }).id('vyx:sigil_mercury_courier')

  // T5: Hermaion, the Ashen Courier alt (Ad Astra + Oritech + Tier 5 Catalyst)
  event.shaped('vyx:sigil_mercury_courier', [
    'USU',
    'OCO',
    'USU',
  ], {
    U: 'ad_astra:calorite_ingot',
    S: 'ad_astra:etrionic_capacitor',
    O: 'oritech:prometheum_ingot',
    C: 'vyx:tier_5_catalyst',
  }).id('vyx:sigil_mercury_courier_ad_astra')

  // T5: Jove, the Unending Storm (Stellaris Jupiter + Mekanism + Tier 5 Catalyst)
  event.shaped('vyx:sigil_jupiter_storm', [
    'KPK',
    'MCM',
    'KPK',
  ], {
    K: 'stellaris:corronium_ingot',
    P: 'stellaris:neptunium_ingot',
    M: 'mekanism:ultimate_control_circuit',
    C: 'vyx:tier_5_catalyst',
  }).id('vyx:sigil_jupiter_storm')

  // T5: Jove, the Unending Storm alt (Ad Astra + Mekanism + Tier 5 Catalyst)
  event.shaped('vyx:sigil_jupiter_storm', [
    'KPK',
    'MCM',
    'KPK',
  ], {
    K: 'ad_astra:calorite_ingot',
    P: 'ad_astra:desh_ingot',
    M: 'mekanism:ultimate_control_circuit',
    C: 'vyx:tier_5_catalyst',
  }).id('vyx:sigil_jupiter_storm_ad_astra')

  // T5+: VYX, the Convergence (All 14 Remembrances via two 7-remembrance synthesis seals)
  event.shapeless('vyx:seal_of_realms', [
    'vyx:remembrance_briar_king',
    'vyx:remembrance_tempest_wyrm',
    'vyx:remembrance_cinderlord',
    'vyx:remembrance_drowned_regent',
    'vyx:remembrance_rotking',
    'vyx:remembrance_fallen_constellation',
    'vyx:remembrance_sanguine_sovereign',
    'vyx:tier_3_catalyst',
  ]).id('vyx:seal_of_realms')

  event.shapeless('vyx:seal_of_cosmos', [
    'vyx:remembrance_outer_warden',
    'vyx:remembrance_hollow_choir',
    'vyx:remembrance_void_herald',
    'vyx:remembrance_mars_broodmother',
    'vyx:remembrance_venus_matriarch',
    'vyx:remembrance_mercury_courier',
    'vyx:remembrance_jupiter_storm',
    'vyx:tier_5_catalyst',
  ]).id('vyx:seal_of_cosmos')

  event.shaped('vyx:sigil_convergence', [
    ' D ',
    'RCN',
    ' S ',
  ], {
    R: 'vyx:seal_of_realms',
    S: 'vyx:seal_of_cosmos',
    C: 'vyx:tier_5_catalyst',
    N: 'minecraft:nether_star',
    D: 'minecraft:dragon_breath',
  }).id('vyx:sigil_convergence')

  // =========================================================================
  // 2. REMEMBRANCE CROSS-MOD CRAFTING USES (1-2 per boss, bridging 2 mods)
  // =========================================================================

  // 1. Briar King -> Ars Nouveau + Twilight Forest / Apotheosis
  event.shapeless('4x ars_nouveau:source_gem_block', [
    'vyx:remembrance_briar_king',
    'twilightforest:steeleaf_ingot',
    'ars_nouveau:source_gem',
  ]).id('vyx:rem_briar_source_blocks')

  event.shapeless('2x apotheosis:sigil_of_socketing', [
    'vyx:remembrance_briar_king',
    'apotheosis:gem_dust',
    'twilightforest:carminite',
  ]).id('vyx:rem_briar_socketing')

  // 2. Tempest Wyrm -> Create + Aether / Iron's Spellbooks
  event.shapeless('4x create:precision_mechanism', [
    'vyx:remembrance_tempest_wyrm',
    'aether:enchanted_gravitite',
    'create:brass_ingot',
  ]).id('vyx:rem_tempest_precision')

  event.shapeless('2x irons_spellbooks:upgrade_orb', [
    'vyx:remembrance_tempest_wyrm',
    'deep_aether:skyjade',
    'irons_spellbooks:arcane_essence',
  ]).id('vyx:rem_tempest_upgrade_orb')

  // 3. Cinderlord -> Powah + Silent Gear / Iron's Spellbooks
  event.shapeless('6x powah:crystal_blazing', [
    'vyx:remembrance_cinderlord',
    'irons_spellbooks:cinder_essence',
    'powah:steel_energized',
  ]).id('vyx:rem_cinderlord_blazing')

  event.shapeless('6x silentgear:crimson_steel_ingot', [
    'vyx:remembrance_cinderlord',
    'silentgear:crimson_iron_ingot',
    'minecraft:blaze_powder',
  ]).id('vyx:rem_cinderlord_crimson_steel')

  // 4. Drowned Regent -> Aquamirae + Simply Swords / Waystones
  event.shapeless('2x simplyswords:runic_tablet', [
    'vyx:remembrance_drowned_regent',
    'aquamirae:abyssal_amethyst',
    'minecraft:diamond',
  ]).id('vyx:rem_drowned_runic_tablet')

  event.shapeless('waystones:warp_stone', [
    'vyx:remembrance_drowned_regent',
    'aquamirae:fin',
    'waystones:warp_dust',
  ]).id('vyx:rem_drowned_warp_stone')

  // 5. Rotking -> Malum + Undergarden / Oritech
  event.shapeless('6x malum:soul_stained_steel_ingot', [
    'vyx:remembrance_rotking',
    'undergarden:utherium_crystal',
    'malum:hex_ash',
  ]).id('vyx:rem_rotking_soulsteel')

  event.shapeless('4x oritech:biosteel_ingot', [
    'vyx:remembrance_rotking',
    'undergarden:froststeel_ingot',
    'oritech:fluxite',
  ]).id('vyx:rem_rotking_biosteel')

  event.shapeless('4x hexalia:celestial_crystal', [
    'vyx:remembrance_rotking',
    'undergarden:utherium_crystal',
    'hexalia:mutavis',
  ]).id('vyx:rem_rotking_hexalia_crystal')

  // 6. Fallen Constellation -> Forbidden & Arcanus + Eternal Starlight / Powah / Astral Sorcery
  event.shapeless('2x forbidden_arcanus:stellarite_piece', [
    'vyx:remembrance_fallen_constellation',
    'eternal_starlight:aethersent_ingot',
    'forbidden_arcanus:mundabitur_dust',
  ]).id('vyx:rem_constellation_stellarite')

  event.shapeless('6x powah:crystal_niotic', [
    'vyx:remembrance_fallen_constellation',
    'eternal_starlight:starlit_diamond',
    'powah:steel_energized',
  ]).id('vyx:rem_constellation_niotic')

  event.shapeless('astralsorcery:celestial_crystal', [
    'vyx:remembrance_fallen_constellation',
    'eternal_starlight:starlit_diamond',
    'astralsorcery:resonating_gem',
  ]).id('vyx:rem_constellation_celestial_crystal')

  // 7. Sanguine Sovereign -> Neo Vitae + Malum / Ice & Fire / Vampirism
  event.shapeless('6x malum:malignant_pewter_ingot', [
    'vyx:remembrance_sanguine_sovereign',
    'neovitae:weak_blood_shard',
    'malum:hallowed_gold_ingot',
  ]).id('vyx:rem_sanguine_pewter')

  event.shapeless('4x iceandfire:dragonsteel_fire_ingot', [
    'vyx:remembrance_sanguine_sovereign',
    'neovitae:demonite_fragment',
    'minecraft:netherite_ingot',
  ]).id('vyx:rem_sanguine_dragonsteel')

  event.shapeless('2x vampirism:pure_blood_4', [
    'vyx:remembrance_sanguine_sovereign',
    'neovitae:weak_blood_shard',
    'vampirism:blood_infused_enhanced_iron_ingot',
  ]).id('vyx:rem_sanguine_pure_blood')

  // 8. Outer Warden -> Thaumaturge + Iron's Spellbooks / Oritech
  event.shapeless('3x irons_spellbooks:eldritch_manuscript', [
    'vyx:remembrance_outer_warden',
    'thaumaturge:curio_eldritch',
    'irons_spellbooks:legendary_ink',
  ]).id('vyx:rem_outer_eldritch_ms')

  event.shapeless('6x oritech:adamant_ingot', [
    'vyx:remembrance_outer_warden',
    'thaumaturge:ingot_void',
    'oritech:fluxite',
  ]).id('vyx:rem_outer_adamant')

  // 9. Hollow Choir -> Deeper & Darker + Mekanism / Apotheosis
  event.shapeless('6x mekanism:alloy_atomic', [
    'vyx:remembrance_hollow_choir',
    'deeperdarker:reinforced_echo_shard',
    'mekanism:alloy_reinforced',
  ]).id('vyx:rem_choir_atomic_alloy')

  event.shapeless('2x apotheosis:godforged_pearl', [
    'vyx:remembrance_hollow_choir',
    'deeperdarker:soul_crystal',
    'apotheosis:gem_dust',
  ]).id('vyx:rem_choir_godforged')

  event.shapeless('6x goety:dark_ingot', [
    'vyx:remembrance_hollow_choir',
    'deeperdarker:soul_crystal',
    'goety:cursed_ingot',
  ]).id('vyx:rem_choir_goety_dark')

  // 10. Void Herald -> Enderman Overhaul + AE2 / Powah / Ender IO
  event.shapeless('2x ae2:quantum_entangled_singularity', [
    'vyx:remembrance_void_herald',
    'endermanoverhaul:ancient_pearl',
    'ae2:fluix_pearl',
  ]).id('vyx:rem_void_quantum_singularity')

  event.shapeless('6x powah:crystal_spirited', [
    'vyx:remembrance_void_herald',
    'endermanoverhaul:corrupted_pearl',
    'powah:ender_core',
  ]).id('vyx:rem_void_spirited')

  event.shapeless('3x enderio:octadic_capacitor', [
    'vyx:remembrance_void_herald',
    'enderio:end_steel_ingot',
    'enderio:double_layer_capacitor',
  ]).id('vyx:rem_void_enderio_octadic')

  // 11. Mars Broodmother -> Stellaris + Draconic Evolution / Cataclysm / Ad Astra
  event.shapeless('2x draconicevolution:wyvern_core', [
    'vyx:remembrance_mars_broodmother',
    'stellaris:desh_ingot',
    'draconicevolution:draconium_core',
  ]).id('vyx:rem_mars_wyvern_core')

  event.shapeless('4x cataclysm:ignitium_ingot', [
    'vyx:remembrance_mars_broodmother',
    'stellaris:heavy_metal_ingot',
    'minecraft:netherite_ingot',
  ]).id('vyx:rem_mars_ignitium')

  event.shapeless('ad_astra:etrionic_capacitor', [
    'vyx:remembrance_mars_broodmother',
    'ad_astra:ostrum_ingot',
    'enderio:double_layer_capacitor',
  ]).id('vyx:rem_mars_ad_astra_etrionic')

  // 12. Venus Matriarch -> Stellaris + Mekanism / Powah / Ad Astra
  event.shapeless('4x mekanism:pellet_polonium', [
    'vyx:remembrance_venus_matriarch',
    'stellaris:plutonium_ingot',
    'mekanism:alloy_atomic',
  ]).id('vyx:rem_venus_polonium')

  event.shapeless('6x powah:crystal_nitro', [
    'vyx:remembrance_venus_matriarch',
    'stellaris:heavy_metal_ingot',
    'powah:crystal_spirited',
  ]).id('vyx:rem_venus_nitro')

  event.shapeless('6x powah:crystal_nitro', [
    'vyx:remembrance_venus_matriarch',
    'ad_astra:calorite_ingot',
    'powah:crystal_spirited',
  ]).id('vyx:rem_venus_ad_astra_nitro')

  // 13. Mercury Courier -> Stellaris + Oritech / Silent Gear
  event.shapeless('6x oritech:prometheum_ingot', [
    'vyx:remembrance_mercury_courier',
    '#c:ingots/uranium',
    'oritech:duratium_ingot',
  ]).id('vyx:rem_mercury_prometheum')

  event.shapeless('6x silentgear:azure_electrum_ingot', [
    'vyx:remembrance_mercury_courier',
    'stellaris:solerium',
    'silentgear:azure_silver_ingot',
  ]).id('vyx:rem_mercury_azure_electrum')

  // 14. Jupiter Storm -> Stellaris + Draconic Evolution / Cataclysm
  event.shapeless('2x draconicevolution:awakened_core', [
    'vyx:remembrance_jupiter_storm',
    'stellaris:corronium_ingot',
    'draconicevolution:wyvern_core',
  ]).id('vyx:rem_jupiter_awakened_core')

  event.shapeless('cataclysm:void_core', [
    'vyx:remembrance_jupiter_storm',
    'stellaris:neptunium_ingot',
    'apotheosis:godforged_pearl',
  ]).id('vyx:rem_jupiter_void_core')

  // 15. Convergence -> Ultimate Draconic + Mekanism + Apotheosis Prestige Bridges
  event.shapeless('4x mekanism:pellet_antimatter', [
    'vyx:remembrance_convergence',
    'draconicevolution:awakened_draconium_ingot',
    'mekanism:pellet_polonium',
  ]).id('vyx:rem_convergence_antimatter')

  event.shapeless('8x apotheosis:godforged_pearl', [
    'vyx:remembrance_convergence',
    'draconicevolution:awakened_core',
    'apotheosis:sigil_of_socketing',
  ]).id('vyx:rem_convergence_godforged')
})
