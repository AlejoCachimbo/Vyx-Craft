"""Branching FTB Quest trees for Powah!, Oritech, and HNN/Transport Automation."""

TREES = [{'slug': 'powah',
  'group': 'engineering',
  'title': 'Powah! • Energizing, Reactors & Wireless FE',
  'icon': 'powah:energizing_orb',
  'quests': [{'id': 'pow_paste',
              'title': 'Dielectric Paste & Casings',
              'subtitle': 'Powah! • Insulating Core Material',
              'x': 0.0,
              'y': 0.0,
              'shape': 'rsquare',
              'deps': [],
              'item': 'powah:dielectric_paste*16 powah:dielectric_casing',
              'icon': 'powah:dielectric_paste',
              'xp': 30,
              'reward': 'powah:dielectric_paste*16 powah:wrench',
              'desc': ['Craft Dielectric Paste from coal, clay balls, and either a lava bucket (24 paste) '
                       'or blaze powder (16 paste). Combine paste with iron bars into vertical and '
                       'horizontal Dielectric Rods to frame your first Dielectric Casings.',
                       'Keep a Powah! Wrench on your hotbar. Right-clicking cable connectors cycles pull, '
                       'push, and disabled modes whenever FE appears stuck inside a generator.'],
              'legacy': 'guide_powah_oritech_power:pow_paste'},
             {'id': 'pow_starter_gen',
              'title': 'Starter Generators',
              'subtitle': 'Powah! • Furnator, Magmator & Thermo',
              'x': 2.5,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['pow_paste'],
              'item': 'powah:furnator_starter',
              'xp': 40,
              'reward': 'powah:thermoelectric_plate*2 powah:capacitor_basic_tiny*4',
              'desc': ['Build your first Starter generator: the Furnator burns solid fuel at 55 FE/t, the '
                       'Magmator consumes lava at 50 FE/t, the Thermo Generator runs passively over heat '
                       'plus water at 30 FE/t, and Solar Panels yield 15 FE/t.',
                       'Vyx-Craft tunes Starter, Basic, and Hardened tiers on a lean exponential curve so '
                       'early blocks stay compact while later realm-gated tiers deliver huge jumps in '
                       'output.'],
              'legacy': 'guide_powah_oritech_power:pow_starter_gen'},
             {'id': 'pow_energizing',
              'title': 'Energizing Orb & Rods',
              'subtitle': 'Powah! • Wireless Material Infusion',
              'x': 5.0,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['pow_starter_gen'],
              'item': 'powah:energizing_orb powah:energizing_rod_starter',
              'icon': 'powah:energizing_orb',
              'xp': 55,
              'reward': 'powah:energizing_rod_basic*2 powah:dry_ice*4',
              'desc': ['Place an Energizing Orb in the center of your workshop and mount one or more '
                       'Energizing Rods within four blocks of it. Always feed FE cables into the '
                       'Energizing Rods—never the Orb itself.',
                       'Insert ingredients into the Orb to energize iron and gold into Energized Steel, '
                       'blaze rods into Blazing Crystals, raw Uraninite into refined Uraninite, and two '
                       'Blue Ice into Dry Ice coolant.'],
              'legacy': 'guide_powah_oritech_power:pow_energizing'},
             {'id': 'pow_basic',
              'title': 'Basic Thermo & Furnator Tier',
              'subtitle': 'Powah! • Hands-Free 90 FE/t Base Power',
              'x': 7.5,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['pow_energizing'],
              'item': 'powah:thermo_generator_basic',
              'xp': 65,
              'reward': 'powah:capacitor_basic*4 minecraft:lava_bucket',
              'desc': ['Upgrade your starter generator into the Basic tier using Basic Capacitors and '
                       'Dielectric Casings. A Basic Thermo Generator outputs 90 FE/t continuously when '
                       'placed over lava or magma with water piped in, while Basic Furnators hit 160 FE/t.',
                       'Pair a Basic Thermo Generator with an infinite water sink to run your Energizing '
                       'Rods, AE2 storage network, and early Oritech Pulverizer completely hands-free.'],
              'legacy': 'guide_powah_oritech_power:pow_basic'},
             {'id': 'pow_hardened',
              'title': 'Hardened Tier & Energized Steel',
              'subtitle': 'Powah! • 450 FE/t & Tech T1 Synergy',
              'x': 10.0,
              'y': 0.0,
              'shape': 'square',
              'deps': ['pow_basic'],
              'item': 'powah:steel_energized*4 powah:capacitor_hardened*2',
              'icon': 'powah:steel_energized',
              'xp': 80,
              'reward': 'powah:energizing_rod_hardened*2 powah:steel_energized*4',
              'desc': ['Energize one iron ingot and one gold ingot in the Energizing Orb to forge two '
                       'Energized Steel. Upgrading to Hardened tier lifts Furnators to 450 FE/t, Magmators '
                       'to 420 FE/t, Thermo Generators to 280 FE/t, and Reactors to 1,600 FE/t.',
                       'Energized Steel also serves as a Tech Tier 1 component in Vyx-Craft and powers '
                       'cross-mod shortcuts like the 2x Oritech Machine Core 2 and 3x Occultism Spirit '
                       'Capacitor recipes.'],
              'legacy': 'guide_powah_oritech_power:pow_hardened'},
             {'id': 'pow_blazing',
              'title': 'Blazing Crystals',
              'subtitle': 'Powah! • Tier 2 Nether Power Baseline',
              'x': 12.5,
              'y': 0.0,
              'shape': 'square',
              'deps': ['pow_hardened'],
              'item': 'powah:crystal_blazing*4',
              'xp': 100,
              'reward': 'powah:blazing_crystal_block*1 powah:capacitor_blazing*2',
              'desc': ['Energize Blaze Rods (or four Blaze Powder) inside the Energizing Orb to synthesize '
                       'Blazing Crystals. Blazing tier marks the 1.00x Tier 2 baseline: 1,200 FE/t '
                       'Furnators, 1,100 FE/t Magmators, and 800 FE/t Thermo Generators.',
                       'Place a Blazing Crystal Block directly underneath a Thermo Generator to '
                       'supercharge its heat multiplier well beyond lava or magma blocks.'],
              'legacy': 'guide_powah_oritech_power:pow_blazing'},
             {'id': 'pow_reactor_blazing',
              'title': 'Blazing Uraninite Reactor',
              'subtitle': 'Powah! • Safe 4,500 FE/t Multiblock',
              'x': 15.0,
              'y': 0.0,
              'shape': 'octagon',
              'deps': ['pow_blazing'],
              'item': 'powah:reactor_blazing*4',
              'icon': 'powah:reactor_blazing',
              'xp': 140,
              'reward': 'powah:uraninite*16 powah:dry_ice*8',
              'desc': ['Carry thirty-six Blazing Reactor blocks of the same tier and place one on a clear '
                       '3x4 footprint to auto-assemble the full reactor multiblock. In Vyx-Craft, a '
                       'Blazing Reactor generates 4,500 FE/t with a 10M FE buffer.',
                       'Feed refined Uraninite as fuel, add coal and redstone for bonus efficiency and '
                       'output, and supply water plus Dry Ice as coolant. Powah! reactors never explode, '
                       'making them the safest high-output power backbone.'],
              'legacy': 'guide_powah_oritech_power:pow_reactor_blazing'},
             {'id': 'pow_niotic',
              'title': 'Niotic Crystal',
              'subtitle': 'Realm Gate • Eternal Starlight Aethersent',
              'x': 17.5,
              'y': 0.0,
              'shape': 'diamond',
              'deps': ['pow_reactor_blazing'],
              'item': 'powah:crystal_niotic*2',
              'xp': 185,
              'reward': 'powah:capacitor_niotic*2 powah:energizing_rod_niotic*1',
              'desc': ['In Vyx-Craft, Niotic Crystals are gated behind the Eternal Starlight dimension: '
                       'craft two Niotic Crystals from Aethersent Ingots, Blazing Crystals, and a Tech '
                       'Tier 2 component.',
                       'Dragon-slayer shortcut: combining a Lightning Dragon Heart with an Aethersent '
                       'Ingot and Energized Steel yields three Niotic Crystals via remembrance crafting.'],
              'legacy': 'guide_powah_oritech_power:pow_niotic'},
             {'id': 'pow_reactor_niotic',
              'title': 'Niotic Reactor Surge',
              'subtitle': 'Powah! • 16,000 FE/t (1.25x Curve)',
              'x': 20.0,
              'y': 0.0,
              'shape': 'octagon',
              'deps': ['pow_niotic'],
              'item': 'powah:reactor_niotic*4',
              'icon': 'powah:reactor_niotic',
              'xp': 225,
              'reward': 'powah:uraninite_block*2 powah:dry_ice*16',
              'desc': ["Upgrade your thirty-six reactor blocks to Niotic tier to unlock Vyx-Craft's 1.25x "
                       'mid-late power surge: 16,000 FE/t generation, 30,000,000 FE storage, and 100,000 '
                       'FE/t transfer!',
                       'A single Niotic Reactor easily sustains AE2 autocrafting, Enderic Laser Arms, HNN '
                       'Simulation Chambers, and an Atomic Forge running in parallel.'],
              'legacy': 'guide_powah_oritech_power:pow_reactor_niotic'},
             {'id': 'pow_spirited',
              'title': 'Spirited Tier & Reactor',
              'subtitle': 'Powah! • 48,000 FE/t (1.50x Curve)',
              'x': 22.5,
              'y': 0.0,
              'shape': 'octagon',
              'deps': ['pow_reactor_niotic'],
              'item': 'powah:crystal_spirited*4 powah:reactor_spirited*4',
              'icon': 'powah:reactor_spirited',
              'xp': 290,
              'reward': 'powah:capacitor_spirited*2 powah:energizing_rod_spirited*1',
              'desc': ['Energize emerald blocks in your Energizing Orb to forge Spirited Crystals, then '
                       'upgrade your reactor array to Spirited tier. At 1.50x scaling, a Spirited Reactor '
                       'unleashes 48,000 FE/t with a 75,000,000 FE buffer and 300,000 FE/t transfer.',
                       'Keep Dry Ice stocked in the solid coolant slot and feed redstone and coal via '
                       'Pipez so the reactor runs at peak thermal efficiency nonstop.'],
              'legacy': 'guide_powah_oritech_power:pow_spirited'},
             {'id': 'pow_nitro_crystal',
              'title': 'Nitro Crystal',
              'subtitle': 'Endgame • Enderscape Era Fuel',
              'x': 25.0,
              'y': 0.0,
              'shape': 'diamond',
              'deps': ['pow_spirited'],
              'item': 'powah:crystal_nitro*4',
              'xp': 360,
              'reward': 'powah:capacitor_nitro*2 powah:energizing_rod_nitro*1',
              'desc': ['Energize a Nether Star, two Redstone Blocks, and a Blazing Crystal Block inside a '
                       'high-powered Energizing Orb to yield sixteen Nitro Crystals. Upgrade your '
                       'Energizing Rods to Spirited or Nitro first so the 20M FE infusion finishes in '
                       'seconds.',
                       "Nitro tier marks Vyx-Craft's Enderscape endgame power ceiling (1.85x curve) and "
                       'counts as a Tier 3 Tech component for interdimensional and orbital crafting.'],
              'legacy': 'guide_powah_oritech_power:pow_nitro_crystal'},
             {'id': 'pow_reactor_nitro',
              'title': 'Nitro Reactor Mastery',
              'subtitle': 'Endgame • 160,000 FE/t Apex Power',
              'x': 27.5,
              'y': 0.0,
              'shape': 'octagon',
              'deps': ['pow_nitro_crystal'],
              'item': 'powah:reactor_nitro*4',
              'icon': 'powah:reactor_nitro',
              'xp': 480,
              'reward': 'powah:nitro_crystal_block*1 powah:energy_cable_nitro*16',
              'desc': ['Assemble a full thirty-six-block Nitro Reactor to command 160,000 FE/t generation, '
                       'a 200,000,000 FE buffer, and 1,000,000 FE/t extraction!',
                       'Connect Nitro Energy Cables or Ender Gates directly to your Particle Accelerator, '
                       'Draconic Fusion Crafting setup, and Tesseract network—power bottlenecks are '
                       'officially history.'],
              'legacy': 'guide_powah_oritech_power:pow_reactor_nitro'},
             {'id': 'pow_cables',
              'title': 'Powah! Energy Cables',
              'subtitle': 'Powah! • Clean FE Distribution',
              'x': 5.0,
              'y': -2.5,
              'shape': 'circle',
              'deps': ['pow_paste'],
              'item': 'powah:energy_cable_basic*12',
              'xp': 40,
              'reward': 'powah:energy_cable_hardened*12',
              'desc': ['Craft Basic Energy Cables from Dielectric Rods and capacitors to route power '
                       'cleanly across rooms and ceilings without energy loss.',
                       'Remember that cables limit throughput to their tier rating—upgrade cables '
                       'alongside your generators or use a Powah! Wrench to configure directional pull and '
                       'push faces.'],
              'legacy': 'guide_powah_oritech_power:pow_cables'},
             {'id': 'pow_energy_cell',
              'title': 'Energy Cells & Batteries',
              'subtitle': 'Powah! • Power Buffers & Handheld Charge',
              'x': 7.5,
              'y': -2.5,
              'shape': 'square',
              'deps': ['pow_basic', 'pow_cables'],
              'item': 'powah:energy_cell_hardened powah:battery_hardened',
              'icon': 'powah:energy_cell_hardened',
              'xp': 75,
              'reward': 'powah:energy_hopper_hardened*1 powah:steel_energized*4',
              'desc': ['Place Hardened Energy Cells between your generators and hungry machines so '
                       'burst-draw devices like Energizing Rods and Laser Arms always have a deep reserve.',
                       'Craft a matching Battery and shift-right-click it in hand to toggle auto-charging '
                       'for powered drills, jetpacks, and tools in your inventory.'],
              'legacy': 'guide_powah_oritech_power:pow_energy_cell'},
             {'id': 'pow_binding_card',
              'title': 'Binding & Dimensional Cards',
              'subtitle': 'Powah! • Cross-Dimension Wireless Link',
              'x': 10.0,
              'y': -2.5,
              'shape': 'circle',
              'deps': ['pow_energy_cell'],
              'item': 'powah:binding_card',
              'xp': 85,
              'reward': 'powah:aerial_pearl*2 minecraft:ender_pearl*4',
              'desc': ['Craft a Blank Card into a Binding Card, then right-click while holding it to bind '
                       'the card to your player UUID.',
                       'Once you obtain an Ender Core from the Twilight Forest, upgrade your Binding Card '
                       'into a Dimensional Binding Card (enabled in Vyx-Craft) so wireless charging '
                       'reaches you across the Nether, Aether, Undergarden, End, and planets.'],
              'legacy': 'guide_powah_oritech_power:pow_binding_card'},
             {'id': 'pow_player_tx',
              'title': 'Player Transmitter',
              'subtitle': 'Powah! • Automatic Wireless Gear Charging',
              'x': 12.5,
              'y': -2.5,
              'shape': 'gear',
              'deps': ['pow_binding_card'],
              'item': 'powah:player_transmitter_hardened',
              'xp': 115,
              'reward': 'powah:binding_card_dim*1',
              'desc': ['Craft an Aerial Pearl and right-click a live Zombie or Husk with it to create a '
                       'Player Aerial Pearl, then assemble a Hardened Player Transmitter.',
                       'Power the transmitter and insert your bound Binding Card. Your Exo-Suit, Jetpack, '
                       'Chainsaw, and wireless AE2 terminal will now stay at 100% charge automatically '
                       'while you explore.'],
              'legacy': 'guide_powah_oritech_power:pow_player_tx'},
             {'id': 'pow_ender_core',
              'title': 'Ender Core',
              'subtitle': 'Realm Gate • Twilight Forest Carminite',
              'x': 15.0,
              'y': -2.5,
              'shape': 'diamond',
              'deps': ['pow_blazing', 'pow_player_tx'],
              'item': 'powah:ender_core',
              'xp': 165,
              'reward': 'powah:ender_core*2 minecraft:ender_eye*4',
              'desc': ['In Vyx-Craft, the Powah! Ender Core is gated behind Twilight Forest Carminite, '
                       'Dielectric Casings, an Eye of Ender, and Tier 2 boss trophies.',
                       'Boss remembrance shortcut: a Twilight Hydra Trophy combined with a Blaze Rod and '
                       'Eye of Ender yields four Ender Cores at once! Ender Cores also unlock Ender Cells, '
                       'Dimensional Binding Cards, Warp Stones, and Tesseracts.'],
              'legacy': 'guide_powah_oritech_power:pow_ender_core'},
             {'id': 'pow_ender_cell',
              'title': 'Ender Cell Cloud Grid',
              'subtitle': 'Powah! • Shared Cross-Dimension FE Bank',
              'x': 17.5,
              'y': -2.5,
              'shape': 'hexagon',
              'deps': ['pow_ender_core'],
              'item': 'powah:ender_cell_blazing',
              'xp': 195,
              'reward': 'powah:energy_cell_blazing*1 powah:ender_core*1',
              'desc': ['Ender Cells create a private, cross-dimensional wireless power network split into '
                       'selectable frequency channels.',
                       'Important: a new Ender Cell channel starts with zero capacity! Open its GUI and '
                       'shift-click Energy Cells (or Batteries) into the bottom slot to permanently absorb '
                       'their capacity into that channel.'],
              'legacy': 'guide_powah_oritech_power:pow_ender_cell'},
             {'id': 'pow_ender_gate',
              'title': 'Ender Gates',
              'subtitle': 'Powah! • Cable-Free Machine Power',
              'x': 20.0,
              'y': -2.5,
              'shape': 'square',
              'deps': ['pow_ender_cell'],
              'item': 'powah:ender_gate_niotic',
              'xp': 240,
              'reward': 'powah:ender_gate_blazing*2 powah:crystal_niotic*2',
              'desc': ['Ender Gates are wafer-thin wireless receivers that snap directly onto any '
                       'FE-accepting block face and pull from your chosen Ender Cell channel.',
                       'Stick a Niotic or Nitro Ender Gate straight onto a Quarry, Simulation Chamber, '
                       'Deep Drill, or Laser Arm to power remote installations with zero cable clutter.'],
              'legacy': 'guide_powah_oritech_power:pow_ender_gate'},
             {'id': 'pow_wrench',
              'title': 'Powah! Wrench',
              'subtitle': 'Configure cable sides, rotate blocks, and link machines',
              'x': 0.0,
              'y': 2.5,
              'deps': ['pow_paste'],
              'item': 'powah:wrench',
              'icon': 'powah:wrench',
              'reward': 'powah:dielectric_paste*16 minecraft:iron_ingot*4',
              'xp': 25,
              'shape': 'circle',
              'desc': ['Craft the Powah! Wrench from Iron Ingots and Dielectric Paste. Sneak-scroll to '
                       'switch between Config, Rotate, and Link modes.',
                       'Use Config mode to toggle Energy Cable extract/insert sides cleanly, or Link mode '
                       'to bind Energizing Rods directly to an Energizing Orb.']},
             {'id': 'pow_uraninite',
              'title': 'Uraninite Fuel',
              'subtitle': 'Mine and smelt Uraninite for Powah! Reactors',
              'x': 7.5,
              'y': 2.5,
              'deps': ['pow_basic'],
              'item': 'powah:uraninite*8',
              'icon': 'powah:uraninite',
              'reward': 'powah:uraninite*8 powah:dielectric_casing*2',
              'xp': 45,
              'shape': 'square',
              'desc': ['Mine Uraninite Ore (Poor, Normal, or Dense veins underground) and smelt Raw '
                       'Uraninite into Uraninite. You can also energize Uranium ingots in an Energizing '
                       'Orb.',
                       'Uraninite is the primary fuel for every Powah! Reactor tier, from Starter all the '
                       'way to Nitro.']},
             {'id': 'pow_solar_hardened',
              'title': 'Hardened Solar Panel',
              'subtitle': 'Maintenance-free daytime FE generation',
              'x': 10.0,
              'y': 2.5,
              'deps': ['pow_hardened'],
              'item': 'powah:solar_panel_hardened',
              'icon': 'powah:solar_panel_hardened',
              'reward': 'powah:photoelectric_pane*4 powah:steel_energized*4',
              'xp': 55,
              'shape': 'circle',
              'desc': ['Upgrade a Basic Solar Panel with Hardened Capacitors, a Dielectric Casing, and '
                       'Energized Steel. Solar Panels generate silent, fuel-free FE whenever they see the '
                       'sky.',
                       'They are ideal for powering remote AE2 outposts, Waystone bases, or chunk-loaded '
                       'farms without running fuel logistics.']},
             {'id': 'pow_magmator_hardened',
              'title': 'Hardened Magmator',
              'subtitle': 'Burn pumped lava for high-density midgame FE',
              'x': 12.5,
              'y': 2.5,
              'deps': ['pow_solar_hardened'],
              'item': 'powah:magmator_hardened',
              'icon': 'powah:magmator_hardened',
              'reward': 'powah:capacitor_hardened*2 minecraft:lava_bucket',
              'xp': 60,
              'shape': 'circle',
              'desc': ['Upgrade a Basic Magmator with Hardened Capacitors, a Dielectric Casing, and '
                       'Energized Steel. Pipe in lava from a Create hose pulley or Nether pump for steady '
                       'FE output.',
                       'Magmators outperform Furnators when you have bulk lava on tap and scale cleanly '
                       'through Blazing, Niotic, and Nitro tiers.']},
             {'id': 'pow_dry_ice',
              'title': 'Dry Ice Reactor Coolant',
              'subtitle': 'Energize Blue Ice into top-tier solid coolant',
              'x': 15.0,
              'y': 2.5,
              'deps': ['pow_reactor_blazing'],
              'item': 'powah:dry_ice*4',
              'icon': 'powah:dry_ice',
              'reward': 'powah:dry_ice*8 minecraft:blue_ice*4',
              'xp': 75,
              'shape': 'diamond',
              'desc': ['Energize two Blue Ice in an Energizing Orb (10,000 FE) to produce Dry Ice. Feed '
                       'Dry Ice alongside water into any Powah! Reactor to keep core temperature low and '
                       'boost efficiency.',
                       'Combining Dry Ice, Redstone, Coal, and Uraninite unlocks maximum FE/t output on '
                       'Blazing, Niotic, Spirited, and Nitro Reactors.']},
             {'id': 'pow_hopper_discharger',
              'title': 'Energy Hopper & Discharger',
              'subtitle': 'Automate gear charging and battery draining',
              'x': 7.5,
              'y': -5.0,
              'deps': ['pow_energy_cell'],
              'item': 'powah:energy_hopper_hardened powah:energy_discharger_hardened',
              'icon': 'powah:energy_hopper_hardened',
              'reward': 'powah:battery_hardened powah:dielectric_paste*16',
              'xp': 65,
              'shape': 'square',
              'desc': ['Craft a Hardened Energy Hopper and a Hardened Energy Discharger. Place the Energy '
                       'Hopper against any chest or barrel to automatically charge every FE tool, jetpack, '
                       'or battery stored inside.',
                       'Use the Energy Discharger to drain full batteries back into your Powah! cable '
                       'network or Ender Cell grid whenever you need burst power.']}]},
 {'slug': 'oritech',
  'group': 'engineering',
  'title': 'Oritech • Industrial Machines, Drones & Reactors',
  'icon': 'oritech:atomic_forge_block',
  'quests': [{'id': 'ori_ores',
              'title': 'Nickel, Platinum & Raw Silicon',
              'subtitle': 'Oritech • Starting Industrial Ores',
              'x': 0.0,
              'y': 0.0,
              'shape': 'hexagon',
              'deps': [],
              'item': 'oritech:raw_nickel*4 oritech:raw_silicon*4',
              'icon': 'oritech:raw_nickel',
              'xp': 25,
              'reward': 'oritech:nickel_ingot*6 oritech:silicon*4',
              'desc': ['Mine Nickel Ore in caves, deep Platinum and Uranium veins near deepslate or the '
                       'End, and craft Raw Silicon from quartz and sand. Early Oritech Steel can be '
                       'hand-crafted from two iron and two coal, while Electrum blends gold and redstone '
                       'before your Foundry is online.',
                       'Keep real Steel Ingots stocked for machinery recipes: in Vyx-Craft, Oritech '
                       'Biosteel is removed from the shared steel ingot tag so dedicated industrial alloys '
                       'stay distinct.',
                       'This root node splits into three major paths: Powah! generators and reactors '
                       'above, Oritech machinery straight ahead, and Oritech addons plus Exo-Suit gear '
                       'below.'],
              'legacy': 'guide_powah_oritech_power:ori_ores'},
             {'id': 'ori_core1',
              'title': 'Machine Core 1 & Plating',
              'subtitle': 'Oritech • First Multiblock Hearts',
              'x': 2.5,
              'y': 0.0,
              'shape': 'square',
              'deps': ['ori_ores'],
              'item': 'oritech:machine_core_1',
              'xp': 35,
              'reward': 'oritech:machine_plating_block*8 oritech:magnetic_coil*4',
              'desc': ["Craft Machine Plating and your first Machine Core 1 to anchor Oritech's industrial "
                       'machines. In Vyx-Craft, Oritech stone inputs accept any block in the solid stone '
                       'tag, including deepslate, andesite, holystone, and grimstone.',
                       'Most Oritech processors assemble as compact multiblocks around their base block. '
                       'Check the holographic ghost preview when placing a machine so you leave enough '
                       'clearance for Machine Cores and future Addons.'],
              'legacy': 'guide_powah_oritech_power:ori_core1'},
             {'id': 'ori_basic_gen',
              'title': 'Basic Generator & Early Power',
              'subtitle': 'Oritech • 24 RF/t Starter Grid',
              'x': 5.0,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['ori_core1'],
              'item': 'oritech:basic_generator_block',
              'xp': 45,
              'reward': 'oritech:energy_pipe*12 minecraft:coal_block*2',
              'desc': ['Combine nickel, copper, a furnace, and Magnetic Coils to build an Oritech Basic '
                       "Generator. On Vyx-Craft's tuned power curve, early single-block generators stay "
                       'lean: Basic produces 24 RF/t, Solar 32 RF/t, Bio 48 RF/t, Lava 96 RF/t, and Fuel '
                       'Generators jump to 384 RF/t.',
                       'Connect Oritech Energy Pipes or Powah! Energy Cables directly to the output face '
                       'to run your first Pulverizer and Foundry, then upgrade to Powah! Thermo Generators '
                       'or Reactors as demand climbs.'],
              'legacy': 'guide_powah_oritech_power:ori_basic_gen'},
             {'id': 'ori_pulverizer',
              'title': 'Pulverizer Ore Crushing',
              'subtitle': 'Oritech • Dusts & Auto-Combining',
              'x': 7.5,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['ori_basic_gen'],
              'item': 'oritech:pulverizer_block',
              'xp': 55,
              'reward': 'oritech:motor*2 oritech:coal_dust*8',
              'desc': ['Craft Motors from steel, nickel, and Magnetic Coils, then assemble the Pulverizer '
                       'with iron, nickel, and Machine Plating or a copper block.',
                       'Feed raw ores and coal into the Pulverizer to produce dusts at improved ratios. '
                       'Small dusts automatically recombine into full dusts or ingots inside the output '
                       'buffer, feeding your Foundry nonstop.'],
              'legacy': 'guide_powah_oritech_power:ori_pulverizer'},
             {'id': 'ori_foundry',
              'title': 'High-Yield Foundry Alloying',
              'subtitle': 'Oritech • Steel, Adamant & Duratium',
              'x': 10.0,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['ori_pulverizer'],
              'item': 'oritech:foundry_block',
              'xp': 65,
              'reward': 'oritech:steel_ingot*8 createaddition:electrum_ingot*6',
              'desc': ['Combine copper ingots, a Motor, Electrum Ingots, and a cauldron to build the '
                       'Foundry. Powered alloying beats manual table recipes by turning iron plus coal '
                       'dust into high-yield Steel.',
                       'Use the Foundry to smelt diamond with nickel into Adamant Ingots and platinum with '
                       'netherite into Duratium Ingots. Keep pulverized coal dust piped straight from your '
                       'Pulverizer so alloys never stall.'],
              'legacy': 'guide_powah_oritech_power:ori_foundry'},
             {'id': 'ori_core2',
              'title': 'Machine Core 2',
              'subtitle': 'Realm Gate • Create + Powah! + T1 Boss',
              'x': 12.5,
              'y': 0.0,
              'shape': 'diamond',
              'deps': ['ori_foundry'],
              'item': 'oritech:machine_core_2',
              'xp': 110,
              'reward': 'oritech:adamant_ingot*4 oritech:biosteel_ingot*4',
              'desc': ['In Vyx-Craft, Oritech Machine Core 2 is a cross-mod milestone: surround Machine '
                       'Core 1 with Powah! Dielectric Casings, Create Brass Casings, and Tier 1 boss '
                       'trophies.',
                       'Synergy shortcut: if you already have Energized Steel from Powah!, check EMI for '
                       'the alternate recipe that turns one Brass Casing, two Energized Steel, a T1 boss '
                       'trophy, and Core 1 into two Machine Core 2s at once.'],
              'legacy': 'guide_powah_oritech_power:ori_core2'},
             {'id': 'ori_centrifuge',
              'title': 'Industrial Centrifuge',
              'subtitle': 'Oritech • Carbon Fibre, Plastics & Enderic',
              'x': 15.0,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['ori_core2'],
              'item': 'oritech:centrifuge_block',
              'xp': 95,
              'reward': 'oritech:carbon_fibre_strands*8 pneumaticcraft:plastic*6',
              'desc': ['Build a Centrifuge to spin industrial feedstocks into advanced polymers. Run coal '
                       'dust for Carbon Fibre Strands, biofuel and water for Raw Biopolymer, or oil '
                       'derivatives with sand for Polymer Resin and Plastic Sheets.',
                       'You can also centrifuge AE2 Ender Dust or sculk to refine Enderic Compound '
                       'cleanly. Players mixing Tech Tier 2 with Bruiser Tier 2 can also craft three '
                       'Enderic Compound via the Mecha Warlord synergy.'],
              'legacy': 'guide_powah_oritech_power:ori_centrifuge'},
             {'id': 'ori_assembler',
              'title': 'Precision Assembler',
              'subtitle': 'Oritech • Processing Units & Lenses',
              'x': 17.5,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['ori_centrifuge'],
              'item': 'oritech:assembler_block',
              'xp': 115,
              'reward': 'oritech:processing_unit*2 oritech:flux_gate*2',
              'desc': ['Pair copper ingots, an Adamant Ingot, two vanilla Crafters, two Motors, and '
                       'plating to construct the Assembler. It automates intricate multi-part components '
                       'at dramatically better material efficiency than a crafting table.',
                       'Dedicate an Assembler line to Processing Units, Flux Gates, Enderic Lenses, and '
                       'Carbon Plating so your Machine Core 4 and laser infrastructure are always ready to '
                       'expand.'],
              'legacy': 'guide_powah_oritech_power:ori_assembler'},
             {'id': 'ori_core4',
              'title': 'Machine Core 4',
              'subtitle': 'Realm Gate • Undergarden + T2 Boss',
              'x': 20.0,
              'y': 0.0,
              'shape': 'diamond',
              'deps': ['ori_assembler'],
              'item': 'oritech:machine_core_4',
              'xp': 180,
              'reward': 'oritech:duratium_ingot*4 oritech:enderic_compound*6',
              'desc': ['Breaking into high-tier Oritech requires an expedition to the Undergarden. Craft '
                       'Machine Core 4 from Utherium Crystals, Forgotten Ingots, Tech Tier 2 components, '
                       'Tier 2 boss trophies, and Machine Core 2.',
                       'Soulforge Mechanist synergy: players advancing Dark Magic Tier 3 alongside Tech '
                       'Tier 2 can craft two Machine Core 4s per batch using one Forgotten Ingot, one '
                       'Utherium Crystal, and one Dark Tier 3 catalyst.'],
              'legacy': 'guide_powah_oritech_power:ori_core4'},
             {'id': 'ori_atomic_forge',
              'title': 'Atomic Forge & Fluxite',
              'subtitle': 'Oritech • Laser-Powered Synthesis',
              'x': 22.5,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['ori_core4'],
              'item': 'oritech:atomic_forge_block',
              'xp': 210,
              'reward': 'oritech:fluxite*4 oritech:energite_ingot*4',
              'desc': ['The Atomic Forge does not accept standard cables—it runs on raw high-energy pulses '
                       'fired from Enderic Laser Arms pointed at its top receiver.',
                       'Feed three inputs into the Atomic Forge to synthesize Energite, Super AI Chips, '
                       'Overcharged Crystals, and Prometheum Ingots. Need extra Fluxite fast? Combine a '
                       'Fire Dragon Heart with any Tech Tier 2 part for three Fluxite via remembrance '
                       'crafting.'],
              'legacy': 'guide_powah_oritech_power:ori_atomic_forge'},
             {'id': 'ori_core6',
              'title': 'Machine Core 6',
              'subtitle': 'Realm Gate • Enderscape + T4 Boss',
              'x': 25.0,
              'y': 0.0,
              'shape': 'diamond',
              'deps': ['ori_atomic_forge'],
              'item': 'oritech:machine_core_6',
              'xp': 280,
              'reward': 'oritech:prometheum_ingot*2 oritech:super_ai_chip*1',
              'desc': ['Machine Core 6 represents endgame Oritech mastery. Combine Enderscape Nebulite, '
                       'Tech Tier 3 components, Prometheum Ingots, Tier 4 boss trophies, and Machine Core '
                       '4 to forge it.',
                       'This core unlocks Particle Accelerators, Nuclear Reactor assemblies, Ultimate '
                       'Machine Addons, and Promethium endgame tools.'],
              'legacy': 'guide_powah_oritech_power:ori_core6'},
             {'id': 'ori_accelerator',
              'title': 'Particle Accelerator',
              'subtitle': 'Oritech • High-Velocity Collisions',
              'x': 27.5,
              'y': 0.0,
              'shape': 'octagon',
              'deps': ['ori_core6'],
              'item': 'oritech:accelerator_controller oritech:accelerator_ring*4',
              'icon': 'oritech:accelerator_controller',
              'xp': 340,
              'reward': 'oritech:plutonium_pellet*2 oritech:heisenberg_compensator*1',
              'desc': ['Construct a closed loop of Accelerator Rings powered by Accelerator Motors and '
                       'monitored by Sensors, with the Accelerator Controller launching particles around '
                       'the track. Wider rings allow much higher collision speeds before particles '
                       'destabilize.',
                       'Collide target items at required velocities to forge Plutonium Pellets, Strange '
                       'Matter, and Heisenberg Compensators. Supply massive Powah! Niotic or Spirited '
                       'power so the motors never brown out mid-run.'],
              'legacy': 'guide_powah_oritech_power:ori_accelerator'},
             {'id': 'ori_reactor',
              'title': 'Oritech Nuclear Reactor',
              'subtitle': 'Endgame • 45,000 RF/t Multiblock',
              'x': 30.0,
              'y': 0.0,
              'shape': 'octagon',
              'deps': ['ori_accelerator'],
              'item': 'oritech:reactor_controller oritech:reactor_wall*8',
              'icon': 'oritech:reactor_controller',
              'xp': 450,
              'reward': 'oritech:uranium_pellet*8 oritech:reactor_vent*4',
              'desc': ['Surround a Reactor Wall with Processing Units to craft the Reactor Controller, '
                       'then build an enclosed Reactor Wall chamber with identical interior vertical '
                       'layers of Reactor Rods, Heat Pipes, Reflectors, and Reactor Vents.',
                       'Install Reactor Fuel, Absorber, Energy, and Redstone Ports on the outer shell. In '
                       'Vyx-Craft, the Oritech Nuclear Reactor is buffed 1.5x to output up to 45,000 RF/t '
                       '(105 RF/pulse) with a 75,000,000 RF internal buffer.',
                       'Warning: unlike Powah! reactors, an overheated Oritech Nuclear Reactor WILL melt '
                       'down catastrophically! Always test cooling ratios and wire a Redstone Port '
                       'emergency cutoff before inserting Plutonium Pellets.'],
              'legacy': 'guide_powah_oritech_power:ori_reactor'},
             {'id': 'ori_extender',
              'title': 'Machine Extenders',
              'subtitle': 'Oritech • Expanding Addon Ports',
              'x': 7.5,
              'y': 2.5,
              'shape': 'rsquare',
              'deps': ['ori_pulverizer'],
              'item': 'oritech:machine_extender',
              'xp': 50,
              'reward': 'oritech:machine_extender*2 oritech:machine_plating_block*8',
              'desc': ['Every Oritech machine exposes designated addon ports highlighted when you hold an '
                       'addon or Machine Extender. Place Machine Extenders on those ports to chain '
                       'additional upgrade slots around tight factory corners.',
                       "Check each machine's tooltip for its maximum addon chain depth—higher Machine Core "
                       'tiers let you attach more Extenders and stronger addons simultaneously.'],
              'legacy': 'guide_powah_oritech_power:ori_extender'},
             {'id': 'ori_speed_eff',
              'title': 'Speed & Efficiency Addons',
              'subtitle': 'Oritech • Tuning Throughput vs Power',
              'x': 10.0,
              'y': 2.5,
              'shape': 'square',
              'deps': ['ori_extender'],
              'item': 'oritech:machine_speed_addon oritech:machine_efficiency_addon',
              'icon': 'oritech:machine_speed_addon',
              'xp': 75,
              'reward': 'oritech:machine_capacitor_addon*1 createaddition:electrum_ingot*6',
              'desc': ['Attach Machine Speed Addons to slash crafting times on your Pulverizer, Foundry, '
                       'and Centrifuge. Because speed addons raise FE consumption per tick, pair them with '
                       'Machine Efficiency Addons to keep your power bill lean.',
                       'Adding a Machine Capacitor Addon boosts internal energy storage and max input rate '
                       'so high-speed machines never flicker between ticks.'],
              'legacy': 'guide_powah_oritech_power:ori_speed_eff'},
             {'id': 'ori_acceptor_proc',
              'title': 'Acceptor & Processing Addons',
              'subtitle': 'Oritech • Smart I/O & Extra Chambers',
              'x': 12.5,
              'y': 2.5,
              'shape': 'square',
              'deps': ['ori_core2', 'ori_speed_eff'],
              'item': 'oritech:machine_acceptor_addon oritech:machine_processing_addon',
              'icon': 'oritech:machine_processing_addon',
              'xp': 105,
              'reward': 'oritech:machine_yield_addon*1 oritech:item_pipe*12',
              'desc': ['Machine Acceptor Addons expose clean extra faces for piping items, fluids, and FE '
                       'into crowded multiblocks, while Machine Processing Addons unlock enhanced chambers '
                       'and higher throughput on compatible processors.',
                       'Pair them with a Machine Yield Addon on your Pulverizer or Fragment Forge to '
                       'squeeze bonus raw materials out of every ore.'],
              'legacy': 'guide_powah_oritech_power:ori_acceptor_proc'},
             {'id': 'ori_laser_arm',
              'title': 'Enderic Laser & Deep Drill',
              'subtitle': 'Oritech • Fluxite Beams & Bedrock Nodes',
              'x': 15.0,
              'y': 2.5,
              'shape': 'gear',
              'deps': ['ori_centrifuge', 'ori_acceptor_proc'],
              'item': 'oritech:laser_arm_block',
              'xp': 135,
              'reward': 'oritech:target_designator*1 oritech:enderic_lens*2',
              'desc': ['Build an Enderic Laser Arm and aim it with a Target Designator. Firing a powered '
                       'laser at Amethyst Clusters or Budding Amethyst transforms them into Overcharged '
                       'Crystals and harvests Fluxite automatically.',
                       'You will also point Enderic Lasers at your Atomic Forge to fuel high-tier '
                       'synthesis, and you can deploy a Deep Drill atop bedrock resource nodes for '
                       'infinite passive ore extraction.'],
              'legacy': 'guide_powah_oritech_power:ori_laser_arm'},
             {'id': 'ori_destroyer',
              'title': 'Block Destroyer & Quarry Frame',
              'subtitle': 'Oritech • Automated Gantry Mining',
              'x': 17.5,
              'y': 2.5,
              'shape': 'gear',
              'deps': ['ori_laser_arm'],
              'item': 'oritech:destroyer_block oritech:quarry_addon',
              'icon': 'oritech:destroyer_block',
              'xp': 165,
              'reward': 'oritech:machine_frame_block*16 oritech:machine_silk_touch_addon*1',
              'desc': ['Outline a rectangular area with Machine Frame Blocks and attach a Block Destroyer '
                       'on one side to create a gantry crane that sweeps across the frame breaking every '
                       'block inside.',
                       'Bolt on a Quarry Addon so the gantry descends layer by layer all the way down to '
                       'bedrock, and optionally add a Silk Touch Addon to haul intact ores straight to '
                       'your Fragment Forge.'],
              'legacy': 'guide_powah_oritech_power:ori_destroyer'},
             {'id': 'ori_drone_port',
              'title': 'Drone Port Logistics',
              'subtitle': 'Oritech • Autonomous Cargo Flyers',
              'x': 20.0,
              'y': 2.5,
              'shape': 'gear',
              'deps': ['ori_core4', 'ori_destroyer'],
              'item': 'oritech:drone_port_block',
              'xp': 190,
              'reward': 'oritech:drone_port_block*1 oritech:carbon_fibre_strands*8',
              'desc': ['Place two Drone Ports with open sky above them and link the sender to the receiver '
                       'using a Target Designator. Powered ports launch physical cargo drones that fly '
                       'across your base carrying full item stacks.',
                       'Drone Ports shine for hauling quarry output, reactor fuel pellets, or remote Deep '
                       'Drill harvests back to your central AE2 hub without laying long underground pipe '
                       'tunnels.'],
              'legacy': 'guide_powah_oritech_power:ori_drone_port'},
             {'id': 'ori_fragment_forge',
              'title': 'Fragment Forge Ore Processing',
              'subtitle': 'Oritech • Clumps, Gems & Yield Scaling',
              'x': 22.5,
              'y': 2.5,
              'shape': 'gear',
              'deps': ['ori_atomic_forge', 'ori_drone_port'],
              'item': 'oritech:fragment_forge_block',
              'xp': 230,
              'reward': 'oritech:platinum_ingot*6 oritech:uranium_pellet*4',
              'desc': ['Construct the Fragment Forge to shatter raw ores into high-yield clumps and gems '
                       'that multiply further when washed in a Centrifuge and crushed in a Pulverizer.',
                       'Running rare Nickel, Platinum, and Uranium ores through a full Fragment Forge loop '
                       'dramatically stretches your mining expeditions before endgame Particle '
                       'Accelerators take over.'],
              'legacy': 'guide_powah_oritech_power:ori_fragment_forge'},
             {'id': 'ori_ultimate_addon',
              'title': 'Ultimate Addon & Superconductors',
              'subtitle': 'Oritech • Lossless Endgame Overclock',
              'x': 25.0,
              'y': 2.5,
              'shape': 'hexagon',
              'deps': ['ori_core6', 'ori_fragment_forge'],
              'item': 'oritech:machine_ultimate_addon oritech:superconductor*4',
              'icon': 'oritech:machine_ultimate_addon',
              'xp': 310,
              'reward': 'oritech:superconductor*8 oritech:fluxite*4',
              'desc': ['Craft the Machine Ultimate Addon to combine huge speed, efficiency, and capacity '
                       'bonuses into a single addon slot on your Core 6 factories.',
                       'Upgrade heavy power trunks to Superconductors so massive reactor outputs flow into '
                       'Particle Accelerators and Laser arrays without bottlenecking.'],
              'legacy': 'guide_powah_oritech_power:ori_ultimate_addon'},
             {'id': 'ori_jetpack',
              'title': 'Oritech Jetpack & Hand Drill',
              'subtitle': 'Oritech Gear • Powered Flight & Mining',
              'x': 12.5,
              'y': 5.0,
              'shape': 'circle',
              'deps': ['ori_core2'],
              'item': 'oritech:jetpack',
              'xp': 110,
              'reward': 'oritech:hand_drill*1 oritech:charger_block*1',
              'desc': ['Forge the Oritech Jetpack for agile vertical flight around multiblock towers, '
                       'nether fortresses, and sky islands. Charge it in an Oritech Charger Block or '
                       'automatically via a Powah! Player Transmitter.',
                       'Pair it with the rewarded Hand Drill—an unbreakable FE-powered mining tool that '
                       'chews through stone and ores as long as your battery stays topped up.'],
              'legacy': 'guide_powah_oritech_power:ori_jetpack'},
             {'id': 'ori_exo_head_feet',
              'title': 'Exo Helmet & Exo Boots',
              'subtitle': 'Oritech Gear • Optics & Impact Dampeners',
              'x': 15.0,
              'y': 5.0,
              'shape': 'square',
              'deps': ['ori_jetpack'],
              'item': 'oritech:exo_helmet oritech:exo_boots',
              'icon': 'oritech:exo_helmet',
              'xp': 145,
              'reward': 'oritech:reinforced_carbon_sheet*4 oritech:flux_gate*2',
              'desc': ["Begin assembling Oritech's powered Exo-Suit with the Exo Helmet and Exo Boots. "
                       'While supplied with FE, the suit absorbs heavy impacts and keeps you mobile across '
                       'rugged terrain.',
                       'Keep a Powah! Binding Card slotted in your Player Transmitter so the armor never '
                       'drains mid-fight in deep dungeons.'],
              'legacy': 'guide_powah_oritech_power:ori_exo_head_feet'},
             {'id': 'ori_exo_body',
              'title': 'Exo Chestplate & Leggings',
              'subtitle': 'Oritech Gear • Full Powered Exoskeleton',
              'x': 17.5,
              'y': 5.0,
              'shape': 'square',
              'deps': ['ori_exo_head_feet'],
              'item': 'oritech:exo_chestplate oritech:exo_leggings',
              'icon': 'oritech:exo_chestplate',
              'xp': 175,
              'reward': 'oritech:duratium_ingot*4 oritech:advanced_battery*1',
              'desc': ['Complete the four-piece Exo-Suit by forging the Exo Chestplate and Exo Leggings. '
                       'The powered frame boosts sprint velocity, protection, and endurance during '
                       'prolonged boss encounters.',
                       "Combine the full suit with Apothic socketing or Ars/Iron's buffs to stand "
                       'toe-to-toe with Tier 3 Perilous bosses.'],
              'legacy': 'guide_powah_oritech_power:ori_exo_body'},
             {'id': 'ori_exo_jetpack',
              'title': 'Exo Jetpack & Elytra Upgrade',
              'subtitle': 'Oritech Gear • Armored Aerial Superiority',
              'x': 20.0,
              'y': 5.0,
              'shape': 'hexagon',
              'deps': ['ori_exo_body', 'ori_core4'],
              'item': 'oritech:exo_jetpack',
              'xp': 215,
              'reward': 'oritech:ion_thruster*2 minecraft:phantom_membrane*6',
              'desc': ['Upgrade your chest armor into the Exo Jetpack so you never have to sacrifice full '
                       'Exo-Suit protection for sustained powered flight.',
                       'For blazing cross-biome travel, fuse an Elytra into a Jetpack Exo Elytra '
                       '(`oritech:jetpack_exo_elytra`) to boost seamlessly from hover lift straight into '
                       'supersonic gliding.'],
              'legacy': 'guide_powah_oritech_power:ori_exo_jetpack'},
             {'id': 'ori_chainsaw',
              'title': 'Powered Chainsaw',
              'subtitle': 'Oritech Weapons • Tier 3 Perilous Cleaver',
              'x': 22.5,
              'y': 5.0,
              'shape': 'square',
              'deps': ['ori_exo_jetpack'],
              'item': 'oritech:chainsaw',
              'xp': 235,
              'reward': 'oritech:energite_ingot*4 minecraft:experience_bottle*16',
              'desc': ['Craft the Oritech Chainsaw—an electric heavy blade that fells entire trees and '
                       "tears through armored foes. In Vyx-Craft's combat balance, Oritech Chainsaw, "
                       'Electric Mace, and Promethium weapons sit in Tier 3 Perilous scaling (1.50x up to '
                       '23 DMG, high enchantability).',
                       'Keep it wirelessly topped up with a Player Transmitter or carry a charged Powah! '
                       'Battery so the blade never stalls mid-boss.'],
              'legacy': 'guide_powah_oritech_power:ori_chainsaw'},
             {'id': 'ori_electric_mace',
              'title': 'Electric Mace',
              'subtitle': 'Oritech Weapons • Shockwave Striker',
              'x': 25.0,
              'y': 5.0,
              'shape': 'square',
              'deps': ['ori_chainsaw'],
              'item': 'oritech:electric_mace',
              'xp': 265,
              'reward': 'oritech:portable_laser*1 oritech:fluxite*2',
              'desc': ['Forge the Electric Mace to pair Exo Jetpack dives with devastating electrified '
                       "smash attacks. Like the Chainsaw, it benefits from Vyx-Craft's Tier 3 Perilous "
                       'weapon tuning and full Apothic enchanting compatibility.',
                       'You also receive a Portable Laser reward—an energetic ranged beam tool great for '
                       'clearing tough blocks or picking off flyers from afar.'],
              'legacy': 'guide_powah_oritech_power:ori_electric_mace'},
             {'id': 'ori_promethium_tools',
              'title': 'Promethium Pickaxe & Axe',
              'subtitle': 'Endgame Gear • Apex Industrial Tools',
              'x': 27.5,
              'y': 5.0,
              'shape': 'hexagon',
              'deps': ['ori_electric_mace', 'ori_core6'],
              'item': 'oritech:promethium_pickaxe oritech:promethium_axe',
              'icon': 'oritech:promethium_pickaxe',
              'xp': 350,
              'reward': 'oritech:prometheum_ingot*2 minecraft:nether_star*1',
              'desc': ['Smelt Atomic Forge Prometheum Ingots into the pinnacle Promethium Pickaxe and '
                       'Promethium Axe. These unbreakable, high-speed endgame tools handle heavy area '
                       'excavation and Tier 3 Perilous combat with ease.',
                       'Enchant them at an Apothic setup to unlock massive efficiency, fortune, and '
                       'looting bonuses for your final Enderscape and space expeditions.'],
              'legacy': 'guide_powah_oritech_power:ori_promethium_tools'}]},
 {'slug': 'hnn_transport',
  'title': 'Automation • HNN, Mob Farms, Computers & Flight',
  'group': 'engineering',
  'icon': 'hostilenetworks:sim_chamber',
  'quests': [{'id': 'hnn_deep_learner',
              'title': 'Deep Learner',
              'subtitle': 'HNN • Field Combat Telemetry',
              'x': 0.0,
              'y': 0.0,
              'shape': 'hexagon',
              'deps': [],
              'item': 'hostilenetworks:deep_learner',
              'xp': 30,
              'reward': 'hostilenetworks:blank_data_model*2 minecraft:redstone*12',
              'desc': ['Craft a Deep Learner to begin Hostile Neural Networks—a lag-free digital mob loot '
                       'system. Open the Deep Learner to slot up to four Data Models and display live '
                       'training progress on your HUD.',
                       'From this hub, branch north into Immersive Aircraft, Man of Many Planes, and '
                       'Immersive Machinery, south into CC:Tweaked programmable computers and turtles, or '
                       'push east into automated mob farming and interdimensional logistics.']},
             {'id': 'hnn_blank_model',
              'title': 'Attune a Data Model',
              'subtitle': 'HNN • Train to Basic Tier',
              'x': 2.5,
              'y': 0.0,
              'shape': 'square',
              'deps': ['hnn_deep_learner'],
              'item': 'hostilenetworks:blank_data_model',
              'xp': 40,
              'reward': 'minecraft:glass_pane*16 minecraft:iron_ingot*8',
              'desc': ['Hold a Blank Data Model and right-click a target mob—such as a Blaze, Enderman, '
                       'Creeper, or Wither Skeleton—to imprint that species onto the model.',
                       'Place the imprinted Data Model inside your Deep Learner and defeat at least six of '
                       'that mob in combat to raise it from Faulty to Basic tier so it can run inside a '
                       'Simulation Chamber.']},
             {'id': 'hnn_matrix',
              'title': 'Prediction Matrix',
              'subtitle': 'Realm Gate • Undergarden Cloggrum',
              'x': 5.0,
              'y': 0.0,
              'shape': 'diamond',
              'deps': ['hnn_blank_model'],
              'item': 'hostilenetworks:prediction_matrix*4',
              'icon': 'hostilenetworks:prediction_matrix',
              'xp': 120,
              'reward': 'hostilenetworks:prediction_matrix*16',
              'desc': ['In Vyx-Craft, HNN Prediction Matrices are gated behind Undergarden Cloggrum '
                       'Ingots, Tech Tier 2 components, a Tier 2 catalyst, and glass panes (crafting four '
                       'per batch).',
                       'Batch synergies: combine AE2 Fluix, Oritech Biosteel, Cloggrum, a T2 catalyst, and '
                       'glass—or EvilCraft Condensed Blood with Malum Wicked Spirit—for an eight-matrix '
                       'burst craft!']},
             {'id': 'hnn_sim_chamber',
              'title': 'Simulation Chamber',
              'subtitle': 'HNN • Automated Model Training',
              'x': 7.5,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['hnn_matrix'],
              'item': 'hostilenetworks:sim_chamber',
              'xp': 135,
              'reward': 'hostilenetworks:prediction_matrix*16 powah:energy_cable_blazing*8',
              'desc': ['Power a Simulation Chamber with FE, insert a Basic-or-higher Data Model, and pipe '
                       'in Prediction Matrices. Each cycle automatically levels the model toward '
                       'Self-Aware tier while generating Generalized Predictions and a rising chance at '
                       'Mob Predictions.',
                       'Higher-tier bosses and mobs consume more FE/t, so connect a Blazing or Niotic '
                       'Powah! grid before running Wither or Ender Dragon simulations in parallel.']},
             {'id': 'hnn_loot_fab',
              'title': 'Loot Fabricator',
              'subtitle': 'HNN • Deterministic Mob Drops',
              'x': 10.0,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['hnn_sim_chamber'],
              'item': 'hostilenetworks:loot_fabricator',
              'xp': 150,
              'reward': 'hostilenetworks:fab_directive*1 pipez:item_pipe*8',
              'desc': ['Feed Mob Predictions from your Simulation Chamber into a powered Loot Fabricator, '
                       'then click the exact mob drop you want to materialize—Blaze Rods, Ender Pearls, '
                       'Ghast Tears, Phantom Membranes, or Nether Stars.',
                       'Use the rewarded Fabrication Directive to copy output selections quickly across '
                       'multiple Loot Fabricators feeding directly into AE2 storage.']},
             {'id': 'hnn_predictions',
              'title': 'Dimensional Predictions',
              'subtitle': 'HNN • Overworld, Nether & End Matter',
              'x': 12.5,
              'y': 0.0,
              'shape': 'square',
              'deps': ['hnn_loot_fab'],
              'item': 'hostilenetworks:overworld_prediction hostilenetworks:nether_prediction '
                      'hostilenetworks:end_prediction',
              'icon': 'hostilenetworks:end_prediction',
              'xp': 180,
              'reward': 'hostilenetworks:data_center*1 minecraft:experience_bottle*24',
              'desc': ['Collect Generalized Overworld, Nether, and End Predictions produced alongside '
                       'every simulation run (Twilight models also produce Twilight Predictions). '
                       'Right-click them for instant XP or craft them into rare realm materials in EMI.',
                       'Pipe surplus generalized predictions into an AE2 storage cell or autocrafter so '
                       'your Simulation Chambers never back up and halt production.']},
             {'id': 'emf_capture',
              'title': 'Mob Capture Tools',
              'subtitle': 'Easy Mob Farm • Safe Live Capture',
              'x': 15.0,
              'y': 0.0,
              'shape': 'circle',
              'deps': ['hnn_predictions'],
              'item': 'easy_mob_farm:enduring_capture_net',
              'xp': 75,
              'reward': 'easy_mob_farm:ironbound_containment_cage*1 easy_mob_farm:blank_mob_capture_card*4',
              'desc': ['For passive animals, modded mobs, or drops outside HNN models, craft Easy Mob Farm '
                       'capture gear: Enduring Capture Nets for gentle mobs, Ironbound Containment Cages '
                       'for tougher creatures, and Mystic Binding Crystals or Void Binding Chains for '
                       'heavy hostiles.',
                       'Weaken tougher mobs first if required, then right-click to store them as a Mob '
                       'Capture Card ready for single-block farming.']},
             {'id': 'emf_tier1',
              'title': 'Tier 0 & Tier 1 Mob Farms',
              'subtitle': 'Easy Mob Farm • Compact Biome Enclosures',
              'x': 17.5,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['emf_capture'],
              'item': 'easy_mob_farm:tier0_mob_farm_template easy_mob_farm:tier1_mob_farm_template',
              'icon': 'easy_mob_farm:animal_plains_farm',
              'xp': 95,
              'reward': 'easy_mob_farm:monster_plains_cave_farm*1 easy_mob_farm:speed_enhancement*1',
              'desc': ['Build Tier 0 and Tier 1 Mob Farm Templates and convert them into matching biome '
                       'enclosures—such as Animal Plains, Monster Plains Cave, Desert, Jungle, Swamp, or '
                       'Ocean Farms.',
                       'Insert a matching Mob Capture Card to harvest drops, wool, eggs, milk, or leather '
                       'continuously inside a single lag-free block with zero entity pathfinding '
                       'overhead.']},
             {'id': 'emf_tier3',
              'title': 'Tier 2 & Tier 3 Mob Farms',
              'subtitle': 'Easy Mob Farm • Fortress, End & Enhancements',
              'x': 20.0,
              'y': 0.0,
              'shape': 'gear',
              'deps': ['emf_tier1'],
              'item': 'easy_mob_farm:tier2_mob_farm_template easy_mob_farm:tier3_mob_farm_template',
              'icon': 'easy_mob_farm:nether_fortress_farm',
              'xp': 145,
              'reward': 'easy_mob_farm:loot_enhancement*1 easy_mob_farm:luck_enhancement*1',
              'desc': ['Upgrade through Tier 2 and Tier 3 Mob Farm Templates to house high-value Iron '
                       'Golem, Nether Fortress, Lucky Drop, and End Farms at much faster drop intervals.',
                       'Slot Speed, Loot, Luck, Sword, or Experience Enhancements—plus filters like No '
                       "Flowers or No Meat—into the farm's upgrade bays to tailor outputs cleanly."]},
             {'id': 'pipez_core',
              'title': 'Pipez Item, Fluid & Energy',
              'subtitle': 'Pipez • Compact All-Purpose Logistics',
              'x': 22.5,
              'y': 0.0,
              'shape': 'rsquare',
              'deps': ['emf_tier3'],
              'item': 'pipez:item_pipe*8 pipez:fluid_pipe*8 pipez:energy_pipe*8',
              'icon': 'pipez:item_pipe',
              'xp': 70,
              'reward': 'pipez:wrench*1 pipez:universal_pipe*8',
              'desc': ['Craft Pipez Item, Fluid, and Energy Pipes—or combine them into Universal Pipes—to '
                       'wire up mob farms, HNN chambers, and reactor coolants cleanly. Shift-right-click a '
                       'pipe end with the Pipez Wrench to toggle extraction mode.',
                       'Team shortcut: check EMI for the Warehouse Sorters project, which crafts eight '
                       'Item Pipes from iron plates, brass plates, an AE2 Logic Processor, and glass.']},
             {'id': 'pipez_upgrades',
              'title': 'Pipez Upgrades & Smart Filters',
              'subtitle': 'Pipez • High-Speed Routing & Whitelists',
              'x': 25.0,
              'y': 0.0,
              'shape': 'square',
              'deps': ['pipez_core'],
              'item': 'pipez:improved_upgrade pipez:advanced_upgrade',
              'icon': 'pipez:ultimate_upgrade',
              'xp': 125,
              'reward': 'pipez:ultimate_upgrade*1 pipez:filter_destination_tool*1',
              'desc': ['Right-click an extracting pipe face with Basic, Improved, Advanced, or Ultimate '
                       'Upgrades to multiply transfer speeds and unlock whitelist/blacklist filtering, '
                       'round-robin distribution, and redstone control.',
                       'Use the Filter Destination Tool to bind specific filtered items to exact target '
                       "chests or machines. Improved Upgrades also fuel Vyx-Craft's 2x AE2 Storage Bus "
                       'synergy with Sophisticated Storage.']},
             {'id': 'trash_cans',
              'title': 'Trash Cans Overflow Control',
              'subtitle': 'Trash Cans • Filtered Item, Fluid & FE Voiding',
              'x': 27.5,
              'y': 0.0,
              'shape': 'circle',
              'deps': ['pipez_upgrades'],
              'item': 'trashcans:item_trash_can trashcans:liquid_trash_can trashcans:energy_trash_can',
              'icon': 'trashcans:ultimate_trash_can',
              'xp': 90,
              'reward': 'trashcans:ultimate_trash_can*1',
              'desc': ['Mob farms, quarries, and fluid refineries quickly jam storage if junk drops or '
                       'byproduct fluids overflow. Place Item, Liquid, or Energy Trash Cans on '
                       'low-priority Pipez branches to void unwanted excess safely.',
                       'Always configure the built-in whitelist/blacklist filter inside the Trash Can '
                       'GUI—or combine all three into the rewarded Ultimate Trash Can for one-block '
                       'overflow protection.']},
             {'id': 'tesseract_link',
              'title': 'Tesseract Interdimensional Hub',
              'subtitle': 'Realm Gate • Enderscape + Ender Core',
              'x': 30.0,
              'y': 0.0,
              'shape': 'octagon',
              'deps': ['trash_cans'],
              'item': 'tesseract:tesseract',
              'xp': 340,
              'reward': 'tesseract:tesseract*1 powah:ender_core*1',
              'desc': ['Forge the Tesseract to teleport Items, Fluids, and Energy instantaneously across '
                       'any distance or dimension on private named channels. In Vyx-Craft, it is gated '
                       'behind Enderscape Nebulite, Powah! Ender Cores, Tech Tier 3, and a Tier 3 '
                       'catalyst.',
                       'Synergy shortcut: adding an AE2 Engineering Processor into the center slot crafts '
                       'two Tesseracts per batch so you immediately have a matched sending and receiving '
                       'pair!']},
             {'id': 'air_parts',
              'title': 'Hull, Sail & Propeller',
              'subtitle': 'Immersive Aircraft • Airframe Foundations',
              'x': 0.0,
              'y': -2.5,
              'shape': 'rsquare',
              'deps': ['hnn_deep_learner'],
              'item': 'immersive_aircraft:hull immersive_aircraft:sail immersive_aircraft:propeller',
              'icon': 'immersive_aircraft:propeller',
              'xp': 35,
              'reward': 'immersive_aircraft:hull*2 immersive_aircraft:sail*2',
              'desc': ['Shape logs and iron into Aircraft Hulls, stitch wool and string into Sails, and '
                       'forge Propellers to start your fleet. Every aircraft in Immersive Aircraft and Man '
                       'of Many Planes is built from these modular components.',
                       'Joint project tip: check EMI for the Airmail recipe, which turns a Create '
                       "Propeller, Farmer's Delight Canvas, and brass plate into two Aircraft "
                       'Propellers.']},
             {'id': 'air_engine',
              'title': 'Boiler & Steam Engine',
              'subtitle': 'Immersive Aircraft • Fuel-Powered Thrust',
              'x': 2.5,
              'y': -2.5,
              'shape': 'gear',
              'deps': ['air_parts'],
              'item': 'immersive_aircraft:boiler immersive_aircraft:engine',
              'icon': 'immersive_aircraft:engine',
              'xp': 50,
              'reward': 'immersive_aircraft:industrial_gears*2 minecraft:coal_block*2',
              'desc': ['Assemble a copper Boiler and enclose it with iron, pistons, and stone crafting '
                       'materials to build an Aircraft Engine. In Vyx-Craft, modded stones work seamlessly '
                       'in the engine recipe.',
                       'Sky-Captain synergy: combining a Boiler, iron ingots, and two Tech Tier 1 parts '
                       "crafts two Engines at once! Open any aircraft's inventory with Shift-Right-Click "
                       'or E while seated to load coal or wood fuel.']},
             {'id': 'air_airship',
              'title': 'Airship',
              'subtitle': 'Immersive Aircraft • Stable Vertical Flight',
              'x': 5.0,
              'y': -2.5,
              'shape': 'hexagon',
              'deps': ['air_engine'],
              'item': 'immersive_aircraft:airship',
              'xp': 75,
              'reward': 'immersive_aircraft:gyroscope*1 minecraft:coal*24',
              'desc': ['Combine Sails, Hulls, a Propeller, and an Engine to launch your first Airship. '
                       'Airships hover effortlessly, climb straight up, and let you scout structures or '
                       'cross oceans without risking a fatal stall.',
                       'Keep a Spyglass and Waystone warp supplies packed when charting new frontiers—you '
                       'can pick the Airship right back up by breaking it with an empty hand or wrench.']},
             {'id': 'air_cargo',
              'title': 'Cargo Airship',
              'subtitle': 'Immersive Aircraft • Airborne Supply Hauler',
              'x': 7.5,
              'y': -2.5,
              'shape': 'square',
              'deps': ['air_airship'],
              'item': 'immersive_aircraft:cargo_airship',
              'xp': 90,
              'reward': 'immersive_aircraft:steel_boiler*1 minecraft:chest*4',
              'desc': ['Upgrade an Airship with chests and extra Hulls to create a Cargo Airship carrying '
                       'generous onboard inventory slots.',
                       'Use it to haul MineColonies building kits, dungeon Lootr spoils, or remote quarry '
                       'shipments across continents in a single trip.']},
             {'id': 'air_biplane',
              'title': 'Biplane',
              'subtitle': 'Immersive Aircraft • High-Speed Cruiser',
              'x': 10.0,
              'y': -2.5,
              'shape': 'gear',
              'deps': ['air_cargo'],
              'item': 'immersive_aircraft:biplane',
              'xp': 105,
              'reward': 'immersive_aircraft:enhanced_propeller*1 immersive_aircraft:sturdy_pipes*1',
              'desc': ['Build a Biplane when speed matters more than hovering. Give yourself a short flat '
                       'runway to build airspeed, pitch smoothly upward, and cruise over mountains far '
                       'faster than an Airship.',
                       "Slot the rewarded Enhanced Propeller and Sturdy Pipes into the Biplane's upgrade "
                       'slots to sharpen acceleration and fuel handling.']},
             {'id': 'air_gyrodyne',
              'title': 'Gyrodyne',
              'subtitle': 'Immersive Aircraft • Fuel-Free Rotorcraft',
              'x': 12.5,
              'y': -2.5,
              'shape': 'gear',
              'deps': ['air_biplane'],
              'item': 'immersive_aircraft:gyrodyne',
              'xp': 95,
              'reward': 'minecraft:golden_carrot*12 immersive_aircraft:gyroscope_hud*1',
              'desc': ['Construct the Gyrodyne—a compact manual-pedal autogyro powered by player stamina '
                       'rather than coal! Pump the controls to spin up the top rotor and glide safely '
                       'across ravines and Aether islands.',
                       'Because it never needs fuel, keeping a packed Gyrodyne in your backpack makes an '
                       'unbeatable emergency escape craft.']},
             {'id': 'air_warship',
              'title': 'Sky Warship',
              'subtitle': 'Immersive Aircraft • Multi-Crew Flagship',
              'x': 15.0,
              'y': -2.5,
              'shape': 'octagon',
              'deps': ['air_gyrodyne'],
              'item': 'immersive_aircraft:warship',
              'xp': 165,
              'reward': 'immersive_aircraft:rotary_cannon*1 immersive_aircraft:bomb_bay*1',
              'desc': ['Assemble the massive Warship—a multi-seat airborne dreadnought combining heavy '
                       'cargo holds, high durability, and generous weapon and engine upgrade slots.',
                       'Load your whole party aboard before assaulting roaming dragons, sky citadels, or '
                       'distant Cataclysm fortresses, and outfit the hull with the rewarded Rotary Cannon '
                       'or Bomb Bay.']},
             {'id': 'momp_economy',
              'title': 'Economy Plane',
              'subtitle': 'Man of Many Planes • Long-Range Scout',
              'x': 17.5,
              'y': -2.5,
              'shape': 'gear',
              'deps': ['air_warship'],
              'item': 'man_of_many_planes:economy_plane',
              'xp': 180,
              'reward': 'minecraft:coal_block*4 immersive_aircraft:telescope*1',
              'desc': ['Craft the Economy Plane from Man of Many Planes—an efficient fixed-wing bush plane '
                       'tuned for long-distance reconnaissance with minimal fuel consumption.',
                       'Pair it with an Eco Engine and Improved Landing Gear to hop between remote biomes, '
                       'waystones, and boss arenas effortlessly.']},
             {'id': 'momp_scarlet',
              'title': 'Scarlet Biplane',
              'subtitle': 'Man of Many Planes • Aerobatic Ace',
              'x': 20.0,
              'y': -2.5,
              'shape': 'hexagon',
              'deps': ['momp_economy'],
              'item': 'man_of_many_planes:scarlet_biplane',
              'xp': 220,
              'reward': 'minecraft:firework_rocket*24 immersive_aircraft:enhanced_propeller*1',
              'desc': ['Build the iconic Scarlet Biplane—a razor-sharp, high-velocity interceptor built '
                       'for banking turns, rapid climbs, and aerial dogfights.',
                       'Equip it with a Nether Engine, Hull Reinforcement, and a Heavy Crossbow to '
                       'dominate the skies over every dimension.']},
             {'id': 'air_hull_reinf',
              'title': 'Hull Reinforcement',
              'subtitle': 'Realm Gate • Aether Zanite & Bio Crystal',
              'x': 2.5,
              'y': -5.0,
              'shape': 'diamond',
              'deps': ['air_engine'],
              'item': 'immersive_aircraft:hull_reinforcement',
              'xp': 120,
              'reward': 'immersive_aircraft:hull_reinforcement*1',
              'desc': ['In Vyx-Craft, Hull Reinforcement is intertwined with the Aether: craft it from '
                       'Create Sturdy Sheets, Deep Aether Bio Crystals, Aether Zanite Gemstones, and '
                       'Colony Tier 1 supplies.',
                       'Sky-Captain synergy: combine iron ingots, Zanite, Bio Crystals, and Tech Tier 1 '
                       'parts to forge two Hull Reinforcements at once! Installing it massively boosts '
                       'aircraft armor and crash resilience.']},
             {'id': 'air_landing_gear',
              'title': 'Improved Landing Gear',
              'subtitle': 'Aircraft Upgrade • Rough-Field Touchdowns',
              'x': 5.0,
              'y': -5.0,
              'shape': 'square',
              'deps': ['air_hull_reinf'],
              'item': 'immersive_aircraft:improved_landing_gear',
              'xp': 80,
              'reward': 'minecraft:iron_ingot*8 minecraft:leather*6',
              'desc': ['Craft Improved Landing Gear and slot it into any wheeled aircraft to cut ground '
                       'drag, absorb bumpy landings on hills, and shorten takeoff distances.',
                       'Essential on Biplanes, Economy Planes, and the Scarlet Biplane whenever you land '
                       'near rugged dungeon clearings without a paved airstrip.']},
             {'id': 'air_eco_engine',
              'title': 'Eco Engine',
              'subtitle': 'Aircraft Upgrade • Stretched Fuel Range',
              'x': 7.5,
              'y': -5.0,
              'shape': 'gear',
              'deps': ['air_landing_gear'],
              'item': 'immersive_aircraft:eco_engine',
              'xp': 95,
              'reward': 'minecraft:coal_block*3 immersive_aircraft:boiler*1',
              'desc': ["Install an Eco Engine inside your aircraft's upgrade bay to sharply lower fuel "
                       'burn per minute while maintaining dependable cruise thrust.',
                       'Ideal for Cargo Airships and long scouting runs where you want maximum flight time '
                       'per stack of coal or charcoal.']},
             {'id': 'air_nether_engine',
              'title': 'Nether Engine',
              'subtitle': 'Aircraft Upgrade • High-Thrust Propulsion',
              'x': 10.0,
              'y': -5.0,
              'shape': 'gear',
              'deps': ['air_eco_engine'],
              'item': 'immersive_aircraft:nether_engine',
              'xp': 130,
              'reward': 'minecraft:blaze_rod*6 immersive_aircraft:steel_boiler*1',
              'desc': ['Forge a Nether Engine to trade extra fuel draw for raw acceleration and steep '
                       'climb power—perfect for hauling fully loaded Warships or launching high-speed '
                       'Biplane strafing runs.',
                       'Pair it with a Steel Boiler to maximize thrust output across high-altitude '
                       'mountain ranges and Nether caverns.']},
             {'id': 'air_heavy_crossbow',
              'title': 'Heavy Crossbow Turret',
              'subtitle': 'Aircraft Upgrade • Mounted Aerial Defense',
              'x': 12.5,
              'y': -5.0,
              'shape': 'square',
              'deps': ['air_nether_engine'],
              'item': 'immersive_aircraft:heavy_crossbow',
              'xp': 115,
              'reward': 'minecraft:arrow*32 immersive_aircraft:industrial_gears*2',
              'desc': ['Mount a Heavy Crossbow into an aircraft weapon slot and stock arrows in the '
                       "craft's cargo bay to fire high-velocity bolts directly from the cockpit.",
                       'Keep one bolted onto your Biplane or Warship to swat phantoms, ghasts, and hostile '
                       'sky mobs while keeping both hands on the stick.']},
             {'id': 'im_tunnel_digger',
              'title': 'Tunnel Digger',
              'subtitle': 'Immersive Machinery • Rideable Boring Rig',
              'x': 15.0,
              'y': -5.0,
              'shape': 'gear',
              'deps': ['air_warship'],
              'item': 'immersive_machinery:tunnel_digger',
              'xp': 140,
              'reward': 'immersive_machinery:diamond_drill*1 immersive_machinery:redstone_mechanism*2',
              'desc': ['Step into Immersive Machinery with the rideable Tunnel Digger—a fueled mechanical '
                       'excavator that carves clean, wide subterranean tunnels straight through stone and '
                       'deepslate.',
                       'Equip the rewarded Diamond Drill (and later upgrade to a Netherite Drill) to slice '
                       'rapidly through deep ore layers and underground highways.']},
             {'id': 'im_bamboo_bee',
              'title': 'Bamboo Bee Drone',
              'subtitle': 'Immersive Machinery • Aerial Harvester',
              'x': 17.5,
              'y': -5.0,
              'shape': 'gear',
              'deps': ['im_tunnel_digger'],
              'item': 'immersive_machinery:bamboo_bee',
              'xp': 125,
              'reward': 'minecraft:bamboo*24 immersive_machinery:redstone_mechanism*2',
              'desc': ['Deploy the Bamboo Bee—an autonomous winged clockwork harvester from Immersive '
                       'Machinery that zips around nearby crops, bamboo groves, and farms gathering drops '
                       'automatically.',
                       'Pair it with an adjacent storage chest or Pipez collection line to keep biofuel, '
                       'wood, and food stocks overflowing hands-free.']},
             {'id': 'im_copperfin',
              'title': 'Copperfin Submarine',
              'subtitle': 'Immersive Machinery • Deep-Sea Explorer',
              'x': 20.0,
              'y': -5.0,
              'shape': 'gear',
              'deps': ['im_bamboo_bee'],
              'item': 'immersive_machinery:copperfin',
              'xp': 145,
              'reward': 'minecraft:copper_ingot*16 minecraft:glowstone_dust*12',
              'desc': ['Launch the Copperfin Submarine to dive effortlessly into ocean trenches, flooded '
                       'ruins, and Aquamirae sea floors without worrying about drowning or mining fatigue.',
                       'Keep coal fueled in its boiler and use its pressurized cabin to scout underwater '
                       'monuments and retrieve deep-sea treasure safely.']},
             {'id': 'im_redstone_sheep',
              'title': 'Redstone Sheep',
              'subtitle': 'Immersive Machinery • Clockwork Farmhand',
              'x': 22.5,
              'y': -5.0,
              'shape': 'hexagon',
              'deps': ['im_copperfin'],
              'item': 'immersive_machinery:redstone_sheep',
              'xp': 160,
              'reward': 'immersive_machinery:netherite_drill*1 minecraft:redstone_block*4',
              'desc': ['Craft the Redstone Sheep automaton to patrol your farmland, shearing, harvesting, '
                       'and tending crops with charming clockwork reliability.',
                       'Combined with Bamboo Bees, Tunnel Diggers, and Copperfins, your base now commands '
                       'automated air, land, subterranean, and deep-sea machinery!']},
             {'id': 'cc_computer',
              'title': 'CC:Tweaked Computer',
              'subtitle': 'CC:Tweaked • Lua Scripting Basics',
              'x': 0.0,
              'y': 2.5,
              'shape': 'rsquare',
              'deps': ['hnn_deep_learner'],
              'item': 'computercraft:computer_normal',
              'xp': 35,
              'reward': 'minecraft:redstone*16 minecraft:repeater*4',
              'desc': ['Craft a Computer from solid stone (any `#vyx:solid_stone` works in Vyx-Craft!), '
                       'redstone, and a glass pane. Open the terminal and type `help` or `edit '
                       'startup.lua` to write persistent Lua automation scripts.',
                       'Even a basic Computer can read and emit redstone on all six sides, making it a '
                       'compact, programmable controller for farms, doors, and early generators.']},
             {'id': 'cc_adv_computer',
              'title': 'Advanced Computer',
              'subtitle': 'CC:Tweaked • Color GUI & Multishell',
              'x': 2.5,
              'y': 2.5,
              'shape': 'gear',
              'deps': ['cc_computer'],
              'item': 'computercraft:computer_advanced',
              'xp': 60,
              'reward': 'minecraft:gold_ingot*6 minecraft:comparator*2',
              'desc': ['Upgrade to a gold-cased Advanced Computer for full color output, mouse click '
                       'interaction, syntax-highlighted code editing, and multishell tabs that run '
                       'multiple background scripts at once.',
                       'Use an Advanced Computer as the master server for your base telemetry, reactor '
                       'safety loops, and turtle fleet dispatching.']},
             {'id': 'cc_pocket',
              'title': 'Pocket Computer',
              'subtitle': 'CC:Tweaked • Handheld Control Deck',
              'x': 5.0,
              'y': 2.5,
              'shape': 'square',
              'deps': ['cc_adv_computer'],
              'item': 'computercraft:pocket_computer_advanced',
              'xp': 85,
              'reward': 'computercraft:wireless_modem_normal*2',
              'desc': ['Craft an Advanced Pocket Computer to carry a live Lua terminal in your hotbar. '
                       'Combine it with a Wireless or Ender Modem in a crafting grid to turn it into a '
                       'remote control wand for your entire factory.',
                       'Query reactor charge levels, toggle HNN simulations, or call mining turtles home '
                       'from anywhere in the world with a single keystroke.']},
             {'id': 'cc_wired_modem',
              'title': 'Wired Modems & LAN Cables',
              'subtitle': 'CC:Tweaked • Peripheral Networking',
              'x': 7.5,
              'y': 2.5,
              'shape': 'circle',
              'deps': ['cc_pocket'],
              'item': 'computercraft:wired_modem computercraft:cable*8',
              'icon': 'computercraft:wired_modem',
              'xp': 95,
              'reward': 'computercraft:wired_modem_full*2 computercraft:cable*16',
              'desc': ['Attach Wired Modems to computers, chests, monitors, and power blocks, then link '
                       'them with Networking Cables. Right-click each Wired Modem until its ring glows red '
                       'to register that peripheral on the network.',
                       'From Lua, call `peripheral.getNames()` to inspect inventories, transfer items '
                       'between chests programmatically, or read live FE buffers across your entire '
                       'factory.']},
             {'id': 'cc_wireless_modem',
              'title': 'Wireless & Ender Modems',
              'subtitle': 'CC:Tweaked • Cross-Dimension Rednet (Tech T2)',
              'x': 10.0,
              'y': 2.5,
              'shape': 'diamond',
              'deps': ['cc_wired_modem'],
              'item': 'computercraft:wireless_modem_advanced',
              'xp': 135,
              'reward': 'computercraft:wireless_modem_advanced*1 minecraft:ender_eye*2',
              'desc': ['Attach standard Wireless Modems for short-range radio links, or craft an Advanced '
                       'Ender Modem for unlimited cross-dimensional `rednet` messaging—it also qualifies '
                       'as a Tech Tier 2 component in Vyx-Craft!',
                       'Broadcast live telemetry from remote quarries, orbital outposts, or Nether farms '
                       'straight back to your Overworld control room.']},
             {'id': 'cc_monitor',
              'title': 'Advanced Monitor Wall',
              'subtitle': 'CC:Tweaked • Live Base Telemetry Display',
              'x': 12.5,
              'y': 2.5,
              'shape': 'hexagon',
              'deps': ['cc_wireless_modem'],
              'item': 'computercraft:monitor_advanced*4',
              'icon': 'computercraft:monitor_advanced',
              'xp': 155,
              'reward': 'computercraft:monitor_advanced*4 minecraft:glowstone_dust*8',
              'desc': ['Tile Advanced Monitors into a seamless color touchscreen wall (up to 8x6 blocks) '
                       'and bind it to an Advanced Computer either directly or over Wired Modems.',
                       'Run `monitor <side> <program>` or draw custom gauges in Lua to display real-time '
                       'Powah! and Oritech reactor power curves, HNN loot quotas, and clickable base-wide '
                       'redstone switches.']},
             {'id': 'cc_turtle',
              'title': 'Programmable Turtle',
              'subtitle': 'CC:Tweaked • Autonomous Lua Robotics',
              'x': 2.5,
              'y': 5.0,
              'shape': 'gear',
              'deps': ['cc_adv_computer'],
              'item': 'computercraft:turtle_normal',
              'xp': 75,
              'reward': 'minecraft:coal_block*2 minecraft:hopper*2',
              'desc': ['Combine a Computer with iron and a chest to build a Turtle—a mobile robot with '
                       'sixteen inventory slots that moves, places blocks, and interacts with the world '
                       'via Lua scripts.',
                       'Place coal or lava buckets inside slot 1 and run `refuel all` before launching '
                       'jobs, and always label your turtle (`label set worker1`) so it keeps its fuel and '
                       'scripts when broken!']},
             {'id': 'cc_mining_turtle',
              'title': 'Advanced Mining Turtle',
              'subtitle': 'CC:Tweaked • Automated Quarry & Tunneling',
              'x': 5.0,
              'y': 5.0,
              'shape': 'hexagon',
              'deps': ['cc_turtle'],
              'item': 'computercraft:turtle_advanced minecraft:diamond_pickaxe',
              'icon': 'computercraft:turtle_advanced',
              'xp': 125,
              'reward': 'minecraft:diamond*4 minecraft:coal_block*4',
              'desc': ['Craft an Advanced Turtle and combine it with a Diamond Pickaxe in a crafting grid '
                       'to equip it as a Mining Turtle. Built-in commands like `tunnel 32` and `excavate '
                       '9` start digging immediately with zero coding required.',
                       'Place a chest directly behind a Mining Turtle before running `excavate` so it '
                       'automatically returns to unload ores and cobble whenever its inventory fills up.']},
             {'id': 'cc_disk_drive',
              'title': 'Disk Drive & Floppy Disks',
              'subtitle': 'CC:Tweaked • Script Backups & Fleet Cloning',
              'x': 7.5,
              'y': 5.0,
              'shape': 'square',
              'deps': ['cc_mining_turtle'],
              'item': 'computercraft:disk_drive computercraft:disk',
              'icon': 'computercraft:disk_drive',
              'xp': 95,
              'reward': 'computercraft:disk*3 computercraft:printer*1',
              'desc': ['Set a Disk Drive beside any Computer or Turtle and insert a Floppy Disk to mount '
                       '`/disk` for portable storage. Copy scripts with `cp startup.lua /disk/startup.lua` '
                       'so your best programs are never lost.',
                       'Drop a bootable disk into a Disk Drive next to fresh turtles to auto-install your '
                       'mining, tree-farming, or reactor-monitoring software across an entire fleet in '
                       'seconds.']},
             {'id': 'cc_peripheral_hub',
              'title': 'Redstone Relay & Speaker Alarms',
              'subtitle': 'CC:Tweaked • Safety Cutoffs & Audio Alerts',
              'x': 10.0,
              'y': 5.0,
              'shape': 'circle',
              'deps': ['cc_disk_drive', 'cc_wireless_modem'],
              'item': 'computercraft:redstone_relay computercraft:speaker',
              'icon': 'computercraft:speaker',
              'xp': 130,
              'reward': 'computercraft:redstone_relay*2 minecraft:redstone_block*2',
              'desc': ['Wire Redstone Relays onto your Wired Modem network to toggle distant Oritech '
                       'Reactor cutoff ports, HNN chambers, or mob farms cleanly from one central Lua '
                       'script.',
                       'Attach a Speaker to play custom warning chimes or DFPWM alerts whenever reactor '
                       'heat spikes, Uraninite runs low, or a quarry finishes its chunk!']}]}]
