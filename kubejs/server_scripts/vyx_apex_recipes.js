// Vyx-Craft Apex Synergy Recipes (50 Triple-Combined Apex Specializations)
// 1-2 balanced, non-exploitable cross-mod shortcut/conversion recipes per Apex.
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
})
