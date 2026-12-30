// Vyx-Craft Warrior Path Cross-Mod Recipe Links (NeoForge 1.21.1 · KubeJS 7)
// Connects the mods of each Warrior specialized path via single-ingredient replaceInput links
// on mid/late crafting recipes. Verified deadlock-free with linkcheck.py and collision-free
// against all other kubejs/server_scripts files.

ServerEvents.recipes(event => {
  // =========================================================================
  // 1. BLADE-FORGED KNIGHT (Silent Gear, Immersive Armors, L2 Weaponry, Apotheosis, Thaumaturge)
  // =========================================================================

  // Grading Silent Gear alloys uses Apotheosis Gem Dust to calibrate material tiers
  event.replaceInput({ id: 'silentgear:material_grader' }, '#c:gems/quartz', 'apotheosis:gem_dust')

  // Heavy plate armor is reinforced with Silent Gear Crimson Iron instead of plain iron
  event.replaceInput({ id: 'immersive_armors:heavy_chestplate' }, 'minecraft:iron_ingot', 'silentgear:crimson_iron_ingot')

  // Bracing an L2 Weaponry Diamond Plate Shield uses Thaumaturge Thaumium for shock absorption
  event.replaceInput({ id: 'l2weaponry:generated/craft/diamond_plate_shield' }, 'l2weaponry:reinforced_handle', 'thaumaturge:ingot_thaumium')

  // =========================================================================
  // 2. RANGER (Spartan Weaponry, Ars Nouveau, Aquamirae, Naturalist, Immersive Armors)
  // =========================================================================

  // Binding a Large Quiver Brace with Ars Nouveau Magebloom Fiber strengthens high-capacity quivers
  event.replaceInput({ id: 'spartan_weaponry_unofficial:large_quiver_brace' }, '#c:strings', 'ars_nouveau:magebloom_fiber')

  // Lining an Aquamirae Salvager Suit with Naturalist Fur insulates Rangers in the frozen Ice Maze
  event.replaceInput({ id: 'aquamirae:salvager_suit' }, 'minecraft:leather', 'naturalist:fur')

  // Plating an Immersive Armors Prismarine Chestplate with Aquamirae Fins ties coastal hunting to sea armor
  event.replaceInput({ id: 'immersive_armors:prismarine_chestplate' }, 'minecraft:prismarine_shard', 'aquamirae:fin')

  // =========================================================================
  // 3. ARTILLERIST (Create Big Cannons, PneumaticCraft, Immersive Engineering, Create Avionics, ComputerCraft)
  // =========================================================================

  // A PneumaticCraft Pressure Tube powers the ramming stroke of a Create Big Cannons Cannon Loader
  event.replaceInput({ id: 'createbigcannons:cannon_loader' }, 'create:piston_extension_pole', 'pneumaticcraft:pressure_tube')

  // Reinforcing a PneumaticCraft Sentry Turret chassis with Immersive Engineering Steel handles sustained recoil
  event.replaceInput({ id: 'pneumaticcraft:sentry_turret' }, '#c:ingots/compressed_iron', '#c:ingots/steel')

  // A ComputerCraft Wired Modem feeds target telemetry into the Create Avionics Radar Mk.1
  event.replaceInput({ id: 'create_avionics:radar_mk1' }, 'create:electron_tube', 'computercraft:wired_modem')

  // =========================================================================
  // 4. DRAGONLORD (Ice and Fire, Werewolves, Draconic Evolution)
  // =========================================================================

  // Banding a Dragon Bone Flute with Werewolves Silver links beast-hunter metallurgy to dragon taming
  event.replaceInput({ id: 'iceandfire:dragon_flute' }, '#c:ingots/iron', '#c:ingots/silver')

  // An Ice and Fire Dragonbone core channels Draconic Fusion energy inside each Basic Crafting Injector
  event.replaceInput({ id: 'draconicevolution:machines/basic_crafting_injector' }, '#c:storage_blocks/iron', 'iceandfire:dragonbone')

  // =========================================================================
  // 5. RELIC HUNTER (Jewelry, Apotheosis, Sophisticated Backpacks)
  // =========================================================================

  // Setting a Jewelry Socket Mount binds Apotheosis Gem Dust into ring and necklace bezels
  event.replaceInput({ id: 'jewelry:socket_mount' }, 'minecraft:diamond', 'apotheosis:gem_dust')

  // A Backpack Anvil Upgrade uses a Jewelry Socket Mount so Relic Hunters can reforge and socket gear in the field
  event.replaceInput({ id: 'sophisticatedbackpacks:anvil_upgrade' }, '#c:gems/diamond', 'jewelry:socket_mount')

  // =========================================================================
  // 6. BOSS SLAYER (Simply Cataclysm, Goety, L2Hostility, DivineRPG)
  // =========================================================================

  // Riveting a Simply Cataclysm Witherite Halberd with Goety Cursed Metal binds Harbinger steel with dark ironwork
  event.replaceInput({ id: 'simplycataclysm:witherite_halberd' }, 'minecraft:iron_nugget', 'goety:cursed_ingot')

  // Framing L2Hostility Detector Glasses in DivineRPG Arlemite lets Boss Slayers read hostile mob traits before engaging
  event.replaceInput({ id: 'l2hostility:detector_glasses' }, 'minecraft:iron_ingot', 'divinerpg:arlemite_ingot')
})
