// Vyx-Craft Voyager Path Recipe Links (16 cross-mod links across all 6 Voyager specializations)
// Each link replaces ONE ingredient of a mid or late crafting recipe in mod A with a same- or lower-stage
// renewable/common item from mod B so Voyager mods feed each other without creating loops.

ServerEvents.recipes(event => {
  // =========================================================================
  // 1. STAR PATH ASTRONAUT (Astral Sorcery, Eternal Starlight, Stellaris, Ad Astra, Mekanism, Create)
  // =========================================================================

  // Stellaris Water Separator uses a Mekanism Basic Control Circuit to regulate planetary oxygen splitting.
  event.replaceInput({ id: 'stellaris:misc/water_separator' }, 'minecraft:lapis_lazuli', 'mekanism:basic_control_circuit')

  // Ad Astra Energizer uses a Stellaris Heavy Metal Ingot, uniting Stellaris and Ad Astra into one Star Path.
  event.replaceInput({ id: 'ad_astra:energizer' }, 'minecraft:diamond_block', 'stellaris:heavy_metal_ingot')

  // Ad Astra Giselle Addon Fuel Loader uses a Create Fluid Tank for automated launch pad fueling.
  event.replaceInput({ id: 'ad_astra_giselle_addon:crafting/fuel_loader' }, 'minecraft:bucket', 'create:fluid_tank')

  // =========================================================================
  // 2. SKY CAPTAIN (Immersive Aircraft, Simulated, Aeroworks, Avionics, Submarine, Radar)
  // =========================================================================

  // Immersive Aircraft Nether Engine uses a Simulated Engine Assembly to tie aircraft refits to physics flight.
  event.replaceInput({ id: 'immersive_aircraft:nether_engine' }, 'minecraft:magma_cream', 'simulated:engine_assembly')

  // Aeroworks Control Desk uses a Create Avionics Barometer for cockpit altitude instrumentation.
  event.replaceInput({ id: 'aeroworks:control_desk' }, 'create:transmitter', 'create_avionics:barometer')

  // Create Submarine Sonar uses a Create Radar Sonar Sensor for underwater navigation.
  event.replaceInput({ id: 'create_submarine:sonar' }, 'minecraft:amethyst_shard', 'create_radar:sonar_sensor')

  // =========================================================================
  // 3. REALM WALKER (Waystones, Sophisticated Backpacks, Aether, Aether's Delight)
  // =========================================================================

  // Waystones Warp Plate uses Aether Holystone Bricks to anchor dimensional travel pads.
  event.replaceInput({ id: 'waystones:warp_plate' }, 'minecraft:stone_bricks', 'aether:holystone_bricks')

  // Sophisticated Backpacks Feeding Upgrade uses an Aether's Delight White Apple Pie for long realm delves.
  event.replaceInput({ id: 'sophisticatedbackpacks:feeding_upgrade' }, 'minecraft:glistering_melon_slice', 'aethersdelight:white_apple_pie')

  // =========================================================================
  // 4. DIVINE CHAMPION (DivineRPG, Draconic Evolution, Apotheosis, Ice and Fire)
  // =========================================================================

  // Draconic Evolution Energy Pylon uses a DivineRPG Eden Gem to focus dimensional energy transfer.
  event.replaceInput({ id: 'draconicevolution:machines/energy_pylon' }, '#c:gems/emerald', 'divinerpg:eden_gem')

  // Draconic Evolution Dislocator uses Apotheosis Gem Dust to stabilize point-to-point teleports.
  event.replaceInput({ id: 'draconicevolution:tools/dislocator' }, 'minecraft:blaze_powder', 'apotheosis:gem_dust')

  // DivineRPG Mortum Blade uses an Ice and Fire Dragon Bone hilt for high-tier Twilight combat.
  event.replaceInput({ id: 'divinerpg:shaped/mortum_blade' }, '#c:rods/wooden', 'iceandfire:dragonbone')

  // =========================================================================
  // 5. COLONY GOVERNOR (MineColonies, Ars Nouveau, Farmer's Delight)
  // =========================================================================

  // MineColonies University Hut uses an Ars Nouveau Source Gem to fuel colony research.
  event.replaceInput({ id: 'minecolonies:blockhutuniversity' }, 'minecraft:book', 'ars_nouveau:source_gem')

  // MineColonies Hospital Hut uses Farmer's Delight Chicken Soup to provision town healers.
  event.replaceInput({ id: 'minecolonies:blockhuthospital' }, 'minecraft:carrot', 'farmersdelight:chicken_soup')

  // =========================================================================
  // 6. GRAND CHEF (Create, Twilight Delight, Farmer's Spell, Hexalia, Aether's Delight, Starlight Delight)
  // =========================================================================

  // Twilight Delight Maze Stove uses a Create Blaze Burner for high-heat realm cooking.
  event.replaceInput({ id: 'twilightdelight:maze_stove' }, 'minecraft:campfire', 'create:blaze_burner')

  // Twilight Delight Fiery Cooking Pot upgrades a Hexalia Small Cauldron for high-tier realm stews.
  event.replaceInput({ id: 'twilightdelight:fiery_cooking_pot' }, 'minecraft:water_bucket', 'hexalia:small_cauldron')

  // Eternal Starlight Delight Starlight Stove upgrades an Aether's Delight Holystone Stove for Tier 3 kitchens.
  event.replaceInput({ id: 'eternal_starlight_delight:starlight_stove' }, 'eternal_starlight:torreya_campfire', 'aethersdelight:holystone_stove')
})
