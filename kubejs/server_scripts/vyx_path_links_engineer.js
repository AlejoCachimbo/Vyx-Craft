// Vyx-Craft Path Recipe Links: The Engineer
// Connects pairs of mods within the six Engineer specialized paths using KubeJS 7
// replaceInput on mid- and late-game crafting recipes. Zero starter machines,
// basic casings, wrenches, guide books, or recipes touched by other scripts.

ServerEvents.recipes(event => {
  // =========================================================================
  // 1. CONTRAPTION ENGINEER (Create Connected / Extra Gauges / Factory Logistics)
  // =========================================================================

  // Kinetic Battery needs an Extra Gauges Logic Gauge to regulate rotational storage and discharge.
  event.replaceInput(
    { id: 'create_connected:crafting/kinetics/kinetic_battery' },
    'minecraft:redstone',
    'extra_gauges:logic_gauge'
  )

  // Bottler (Jar Packager) uses a Create Connected Fluid Vessel as its internal fluid buffer.
  event.replaceInput(
    { id: 'create_factory_logistics:jar_packager' },
    'minecraft:iron_ingot',
    'create_connected:fluid_vessel'
  )

  // =========================================================================
  // 2. RAIL BARON (Mobile Packages / Factory Logistics / CRN / Steam 'n' Rails)
  // =========================================================================

  // Robo Bee Port binds to Create Factory Logistics Network Links to route airborne stock orders.
  event.replaceInput(
    { id: 'create_mobile_packages:bee_port' },
    'create:transmitter',
    'create_factory_logistics:network_link'
  )

  // CRN Advanced Display boards read Steam 'n' Rails Semaphores for live junction and arrival status.
  event.replaceInput(
    { id: 'createrailwaysnavigator:advanced_display' },
    '#c:plates/obsidian',
    'railways:semaphore'
  )

  // =========================================================================
  // 3. HEAVY INDUSTRIALIST (Diesel Generators / PneumaticCraft / IE / Oritech)
  // =========================================================================

  // Distillation Controller monitors fractionating column pressure with a PneumaticCraft Pressure Gauge.
  event.replaceInput(
    { id: 'createdieselgenerators:crafting/distillation_controller' },
    'minecraft:clock',
    'pneumaticcraft:pressure_gauge'
  )

  // Huge Diesel Engine builds its reinforced cylinder block from an IE Heavy Engineering Block.
  event.replaceInput(
    { id: 'createdieselgenerators:crafting/huge_diesel_engine' },
    'minecraft:flint_and_steel',
    'immersiveengineering:heavy_engineering'
  )

  // Oritech Enderic Laser Arm draws high-voltage power through an IE High-Voltage Coil Block.
  event.replaceInput(
    { id: 'oritech:crafting/laserarm' },
    '#c:ingots/electrum',
    'immersiveengineering:coil_hv'
  )

  // =========================================================================
  // 4. ATOMIC SCIENTIST (Mekanism Lasers / Powah / Mekanism / Extras / AE2)
  // =========================================================================

  // Mekanism Lasers Advanced Laser focuses its energy beam through Powah Blazing Crystals.
  event.replaceInput(
    { id: 'mekanism_lasers:advanced_laser' },
    '#c:ingots/osmium',
    'powah:crystal_blazing'
  )

  // Powah Nitro Reactor blocks stabilize nuclear output around a Mekanism Atomic Alloy core.
  event.replaceInput(
    { id: 'powah:crafting/reactor_nitro' },
    'powah:uraninite',
    'mekanism:alloy_atomic'
  )

  // Mekanism Extras Naquadah Reactor Controller shields its core viewport with AE2 Quartz Vibrant Glass.
  event.replaceInput(
    { id: 'mekanism_extras:naquadah_reactor/controller' },
    '#c:glass_panes',
    'ae2:quartz_vibrant_glass'
  )

  // =========================================================================
  // 5. NETWORK ARCHITECT (Ender IO / AE2 / MEGA Cells / Sophisticated / Avionics)
  // =========================================================================

  // Ender IO Slice'N'Splice wires bio-neural logic circuits using an AE2 Calculation Processor.
  event.replaceInput(
    { id: 'enderio:slice_and_splice' },
    'minecraft:iron_bars',
    'ae2:calculation_processor'
  )

  // MEGA Cells 1M Storage Component packs a Sophisticated Storage Stack Upgrade Tier 2 for high-density storage.
  event.replaceInput(
    { id: 'megacells:cells/cell_component_1m' },
    'ae2:quartz_vibrant_glass',
    'sophisticatedstorage:stack_upgrade_tier_2'
  )

  // Create Avionics Controller locks onto long-range telemetry using an Ender IO Pulsating Crystal.
  event.replaceInput(
    { id: 'create_avionics:avionics_controller' },
    'create:electron_tube',
    'enderio:pulsating_crystal'
  )

  // =========================================================================
  // 6. PRESSURE TECHNICIAN (PneumaticCraft / Mekanism / HNN / Immersive Machinery)
  // =========================================================================

  // PneumaticCraft Flux Compressor converts grid FE into 20-bar air via a Mekanism Energy Tablet.
  event.replaceInput(
    { id: 'pneumaticcraft:flux_compressor' },
    'minecraft:blast_furnace',
    'mekanism:energy_tablet'
  )

  // HNN Loot Fabricator drives its drop-synthesis controller with a PneumaticCraft Finished PCB.
  event.replaceInput(
    { id: 'hostilenetworks:loot_fabricator' },
    'minecraft:comparator',
    'pneumaticcraft:printed_circuit_board'
  )

  // Immersive Machinery Tunnel Digger reinforces its bore chassis with a PneumaticCraft Compressed Iron Block.
  event.replaceInput(
    { id: 'immersive_machinery:tunnel_digger' },
    'minecraft:iron_block',
    'pneumaticcraft:compressed_iron_block'
  )
})
