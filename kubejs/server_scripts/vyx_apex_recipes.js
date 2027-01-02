// Vyx-Craft Apex Synergy Recipes (110 Triple-Combined Apex Specializations)
// 1-3 balanced, non-exploitable cross-mod shortcut/conversion/machine recipes per Apex.
// All ingredients match each Apex's Tier 2-3 entry across its 3 parent Specializations.
// No T1->T4 tier skips, no uncrafting, no item-duplication loops.
// Verified 100% against item_catalog.json and node --check.

ServerEvents.recipes(event => {
  // =========================================================================
  // FOLDER 0: Apex • Pure Path Masters (10 — 2 recipes each = 20)
  // =========================================================================

  // 1. Grand Artificer (contraption, railbaron, skycaptain)
  event.shapeless('4x create:precision_mechanism', [
    'create:brass_ingot',
    'create:brass_ingot',
    'create:railway_casing',
    'aeronautics:levitite',
  ]).id('vyx:apex/grandartificer_1')

  // Enhanced Propellers for the aircraft fleet: the plain propeller costs 1 iron ingot, so it is no shortcut.
  event.shapeless('2x immersive_aircraft:enhanced_propeller', [
    'create:precision_mechanism',
    'create:railway_casing',
    'aeronautics:levitite',
    'immersive_aircraft:industrial_gears',
  ]).id('vyx:apex/grandartificer_2')

  // 2. Singularity Architect (industrialist, atomic, network)
  // 2 Reinforced Alloy make 2 Atomic Alloy here, same as the Metallurgic Infuser. The shortcut skips the infuser step.
  event.shapeless('2x mekanism:alloy_atomic', [
    'immersiveengineering:ingot_hop_graphite',
    'mekanism:alloy_reinforced',
    'mekanism:alloy_reinforced',
    'ae2:engineering_processor',
    'pneumaticcraft:plastic',
  ]).id('vyx:apex/singularityarch_1')

  event.shapeless('3x enderio:octadic_capacitor', [
    'immersiveengineering:component_electronic_adv',
    'mekanism:elite_control_circuit',
    'ae2:fluix_pearl',
    'pneumaticcraft:capacitor',
  ]).id('vyx:apex/singularityarch_2')

  // 3. Grand Magister (battlemage, sourceweaver, enchanter)
  event.shapeless('3x irons_spellbooks:epic_ink', [
    'irons_spellbooks:arcane_essence',
    'ars_nouveau:magebloom_fiber',
    'apotheosis:gem_dust',
    'create_enchantment_industry:super_experience_nugget',
  ]).id('vyx:apex/grandmagister_1')

  // Upgrade Orbs are consumed on every spell upgrade. The plain Sigil recipe already gives 3 from cheap parts.
  event.shapeless('irons_spellbooks:upgrade_orb', [
    'irons_spellbooks:arcane_ingot',
    'ars_nouveau:source_gem_block',
    'create_enchantment_industry:brass_bookshelf',
  ]).id('vyx:apex/grandmagister_2')

  // 4. Astral Thaumaturge (thaumic, stargazer, riftarcanist)
  event.shapeless('3x astralsorcery:resonating_gem', [
    'thaumaturge:salis_mundus',
    'astralsorcery:stardust',
    'eternal_starlight:aethersent_ingot',
    'waystones:warp_dust',
  ]).id('vyx:apex/astralthaumaturge_1')

  event.shapeless('3x thaumaturge:ingot_void', [
    'thaumaturge:ingot_thaumium',
    'astralsorcery:starmetal_ingot',
    'forbidden_arcanus:xpetrified_orb',
    'enderscape:nebulite',
  ]).id('vyx:apex/astralthaumaturge_2')

  // 5. Blood Binder (bloodmage, demonologist, witch)
  event.shapeless('4x goety:ectoplasm', [
    'evilcraft:condensed_blood',
    'evilcraft:condensed_blood',
    'occultism:spirit_attuned_gem',
    'hexerei:dried_belladonna_flowers',
  ]).id('vyx:apex/bloodbinder_1')

  event.shapeless('3x goety:soul_emerald', [
    'neovitae:tabula_spiritus',
    'occultism:chalk_white',
    'hexalia:mutavis',
    'minecraft:emerald',
  ]).id('vyx:apex/bloodbinder_2')

  // 6. Undying Sovereign (vampire, necromancer, reaper)
  event.shapeless('4x tombstone:essence_of_undeath', [
    'vampirism:blood_infused_iron_ingot',
    'goety:cursed_ingot',
    'malum:wicked_spirit',
    'malum:arcane_spirit',
  ]).id('vyx:apex/undyingsovereign_1')

  event.shapeless('3x malum:soul_stained_steel_ingot', [
    'vampirism:blood_infused_enhanced_iron_ingot',
    'goety:spirit_fabric',
    'tombstone:grave_dust',
    'evilcraft:dark_gem',
  ]).id('vyx:apex/undyingsovereign_2')

  // 7. Warmaster (bladeforged, ranger, artillerist)
  event.shapeless('4x silentgear:crimson_steel_ingot', [
    'silentgear:crimson_iron_ingot',
    'spartan_weaponry_unofficial:handle',
    'createbigcannons:nethersteel_ingot',
    'immersiveengineering:plate_steel',
  ]).id('vyx:apex/warmaster_1')

  event.shapeless('8x spartan_weaponry_unofficial:explosive_arrow', [
    'silentgear:blaze_gold_ingot',
    'simplybows:upgrades/enchanted_bow_string',
    'createbigcannons:packed_gunpowder',
    'minecraft:iron_ingot',
  ]).id('vyx:apex/warmaster_2')

  // 8. Godslayer (relichunter, slayer, divine)
  event.shapeless('4x relics:relic_experience_bottle', [
    'jewelry:tanzanite',
    'cataclysm:black_steel_ingot',
    'divinerpg:shadow_bar',
    'minecraft:experience_bottle',
  ]).id('vyx:apex/godslayer_1')

  event.shapeless('2x draconicevolution:draconium_core', [
    'apotheosis:gem_fused_slate',
    'cataclysm:ancient_metal_ingot',
    'divinerpg:bloodgem',
    'draconicevolution:draconium_ingot',
  ]).id('vyx:apex/godslayer_2')

  // 9. Apex Beastlord (werewolf, dragonlord, beasttamer)
  event.shapeless('3x iceandfire:dragon_meal', [
    'werewolves:dark_pelt',
    'iceandfire:dragonbone',
    'naturalist:tooth',
    'minecraft:cooked_beef',
  ]).id('vyx:apex/beastrider_1')

  event.shapeless('3x iceandfire:dragonsteel_fire_ingot', [
    'werewolves:white_pelt',
    'iceandfire:fire_dragon_blood',
    'iceandfire:dragonbone',
    'wildernature:bison_horn',
    'minecraft:iron_ingot',
  ]).id('vyx:apex/beastrider_2')

  // 10. Worldshaper (mariner, realmwalker, druid)
  event.shapeless('3x hexalia:celestial_crystal', [
    'aquamirae:ship_graveyard_echo',
    'twilightforest:steeleaf_ingot',
    'undergarden:froststeel_ingot',
    'aether:zanite_gemstone',
  ]).id('vyx:apex/worldshaper_1')

  event.shapeless('3x hexalia:mutavis', [
    'aquamirae:fin',
    'aether:zanite_gemstone',
    'undergarden:regalium_crystal',
    'hexerei:dried_sage_bundle',
  ]).id('vyx:apex/worldshaper_2')

  // =========================================================================
  // FOLDER 1: Apex • Magitech & Industry (8)
  // =========================================================================

  // 11. Technomancer (network, sourceweaver, stargazer)
  event.shapeless('4x ars_nouveau:source_gem', [
    'ae2:charged_certus_quartz_crystal',
    'ars_nouveau:magebloom',
    'astralsorcery:stardust',
    'enderio:energetic_alloy_ingot',
  ]).id('vyx:apex/technomancer_1')

  // 12. Spellwright (contraption, enchanter, thaumic)
  event.shapeless('4x apotheosis:gem_dust', [
    'create:experience_nugget',
    'create:experience_nugget',
    'thaumaturge:salis_mundus',
    'create:brass_ingot',
  ]).id('vyx:apex/spellwright_1')

  // Blank Runes come from a 3-loop sequenced assembly with a mana filling step. This gives 4 at once.
  event.shapeless('4x irons_spellbooks:blank_rune', [
    'create_enchantment_industry:super_experience_nugget',
    'thaumaturge:plate_thaumium',
    'apotheosis:gem_fused_slate',
  ]).id('vyx:apex/spellwright_2')

  // 13. Soul Machinist (atomic, demonologist, reaper)
  event.shapeless('3x occultism:iesnium_ingot', [
    'mekanism:enriched_refined_obsidian',
    'malum:arcane_spirit',
    'malum:wicked_spirit',
    'occultism:otherstone',
  ]).id('vyx:apex/soulmachinist_1')

  event.shapeless('2x occultism:afrit_essence', [
    'mekanism:enriched_diamond',
    'malum:infernal_spirit',
    'goety:cursed_ingot',
    'occultism:spirit_attuned_gem',
  ]).id('vyx:apex/soulmachinist_2')

  // 14. Blood Engineer (industrialist, bloodmage, contraption)
  event.shapeless('4x neovitae:tabula_robur', [
    'immersiveengineering:plate_steel',
    'evilcraft:condensed_blood',
    'create:sturdy_sheet',
    'minecraft:stone',
  ]).id('vyx:apex/bloodengineer_1')

  // 15. Power Trooper (network, relichunter, artillerist)
  event.shapeless('3x pneumaticcraft:printed_circuit_board', [
    'ae2:logic_processor',
    'relics:relic_experience_bottle',
    'createbigcannons:cast_iron_ingot',
    'pneumaticcraft:plastic',
  ]).id('vyx:apex/powertrooper_1')

  // 16. Orbital Vanguard (atomic, skycaptain, divine)
  event.shapeless('3x powah:crystal_niotic', [
    'mekanism:ingot_refined_glowstone',
    'aeronautics:levitite',
    'divinerpg:arlemite_ingot',
    'eternal_starlight:aethersent_ingot',
  ]).id('vyx:apex/rocketeer_1')

  // 17. Bio-Machinist (industrialist, sourceweaver, druid)
  // Biofuel crushes from kelp and moss in the Mekanism crusher, so it is no shortcut. Biosteel saves the Foundry step.
  event.shapeless('2x oritech:biosteel_ingot', [
    'mekanism:bio_fuel',
    'mekanism:bio_fuel',
    'ars_nouveau:source_gem',
    'hexalia:mutavis',
    '#c:ingots/iron',
  ]).id('vyx:apex/biomachinist_1')

  event.shapeless('4x farmersdelight:rich_soil', [
    'createaddition:biomass_pellet',
    'ars_nouveau:magebloom',
    'hexalia:salt',
    'minecraft:dirt',
  ]).id('vyx:apex/biomachinist_2')

  // 18. Rift Express (railbaron, riftarcanist, enchanter)
  // Warp Plates are spent on every station. The Warp Stone recipe needs only a pearl and an emerald.
  event.shapeless('2x waystones:warp_plate', [
    'create:railway_casing',
    'waystones:warp_dust',
    'forbidden_arcanus:xpetrified_orb',
    'apotheosis:gem_dust',
  ]).id('vyx:apex/riftrail_1')

  // =========================================================================
  // FOLDER 2: Apex • War, Steel & Ordnance (8)
  // =========================================================================

  // 19. Dreadnought Raider (artillerist, skycaptain, mariner)
  event.shapeless('6x createbigcannons:packed_gunpowder', [
    'createbigcannons:cast_iron_ingot',
    'immersive_aircraft:propeller',
    'aquamirae:fin',
    'minecraft:gunpowder',
  ]).id('vyx:apex/skyraider_1')

  // 20. Siege Master (contraption, artillerist, slayer)
  event.shapeless('4x createbigcannons:nethersteel_ingot', [
    'create:sturdy_sheet',
    'createbigcannons:cast_iron_ingot',
    'cataclysm:black_steel_ingot',
    'minecraft:netherite_scrap',
  ]).id('vyx:apex/siegemaster_1')

  // 21. Dragonsmith (industrialist, dragonlord, bladeforged)
  // Steel comes from the shared steel tag. The IE steel ingot itself has no live recipe.
  event.shapeless('3x iceandfire:dragonsteel_ice_ingot', [
    '#c:ingots/steel',
    'iceandfire:ice_dragon_blood',
    'silentgear:crimson_steel_ingot',
    'oritech:biosteel_ingot',
  ]).id('vyx:apex/dragonsmith_1')

  // 22. Thaumic Warrior (thaumic, bladeforged, battlemage)
  event.shapeless('3x irons_spellbooks:arcane_ingot', [
    'thaumaturge:ingot_thaumium',
    'silentgear:blaze_gold_ingot',
    'irons_spellbooks:arcane_essence',
    'create_wizardry:arcane_sheet',
  ]).id('vyx:apex/thaumicwarrior_1')

  // 23. Arcane Archer (sourceweaver, ranger, riftarcanist)
  // Reinforced Bow Frames upgrade every bow. Magebloom Fiber makes 4 from 1 magebloom plant.
  event.shapeless('2x simplybows:upgrades/reinforced_bow_frame', [
    'ars_nouveau:source_gem',
    'simplybows:upgrades/enchanted_bow_string',
    'aether:ambrosium_shard',
    'waystones:warp_dust',
  ]).id('vyx:apex/arcanearcher_1')

  // 24. Radiant Paladin (divine, enchanter, bladeforged)
  event.shapeless('2x simplyswords:runic_tablet', [
    'divinerpg:rupee_ingot',
    'apotheosis:gem_fused_slate',
    'silentgear:azure_electrum_ingot',
    'minecraft:gold_ingot',
  ]).id('vyx:apex/radiantpaladin_1')

  // 25. Armored Conductor (railbaron, industrialist, ranger)
  // 2 steel ingots from the shared tag make 3 plates. The casing and handle pay for the extra plate.
  event.shapeless('3x immersiveengineering:plate_steel', [
    'create:railway_casing',
    '#c:ingots/steel',
    '#c:ingots/steel',
    'spartan_weaponry_unofficial:handle',
  ]).id('vyx:apex/ironcommando_1')

  // 26. Aegis Vanguard (network, divine, werewolf)
  // Silver comes from the shared silver tag. The Werewolves silver ingot itself has no live recipe.
  event.shapeless('3x enderio:end_steel_ingot', [
    'enderio:dark_steel_ingot',
    'divinerpg:shadow_bar',
    '#c:ingots/silver',
    'pneumaticcraft:ingot_iron_compressed',
  ]).id('vyx:apex/aegisvanguard_1')

  // =========================================================================
  // FOLDER 3: Apex • Blood, Soul & Dark Arts (8)
  // =========================================================================

  // 27. Sanguine Overlord (vampire, bloodmage, slayer)
  event.shapeless('3x vampirism:blood_infused_enhanced_iron_ingot', [
    'vampirism:blood_infused_iron_ingot',
    'evilcraft:condensed_blood',
    'cataclysm:black_steel_ingot',
    'minecraft:redstone',
  ]).id('vyx:apex/sanguineoverlord_1')

  // 28. Blood Knight (vampire, bladeforged, witch)
  event.shapeless('4x evilcraft:dark_power_gem', [
    'vampiresdelight:blood_pie',
    'silentgear:crimson_iron_ingot',
    'hexerei:blood_bottle',
    'evilcraft:dark_gem',
  ]).id('vyx:apex/bloodknight_1')

  // 29. Warlock (battlemage, demonologist, divine)
  event.shapeless('2x irons_spellbooks:legendary_ink', [
    'irons_spellbooks:epic_ink',
    'occultism:afrit_essence',
    'divinerpg:torridite_ingot',
    'goety:mystic_core',
  ]).id('vyx:apex/warlock_1')

  // 30. Plague Witch (witch, necromancer, druid)
  event.shapeless('4x hexalia:ghost_powder', [
    'hexerei:dried_belladonna_flowers',
    'tombstone:grave_dust',
    'goety:ectoplasm',
    'hexalia:salt',
  ]).id('vyx:apex/plaguewitch_1')

  // 31. Grave Hunter (reaper, slayer, ranger)
  event.shapeless('2x tombstone:impregnated_diamond', [
    'malum:hallowed_gold_ingot',
    'mowziesmobs:naga_fang',
    'spartan_weaponry_unofficial:iron_arrow',
    'minecraft:diamond',
  ]).id('vyx:apex/gravehunter_1')

  // 32. Soul Reaver (reaper, battlemage, bloodmage)
  event.shapeless('3x malum:malignant_pewter_ingot', [
    'malum:soul_stained_steel_ingot',
    'irons_spellbooks:blood_rune',
    'neovitae:tabula_vitae',
    'deeperdarker:soul_dust',
  ]).id('vyx:apex/soulreaver_1')

  // 33. Abyssal Sovereign (necromancer, mariner, bloodmage)
  event.shapeless('3x aquamirae:ship_graveyard_echo', [
    'goety:ectoplasm',
    'goety:ectoplasm',
    'evilcraft:condensed_blood',
    'aquamirae:fin',
  ]).id('vyx:apex/abyssalsovereign_1')

  event.shapeless('2x cataclysm:lacrima', [
    'goety:soul_emerald',
    'aquamirae:abyssal_amethyst',
    'neovitae:tabula_aetherea',
  ]).id('vyx:apex/abyssalsovereign_2')

  // 34. Dread Mechanist (necromancer, contraption, demonologist)
  event.shapeless('4x goety:spirit_fabric', [
    'goety:ectoplasm',
    'create:brass_sheet',
    'occultism:spirit_attuned_gem',
    'minecraft:string',
  ]).id('vyx:apex/dreadmechanist_1')

  // =========================================================================
  // FOLDER 4: Apex • Beasts, Wilds & Primal (8)
  // =========================================================================

  // 35. Moonseer (stargazer, werewolf, druid)
  event.shapeless('4x astralsorcery:stardust', [
    'astralsorcery:illumination_powder',
    '#c:ingots/silver',
    'hexalia:celestial_crystal',
    'minecraft:lapis_lazuli',
  ]).id('vyx:apex/moonseer_1')

  // 36. Wild Warden (beasttamer, ranger, druid)
  event.shapeless('4x simplybows:upgrades/enchanted_bow_string', [
    'naturalist:antler',
    'crittersandcompanions:silk',
    'hexalia:mutavis',
    'minecraft:string',
  ]).id('vyx:apex/wildwarden_1')

  // 37. Wyrmbinder (dragonlord, battlemage, mariner)
  event.shapeless('3x irons_spellbooks:cinder_essence', [
    'iceandfire:fire_dragon_blood',
    'irons_spellbooks:arcane_essence',
    'iceandfire:sea_serpent_scales_blue',
    'minecraft:blaze_rod',
  ]).id('vyx:apex/wyrmbinder_1')

  // 38. Cursebreaker (witch, relichunter, werewolf)
  event.shapeless('4x hexerei:moon_dust', [
    'hexerei:dried_sage_bundle',
    'jewelry:jade',
    'werewolves:dark_pelt',
    'minecraft:glowstone_dust',
  ]).id('vyx:apex/cursebreaker_1')

  // 39. Tidecaller (mariner, sourceweaver, railbaron)
  event.shapeless('3x ars_nouveau:water_essence', [
    'aquamirae:fin',
    'ars_nouveau:source_gem',
    'create:copper_casing',
    'minecraft:prismarine_crystals',
  ]).id('vyx:apex/tidecaller_1')

  // 40. Soul Skinner (reaper, werewolf, riftarcanist)
  event.shapeless('4x malum:eldritch_spirit', [
    'malum:umbral_spirit',
    'werewolves:dark_pelt',
    'waystones:warp_dust',
    'minecraft:ender_eye',
  ]).id('vyx:apex/soulskinner_1')

  // 41. Relic Tamer (relichunter, beasttamer, skycaptain)
  event.shapeless('3x immersive_aircraft:gyroscope', [
    'jewelry:sapphire',
    'crittersandcompanions:dragonfly_wing',
    'aeronautics:levitite',
    'minecraft:compass',
  ]).id('vyx:apex/relictamer_1')

  // 42. Hex Stalker (witch, slayer, dragonlord)
  event.shapeless('3x iceandfire:dragonsteel_lightning_ingot', [
    'hexerei:infused_fabric',
    'cataclysm:ancient_metal_ingot',
    'iceandfire:lightning_dragon_blood',
    'silentgear:tyrian_steel_ingot',
  ]).id('vyx:apex/hexstalker_1')

  // =========================================================================
  // FOLDER 5: Apex • Arcana, Realms & Relics (8)
  // =========================================================================

  // 43. Treasure Hunter (relichunter, realmwalker, riftarcanist)
  // Socket Mounts go into every ring and necklace. Citrine mines from common ore.
  event.shapeless('2x jewelry:socket_mount', [
    'relics:relic_experience_bottle',
    'twilightforest:steeleaf_ingot',
    'undergarden:regalium_crystal',
    'aether:zanite_gemstone',
  ]).id('vyx:apex/treasurehunter_1')

  // 44. Astral Navigator (stargazer, skycaptain, realmwalker)
  event.shapeless('3x astralsorcery:resonating_gem', [
    'astralsorcery:stardust',
    'aeronautics:levitite',
    'deep_aether:skyjade',
    'twilightforest:ironwood_ingot',
  ]).id('vyx:apex/astralnavigator_1')

  // 45. Void Pilgrim (thaumic, realmwalker, demonologist)
  // Twice the Mundabitur Dust of the plain recipe, for outer-realm materials.
  // Moon Dust replaces the purple chalk, which is a lasting tool and not a spent ingredient.
  event.shapeless('8x forbidden_arcanus:mundabitur_dust', [
    'thaumaturge:alumentum',
    'undergarden:utherium_crystal',
    'hexerei:moon_dust',
    'minecraft:phantom_membrane',
  ]).id('vyx:apex/voidpilgrim_1')

  // 46. Starforged (atomic, stargazer, dragonlord)
  event.shapeless('3x oritech:energite_ingot', [
    'mekanism:ingot_refined_obsidian',
    'astralsorcery:starmetal_ingot',
    'iceandfire:dragonbone',
    'powah:crystal_niotic',
  ]).id('vyx:apex/starforged_1')

  // 47. Frontier Fleet (railbaron, artillerist, beasttamer)
  // Fire Controllers direct every cannon. This saves one Precision Mechanism over the plain recipe.
  event.shapeless('2x create_radar:fire_controller', [
    'create:railway_casing',
    'createbigcannons:cast_iron_ingot',
    'wildernature:bison_horn',
    'create:precision_mechanism',
  ]).id('vyx:apex/frontierfleet_1')

  // 48. Runic Mainframe (network, thaumic, vampire)
  event.shapeless('3x ae2:fluix_pearl', [
    'ae2:fluix_crystal',
    'aether:enchanted_gravitite',
    'thaumaturge:essentia_crystal',
    'vampirism:blood_infused_iron_ingot',
  ]).id('vyx:apex/runicmainframe_1')

  // 49. Dimensional Stalker (realmwalker, vampire, beasttamer)
  event.shapeless('3x deeperdarker:resonarium_plate', [
    'deeperdarker:reinforced_echo_shard',
    'vampirism:blood_infused_enhanced_iron_ingot',
    'naturalist:fur',
    'undergarden:cloggrum_ingot',
  ]).id('vyx:apex/dimensionalstalker_1')

  // 50. Chrono-Artificer (atomic, enchanter, necromancer)
  event.shapeless('3x powah:crystal_spirited', [
    'mekanism:alloy_reinforced',
    'create_enchantment_industry:super_experience_nugget',
    'goety:dark_ingot',
    'powah:crystal_niotic',
  ]).id('vyx:apex/chronoartificer_1')

  // =========================================================================
  // 20 NEW PURE PATH MASTERS (51–70)
  // =========================================================================

  // 51. Titan Foundry-Master (contraption, industrialist, atomic)
  event.shapeless('3x mekanism:alloy_reinforced', [
    'create:sturdy_sheet',
    'immersiveengineering:plate_steel',
    'mekanism:alloy_infused',
    'mekanism:enriched_diamond',
  ]).id('vyx:apex/titanfoundry_1')

  event.shapeless('3x oritech:duratium_ingot', [
    'create:brass_ingot',
    'immersiveengineering:ingot_hop_graphite',
    'mekanism:ingot_refined_obsidian',
    'oritech:biosteel_ingot',
  ]).id('vyx:apex/titanfoundry_2')

  // 52. Omnigrid Admiral (railbaron, skycaptain, network)
  event.shapeless('3x ae2:engineering_processor', [
    'create:railway_casing',
    'aeronautics:levitite',
    'ae2:charged_certus_quartz_crystal',
    'ae2:silicon',
  ]).id('vyx:apex/omnigridadmiral_1')

  event.shapeless('2x immersive_aircraft:gyroscope', [
    'railways:track_coupler',
    'aeronautics:levitite',
    'enderio:energetic_alloy_ingot',
    'pneumaticcraft:transistor',
  ]).id('vyx:apex/omnigridadmiral_2')

  // 53. Iron Freight-Master (contraption, railbaron, industrialist)
  event.shapeless('4x create:sturdy_sheet', [
    'create:brass_sheet',
    'create:railway_casing',
    'immersiveengineering:plate_steel',
    'create:electron_tube',
  ]).id('vyx:apex/ironfreightmaster_1')

  event.shapeless('2x immersiveengineering:component_electronic_adv', [
    'create:precision_mechanism',
    'railways:conductor_whistle',
    'immersiveengineering:component_electronic',
    'immersiveengineering:plate_duroplast',
  ]).id('vyx:apex/ironfreightmaster_2')

  // 54. Stratosphere Sovereign (skycaptain, atomic, network)
  event.shapeless('3x pneumaticcraft:advanced_pressure_tube', [
    'aeronautics:levitite',
    'mekanism:hdpe_pellet',
    'pneumaticcraft:ingot_iron_compressed',
    'enderio:vibrant_alloy_ingot',
  ]).id('vyx:apex/stratospheresov_1')

  event.shapeless('2x aeronautics:gyroscopic_propeller_bearing', [
    'immersive_aircraft:enhanced_propeller',
    'mekanism:alloy_reinforced',
    'ae2:calculation_processor',
    'create:precision_mechanism',
  ]).id('vyx:apex/stratospheresov_2')

  // 55. Spellforge Savant (battlemage, thaumic, stargazer)
  event.shapeless('3x irons_spellbooks:arcane_ingot', [
    'irons_spellbooks:arcane_essence',
    'thaumaturge:ingot_thaumium',
    'astralsorcery:starmetal_ingot',
    'minecraft:gold_ingot',
  ]).id('vyx:apex/spellforgesavant_1')

  event.shapeless('3x astralsorcery:glass_lens', [
    'create_wizardry:arcane_sheet',
    'thaumaturge:essentia_crystal',
    'astralsorcery:aquamarine',
    'astralsorcery:stardust',
  ]).id('vyx:apex/spellforgesavant_2')

  // 56. Nexus Archon (sourceweaver, enchanter, riftarcanist)
  event.shapeless('3x ars_nouveau:manipulation_essence', [
    'ars_nouveau:source_gem',
    'apotheosis:gem_dust',
    'waystones:warp_dust',
    'enderscape:nebulite',
  ]).id('vyx:apex/nexusarchon_1')

  event.shapeless('2x apotheosis:sigil_of_socketing', [
    'ars_nouveau:source_gem_block',
    'apotheosis:gem_fused_slate',
    'forbidden_arcanus:aureal_bottle',
    'create_enchantment_industry:super_experience_nugget',
  ]).id('vyx:apex/nexusarchon_2')

  // 57. Arcane Inquisitor (battlemage, sourceweaver, thaumic)
  event.shapeless('3x irons_spellbooks:epic_ink', [
    'irons_spellbooks:arcane_essence',
    'ars_nouveau:source_gem',
    'thaumaturge:salis_mundus',
    'thaumaturge:alumentum',
  ]).id('vyx:apex/arcaneinquisitor_1')

  event.shapeless('3x thaumaturge:plate_thaumium', [
    'create_wizardry:arcane_sheet',
    'ars_nouveau:magebloom_fiber',
    'thaumaturge:ingot_thaumium',
    'thaumaturge:essentia_crystal',
  ]).id('vyx:apex/arcaneinquisitor_2')

  // 58. Celestial Artificer (enchanter, stargazer, riftarcanist)
  event.shapeless('3x astralsorcery:celestial_crystal', [
    'apotheosis:gem_fused_slate',
    'astralsorcery:resonating_gem',
    'eternal_starlight:aethersent_ingot',
    'forbidden_arcanus:stellarite_piece',
  ]).id('vyx:apex/celestialartificer_1')

  // 59. Nightmare Archfiend (vampire, demonologist, necromancer)
  event.shapeless('3x goety:dark_ingot', [
    'vampirism:blood_infused_iron_ingot',
    'occultism:spirit_attuned_gem',
    'goety:cursed_ingot',
    'tombstone:grave_dust',
  ]).id('vyx:apex/nightmaredemon_1')

  // 60. Crimson Soul-Witch (bloodmage, reaper, witch)
  event.shapeless('3x malum:soul_stained_steel_ingot', [
    'neovitae:tabula_robur',
    'malum:wicked_spirit',
    'hexerei:moon_dust',
    'evilcraft:dark_gem',
  ]).id('vyx:apex/crimsonsoulwitch_1')

  // 61. Sanguine Pact-Lord (bloodmage, demonologist, reaper)
  event.shapeless('3x neovitae:ingot_hellforged', [
    'neovitae:tabula_vitae',
    'occultism:iesnium_ingot',
    'malum:hallowed_gold_ingot',
    'evilcraft:dark_power_gem',
  ]).id('vyx:apex/sanguinepactlord_1')

  // 62. Nightshade Sovereign (vampire, necromancer, witch)
  event.shapeless('3x goety:mystic_core', [
    'vampirism:blood_infused_enhanced_iron_ingot',
    'goety:ectoplasm',
    'hexerei:infused_fabric',
    'hexalia:ghost_powder',
  ]).id('vyx:apex/nightshadevampire_1')

  // 63. Vanguard Paragon (bladeforged, slayer, divine)
  event.shapeless('3x silentgear:tyrian_steel_ingot', [
    'silentgear:crimson_steel_ingot',
    'cataclysm:ancient_metal_ingot',
    'divinerpg:shadow_bar',
    'draconicevolution:draconium_ingot',
  ]).id('vyx:apex/vanguardparagon_1')

  // 64. Siege Stalker (ranger, artillerist, relichunter)
  event.shapeless('8x spartan_weaponry_unofficial:explosive_arrow', [
    'simplybows:upgrades/enchanted_bow_string',
    'createbigcannons:packed_gunpowder',
    'relics:relic_experience_bottle',
    'musketmod:cartridge',
  ]).id('vyx:apex/siegestalker_1')

  // 65. Dreadnought Knight (bladeforged, artillerist, slayer)
  event.shapeless('4x createbigcannons:nethersteel_ingot', [
    'silentgear:crimson_steel_ingot',
    'createbigcannons:cast_iron_ingot',
    'cataclysm:black_steel_ingot',
    'immersiveengineering:plate_steel',
  ]).id('vyx:apex/dreadnoughtknight_1')

  // 66. Relic Marksman (ranger, relichunter, divine)
  event.shapeless('3x simplybows:upgrades/reinforced_bow_frame', [
    'simplybows:upgrades/enchanted_bow_string',
    'jewelry:socket_mount',
    'divinerpg:arlemite_ingot',
    'draconicevolution:draconium_ingot',
  ]).id('vyx:apex/relicmarksman_1')

  // 67. Wyrmtide Sovereign (dragonlord, mariner, realmwalker)
  event.shapeless('3x iceandfire:dragonsteel_ice_ingot', [
    'iceandfire:ice_dragon_blood',
    'aquamirae:abyssal_amethyst',
    'undergarden:froststeel_ingot',
    'twilightforest:fiery_ingot',
  ]).id('vyx:apex/wyrmtidesovereign_1')

  // 68. Moongrove Alpha (werewolf, beasttamer, druid)
  event.shapeless('3x werewolves:white_pelt', [
    'werewolves:dark_pelt',
    'naturalist:fur',
    'hexalia:celestial_crystal',
    'hexerei:selenite_shard',
  ]).id('vyx:apex/moongrovealpha_1')

  // 69. Primal Leviathan (werewolf, dragonlord, mariner)
  event.shapeless('3x iceandfire:dragonsteel_lightning_ingot', [
    'werewolves:dark_pelt',
    'iceandfire:lightning_dragon_blood',
    'iceandfire:sea_serpent_scales_blue',
    'aquamirae:ship_graveyard_echo',
  ]).id('vyx:apex/primalleviathan_1')

  // 70. Wildwood Pilgrim (beasttamer, realmwalker, druid)
  event.shapeless('3x undergarden:forgotten_ingot', [
    'wildernature:bison_horn',
    'undergarden:cloggrum_ingot',
    'twilightforest:steeleaf_ingot',
    'hexalia:mutavis',
  ]).id('vyx:apex/wildwoodpilgrim_1')

  // =========================================================================
  // 40 NEW CROSS-PATH HYBRIDS (71–110) — INCLUDING DEEP MULTI-MOD BRIDGES
  // =========================================================================

  // 71. Blood Dragon (dragonlord, bloodmage, vampire) — 3 Signature Bridges
  // Create Spout: infuse Dragonbone with Neo Vitae Life Essence -> Fire Dragon Blood
  event.custom({
    type: 'create:filling',
    ingredients: [
      { item: 'iceandfire:dragonbone' },
      { type: 'neoforge:single', fluid: 'neovitae:essentia_vitae_source', amount: 500 },
    ],
    results: [
      { id: 'iceandfire:fire_dragon_blood' },
    ],
  }).id('vyx:apex/blooddragon_spout_dragon_blood')

  // Neo Vitae Hellfire Forge: Blood-Forged Fire Dragonsteel
  event.custom({
    type: 'neovitae:hellfire_forge',
    drain: 48.0,
    minDrain: 48.0,
    inputs: [
      { item: 'iceandfire:fire_dragon_blood' },
      { item: 'neovitae:tabula_robur' },
      { item: 'vampirism:blood_infused_enhanced_iron_ingot' },
    ],
    output: { count: 2, id: 'iceandfire:dragonsteel_fire_ingot' },
  }).id('vyx:apex/blooddragon_hellfire_dragonsteel')

  // Sanguine Dragon Distillation: Pure Blood 3 via Dragon Blood + Animata Slate
  event.shapeless('2x vampirism:pure_blood_3', [
    'iceandfire:fire_dragon_blood',
    'neovitae:tabula_animata',
    'vampirism:pure_blood_2',
    'evilcraft:dark_power_gem',
  ]).id('vyx:apex/blooddragon_pure_blood')

  // 72. Dragon Sorcerer (dragonlord, sourceweaver, stargazer) — 3 Signature Bridges
  // Astral Sorcery Starlight Infusion: Dragon Scales -> Stardust
  event.custom({
    type: 'astralsorcery:infusion',
    accept_chalice_input: true,
    consume_multiple_fluids: false,
    duration: 180,
    fluid_consumption_chance: 0.1,
    fluid_input: 'astralsorcery:liquid_starlight',
    item_input: { item: 'iceandfire:dragonscales_blue' },
    output: { count: 3, id: 'astralsorcery:stardust' },
  }).id('vyx:apex/dragonsorcerer_starlight_stardust')

  // Ars Nouveau Enchanting Apparatus: Starlit Draconic Upgrade Orbs
  event.custom({
    type: 'ars_nouveau:enchanting_apparatus',
    keepNbtOfReagent: false,
    reagent: { item: 'ars_nouveau:source_gem_block' },
    pedestalItems: [
      { item: 'iceandfire:dragonbone' },
      { item: 'astralsorcery:starmetal_ingot' },
      { item: 'iceandfire:fire_dragon_blood' },
    ],
    result: { count: 2, id: 'irons_spellbooks:upgrade_orb' },
    sourceCost: 2000,
  }).id('vyx:apex/dragonsorcerer_apparatus_upgrade_orb')

  // Dragon Scales + Source Gem + Stardust -> Resonating Gems
  event.shapeless('3x astralsorcery:resonating_gem', [
    'iceandfire:dragonscales_red',
    'ars_nouveau:source_gem',
    'astralsorcery:stardust',
    'eternal_starlight:aethersent_ingot',
  ]).id('vyx:apex/dragonsorcerer_resonating_gem')

  // 73. Dracolich Ascendant (dragonlord, necromancer, divine)
  event.shapeless('3x goety:soul_emerald', [
    'iceandfire:dragonbone',
    'goety:cursed_ingot',
    'divinerpg:shadow_bar',
    'tombstone:essence_of_undeath',
  ]).id('vyx:apex/dracolich_1')

  // 74. Rift-Wyrm Admiral (dragonlord, skycaptain, riftarcanist)
  event.shapeless('3x aeronautics:levitite', [
    'iceandfire:dragonscales_amethyst',
    'aether:enchanted_gravitite',
    'enderscape:nebulite',
    'waystones:warp_dust',
  ]).id('vyx:apex/riftwyrmadmiral_1')

  // 75. Sanguine Mainframe (network, bloodmage, necromancer) — 2 Signature Bridges
  event.shapeless('4x hostilenetworks:prediction_matrix', [
    'ae2:fluix_crystal',
    'neovitae:tabula_robur',
    'goety:ectoplasm',
    'minecraft:clay_ball',
  ]).id('vyx:apex/sanguinemainframe_1')

  event.custom({
    type: 'neovitae:hellfire_forge',
    drain: 40.0,
    minDrain: 40.0,
    inputs: [
      { item: 'ae2:cell_component_4k' },
      { item: 'neovitae:tabula_vitae' },
      { item: 'goety:cursed_ingot' },
    ],
    output: { count: 1, id: 'ae2:cell_component_16k' },
  }).id('vyx:apex/sanguinemainframe_blood_cell')

  // 76. Abyssal Automaton (contraption, network, mariner) — 2 Signature Bridges
  event.shapeless('2x bettertridents:trident_fragment', [
    'create:precision_mechanism',
    'ae2:fluix_crystal',
    'aquamirae:fin',
    'pneumaticcraft:ingot_iron_compressed',
  ]).id('vyx:apex/abyssalautomaton_1')

  event.shapeless('2x aquamirae:abyssal_amethyst', [
    'create:copper_casing',
    'ae2:logic_processor',
    'aquamirae:ship_graveyard_echo',
    'minecraft:prismarine_crystals',
  ]).id('vyx:apex/abyssalautomaton_2')

  // 77. Arc-Reactor Spellsmith (atomic, contraption, battlemage)
  event.shapeless('3x create_wizardry:arcane_sheet', [
    'mekanism:alloy_infused',
    'create:brass_sheet',
    'irons_spellbooks:arcane_ingot',
    'powah:steel_energized',
  ]).id('vyx:apex/arcreactorsmith_1')

  // 78. Crimson Reactor (atomic, bloodmage, thaumic)
  event.shapeless('3x neovitae:tabula_spiritus', [
    'mekanism:alloy_reinforced',
    'neovitae:tabula_robur',
    'thaumaturge:ingot_thaumium',
    'evilcraft:condensed_blood',
  ]).id('vyx:apex/crimsonreactor_1')

  // 79. Cyber-Spellblade (network, battlemage, bladeforged)
  event.shapeless('3x enderio:vibrant_alloy_ingot', [
    'ae2:calculation_processor',
    'irons_spellbooks:arcane_ingot',
    'silentgear:blaze_gold_ingot',
    'enderio:energetic_alloy_ingot',
  ]).id('vyx:apex/cyberspellblade_1')

  // 80. Starlit Iron-Lich (industrialist, necromancer, stargazer) — 2 Signature Bridges
  event.shapeless('2x goety:dark_ingot', [
    'immersiveengineering:plate_steel',
    'goety:cursed_ingot',
    'astralsorcery:stardust',
    'tombstone:grave_dust',
  ]).id('vyx:apex/starlitironlich_1')

  event.custom({
    type: 'astralsorcery:infusion',
    accept_chalice_input: true,
    consume_multiple_fluids: false,
    duration: 200,
    fluid_consumption_chance: 0.1,
    fluid_input: 'astralsorcery:liquid_starlight',
    item_input: { item: 'goety:cursed_ingot' },
    output: { count: 2, id: 'astralsorcery:starmetal_ingot' },
  }).id('vyx:apex/starlitironlich_starmetal')

  // 81. Clockwork Enchanter (contraption, network, enchanter)
  event.shapeless('4x create_enchantment_industry:super_experience_nugget', [
    'create:precision_mechanism',
    'ae2:logic_processor',
    'apotheosis:gem_dust',
    'create:experience_nugget',
  ]).id('vyx:apex/clockworkenchanter_1')

  // 82. Arcane Foundry-Gunner (industrialist, artillerist, thaumic)
  event.shapeless('3x thaumaturge:ingot_void', [
    'immersiveengineering:plate_steel',
    'createbigcannons:nethersteel_ingot',
    'thaumaturge:ingot_thaumium',
    'thaumaturge:salis_mundus',
  ]).id('vyx:apex/arcanefoundry_1')

  // 83. Spirit-Line Express (railbaron, demonologist, druid)
  event.shapeless('3x occultism:spirit_attuned_gem', [
    'create:railway_casing',
    'occultism:burnt_otherstone',
    'hexalia:spirit_powder',
    'minecraft:diamond',
  ]).id('vyx:apex/spiritlineexpress_1')

  // 84. Phantom Coven-Line (railbaron, reaper, witch)
  event.shapeless('4x malum:hallowed_gold_ingot', [
    'create:railway_casing',
    'malum:sacred_spirit',
    'hexerei:moon_dust',
    'minecraft:gold_ingot',
  ]).id('vyx:apex/phantomcovenline_1')

  // 85. Crimson Corsair (skycaptain, sourceweaver, vampire)
  event.shapeless('3x ars_nouveau:air_essence', [
    'aeronautics:levitite',
    'ars_nouveau:source_gem',
    'vampirism:blood_infused_iron_ingot',
    'immersive_aircraft:industrial_gears',
  ]).id('vyx:apex/crimsoncorsair_1')

  // 86. Coven Sky-Fleet (skycaptain, witch, battlemage)
  event.shapeless('3x hexerei:infused_fabric', [
    'immersive_aircraft:hull_reinforcement',
    'hexerei:dried_sage_bundle',
    'irons_spellbooks:arcane_essence',
    'create_wizardry:arcane_sheet',
  ]).id('vyx:apex/covenskyfleet_1')

  // 87. Hellfire War-Train (railbaron, artillerist, demonologist)
  event.shapeless('3x occultism:afrit_essence', [
    'railways:track_coupler',
    'createbigcannons:packed_gunpowder',
    'occultism:spirit_attuned_gem',
    'minecraft:blaze_rod',
  ]).id('vyx:apex/hellfirewartrain_1')

  // 88. Orbital Exterminator (atomic, slayer, realmwalker)
  event.shapeless('3x cataclysm:ancient_metal_ingot', [
    'mekanism:alloy_atomic',
    'cataclysm:black_steel_ingot',
    'deeperdarker:reinforced_echo_shard',
    'undergarden:utherium_crystal',
  ]).id('vyx:apex/orbitalexterminator_1')

  // 89. Iron Reliquary (industrialist, relichunter, enchanter)
  event.shapeless('3x jewelry:socket_mount', [
    'immersiveengineering:plate_steel',
    'relics:relic_experience_bottle',
    'apotheosis:gem_fused_slate',
    'oritech:biosteel_ingot',
  ]).id('vyx:apex/ironrelichunter_1')

  // 90. Leviathan Hunter (mariner, slayer, bladeforged)
  event.shapeless('3x silentgear:crimson_steel_ingot', [
    'aquamirae:abyssal_amethyst',
    'cataclysm:black_steel_ingot',
    'silentgear:crimson_iron_ingot',
    'aquamirae:fin',
  ]).id('vyx:apex/leviathanhunter_1')

  // 91. Mythic Lycan (enchanter, slayer, werewolf)
  event.shapeless('3x apotheosis:sigil_of_enhancement', [
    'apotheosis:gem_dust',
    'legendary_monsters:withered_horn',
    'werewolves:dark_pelt',
    'minecraft:diamond',
  ]).id('vyx:apex/mythiclycan_1')

  // 92. Soul-Forged Executioner (enchanter, slayer, reaper)
  event.shapeless('3x malum:malignant_pewter_ingot', [
    'apotheosis:gem_fused_slate',
    'legendary_monsters:corrupted_soul',
    'malum:soul_stained_steel_ingot',
    'malum:void_salts',
  ]).id('vyx:apex/soulexecutioner_1')

  // 93. Planar Bombardier (artillerist, riftarcanist, realmwalker)
  event.shapeless('3x create_radar:fire_controller', [
    'createbigcannons:nethersteel_ingot',
    'waystones:warp_dust',
    'aether:enchanted_gravitite',
    'create:precision_mechanism',
  ]).id('vyx:apex/planarbombardier_1')

  // 94. Arcane Relic-Marksman (battlemage, ranger, relichunter)
  event.shapeless('3x irons_spellbooks:fire_rune', [
    'irons_spellbooks:blank_rune',
    'simplybows:upgrades/enchanted_bow_string',
    'relics:relic_experience_bottle',
    'irons_spellbooks:cinder_essence',
  ]).id('vyx:apex/arcanerelicshot_1')

  // 95. Dread Cannoneer (reaper, artillerist, mariner)
  event.shapeless('3x cataclysm:lacrima', [
    'malum:wicked_spirit',
    'createbigcannons:nethersteel_ingot',
    'aquamirae:ship_graveyard_echo',
    'aquamirae:abyssal_amethyst',
  ]).id('vyx:apex/dreadartillerist_1')

  // 96. Bloodmoon Predator (vampire, werewolf, ranger) — 2 Signature Bridges
  event.shapeless('12x werewolves:crossbow_arrow_silver_bolt', [
    'vampirism:blood_infused_iron_ingot',
    'werewolves:dark_pelt',
    'simplybows:upgrades/enchanted_bow_string',
    'minecraft:arrow',
  ]).id('vyx:apex/bloodmoonpredator_bolts')

  event.shapeless('2x vampirism:pure_blood_2', [
    'vampirism:vampire_fang',
    'werewolves:werewolf_tooth',
    'naturalist:antler',
    'evilcraft:condensed_blood',
  ]).id('vyx:apex/bloodmoonpredator_pure_blood')

  // 97. Eclipse Harbinger (vampire, stargazer, riftarcanist)
  event.shapeless('4x astralsorcery:nocturnal_powder', [
    'vampirism:blood_infused_iron_ingot',
    'astralsorcery:stardust',
    'enderscape:nebulite',
    'forbidden_arcanus:arcane_crystal',
  ]).id('vyx:apex/eclipseharbinger_1')

  // 98. Demon-Blooded Berserker (werewolf, bladeforged, demonologist)
  event.shapeless('3x silentgear:azure_electrum_ingot', [
    'werewolves:dark_pelt',
    'silentgear:blaze_gold_ingot',
    'occultism:iesnium_ingot',
    'silentgear:azure_silver_ingot',
  ]).id('vyx:apex/demonberserker_1')

  // 99. Crimson Briar-Lord (bloodmage, druid, ranger)
  event.shapeless('3x hexalia:celestial_crystal', [
    'neovitae:tabula_robur',
    'hexalia:mutavis',
    'simplybows:upgrades/enchanted_bow_string',
    'evilcraft:condensed_blood',
  ]).id('vyx:apex/sanguinebotanist_1')

  // 100. Celestial Oracle (stargazer, divine, witch)
  event.shapeless('3x irons_spellbooks:legendary_ink', [
    'astralsorcery:resonating_gem',
    'divinerpg:eden_gem',
    'hexerei:moon_dust',
    'irons_spellbooks:epic_ink',
  ]).id('vyx:apex/celestialoracle_1')

  // 101. Familiar Archon (beasttamer, demonologist, sourceweaver)
  event.shapeless('3x ars_nouveau:conjuration_essence', [
    'crittersandcompanions:silk',
    'occultism:spirit_attuned_gem',
    'ars_nouveau:source_gem',
    'naturalist:antler',
  ]).id('vyx:apex/familiararchon_1')

  // 102. Blighted Reaver (druid, reaper, relichunter)
  event.shapeless('4x malum:eldritch_spirit', [
    'hexalia:ghost_powder',
    'malum:wicked_spirit',
    'relics:relic_experience_bottle',
    'tombstone:essence_of_undeath',
  ]).id('vyx:apex/blightedreaver_1')

  // 103. Rift-Blade Tamer (beasttamer, bladeforged, riftarcanist)
  event.shapeless('2x simplyswords:runic_tablet', [
    'wildernature:bison_horn',
    'silentgear:crimson_steel_ingot',
    'waystones:warp_dust',
    'enderscape:nebulite',
  ]).id('vyx:apex/riftbladetamer_1')

  // 104. Radiant Wild-Hunter (ranger, divine, beasttamer)
  event.shapeless('2x draconicevolution:draconium_core', [
    'simplybows:upgrades/reinforced_bow_frame',
    'divinerpg:rupee_ingot',
    'wildernature:bison_horn',
    'draconicevolution:draconium_ingot',
  ]).id('vyx:apex/radiantwildhunter_1')

  // 105. Tidal Botanist (contraption, mariner, druid)
  event.shapeless('4x hexalia:mutavis', [
    'create:copper_casing',
    'aquamirae:fin',
    'hexalia:salt',
    'twilightforest:steeleaf_ingot',
  ]).id('vyx:apex/tidalbotanist_1')

  // 106. Astral Monarch (divine, skycaptain, relichunter)
  event.shapeless('2x draconicevolution:wyvern_core', [
    'divinerpg:bloodgem',
    'aeronautics:gyroscopic_propeller_bearing',
    'relics:relic_experience_bottle',
    'draconicevolution:draconium_core',
  ]).id('vyx:apex/astralmonarch_1')

  // 107. Void Spellsinger (thaumic, sourceweaver, necromancer)
  event.shapeless('3x ars_nouveau:abjuration_essence', [
    'thaumaturge:ingot_void',
    'ars_nouveau:source_gem',
    'goety:ectoplasm',
    'goety:spirit_fabric',
  ]).id('vyx:apex/voidspellsinger_1')

  // 108. Solar-Forge Warden (atomic, thaumic, witch)
  event.shapeless('3x powah:crystal_niotic', [
    'mekanism:ingot_refined_glowstone',
    'thaumaturge:alumentum',
    'hexerei:moon_dust',
    'powah:crystal_blazing',
  ]).id('vyx:apex/solarforgewarden_1')

  // 109. Safari Foundry (industrialist, beasttamer, realmwalker)
  event.shapeless('3x oritech:adamant_ingot', [
    'immersiveengineering:plate_steel',
    'wildernature:bison_horn',
    'undergarden:cloggrum_ingot',
    'twilightforest:fiery_ingot',
  ]).id('vyx:apex/safarifoundry_1')

  // 110. Moon-Rail Stalker (railbaron, realmwalker, werewolf)
  event.shapeless('3x deeperdarker:resonarium_plate', [
    'create:railway_casing',
    'deeperdarker:reinforced_echo_shard',
    'werewolves:dark_pelt',
    'twilightforest:ironwood_ingot',
  ]).id('vyx:apex/moonrailstalker_1')
})
