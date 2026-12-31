// Vyx-Craft Primordial Path Recipe Links (10 new Primordial links + 16 preserved legacy Voyager links)
// Each link replaces ONE ingredient of a mid or late crafting recipe in mod A with a same- or lower-stage
// renewable/common item from mod B so Primordial and cross-path mods feed each other without creating loops.

ServerEvents.recipes(event => {
  // =========================================================================
  // 1. ABYSSAL MARINER (Aquamirae, Ice & Fire, Better Tridents, Cataclysm)
  // =========================================================================

  // Aquamirae ships the Tempest Trident with no recipe and no drop, so it was creative-only.
  event.shaped('aquamirae:tempest_trident', [
    ' AA',
    'EVA',
    'TE '
  ], {
    A: 'aquamirae:abyssal_amethyst',
    E: 'aquamirae:ship_graveyard_echo',
    V: 'aquamirae:maelstrom_vestige',
    T: 'minecraft:trident'
  }).id('vyx:tempest_trident')

  // The Ominous Conch calls the Shell Beast, but Hybrid Aquatic gives it no recipe and no drop.
  event.shapeless('hybrid_aquatic:ominous_conch', [
    'hybrid_aquatic:karkinos_claw',
    'hybrid_aquatic:black_pearl',
    'minecraft:echo_shard',
    '3x minecraft:nautilus_shell'
  ]).id('vyx:ominous_conch')

  // Aquamirae Shatterblade links Ice & Fire Sea Serpent hunting directly into deep-sea blades.
  event.replaceInput({ id: 'aquamirae:shatterblade' }, 'minecraft:diamond', 'iceandfire:sea_serpent_fang')

  // Better Tridents reforging requires Aquamirae Fins from the frozen Ice Maze.
  event.replaceInput({ id: 'bettertridents:trident' }, 'minecraft:prismarine_shard', 'aquamirae:fin')

  // Cataclysm Azure Sea Shield draws upon Ice & Fire Shiny Scales from Sea Serpents.
  event.replaceInput({ id: 'cataclysm:azure_sea_shield' }, 'minecraft:gold_ingot', 'iceandfire:shiny_scales')

  // =========================================================================
  // 2. BEAST TAMER (Naturalist, Critters & Companions, Species, Mobs of Mythology)
  // =========================================================================

  // Naturalist Whistle weaves Critters & Companions Silk for durable companion calls.
  event.replaceInput({ id: 'naturalist:whistle' }, 'minecraft:string', 'crittersandcompanions:silk')

  // Critters & Companions Silk Lead binds with Naturalist Glow Goop instead of vanilla slime.
  event.replaceInput({ id: 'crittersandcompanions:silk_lead' }, '#c:slime_balls', 'naturalist:glow_goop')

  // Species Crankbow braces its rapid-firing frame with Mobs of Mythology Bronze.
  event.replaceInput({ id: 'species:crankbow' }, 'minecraft:iron_ingot', 'mobs_of_mythology:bronze_ingot')

  // Species Harpoon tips its reel with a Critters & Companions Pearl.
  event.replaceInput({ id: 'species:harpoon' }, 'minecraft:copper_ingot', 'crittersandcompanions:pearl')

  // =========================================================================
  // 3. VERDANT DRUID (Hexalia, Hexerei, Twilight Forest, Aether, Undergarden)
  // =========================================================================

  // Hexalia Spiritroot Tether weaves Twilight Forest Liveroot into its living cord.
  event.replaceInput({ id: 'hexalia:spiritroot_tether' }, 'minecraft:string', 'twilightforest:liveroot')

  // Hexalia Dreamcatcher threads Aether Aechor Petals into its dream-warding weave.
  event.replaceInput({ id: 'hexalia:dreamcatcher' }, 'minecraft:feather', 'aether:aechor_petal')

  // Hexerei Willow Drying Rack binds with Undergarden Droopvines for subterranean herb curing.
  event.replaceInput({ id: 'hexerei:willow_drying_rack' }, 'minecraft:stick', 'undergarden:droopvine_item')

  // Hexalia Censer burns cured Hexerei Dried Sage instead of plain brick.
  event.replaceInput({ id: 'hexalia:censer' }, 'minecraft:brick', 'hexerei:dried_sage')

  // =========================================================================
  // 4. REALM STALKER (Preserved from Voyager: Waystones, Sophisticated Backpacks, Aether, Aether's Delight)
  // =========================================================================

  // Waystones Warp Plate uses Aether Holystone Bricks to anchor dimensional travel pads.
  event.replaceInput({ id: 'waystones:warp_plate' }, 'minecraft:stone_bricks', 'aether:holystone_bricks')

  // Sophisticated Backpacks Feeding Upgrade uses an Aether's Delight White Apple Pie for long realm delves.
  event.replaceInput({ id: 'sophisticatedbackpacks:feeding_upgrade' }, 'minecraft:glistering_melon_slice', 'aethersdelight:white_apple_pie')

  // =========================================================================
  // 5. PRESERVED CROSS-PATH LINKS (Sky Captain, Divine Champion, Star Path, MineColonies, Kitchen)
  // Kept intact so surviving Engineer/Warrior/Archmage/baseline recipes never break.
  // =========================================================================

  // Stellaris Water Separator uses a Mekanism Basic Control Circuit to regulate planetary oxygen splitting.
  event.replaceInput({ id: 'stellaris:misc/water_separator' }, 'minecraft:lapis_lazuli', 'mekanism:basic_control_circuit')

  // Ad Astra Energizer uses a Stellaris Heavy Metal Ingot, uniting Stellaris and Ad Astra into one Star Path.
  event.replaceInput({ id: 'ad_astra:energizer' }, 'minecraft:diamond_block', 'stellaris:heavy_metal_ingot')

  // Ad Astra Giselle Addon Fuel Loader uses a Create Fluid Tank for automated launch pad fueling.
  event.replaceInput({ id: 'ad_astra_giselle_addon:crafting/fuel_loader' }, 'minecraft:bucket', 'create:fluid_tank')

  // Immersive Aircraft Nether Engine uses a Simulated Engine Assembly to tie aircraft refits to physics flight.
  event.replaceInput({ id: 'immersive_aircraft:nether_engine' }, 'minecraft:magma_cream', 'simulated:engine_assembly')

  // Aeroworks Control Desk uses a Create Avionics Barometer for cockpit altitude instrumentation.
  event.replaceInput({ id: 'aeroworks:control_desk' }, 'create:transmitter', 'create_avionics:barometer')

  // Create Submarine Sonar uses a Create Radar Sonar Sensor for underwater navigation.
  event.replaceInput({ id: 'create_submarine:sonar' }, 'minecraft:amethyst_shard', 'create_radar:sonar_sensor')

  // Draconic Evolution Energy Pylon uses a DivineRPG Eden Gem to focus dimensional energy transfer.
  event.replaceInput({ id: 'draconicevolution:machines/energy_pylon' }, '#c:gems/emerald', 'divinerpg:eden_gem')

  // Draconic Evolution Dislocator uses Apotheosis Gem Dust to stabilize point-to-point teleports.
  event.replaceInput({ id: 'draconicevolution:tools/dislocator' }, 'minecraft:blaze_powder', 'apotheosis:gem_dust')

  // DivineRPG Mortum Blade uses an Ice and Fire Dragon Bone hilt for high-tier Twilight combat.
  event.replaceInput({ id: 'divinerpg:shaped/mortum_blade' }, '#c:rods/wooden', 'iceandfire:dragonbone')

  // MineColonies University Hut uses an Ars Nouveau Source Gem to fuel colony research.
  event.replaceInput({ id: 'minecolonies:blockhutuniversity' }, 'minecraft:book', 'ars_nouveau:source_gem')

  // MineColonies Hospital Hut uses Farmer's Delight Chicken Soup to provision town healers.
  event.replaceInput({ id: 'minecolonies:blockhuthospital' }, 'minecraft:carrot', 'farmersdelight:chicken_soup')

  // Twilight Delight Maze Stove uses a Create Blaze Burner for high-heat realm cooking.
  event.replaceInput({ id: 'twilightdelight:maze_stove' }, 'minecraft:campfire', 'create:blaze_burner')

  // Twilight Delight Fiery Cooking Pot upgrades a Hexalia Small Cauldron for high-tier realm stews.
  event.replaceInput({ id: 'twilightdelight:fiery_cooking_pot' }, 'minecraft:water_bucket', 'hexalia:small_cauldron')

  // Eternal Starlight Delight Starlight Stove upgrades an Aether's Delight Holystone Stove for Tier 3 kitchens.
  event.replaceInput({ id: 'eternal_starlight_delight:starlight_stove' }, 'eternal_starlight:torreya_campfire', 'aethersdelight:holystone_stove')
})
