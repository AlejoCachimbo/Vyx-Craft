"""Branching FTB Quest trees for Malum, EvilCraft, Occultism, Thaumaturge, and Forbidden & Arcanus."""

TREES = [{'slug': 'malum',
  'group': 'dark',
  'title': 'Malum • Spirit Arcana & Soulcraft',
  'icon': 'malum:spirit_altar',
  'quests': [{'id': 'malum_encyclopedia',
              'title': 'Encyclopedia Arcana',
              'subtitle': "Open Malum's treatise on soul-splitting and spirit alchemy",
              'x': 0.0,
              'y': 0.0,
              'deps': [],
              'item': 'malum:encyclopedia_arcana',
              'icon': 'malum:encyclopedia_arcana',
              'shape': 'gear',
              'size': 1.3,
              'xp': 25,
              'reward': 'malum:raw_soulstone*8 minecraft:torch*16',
              'desc': ['Mine Soulstone Ore underground, smelt Raw Soulstone into Refined Soulstone, and '
                       'combine it with a book to bind the Encyclopedia Arcana. This tome tracks every '
                       'spirit rite, infusion recipe, and progression milestone in Malum.',
                       'Keep the Encyclopedia on hand while building your workshop: each unlocked chapter '
                       'reveals hidden entries as you discover new materials, and this tree splits upward '
                       'into Malum gear and totems and downward into EvilCraft blood industry.'],
              'legacy': 'guide_malum_evilcraft:malum_encyclopedia'},
             {'id': 'malum_soulstone',
              'title': 'Soulstone & Brilliance',
              'subtitle': 'Refine subterranean soul-bearing ores for occult crafting',
              'x': 2.5,
              'y': 0.0,
              'deps': ['malum_encyclopedia'],
              'item': 'malum:refined_soulstone*4',
              'icon': 'malum:refined_soulstone',
              'shape': 'square',
              'xp': 35,
              'reward': 'malum:raw_brilliance*6 minecraft:iron_ingot*6',
              'desc': ['Deep caverns hold veins of Soulstone Ore, Deepslate Soulstone Ore, and Brilliant '
                       'Stone. Smelt Raw Soulstone into Refined Soulstone for your first scythe, '
                       'pedestals, and altar core.',
                       'Break Brilliant Stone clusters whenever you spot their glowing flecks: Refined '
                       'Brilliance converts directly into experience orbs when right-clicked and powers '
                       'advanced Runic and Obelisk crafts later on.'],
              'legacy': 'guide_malum_evilcraft:malum_soulstone'},
             {'id': 'malum_crude_scythe',
              'title': 'Crude Scythe & Spirit Harvesting',
              'subtitle': 'Reap elemental spirits from living and undead foes',
              'x': 5.0,
              'y': 0.0,
              'deps': ['malum_soulstone'],
              'item': 'malum:crude_scythe',
              'icon': 'malum:crude_scythe',
              'shape': 'square',
              'xp': 50,
              'reward': 'malum:arcane_spirit*6 malum:sacred_spirit*6 malum:wicked_spirit*6',
              'desc': ['Forge a Crude Scythe from three iron ingots, two sticks, and a Refined Soulstone. '
                       'Landing the killing blow on any mob with a scythe splits loose glowing elemental '
                       "spirits matching that creature's nature.",
                       'Cows and sheep yield Sacred and Earthen spirits, pigs and villagers Sacred, and '
                       'flying creatures Aerial. Zombies yield Wicked, skeletons Arcane and Wicked, witches '
                       'Wicked and Arcane, while Nether creatures yield Infernal and water creatures '
                       'Aqueous. Carry a Soulwoven Pouch later so loose spirits never clutter your '
                       'inventory.',
                       'Vyx-Craft Synergy: Once you start EvilCraft, you can craft 2x Wicked Spirits '
                       'deterministically from one Crushed Dark Gem, one Condensed Blood, and one Hex '
                       'Ash.'],
              'legacy': 'guide_malum_evilcraft:malum_crude_scythe'},
             {'id': 'malum_spirit_altar',
              'title': 'The Spirit Altar',
              'subtitle': 'Infuse raw materials with floating spirit essence',
              'x': 7.5,
              'y': 0.0,
              'deps': ['malum_crude_scythe'],
              'item': 'malum:spirit_altar',
              'icon': 'malum:spirit_altar',
              'shape': 'hexagon',
              'size': 1.2,
              'xp': 75,
              'reward': 'malum:runewood_item_pedestal*4 malum:hex_ash*4',
              'desc': ['Harvest golden-leafed Runewood trees on the surface, then craft a Spirit Altar '
                       'from four Runewood Planks, two gold ingots, and one Refined Soulstone. Surround '
                       'the altar with Runewood Item Pedestals or Stands within four blocks.',
                       'Right-click the main reagent onto the altar top, place side ingredients on nearby '
                       'pedestals, and add the required spirits directly into the altar. Try infusing '
                       'gunpowder with an Arcane Spirit first to produce Hex Ash.',
                       'If an infusion does not start, verify every pedestal is within range and add '
                       'Runewood Obelisks nearby to accelerate ritual speed.'],
              'legacy': 'guide_malum_evilcraft:malum_spirit_altar'},
             {'id': 'malum_runewood_jars',
              'title': 'Runewood & Spirit Jars',
              'subtitle': 'Plant Runewood groves and bottle harvested spirits',
              'x': 10.0,
              'y': 0.0,
              'deps': ['malum_spirit_altar'],
              'item': 'malum:spirit_jar*4 malum:runewood_sapling',
              'icon': 'malum:spirit_jar',
              'shape': 'circle',
              'xp': 65,
              'reward': 'malum:soulwoven_pouch malum:runewood_planks*16',
              'desc': ['Plant Runewood Saplings beside your base so you have a renewable supply of '
                       'Runewood logs, saplings, and Runic Sap for pedestals and totems. Craft Spirit Jars '
                       'from Hallowed Gold and a glass block to display and store each spirit '
                       'type neatly.',
                       'Right-click a Spirit Jar with a spirit to lock its type and deposit your entire '
                       'stack, or punch it to pull spirits back out. You can also place filled Spirit Jars '
                       'around a Spirit Altar and extract directly from them with automation.'],
              'legacy': 'guide_malum_evilcraft:malum_runewood_jars'},
             {'id': 'malum_hallowed_gold',
              'title': 'Hallowed Gold Ingots',
              'subtitle': 'Purify gold with Sacred and Arcane spirits',
              'x': 12.5,
              'y': 0.0,
              'deps': ['malum_runewood_jars'],
              'item': 'malum:hallowed_gold_ingot*4',
              'icon': 'malum:hallowed_gold_ingot',
              'shape': 'square',
              'xp': 95,
              'reward': 'malum:hallowed_gold_ingot*4 malum:arcane_spirit*8',
              'desc': ['Place a gold ingot on your Spirit Altar with four Nether Quartz on surrounding '
                       'pedestals, then infuse it with one Sacred Spirit and one Arcane Spirit to forge '
                       'Hallowed Gold.',
                       "Hallowed Gold anchors Malum's gilded trinkets, Spirit Jars, and higher-tier "
                       'pedestals, and counts as a Tier 2 Dark Magic reagent (#vyx:dark_t2) across '
                       "Vyx-Craft's intertwined recipes.",
                       'Vyx-Craft Synergies: Combine a MineColonies Ancient Tome, Condensed Blood, an '
                       'Arcane Spirit, and two gold ingots for 3x Hallowed Gold; or combine Hallowed Gold '
                       'with an Infernal Spirit, Occultism Spirit Attuned Gem, and Blaze Rod for 2x Afrit '
                       'Essence.'],
              'legacy': 'guide_malum_evilcraft:malum_hallowed_gold'},
             {'id': 'malum_soul_stained_steel',
              'title': 'Soul-Stained Steel',
              'subtitle': 'Temper iron with Wicked, Earthen, and Arcane spirits',
              'x': 15.0,
              'y': 0.0,
              'deps': ['malum_hallowed_gold'],
              'item': 'malum:soul_stained_steel_ingot*4',
              'icon': 'malum:soul_stained_steel_ingot',
              'shape': 'hexagon',
              'xp': 130,
              'reward': 'malum:soul_stained_steel_plating*4 malum:wicked_spirit*8',
              'desc': ['Infuse an iron ingot on your Spirit Altar alongside four Refined Soulstone on '
                       'pedestals using three Wicked Spirits, one Earthen Spirit, and one Arcane Spirit to '
                       'create Soul-Stained Steel.',
                       'This dark alloy unlocks upgraded scythes, Soulward armor, and eventually '
                       'Malignant Pewter. Keep a steady stock of Wicked and Arcane spirits on '
                       'hand because nearly every mid-game Malum machine requires it.',
                       'Vyx-Craft Remembrance: Corruption from Graveyard crypt loot and corrupted mobs '
                       'combines with a Dark Iron Ingot and an iron ingot for 4x '
                       'Soul-Stained Steel Ingots.'],
              'legacy': 'guide_malum_evilcraft:malum_soul_stained_steel'},
             {'id': 'malum_soulwood_workbench',
              'title': 'Soulwood & Runic Workbench',
              'subtitle': 'Corrupt a Runewood sapling and etch spirit runes',
              'x': 17.5,
              'y': 0.0,
              'deps': ['malum_soul_stained_steel'],
              'item': 'malum:soulwood_sapling malum:runic_workbench',
              'icon': 'malum:runic_workbench',
              'shape': 'square',
              'xp': 150,
              'reward': 'malum:tainted_rock*16 malum:twisted_rock*16',
              'desc': ['Infuse a Runewood Sapling into a Soulwood Sapling (or trigger a Corrupted Totemic '
                       'Rite on a growing sapling) and plant it away from valuable crops—its roots spread '
                       'Blighted Earth and yield Soulwood Logs and Cursed Sap.',
                       'Craft the Runic Workbench on your Spirit Altar with Sacred, Arcane, and Aqueous '
                       'spirits, Runewood planks, Soulwoven Silk, Hallowed Gold, and a Runewood Item '
                       'Pedestal. Socket a rune shape slate into the workbench with Tainted or Twisted Rock '
                       'and matching spirits to carve wearable Runes for your Accessories brooch slots.'],
              'legacy': 'guide_malum_evilcraft:malum_soulwood_workbench'},
             {'id': 'malum_spirit_crucible',
              'title': 'Spirit Crucible & Spirit Focusing',
              'subtitle': 'Duplicate metals and transmute alchemical nodes',
              'x': 20.0,
              'y': 0.0,
              'deps': ['malum_soulwood_workbench'],
              'item': 'malum:spirit_crucible malum:alchemical_impetus',
              'icon': 'malum:spirit_crucible',
              'shape': 'hexagon',
              'xp': 190,
              'reward': 'malum:spirit_catalyzer malum:alchemical_calx*8',
              'desc': ['Infuse a furnace with Hex Ash, Tainted Rock, Twisted Rock, Infernal Spirits, and '
                       'Aqueous Spirits to construct the Spirit Crucible. Pair it with nearby Spirit '
                       'Catalyzers fed by Arcane Charcoal or Blazing Quartz for rapid focusing.',
                       'Craft an Alchemical Impetus and infuse it into metal Impetus cores (Iron, Gold, '
                       'Copper, Silver, Lead, and more). Placing an Impetus inside the Crucible generates '
                       'metal Nodes that smelt directly into nuggets without consuming the ore.',
                       'When an Impetus fractures from heavy use, repair it on a Repair Pylon with its '
                       'repair material and spirits (check EMI) so your transmutation line keeps running.'],
              'legacy': 'guide_malum_evilcraft:malum_spirit_crucible'},
             {'id': 'malum_weeping_well',
              'title': 'The Weeping Well & Void Salts',
              'subtitle': 'Descend to bedrock and barter with the gaping abyss',
              'x': 22.5,
              'y': 0.0,
              'deps': ['malum_spirit_crucible'],
              'item': 'malum:void_salts*4',
              'icon': 'malum:void_salts',
              'shape': 'diamond',
              'xp': 240,
              'reward': 'malum:void_salts*4 malum:null_slate*8',
              'desc': ['Explore deep deepslate layers near bedrock to uncover a Weeping Well—a dark '
                       'Tainted Rock shrine framing a swirling black void pool. Toss Hex Ash into the well '
                       'and wait a moment for Void Salts to be spat out to the south.',
                       'Never jump into the abyss unprepared! Toss Hex Ash for Void Salts or Refined '
                       'Soulstone for Null Slate (check EMI for other offerings). If the well spits an '
                       'item straight back unchanged, verify the exact recipe in EMI before throwing a '
                       'full stack.',
                       "Void Salts count as a Tier 4 Dark Magic catalyst (#vyx:dark_t4) in Vyx-Craft's "
                       'endgame convergence recipes.'],
              'legacy': 'guide_malum_evilcraft:malum_weeping_well'},
             {'id': 'malum_mnemonic_lead',
              'title': 'Mnemonic Fragments & Malignant Lead',
              'subtitle': 'Draw forbidden memories and void-forged ore from the well',
              'x': 25.0,
              'y': 0.0,
              'deps': ['malum_weeping_well'],
              'item': 'malum:mnemonic_fragment*2 malum:malignant_lead*2',
              'icon': 'malum:malignant_lead',
              'shape': 'diamond',
              'xp': 290,
              'reward': 'malum:umbral_spirit*4 malum:eldritch_spirit*4',
              'desc': ['Feed Raw or Refined Brilliance into the Weeping Well for Mnemonic Fragments, and '
                       "Cthonic Gold for Malignant Lead, the raw building blocks of Malum's deepest eldritch craftwork.",
                       'Unlock the Encyclopedia Esoterica by offering your Encyclopedia Arcana to the '
                       'Weeping Well so every Void-infused recipe, Malignant weapon, and Soul-resonating '
                       'trinket becomes visible in-game.'],
              'legacy': 'guide_malum_evilcraft:malum_mnemonic_lead'},
             {'id': 'malum_malignant_pewter',
              'title': 'Malignant Pewter Capstone',
              'subtitle': "Forge Vyx-Craft's realm-gated apex dark alloy",
              'x': 27.5,
              'y': 0.0,
              'deps': ['malum_mnemonic_lead'],
              'item': 'malum:malignant_pewter_ingot*2',
              'icon': 'malum:malignant_pewter_ingot',
              'shape': 'octagon',
              'size': 1.3,
              'xp': 450,
              'reward': 'malum:malignant_pewter_plating*4 malum:void_salts*8',
              'desc': ['In Vyx-Craft, Malignant Pewter needs Reinforced Echo Shards (Warden Carapace, echo shards, and phantom membranes) and cross-lane '
                       'mastery. Craft 2x Malignant Pewter Ingots using four Reinforced Echo Shards '
                       '(Deeper & Darker), two Soul-Stained Steel Ingots, two Tier 2 Dark Magic items '
                       '(#vyx:dark_t2), and one Tier 2 Bruiser item (#vyx:bruiser_t2).',
                       'Malignant Pewter unlocks Malignant Stronghold Armor, top-tier scythes and staves, '
                       'and serves as a Tier 3 Dark Magic catalyst (#vyx:dark_t3).',
                       'Save spare Malignant Pewter alongside Occultism Iesnium and EvilCraft Dark Power '
                       "Gems to forge Forbidden & Arcanus's Eternal Stella through Vyx-Craft's Dark Magic "
                       'synergy recipe!'],
              'legacy': 'guide_malum_evilcraft:malum_malignant_pewter'},
             {'id': 'malum_runewood_totem',
              'title': 'Runewood Totem Base & Rites',
              'subtitle': 'Carve spirit totems to radiate area blessings',
              'x': 7.5,
              'y': -2.5,
              'deps': ['malum_spirit_altar'],
              'item': 'malum:runewood_totem_base malum:totemic_staff',
              'icon': 'malum:runewood_totem_base',
              'shape': 'circle',
              'xp': 75,
              'reward': 'malum:sacred_spirit*8 malum:earthen_spirit*8',
              'desc': ['Craft a Runewood Totem Base and a Totemic Staff, then stack up to five Runewood '
                       'Logs vertically directly on top of the base. Right-click each log with an '
                       'elemental spirit to carve glowing spirit runes into the pillar.',
                       'Totems activate on their own when enough arcana flows through them. Holding the '
                       'Totemic Staff visualizes the area each totem can affect. Rites like Healing mend '
                       'nearby creatures, Nurturing ages animals, and Soaking grows crops.'],
              'legacy': 'guide_malum_evilcraft:malum_runewood_totem'},
             {'id': 'malum_repair_pylon',
              'title': 'Arcana & Repair Pylons',
              'subtitle': 'Automate spirit supply and impetus repair',
              'x': 10.0,
              'y': -2.5,
              'deps': ['malum_runewood_jars'],
              'item': 'malum:repair_pylon malum:arcana_pylon',
              'icon': 'malum:repair_pylon',
              'shape': 'circle',
              'xp': 90,
              'reward': 'malum:alchemical_calx*8 malum:arcane_charcoal*8',
              'desc': ['Place Arcana Pylons near your Spirit Altar to accelerate infusion '
                       'with spirits (each pylon adds speed, up to four). Socket a damaged item into a nearby holder '
                       'with its repair material and spirits to repair it on a Repair Pylon.',
                       'Repair Pylons can also restore damaged Malum tools and armor placed on nearby '
                       'pedestals, making them a cornerstone of an automated dark-magic workshop.'],
              'legacy': 'guide_malum_evilcraft:malum_repair_pylon'},
             {'id': 'malum_gilded_trinkets',
              'title': 'Gilded Rings & Belts',
              'subtitle': 'Craft base spirit jewelry for Accessories slots',
              'x': 12.5,
              'y': -2.5,
              'deps': ['malum_hallowed_gold'],
              'item': 'malum:gilded_ring malum:gilded_belt',
              'icon': 'malum:gilded_ring',
              'shape': 'circle',
              'xp': 95,
              'reward': 'malum:ring_of_esoteric_spoils malum:hallowed_gold_nugget*12',
              'desc': ['Shape Hallowed Gold and leather into Gilded Rings, and Hallowed Gold, leather, and a Refined Soulstone into Gilded Belts, the blanks for '
                       "Malum's powerful accessory trinket catalog. Infuse them on your Spirit Altar to "
                       'specialize into spirit looting, healing, mining, or raw melee damage.',
                       'The Ring of Esoteric Spoils, infused from an Ornate Ring, lets you reap an '
                       'additional spirit from every slain soul.'],
              'legacy': 'guide_malum_evilcraft:malum_gilded_trinkets'},
             {'id': 'malum_soul_steel_scythe',
              'title': 'Soul-Stained Steel Scythe',
              'subtitle': 'Upgrade your reaping blade for sweeping spirit harvests',
              'x': 15.0,
              'y': -2.5,
              'deps': ['malum_soul_stained_steel'],
              'item': 'malum:soul_stained_steel_scythe',
              'icon': 'malum:soul_stained_steel_scythe',
              'shape': 'square',
              'xp': 135,
              'reward': 'malum:arcane_spirit*8 minecraft:experience_bottle*8',
              'desc': ['Upgrade your Crude Scythe on the Spirit Altar using Soul-Stained Steel Ingots and '
                       'Wicked, Earthen, and Arcane spirits. The Soul-Stained Steel Scythe delivers '
                       'stronger sweeping arcs, higher durability, and superior spirit yield.',
                       "Enchant it with Malum's Rebound or Spirit Plunder enchantments to throw your "
                       'scythe like a returning boomerang and reap extra spirits when shattering a soul.'],
              'legacy': 'guide_malum_evilcraft:malum_soul_steel_scythe'},
             {'id': 'malum_runic_inscriptions',
              'title': 'Runic Brooches & Spirit Runes',
              'subtitle': 'Slot custom passive runes into Accessories brooches',
              'x': 17.5,
              'y': -2.5,
              'deps': ['malum_soulwood_workbench'],
              'item': 'malum:runic_brooch malum:rune_of_vitality',
              'icon': 'malum:runic_brooch',
              'shape': 'square',
              'xp': 150,
              'reward': 'malum:rune_of_protection malum:rune_of_dexterity',
              'desc': ['Equip a Runic Brooch (or upgrade to an Elaborate or Gluttonous Brooch) to unlock '
                       'extra Rune Accessories slots. Etch Runes like Vitality, Protection, Dexterity, and '
                       'Spell Mastery at your Runic Workbench.',
                       'Mix defensive runes with offensive or utility runes—Runes stack cleanly alongside '
                       'rings, necklaces, and belts to customize your combat build for boss fights.'],
              'legacy': 'guide_malum_evilcraft:malum_runic_inscriptions'},
             {'id': 'malum_tyrving',
              'title': 'Tyrving, the Spirit-Rend Blade',
              'subtitle': "Wield a cursed sword that scales with your enemy's spirit count",
              'x': 20.0,
              'y': -2.5,
              'deps': ['malum_spirit_crucible'],
              'item': 'malum:tyrving',
              'icon': 'malum:tyrving',
              'shape': 'diamond',
              'xp': 210,
              'reward': 'malum:wicked_spirit*12 malum:infernal_spirit*8',
              'desc': ['Infuse a Soul-Stained Steel Sword with a Necrotic Core keystone and Malum spirits '
                       '(press R in EMI for the exact recipe) to forge Tyrving—a legendary blade that '
                       "deals bonus magic damage based on the target's inherent spirit strength.",
                       'Tyrving bypasses heavy physical armor on high-spirit bosses and magical creatures, '
                       'making it a lethal sidearm against dark-magic champions and nether foes.'],
              'legacy': 'guide_malum_evilcraft:malum_tyrving'},
             {'id': 'malum_weight_of_worlds',
              'title': 'Weight of Worlds',
              'subtitle': 'Sometimes strikes with critical force; kills guarantee the next critical strike',
              'x': 22.5,
              'y': -2.5,
              'deps': ['malum_tyrving'],
              'item': 'malum:weight_of_worlds',
              'icon': 'malum:weight_of_worlds',
              'shape': 'diamond',
              'xp': 250,
              'reward': 'malum:earthen_spirit*12 malum:soul_stained_steel_ingot*4',
              'desc': ['Forge Weight of Worlds at the Spirit Altar from a Soul-Stained Steel Axe with two '
                       'Malignant Pewter Ingots and Earthen, Wicked, and Eldritch spirits. This colossal battleaxe swings slowly, sometimes strikes with critical force, and a kill with it guarantees a critical strike on your next swing. '
                       '',
                       'Pair Weight of Worlds with Soulward rings and attack-speed runes to cleave through '
                       'clustered dungeon packs and stagger elite bosses.'],
              'legacy': 'guide_malum_evilcraft:malum_weight_of_worlds'},
             {'id': 'malum_mnemonic_staff',
              'title': 'Mnemonic Hex Staff',
              'subtitle': 'Channel void-bolted magic projectiles from afar',
              'x': 25.0,
              'y': -2.5,
              'deps': ['malum_mnemonic_lead'],
              'item': 'malum:mnemonic_hex_staff',
              'icon': 'malum:mnemonic_hex_staff',
              'shape': 'diamond',
              'xp': 300,
              'reward': 'malum:mnemonic_fragment*4 malum:void_salts*4',
              'desc': ['Infuse a Totemic Staff on the Spirit Altar with Mnemonic Fragments, Soul-Stained Steel Ingots, Soulwood planks, and Wicked, Aerial, Aqueous, and Eldritch spirits to '
                       'construct the Mnemonic Hex Staff. It launches balls of liquefied Wicked spirit, holds up to 2 charges, and recharges itself from your soul. '
                       '',
                       'Pair it with arcane-damage rings and Runes of Spell Mastery for a pure caster '
                       'loadout that never runs dry of ammunition.'],
              'legacy': 'guide_malum_evilcraft:malum_mnemonic_staff'},
             {'id': 'malum_malignant_armor',
              'title': 'Malignant Stronghold Armor',
              'subtitle': "Don the void-tempered bastion of Malum's endgame",
              'x': 27.5,
              'y': -2.5,
              'deps': ['malum_malignant_pewter'],
              'item': 'malum:malignant_stronghold_chestplate malum:malignant_stronghold_helmet',
              'icon': 'malum:malignant_stronghold_chestplate',
              'shape': 'octagon',
              'size': 1.2,
              'xp': 420,
              'reward': 'malum:malignant_stronghold_leggings malum:malignant_stronghold_boots',
              'desc': ['Upgrade your Soul-Stained Steel armor at the Spirit Altar with Malignant Pewter Plating and Soulwoven Silk to '
                       'forge Malignant Stronghold Armor.',
                       'With the full set equipped, incoming harm is halved. Malignant Conversion absorbs magic you take and builds a Malignant Aegis barrier that can nullify most inbound harm. This armor has no Soul Ward shield. '],
              'legacy': 'guide_malum_evilcraft:malum_malignant_armor'},
             {'id': 'malum_soulwood_totem',
              'title': 'Soulwood Totems & Corrupted Rites',
              'subtitle': 'Invert totemic rites to warp terrain, mobs, and crops',
              'x': 7.5,
              'y': -5.0,
              'deps': ['malum_runewood_totem'],
              'item': 'malum:soulwood_totem_base malum:rite_anchor',
              'icon': 'malum:soulwood_totem_base',
              'shape': 'square',
              'xp': 140,
              'reward': 'malum:soulwood_planks*16 malum:cursed_sap*4',
              'desc': ['Build a Soulwood Totem Base and stack Soulwood Logs to unlock Corrupted '
                       'Rites in inverted versions of standard Runewood totems. Soulwood rites produce '
                       'vastly different effects, and their locus transmutes blocks along transmutation '
                       'trees (stone becomes cobblestone, then gravel, then sand, and finally blight).',
                       "Socket Rite Anchors with spirit arcana to define a travel vector that directs and "
                       'augments any passing rite locus.'],
              'legacy': 'guide_malum_evilcraft:malum_soulwood_totem'},
             {'id': 'malum_spirit_necklaces',
              'title': 'Arcane Necklaces & Mystic Mirrors',
              'subtitle': 'Focus spirit energy into your other trinkets',
              'x': 12.5,
              'y': -5.0,
              'deps': ['malum_gilded_trinkets'],
              'item': 'malum:ornate_necklace malum:necklace_of_the_mystic_mirror',
              'icon': 'malum:necklace_of_the_mystic_mirror',
              'shape': 'square',
              'xp': 145,
              'reward': 'malum:necklace_of_blissful_harmony malum:astral_weave*4',
              'desc': ['Craft an Ornate Necklace from a Soul-Stained Steel Ingot and three string, then '
                       'infuse it into specialized spirit pendants like the Necklace of the Mystic Mirror '
                       'or Necklace of the Narrow Edge.',
                       'The Mystic Mirror focuses excess energy from arcana you pick up and redistributes '
                       'it to your other trinkets, increasing the effect of any that act on collecting '
                       'spirits.'],
              'legacy': 'guide_malum_evilcraft:malum_spirit_necklaces'},
             {'id': 'malum_soul_steel_armor',
              'title': 'Soul-Stained Steel Armor',
              'subtitle': 'Generate recharging Soulward shields around your body',
              'x': 15.0,
              'y': -5.0,
              'deps': ['malum_soul_steel_scythe'],
              'item': 'malum:soul_stained_steel_chestplate malum:soul_stained_steel_helmet',
              'icon': 'malum:soul_stained_steel_chestplate',
              'shape': 'square',
              'xp': 165,
              'reward': 'malum:soul_stained_steel_leggings malum:soul_stained_steel_boots',
              'desc': ['Infuse an iron armor piece at the Spirit Altar with Soul-Stained Steel Plating, Refined Soulstone, and Twisted Rock to make Soul-Stained Steel Armor. '
                       'Wearing the set grants a recharging Soulward shield bar above your health that '
                       'absorbs heavy blows before your hearts take damage.',
                       'This set also serves as the direct upgrade base for endgame Malignant Stronghold '
                       'Armor once you conquer The Otherside.'],
              'legacy': 'guide_malum_evilcraft:malum_soul_steel_armor'},
             {'id': 'malum_soulward_resonance',
              'title': 'Soulward & Resonance Mastery',
              'subtitle': 'Tune arcane prowess rings and resonance tools',
              'x': 17.5,
              'y': -5.0,
              'deps': ['malum_runic_inscriptions'],
              'item': 'malum:ring_of_arcane_prowess malum:resonance_tuner',
              'icon': 'malum:ring_of_arcane_prowess',
              'shape': 'diamond',
              'xp': 185,
              'reward': 'malum:ring_of_echoing_arcana malum:astral_weave*6',
              'desc': ['Infuse a Ring of Arcane Prowess to supercharge your magic damage and scythe '
                       "energy, and craft a Resonance Tuner to dampen Crucible instability (the process "
                       'takes longer, but instability drops sharply).',
                       'Combining Arcane Prowess with Echoing Arcana and Soulward gear turns Malum into a '
                       "cohesive spell-blade kit that pairs naturally with Iron's Spells or Ars Nouveau."],
              'legacy': 'guide_malum_evilcraft:malum_soulward_resonance'},
             {'id': 'malum_magebane_belt',
              'title': 'Belt of the Magebane',
              'subtitle': 'Build massive Soulward capacity against spellcasters',
              'x': 20.0,
              'y': -5.0,
              'deps': ['malum_soulward_resonance'],
              'item': 'malum:belt_of_the_magebane',
              'icon': 'malum:belt_of_the_magebane',
              'shape': 'diamond',
              'xp': 220,
              'reward': 'malum:belt_of_the_prospector malum:refined_brilliance*8',
              'desc': ['Infuse a Gilded Belt with Soul-Stained Steel, Twisted Rock, and Wicked Spirits to '
                       'create the Belt of the Magebane. It greatly speeds Soul Ward recovery, slightly '
                       'raises Soul Ward capacity, and converts magical damage taken into immediate Soul '
                       'Ward recovery.',
                       'Swap between the Belt of the Magebane for boss fights and the Belt of the '
                       'Prospector when mining underground for bonus ore fortune.'],
              'legacy': 'guide_malum_evilcraft:malum_magebane_belt'}]},
 {'slug': 'evilcraft',
  'group': 'dark',
  'title': 'EvilCraft • Dark Gems, Blood & Vengeance',
  'icon': 'evilcraft:blood_infuser',
  'quests': [{'id': 'evil_origins',
              'title': 'Origins of Darkness',
              'subtitle': "Open EvilCraft's grimoire of blood alchemy and vengeance",
              'x': 0.0,
              'y': 0.0,
              'deps': [],
              'item': 'evilcraft:origins_of_darkness',
              'icon': 'evilcraft:origins_of_darkness',
              'shape': 'gear',
              'size': 1.2,
              'xp': 25,
              'reward': 'evilcraft:dark_gem*4 evilcraft:condensed_blood*4',
              'desc': ['Obtain Origins of Darkness by feeding a Darkened Apple (an apple plus a Dark Gem) to a mob and quickly throwing a book at the anomaly it leaves behind. '
                       'Every EvilCraft machine, promise tier, '
                       'multiblock, and broom part is documented inside.',
                       'Follow this lower branch to build a self-sustaining Blood economy that repairs '
                       'gear, strips enchantments, controls weather, and feeds cross-mod dark-magic '
                       'shortcuts.'],
              'legacy': 'guide_malum_evilcraft:evil_origins'},
             {'id': 'evil_dark_gem',
              'title': 'Dark Gems & Crushed Dark Gems',
              'subtitle': 'Mine Dark Ore with Fortune to shatter crystals into dust',
              'x': 2.5,
              'y': 0.0,
              'deps': ['evil_origins'],
              'item': 'evilcraft:dark_gem*4 evilcraft:dark_gem_crushed*2',
              'icon': 'evilcraft:dark_gem',
              'shape': 'square',
              'xp': 40,
              'reward': 'evilcraft:dark_gem_crushed*2 evilcraft:dark_spike*8',
              'desc': ['Mine Dark Ore and Deepslate Dark Ore deep underground for Dark Gems. To obtain '
                       'Crushed Dark Gem directly from ore, you MUST mine Dark Ore using a pickaxe '
                       'enchanted with Fortune and without Silk Touch—plain or Silk Touch picks drop zero '
                       'crushed dust.',
                       'Keep a reserve of Crushed Dark Gems for Vengeance Rings, Boxes of Eternal Closure, '
                       "Broom components, and Vyx-Craft's Malum Wicked Spirit shortcut."],
              'legacy': 'guide_malum_evilcraft:evil_dark_gem'},
             {'id': 'evil_blood_extractor',
              'title': 'Blood Extractor & Dark Tank',
              'subtitle': 'Harvest liquid blood in combat and buffer it cleanly',
              'x': 5.0,
              'y': 0.0,
              'deps': ['evil_dark_gem'],
              'item': 'evilcraft:blood_extractor evilcraft:dark_tank',
              'icon': 'evilcraft:blood_extractor',
              'shape': 'square',
              'xp': 55,
              'reward': 'evilcraft:spiked_plate*4 evilcraft:dark_tank',
              'desc': ['Craft Dark Spikes from Dark Gems and iron ingots, then assemble a Blood Extractor '
                       'with three Dark Spikes, a glass block, and a Dark Gem. Carry it in your inventory '
                       'while slaying mobs to siphon liquid blood automatically.',
                       'Build a Dark Tank from two Dark Gems, two iron ingots, and one glass block to store '
                       'about sixteen buckets of blood. Shift-right-click a Dark Tank to toggle '
                       'auto-supply into held blood items or adjacent machines, and place Spiked Plates on '
                       'a mob kill floor for passive blood farming.'],
              'legacy': 'guide_malum_evilcraft:evil_blood_extractor'},
             {'id': 'evil_dark_power_gem',
              'title': 'Dark Power Gem (Realm-Gated)',
              'subtitle': 'Combine Twilight Fiery Ingots and Graveyard Corruption',
              'x': 7.5,
              'y': 0.0,
              'deps': ['evil_blood_extractor'],
              'item': 'evilcraft:dark_power_gem',
              'icon': 'evilcraft:dark_power_gem',
              'shape': 'hexagon',
              'xp': 115,
              'reward': 'evilcraft:hardened_blood_shard*16 evilcraft:dark_gem*4',
              'desc': ['Vyx-Craft replaces the vanilla Blood Infuser recipe for Dark Power Gems with a '
                       'realm-gated crafting table recipe. Combine four Twilight Forest Fiery Ingots, two '
                       'Graveyard Corruption, two Tier 1 Dark Magic items (#vyx:dark_t1), and one Dark Gem '
                       'in the center.',
                       'Dark Power Gems serve as a Tier 2 Dark Magic reagent (#vyx:dark_t2) and power '
                       "every Blood Infusion Core in your EvilCraft factory, plus Vyx-Craft's Dark Magic "
                       'Eternal Stella synergy later.'],
              'legacy': 'guide_malum_evilcraft:evil_dark_power_gem'},
             {'id': 'evil_blood_infusion_core',
              'title': 'Hardened Blood & Infusion Core',
              'subtitle': 'Dry liquid blood into shards to bind your machine core',
              'x': 10.0,
              'y': 0.0,
              'deps': ['evil_dark_power_gem'],
              'item': 'evilcraft:blood_infusion_core',
              'icon': 'evilcraft:blood_infusion_core',
              'shape': 'square',
              'xp': 120,
              'reward': 'evilcraft:blood_infusion_core evilcraft:condensed_blood*8',
              'desc': ['Pour a bucket of Blood onto the ground and wait for it to dry into a solid '
                       'Hardened Blood block (break it with a flint-and-steel or smelt it into nine '
                       'Hardened Blood Shards).',
                       'Surround a Dark Power Gem with eight Hardened Blood Shards to craft a Blood '
                       'Infusion Core. You will need one core for your Blood Infuser and a second core for '
                       'your Blood Chest below.'],
              'legacy': 'guide_malum_evilcraft:evil_blood_infusion_core'},
             {'id': 'evil_blood_infuser',
              'title': 'The Blood Infuser',
              'subtitle': 'Saturate mundane items with pressurized blood magic',
              'x': 12.5,
              'y': 0.0,
              'deps': ['evil_blood_infusion_core'],
              'item': 'evilcraft:blood_infuser',
              'icon': 'evilcraft:blood_infuser',
              'shape': 'hexagon',
              'size': 1.2,
              'xp': 140,
              'reward': 'evilcraft:bowl_of_promises_empty evilcraft:promise_speed_0*2',
              'desc': ['Surround a Blood Infusion Core with eight cobblestone to assemble a Blood Infuser. '
                       'Pipe blood into it from a Dark Tank or Spiked Plate farm, or place a filled Blood '
                       'Extractor in its fluid slot.',
                       'Start by infusing coal into Blood-Waxed Coal and iron or undead planks into '
                       'reinforced components. To unlock Tier 1 through Tier 3 infusion recipes, install '
                       'Promises of Tenacity in its upgrade slots.'],
              'legacy': 'guide_malum_evilcraft:evil_blood_infuser'},
             {'id': 'evil_promises_tier',
              'title': 'Promises of Tenacity (T1 → T3)',
              'subtitle': 'Upgrade your Blood Infuser through all three recipe tiers',
              'x': 15.0,
              'y': 0.0,
              'deps': ['evil_blood_infuser'],
              'item': 'evilcraft:promise_tier_1 evilcraft:promise_tier_2 evilcraft:promise_tier_3',
              'icon': 'evilcraft:promise_tier_3',
              'shape': 'diamond',
              'xp': 195,
              'reward': 'evilcraft:promise_efficiency_0*2 evilcraft:promise_speed_0*2',
              'desc': ['Craft an Empty Bowl of Promises, infuse it with Blood and Dark Gems into Tiered '
                       'Bowls of Promises, and press them with Iron, Gold, and Diamond Promise Acceptors '
                       'to forge Promises of Tenacity I, II, and III.',
                       'Installing a Promise of Tenacity unlocks higher-tier recipes inside the Blood '
                       'Infuser (such as Dark Blood Bricks and Ender Tears) while expanding its internal '
                       'blood buffer. Pair them with Speed and Efficiency Promises to cut blood cost and '
                       'craft time.'],
              'legacy': 'guide_malum_evilcraft:evil_promises_tier'},
             {'id': 'evil_vengeance_ring',
              'title': 'Vengeance Ring & Focus',
              'subtitle': 'Reveal unseen Vengeance Spirits and freeze them in place',
              'x': 17.5,
              'y': 0.0,
              'deps': ['evil_promises_tier'],
              'item': 'evilcraft:vengeance_ring evilcraft:vengeance_focus',
              'icon': 'evilcraft:vengeance_ring',
              'shape': 'square',
              'xp': 215,
              'reward': 'evilcraft:vengeance_essence*8 evilcraft:piercing_vengeance_focus',
              'desc': ['Craft a Vengeance Ring from four iron ingots and four Crushed Dark Gems, then toggle it '
                       'active when slaying mobs to summon invisible Vengeance Spirits into view. Warning: '
                       'active spirits will aggro onto you!',
                       'Hold right-click with a Vengeance Focus aimed at a Vengeance Spirit to freeze it '
                       'solid and harvest Vengeance Essence—a Tier 3 Dark Magic reagent (#vyx:dark_t3) '
                       'used in Blood Infuser recipes such as Garmonbozia and endgame recipes.'],
              'legacy': 'guide_malum_evilcraft:evil_vengeance_ring'},
             {'id': 'evil_box_closure',
              'title': 'Box of Eternal Closure',
              'subtitle': 'Seal frozen Vengeance Spirits inside a portable prison',
              'x': 20.0,
              'y': 0.0,
              'deps': ['evil_vengeance_ring'],
              'item': 'evilcraft:box_of_eternal_closure',
              'icon': 'evilcraft:box_of_eternal_closure',
              'shape': 'square',
              'xp': 235,
              'reward': 'evilcraft:box_of_eternal_closure evilcraft:ender_tear*4',
              'desc': ['Craft a Box of Eternal Closure using six Crushed Dark Gems, an Ender Chest, and two '
                       'Weakness potions. Place the open box on the ground near a Vengeance Spirit you have '
                       'frozen with your Vengeance Focus.',
                       'The box pulls the spirit inside and snaps shut, capturing the exact mob type whose '
                       'soul spawned it. Pick up the sealed box and label it for your Spirit Furnace.'],
              'legacy': 'guide_malum_evilcraft:evil_box_closure'},
             {'id': 'evil_spirit_furnace',
              'title': 'Spirit Furnace & Dark Blood Bricks',
              'subtitle': 'Cook captured spirits into infinite mob drops using blood',
              'x': 22.5,
              'y': 0.0,
              'deps': ['evil_box_closure'],
              'item': 'evilcraft:spirit_furnace evilcraft:dark_blood_brick*8',
              'icon': 'evilcraft:spirit_furnace',
              'shape': 'hexagon',
              'xp': 280,
              'reward': 'evilcraft:dark_blood_brick*8 evilcraft:spirit_reanimator',
              'desc': ['Craft Dark Bricks from Stone Bricks and a Dark Block, then infuse them with Blood in a Tier 2 Blood Infuser to produce Dark Blood '
                       'Bricks, then build a hollow cube (minimum 3x3x3, larger for tall mobs like '
                       'Endermen or Withers) with one Spirit Furnace block embedded in a wall.',
                       'Pipe blood into the Spirit Furnace and insert a filled Box of Eternal Closure. The '
                       "furnace consumes blood to continuously generate that mob's loot table—or place the "
                       'box in a Spirit Reanimator to mint Spawn Eggs!'],
              'legacy': 'guide_malum_evilcraft:evil_spirit_furnace'},
             {'id': 'evil_mace_destruction',
              'title': 'Mace of Destruction',
              'subtitle': 'Unleash devastating blood-fueled kinetic blasts',
              'x': 25.0,
              'y': 0.0,
              'deps': ['evil_spirit_furnace'],
              'item': 'evilcraft:mace_of_destruction',
              'icon': 'evilcraft:mace_of_destruction',
              'shape': 'octagon',
              'size': 1.2,
              'xp': 360,
              'reward': 'evilcraft:mace_of_distortion evilcraft:dark_power_gem*2',
              'desc': ['Craft the Mace of Destruction in a crafting grid from two Garmonbozia, one Empowered Inverted Potentia, and two Dark Sticks. Garmonbozia is made in a Tier 3 Blood Infuser from materialized Vengeance Essence and a huge amount of blood.',
                       'Charge it with liquid blood from a Dark Tank and hold right-click to unleash '
                       'massive shockwave explosions that obliterate enemy squads and bosses alike. Toggle '
                       'power levels with Shift-right-click so you do not accidentally crater your own '
                       'base!'],
              'legacy': 'guide_malum_evilcraft:evil_mace_destruction'},
             {'id': 'evil_blood_chest',
              'title': 'Blood Chest & Gear Repair',
              'subtitle': 'Mend any enchanted weapon or armor with liquid blood',
              'x': 10.0,
              'y': 2.5,
              'deps': ['evil_blood_infusion_core'],
              'item': 'evilcraft:blood_chest',
              'icon': 'evilcraft:blood_chest',
              'shape': 'circle',
              'xp': 130,
              'reward': 'evilcraft:reinforced_undead_planks*8 evilcraft:dark_tank',
              'desc': ['Surround a Blood Infusion Core with eight wooden planks to craft a Blood Chest. '
                       'Pipe liquid blood inside and drop any damaged tool, weapon, or armor piece into '
                       'the slot to repair it cleanly without spending XP or anvil levels.',
                       'Watch for occasional curse procs on plain Blood Chests—once you upgrade to a '
                       'Colossal Blood Chest made from Reinforced Undead Planks, repairs run faster and '
                       'cleanly handle whole sets of gear.'],
              'legacy': 'guide_malum_evilcraft:evil_blood_chest'},
             {'id': 'evil_purifier_blook',
              'title': 'Purifier & Blooks',
              'subtitle': 'Extract enchantments off dungeon loot and cleanse curses',
              'x': 12.5,
              'y': 2.5,
              'deps': ['evil_blood_infuser'],
              'item': 'evilcraft:purifier evilcraft:blook*2',
              'icon': 'evilcraft:purifier',
              'shape': 'circle',
              'xp': 145,
              'reward': 'evilcraft:blook*2 minecraft:book*8',
              'desc': ['Build a Purifier and fill its basin with three buckets of blood, then infuse '
                       'ordinary books in your Blood Infuser into Blooks. Right-click an enchanted piece '
                       'of loot into the Purifier along with a Blook.',
                       'The Purifier strips one enchantment cleanly onto the Blook—turning it into an '
                       'enchanted book—and can also strip negative curses off prized gear without '
                       'destroying the item.'],
              'legacy': 'guide_malum_evilcraft:evil_purifier_blook'},
             {'id': 'evil_env_accumulator',
              'title': 'Environmental Accumulator',
              'subtitle': 'Harness atmospheric magic to infuse rare catalysts',
              'x': 15.0,
              'y': 2.5,
              'deps': ['evil_promises_tier'],
              'item': 'evilcraft:sanguinary_environmental_accumulator',
              'icon': 'evilcraft:sanguinary_environmental_accumulator',
              'shape': 'hexagon',
              'xp': 200,
              'reward': 'evilcraft:environmental_accumulation_core evilcraft:inverted_potentia*2',
              'desc': ['Explore the Overworld to find naturally generated Dark Temple Environmental '
                       'Accumulators—toss items like Potentia Spheres or Biome Extracts into their beam to '
                       'transform them using the current weather.',
                       'Once you have an Environmental Accumulation Core, craft the Sanguinary '
                       'Environmental Accumulator from it with a Thaumium Ingot, a Blood Infusion Core, '
                       'Garmonbozia, and Cobblestone to run every weather-infusion recipe right inside your base using Blood instead of waiting for storms. The Sanguinary Accumulator needs eight blood tanks spread around it to run.'],
              'legacy': 'guide_malum_evilcraft:evil_env_accumulator'},
             {'id': 'evil_weather_containers',
              'title': 'Weather Containers & Entangled Chalice',
              'subtitle': 'Bottle storms and teleport blood across dimensions',
              'x': 17.5,
              'y': 2.5,
              'deps': ['evil_env_accumulator'],
              'item': 'evilcraft:weather_container evilcraft:entangled_chalice',
              'icon': 'evilcraft:weather_container',
              'shape': 'circle',
              'xp': 225,
              'reward': 'evilcraft:entangled_chalice evilcraft:lightning_grenade*8',
              'desc': ['Use an Environmental Accumulator with a Weather Container to capture Clear Skies, '
                       'Rain, or Thunderstorms inside throwable bottles—handy for charging creepers, '
                       'triggering rain-dependent rituals, or clearing storms on command.',
                       'Craft a pair of Entangled Chalices to link a shared wireless blood pool across '
                       'your base and even across dimensions, keeping portable gear and distant Spirit '
                       'Furnaces permanently topped off.'],
              'legacy': 'guide_malum_evilcraft:evil_weather_containers'},
             {'id': 'evil_broom',
              'title': 'The EvilCraft Broom',
              'subtitle': 'Assemble custom broom parts for fast magical flight',
              'x': 20.0,
              'y': 2.5,
              'deps': ['evil_weather_containers'],
              'item': 'evilcraft:broom',
              'icon': 'evilcraft:broom',
              'shape': 'diamond',
              'xp': 260,
              'reward': 'evilcraft:broom_part*2 evilcraft:blood_orb_filled',
              'desc': ['Craft a Broom Cap, Broom Rod, and Broom Brush from materials like Undead Wood, '
                       'Blaze Rods, Crushed Dark Gems, or Ender Pearls, then combine all three parts in a '
                       'crafting grid to assemble a customized EvilCraft Broom.',
                       'Each part tunes speed, acceleration, maneuverability, levitation height, and blood '
                       'efficiency. Carry a filled Dark Tank or Entangled Chalice set to auto-supply so '
                       'your broom stays fueled on long realm expeditions.'],
              'legacy': 'guide_malum_evilcraft:evil_broom'},
             {'id': 'evil_exalted_crafter',
              'title': 'Exalted Crafter',
              'subtitle': 'Portable crafting table linked to your Ender Chest',
              'x': 2.5,
              'y': -2.5,
              'deps': ['evil_dark_gem'],
              'item': 'evilcraft:exalted_crafter',
              'icon': 'evilcraft:exalted_crafter',
              'reward': 'evilcraft:dark_gem_crushed*4 minecraft:gold_ingot*4',
              'xp': 45,
              'shape': 'circle',
              'desc': ['Craft the Exalted Crafter from Gold Ingots, Crushed Dark Gems, Iron, an Ender '
                       'Chest, and a Crafting Table. Opening it gives you a portable 3x3 crafting grid '
                       'right beside your Ender Chest inventory.',
                       'Keep spare Dark Gems, Blood buckets, and ritual supplies in your Ender Chest so '
                       'you can craft on the move while exploring caves or hunting Vengeance Spirits.']},
             {'id': 'evil_vein_sword',
              'title': 'Vein Sword',
              'subtitle': 'Looting II blade that feeds blood collection',
              'x': 7.5,
              'y': -2.5,
              'deps': ['evil_dark_power_gem'],
              'item': 'evilcraft:vein_sword',
              'icon': 'evilcraft:vein_sword',
              'reward': 'evilcraft:condensed_blood*6 evilcraft:dark_gem*2',
              'xp': 60,
              'shape': 'square',
              'desc': ['Forge the Vein Sword using Dark Power Gems, Dark Sticks, and Dark Spikes. It comes '
                       'pre-enchanted with Looting II and boosts Blood Extractor yields when you slay '
                       'mobs.',
                       'In Vyx-Craft combat, the Vein Sword applies the Blood school for Elemental '
                       'Resonance, pairing cleanly with Malum scythes to trigger Exsanguinate lifesteal '
                       'bursts.']},
             {'id': 'evil_mace_distortion',
              'title': 'Mace of Distortion',
              'subtitle': 'Chargeable shockwave mace powered by Blood',
              'x': 10.0,
              'y': -2.5,
              'deps': ['evil_vein_sword'],
              'item': 'evilcraft:mace_of_distortion',
              'icon': 'evilcraft:mace_of_distortion',
              'reward': 'evilcraft:condensed_blood*8 minecraft:experience_bottle*4',
              'xp': 75,
              'shape': 'square',
              'desc': ['Craft the Mace of Distortion with Dark Power Gems, Empowered Inverted Potentia, '
                       'and Dark Sticks. Hold right-click to charge a blood-fueled shockwave that blasts '
                       'back every mob around you.',
                       'Fill the mace in a Blood Infuser or keep a Blood container on hand so it stays '
                       'charged during dense Dungeon or Blood Moon waves.']},
             {'id': 'evil_necromancer_staff',
              'title': 'Necromancer Staff',
              'subtitle': 'Spend Blood to summon attacking zombies',
              'x': 12.5,
              'y': -2.5,
              'deps': ['evil_mace_distortion'],
              'item': 'evilcraft:necromancer_staff',
              'icon': 'evilcraft:necromancer_staff',
              'reward': 'evilcraft:dark_power_gem*2 evilcraft:condensed_blood*8',
              'xp': 85,
              'shape': 'diamond',
              'desc': ['Combine Dark Power Gems, Dark Spikes, Empowered Inverted Potentia, a skull, and a '
                       'Dark Stick to build the Necromancer Staff. Right-click at a target to spend Blood '
                       'and raise zombies that immediately attack it.',
                       'Use summoned zombies to hold aggro on heavy mini-bosses while you line up spells '
                       'or Blood Infuser refills from a safe distance.']},
             {'id': 'evil_sanguinary_pedestal',
              'title': 'Powered Sanguinary Pedestal',
              'subtitle': 'Drain blood stains automatically into nearby tanks',
              'x': 10.0,
              'y': -5.0,
              'deps': ['evil_blood_infusion_core'],
              'item': 'evilcraft:sanguinary_pedestal_1',
              'icon': 'evilcraft:sanguinary_pedestal_1',
              'reward': 'evilcraft:dark_tank minecraft:redstone*16',
              'xp': 70,
              'shape': 'square',
              'desc': ['Upgrade a Sanguinary Pedestal with Dark Power Gems and a Block of Dark Power Gem '
                       'to make the Powered Sanguinary Pedestal. Place it beside your mob grinder to '
                       'siphon Blood Stains from the floor automatically.',
                       'Pipe the collected Blood straight into a Dark Tank, Blood Infuser, or Neo Vitae '
                       'altar bridge (EvilCraft Blood unifies with Neo Vitae Essentia Vitae in '
                       'Vyx-Craft).']},
             {'id': 'evil_invigorating_pendant',
              'title': 'Invigorating Pendant',
              'subtitle': 'Blood-powered trinket that clears negative effects',
              'x': 12.5,
              'y': -5.0,
              'deps': ['evil_sanguinary_pedestal'],
              'item': 'evilcraft:invigorating_pendant',
              'icon': 'evilcraft:invigorating_pendant',
              'reward': 'evilcraft:condensed_blood*8 minecraft:golden_carrot*4',
              'xp': 75,
              'shape': 'circle',
              'desc': ['Craft the Invigorating Pendant from Golden String, Crushed Dark Gems, and a Blood '
                       'Infusion Core. Fill it with Blood and keep it active in your inventory to '
                       'automatically cleanse poison, wither, and other debuffs.',
                       'Pair it with an Entangled Chalice or Blood container so your pendant stays topped '
                       'up during Undergarden, Otherside, and boss fights.']},
             {'id': 'evil_effortless_ring',
              'title': 'Effortless Ring',
              'subtitle': 'High-speed movement and step assist ring',
              'x': 15.0,
              'y': -2.5,
              'deps': ['evil_promises_tier'],
              'item': 'evilcraft:effortless_ring',
              'icon': 'evilcraft:effortless_ring',
              'reward': 'evilcraft:promise_speed_0 minecraft:gold_ingot*6',
              'xp': 80,
              'shape': 'circle',
              'desc': ['Combine a Promise of Velocity, a Promise of Productivity, Gold, and Iron into the '
                       'Effortless Ring. Wearing or carrying it grants faster sprint speed, higher jump '
                       'reach, and smooth step-assist.',
                       'It needs no Blood upkeep once crafted, making it an easy permanent mobility '
                       'upgrade alongside your other Accessories and Relics.']},
             {'id': 'evil_colossal_blood_chest',
              'title': 'Colossal Blood Chest',
              'subtitle': 'Multiblock blood repair vault for entire loadouts',
              'x': 10.0,
              'y': 5.0,
              'deps': ['evil_blood_chest'],
              'item': 'evilcraft:colossal_blood_chest',
              'icon': 'evilcraft:colossal_blood_chest',
              'reward': 'evilcraft:reinforced_undead_planks*16 evilcraft:condensed_blood*8',
              'xp': 90,
              'shape': 'hexagon',
              'desc': ['Craft the Colossal Blood Chest core from Reinforced Undead Planks and a Blood '
                       'Infusion Core, then build its 3x3x3 hollow Reinforced Undead Plank multiblock.',
                       'It repairs multiple damaged tools and armor pieces at once. Its base blood usage is higher than a standard Blood Chest, but it becomes more efficient the more items are being repaired simultaneously, and it accepts Promise '
                       'upgrades.']},
             {'id': 'evil_spirit_reanimator',
              'title': 'Spirit Reanimator',
              'subtitle': 'Turn captured Vengeance Spirits into spawn eggs',
              'x': 22.5,
              'y': 2.5,
              'deps': ['evil_spirit_furnace'],
              'item': 'evilcraft:spirit_reanimator',
              'icon': 'evilcraft:spirit_reanimator',
              'reward': 'evilcraft:box_of_eternal_closure evilcraft:condensed_blood*8',
              'xp': 110,
              'shape': 'hexagon',
              'desc': ['Build the Spirit Reanimator from Cobblestone, Iron, an Iron Block, and a Blood '
                       'Infusion Core. Insert a filled Box of Eternal Closure and supply Blood plus a '
                       'plain egg to imprint a matching spawn egg.',
                       'Use it to relocate rare mobs to your farm or feed Hostile Neural Networks and Ars '
                       'Nouveau Drygmy enclosures without hauling mobs across dimensions.']}]},
 {'slug': 'occultism',
  'title': 'Occultism • Chalks, Demons & Dimensional Storage',
  'group': 'dark',
  'icon': 'occultism:dimensional_mineshaft',
  'quests': [{'id': 'occ_dictionary',
              'title': 'Dictionary of Spirits',
              'subtitle': "Bind Occultism's pentacle codex and spirit manual",
              'x': 0.0,
              'y': 0.0,
              'deps': [],
              'item': 'occultism:dictionary_of_spirits',
              'icon': 'occultism:dictionary_of_spirits',
              'shape': 'gear',
              'size': 1.3,
              'xp': 25,
              'reward': 'occultism:datura_seeds*8 minecraft:flint_and_steel',
              'desc': ["Break tall grass until you harvest Demon's Dream Seeds, then craft one with any "
                       'book to create the Dictionary of Spirits. Open it to preview 3D ghost-block '
                       'overlays of every summoning and crafting pentacle directly in the world.',
                       "Plant your spare Demon's Dream Seeds on farmland immediately so you always have "
                       'fruit for Third Eye vision and Spiritfire transmutations.']},
             {'id': 'occ_demons_dream',
              'title': "Demon's Dream & Spiritfire",
              'subtitle': 'Ignite purple Spiritfire and awaken Third Eye vision',
              'x': 2.5,
              'y': 0.0,
              'deps': ['occ_dictionary'],
              'item': 'occultism:datura*4 occultism:datura_seeds*4',
              'icon': 'occultism:datura',
              'shape': 'circle',
              'xp': 35,
              'reward': 'minecraft:andesite*32 minecraft:oak_sapling*4',
              'desc': ["Drop a Demon's Dream Fruit onto a non-flammable block (like Netherrack so it burns "
                       'forever) and light it with Flint and Steel to ignite purple Spiritfire. Spiritfire '
                       'converts mundane items tossed inside into occult reagents without burning them.',
                       "Eat a Demon's Dream Fruit whenever you need temporary Third Eye vision to see "
                       'hidden Otherstone veins and Otherworld Trees disguised as ordinary stone and '
                       'oak.']},
             {'id': 'occ_otherstone_ashes',
              'title': 'Otherstone & Otherworld Ashes',
              'subtitle': 'Transmute andesite and Otherworld logs in Spiritfire',
              'x': 5.0,
              'y': 0.0,
              'deps': ['occ_demons_dream'],
              'item': 'occultism:otherstone*16 occultism:otherworld_ashes*8',
              'icon': 'occultism:otherstone',
              'shape': 'square',
              'xp': 50,
              'reward': 'occultism:burnt_otherstone*12 occultism:otherworld_ashes*8',
              'desc': ['Toss stacks of Andesite into purple Spiritfire to transmute them into Otherstone '
                       'without digging for natural veins. Next, toss an Oak Sapling into Spiritfire to '
                       'obtain an Unstable Otherworld Sapling.',
                       "Grow the Otherworld tree, eat a Demon's Dream Fruit so you can harvest real "
                       'Otherworld Logs instead of oak, and throw those Otherworld Logs into Spiritfire to '
                       'produce Otherworld Ashes. Smelt Otherstone twice (Otherstone → Polished → Burnt) '
                       'to prepare chalk.']},
             {'id': 'occ_bowls_white_chalk',
              'title': 'Golden Bowl & White Chalk',
              'subtitle': 'Draw your first Foliot summoning pentacle',
              'x': 7.5,
              'y': 0.0,
              'deps': ['occ_otherstone_ashes'],
              'item': 'occultism:golden_sacrificial_bowl occultism:chalk_white',
              'icon': 'occultism:golden_sacrificial_bowl',
              'shape': 'hexagon',
              'size': 1.2,
              'xp': 75,
              'reward': 'occultism:sacrificial_bowl*4 occultism:purified_ink*4',
              'desc': ['Arrange three Burnt Otherstone down the LEFT column and three Otherworld Ashes '
                       'down the RIGHT column to craft Impure White Chalk (Vyx-Craft removed the mirrored '
                       'chalk recipe, so keep Burnt Otherstone on the left!). Toss it into Spiritfire to '
                       'purify it into White Chalk.',
                       'Craft at least four Sacrificial Bowls from Otherstone, then surround one bowl with '
                       'eight gold ingots to form a Golden Sacrificial Bowl for the center of your '
                       'pentacles. Also toss a diamond into Spiritfire for Spirit Attuned Gems and black '
                       'dye for Purified Ink.']},
             {'id': 'occ_foliot_crusher',
              'title': 'Foliot Crusher (2x Ore Dust)',
              'subtitle': 'Bind your first demon to double raw ores into dusts',
              'x': 10.0,
              'y': 0.0,
              'deps': ['occ_bowls_white_chalk'],
              'item': 'occultism:book_of_binding_foliot occultism:silver_dust*4',
              'icon': 'occultism:book_of_binding_bound_foliot',
              'shape': 'square',
              'xp': 95,
              'reward': 'occultism:raw_silver*8 minecraft:raw_gold*8',
              'desc': ["Draw Aviar's Circle in White Chalk using the Dictionary of Spirits preview, place "
                       'the Golden Sacrificial Bowl in the center, and set four Sacrificial Bowls around '
                       'it loaded with iron, gold, copper, and silver ingots.',
                       'Bind a Book of Binding (Foliot) from an empty Book of Binding and four blue dye, '
                       'then right-click the center bowl to summon a Foliot Crusher. Toss raw ores at its feet to crush them into 2x dusts. '
                       'Note that Vyx-Craft keeps '
                       'Occultism as your primary silver refining route!']},
             {'id': 'occ_gold_chalk',
              'title': 'Golden Chalk & Djinni Pentacles',
              'subtitle': 'Unlock mid-tier Djinni summoning and dimensional crafting',
              'x': 12.5,
              'y': 0.0,
              'deps': ['occ_foliot_crusher'],
              'item': 'occultism:chalk_gold',
              'icon': 'occultism:chalk_gold',
              'shape': 'square',
              'xp': 120,
              'reward': 'oritech:gold_dust*6 minecraft:glowstone_dust*8',
              'desc': ['Have your Foliot Crusher grind gold ingots into Gold Dust, then combine Impure '
                       'White Chalk with two Gold Dust and Glowstone Dust to craft Impure Yellow Chalk. '
                       'Purify it in Spiritfire to receive Golden Chalk.',
                       'Golden Chalk unlocks Djinni-tier pentacles—opening the upper Dimensional Storage & '
                       'Mineshaft branch and the lower Infused Pickaxe & Iesnium branch.']},
             {'id': 'occ_djinni_crusher',
              'title': 'Djinni Crusher (3x Ore Dust)',
              'subtitle': 'Upgrade ore processing to triple yield',
              'x': 15.0,
              'y': 0.0,
              'deps': ['occ_gold_chalk'],
              'item': 'occultism:book_of_binding_djinni',
              'icon': 'occultism:book_of_binding_bound_djinni',
              'shape': 'square',
              'xp': 145,
              'reward': 'occultism:raw_silver*12 minecraft:obsidian*8',
              'desc': ['Draw the Djinni summoning pentacle using White and Golden Chalk alongside candles '
                       'and skulls as shown in your Dictionary of Spirits. Bind a Book of Binding (Djinni) '
                       'and offer the metal dusts required in EMI.',
                       'A Djinni Crusher works significantly faster than a Foliot and turns every single '
                       'raw ore into 3x ore dust—plus it can crush Obsidian and End Stone into the dusts '
                       'needed for Purple Chalk.']},
             {'id': 'occ_purple_chalk',
              'title': 'Purple Chalk & Crushed End Stone',
              'subtitle': 'Prepare high-tier pentacles for Afrit summoning',
              'x': 17.5,
              'y': 0.0,
              'deps': ['occ_djinni_crusher'],
              'item': 'occultism:chalk_purple',
              'icon': 'occultism:chalk_purple',
              'shape': 'square',
              'xp': 175,
              'reward': 'create:powdered_obsidian*6 occultism:crushed_end_stone*6',
              'desc': ['Toss Obsidian and End Stone at your Djinni Crusher to obtain Obsidian Dust and '
                       'Crushed End Stone. Combine them with Impure White Chalk in the crafting grid, then '
                       'purify the stick in Spiritfire to craft Purple Chalk.',
                       'Purple Chalk stabilizes volatile Afrit summoning circles and unlocks advanced '
                       'spirit possession and crafting rituals.']},
             {'id': 'occ_afrit_essence',
              'title': 'Afrit Essence',
              'subtitle': "Vanquish an unbound Afrit or tap Vyx-Craft's Malum bridge",
              'x': 20.0,
              'y': 0.0,
              'deps': ['occ_purple_chalk'],
              'item': 'occultism:afrit_essence',
              'icon': 'occultism:afrit_essence',
              'shape': 'hexagon',
              'size': 1.2,
              'xp': 225,
              'reward': 'occultism:afrit_essence minecraft:blaze_rod*6',
              'desc': ["Draw Kandar's Open Conjure (see the Dictionary preview for its chalks, candles, and skulls), load netherrack, iesnium ingots, a flint and steel, and gunpowder into sacrificial bowls, sacrifice a cow, and summon an Unbound Afrit. Defeat it in combat to "
                       'claim Afrit Essence.'
                       '',
                       'Vyx-Craft Synergy Shortcut: If you also progress Malum, you can craft 2x Afrit '
                       'Essence shapelessly from one Malum Infernal Spirit, one Hallowed Gold Ingot, one '
                       'Spirit Attuned Gem, and one Blaze Rod!',
                       'Afrit Essence is both the key to Red Chalk and a Tier 3 Dark Magic ingredient '
                       '(#vyx:dark_t3).']},
             {'id': 'occ_red_chalk_afrit',
              'title': 'Red Chalk & Afrit Crusher (4x Ore)',
              'subtitle': 'Bind an Afrit Crusher for quadruple ore multiplication',
              'x': 22.5,
              'y': 0.0,
              'deps': ['occ_afrit_essence'],
              'item': 'occultism:chalk_red occultism:book_of_binding_afrit',
              'icon': 'occultism:chalk_red',
              'shape': 'diamond',
              'xp': 265,
              'reward': 'occultism:raw_iesnium*6 occultism:spirit_attuned_crystal*2',
              'desc': ['Combine Impure White Chalk with Afrit Essence, a Torchflower, and an Infernal Spirit (from Malum) '
                       '(check EMI) and toss it into Spiritfire to forge crimson Red Chalk.',
                       'Use Red Chalk to draw high-order pentacles and bind an Afrit Crusher—turning every '
                       'raw ore (including rare Nether Iesnium and modded metals) into 4x dust at '
                       'blistering speed.']},
             {'id': 'occ_marid_essence',
              'title': 'Marid Essence (Otherside Gate)',
              'subtitle': "Craft Vyx-Craft's realm-gated supreme demon essence",
              'x': 25.0,
              'y': 0.0,
              'deps': ['occ_red_chalk_afrit'],
              'item': 'occultism:marid_essence',
              'icon': 'occultism:marid_essence',
              'shape': 'hexagon',
              'size': 1.2,
              'xp': 350,
              'reward': 'occultism:marid_essence occultism:iesnium_ingot*4',
              'desc': ['In Vyx-Craft, Marid Essence is gated behind The Otherside (Deeper & Darker). Craft '
                       '2x Marid Essence using four Soul Crystals, two Afrit Essence, two Tier 3 Dark '
                       'Magic items (#vyx:dark_t3), and one Warden Carapace.',
                       'Marid Essence serves as a Tier 4 Dark Magic catalyst (#vyx:dark_t4) and opens '
                       "Occultism's ultimate Marid summoning rituals."]},
             {'id': 'occ_marid_crusher',
              'title': 'Marid Crusher (6x Ore Mastery)',
              'subtitle': 'Achieve six-fold ore processing with a bound Marid',
              'x': 27.5,
              'y': 0.0,
              'deps': ['occ_marid_essence'],
              'item': 'occultism:book_of_binding_marid occultism:iesnium_sacrificial_bowl',
              'icon': 'occultism:book_of_binding_bound_marid',
              'shape': 'octagon',
              'size': 1.3,
              'xp': 450,
              'reward': 'occultism:iesnium_block occultism:spirit_attuned_crystal*4',
              'desc': ['Bind a Book of Binding (Marid) inside a full Red-Chalk Marid pentacle (see the Dictionary preview), and load diamond blocks, iesnium blocks, emerald blocks, netherite blocks, and a ghast tear into sacrificial bowls to '
                       'summon a Marid Crusher.',
                       'A Marid Crusher turns a single raw ore into 6x ore dust—the highest non-industrial '
                       'ore multiplier in Vyx-Craft. Pipe Dimensional Mineshaft outputs straight to your '
                       'Marid Crusher and into AE2 or Dimensional Storage for limitless ingots.']},
             {'id': 'occ_dimensional_matrix',
              'title': 'Dimensional Crystal Matrix',
              'subtitle': 'Bind a Djinni inside a crystal lattice to hold pocket space',
              'x': 12.5,
              'y': -2.5,
              'deps': ['occ_gold_chalk'],
              'item': 'occultism:dimensional_matrix',
              'icon': 'occultism:dimensional_matrix',
              'shape': 'square',
              'xp': 130,
              'reward': 'occultism:otherstone_pedestal minecraft:ender_pearl*4',
              'desc': ['Draw the Djinni crafting pentacle with White and Golden Chalk, load three Quartz '
                       'Blocks and an Ender Pearl onto surrounding Sacrificial Bowls, and activate the '
                       'center with a bound Djinni book to forge a Dimensional Matrix.',
                       'This floating crystal core houses your entire magical inventory—once mounted onto '
                       'a Storage Actuator Base, it stores hundreds of unique item stacks with search and '
                       'crafting built in.']},
             {'id': 'occ_storage_actuator',
              'title': 'Dimensional Storage Actuator',
              'subtitle': 'Assemble your magic-powered bulk storage terminal',
              'x': 15.0,
              'y': -2.5,
              'deps': ['occ_dimensional_matrix'],
              'item': 'occultism:storage_controller',
              'icon': 'occultism:storage_controller',
              'shape': 'hexagon',
              'size': 1.2,
              'xp': 155,
              'reward': 'occultism:storage_stabilizer_tier1 minecraft:hopper*2',
              'desc': ['Run the Foliot crafting ritual with an Otherstone Pedestal, two copper ingots, and '
                       'a gold ingot to create the Storage Actuator Base, then combine it with your Dimensional '
                       'Matrix in a crafting grid to form the Dimensional Storage Actuator.',
                       'Open the Actuator to search, sort, and craft directly from stored stacks—zero '
                       'power cables required! Point up to six Storage Stabilizers at the floating crystal '
                       'to multiply its capacity dramatically.']},
             {'id': 'occ_storage_remote',
              'title': 'Storage Accessor Remote',
              'subtitle': 'Reach your Dimensional Storage wirelessly from anywhere',
              'x': 17.5,
              'y': -2.5,
              'deps': ['occ_storage_actuator'],
              'item': 'occultism:storage_remote',
              'icon': 'occultism:storage_remote',
              'shape': 'circle',
              'xp': 165,
              'reward': 'occultism:spirit_attuned_gem*4 minecraft:ender_pearl*4',
              'desc': ['Craft an Inert Storage Accessor and bind a Djinni inside it at your crafting '
                       'pentacle, then Shift-right-click your Dimensional Storage Actuator to link the '
                       'handheld remote.',
                       "As long as the Actuator's chunk stays loaded, the Storage Accessor opens your "
                       'entire storage network and crafting grid wirelessly across vast distances and '
                       'dimensions!']},
             {'id': 'occ_stable_wormhole',
              'title': 'Stable Wormhole',
              'subtitle': 'Connect pipes, hoppers, and AE2 storage buses remotely',
              'x': 20.0,
              'y': -2.5,
              'deps': ['occ_storage_remote'],
              'item': 'occultism:stable_wormhole',
              'icon': 'occultism:stable_wormhole',
              'shape': 'circle',
              'xp': 180,
              'reward': 'occultism:dimensional_matrix minecraft:ender_eye*2',
              'desc': ['Infuse a Wormhole Frame with a Foliot ritual to create a Stable Wormhole, '
                       'Shift-right-click your Storage Actuator to link it, and place the Wormhole '
                       'anywhere in the world—even in another dimension.',
                       'Pipes, hoppers, Foliot transporters, or an AE2 ME Storage Bus attached to a Stable '
                       'Wormhole interact directly with your entire Dimensional Storage inventory.']},
             {'id': 'occ_dimensional_mineshaft',
              'title': 'Dimensional Mineshaft',
              'subtitle': 'Open a void portal for passive demon ore mining',
              'x': 22.5,
              'y': -2.5,
              'deps': ['occ_stable_wormhole'],
              'item': 'occultism:dimensional_mineshaft',
              'icon': 'occultism:dimensional_mineshaft',
              'shape': 'hexagon',
              'size': 1.2,
              'xp': 220,
              'reward': 'occultism:magic_lamp_empty*2 occultism:iesnium_ingot*2',
              'desc': ['Run the Djinni crafting ritual with a Thaumic Pact keystone, Otherstone, '
                       'Iesnium, and a Spirit Attuned Crystal (press R in EMI for the exact recipe) to '
                       'construct the Dimensional Mineshaft.',
                       'Place a hopper, Pipez item pipe, or Stable Wormhole directly beneath the '
                       'Mineshaft, then insert a bound Miner Lamp inside to harvest endless passive ores, '
                       'deepslate, and gems straight from the mining dimension.']},
             {'id': 'occ_miner_foliot',
              'title': 'Foliot Miner Lamp',
              'subtitle': 'Launch your first passive void mining operation',
              'x': 25.0,
              'y': -2.5,
              'deps': ['occ_dimensional_mineshaft'],
              'item': 'occultism:miner_foliot_unspecialized',
              'icon': 'occultism:miner_foliot_unspecialized',
              'shape': 'square',
              'xp': 230,
              'reward': 'occultism:magic_lamp_empty minecraft:experience_bottle*12',
              'desc': ['Craft an Empty Magic Lamp from a Spirit Attuned Gem and five silver ingots, then bind a Foliot Miner '
                       'inside via ritual with an Iesnium Pickaxe, iron, and gravel. '
                       'Slot the finished lamp into your Dimensional Mineshaft.',
                       'Enchant your Miner Lamp with Unbreaking, Mending, Efficiency, and Fortune—or '
                       'automate blood repair via an EvilCraft Blood Chest—so it mines indefinitely '
                       'without breaking!']},
             {'id': 'occ_miner_djinni',
              'title': 'Djinni Ore Miner Lamp',
              'subtitle': 'Focus void mining exclusively onto valuable ore blocks',
              'x': 27.5,
              'y': -2.5,
              'deps': ['occ_miner_foliot'],
              'item': 'occultism:miner_djinni_ores',
              'icon': 'occultism:miner_djinni_ores',
              'shape': 'square',
              'xp': 265,
              'reward': 'occultism:spirit_attuned_crystal*2 minecraft:diamond*4',
              'desc': ['Upgrade your Foliot Miner Lamp into a Djinni Ore Miner Lamp at a Djinni crafting pentacle. '
                       'Unlike the unspecialized Foliot lamp, the Djinni filters out filler stone and '
                       'returns pure Overworld and Nether ores.',
                       'Route its output straight into your Crusher spirit or an Oritech/Create '
                       'ore-processing line to multiply every rare vein it discovers.']},
             {'id': 'occ_miner_afrit',
              'title': 'Afrit Deep Miner Lamp',
              'subtitle': 'Extract deep deepslate, Nether, and rare modded ores',
              'x': 30.0,
              'y': -2.5,
              'deps': ['occ_miner_djinni'],
              'item': 'occultism:miner_afrit_deeps',
              'icon': 'occultism:miner_afrit_deeps',
              'shape': 'diamond',
              'xp': 310,
              'reward': 'occultism:afrit_essence occultism:raw_iesnium*6',
              'desc': ['Craft an Afrit Deep Miner Lamp using Red Chalk pentacles and Afrit-tier binding. '
                       'The Afrit descends deeper into the mining dimension, returning richer hauls of '
                       'ores plus some deepslate ores per cycle. Ancient Debris and Iesnium ore come from the Marid miner.',
                       'Give it maximum Efficiency and Unbreaking—and keep a Blood Chest or Mending repair '
                       'loop ready—to flood your base with late-game resources.']},
             {'id': 'occ_stabilizer_t1',
              'title': 'Storage Stabilizer • Tier 1',
              'subtitle': "Expand your Dimensional Actuator's slot capacity",
              'x': 15.0,
              'y': -5.0,
              'deps': ['occ_storage_actuator'],
              'item': 'occultism:storage_stabilizer_tier1',
              'icon': 'occultism:storage_stabilizer_tier1',
              'shape': 'circle',
              'xp': 135,
              'reward': 'occultism:otherstone_pedestal*2 minecraft:copper_ingot*12',
              'desc': ['Place a Tier 1 Storage Stabilizer within five blocks of your Dimensional Storage '
                       'Actuator, aimed directly at the floating Dimensional Matrix crystal with an '
                       'unobstructed line of sight.',
                       'Each Tier 1 Stabilizer adds 64 item types and 512,000 items of capacity, so a row of stabilizers scales a single Actuator into the millions.']},
             {'id': 'occ_stabilizer_t2',
              'title': 'Storage Stabilizer • Tier 2',
              'subtitle': 'Upgrade stabilizer frames with silver and Spirit Attuned Gems',
              'x': 17.5,
              'y': -5.0,
              'deps': ['occ_stabilizer_t1'],
              'item': 'occultism:storage_stabilizer_tier2',
              'icon': 'occultism:storage_stabilizer_tier2',
              'shape': 'circle',
              'xp': 160,
              'reward': 'occultism:spirit_attuned_gem*4 minecraft:gold_ingot*8',
              'desc': ['Upgrade your Tier 1 Stabilizer in a Djinni crafting ritual with a Silver Block, '
                       'a Ghast Tear, and two Spirit Attuned Gems to forge a Tier 2 Storage Stabilizer, doubling its slot expansion.',
                       "Check the Dimensional Storage Actuator's GUI tooltip after placing each stabilizer "
                       'to verify the beam locked on and raised your maximum item count.']},
             {'id': 'occ_stabilizer_t3',
              'title': 'Storage Stabilizer • Tier 3',
              'subtitle': 'Channel Afrit-tier stabilization for massive vaults',
              'x': 20.0,
              'y': -5.0,
              'deps': ['occ_stabilizer_t2'],
              'item': 'occultism:storage_stabilizer_tier3',
              'icon': 'occultism:storage_stabilizer_tier3',
              'shape': 'square',
              'xp': 210,
              'reward': 'occultism:iesnium_ingot*2 minecraft:diamond*4',
              'desc': ['Upgrade a Tier 2 Stabilizer in an Afrit crafting ritual with a Gold Block, a '
                       'Totem of Undying, a Spirit Attuned Crystal, and Afrit Essence to construct a Tier 3 Storage Stabilizer. Each Tier 3 unit adds huge storage headroom for bulk '
                       'quarry and Dimensional Mineshaft outputs.',
                       'Pair Tier 3 Stabilizers with a Stable Wormhole connected to an AE2 Storage Bus for '
                       'a clean hybrid magical-digital warehouse.']},
             {'id': 'occ_stabilizer_t4',
              'title': 'Storage Stabilizer • Tier 4',
              'subtitle': 'Reach near-bottomless dimensional storage capacity',
              'x': 22.5,
              'y': -5.0,
              'deps': ['occ_stabilizer_t3'],
              'item': 'occultism:storage_stabilizer_tier4',
              'icon': 'occultism:storage_stabilizer_tier4',
              'shape': 'diamond',
              'xp': 280,
              'reward': 'occultism:spirit_attuned_crystal*4 occultism:iesnium_ingot*4',
              'desc': ['Elevate a Tier 3 Stabilizer using Marid-grade rituals and Iesnium blocks into a '
                       'Tier 4 Storage Stabilizer—adding massive storage tiers to your Dimensional Matrix.',
                       'Six Tier 4 Stabilizers around a single Actuator can easily house an entire '
                       'late-game colony and multi-realm expedition treasury.']},
             {'id': 'occ_miner_marid',
              'title': 'Marid Master Miner Lamp',
              'subtitle': 'Bind the supreme void miner for rapid endgame yields',
              'x': 30.0,
              'y': -5.0,
              'deps': ['occ_miner_afrit'],
              'item': 'occultism:miner_marid_master',
              'icon': 'occultism:miner_marid_master',
              'shape': 'octagon',
              'size': 1.2,
              'xp': 420,
              'reward': 'occultism:iesnium_ingot*8 occultism:iesnium_block',
              'desc': ['After securing Marid Essence from The Otherside recipe, bind a Marid Master Miner '
                       'inside a Magic Lamp using a Red-Chalk Marid crafting pentacle.',
                       'The Marid Master Miner extracts high-value ores and rare deep treasures at maximum '
                       'speed. Apply Fortune and Eternal Stella (from Forbidden & Arcanus) to create an '
                       'unbreakable, infinite void quarry!']},
             {'id': 'occ_butcher_tallow',
              'title': 'Butcher Knife & Tallow',
              'subtitle': 'Harvest animal fat for ritual candles and pentacles',
              'x': 5.0,
              'y': 2.5,
              'deps': ['occ_otherstone_ashes'],
              'item': 'occultism:butcher_knife occultism:tallow*8',
              'icon': 'occultism:butcher_knife',
              'shape': 'circle',
              'xp': 45,
              'reward': 'occultism:large_candle*8 minecraft:string*8',
              'desc': ['Craft an Occultism Butcher Knife from iron ingots and sticks, then use it to slay '
                       'livestock such as pigs, cows, sheep, or horses to harvest Tallow.',
                       'Craft Large Candles from string over tallow for pentacle decorations. Many Djinni, Afrit, and Marid '
                       'pentacles include candle positions in their patterns.']},
             {'id': 'occ_spirit_gem_lenses',
              'title': 'Spirit Gems & Otherworld Goggles',
              'subtitle': 'Gain permanent Third Eye vision without eating fruit',
              'x': 7.5,
              'y': 2.5,
              'deps': ['occ_bowls_white_chalk'],
              'item': 'occultism:spirit_attuned_gem*4 occultism:otherworld_goggles',
              'icon': 'occultism:otherworld_goggles',
              'shape': 'square',
              'xp': 95,
              'reward': 'occultism:spirit_attuned_gem*4 occultism:infused_lenses',
              'desc': ['Toss diamonds into Spiritfire to create Spirit Attuned Gems, then infuse Glass '
                       'Panes into Infused Lenses and mount them in a Lens Frame to craft Otherworld '
                       'Goggles.',
                       'Wearing Otherworld Goggles in your helmet or Accessories slot grants permanent Third '
                       'Eye vision—exposing hidden Otherworld Trees and Nether Iesnium Ore effortlessly '
                       "without nausea from Demon's Dream Fruit.",
                       'Vyx-Craft Synergies: Combine Malum Arcane Spirit + Powah Energized Steel + Diamond '
                       'for 3x Spirit Attuned Gems, or Ancient Tome + Dark Gem + Diamond for 4x Spirit '
                       'Attuned Gems!']},
             {'id': 'occ_divination_rod',
              'title': 'Divination Rod',
              'subtitle': 'Dowse for hidden Otherstone and Nether Iesnium veins',
              'x': 10.0,
              'y': 2.5,
              'deps': ['occ_spirit_gem_lenses'],
              'item': 'occultism:divination_rod',
              'icon': 'occultism:divination_rod',
              'shape': 'circle',
              'xp': 105,
              'reward': 'minecraft:golden_apple*2 minecraft:obsidian*8',
              'desc': ['Craft a Divination Rod from two gold ingots, two glass blocks, and a Spirit Attuned Gem. Attune it by right-clicking a real-world material (netherrack in the Nether), and it resonates with its Otherworld counterpart, such as hidden Iesnium Ore.',
                       'Hold right-click to scan nearby terrain: white means nothing was found, and the more purple you see, the closer the hidden material is.']},
             {'id': 'occ_infused_pickaxe',
              'title': 'Spirit-Attuned & Infused Pickaxe',
              'subtitle': 'Bind a Djinni pickaxe capable of mining Iesnium Ore',
              'x': 12.5,
              'y': 2.5,
              'deps': ['occ_divination_rod', 'occ_gold_chalk'],
              'item': 'occultism:spirit_attuned_pickaxe_head occultism:infused_pickaxe',
              'icon': 'occultism:infused_pickaxe',
              'shape': 'square',
              'xp': 140,
              'reward': 'occultism:spirit_attuned_pickaxe_head minecraft:experience_bottle*8',
              'desc': ['Ordinary diamond and netherite pickaxes cannot harvest Iesnium Ore—they shatter it '
                       'into Netherrack instead. Craft a Spirit Attuned Pickaxe Head from Spirit Attuned '
                       'Gems, then bind a Djinni into it at your Golden-Chalk pentacle to create an '
                       'Infused Pickaxe.',
                       'The Infused Pickaxe has fragile durability, so enchant it with Fortune and '
                       'Unbreaking right away and reserve it strictly for breaking your first Iesnium '
                       'veins.']},
             {'id': 'occ_iesnium_ingot',
              'title': 'Iesnium Ore & Ingots',
              'subtitle': "Harvest and smelt Occultism's spectral Nether metal",
              'x': 15.0,
              'y': 2.5,
              'deps': ['occ_infused_pickaxe'],
              'item': 'occultism:raw_iesnium*4 occultism:iesnium_ingot*4',
              'icon': 'occultism:iesnium_ingot',
              'shape': 'hexagon',
              'xp': 175,
              'reward': 'occultism:iesnium_ingot*4 occultism:silver_ingot*8',
              'desc': ['Equip your Otherworld Goggles, track down Iesnium Ore in the Nether using your '
                       'Divination Rod, and mine it with your Infused Pickaxe. Run Raw Iesnium through '
                       'your Djinni or Afrit Crusher before smelting to multiply every single piece!',
                       'Iesnium Ingots unlock permanent Iesnium tools, Dimensional Mineshafts, and '
                       'high-tier Stabilizers, and count as a Tier 3 Dark Magic material (#vyx:dark_t3) '
                       "including Vyx-Craft's Eternal Stella synergy."]},
             {'id': 'occ_iesnium_pickaxe',
              'title': 'Iesnium Pickaxe',
              'subtitle': 'Forge a durable spectral pickaxe for Iesnium and Miner Lamps',
              'x': 17.5,
              'y': 2.5,
              'deps': ['occ_iesnium_ingot'],
              'item': 'occultism:iesnium_pickaxe',
              'icon': 'occultism:iesnium_pickaxe',
              'shape': 'diamond',
              'xp': 200,
              'reward': 'occultism:iesnium_anvil occultism:iesnium_butcher_knife',
              'desc': ['Craft an Iesnium Pickaxe from three Iesnium Ingots and two sticks. It mines hidden '
                       'Iesnium Ore cleanly with full diamond-grade durability and is also a required '
                       'reagent for crafting Dimensional Miner Lamps.',
                       'Pair it with an Iesnium Anvil for reduced repair penalties on heavily enchanted '
                       'occult tools.']},
             {'id': 'occ_foliot_helpers',
              'title': 'Foliot Transporters & Cleaners',
              'subtitle': 'Summon demonic workers to haul items and tend crops',
              'x': 5.0,
              'y': 5.0,
              'deps': ['occ_butcher_tallow'],
              'item': 'occultism:book_of_calling_foliot_transport_items',
              'icon': 'occultism:book_of_calling_foliot_transport_items',
              'shape': 'circle',
              'xp': 80,
              'reward': 'occultism:book_of_calling_foliot_cleaner '
                        'occultism:book_of_calling_foliot_lumberjack',
              'desc': ['Summon a Foliot Transporter, Cleaner, Farmer, or Lumberjack to automate tasks '
                       'around your workshop without a single pipe. Use the Book of Calling to assign '
                       'pickup chests, deposit chests, and working zones.',
                       'Foliot Cleaners pair brilliantly with Crusher spirits—they scoop up freshly '
                       'crushed dusts off the floor and deposit them straight into your furnaces or '
                       'Dimensional Storage Actuator.']},
             {'id': 'occ_satchel',
              'title': 'Surprisingly Substantial Satchel',
              'subtitle': 'Bind a Foliot inside leather for extra pocket space',
              'x': 7.5,
              'y': 5.0,
              'deps': ['occ_spirit_gem_lenses'],
              'item': 'occultism:satchel',
              'icon': 'occultism:satchel',
              'shape': 'circle',
              'xp': 100,
              'reward': 'minecraft:leather*8 minecraft:ender_chest',
              'desc': ['Run the Foliot crafting ritual with leather, chests, and silver to weave a '
                       'Surprisingly Substantial Satchel. It opens an entire double-chest-sized pocket '
                       'inventory directly from your hotbar.',
                       'Keep ritual chalks, candles, skulls, and bound books tucked inside your satchel so '
                       'you can erect temporary pentacles anywhere in the world.']},
             {'id': 'occ_ender_satchel',
              'title': 'Ender Satchel',
              'subtitle': 'Carry wireless Ender Chest access in your Accessories belt',
              'x': 10.0,
              'y': 5.0,
              'deps': ['occ_satchel'],
              'item': 'occultism:ender_satchel',
              'icon': 'occultism:ender_satchel',
              'shape': 'square',
              'xp': 135,
              'reward': 'minecraft:ender_pearl*8 occultism:spirit_attuned_gem*2',
              'desc': ['Craft an Ender Satchel at a Djinni crafting pentacle from an Ender Chest, leather, string, silver, and gold to '
                       'create the Ender Satchel.',
                       'Right-click (or bind a hotkey) to open your personal Ender Chest inventory '
                       'instantaneously without ever placing or breaking a block.']},
             {'id': 'occ_soul_gem',
              'title': 'Soul Gem',
              'subtitle': 'Capture and relocate living mobs and demon familiars',
              'x': 12.5,
              'y': 5.0,
              'deps': ['occ_ender_satchel'],
              'item': 'occultism:soul_gem',
              'icon': 'occultism:soul_gem',
              'shape': 'square',
              'xp': 150,
              'reward': 'occultism:fragile_soul_gem*2 occultism:spirit_attuned_gem*4',
              'desc': ['Craft a Soul Gem via Djinni ritual from a Fragile Soul Gem (made with an egg, iron, and glass), a diamond, copper, silver, gold, and soul fire base blocks. '
                       'Right-click almost any non-boss mob to trap it safely inside the crystal, '
                       'then right-click again to release it at your base.',
                       'Soul Gems are reusable and essential for transporting Villagers, moving Crusher '
                       'spirits between workshops, or bottling summoned Familiars.']},
             {'id': 'occ_familiar_ring',
              'title': 'Familiar Ring & Demon Companions',
              'subtitle': 'Wear bound familiars for permanent passive buffs',
              'x': 15.0,
              'y': 5.0,
              'deps': ['occ_soul_gem'],
              'item': 'occultism:familiar_ring',
              'icon': 'occultism:familiar_ring',
              'shape': 'diamond',
              'xp': 185,
              'reward': 'occultism:familiar_ring occultism:cursed_honey*4',
              'desc': ['Summon an Occultism Familiar (such as the Greedy Familiar for magnet pickup, '
                       'Drikwing for jump/slow-fall, Blacksmith for passive gear repair, or Dragon '
                       'Familiar for bonus XP) using its Dictionary of Spirits ritual.',
                       'Craft a Familiar Ring, right-click your familiar to house it inside the band, and '
                       'equip the ring in an Accessories slot to enjoy its passive buff permanently without '
                       'worrying about the creature taking damage.']},
             {'id': 'occ_ritual_satchel',
              'title': 'Ritual Satchel',
              'subtitle': 'Auto-draw entire pentacles with one click',
              'x': 17.5,
              'y': 5.0,
              'deps': ['occ_iesnium_pickaxe'],
              'item': 'occultism:ritual_satchel_t1',
              'icon': 'occultism:ritual_satchel_t1',
              'shape': 'square',
              'xp': 210,
              'reward': 'occultism:brush occultism:ritual_satchel_t2',
              'desc': ['Craft an Apprentice Ritual Satchel (and later the Artisanal Ritual Satchel) to '
                       'store all your colored chalks, candles, bowls, skulls, and crystals inside one '
                       'specialized builder tool.',
                       'Visualize any pentacle from your Dictionary of Spirits and right-click with the '
                       'Ritual Satchel to place matching chalk runes and blocks automatically—saving '
                       'minutes on massive Afrit and Marid circles.']}]},
 {'slug': 'thaumaturge',
  'group': 'magic',
  'title': 'Thaumaturge • Vis, Alchemy & Golems',
  'icon': 'thaumaturge:thaumonomicon',
  'quests': [{'id': 'th_thaumonomicon',
              'title': 'Salis Mundus & The Thaumonomicon',
              'subtitle': "Awaken a bookshelf into Thaumaturge's arcane grimoire",
              'x': 0.0,
              'y': 0.0,
              'deps': [],
              'item': 'thaumaturge:salis_mundus*2 thaumaturge:thaumonomicon',
              'icon': 'thaumaturge:thaumonomicon',
              'shape': 'gear',
              'size': 1.2,
              'xp': 35,
              'reward': 'thaumaturge:crystal_aer*4 thaumaturge:crystal_ignis*4 thaumaturge:crystal_ordo*4',
              'desc': ['Mine glowing Vis Crystal clusters underground (Aer, Terra, Ignis, Aqua, Ordo, and '
                       'Perditio). Combine three distinct Vis Crystals with redstone, flint, and a wooden '
                       'bowl to grind Salis Mundus.',
                       'Place a vanilla Bookshelf and right-click it with Salis Mundus to transform it '
                       'into the Thaumonomicon—your interactive research tree covering Aura Vis, Alchemy, '
                       'Infusion, Golems, and Eldritch lore.'],
              'legacy': 'guide_thaumaturge_arcanus:th_thaumonomicon'},
             {'id': 'th_wand_workbench',
              'title': 'Wand & Arcane Workbench',
              'subtitle': 'Draw chunk Vis into shaped arcane crafting',
              'x': 2.5,
              'y': 0.0,
              'deps': ['th_thaumonomicon'],
              'item': 'thaumaturge:wand thaumaturge:arcane_workbench',
              'icon': 'thaumaturge:arcane_workbench',
              'shape': 'square',
              'xp': 55,
              'reward': 'thaumaturge:wand_cap_gold*2 thaumaturge:vis_resonator',
              'desc': ['Sprinkle Salis Mundus onto a regular Crafting Table to convert it into an Arcane '
                       'Workbench, and craft your starter Iron-Capped Wooden Wand. The Arcane Workbench '
                       "draws ambient Vis directly from your chunk's Aura (or your wand) alongside six "
                       'Crystal slots.',
                       'Upgrade your wand caps and rods (Greatwood, Silverwood, Gold, Thaumium) as your '
                       'research expands to reduce Vis costs and boost spell focus capacity.'],
              'legacy': 'guide_thaumaturge_arcanus:th_wand_workbench'},
             {'id': 'th_thaumometer_research',
              'title': 'Thaumometer & Research Table',
              'subtitle': "Scan the world's aspects and form a Research Table",
              'x': 5.0,
              'y': 0.0,
              'deps': ['th_wand_workbench'],
              'item': 'thaumaturge:thaumometer thaumaturge:table_wood thaumaturge:scribing_tools',
              'icon': 'thaumaturge:thaumometer',
              'shape': 'square',
              'xp': 75,
              'reward': 'thaumaturge:scribing_tools minecraft:paper*16',
              'desc': ['Craft a Thaumometer on your Arcane Workbench and hold right-click while looking at '
                       'blocks, items, mobs, and chests to scan their elemental Aspects and record '
                       'discoveries in your Thaumonomicon.',
                       'Place a Thaumaturge Table and right-click it with Scribing Tools to turn it into '
                       'a Research Table (surround it with bookshelves, crystals, and arcane blocks for '
                       'better inspiration cards) to complete Theorycrafting and unlock higher branches.'],
              'legacy': 'guide_thaumaturge_arcanus:th_thaumometer_research'},
             {'id': 'th_crucible_alumentum',
              'title': 'Crucible & Alumentum',
              'subtitle': 'Boil items into raw Essentia and throw volatile catalysts',
              'x': 7.5,
              'y': 0.0,
              'deps': ['th_thaumometer_research'],
              'item': 'thaumaturge:crucible thaumaturge:alumentum*2',
              'icon': 'thaumaturge:crucible',
              'shape': 'hexagon',
              'xp': 100,
              'reward': 'thaumaturge:essentia_crystal*6 thaumaturge:nitor_yellow*2',
              'desc': ['Place a vanilla Cauldron over a heat source (like Nitor, campfire, or lava), fill '
                       'it with water, and sprinkle Salis Mundus on it to create a Crucible. Toss '
                       'aspect-rich items into the boiling water, then throw a catalyst (like coal for '
                       'Alumentum) to complete the alchemy.',
                       'Never leave leftover Essentia boiling in the Crucible—dissolved leftovers '
                       'evaporate into purple Flux that can spawn Taint rifts! Toss Quartz Slivers in to '
                       'crystallize excess Essentia safely.',
                       'Vyx-Craft Synergy: Both Alumentum and Essentia Crystals count as #vyx:wizardry_t1, '
                       'and combining one Ars Nouveau Source Gem with one Thaumaturge Essentia Crystal '
                       "yields 4x Iron's Arcane Essence!"],
              'legacy': 'guide_thaumaturge_arcanus:th_crucible_alumentum'},
             {'id': 'th_smelter_alembic',
              'title': 'Essentia Smeltery & Alembics',
              'subtitle': 'Distill clean liquid Essentia without Flux waste',
              'x': 10.0,
              'y': 0.0,
              'deps': ['th_crucible_alumentum'],
              'item': 'thaumaturge:smelter_basic thaumaturge:alembic',
              'icon': 'thaumaturge:smelter_basic',
              'shape': 'square',
              'xp': 125,
              'reward': 'thaumaturge:alembic thaumaturge:phial*8',
              'desc': ['Build an Essentia Smeltery and stack one or more Arcane Alembics directly on top. '
                       'Feed items into the Smeltery with fuel (Alumentum burns super hot!) to break them '
                       'down cleanly into bottled Essentia.',
                       'Right-click filled Alembics with Glass Phials or empty Warded Jars to extract pure '
                       'aspects. You can later upgrade to Thaumium or Void Smelters. '
                       ''],
              'legacy': 'guide_thaumaturge_arcanus:th_smelter_alembic'},
             {'id': 'th_essentia_jars',
              'title': 'Warded Jars & Essentia Tubes',
              'subtitle': 'Plumb, label, and centrifuge your alchemy lab',
              'x': 12.5,
              'y': 0.0,
              'deps': ['th_smelter_alembic'],
              'item': 'thaumaturge:jar_normal*4 thaumaturge:tube*4',
              'icon': 'thaumaturge:jar_normal',
              'shape': 'square',
              'xp': 145,
              'reward': 'thaumaturge:jar_void*2 thaumaturge:label*8 thaumaturge:centrifuge',
              'desc': ['Craft Warded Jars to store up to 250 points of any single Essentia aspect and link '
                       'them to your Alembics using Essentia Tubes, Valves, and Buffers. Apply Blank '
                       'Labels to lock jars to specific aspects.',
                       'Use an Essentia Centrifuge to split compound aspects down into primal components, '
                       'and place Void Jars on overflow lines so excess Essentia vents harmlessly instead '
                       'of clogging your pipes.'],
              'legacy': 'guide_thaumaturge_arcanus:th_essentia_jars'},
             {'id': 'th_thaumium_ingot',
              'title': 'Thaumium Ingots & Gear',
              'subtitle': 'Infuse iron with magic for enchantable arcane alloy',
              'x': 15.0,
              'y': 0.0,
              'deps': ['th_essentia_jars'],
              'item': 'thaumaturge:ingot_thaumium*4',
              'icon': 'thaumaturge:ingot_thaumium',
              'shape': 'hexagon',
              'xp': 175,
              'reward': 'thaumaturge:thaumium_pickaxe thaumaturge:ingot_thaumium*4',
              'desc': ['Drop iron ingots into a Crucible (or automated Thaumatorium) charged with '
                       'Praecantatio and Terra Essentia to forge Thaumium Ingots. Note that in Vyx-Craft, '
                       'Create owns standard Brass ingot/nugget recipes while Thaumaturge shines through '
                       'Thaumium and Void Metal.',
                       'Thaumium counts as a Tier 2 Wizardry material (#vyx:wizardry_t2) and powers two '
                       'huge Vyx-Craft synergies: combine Thaumium + Ars Magebloom Fiber + Ink Sac + '
                       'Arcane Essence for 2x Epic Ink, or Thaumium + Source Gems + End Stone Bricks for '
                       '2x Apothic Endshelves!'],
              'legacy': 'guide_thaumaturge_arcanus:th_thaumium_ingot'},
             {'id': 'th_void_metal',
              'title': 'Void Metal (Eternal Starlight Gate)',
              'subtitle': "Forge Vyx-Craft's realm-gated self-repairing eldritch alloy",
              'x': 17.5,
              'y': 0.0,
              'deps': ['th_thaumium_ingot'],
              'item': 'thaumaturge:ingot_void*2',
              'icon': 'thaumaturge:ingot_void',
              'shape': 'octagon',
              'size': 1.2,
              'xp': 290,
              'reward': 'thaumaturge:void_seed*4 thaumaturge:ingot_void*2',
              'desc': ['In Vyx-Craft, Void Metal Ingots are realm-gated to Eternal Starlight! Craft 2x '
                       'Void Metal Ingots using four Aethersent Ingots (Eternal Starlight), two Tier 2 '
                       'Wizardry items (#vyx:wizardry_t2), two Thaumium Ingots, and one Tier 2 Boss Trophy '
                       '(#vyx:boss_t2).',
                       'Void Metal tools and armor regenerate their own durability over time and count as '
                       'a Tier 3 Wizardry reagent (#vyx:wizardry_t3).',
                       'Vyx-Craft Synergy: Combine Void Metal with an Ars Nouveau Wilden Tribute and Epic '
                       "Ink for 2x Legendary Ink—bypassing RNG salvage for Iron's Eldritch spells!"],
              'legacy': 'guide_thaumaturge_arcanus:th_void_metal'},
             {'id': 'th_goggles_revealing',
              'title': 'Goggles of Revealing',
              'subtitle': 'Read jar Essentia totals and hidden Aura levels on sight',
              'x': 5.0,
              'y': -2.5,
              'deps': ['th_thaumometer_research'],
              'item': 'thaumaturge:goggles_revealing',
              'icon': 'thaumaturge:goggles_revealing',
              'shape': 'circle',
              'xp': 95,
              'reward': 'thaumaturge:amulet_vis thaumaturge:crystal_vitium*2',
              'desc': ['Craft Goggles of Revealing on your Arcane Workbench using brass ingots, leather, and '
                       'Thaumometer lenses. Wearing them displays exact Essentia counts on every Warded '
                       'Jar, Alembic, and Crucible you look at, while reducing Vis crafting costs.',
                       'Pair your goggles with a Vis Amulet to passively recharge wands and Vis-powered '
                       'baubles in your inventory from the surrounding Aura.'],
              'legacy': 'guide_thaumaturge_arcanus:th_goggles_revealing'},
             {'id': 'th_infusion_matrix',
              'title': 'Runic Matrix & Infusion Altar',
              'subtitle': 'Build a symmetric altar for high-magic item infusion',
              'x': 7.5,
              'y': -2.5,
              'deps': ['th_crucible_alumentum'],
              'item': 'thaumaturge:infusion_matrix thaumaturge:pedestal_arcane*4',
              'icon': 'thaumaturge:infusion_matrix',
              'shape': 'hexagon',
              'size': 1.2,
              'xp': 155,
              'reward': 'thaumaturge:pedestal_arcane*4 thaumaturge:stabilizer',
              'desc': ['Construct the Runic Infusion Altar: place an Arcane Pedestal in the center, '
                       'surround its corners with four Arcane Stone Pillars two blocks tall, suspend the '
                       'Runic Matrix two blocks above the center pedestal, and activate it with Salis '
                       'Mundus or your wand.',
                       'Symmetry is everything! Arrange side pedestals, mixed crystals, skulls, and Tallow '
                       'Candles in exact mirror pairs around the center so high-instability infusions '
                       'never zap pedestals or destroy reagents.'],
              'legacy': 'guide_thaumaturge_arcanus:th_infusion_matrix'},
             {'id': 'th_adv_alchemical_furnace',
              'title': 'Advanced Alchemical Furnace',
              'subtitle': 'Smelt Essentia at industrial speed with minimal Flux',
              'x': 10.0,
              'y': -2.5,
              'deps': ['th_smelter_alembic'],
              'item': 'thaumaturge:advanced_alchemical_furnace',
              'icon': 'thaumaturge:advanced_alchemical_furnace',
              'shape': 'square',
              'xp': 190,
              'reward': 'thaumaturge:alchemical_construct*4 thaumaturge:essentia_reservoir',
              'desc': ['Assemble the 3x3x3 Advanced Alchemical Furnace multiblock from Alchemical '
                       'Constructs, Advanced Alchemical Constructs, and Alembics, then activate it to '
                       'replace your basic Smeltery.',
                       'Use the Advanced Alchemical Furnace in place of your basic Essentia Smeltery to break items down into Essentia for your Warded Jar bank.'],
              'legacy': 'guide_thaumaturge_arcanus:th_adv_alchemical_furnace'},
             {'id': 'th_golem_press',
              'title': 'Golem Press & Clockwork Minds',
              'subtitle': 'Engineer modular arcane automata for your workshop',
              'x': 12.5,
              'y': -2.5,
              'deps': ['th_essentia_jars'],
              'item': 'thaumaturge:golem_builder thaumaturge:mind_clockwork',
              'icon': 'thaumaturge:golem_builder',
              'shape': 'square',
              'xp': 180,
              'reward': 'thaumaturge:mechanism_simple*4 create:brass_sheet*4',
              'desc': ['Build the Golem Press multiblock from piston, anvil, iron bars, and arcane stone, '
                       'then craft Clockwork (or Biothaumic) Minds to bring modular Golems to life.',
                       "Inside the Golem Press GUI you choose each Golem's body material (Wood, Brass, "
                       'Iron, Clay, Thaumium, Void), head, arms, legs, and addons—tailoring fast flying '
                       'couriers, sturdy farmers, or armored crossbow guards.'],
              'legacy': 'guide_thaumaturge_arcanus:th_golem_press'},
             {'id': 'th_golem_seals',
              'title': "Golemancer's Bell & Control Seals",
              'subtitle': 'Program golems to farm, sort, craft, and guard',
              'x': 15.0,
              'y': -2.5,
              'deps': ['th_golem_press'],
              'item': 'thaumaturge:golem_bell thaumaturge:golem',
              'icon': 'thaumaturge:golem',
              'shape': 'diamond',
              'xp': 210,
              'reward': 'thaumaturge:seal_harvest thaumaturge:seal_pickup thaumaturge:seal_fill',
              'desc': ['Craft Control Seals (Harvest, Collect, Store, Empty, Butcher, Guard, Use) and '
                       'stick them onto blocks or chests around your base. Right-click any seal with your '
                       "Golemancer's Bell to configure filters, priorities, and colors.",
                       'Deploy your Golems nearby and watch them autonomously tend farms, feed your '
                       'Alchemical Furnace, and patrol your courtyard.'],
              'legacy': 'guide_thaumaturge_arcanus:th_golem_seals'},
             {'id': 'th_void_robes',
              'title': 'Void Thaumaturge Robes',
              'subtitle': 'Weave self-mending eldritch armor with steep Vis discounts',
              'x': 17.5,
              'y': -2.5,
              'deps': ['th_void_metal'],
              'item': 'thaumaturge:void_robe_chest thaumaturge:void_robe_helm',
              'icon': 'thaumaturge:void_robe_chest',
              'shape': 'diamond',
              'xp': 320,
              'reward': 'thaumaturge:void_robe_legs thaumaturge:void_boots',
              'desc': ['Infuse Void Metal Plates, Enchanted Fabric, and Primordial/Eldritch Essentia at '
                       'your Runic Matrix to craft the Void Thaumaturge Robe set.',
                       'The hood integrates Goggles of Revealing vision, the armor repairs itself '
                       'continuously over time, and the full set slashes Vis crafting costs across every '
                       'arcane table and focus.'],
              'legacy': 'guide_thaumaturge_arcanus:th_void_robes'},
             {'id': 'th_primal_crusher',
              'title': 'The Primal Crusher',
              'subtitle': 'Mine stone and dirt with one self-repairing Void multitool',
              'x': 20.0,
              'y': -2.5,
              'deps': ['th_void_robes'],
              'item': 'thaumaturge:primal_crusher',
              'icon': 'thaumaturge:primal_crusher',
              'shape': 'octagon',
              'size': 1.2,
              'xp': 410,
              'reward': 'thaumaturge:primordial_pearl thaumaturge:ingot_void*4',
              'desc': ['Combine an Elemental Pickaxe, Elemental Shovel, Void Metal, a Primordial Pearl, '
                       'and a Thaumic Pact keystone on your Runic Infusion Altar (press R in EMI for '
                       'the exact recipe) to forge the Primal Crusher.',
                       'It functions as both a pickaxe and a shovel in one tool, repairs itself like other Void Metal gear, and is surprisingly effective against Taint.'],
              'legacy': 'guide_thaumaturge_arcanus:th_primal_crusher'},
             {'id': 'th_vis_battery',
              'title': 'Vis Battery & Storage',
              'subtitle': 'Buffer chunk Vis for heavy Arcane Workbench crafts',
              'x': 5.0,
              'y': 2.5,
              'deps': ['th_thaumometer_research'],
              'item': 'thaumaturge:vis_battery',
              'icon': 'thaumaturge:vis_battery',
              'reward': 'thaumaturge:stone_arcane*8 thaumaturge:salis_mundus*4',
              'xp': 45,
              'shape': 'circle',
              'desc': ['Craft a Vis Battery at the Arcane Workbench using a Vis '
                       'Resonator and eight Arcane Stone Slabs. Place batteries in your workshop chunk to '
                       'store surplus ambient Vis.',
                       'A battery absorbs Vis when the local Aura is above 95% of normal and discharges it below 75%, storing 10 points of Vis. '
                       '']},
             {'id': 'th_nitor',
              'title': 'Nitor & Crucible Heat',
              'subtitle': 'Alchemical flame that heats crucibles cleanly',
              'x': 7.5,
              'y': 2.5,
              'deps': ['th_crucible_alumentum'],
              'item': 'thaumaturge:nitor_yellow',
              'icon': 'thaumaturge:nitor_yellow',
              'reward': 'thaumaturge:alumentum*4 minecraft:glowstone_dust*8',
              'xp': 50,
              'shape': 'circle',
              'desc': ['Throw Glowstone Dust into a Crucible stocked with Potentia, Ignis, and Lux '
                       'essentia to create Yellow Nitor. Nitor acts as a bright light source and a '
                       'permanent, fire-safe heat source under Crucibles.',
                       'You can dye Nitor any color for base lighting, and you will need Nitor later for '
                       'Causality Collapsers and Infusion recipes.']},
             {'id': 'th_thaumatorium',
              'title': 'The Thaumatorium',
              'subtitle': 'Automated crucible alchemy from piped Essentia',
              'x': 10.0,
              'y': 2.5,
              'deps': ['th_nitor'],
              'item': 'thaumaturge:thaumatorium',
              'icon': 'thaumaturge:thaumatorium',
              'reward': 'thaumaturge:tube*8 thaumaturge:jar_normal*2',
              'xp': 75,
              'shape': 'hexagon',
              'desc': ['Assemble the Thaumatorium multiblock above a Crucible and activate it with Salis '
                       'Mundus once unlocked in the Thaumonomicon. Pipe Essentia directly into its ports '
                       'from Warded Jars.',
                       'Select a recipe inside the Thaumatorium and feed catalysts by hopper or Create '
                       'belt to automate Alumentum, Thaumium, and cluster transmutation with zero wasted '
                       'Essentia.']},
             {'id': 'th_centrifuge',
              'title': 'Essentia Centrifuge',
              'subtitle': 'Break compound Essentia down into simpler aspects',
              'x': 12.5,
              'y': 2.5,
              'deps': ['th_essentia_jars'],
              'item': 'thaumaturge:centrifuge',
              'icon': 'thaumaturge:centrifuge',
              'reward': 'thaumaturge:tube_buffer*2 thaumaturge:tube_filter*2',
              'xp': 70,
              'shape': 'square',
              'desc': ['Craft an Essentia Centrifuge at the Arcane Workbench using Alchemical Construct, '
                       'Simple Mechanism, Morphic Resonator, and Essentia Tubes. Pipe compound Essentia '
                       'into the bottom and pull its component aspects from the top.',
                       'Chaining centrifuges lets you convert abundant farm outputs into rare primal or '
                       'mid-tier aspects without hunting niche items.']},
             {'id': 'th_fortress_armor',
              'title': 'Thaumium Fortress Armor',
              'subtitle': 'Infused heavy plate with strong defense',
              'x': 15.0,
              'y': 2.5,
              'deps': ['th_thaumium_ingot'],
              'item': 'thaumaturge:fortress_chest',
              'icon': 'thaumaturge:fortress_chest',
              'reward': 'thaumaturge:ingot_thaumium*4 thaumaturge:salis_mundus*4',
              'xp': 95,
              'shape': 'diamond',
              'desc': ['Infuse a Thaumium Chestplate with Thaumium Plates, Gold, Leather, and Metallum, '
                       'Praemunio, and Potentia essentia at the Runic Matrix to forge the Thaumium '
                       'Fortress Cuirass.',
                       'Wearing the Fortress set gives high armor toughness and bonus protection for '
                       'mid-to-late boss fights before you unlock Void Thaumaturge Robes.']},
             {'id': 'th_void_siphon',
              'title': 'Void Siphon & Rift Control',
              'subtitle': 'Harvest Void Seeds from Flux Rifts and close them safely',
              'x': 17.5,
              'y': 2.5,
              'deps': ['th_void_metal'],
              'item': 'thaumaturge:void_siphon thaumaturge:causality_collapser',
              'icon': 'thaumaturge:void_siphon',
              'reward': 'thaumaturge:void_seed*4 thaumaturge:curio_eldritch*2',
              'xp': 130,
              'shape': 'octagon',
              'desc': ['Infuse a Void Siphon from a Block of Void Metal, Arcane Stone, Complex Mechanism, '
                       'Brass Plates, and a Nether Star, alongside a Causality Collapser built around TNT '
                       'and Alumentum.',
                       'Place the Void Siphon near a Flux Rift to slowly drain it into Void Seeds, then '
                       'throw a Causality Collapser when you are ready to collapse the rift cleanly.']},
             {'id': 'th_traveller_boots',
              'title': 'Boots of the Traveller',
              'subtitle': 'Infused mobility boots with step-assist and speed',
              'x': 7.5,
              'y': -5.0,
              'deps': ['th_infusion_matrix'],
              'item': 'thaumaturge:traveller_boots',
              'icon': 'thaumaturge:traveller_boots',
              'reward': 'thaumaturge:fabric*4 minecraft:feather*8',
              'xp': 75,
              'shape': 'circle',
              'desc': ['Infuse Leather Boots with Aer crystals, Enchanted Fabric, Feathers, and Fish using '
                       'Volatus and Motus essentia. The Boots of the Traveller boost movement speed, jump '
                       'height, and automatic step-up.',
                       'They are one of the best early Infusion payoffs for traversing exploration realms '
                       'and managing large multi-chunk workshops.']},
             {'id': 'th_elemental_pickaxe',
              'title': 'Pickaxe of the Core',
              'subtitle': 'Infused Thaumium pickaxe that senses nearby ores',
              'x': 10.0,
              'y': -5.0,
              'deps': ['th_traveller_boots'],
              'item': 'thaumaturge:elemental_pickaxe',
              'icon': 'thaumaturge:elemental_pickaxe',
              'reward': 'thaumaturge:ingot_thaumium*4 minecraft:experience_bottle*4',
              'xp': 85,
              'shape': 'square',
              'desc': ['Infuse a Thaumium Pickaxe with Ignis crystals, Quartz Nuggets, and Greatwood '
                       'Planks using Ignis, Metallum, and Sensus essentia.',
                       'Right-clicking with the Pickaxe of the Core pings nearby ore veins through stone '
                       'and occasionally drops Native Ore Clusters for bonus smelting yields.']},
             {'id': 'th_lamp_growth',
              'title': 'Lamp of Growth',
              'subtitle': 'Herba-fed arcane lamp that accelerates crop growth',
              'x': 10.0,
              'y': 5.0,
              'deps': ['th_thaumatorium'],
              'item': 'thaumaturge:lamp_growth',
              'icon': 'thaumaturge:lamp_growth',
              'reward': 'thaumaturge:jar_normal*2 minecraft:bone_meal*16',
              'xp': 80,
              'shape': 'circle',
              'desc': ['Infuse an Arcane Lamp with Gold, Bone Meal, and Terra crystals using Herba, Lux, '
                       'Victus, and Instrumentum essentia.',
                       'Feed the Lamp of Growth Herba essentia via tubes to dramatically speed up nearby '
                       "crops, Farmer's Delight herbs, and mystical trees."]},
             {'id': 'th_condenser',
              'title': 'Flux Condenser',
              'subtitle': 'Scrub atmospheric Flux before rifts form',
              'x': 12.5,
              'y': 5.0,
              'deps': ['th_centrifuge'],
              'item': 'thaumaturge:condenser',
              'icon': 'thaumaturge:condenser',
              'reward': 'thaumaturge:condenser_lattice*4 thaumaturge:tube*8',
              'xp': 95,
              'shape': 'hexagon',
              'desc': ['Craft the Flux Condenser at the Arcane Workbench from Brass Plates, a Morphic '
                       'Resonator, a Complex Mechanism, and an Essentia Tube, then stack Flux Condenser '
                       'Lattices on top.',
                       'Supply Essentia to the condenser to steadily pull Flux out of your base chunk, '
                       'keeping your Infusion Altar and Smelteries safe from Taint outbreaks.']}]},
 {'slug': 'forbidden_arcanus',
  'group': 'magic',
  'title': 'Forbidden & Arcanus • Hephaestus Forge',
  'icon': 'forbidden_arcanus:hephaestus_forge_tier_1',
  'quests': [{'id': 'fa_arcane_crystal',
              'title': 'Arcane Crystals & Mundabitur Dust',
              'subtitle': 'Harvest glowing subterranean crystals and mix ritual powder',
              'x': 0.0,
              'y': 0.0,
              'deps': [],
              'item': 'forbidden_arcanus:arcane_crystal*4 forbidden_arcanus:mundabitur_dust*4',
              'icon': 'forbidden_arcanus:arcane_crystal',
              'shape': 'gear',
              'size': 1.3,
              'xp': 30,
              'reward': 'forbidden_arcanus:forbiddenomicon forbidden_arcanus:arcane_crystal_dust*8',
              'desc': ['Mine Arcane Crystal Ore underground for Arcane Crystals and smelt them into Arcane '
                       'Crystal Dust. Combine Arcane Crystal Dust with redstone, bone meal, blaze powder, a phantom membrane, and gunpowder '
                       'to mix Mundabitur Dust.',
                       'Both Arcane Crystals and Mundabitur Dust count as Tier 2 Dark Magic materials '
                       '(#vyx:dark_t2). From this root, follow the main spine up the five-tier Hephaestus '
                       'Forge ladder, branch upward into Thaumaturge Vis alchemy, or branch downward into '
                       'Forbidden & Arcanus relics.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_arcane_crystal'},
             {'id': 'fa_deorum_ingot',
              'title': 'Deorum Ingots & Blacksmith Gavel',
              'subtitle': 'Forge arcane gold alloy and your ritual hammer',
              'x': 2.5,
              'y': 0.0,
              'deps': ['fa_arcane_crystal'],
              'item': 'forbidden_arcanus:deorum_ingot*4 forbidden_arcanus:iron_blacksmith_gavel',
              'icon': 'forbidden_arcanus:deorum_ingot',
              'shape': 'square',
              'xp': 50,
              'reward': 'forbidden_arcanus:deorum_ingot*4 forbidden_arcanus:darkstone*16',
              'desc': ['Craft Deorum Ingots from Arcane Crystal Dust, Mundabitur Dust, charcoal, and a gold ingot, the core metal of Forbidden & Arcanus. '
                       '',
                       'Craft a Blacksmith Gavel Head and mount it on a handle to build an Iron Blacksmith '
                       'Gavel (upgrade later to Diamond, Netherite, or Reinforced Deorum). Striking a '
                       'loaded Hephaestus Forge with a Blacksmith Gavel is what initiates every ritual!'],
              'legacy': 'guide_thaumaturge_arcanus:fa_deorum_ingot'},
             {'id': 'fa_pedestals_aureal',
              'title': 'Darkstone Pedestals & Aureal Bottles',
              'subtitle': 'Prepare ritual stands and capture glowing Aureal energy',
              'x': 5.0,
              'y': 0.0,
              'deps': ['fa_deorum_ingot'],
              'item': 'forbidden_arcanus:darkstone_pedestal*4 forbidden_arcanus:aureal_bottle*2',
              'icon': 'forbidden_arcanus:aureal_bottle',
              'shape': 'square',
              'xp': 75,
              'reward': 'forbidden_arcanus:arcane_crystal_obelisk forbidden_arcanus:polished_darkstone*16',
              'desc': ['Mine Darkstone in deep caves, craft it into Polished Darkstone, and shape '
                       'Darkstone Pedestals to hold side ingredients around your Hephaestus Forge.',
                       'Build an Arcane Crystal Obelisk by stacking two Arcane Crystal Blocks atop one '
                       'Arcane Polished Darkstone and right-clicking with Mundabitur Dust—it passively '
                       'fills your Forge with Aureal. Keep Aureal Bottles (#vyx:dark_t3) handy for instant '
                       'top-ups and Eternal Stella crafts.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_pedestals_aureal'},
             {'id': 'fa_forge_t1',
              'title': 'Hephaestus Forge • Tier 1',
              'subtitle': 'Construct the 9x9 darkstone ritual floor and awaken the Forge',
              'x': 7.5,
              'y': 0.0,
              'deps': ['fa_pedestals_aureal'],
              'item': 'forbidden_arcanus:hephaestus_forge_tier_1',
              'icon': 'forbidden_arcanus:hephaestus_forge_tier_1',
              'shape': 'hexagon',
              'size': 1.2,
              'xp': 110,
              'reward': 'forbidden_arcanus:darkstone_pedestal*4 forbidden_arcanus:aureal_bottle*4',
              'desc': ['Lay out the 9x9 Hephaestus Forge foundation from 45 Polished Darkstone, 9 Gilded Chiseled Polished Darkstone, and 4 Chiseled '
                       'Arcane Polished Darkstone. '
                       'Check the Forbiddenomicon or EMI multiblock '
                       'preview for exact block coordinates.',
                       'Place a vanilla Smithing Table in the center '
                       'and right-click it with Mundabitur Dust to transform it into a Tier 1 '
                       'Hephaestus Forge!',
                       'Place Darkstone Pedestals on the marked ring blocks and supply Aureal, Souls, '
                       'Blood, and Experience to run your first Forge rituals.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_forge_t1'},
             {'id': 'fa_forge_t2',
              'title': 'Hephaestus Forge • Tier 2',
              'subtitle': 'Perform your first Forge ascension ritual',
              'x': 10.0,
              'y': 0.0,
              'deps': ['fa_forge_t1'],
              'item': 'forbidden_arcanus:hephaestus_forge_tier_2',
              'icon': 'forbidden_arcanus:hephaestus_forge_tier_2',
              'shape': 'hexagon',
              'xp': 145,
              'reward': 'forbidden_arcanus:arcane_crystal*6 forbidden_arcanus:soul*2',
              'desc': ['Check EMI for the Tier 2 Hephaestus Forge upgrade ritual: load the required '
                       'four Arcane Crystals and four Spawner Scrap onto your surrounding '
                       "Darkstone Pedestals and fill the Forge's Aureal, Blood, Soul, and XP bars.",
                       'Right-click the Forge with your Blacksmith Gavel to watch lightning ascend the '
                       'block to Tier 2, expanding its internal essence tanks and unlocking mid-tier relic '
                       'crafts.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_forge_t2'},
             {'id': 'fa_forge_t3',
              'title': 'Hephaestus Forge • Tier 3',
              'subtitle': 'Unlock enhancer slots and Stella Arcanum refinement',
              'x': 12.5,
              'y': 0.0,
              'deps': ['fa_forge_t2'],
              'item': 'forbidden_arcanus:hephaestus_forge_tier_3',
              'icon': 'forbidden_arcanus:hephaestus_forge_tier_3',
              'shape': 'hexagon',
              'xp': 185,
              'reward': 'forbidden_arcanus:artisan_relic forbidden_arcanus:stella_arcanum*2',
              'desc': ['Upgrade your Tier 2 Hephaestus Forge to Tier 3 with four Arcane Crystals and four Deorum Ingots on Darkstone Pedestals, striking it with an '
                       'Iron-or-better Blacksmith Gavel. Tier 3 unlocks crucial Forge Enhancer slots and '
                       'higher-tier relic rituals.',
                       'Keep an eye out for rare Stella Arcanum ore deep underground—be careful, because '
                       'mining Stella Arcanum triggers a sharp explosion unless you brace yourself! Mining it drops Stellarite Pieces '
                       '(#vyx:dark_t3) for Eternal Stella.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_forge_t3'},
             {'id': 'fa_forge_t4',
              'title': 'Hephaestus Forge • Tier 4',
              'subtitle': 'Channel massive essence reservoirs for master relics',
              'x': 15.0,
              'y': 0.0,
              'deps': ['fa_forge_t3'],
              'item': 'forbidden_arcanus:hephaestus_forge_tier_4',
              'icon': 'forbidden_arcanus:hephaestus_forge_tier_4',
              'shape': 'hexagon',
              'xp': 235,
              'reward': 'forbidden_arcanus:stellarite_piece*2 forbidden_arcanus:diamond_blacksmith_gavel',
              'desc': ['Ascend your Tier 3 Hephaestus Forge to Tier 4 by loading four Stellarite Pieces and four Runes onto pedestals, '
                       'shown in EMI, and strike it with a Diamond '
                       'or Reinforced Deorum Blacksmith Gavel.',
                       'Tier 4 dramatically increases maximum Aureal, Soul, and Blood storage—place '
                       'multiple Arcane Crystal Obelisks around the perimeter so Aureal regenerates '
                       'rapidly between rituals.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_forge_t4'},
             {'id': 'fa_forge_t5',
              'title': 'Hephaestus Forge • Tier 5',
              'subtitle': 'Reach the pinnacle of Hephaestus smithing',
              'x': 17.5,
              'y': 0.0,
              'deps': ['fa_forge_t4'],
              'item': 'forbidden_arcanus:hephaestus_forge_tier_5',
              'icon': 'forbidden_arcanus:hephaestus_forge_tier_5',
              'shape': 'hexagon',
              'size': 1.2,
              'xp': 300,
              'reward': 'forbidden_arcanus:stellarite_piece*4 '
                        'forbidden_arcanus:reinforced_deorum_blacksmith_gavel',
              'desc': ['Complete the Tier 5 ascension ritual (four Sculk Catalysts, two Dark Nether Stars, and two Dragon Scales at a Tier 4 Forge) to unlock the full majesty of the Hephaestus '
                       'Forge. Every single ritual, enhancer slot, and endgame relic in Forbidden & '
                       'Arcanus is now at your command.',
                       'Slot Forge Enhancers such as the Artisan Relic, Crimson Stone, and Elementarium '
                       'into the Forge GUI to apply ritual-specific bonuses from EMI previews. '
                       ''],
              'legacy': 'guide_thaumaturge_arcanus:fa_forge_t5'},
             {'id': 'fa_dark_nether_star',
              'title': 'Dark Nether Star',
              'subtitle': 'Craft a corrupted Nether Star from Obsidiansteel',
              'x': 20.0,
              'y': 0.0,
              'deps': ['fa_forge_t5'],
              'item': 'forbidden_arcanus:dark_nether_star',
              'icon': 'forbidden_arcanus:dark_nether_star',
              'shape': 'diamond',
              'xp': 360,
              'reward': 'forbidden_arcanus:dragon_scale*4 forbidden_arcanus:aureal_bottle*4',
              'desc': ['Craft a Dark Nether Star in a crafting grid from four Obsidiansteel Ingots and a Nether Star.',
                       "Dark Nether Stars power Forbidden & Arcanus's top-tier rituals and count as a Tier "
                       "4 Dark Magic catalyst (#vyx:dark_t4) in Vyx-Craft's endgame convergence."],
              'legacy': 'guide_thaumaturge_arcanus:fa_dark_nether_star'},
             {'id': 'fa_eternal_stella',
              'title': 'Eternal Stella (Unbreakable Gear!)',
              'subtitle': 'Make any weapon, tool, or armor piece indestructible forever',
              'x': 22.5,
              'y': 0.0,
              'deps': ['fa_dark_nether_star'],
              'item': 'forbidden_arcanus:eternal_stella',
              'icon': 'forbidden_arcanus:eternal_stella',
              'shape': 'octagon',
              'size': 1.3,
              'xp': 480,
              'reward': 'forbidden_arcanus:stellarite_piece*4 forbidden_arcanus:golden_dragon_scale*4',
              'desc': ['In Vyx-Craft, Eternal Stella is realm-gated to The Otherside! Craft it via the '
                       'main recipe using four Stellarite Pieces, two Tier 3 Dark Magic items '
                       '(#vyx:dark_t3), two Reinforced Echo Shards, and one Heart of the Deep.',
                       'Dark Magic Synergy Alternate: You can also craft an Eternal Stella from two '
                       'Occultism Iesnium Ingots, one Malum Malignant Pewter Ingot, two EvilCraft Dark '
                       'Power Gems, one Stellarite Piece, one Aureal Bottle, one Reinforced Echo Shard, '
                       'and one Heart of the Deep!',
                       'Apply Eternal Stella to any tool, Miner Lamp, or armor piece at a Smithing Table '
                       'or Anvil (check EMI) to imbue it with the Indestructible modifier—it will never '
                       'lose durability again!'],
              'legacy': 'guide_thaumaturge_arcanus:fa_eternal_stella'},
             {'id': 'fa_draco_weapons',
              'title': 'Draco Arcanus Chestplate & Arrows',
              'subtitle': 'Transmute dragon-scaled plate and craft Draco Arcanus Arrows',
              'x': 25.0,
              'y': 0.0,
              'deps': ['fa_eternal_stella'],
              'item': 'forbidden_arcanus:draco_arcanus_chestplate forbidden_arcanus:draco_arcanus_arrow*8',
              'icon': 'forbidden_arcanus:draco_arcanus_chestplate',
              'shape': 'diamond',
              'xp': 400,
              'reward': 'forbidden_arcanus:golden_dragon_scale*2 forbidden_arcanus:draco_arcanus_arrow*8',
              'desc': ['Run the Tier 2 Hephaestus Forge ritual to transmute a Netherite Chestplate with four Dragon Scales and three Obsidiansteel Ingots into a Draco Arcanus Chestplate, and craft '
                       'Draco Arcanus Arrows from four arrows and a Dragon Breath.',
                       'Apply an Eternal Stella to your Draco Arcanus plate so it never breaks during '
                       'Enderscape and Stellaris expeditions.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_draco_weapons'},
             {'id': 'fa_draco_armor',
              'title': 'Draco Arcanus Armor Capstone',
              'subtitle': 'Don dragon-scaled arcane plate of supreme resilience',
              'x': 27.5,
              'y': 0.0,
              'deps': ['fa_draco_weapons'],
              'item': 'forbidden_arcanus:draco_arcanus_chestplate forbidden_arcanus:draco_arcanus_helmet',
              'icon': 'forbidden_arcanus:draco_arcanus_chestplate',
              'shape': 'octagon',
              'size': 1.3,
              'xp': 500,
              'reward': 'forbidden_arcanus:draco_arcanus_leggings forbidden_arcanus:draco_arcanus_boots',
              'desc': ['Transmute Netherite armor at a Tier 2 Hephaestus Forge with Dragon Scales and '
                       'Obsidiansteel Ingots to crown your Forbidden & Arcanus mastery.',
                       'Together with Eternal Stella, this armor turns '
                       'you into an indestructible arcane juggernaut ready for Cataclysm titans and the '
                       'Chaos Guardian.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_draco_armor'},
             {'id': 'fa_edelwood_utrem',
              'title': 'Edelwood & Utrem Jars',
              'subtitle': 'Tap dark Edelwood trees and craft modular fluid jars',
              'x': 2.5,
              'y': 2.5,
              'deps': ['fa_deorum_ingot'],
              'item': 'forbidden_arcanus:utrem_jar forbidden_arcanus:edelwood_bucket',
              'icon': 'forbidden_arcanus:utrem_jar',
              'shape': 'circle',
              'xp': 60,
              'reward': 'forbidden_arcanus:edelwood_planks*16 forbidden_arcanus:edelwood_oil*2',
              'desc': ['Locate gnarled Edelwood trees in dark forests (or grow Edelwood saplings) to '
                       'harvest Edelwood Planks and Edelwood Oil, and craft Edelwood Buckets that can safely hold '
                       'lava and water!',
                       'Vyx-Craft Recipe Fix: Craft Utrem Jars using one Edelwood Plank centered above '
                       'five colorless glass blocks (leaving the top corners and center empty). '
                       'Right-click a Utrem Jar with a Soul to store it inside as a decorative vessel. '
                       ''],
              'legacy': 'guide_thaumaturge_arcanus:fa_edelwood_utrem'},
             {'id': 'fa_soul_extractor',
              'title': 'Soul Extractor & Corrupted Souls',
              'subtitle': 'Draw souls from Soul Sand to power your Hephaestus Forge',
              'x': 5.0,
              'y': 2.5,
              'deps': ['fa_pedestals_aureal'],
              'item': 'forbidden_arcanus:soul_extractor forbidden_arcanus:soul',
              'icon': 'forbidden_arcanus:soul_extractor',
              'shape': 'square',
              'xp': 85,
              'reward': 'forbidden_arcanus:corrupt_soul*2 minecraft:soul_sand*16',
              'desc': ['Craft a Soul Extractor using Malum Refined Soulstone, quartz, Nether Bricks, and a Utrem Jar (press R in EMI for the exact recipe), then hold right-click on Soul Sand blocks to extract trapped Souls (turning the block into Soulless Sand).',
                       'Forge rituals spend Souls as essence, or right-click Souls '
                       'directly into your Hephaestus Forge to fill its Soul essence gauge for high-tier '
                       'rituals.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_soul_extractor'},
             {'id': 'fa_clibano_smelter',
              'title': 'Clibano Furnace & Obsidiansteel',
              'subtitle': 'Build the 3x3 Clibano smelter for arcane alloys',
              'x': 7.5,
              'y': 2.5,
              'deps': ['fa_forge_t1'],
              'item': 'forbidden_arcanus:clibano_core forbidden_arcanus:obsidiansteel_ingot*2',
              'icon': 'forbidden_arcanus:clibano_core',
              'shape': 'square',
              'xp': 120,
              'reward': 'forbidden_arcanus:obsidiansteel_ingot*2 '
                        'forbidden_arcanus:polished_darkstone_bricks*16',
              'desc': ['Build a 3x3x3 Clibano multiblock from Polished Darkstone, Polished Darkstone '
                       'Bricks, and a Clibano Core in the front center, then right-click the Core with '
                       'Mundabitur Dust to ignite the soul-fueled smelter.',
                       'Combust copper, an Artisan Relic, obsidian, and raw iron inside the Clibano (boosted with Souls or '
                       'Enchanted Souls for double speed and special recipes) to cast Obsidiansteel '
                       'Ingots.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_clibano_smelter'},
             {'id': 'fa_obsidian_skull',
              'title': 'Obsidian Skull',
              'subtitle': 'Carry passive fire protection in your pocket',
              'x': 10.0,
              'y': 2.5,
              'deps': ['fa_clibano_smelter'],
              'item': 'forbidden_arcanus:obsidian_skull',
              'icon': 'forbidden_arcanus:obsidian_skull',
              'shape': 'diamond',
              'xp': 155,
              'reward': 'forbidden_arcanus:obsidiansteel_ingot*4 minecraft:magma_cream*4',
              'desc': ['Craft an Obsidian Skull using Obsidiansteel and a Skeleton Skull. Simply carrying '
                       'it in your inventory grants automatic Fire Resistance whenever you touch flames or '
                       'lava.',
                       'Keep spare Obsidiansteel on hand to repair or craft a fresh skull before extended '
                       'Nether or Ignis boss battles.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_obsidian_skull'},
             {'id': 'fa_spectral_eye',
              'title': 'Spectral Eye Amulet',
              'subtitle': 'Highlight hidden monsters and bosses through solid stone',
              'x': 12.5,
              'y': 2.5,
              'deps': ['fa_forge_t3'],
              'item': 'forbidden_arcanus:spectral_eye_amulet',
              'icon': 'forbidden_arcanus:spectral_eye_amulet',
              'shape': 'circle',
              'xp': 180,
              'reward': 'forbidden_arcanus:ender_pearl_fragment*8 forbidden_arcanus:deorum_ingot*4',
              'desc': ['Craft the Spectral Eye Amulet from deorum ingots, string, an ender eye, and a nether star. While active in '
                       'your inventory or Accessories slot, every creature within range glows with a Spectral '
                       'outline visible through walls and ceilings.',
                       'Right-click the amulet to toggle it off whenever you want a clean screen around '
                       'your base, and flick it on when raiding Cataclysm dungeons or Otherside ruins.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_spectral_eye'},
             {'id': 'fa_quantum_catcher',
              'title': 'Quantum Catcher',
              'subtitle': 'Pocket any friendly or hostile creature on demand',
              'x': 15.0,
              'y': 2.5,
              'deps': ['fa_forge_t4'],
              'item': 'forbidden_arcanus:quantum_catcher',
              'icon': 'forbidden_arcanus:quantum_catcher',
              'shape': 'diamond',
              'xp': 230,
              'reward': 'forbidden_arcanus:quantum_catcher forbidden_arcanus:quantum_core',
              'desc': ['Craft a Quantum Core and infuse it at your Hephaestus Forge into a Quantum '
                       'Catcher. Right-click nearly any non-boss mob to fold it cleanly into pocket '
                       'space—complete with its trades, gear, and NBT traits.',
                       'Use Quantum Catchers to relocate maxed-out Villagers, rare pets, or hostile farm '
                       'mobs cleanly across portals without lead ropes or minecarts.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_quantum_catcher'},
             {'id': 'fa_black_hole',
              'title': 'Dark Matter & Black Hole Ritual',
              'subtitle': 'Spawn a miniature singularity that devours junk into XP',
              'x': 17.5,
              'y': 2.5,
              'deps': ['fa_forge_t5'],
              'item': 'forbidden_arcanus:dark_matter forbidden_arcanus:corrupti_dust',
              'icon': 'forbidden_arcanus:dark_matter',
              'shape': 'hexagon',
              'xp': 285,
              'reward': 'forbidden_arcanus:xpetrified_orb*4 forbidden_arcanus:dark_matter*1',
              'desc': ['Smelt an Edelwood Log into Dark Matter and pair it with Corrupti Dust. '
                       'Drop one Dark Matter and one Corrupti Dust together on the ground—away from chests '
                       'you love!—to trigger an in-world Black Hole.',
                       'The hovering Black Hole vacuums up loose items tossed near it and converts massive '
                       'volumes of junk into solid XPetrified Orbs (breaking them yields bursts of '
                       'experience). Keep a safe perimeter when feeding it!'],
              'legacy': 'guide_thaumaturge_arcanus:fa_black_hole'},
             {'id': 'fa_enhancers',
              'title': 'Forge Enhancers & Relics',
              'subtitle': 'Slot Elementarium and Artisan Relics into your Forge',
              'x': 20.0,
              'y': 2.5,
              'deps': ['fa_black_hole'],
              'item': 'forbidden_arcanus:artisan_relic forbidden_arcanus:elementarium',
              'icon': 'forbidden_arcanus:elementarium',
              'shape': 'diamond',
              'xp': 325,
              'reward': 'forbidden_arcanus:crimson_stone forbidden_arcanus:divine_pact',
              'desc': ['Find Forge Enhancers in loot chests, including the Artisan Relic, Elementarium, '
                       'Crimson Stone, and Divine Pact—and place them into the dedicated enhancer slots '
                       'inside your Hephaestus Forge UI.',
                       'Enhancers socketed into the Forge apply ritual-specific bonuses that can cut essence costs. '
                       ''],
              'legacy': 'guide_thaumaturge_arcanus:fa_enhancers'},
             {'id': 'fa_essence_jar',
              'title': 'Essence Utrem Jars',
              'subtitle': 'Store concentrated Aureal, Blood, Souls, and XP beside your Forge',
              'x': 2.5,
              'y': 5.0,
              'deps': ['fa_edelwood_utrem'],
              'item': 'forbidden_arcanus:essence_utrem_jar',
              'icon': 'forbidden_arcanus:essence_utrem_jar',
              'shape': 'circle',
              'xp': 80,
              'reward': 'forbidden_arcanus:aureal_bottle*2 forbidden_arcanus:utrem_jar*2',
              'desc': ['Upgrade an Utrem Jar into an Essence Utrem Jar to hold liquid Aureal, Blood, '
                       'Souls, or Experience cleanly on your workshop floor.',
                       'Keep pre-filled Essence Utrem Jars beside your Hephaestus Forge so you can refill '
                       'every gauge in seconds before launching expensive Tier 4 and Tier 5 rituals.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_essence_jar'},
             {'id': 'fa_blood_tube',
              'title': 'Blood Test Tube & Corrupti Dust',
              'subtitle': 'Fill Forge blood meters on every mob kill',
              'x': 5.0,
              'y': 5.0,
              'deps': ['fa_soul_extractor'],
              'item': 'forbidden_arcanus:blood_test_tube forbidden_arcanus:corrupti_dust*2',
              'icon': 'forbidden_arcanus:blood_test_tube',
              'shape': 'circle',
              'xp': 95,
              'reward': 'forbidden_arcanus:test_tube*2 forbidden_arcanus:corrupti_dust*2',
              'desc': ['Craft a Test Tube and carry it in your hotbar or inventory while fighting '
                       'mobs—every kill automatically fills it into a Blood Test Tube. Right-click the '
                       'filled tube into your Hephaestus Forge to top off its Blood tank.',
                       'Pair this with Corrupti Dust (uses Graveyard Corruption instead of Nether Wart — '
                       'press R in EMI for the exact recipe) to prepare for Dark Matter and Corrupt Soul '
                       'rituals.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_blood_tube'},
             {'id': 'fa_prism_modifiers',
              'title': 'Arcane Prisms & Tool Modifiers',
              'subtitle': 'Imbue tools with Smelter, Sea, and Terrastomp powers',
              'x': 7.5,
              'y': 5.0,
              'deps': ['fa_clibano_smelter'],
              'item': 'forbidden_arcanus:smelter_prism forbidden_arcanus:apply_modifier_smithing_template',
              'icon': 'forbidden_arcanus:smelter_prism',
              'shape': 'square',
              'xp': 140,
              'reward': 'forbidden_arcanus:sea_prism forbidden_arcanus:terrastomp_prism',
              'desc': ['Craft specialized modifier prisms—such as the Smelter Prism (auto-smelts mined '
                       'ores), Sea Prism (boosts underwater mining), or Terrastomp Prism (clears '
                       'terrain)—alongside an Apply Modifier Smithing Template.',
                       'Combine the template, your chosen tool, and the prism at a Smithing Table to '
                       'permanently enhance your favorite pickaxe or weapon without consuming enchantment '
                       'slots.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_prism_modifiers'},
             {'id': 'fa_mortem_armor',
              'title': 'Refined Dragon Scales',
              'subtitle': 'Refine Dragon Scales with Deorum and crystal dust for Hephaestus armor rituals',
              'x': 10.0,
              'y': 5.0,
              'deps': ['fa_obsidian_skull'],
              'item': 'forbidden_arcanus:golden_dragon_scale forbidden_arcanus:silver_dragon_scale',
              'icon': 'forbidden_arcanus:golden_dragon_scale',
              'shape': 'square',
              'xp': 175,
              'reward': 'forbidden_arcanus:aquatic_dragon_scale*2 forbidden_arcanus:obsidiansteel_ingot*4',
              'desc': ['Refine Dragon Scales into Golden Dragon Scales with four Deorum Ingots, and into Silver Dragon Scales with four Arcane Crystal Dust and four iron ingots '
                       'to prepare for late-game Hephaestus Forge '
                       'transmutations.',
                       'Combine them with Aquatic Dragon Scales when forging Tyr and Draco Arcanus endgame '
                       'armor sets.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_mortem_armor'},
             {'id': 'fa_boss_catcher',
              'title': 'Boss Catcher',
              'subtitle': 'Upgrade quantum containment for heavyweight monsters',
              'x': 15.0,
              'y': 5.0,
              'deps': ['fa_quantum_catcher'],
              'item': 'forbidden_arcanus:boss_catcher',
              'icon': 'forbidden_arcanus:boss_catcher',
              'shape': 'diamond',
              'xp': 280,
              'reward': 'forbidden_arcanus:quantum_injector forbidden_arcanus:aureal_wardstone',
              'desc': ['Upgrade your Quantum Catcher at a Tier 4 Hephaestus Forge with a Nether Star and three Stellarite Pieces to '
                       'construct the Boss Catcher, designed for relocating massive '
                       'heavy entities that defy ordinary containment.',
                       'Keep it for boss-tier captures that ordinary Quantum Catchers refuse. '
                       ''],
              'legacy': 'guide_thaumaturge_arcanus:fa_boss_catcher'},
             {'id': 'fa_tyr_armor',
              'title': 'Armor of Tyr',
              'subtitle': 'Forge legendary Golden Dragon Scale battle armor',
              'x': 17.5,
              'y': 5.0,
              'deps': ['fa_black_hole'],
              'item': 'forbidden_arcanus:tyr_chestplate forbidden_arcanus:tyr_helmet',
              'icon': 'forbidden_arcanus:tyr_chestplate',
              'shape': 'octagon',
              'size': 1.2,
              'xp': 420,
              'reward': 'forbidden_arcanus:tyr_leggings forbidden_arcanus:tyr_boots',
              'desc': ['Transmute Draco Arcanus armor pieces at a Tier 4 Hephaestus Forge with Aquatic and Golden Dragon Scales '
                       'to craft the legendary Armor of Tyr.',
                       'With colossal armor toughness, high enchantability, and full compatibility with '
                       'Eternal Stella indestructibility, Tyr Armor rivals Draco Arcanus as one of the '
                       'strongest magical plate sets in Vyx-Craft.'],
              'legacy': 'guide_thaumaturge_arcanus:fa_tyr_armor'}]}]
