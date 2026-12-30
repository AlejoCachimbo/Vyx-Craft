"""Branching FTB Quest trees for Relics, Artifacts, and Ice and Fire (with mythic creatures side wing)."""

TREES = [{'slug': 'relics',
  'group': 'rpg',
  'title': 'Relics & Jewelry • Leveled Relics & Gem Bands',
  'icon': 'relics:relic_experience_bottle',
  'quests': [{'id': 'ra_tome',
              'title': 'Eccentric Tome & Accessories Mastery',
              'subtitle': 'Consolidate mod guidebooks and open your Accessories loadout slots',
              'x': 0.0,
              'y': 0.0,
              'deps': [],
              'item': 'eccentrictome:tome',
              'icon': 'eccentrictome:tome',
              'reward': 'minecraft:book*4 minecraft:leather*4',
              'xp': 30,
              'shape': 'hexagon',
              'desc': ['Craft an Eccentric Tome from a Book and Sticks, then combine it in any crafting '
                       'grid with mod manuals (such as the Bestiary, Field Guide, or Mythical Guide Book) '
                       'to fold an entire library into one inventory slot. Right-click to pick a manual, '
                       'or punch the air to revert back to the Tome.',
                       'Open your Accessories button in your inventory screen to inspect your '
                       'dedicated Necklace, Ring, Belt, Back, Head, Hands, and Feet slots. Relics, '
                       'Artifacts, and RPG Jewelry stack alongside armor and enchants to define your true '
                       'Vyx-Craft build.'],
              'legacy': 'guide_relics_artifacts:ra_tome'},
             {'id': 'ra_relic_xp',
              'title': 'Relic Research & Leveling',
              'subtitle': 'Level Relics, reroll stat grades, and unlock hidden abilities',
              'x': 2.5,
              'y': 0.0,
              'deps': ['ra_tome'],
              'item': 'relics:relic_experience_bottle',
              'icon': 'relics:relic_experience_bottle',
              'reward': 'relics:relic_experience_bottle*4 minecraft:experience_bottle*8',
              'xp': 55,
              'shape': 'hexagon',
              'desc': ['Relics discovered in dungeon, village, nether, and end chests begin at Level 0 '
                       'with randomly rolled stat quality. Hold a Relic and open its Research screen '
                       '(check your Relics keybind or inspect it at a research table) to uncover abilities '
                       'and spend points earned by actually using the Relic.',
                       'Drink or apply Relic Experience Bottles alongside normal XP levels to accelerate '
                       'leveling, reroll low-star stats until a Relic reaches Flawless 5-star quality, and '
                       'reset points whenever you want to focus on a stronger ability branch.'],
              'legacy': 'guide_relics_artifacts:ra_relic_xp'},
             {'id': 'ra_ring_sins',
              'title': 'Ring of the Seven Deadly Sins',
              'subtitle': 'Brave the high-risk cursed Relic that reshapes your entire run',
              'x': 5.0,
              'y': 0.0,
              'deps': ['ra_relic_xp'],
              'item': 'relics:ring_of_the_seven_deadly_sins',
              'icon': 'relics:ring_of_the_seven_deadly_sins',
              'reward': 'relics:relic_experience_bottle*6 minecraft:gold_ingot*8',
              'xp': 150,
              'shape': 'diamond',
              'desc': ["The Ring of the Seven Deadly Sins is one of Relics' rarest and most consequential "
                       'treasures. Wearing it awakens seven deadly aspects — rewarding aggressive combat, '
                       'greed, and survival discipline while imposing dramatic drawbacks on careless '
                       'adventurers.',
                       'Before committing it to a permanent ring slot, prepare defensive Artifacts like '
                       'Crystal Heart and Obsidian Skull and stock Relic Experience Bottles so you can '
                       'rapidly level its beneficial abilities to outweigh its curses.'],
              'legacy': 'guide_relics_artifacts:ra_ring_sins'},
             {'id': 'ra_gem_veins',
              'title': 'Gem Veins & Precious Stones',
              'subtitle': 'Mine Overworld and Deepslate Gem Veins for RPG Jewelry crafting',
              'x': 7.5,
              'y': 0.0,
              'deps': ['ra_ring_sins'],
              'item': 'jewelry:gem_vein',
              'icon': 'jewelry:gem_vein',
              'reward': 'jewelry:ruby*2 jewelry:sapphire*2',
              'xp': 115,
              'shape': 'square',
              'desc': ['Keep a Silk Touch or Fortune pickaxe ready when caving: Gem Veins and Deepslate '
                       'Gem Veins yield six specialized gemstones — Ruby, Sapphire, Topaz, Tanzanite, '
                       'Jade, and Citrine — that power RPG Series Jewelry.',
                       'Unlike ordinary decorative gems, each Jewelry stone maps directly to combat and '
                       'spellcasting attributes, making Gem Veins one of the highest-value mining targets '
                       'for both martial warriors and spellcasters.'],
              'legacy': 'guide_relics_artifacts:ra_gem_veins'},
             {'id': 'ra_jewelers_kit',
              'title': "Jeweler's Kit & Socket Crafting",
              'subtitle': "Set up a Jeweler's Kit to forge attribute-boosting Rings & Necklaces",
              'x': 10.0,
              'y': 0.0,
              'deps': ['ra_gem_veins'],
              'item': 'jewelry:jewelers_kit',
              'icon': 'jewelry:jewelers_kit',
              'reward': 'jewelry:topaz*2 jewelry:jade*2',
              'xp': 140,
              'shape': 'hexagon',
              'desc': ["Craft and place a Jeweler's Kit — it also serves as a villager workstation for the "
                       'Jeweler profession, letting you trade Emeralds for cut gems, starter bands, and '
                       'unique accessory upgrades.',
                       'Use your crafting bench and Smithing Table alongside cut gems to mount Rubies, '
                       'Sapphires, Topaz, Tanzanite, Jade, and Citrine into Gold and Netherite Rings and '
                       'Necklaces tailored to your exact class build.'],
              'legacy': 'guide_relics_artifacts:ra_jewelers_kit'},
             {'id': 'ra_curio_apex',
              'title': 'Full Endgame Accessories Loadout',
              'subtitle': 'Harmonize Flawless Relics, Artifacts, and Unique Jewelry for raid bosses',
              'x': 12.5,
              'y': 0.0,
              'deps': ['ra_jewelers_kit'],
              'item': 'jewelry:unique_spell_ring',
              'icon': 'jewelry:unique_spell_ring',
              'reward': 'relics:relic_experience_bottle*12 minecraft:netherite_scrap*4',
              'xp': 350,
              'shape': 'hexagon',
              'desc': ['An apex Vyx-Craft loadout fills every Accessories slot with purpose: pair a '
                       'Flawless-rolled combat Relic and mobility Relic with synergistic Artifacts (such '
                       'as Crystal Heart, Vampiric Glove, and Cross Necklace) and top-tier Unique Jewelry.',
                       'Claim a Unique Ring or Necklace from high-tier dungeon loot, boss chests, or '
                       'Jeweler progression to push your Spell Power, Crit Rate, Attack Damage, or Tank '
                       'mitigation past vanilla ceilings for endgame Cataclysm and Dragonsteel raids.'],
              'legacy': 'guide_relics_artifacts:ra_curio_apex'},
             {'id': 'ra_roller_skate',
              'title': 'Roller Skate Momentum',
              'subtitle': 'Build runaway ground speed and carve across open terrain',
              'x': 2.5,
              'y': -2.5,
              'deps': ['ra_relic_xp'],
              'item': 'relics:roller_skate',
              'icon': 'relics:roller_skate',
              'reward': 'relics:relic_experience_bottle*2 minecraft:sugar*8',
              'xp': 70,
              'shape': 'square',
              'desc': ['Equip the Roller Skate in your Feet Accessories slot and sprint continuously to build '
                       'escalating momentum. As your skating speed climbs, you glide effortlessly across '
                       'highways, plains, and frozen rivers while earning Relic XP every second in motion.',
                       'Leveling its skating ability increases top velocity and inertia retention, making '
                       'it one of the fastest early-game ways to scout distant villages, dragon roosts, '
                       'and structures without burning rockets.'],
              'legacy': 'guide_relics_artifacts:ra_roller_skate'},
             {'id': 'ra_springy_boot',
              'title': 'Springy Boot Acrobatics',
              'subtitle': 'Bounce off cliffs and convert falls into sky-high leaps',
              'x': 0.0,
              'y': -2.5,
              'deps': ['ra_roller_skate'],
              'item': 'relics:springy_boot',
              'icon': 'relics:springy_boot',
              'reward': 'relics:relic_experience_bottle*2 minecraft:slime_ball*8',
              'xp': 85,
              'shape': 'circle',
              'desc': ['Slip on the Springy Boot to turn every landing into kinetic rebound. Instead of '
                       'shattering your ankles in deep caves or shattered savannas, you ricochet upward '
                       'and clear ledges that normally demand pillaring.',
                       'Practice chaining bounce timing on steep mountain faces and invest Relic XP into '
                       'its elasticity stats to scale towers, dungeon walls, and ravine rims with playful '
                       'agility.'],
              'legacy': 'guide_relics_artifacts:ra_springy_boot'},
             {'id': 'ra_cut_glass_boot',
              'title': 'Cut Glass Boot',
              'subtitle': 'Channel razor-edged crystal footwear for high-tempo skirmishes',
              'x': 5.0,
              'y': -2.5,
              'deps': ['ra_roller_skate'],
              'item': 'relics:cut_glass_boot',
              'icon': 'relics:cut_glass_boot',
              'reward': 'relics:relic_experience_bottle*3 minecraft:amethyst_shard*8',
              'xp': 100,
              'shape': 'circle',
              'desc': ['The Cut Glass Boot blends fragile beauty with lethal footwork, letting agile '
                       'fighters weave through crowded monster waves while leaving crystalline hazards '
                       'behind.',
                       'Research its abilities early and pair it with high-mobility weapons or melee '
                       'gauntlets so you stay constantly on the offensive without taking direct hits.'],
              'legacy': 'guide_relics_artifacts:ra_cut_glass_boot'},
             {'id': 'ra_kinetic_belt',
              'title': 'Kinetic Belt Propulsion',
              'subtitle': 'Harness stored kinetic energy for explosive dashes and bursts',
              'x': 7.5,
              'y': -2.5,
              'deps': ['ra_cut_glass_boot'],
              'item': 'relics:kinetic_belt',
              'icon': 'relics:kinetic_belt',
              'reward': 'relics:relic_experience_bottle*3 minecraft:redstone*16',
              'xp': 120,
              'shape': 'circle',
              'desc': ['Strap on the Kinetic Belt to store and unleash bursts of forward momentum in the '
                       'heat of battle. A crisp dash lets you sidestep boss telegraphs, cross lava gaps, '
                       'or close the distance on ranged spellcasters.',
                       'As you upgrade its capacity and cooldown through the Relics research screen, the '
                       "Kinetic Belt becomes a staple combat-evasion tool alongside Iron's Spells or "
                       'Spartan melee weapons.'],
              'legacy': 'guide_relics_artifacts:ra_kinetic_belt'},
             {'id': 'ra_rider_flute',
              'title': 'Rider Flute & Mounted Calling',
              'subtitle': 'Bind, store, and summon your favorite steed on a single note',
              'x': 10.0,
              'y': -2.5,
              'deps': ['ra_kinetic_belt'],
              'item': 'relics:rider_flute',
              'icon': 'relics:rider_flute',
              'reward': 'relics:relic_experience_bottle*3 minecraft:saddle',
              'xp': 135,
              'shape': 'circle',
              'desc': ['The Rider Flute turns any tamed mount into a pocket companion. Capture your horse, '
                       'camel, or modded beast into the flute and blow a melody whenever you step out of a '
                       'cave or Waystone to summon it straight beneath you.',
                       "Upgrade the Rider Flute's abilities to enhance mount vitality and summon "
                       'convenience — ideal for co-op expeditions where keeping horses alive across rivers '
                       'and cliffs is otherwise a headache.'],
              'legacy': 'guide_relics_artifacts:ra_rider_flute'},
             {'id': 'ra_chorus_staff',
              'title': 'Chorus Staff Blinking',
              'subtitle': 'Fold End-born space to warp across chasms and dodge lethal hits',
              'x': 12.5,
              'y': -2.5,
              'deps': ['ra_rider_flute'],
              'item': 'relics:chorus_staff',
              'icon': 'relics:chorus_staff',
              'reward': 'relics:relic_experience_bottle*5 minecraft:chorus_fruit*12',
              'xp': 175,
              'shape': 'diamond',
              'desc': ['Discovered in End treasure vaults, the Chorus Staff bends spatial distance with '
                       'targeted teleportation — letting you blink onto floating End ships, escape '
                       'cornered dungeon ambushes, or reposition mid-boss fight.',
                       'Pour Relic Experience Bottles into extending blink range and trimming cooldowns so '
                       'you always have an instant escape button ready in The End and Outer Realms.'],
              'legacy': 'guide_relics_artifacts:ra_chorus_staff'},
             {'id': 'ra_hunting_belt',
              'title': 'Hunting Belt & Beast Mastery',
              'subtitle': 'Expand utility storage and empower tamed allies in the wild',
              'x': 2.5,
              'y': -5.0,
              'deps': ['ra_roller_skate'],
              'item': 'relics:hunting_belt',
              'icon': 'relics:hunting_belt',
              'reward': 'relics:pet_bone*2 relics:relic_experience_bottle*2',
              'xp': 80,
              'shape': 'square',
              'desc': ["The Hunting Belt is a frontier ranger's dream: it bolsters your prowess against "
                       'beasts and synergizes with tamed wolves, pets, and hunting companions while '
                       'keeping gear ready at your waist.',
                       'Bring your pack into wooded biomes and twilight thickets to level the belt '
                       'naturally through combat, and toss the rewarded Pet Bones to keep your loyal '
                       'allies energized.'],
              'legacy': 'guide_relics_artifacts:ra_hunting_belt'},
             {'id': 'ra_jellyfish_necklace',
              'title': 'Jellyfish Necklace',
              'subtitle': 'Channel abyssal shockwaves and dominate underwater ruins',
              'x': 0.0,
              'y': -5.0,
              'deps': ['ra_hunting_belt'],
              'item': 'relics:jellyfish_necklace',
              'icon': 'relics:jellyfish_necklace',
              'reward': 'relics:relic_experience_bottle*3 minecraft:prismarine_crystals*8',
              'xp': 95,
              'shape': 'circle',
              'desc': ['Plucked from ocean monuments and sunken shipwrecks, the Jellyfish Necklace turns '
                       'water from an obstacle into your home turf — surging your aquatic mobility while '
                       'shocking attackers who get too close.',
                       'Pair it with Artifacts Flippers or Tide Guardian Armor when diving into '
                       "Aquamirae's Ice Maze or hunting Ice & Fire Sea Serpents."],
              'legacy': 'guide_relics_artifacts:ra_jellyfish_necklace'},
             {'id': 'ra_reflective_necklace',
              'title': 'Reflective Necklace',
              'subtitle': 'Absorb punishment and bounce devastating counter-bursts back',
              'x': 5.0,
              'y': -5.0,
              'deps': ['ra_hunting_belt'],
              'item': 'relics:reflective_necklace',
              'icon': 'relics:reflective_necklace',
              'reward': 'relics:relic_experience_bottle*3 minecraft:blaze_powder*6',
              'xp': 115,
              'shape': 'circle',
              'desc': ['Forged for frontline bruisers and tanks, the Reflective Necklace charges up as you '
                       'endure incoming blows and reflects punishing retaliatory force right back into the '
                       "attacker's face.",
                       'Invest Relic skill points into its reflection ratio and charge threshold so heavy '
                       'boss slams become free counter-damage for your party.'],
              'legacy': 'guide_relics_artifacts:ra_reflective_necklace'},
             {'id': 'ra_shield_retaliation',
              'title': 'Shield of Retaliation',
              'subtitle': 'Turn stalwart blocks into crushing offensive reprisals',
              'x': 7.5,
              'y': -5.0,
              'deps': ['ra_reflective_necklace'],
              'item': 'relics:shield_of_retaliation',
              'icon': 'relics:shield_of_retaliation',
              'reward': 'relics:relic_experience_bottle*4 minecraft:iron_block*2',
              'xp': 140,
              'shape': 'circle',
              'desc': ['The Shield of Retaliation rewards disciplined blocking: weather enemy strikes '
                       'behind its bulwark to prime powerful counterattacks that punish bosses and elite '
                       'L2Hostility champions.',
                       'Level its defensive scaling alongside tank-oriented Jewelry or Vampiric Glove to '
                       'anchor your co-op squad in tight dungeon hallways.'],
              'legacy': 'guide_relics_artifacts:ra_shield_retaliation'},
             {'id': 'ra_midnight_mantle',
              'title': 'Midnight Mantle',
              'subtitle': 'Draw lunar phase strength and stalk the dark under moonlit skies',
              'x': 10.0,
              'y': -5.0,
              'deps': ['ra_shield_retaliation'],
              'item': 'relics:midnight_mantle',
              'icon': 'relics:midnight_mantle',
              'reward': 'relics:relic_experience_bottle*4 minecraft:phantom_membrane*4',
              'xp': 165,
              'shape': 'circle',
              'desc': ['Woven from shadow and starlight, the Midnight Mantle shifts its resonance with the '
                       'phases of the moon — granting eerie stealth, nocturnal edge, and potent night-time '
                       'buffs between New Moon and Full Moon.',
                       'Wear it when hunting Born in Chaos stalkers or raiding midnight towers; leveling '
                       'its abilities deepens both its shadow veil and nocturnal combat output.'],
              'legacy': 'guide_relics_artifacts:ra_midnight_mantle'},
             {'id': 'ra_sphere_sacrifice',
              'title': 'Sphere of Self-Sacrifice',
              'subtitle': 'Trade vitality for overwhelming arcane bursts and desperate saves',
              'x': 12.5,
              'y': -5.0,
              'deps': ['ra_midnight_mantle'],
              'item': 'relics:sphere_of_self_sacrifice',
              'icon': 'relics:sphere_of_self_sacrifice',
              'reward': 'relics:relic_experience_bottle*6 minecraft:ghast_tear*4',
              'xp': 210,
              'shape': 'diamond',
              'desc': ['The Sphere of Self-Sacrifice embodies ultimate risk-reward mastery: channel your '
                       'own life force into escalating charge stages to unleash extraordinary power when a '
                       'raid hangs by a thread.',
                       'Combine it with healing Jewelry, Vampiric Glove, or regeneration foods so you can '
                       'safely fuel its stages and recover immediately after unleashing its peak effect.'],
              'legacy': 'guide_relics_artifacts:ra_sphere_sacrifice'},
             {'id': 'ra_leafy_mantle',
              'title': 'Leafy Mantle & Camouflage',
              'subtitle': 'Melt into dense foliage and regenerate beneath forest canopies',
              'x': 2.5,
              'y': -7.5,
              'deps': ['ra_hunting_belt'],
              'item': 'relics:leafy_mantle',
              'icon': 'relics:leafy_mantle',
              'reward': 'relics:relic_experience_bottle*2 minecraft:moss_block*8',
              'xp': 85,
              'shape': 'square',
              'desc': ['Drape the Leafy Mantle over your shoulders when venturing into jungles, taigas, '
                       'and the Twilight Forest. Blending into living leaves lets you slip past patrolling '
                       'monsters and recover safely in natural cover.',
                       'Level its woodland abilities to sharpen your stealth radius and turn dense forest '
                       'biomes into forgiving ambush arenas for bow and spell builds.'],
              'legacy': 'guide_relics_artifacts:ra_leafy_mantle'},
             {'id': 'ra_chef_piglin',
              'title': 'Chef Hat & Piglin Mask',
              'subtitle': 'Boost camp cooking and strike shrewd Nether bargains',
              'x': 0.0,
              'y': -7.5,
              'deps': ['ra_leafy_mantle'],
              'item': 'relics:chef_hat',
              'icon': 'relics:chef_hat',
              'reward': 'relics:piglin_mask relics:cooked_meatball*4',
              'xp': 95,
              'shape': 'circle',
              'desc': ['Not every Relic is forged for bloodshed: the Chef Hat elevates culinary crafting '
                       "and turns hearty camp meals (like Relics' own Meatballs and Farmer's Delight "
                       'feasts) into superior exploration rations.',
                       'Pair it with the rewarded Piglin Mask when entering Nether Bastions so Piglins '
                       'treat you with deference and reward your gold bartering with richer, luckier '
                       'hauls.'],
              'legacy': 'guide_relics_artifacts:ra_chef_piglin'},
             {'id': 'ra_ghostly_mantle',
              'title': 'Ghostly Mantle',
              'subtitle': 'Phase like a wraith to evade danger and slip out of traps',
              'x': 5.0,
              'y': -7.5,
              'deps': ['ra_leafy_mantle'],
              'item': 'relics:ghostly_mantle',
              'icon': 'relics:ghostly_mantle',
              'reward': 'relics:relic_experience_bottle*3 minecraft:soul_lantern*2',
              'xp': 115,
              'shape': 'circle',
              'desc': ['The Ghostly Mantle shrouds its wearer in spectral mist, letting you bypass '
                       'dangerous encounters, shake pursuers, and reposition cleanly when ambushed by '
                       'dungeon spawners.',
                       'Upgrade its spectral duration and recovery rate to turn fatal corner traps in '
                       'Ancient Cities and Dread Mausoleums into effortless escapes.'],
              'legacy': 'guide_relics_artifacts:ra_ghostly_mantle'},
             {'id': 'ra_astral_satchel',
              'title': 'Astral Satchel',
              'subtitle': 'Tap into extradimensional storage right from your side',
              'x': 7.5,
              'y': -7.5,
              'deps': ['ra_ghostly_mantle'],
              'item': 'relics:astral_satchel',
              'icon': 'relics:astral_satchel',
              'reward': 'relics:relic_experience_bottle*4 minecraft:ender_chest',
              'xp': 145,
              'shape': 'circle',
              'desc': ['The Astral Satchel links directly to arcane storage space, keeping critical tools, '
                       'spare potions, and loot safe even when you are thousands of blocks from your ME '
                       'network or base camp.',
                       'Level its astral features to streamline field sorting and complement your '
                       'Sophisticated Backpacks on multi-dimension raid chains.'],
              'legacy': 'guide_relics_artifacts:ra_astral_satchel'},
             {'id': 'ra_exp_disperser',
              'title': 'Experience Disperser',
              'subtitle': 'Multiply, store, and redistribute combat XP across gear & parties',
              'x': 10.0,
              'y': -7.5,
              'deps': ['ra_astral_satchel'],
              'item': 'relics:experience_disperser',
              'icon': 'relics:experience_disperser',
              'reward': 'relics:relic_experience_bottle*4 minecraft:experience_bottle*16',
              'xp': 170,
              'shape': 'circle',
              'desc': ['Every Relics researcher dreams of finding an Experience Disperser. It supercharges '
                       'how you capture and channel experience orbs — feeding both Apothic Enchanting '
                       'setups and Mending gear with dramatically less waste.',
                       'Equip it during mob farms, dungeon clears, and boss kills to keep your entire '
                       "squad's Relic XP and enchanting reserves overflowing."],
              'legacy': 'guide_relics_artifacts:ra_exp_disperser'},
             {'id': 'ra_clot_time',
              'title': 'Clot of Time & Glitchy Mantle',
              'subtitle': 'Bend temporal flow and warp reality with endgame utility Relics',
              'x': 12.5,
              'y': -7.5,
              'deps': ['ra_exp_disperser'],
              'item': 'relics:clot_of_time',
              'icon': 'relics:clot_of_time',
              'reward': 'relics:glitchy_mantle relics:relic_experience_bottle*6',
              'xp': 225,
              'shape': 'diamond',
              'desc': ['The Clot of Time crystallizes raw chronology in your palm, letting you toggle '
                       'temporal manipulation to alter the pace of combat, survival, and world '
                       'interactions at critical moments.',
                       'Alongside the rewarded Glitchy Mantle — an unpredictable reality-bending cloak — '
                       'these pinnacle utility Relics reward creative players who master ability timing '
                       'and Flawless stat rolls.'],
              'legacy': 'guide_relics_artifacts:ra_clot_time'},
             {'id': 'ra_jewel_base',
              'title': 'Copper, Iron, Gold & Diamond Bands',
              'subtitle': 'Forge starter Jewelry rings and necklaces before setting gemstones',
              'x': 10.0,
              'y': 2.5,
              'deps': ['ra_jewelers_kit'],
              'item': 'jewelry:gold_ring',
              'icon': 'jewelry:gold_ring',
              'reward': 'jewelry:diamond_ring minecraft:gold_ingot*6',
              'xp': 95,
              'shape': 'square',
              'desc': ['Begin your metalsmithing career with plain Copper, Iron, Gold, and Diamond Rings '
                       'and Necklaces. Even un-socketed bands provide reliable starter stats like extra '
                       'Armor, Attack Damage, or Haste right out of the early game.',
                       'Once you hold a steady supply of Gem Vein stones, upgrade these plain mounts into '
                       'specialized gemstone rings that supercharge specific combat disciplines and magic '
                       'schools.'],
              'legacy': 'guide_relics_artifacts:ra_jewel_base'},
             {'id': 'ra_jewel_ruby_sapphire',
              'title': 'Ruby & Sapphire Elemental Jewelry',
              'subtitle': 'Amplify Fire and Frost Spell Power with crimson and azure stones',
              'x': 12.5,
              'y': 2.5,
              'deps': ['ra_jewel_base'],
              'item': 'jewelry:ruby_ring',
              'icon': 'jewelry:ruby_ring',
              'reward': 'jewelry:sapphire_necklace jewelry:ruby*2',
              'xp': 125,
              'shape': 'circle',
              'desc': ['Set Rubies into Rings and Necklaces to surge Fire Spell Power, or mount Sapphires '
                       'to magnify Frost Spell Power — boosting every fireball, meteor, blizzard, and '
                       'frost bolt you cast.',
                       'Because Jewelry slots stack cleanly with wizard robes and Spellbooks, doubling up '
                       'on matching Rings and Necklaces produces huge damage multipliers for elemental '
                       'mages.'],
              'legacy': 'guide_relics_artifacts:ra_jewel_ruby_sapphire'},
             {'id': 'ra_jewel_topaz_tanzanite',
              'title': 'Topaz & Tanzanite Arcane Jewelry',
              'subtitle': 'Channel Arcane, Healing, and Soul Spell Power through rare gems',
              'x': 15.0,
              'y': 2.5,
              'deps': ['ra_jewel_ruby_sapphire'],
              'item': 'jewelry:topaz_ring',
              'icon': 'jewelry:topaz_ring',
              'reward': 'jewelry:tanzanite_necklace jewelry:tanzanite*2',
              'xp': 140,
              'shape': 'circle',
              'desc': ['Topaz and Tanzanite Jewelry power Arcane, Healing, and Soul magic builds — letting '
                       'support clerics, necromancers, and arcane artillery mages scale their spells to '
                       'raid-winning potency.',
                       'Keep multiple gemstone sets in your backpack so you can swap elemental resonances '
                       'depending on which dungeon boss or resistance profile your party faces next.'],
              'legacy': 'guide_relics_artifacts:ra_jewel_topaz_tanzanite'},
             {'id': 'ra_jewel_jade_citrine',
              'title': 'Jade & Citrine Martial Jewelry',
              'subtitle': 'Boost Critical Chance, Haste, and ranged precision with green & amber gems',
              'x': 10.0,
              'y': 5.0,
              'deps': ['ra_jewel_base'],
              'item': 'jewelry:jade_ring',
              'icon': 'jewelry:jade_ring',
              'reward': 'jewelry:citrine_necklace jewelry:citrine*2',
              'xp': 125,
              'shape': 'circle',
              'desc': ['Martial warriors, archers, and rogues shine with Jade and Citrine Jewelry — '
                       'raising Critical Chance, Ranged Damage, and Haste so bows, crossbows, and '
                       'greatswords strike faster and harder.',
                       'Pair Citrine and Jade pieces with Artifacts like Power Glove and Feral Claws to '
                       'turn standard weapons into relentless critical-strike engines.'],
              'legacy': 'guide_relics_artifacts:ra_jewel_jade_citrine'},
             {'id': 'ra_jewel_netherite',
              'title': 'Netherite-Forged Gem Jewelry',
              'subtitle': 'Smith Netherite onto gem Rings and Necklaces for Tier 4 stats',
              'x': 12.5,
              'y': 5.0,
              'deps': ['ra_jewel_jade_citrine'],
              'item': 'jewelry:netherite_ruby_ring',
              'icon': 'jewelry:netherite_ruby_ring',
              'reward': 'jewelry:netherite_citrine_necklace minecraft:netherite_upgrade_smithing_template',
              'xp': 195,
              'shape': 'hexagon',
              'desc': ['Take any gemstone Ring or Necklace to a Smithing Table with a Netherite Upgrade '
                       'template and Netherite Ingot to forge its Netherite edition — markedly elevating '
                       'its attribute bonuses and fireproof durability.',
                       'Netherite Gem Jewelry bridges the gap between mid-game exploration and the '
                       'ultra-rare Unique artifacts dropped by world bosses and apex vaults.'],
              'legacy': 'guide_relics_artifacts:ra_jewel_netherite'},
             {'id': 'ra_jewel_unique',
              'title': 'Unique Boss & Raid Jewelry',
              'subtitle': 'Collect legendary Unique Rings & Necklaces for every RPG class',
              'x': 15.0,
              'y': 5.0,
              'deps': ['ra_jewel_netherite', 'ra_jewel_topaz_tanzanite'],
              'item': 'jewelry:unique_attack_ring',
              'icon': 'jewelry:unique_attack_ring',
              'reward': 'jewelry:unique_tank_necklace minecraft:experience_bottle*20',
              'xp': 280,
              'shape': 'diamond',
              'desc': ["Unique Jewelry represents the pinnacle of the Jeweler's art: specialized legendary "
                       'bands and amulets tuned for Attack, Crit, Dexterity, Archer, Tank, Fire, Frost, '
                       'Lightning, Arcane, Healing, and Soul builds.',
                       'Hunt deep dungeon vaults, raid bosses, and master Jeweler trades to assemble '
                       'matched Unique Ring + Necklace pairs that crown your endgame Vyx-Craft character.'],
              'legacy': 'guide_relics_artifacts:ra_jewel_unique'},
             {'id': 'ra_bountiful_board',
              'title': 'Bountiful Bounty Boards',
              'subtitle': 'Discover village Bounty Boards or build one for your home base',
              'x': 0.0,
              'y': 2.5,
              'deps': ['ra_tome'],
              'item': 'bountiful:bountyboard',
              'icon': 'bountiful:bountyboard',
              'reward': 'bountiful:decree minecraft:emerald*6',
              'xp': 90,
              'shape': 'square',
              'desc': ['Every town square can host a Bountiful Bounty Board — a living contract hub that '
                       'automatically posts timed fetch and monster-hunting requests in exchange for '
                       'Emeralds, rare crafting materials, and treasure.',
                       'Place a Bounty Board right inside your co-op guild hall so teammates can grab '
                       'overlapping contracts before heading out into caves, the Nether, or Twilight '
                       'Forest.'],
              'legacy': 'guide_relics_artifacts:ra_bountiful_board'},
             {'id': 'ra_bountiful_decree',
              'title': 'Profession Decrees & Board Tuning',
              'subtitle': 'Slot Decrees to steer Bounty Boards toward the rewards you need',
              'x': 2.5,
              'y': 2.5,
              'deps': ['ra_bountiful_board'],
              'item': 'bountiful:decree',
              'icon': 'bountiful:decree',
              'reward': 'bountiful:decree*2 minecraft:paper*12',
              'xp': 115,
              'shape': 'circle',
              'desc': ['Decrees control which professions post jobs on your Bounty Board — from '
                       'Blacksmiths and Enchanters to Hunters, Farmers, and Librarians. Slot up to three '
                       'Decrees into a board to curate its contract pool.',
                       'You can even combine Decrees at an Anvil to create multi-profession charters, '
                       'ensuring your guild board constantly offers useful passive rewards for materials '
                       'you already farm.'],
              'legacy': 'guide_relics_artifacts:ra_bountiful_decree'},
             {'id': 'ra_bountiful_contract',
              'title': 'Co-Op Contracts & Reputation Scaling',
              'subtitle': 'Complete timed Bounties to climb reputation and unlock Epic loot',
              'x': 5.0,
              'y': 2.5,
              'deps': ['ra_bountiful_decree'],
              'item': 'bountiful:bounty',
              'icon': 'bountiful:bounty',
              'reward': 'minecraft:emerald_block*2 minecraft:experience_bottle*14',
              'xp': 160,
              'shape': 'diamond',
              'desc': ['Pull a Bounty slip from the board, fulfill its item or kill checklist before the '
                       'timer runs down, and turn it back in to collect the reward chest — raising your '
                       'standing on that board with every completion.',
                       'Higher reputation unlocks Uncommon, Rare, and Epic contracts with boosted payouts '
                       'and discounts, turning everyday gathering and hunting into an effortless passive '
                       'reward engine for your whole team.'],
              'legacy': 'guide_relics_artifacts:ra_bountiful_contract'}]},
 {'slug': 'artifacts',
  'group': 'rpg',
  'title': 'Artifacts • Campsites, Mimics & Trinkets',
  'icon': 'artifacts:umbrella',
  'quests': [{'id': 'ra_mimic_camps',
              'title': 'Artifact Hunting: Mimics & Campsites',
              'subtitle': 'Track subterranean campsites and ambush Mimics for rare Artifacts',
              'x': 0.0,
              'y': 0.0,
              'deps': [],
              'item': 'artifacts:umbrella',
              'icon': 'artifacts:umbrella',
              'reward': 'minecraft:torch*24 minecraft:golden_apple*2',
              'xp': 80,
              'shape': 'square',
              'desc': ['Deep beneath the Overworld, underground campsites spawn with crafting tables, '
                       'furnaces, and a lone loot chest — many of which are ferocious Mimics in disguise. '
                       'Slaying a Mimic guarantees a random Artifact drop, and archaeological sites and '
                       'village chests hold additional finds.',
                       'Claiming an Umbrella gives you an immediate survival upgrade: hold it in your main '
                       'or offhand to glide safely down ravines without fall damage and raise it like a '
                       'compact shield against incoming arrows and melee lunges.'],
              'legacy': 'guide_relics_artifacts:ra_mimic_camps'},
             {'id': 'ra_art_feral',
              'title': 'Feral Claws',
              'subtitle': 'Slash faster with permanent attack-speed acceleration',
              'x': 2.5,
              'y': -2.5,
              'deps': ['ra_mimic_camps'],
              'item': 'artifacts:feral_claws',
              'icon': 'artifacts:feral_claws',
              'reward': 'minecraft:iron_ingot*8 minecraft:bone*8',
              'xp': 75,
              'shape': 'square',
              'desc': ['Slip on Feral Claws in a Hands Accessories slot to noticeably accelerate your melee '
                       'swing speed. Heavy weapons like battleaxes, greatswords, and halberds feel '
                       'snappier immediately, letting you land full-charge strikes much faster.',
                       'Because attack speed multiplies both base DPS and on-hit effects (like Fire, '
                       'Frost, or Lifesteal), Feral Claws remain competitive from early caves all the way '
                       'into endgame raids.'],
              'legacy': 'guide_relics_artifacts:ra_art_feral'},
             {'id': 'ra_art_digging',
              'title': 'Digging Claws',
              'subtitle': 'Shred stone and ore faster and harvest tough blocks bare-handed',
              'x': 2.5,
              'y': -5.0,
              'deps': ['ra_art_feral'],
              'item': 'artifacts:digging_claws',
              'icon': 'artifacts:digging_claws',
              'reward': 'minecraft:redstone*16 minecraft:coal*16',
              'xp': 80,
              'shape': 'circle',
              'desc': ['Digging Claws raise your base mining speed across all blocks and upgrade your '
                       'minimum harvest tier — making branch mining, Deepslate tunneling, and clearing Gem '
                       'Veins significantly faster even before Haste II beacons.',
                       'Keep them in a spare Hands slot or swap them in whenever you embark on long mining '
                       'trips for Dragonsteel iron, Silver, or Gemstones.'],
              'legacy': 'guide_relics_artifacts:ra_art_digging'},
             {'id': 'ra_art_piston',
              'title': 'Pocket Piston',
              'subtitle': 'Launch Creepers and bruisers across the room with every strike',
              'x': 5.0,
              'y': -5.0,
              'deps': ['ra_art_digging'],
              'item': 'artifacts:pocket_piston',
              'icon': 'artifacts:pocket_piston',
              'reward': 'minecraft:piston*2 minecraft:slime_ball*4',
              'xp': 85,
              'shape': 'circle',
              'desc': ['The Pocket Piston adds hefty bonus knockback to every melee attack — turning '
                       'standard swords and daggers into crowd-control machines that shove Creepers, Born '
                       'in Chaos Bruisers, and cliff-edge mobs safely away.',
                       'Use it strategically around bridges, Nether fortresses, and high towers where '
                       'gravity can finish off heavily armored foes for you.'],
              'legacy': 'guide_relics_artifacts:ra_art_piston'},
             {'id': 'ra_art_power',
              'title': 'Power Glove',
              'subtitle': 'Add flat bonus attack damage to every melee swing',
              'x': 5.0,
              'y': -2.5,
              'deps': ['ra_art_feral'],
              'item': 'artifacts:power_glove',
              'icon': 'artifacts:power_glove',
              'reward': 'minecraft:diamond*2 minecraft:experience_bottle*8',
              'xp': 105,
              'shape': 'circle',
              'desc': ['The Power Glove delivers pure, unconditional bonus melee damage on every single '
                       'strike — scaling brilliantly with fast-swinging daggers, Feral Claws, and '
                       'critical-hit Jewelry.',
                       'When you stack Power Glove with Sharpness, Apotheosis gems, and Dragonsteel '
                       'blades, even tanky Stage 5 dragons and L2Hostility elites melt in seconds.'],
              'legacy': 'guide_relics_artifacts:ra_art_power'},
             {'id': 'ra_art_fire',
              'title': 'Fire Gauntlet',
              'subtitle': 'Ignite enemies with every punch and weapon strike',
              'x': 7.5,
              'y': -2.5,
              'deps': ['ra_art_power'],
              'item': 'artifacts:fire_gauntlet',
              'icon': 'artifacts:fire_gauntlet',
              'reward': 'minecraft:blaze_rod*4 minecraft:magma_cream*4',
              'xp': 125,
              'shape': 'circle',
              'desc': ['Equip the Fire Gauntlet to bathe all of your melee attacks in searing flames — '
                       'freeing up the Fire Aspect enchantment slot on your weapons while automatically '
                       'cooking animal drops on the road.',
                       'Remember that fire damage also halts Ice & Fire Hydra head regeneration, making '
                       'the Fire Gauntlet an MVP accessory for swamp beast hunts!'],
              'legacy': 'guide_relics_artifacts:ra_art_fire'},
             {'id': 'ra_art_vampiric',
              'title': 'Vampiric Glove',
              'subtitle': 'Siphon health directly from foes with every melee strike',
              'x': 10.0,
              'y': -2.5,
              'deps': ['ra_art_fire'],
              'item': 'artifacts:vampiric_glove',
              'icon': 'artifacts:vampiric_glove',
              'reward': 'minecraft:golden_apple*3 minecraft:glistering_melon_slice*4',
              'xp': 165,
              'shape': 'diamond',
              'desc': ['Arguably the premier sustain Artifact for melee fighters, the Vampiric Glove heals '
                       'you for a portion of the melee damage you deal — keeping your health topped off '
                       'during protracted boss brawls without stopping to chug potions.',
                       'Combine Vampiric Glove with high-DPS Dragonsteel or Born in Chaos blades and '
                       'Crystal Heart to out-heal relentless chip damage in endgame raids.'],
              'legacy': 'guide_relics_artifacts:ra_art_vampiric'},
             {'id': 'ra_art_running',
              'title': 'Running Shoes',
              'subtitle': 'Sprint faster with effortless auto-step up full blocks',
              'x': 2.5,
              'y': 0.0,
              'deps': ['ra_mimic_camps'],
              'item': 'artifacts:running_shoes',
              'icon': 'artifacts:running_shoes',
              'reward': 'minecraft:rabbit_hide*6 minecraft:feather*8',
              'xp': 75,
              'shape': 'square',
              'desc': ['Lace up Running Shoes to surge your sprinting speed and automatically step up '
                       'single-block terrain ledges while running — eliminating exhausting jump-spam '
                       'across hilly plains, forests, and terraced ruins.',
                       'They make early exploration and boss kiting noticeably smoother and pair cleanly '
                       'with any enchanted armor boots since they occupy an Accessories Feet slot.'],
              'legacy': 'guide_relics_artifacts:ra_art_running'},
             {'id': 'ra_art_bunny',
              'title': 'Bunny Hoppers',
              'subtitle': 'Leap higher with zero fall damage on every landing',
              'x': 2.5,
              'y': 2.5,
              'deps': ['ra_art_running'],
              'item': 'artifacts:bunny_hoppers',
              'icon': 'artifacts:bunny_hoppers',
              'reward': 'minecraft:rabbit_foot*2 minecraft:carrot*12',
              'xp': 90,
              'shape': 'circle',
              'desc': ['Bunny Hoppers grant boosted jump height and complete fall-damage immunity — '
                       'letting you plunge straight off mountain peaks, fortress battlements, or Ender '
                       'towers without a scratch.',
                       'They are especially valuable when scaling vertical dungeons or fighting airborne '
                       'bosses like Dragons, Stymphalian Birds, and Twilight phantoms.'],
              'legacy': 'guide_relics_artifacts:ra_art_bunny'},
             {'id': 'ra_art_flippers',
              'title': 'Flippers & Aquatic Diving',
              'subtitle': 'Cut through ocean trenches and frozen shipwrecks at top speed',
              'x': 5.0,
              'y': 2.5,
              'deps': ['ra_art_bunny'],
              'item': 'artifacts:flippers',
              'icon': 'artifacts:flippers',
              'reward': 'artifacts:snorkel minecraft:kelp*16',
              'xp': 95,
              'shape': 'circle',
              'desc': ['Flippers dramatically increase your swimming agility and underwater acceleration, '
                       'turning sluggish ocean monuments and deep reef trenches into effortless highways.',
                       'Equip the rewarded Snorkel alongside your Flippers to breathe indefinitely '
                       'underwater while hunting Sea Serpents, Sirens, or salvaging Aquamirae wrecks.'],
              'legacy': 'guide_relics_artifacts:ra_art_flippers'},
             {'id': 'ra_art_cloud',
              'title': 'Cloud in a Bottle',
              'subtitle': 'Trigger a crisp mid-air double jump to clear chasms and save falls',
              'x': 5.0,
              'y': 0.0,
              'deps': ['ra_art_running'],
              'item': 'artifacts:cloud_in_a_bottle',
              'icon': 'artifacts:cloud_in_a_bottle',
              'reward': 'minecraft:feather*16 minecraft:phantom_membrane*2',
              'xp': 105,
              'shape': 'circle',
              'desc': ['One of the most beloved platforming Artifacts ever crafted: wearing Cloud in a '
                       'Bottle lets you press jump a second time mid-air, resetting your fall distance '
                       'right before impact or vaulting cleanly across lava rivers.',
                       'Even once you own an Elytra or flying mount, keeping a double jump ready inside '
                       'indoor dungeons where wings cannot deploy saves lives constantly.'],
              'legacy': 'guide_relics_artifacts:ra_art_cloud'},
             {'id': 'ra_art_flamingo',
              'title': 'Helium Flamingo & Aqua Dashers',
              'subtitle': 'Swim through open air for brief flights and sprint over liquids',
              'x': 7.5,
              'y': 0.0,
              'deps': ['ra_art_cloud'],
              'item': 'artifacts:helium_flamingo',
              'icon': 'artifacts:helium_flamingo',
              'reward': 'artifacts:aqua_dashers minecraft:experience_bottle*10',
              'xp': 140,
              'shape': 'diamond',
              'desc': ['The Helium Flamingo lets you literally swim through thin air for several seconds '
                       'at a time — amazing for building high ceilings, crossing cavern chasms, or '
                       'hovering over ground-slamming bosses.',
                       'Swap in the rewarded Aqua Dashers whenever you want to sprint directly across '
                       'oceans and Nether lava lakes without placing a single bridge block.'],
              'legacy': 'guide_relics_artifacts:ra_art_flamingo'},
             {'id': 'ra_art_nightvision',
              'title': 'Night Vision Goggles',
              'subtitle': 'See clearly through pitch-black caves and deep ocean trenches',
              'x': 2.5,
              'y': 5.0,
              'deps': ['ra_art_bunny'],
              'item': 'artifacts:night_vision_goggles',
              'icon': 'artifacts:night_vision_goggles',
              'reward': 'minecraft:golden_carrot*6 minecraft:glow_berries*8',
              'xp': 80,
              'shape': 'square',
              'desc': ['Strap on Night Vision Goggles in your Head Accessories slot for effortless low-light '
                       'clarity in deep Deepslate caverns, sunken Aquamirae ships, and shadowy boss arenas '
                       '— without brewing endless Night Vision potions.',
                       "You can toggle the goggles' visibility in your Accessories menu whenever you want to "
                       'enjoy moody torchlight at home while keeping full cave visibility one click away.'],
              'legacy': 'guide_relics_artifacts:ra_art_nightvision'},
             {'id': 'ra_art_beef',
              'title': 'Everlasting Beef & Eternal Steak',
              'subtitle': 'Never pack stacks of rations again with infinite regenerating meat',
              'x': 2.5,
              'y': 7.5,
              'deps': ['ra_art_nightvision'],
              'item': 'artifacts:everlasting_beef',
              'icon': 'artifacts:everlasting_beef',
              'reward': 'artifacts:eternal_steak minecraft:coal*16',
              'xp': 95,
              'shape': 'circle',
              'desc': ['Rarely dropped by cows or found in loot chests, Everlasting Beef is never consumed '
                       'when eaten — it simply enters a brief cooldown before becoming edible again. Smelt '
                       'it in a furnace to upgrade it into Eternal Steak!',
                       'Eternal Steak restores rich hunger and saturation indefinitely, freeing hotbar '
                       "slots on long expeditions while you reserve gourmet Farmer's Delight dishes for "
                       'boss buffs.'],
              'legacy': 'guide_relics_artifacts:ra_art_beef'},
             {'id': 'ra_art_scarf',
              'title': 'Scarf of Invisibility',
              'subtitle': 'Vanish from sight to scout fortresses and steal treasures unseen',
              'x': 5.0,
              'y': 7.5,
              'deps': ['ra_art_beef'],
              'item': 'artifacts:scarf_of_invisibility',
              'icon': 'artifacts:scarf_of_invisibility',
              'reward': 'minecraft:ender_pearl*4 minecraft:fermented_spider_eye*2',
              'xp': 115,
              'shape': 'circle',
              'desc': ['Wrap the Scarf of Invisibility around your neck to turn permanently invisible — '
                       'dramatically reducing monster detection range when sneaking past sleeping '
                       'Frostmaws, Stage 5 dragons, or packed dungeon vaults.',
                       'Remember that wearing loud armor still gives monsters clues if you bump into them, '
                       'so pair the scarf with quiet footsteps or cosmetic hiding for stealthy looting.'],
              'legacy': 'guide_relics_artifacts:ra_art_scarf'},
             {'id': 'ra_art_cross',
              'title': 'Cross Necklace',
              'subtitle': 'Extend post-hit invulnerability frames against rapid multi-hits',
              'x': 5.0,
              'y': 5.0,
              'deps': ['ra_art_nightvision'],
              'item': 'artifacts:cross_necklace',
              'icon': 'artifacts:cross_necklace',
              'reward': 'minecraft:gold_ingot*6 minecraft:emerald*4',
              'xp': 110,
              'shape': 'circle',
              'desc': ['The Cross Necklace lengthens the brief window of invulnerability you receive after '
                       'taking damage — protecting you from being shredded instantaneously by dragon '
                       'breath streams, multi-mob swarms, or rapid-fire projectiles.',
                       'Against sustained-tick boss beams and hazard pools, those extra invulnerability '
                       'frames effectively cut incoming damage in half.'],
              'legacy': 'guide_relics_artifacts:ra_art_cross'},
             {'id': 'ra_art_heart',
              'title': 'Crystal Heart',
              'subtitle': 'Expand your maximum health pool with five permanent extra hearts',
              'x': 7.5,
              'y': 5.0,
              'deps': ['ra_art_cross'],
              'item': 'artifacts:crystal_heart',
              'icon': 'artifacts:crystal_heart',
              'reward': 'minecraft:golden_apple*4 minecraft:experience_bottle*12',
              'xp': 145,
              'shape': 'hexagon',
              'desc': ['Few accessories offer as clean and universal a power spike as the Crystal Heart: '
                       'equipping it immediately adds permanent maximum health, giving every build a '
                       'massive buffer against one-shot boss slams.',
                       'Stack Crystal Heart with Tank Jewelry, hearty meals, and Apotheosis health gems to '
                       'push your survivability well past vanilla limits.'],
              'legacy': 'guide_relics_artifacts:ra_art_heart'},
             {'id': 'ra_art_obsidian',
              'title': 'Obsidian Skull',
              'subtitle': 'Trigger emergency Fire Resistance whenever flames touch you',
              'x': 10.0,
              'y': 5.0,
              'deps': ['ra_art_heart'],
              'item': 'artifacts:obsidian_skull',
              'icon': 'artifacts:obsidian_skull',
              'reward': 'minecraft:obsidian*8 minecraft:fire_charge*4',
              'xp': 150,
              'shape': 'circle',
              'desc': ['The Obsidian Skull automatically grants temporary Fire Resistance the instant you '
                       'suffer fire or lava damage — giving you ample time to swim out of Nether magma '
                       "lakes or survive a Fire Dragon's surprise ambush.",
                       'Pair it with Fire Protection armor when scouting volcanic roosts, Nether bastions, '
                       'and Ignis-class arenas.'],
              'legacy': 'guide_relics_artifacts:ra_art_obsidian'},
             {'id': 'ra_art_antidote',
              'title': 'Antidote Vessel',
              'subtitle': 'Clamp poison, wither, and boss debuffs down to mere seconds',
              'x': 12.5,
              'y': 5.0,
              'deps': ['ra_art_obsidian'],
              'item': 'artifacts:antidote_vessel',
              'icon': 'artifacts:antidote_vessel',
              'reward': 'minecraft:milk_bucket minecraft:experience_bottle*16',
              'xp': 180,
              'shape': 'diamond',
              'desc': ['The Antidote Vessel caps the duration of negative status effects inflicted upon '
                       'you — turning lethal minute-long Wither, Poison, Blindness, or Freeze debuffs into '
                       'brief nuisances that wear off almost immediately.',
                       'This single Artifact completely neutralizes Cockatrice wither, Hydra venom, and '
                       'Aquamirae abyssal curses, earning a permanent belt slot on almost every endgame '
                       'character.'],
              'legacy': 'guide_relics_artifacts:ra_art_antidote'},
             {'id': 'art_pickaxe_heater',
              'title': 'Pickaxe Heater',
              'subtitle': 'Auto-smelt mined ores straight in the field',
              'x': 7.5,
              'y': -5.0,
              'deps': ['ra_art_piston'],
              'item': 'artifacts:pickaxe_heater',
              'icon': 'artifacts:pickaxe_heater',
              'reward': 'minecraft:raw_iron*8 minecraft:coal*16',
              'xp': 55,
              'shape': 'circle',
              'desc': ['Loot the Pickaxe Heater from underground campsites or Mimics. Wearing it '
                       'automatically smelts iron, gold, copper, and other furnace-smeltable blocks as you '
                       'mine them.',
                       'Pair it with Fortune or Digging Claws to streamline early-to-midgame cave runs '
                       'without hauling stacks of raw ore back to base.']},
             {'id': 'art_universal_attractor',
              'title': 'Universal Attractor',
              'subtitle': 'Passive item magnet for mining and mob drops',
              'x': 10.0,
              'y': -5.0,
              'deps': ['art_pickaxe_heater'],
              'item': 'artifacts:universal_attractor',
              'icon': 'artifacts:universal_attractor',
              'reward': 'minecraft:iron_ingot*8 minecraft:redstone*16',
              'xp': 60,
              'shape': 'circle',
              'desc': ['Find the Universal Attractor in campsite chests or Mimic drops. Equipped in a '
                       'Accessories slot, it pulls nearby loose items straight toward you.',
                       'It keeps loot from falling into lava or the Void during End, Nether, and boss '
                       'arena fights.']},
             {'id': 'art_snorkel',
              'title': 'Snorkel',
              'subtitle': 'Breathe underwater indefinitely without potions',
              'x': 7.5,
              'y': 2.5,
              'deps': ['ra_art_flippers'],
              'item': 'artifacts:snorkel',
              'icon': 'artifacts:snorkel',
              'reward': 'minecraft:prismarine_shard*8 minecraft:cooked_cod*8',
              'xp': 50,
              'shape': 'circle',
              'desc': ['Discover the Snorkel in underground campsites or Mimic loot. Wearing it grants '
                       'permanent water breathing so you can explore ocean monuments and Aquamirae ice '
                       'mazes at your own pace.',
                       'Combine it with Flippers for fast, stress-free underwater travel and shipwreck '
                       'looting.']},
             {'id': 'art_charm_sinking',
              'title': 'Charm of Sinking',
              'subtitle': 'Walk and mine at full speed on the ocean floor',
              'x': 10.0,
              'y': 2.5,
              'deps': ['art_snorkel'],
              'item': 'artifacts:charm_of_sinking',
              'icon': 'artifacts:charm_of_sinking',
              'reward': 'minecraft:sponge*2 minecraft:sea_lantern*4',
              'xp': 60,
              'shape': 'square',
              'desc': ['Loot the Charm of Sinking from campsites or Mimics. It lets you walk normally '
                       'underwater without buoyancy slowing your movement or breaking speed.',
                       'Pair it with the Snorkel to excavate underwater ruins, gather prismarine, or fight '
                       'Sea Serpents from solid footing.']},
             {'id': 'art_superstitious_hat',
              'title': 'Superstitious Hat',
              'subtitle': 'Bonus Looting level on every melee and ranged kill',
              'x': 7.5,
              'y': 7.5,
              'deps': ['ra_art_scarf'],
              'item': 'artifacts:superstitious_hat',
              'icon': 'artifacts:superstitious_hat',
              'reward': 'minecraft:emerald*6 minecraft:experience_bottle*4',
              'xp': 65,
              'shape': 'square',
              'desc': ['Find the Superstitious Hat in campsite chests or Mimic drops. Wearing it adds '
                       'bonus Looting to your kills, stacking with weapon enchantments.',
                       'Equip it whenever you farm rare boss drops, EvilCraft Blood, or Ice and Fire '
                       'dragon scales.']},
             {'id': 'art_chorus_totem',
              'title': 'Chorus Totem',
              'subtitle': 'Emergency teleport that saves you from lethal damage',
              'x': 10.0,
              'y': 7.5,
              'deps': ['art_superstitious_hat'],
              'item': 'artifacts:chorus_totem',
              'icon': 'artifacts:chorus_totem',
              'reward': 'minecraft:chorus_fruit*8 minecraft:ender_pearl*4',
              'xp': 80,
              'shape': 'hexagon',
              'desc': ['Loot the Chorus Totem from campsites or Mimics. When a hit would kill you, it has '
                       'a chance to consume itself or trigger an emergency Chorus teleport to pull you out '
                       'of danger.',
                       'Carry it as a backup safety net alongside Totems of Undying during high-tier realm '
                       'expeditions and Ascendant hunts.']}]},
 {'slug': 'iceandfire',
  'group': 'realms',
  'title': 'Ice and Fire • Dragons & Mythic Bestiary',
  'icon': 'iceandfire:bestiary',
  'quests': [{'id': 'dm_bestiary',
              'title': 'Manuscripts & the Bestiary',
              'subtitle': 'Bind an Ice & Fire Bestiary and transcribe mythical lore on a Lectern',
              'x': 0.0,
              'y': 0.0,
              'deps': [],
              'item': 'iceandfire:bestiary',
              'icon': 'iceandfire:bestiary',
              'reward': 'iceandfire:manuscript*6 iceandfire:lectern',
              'xp': 35,
              'shape': 'hexagon',
              'desc': ['Collect Manuscripts from village scribes, dungeon chests, or paper-and-ink '
                       'crafting, then bind three Manuscripts into an Ice & Fire Bestiary. Place the '
                       'rewarded Ice & Fire Lectern to spend Manuscripts and XP unlocking new creature '
                       'chapters.',
                       'Every unlocked page reveals spawn biomes, taming items, boss weaknesses, and '
                       'Dragonforge blueprints — fold your Bestiary into an Eccentric Tome so you can '
                       'check beast tactics right in the field.'],
              'legacy': 'guide_dragons_mythos:dm_bestiary'},
             {'id': 'dm_dragonbone',
              'title': 'Dragon Hunting Prep & Dragonbone Gear',
              'subtitle': 'Salvage Dragon Bones to forge lethal Dragonbone weapons and bows',
              'x': 2.5,
              'y': 0.0,
              'deps': ['dm_bestiary'],
              'item': 'iceandfire:dragonbone_sword',
              'icon': 'iceandfire:dragonbone_sword',
              'reward': 'iceandfire:dragonbone*8 iceandfire:dragonbone_arrow*16',
              'xp': 75,
              'shape': 'square',
              'desc': ['Before tangling with a live dragon, scout deserts and frozen plains for weathered '
                       'Dragon Skeletons — right-clicking the carcass harvests Witherbones and Dragon '
                       'Bones without firing a single arrow. Combine them with Witherbone handles to craft '
                       'Dragonbone Swords and Dragonbone Bows.',
                       'Pack Fire Resistance potions (or an Obsidian Skull), a high-power Dragonbone Bow, '
                       'and plenty of Dragonbone Arrows before challenging your first surface Stage 3 '
                       'Fire, Ice, or Lightning Dragon roost.'],
              'legacy': 'guide_dragons_mythos:dm_dragonbone'},
             {'id': 'dm_dragonegg',
              'title': 'Dragon Eggs, Hatching & Taming',
              'subtitle': 'Slay a subterranean Stage 4-5 mother dragon and raise your own hatchling',
              'x': 5.0,
              'y': 0.0,
              'deps': ['dm_dragonbone'],
              'item': 'iceandfire:dragonegg_red',
              'icon': 'iceandfire:dragonegg_red',
              'reward': 'iceandfire:dragon_meal*12 iceandfire:dragon_horn',
              'xp': 135,
              'shape': 'hexagon',
              'desc': ['Only massive underground Stage 4 and Stage 5 female dragons drop Dragon Eggs upon '
                       'defeat. Once claimed, hatch your egg according to its element: place Fire eggs '
                       'inside burning fire, Ice eggs submerged in water until encased in ice, and '
                       'Lightning eggs exposed to rain or a thunderstorm.',
                       'When the egg hatches, the newborn Stage 1 dragon bonds permanently to you! Keep it '
                       'safe inside a cleared pen until it grows strong enough to ride into the skies at '
                       'Stage 3.'],
              'legacy': 'guide_dragons_mythos:dm_dragonegg'},
             {'id': 'dm_dragonforge',
              'title': 'Dragonforge Construction',
              'subtitle': 'Assemble the 3x3x3 multiblock forge powered by dragon breath',
              'x': 7.5,
              'y': 0.0,
              'deps': ['dm_dragonegg'],
              'item': 'iceandfire:dragonforge_fire_core_disabled',
              'icon': 'iceandfire:dragonforge_fire_core_disabled',
              'reward': 'iceandfire:dragonforge_fire_brick*8 iceandfire:dragonforge_fire_input',
              'xp': 190,
              'shape': 'hexagon',
              'desc': ["Build a 3x3x3 Dragonforge matching your dragon's element: lay a 3x3 base of "
                       'Dragonforge Bricks (17 Bricks total across the structure), place the Dragonforge '
                       'Core dead center on the middle layer with the Dragonforge Aperture facing outward '
                       'and Bricks on the corners, then cap it with a 3x3 Brick roof.',
                       'Position a chained or sitting Stage 3+ tamed dragon facing the Aperture. Once you '
                       'load an Iron Ingot and matching Dragon Blood into the Core, your dragon will '
                       'breathe fire, frost, or lightning straight into the forge to smelt Dragonsteel!'],
              'legacy': 'guide_dragons_mythos:dm_dragonforge'},
             {'id': 'dm_dragonsteel',
              'title': 'Dragonsteel Mastery',
              'subtitle': "Smelt Iron and Dragon Blood into Vyx-Craft's iconic draconic alloy",
              'x': 10.0,
              'y': 0.0,
              'deps': ['dm_dragonforge'],
              'item': 'iceandfire:dragonsteel_fire_ingot',
              'icon': 'iceandfire:dragonsteel_fire_ingot',
              'reward': 'iceandfire:dragonsteel_fire_ingot*2 minecraft:netherite_ingot',
              'xp': 260,
              'shape': 'hexagon',
              'desc': ['With your Dragonforge roaring under elemental breath, smelt Iron Ingots and Dragon '
                       'Blood into gleaming Dragonsteel Ingots — available in Fire, Ice, and Lightning '
                       'varieties depending on which forge and dragon element you harness.',
                       'Dragonsteel tools, blades, and armor surpass Netherite in raw defense and damage '
                       'while unleashing signature elemental effects on every strike, forming the '
                       "centerpiece of a Dragon Slayer's arsenal."],
              'legacy': 'guide_dragons_mythos:dm_dragonsteel'},
             {'id': 'dm_dragon_seeker',
              'title': 'Dragon Seeker & Ancient Caverns',
              'subtitle': 'Track elusive Stage 5 underground lairs with a Dragon Seeker',
              'x': 12.5,
              'y': 0.0,
              'deps': ['dm_dragonsteel'],
              'item': 'iceandfire:legendary_dragon_seeker',
              'icon': 'iceandfire:legendary_dragon_seeker',
              'reward': 'iceandfire:fire_dragon_blood*4 iceandfire:ice_dragon_blood*4',
              'xp': 290,
              'shape': 'diamond',
              'desc': ['Stop digging blindly for underground dragon dens: craft and upgrade a Dragon '
                       'Seeker (through Epic, Legendary, and Godly tiers) to ping nearby dragon caverns '
                       'directly from the surface.',
                       'Use your Seeker to hunt all three dragon elements across warm, frozen, and stormy '
                       'biomes — stockpiling rare Eggs, Skulls, and Dragon Blood for every Dragonforge in '
                       'your stronghold.'],
              'legacy': 'guide_dragons_mythos:dm_dragon_seeker'},
             {'id': 'dm_apex_trophy',
              'title': 'Apex Mythical Bestiary Trophy',
              'subtitle': 'Don Dragonsteel plate and stand victorious over dragons and world horrors',
              'x': 15.0,
              'y': 0.0,
              'deps': ['dm_dragon_seeker'],
              'item': 'iceandfire:dragonsteel_fire_chestplate',
              'icon': 'iceandfire:dragonsteel_fire_chestplate',
              'reward': 'iceandfire:dragonsteel_ice_ingot*4 iceandfire:dragonsteel_lightning_ingot*4',
              'xp': 420,
              'shape': 'hexagon',
              'desc': ['Forge a Dragonsteel Chestplate as the crowning emblem of your mastery over Ice & '
                       "Fire's skies, seas, and caverns — alongside the terrors of Born in Chaos, Mowzie's "
                       'Mobs, Aquamirae, and the living wilds.',
                       'Enchant your Dragonsteel plate with Apothic Enchanting and pair it with your '
                       'Flawless Relics and Jewelry to challenge the deadliest endgame bosses across every '
                       'dimension in Vyx-Craft.'],
              'legacy': 'guide_dragons_mythos:dm_apex_trophy'},
             {'id': 'dm_dragon_meal',
              'title': 'Dragon Meal & Growth Control',
              'subtitle': "Accelerate your hatchling's growth or freeze its size with Sickly Meal",
              'x': 5.0,
              'y': -2.5,
              'deps': ['dm_dragonegg'],
              'item': 'iceandfire:dragon_meal',
              'icon': 'iceandfire:dragon_meal',
              'reward': 'iceandfire:sickly_dragon_meal*2 iceandfire:dragon_meal*8',
              'xp': 100,
              'shape': 'square',
              'desc': ['Feed your newly hatched dragon stacks of Dragon Meal (crafted from Bones and raw '
                       'Meats) to rapidly grow it day-by-day toward rideable Stage 3 size — and eventually '
                       'colossal Stage 5 proportions.',
                       'If you adore a tiny shoulder-sized dragon companion and never want it to outgrow '
                       'your base, feed it the rewarded Sickly Dragon Meal to halt its growth '
                       'permanently.'],
              'legacy': 'guide_dragons_mythos:dm_dragon_meal'},
             {'id': 'dm_dragon_horn',
              'title': 'Dragon Horn Storage',
              'subtitle': 'Recall your dragon into a pocket horn for safe cross-world travel',
              'x': 2.5,
              'y': -2.5,
              'deps': ['dm_dragon_meal'],
              'item': 'iceandfire:dragon_horn',
              'icon': 'iceandfire:dragon_horn',
              'reward': 'iceandfire:dragonbone*6 minecraft:blaze_rod*2',
              'xp': 110,
              'shape': 'circle',
              'desc': ['Craft a Dragon Horn from Dragon Bones and a Stick, then right-click your tamed '
                       'dragon to seal it safely inside. Carry your dragon through Waystones, Nether '
                       'portals, or tight boss rooms without it destroying your roof!',
                       'Right-click the ground in an open clearing to release your dragon back into the '
                       'world — always keep an empty horn on your hotbar when flying over the void or '
                       'lava.'],
              'legacy': 'guide_dragons_mythos:dm_dragon_horn'},
             {'id': 'dm_dragon_flute',
              'title': 'Dragon Flute & Air Control',
              'subtitle': 'Call soaring dragons back down to earth with a bone melody',
              'x': 0.0,
              'y': -2.5,
              'deps': ['dm_dragon_horn'],
              'item': 'iceandfire:dragon_flute',
              'icon': 'iceandfire:dragon_flute',
              'reward': 'iceandfire:chain*2 minecraft:iron_ingot*8',
              'xp': 115,
              'shape': 'circle',
              'desc': ['Every dragon rider eventually watches their steed circle endlessly overhead after '
                       'a chaotic mid-air skirmish. Sound a Dragon Flute to immediately command all nearby '
                       'tamed dragons to descend and land.',
                       'Pair the flute with the rewarded Ice & Fire Chains attached to a fence or wall so '
                       'your dragon stays politely anchored right beside your Dragonforge.'],
              'legacy': 'guide_dragons_mythos:dm_dragon_flute'},
             {'id': 'dm_dragon_stick',
              'title': 'Dragon Command Staff & Crystals',
              'subtitle': 'Direct Wander, Sit, and Escort stances and bind Summoning Crystals',
              'x': 7.5,
              'y': -2.5,
              'deps': ['dm_dragon_meal'],
              'item': 'iceandfire:dragon_stick',
              'icon': 'iceandfire:dragon_stick',
              'reward': 'iceandfire:summoning_crystal_fire minecraft:ender_pearl*4',
              'xp': 125,
              'shape': 'circle',
              'desc': ['Craft a Dragon Command Staff from a Dragon Skull and Stick to cycle your tamed '
                       'dragon smoothly between Sitting, Wandering (sets a home point!), and Escorting you '
                       'in combat.',
                       'Bind the rewarded Summoning Crystal to your dragon by right-clicking it — if your '
                       'mount ever gets lost hundreds of chunks away, activate the crystal to teleport it '
                       'straight back to you.'],
              'legacy': 'guide_dragons_mythos:dm_dragon_stick'},
             {'id': 'dm_dragon_scale_armor',
              'title': 'Dragon Scale Player Armor',
              'subtitle': 'Tailor elemental Dragon Scales into projectile-resistant battle plate',
              'x': 10.0,
              'y': -2.5,
              'deps': ['dm_dragon_stick'],
              'item': 'iceandfire:armor_red_chestplate',
              'icon': 'iceandfire:armor_red_chestplate',
              'reward': 'iceandfire:dragonscales_red*8 minecraft:diamond*3',
              'xp': 155,
              'shape': 'circle',
              'desc': ['Before you build your first Dragonforge, Dragon Scale Armor (crafted in twelve '
                       'striking Fire, Ice, and Lightning colorations) provides formidable protection and '
                       'innate resistance against arrows and dragon breath.',
                       'Mix and match Red, Bronze, Green, Gray, Blue, White, Sapphire, Silver, Electric, '
                       'Amethyst, Copper, and Black scales to showcase every dragon lineage you have '
                       'conquered.'],
              'legacy': 'guide_dragons_mythos:dm_dragon_scale_armor'},
             {'id': 'dm_dragon_mount_armor',
              'title': 'Dragon Mount Barding',
              'subtitle': 'Equip your steed in head, neck, body, and tail Dragonsteel Armor',
              'x': 12.5,
              'y': -2.5,
              'deps': ['dm_dragon_scale_armor'],
              'item': 'iceandfire:dragonarmor_dragon_steel_fire_body',
              'icon': 'iceandfire:dragonarmor_dragon_steel_fire_body',
              'reward': 'iceandfire:dragonarmor_diamond_head iceandfire:dragonarmor_diamond_tail',
              'xp': 220,
              'shape': 'diamond',
              'desc': ["Open your tamed dragon's inventory while sneaking to fit four specialized barding "
                       'pieces: Head, Neck, Body, and Tail — scaling from Iron, Gold, Silver, and Diamond '
                       'all the way up to Netherite and Dragonsteel!',
                       'A fully armored Stage 4 or Stage 5 dragon becomes an unstoppable aerial fortress '
                       'capable of shrugging off lightning storms, wither skulls, and rival wild dragons.'],
              'legacy': 'guide_dragons_mythos:dm_dragon_mount_armor'},
             {'id': 'dm_fire_scales',
              'title': 'Fire Dragon Scales & Skulls',
              'subtitle': 'Harvest scorching scales and trophy skulls from Fire Dragon roosts',
              'x': 0.0,
              'y': -5.0,
              'deps': ['dm_dragon_flute'],
              'item': 'iceandfire:dragonscales_red',
              'icon': 'iceandfire:dragonscales_red',
              'reward': 'iceandfire:dragon_skull_fire iceandfire:fire_lily*2',
              'xp': 115,
              'shape': 'square',
              'desc': ['Fire Dragons nest atop scorched hillside roosts and deep beneath warm plains and '
                       'mountains, hoarding Gold Piles and treasure chests. Right-click a defeated Fire '
                       'Dragon with an empty hand to strip Scales, Bones, Flesh, and its Skull.',
                       'Collect Fire Lilies from hot biomes to brew Fire Dragon Stew (needed for breeding '
                       'Fire Dragons) and display the Fire Dragon Skull in your trophy hall.'],
              'legacy': 'guide_dragons_mythos:dm_fire_scales'},
             {'id': 'dm_fire_blood',
              'title': 'Fire Dragon Blood & Flamed Blades',
              'subtitle': 'Bottle Fire Dragon Blood to infuse blazing Dragonbone weapons',
              'x': 2.5,
              'y': -5.0,
              'deps': ['dm_fire_scales'],
              'item': 'iceandfire:fire_dragon_blood',
              'icon': 'iceandfire:fire_dragon_blood',
              'reward': 'iceandfire:fire_dragon_heart iceandfire:dragonbone_sword_fire',
              'xp': 150,
              'shape': 'circle',
              'desc': ['Bring Glass Bottles to every dragon fight! Right-clicking a fallen Fire Dragon '
                       'carcass with empty bottles draws vials of Fire Dragon Blood — essential both for '
                       'smelting Fire Dragonsteel and for quenching Dragonbone Swords.',
                       'A Flamed Dragonbone Sword ignites foes, sends them flying backward, and deals '
                       'bonus damage to Ice Dragons, while the Fire Dragon Heart powers your Fire '
                       'Dragonforge Core.'],
              'legacy': 'guide_dragons_mythos:dm_fire_blood'},
             {'id': 'dm_ice_scales',
              'title': 'Ice Dragon Scales & Frozen Roosts',
              'subtitle': 'Brave blizzards and glacial caverns to hunt majestic Ice Dragons',
              'x': 5.0,
              'y': -5.0,
              'deps': ['dm_fire_blood'],
              'item': 'iceandfire:dragonscales_blue',
              'icon': 'iceandfire:dragonscales_blue',
              'reward': 'iceandfire:dragon_skull_ice iceandfire:frost_lily*2',
              'xp': 140,
              'shape': 'circle',
              'desc': ['Ice Dragons claim snowy peaks, frozen rivers, and icy subterranean caverns piled '
                       'with Silver and Sapphires. Unlike Fire Dragons, Ice Dragons swim effortlessly '
                       'through freezing lakes and exhale crystalline frost.',
                       'Bring a Flamed Dragonbone Sword to deal extra damage against Ice Dragons, and '
                       'harvest Frost Lilies from tundra snowfields to prepare Frost Dragon Stew.'],
              'legacy': 'guide_dragons_mythos:dm_ice_scales'},
             {'id': 'dm_ice_blood',
              'title': 'Ice Dragon Blood & Iced Blades',
              'subtitle': 'Extract freezing blood to encase enemies in solid glacial ice',
              'x': 7.5,
              'y': -5.0,
              'deps': ['dm_ice_scales'],
              'item': 'iceandfire:ice_dragon_blood',
              'icon': 'iceandfire:ice_dragon_blood',
              'reward': 'iceandfire:ice_dragon_heart iceandfire:dragonbone_sword_ice',
              'xp': 165,
              'shape': 'circle',
              'desc': ['Bottle Ice Dragon Blood from a defeated Ice Dragon before harvesting its bones, '
                       'and claim its Ice Dragon Heart to construct an Ice Dragonforge Core.',
                       'Infusing a Dragonbone Sword with Ice Dragon Blood yields an Iced Dragonbone Sword '
                       'that freezes struck monsters inside solid ice blocks and deals bonus damage to '
                       'Fire Dragons.'],
              'legacy': 'guide_dragons_mythos:dm_ice_blood'},
             {'id': 'dm_lightning_scales',
              'title': 'Lightning Dragon Scales & Storms',
              'subtitle': 'Track nocturnal Lightning Dragons across jungles, mesas, and savannas',
              'x': 10.0,
              'y': -5.0,
              'deps': ['dm_ice_blood'],
              'item': 'iceandfire:dragonscales_electric',
              'icon': 'iceandfire:dragonscales_electric',
              'reward': 'iceandfire:dragon_skull_lightning iceandfire:lightning_lily*2',
              'xp': 160,
              'shape': 'circle',
              'desc': ['Lightning Dragons prowl jungles, savannas, and badlands, slumbering by day and '
                       'hunting aggressively after sunset beneath crackled stone nests rich with Copper '
                       'and Amethyst.',
                       'Their chaining arcs of electricity strike fast across open ground — bring ranged '
                       'power, movement Relics, and Lightning Resistance scrolls when challenging one.'],
              'legacy': 'guide_dragons_mythos:dm_lightning_scales'},
             {'id': 'dm_lightning_blood',
              'title': 'Lightning Dragon Blood & Thunder Blades',
              'subtitle': 'Tap storm-charged dragon blood to call lightning down on every foe',
              'x': 12.5,
              'y': -5.0,
              'deps': ['dm_lightning_scales'],
              'item': 'iceandfire:lightning_dragon_blood',
              'icon': 'iceandfire:lightning_dragon_blood',
              'reward': 'iceandfire:lightning_dragon_heart iceandfire:dragonbone_sword_lightning',
              'xp': 185,
              'shape': 'circle',
              'desc': ['Siphon Lightning Dragon Blood into Glass Bottles and secure a Lightning Dragon '
                       'Heart to unlock the third and final Dragonforge discipline.',
                       'Quench a Dragonbone Sword in Lightning Dragon Blood to create a Lightning '
                       'Dragonbone Sword that calls down thunderbolts upon struck targets and deals bonus '
                       'damage to both Fire and Ice Dragons!'],
              'legacy': 'guide_dragons_mythos:dm_lightning_blood'},
             {'id': 'dm_fire_forge_steel',
              'title': 'Fire Dragonsteel Arsenal',
              'subtitle': 'Forge a blazing Fire Dragonsteel Sword from your Fire Dragonforge',
              'x': 2.5,
              'y': -7.5,
              'deps': ['dm_fire_blood'],
              'item': 'iceandfire:dragonsteel_fire_sword',
              'icon': 'iceandfire:dragonsteel_fire_sword',
              'reward': 'iceandfire:dragonsteel_fire_ingot*2 minecraft:experience_bottle*14',
              'xp': 230,
              'shape': 'diamond',
              'desc': ['Smelt Fire Dragonsteel Ingots inside your Fire Dragonforge and craft a Fire '
                       'Dragonsteel Sword — a titanic melee weapon that sets foes ablaze and blasts them '
                       'back with explosive draconic force.',
                       'Round out your Fire Dragonsteel kit with a matching Pickaxe and Axe, all of which '
                       'pair seamlessly with Apothic Enchanting and Corail Tombstone combat enchants.'],
              'legacy': 'guide_dragons_mythos:dm_fire_forge_steel'},
             {'id': 'dm_ice_forge',
              'title': 'Ice Dragonforge Construction',
              'subtitle': 'Raise a glacial Dragonforge fueled by your tamed Ice Dragon',
              'x': 5.0,
              'y': -7.5,
              'deps': ['dm_ice_blood'],
              'item': 'iceandfire:dragonforge_ice_core_disabled',
              'icon': 'iceandfire:dragonforge_ice_core_disabled',
              'reward': 'iceandfire:dragonforge_ice_brick*8 iceandfire:dragonforge_ice_input',
              'xp': 210,
              'shape': 'square',
              'desc': ['Craft an Ice Dragonforge Core from an Ice Dragon Heart and Ice Dragonforge Bricks, '
                       'then erect the 3x3x3 glacial forge with an Ice Dragonforge Aperture facing your '
                       'tamed Stage 3+ Ice Dragon.',
                       'Watch the bricks frost over as your Ice Dragon channels sub-zero breath into the '
                       'Aperture, fusing Iron and Ice Dragon Blood into shimmering Ice Dragonsteel.'],
              'legacy': 'guide_dragons_mythos:dm_ice_forge'},
             {'id': 'dm_ice_steel',
              'title': 'Ice Dragonsteel Arsenal',
              'subtitle': 'Wield an Ice Dragonsteel Sword to lock rampaging bosses in ice',
              'x': 7.5,
              'y': -7.5,
              'deps': ['dm_ice_forge'],
              'item': 'iceandfire:dragonsteel_ice_sword',
              'icon': 'iceandfire:dragonsteel_ice_sword',
              'reward': 'iceandfire:dragonsteel_ice_ingot*2 minecraft:experience_bottle*16',
              'xp': 250,
              'shape': 'diamond',
              'desc': ['An Ice Dragonsteel Sword combines colossal base damage with instant crowd-control '
                       '— encasing struck enemies in solid ice and halting fast-charging chargers in their '
                       'tracks.',
                       'Keep one on your raid hotbar to pin down hyper-mobile Nether, Twilight, and Born '
                       'in Chaos elites while your party focuses fire.'],
              'legacy': 'guide_dragons_mythos:dm_ice_steel'},
             {'id': 'dm_lightning_steel',
              'title': 'Lightning Dragonforge & Dragonsteel',
              'subtitle': 'Smelt storm-forged Lightning Dragonsteel to rain thunder across raids',
              'x': 10.0,
              'y': -7.5,
              'deps': ['dm_lightning_blood'],
              'item': 'iceandfire:dragonsteel_lightning_sword',
              'icon': 'iceandfire:dragonsteel_lightning_sword',
              'reward': 'iceandfire:dragonforge_lightning_core_disabled iceandfire:dragonsteel_lightning_ingot*2',
              'xp': 270,
              'shape': 'diamond',
              'desc': ['Raise a Lightning Dragonforge (Bricks, Core, and Aperture) beside a Stage 3+ tamed '
                       'Lightning Dragon to smelt Lightning Dragonsteel Ingots and forge the crackling '
                       'Lightning Dragonsteel Sword.',
                       'Every swing calls lightning straight from the sky onto your targets — devastating '
                       'clustered monster waves and completing your mastery of all three elemental '
                       'Dragonforges.'],
              'legacy': 'guide_dragons_mythos:dm_lightning_steel'},
             {'id': 'dm_hippogryph',
              'title': 'Hippogryph Taming & Armor',
              'subtitle': "Win a wild Hippogryph's loyalty with Rabbit's Feet and armor it",
              'x': 2.5,
              'y': 2.5,
              'deps': ['dm_dragonbone'],
              'item': 'iceandfire:diamond_hippogryph_armor',
              'icon': 'iceandfire:diamond_hippogryph_armor',
              'reward': 'iceandfire:hippogryph_talon*2 minecraft:rabbit_foot*4',
              'xp': 95,
              'shape': 'square',
              'desc': ["Hippogryphs soar over highland peaks and hills. Drop Rabbit's Feet near a landed "
                       'Hippogryph until hearts appear to tame it, saddle it up, and even attach chests '
                       'for a swift early-game flying cargo mount before you raise a dragon!',
                       'Protect your aerial companion with Iron, Gold, Diamond, or Netherite Hippogryph '
                       'Armor, and craft a sharp Hippogryph Sword from spare talons.'],
              'legacy': 'guide_dragons_mythos:dm_hippogryph'},
             {'id': 'dm_amphithere',
              'title': 'Amphitheres, Pixies & Hippocampi',
              'subtitle': 'Tame feathered jungle serpents, woodland Pixies, and ocean steeds',
              'x': 0.0,
              'y': 2.5,
              'deps': ['dm_hippogryph'],
              'item': 'iceandfire:amphithere_macuahuitl',
              'icon': 'iceandfire:amphithere_macuahuitl',
              'reward': 'iceandfire:pixie_dust*4 iceandfire:amphithere_feather*4',
              'xp': 100,
              'shape': 'circle',
              'desc': ['Venture into jungles to ride wild Amphitheres until they accept you (healing them '
                       'with Cocoa Beans) and craft the sweeping Amphithere Macuahuitl from their vibrant '
                       'feathers.',
                       'In dark oak glades, befriend mischievous Pixies with Cake for Pixie Dust and '
                       'Ambrosia, or toss Kelp to graceful ocean Hippocampi for a fast underwater steed.'],
              'legacy': 'guide_dragons_mythos:dm_amphithere'},
             {'id': 'dm_siren',
              'title': 'Siren Shores, Earplugs & Shiny Scales',
              'subtitle': 'Block enchanting Siren songs and harvest iridescent Shiny Scales',
              'x': 5.0,
              'y': 2.5,
              'deps': ['dm_hippogryph'],
              'item': 'iceandfire:earplugs',
              'icon': 'iceandfire:earplugs',
              'reward': 'iceandfire:shiny_scales*6 iceandfire:siren_flute',
              'xp': 105,
              'shape': 'circle',
              'desc': ['Sirens lounge upon rocky ocean outcrops and lure passing sailors to a watery doom '
                       'with hypnotic singing. Craft Wooden Earplugs and equip them in your helmet slot to '
                       'stay completely immune to their charm!',
                       'Defeating Sirens drops Shiny Scales and Siren Tears — craft the rewarded Siren '
                       'Flute to pacify hostile mobs with a soothing melody during tight fights.'],
              'legacy': 'guide_dragons_mythos:dm_siren'},
             {'id': 'dm_sea_serpent',
              'title': 'Sea Serpents & Tide Guardian Armor',
              'subtitle': 'Hunt leviathan Sea Serpents for aquatic Strength & Water Breathing armor',
              'x': 7.5,
              'y': 2.5,
              'deps': ['dm_siren'],
              'item': 'iceandfire:tide_blue_chestplate',
              'icon': 'iceandfire:tide_blue_chestplate',
              'reward': 'iceandfire:tide_trident iceandfire:sea_serpent_scales_blue*6',
              'xp': 160,
              'shape': 'hexagon',
              'desc': ['Colossal Sea Serpents breach out of deep oceans in seven vivid scale colors, '
                       'leaping high into the air to crush boats. Lure them toward shallow beaches or '
                       'snipe them with a Dragonbone Bow to harvest Sea Serpent Scales and Fangs.',
                       'Forge Tide Guardian Armor from Sea Serpent Scales and Shiny Scales: wearing it '
                       'grants Water Breathing and stacking Strength (up to Strength IV with a full set!) '
                       'whenever you fight in water or rain, paired brilliantly with the Tide Trident.'],
              'legacy': 'guide_dragons_mythos:dm_sea_serpent'},
             {'id': 'dm_stymphalian',
              'title': 'Stymphalian Birds & Bronze Feathers',
              'subtitle': 'Outlast metallic swamp flocks and forge homing bronze weaponry',
              'x': 10.0,
              'y': 2.5,
              'deps': ['dm_sea_serpent'],
              'item': 'iceandfire:stymphalian_bird_dagger',
              'icon': 'iceandfire:stymphalian_bird_dagger',
              'reward': 'iceandfire:stymphalian_arrow*16 iceandfire:stymphalian_bird_feather*6',
              'xp': 125,
              'shape': 'circle',
              'desc': ['Flocks of Stymphalian Birds patrol misty swamps, firing volleys of razor-sharp '
                       'bronze feathers from above. Raise a shield or Umbrella to deflect their feather '
                       'hail, then close in between swoops.',
                       'Their dropped Stymphalian Bird Feathers craft into rapid Stymphalian Daggers, '
                       'heavy Feather Bundles, and gravity-defying Stymphalian Arrows that fly '
                       'dead-straight at long range.'],
              'legacy': 'guide_dragons_mythos:dm_stymphalian'},
             {'id': 'dm_cockatrice',
              'title': 'Cockatrice Gaze & Wither Scepter',
              'subtitle': 'Avoid their petrifying Wither stare or hatch a loyal Cockatrice guard',
              'x': 12.5,
              'y': 2.5,
              'deps': ['dm_stymphalian'],
              'item': 'iceandfire:cockatrice_scepter',
              'icon': 'iceandfire:cockatrice_scepter',
              'reward': 'iceandfire:rotten_egg*4 iceandfire:cockatrice_eye*2',
              'xp': 145,
              'shape': 'circle',
              'desc': ['Savanna Cockatrices lock eyes with attackers to inflict rapid Wither — wear a '
                       'Blindfold or break line of sight while striking, and watch for Rotten Eggs laid by '
                       'ordinary chickens if you want to hatch your own tamed Cockatrice sentry!',
                       'Combine a Cockatrice Eye with Witherbones to forge the Cockatrice Scepter, '
                       'channeling an eerie beam that withers monsters from afar.'],
              'legacy': 'guide_dragons_mythos:dm_cockatrice'},
             {'id': 'dm_cyclops',
              'title': 'Cyclops Coves & the Cyclops Eye',
              'subtitle': 'Outsmart giant coastal Cyclopes and claim their Weakness-projecting Eye',
              'x': 2.5,
              'y': 5.0,
              'deps': ['dm_hippogryph'],
              'item': 'iceandfire:cyclops_eye',
              'icon': 'iceandfire:cyclops_eye',
              'reward': 'iceandfire:sheep_helmet minecraft:emerald*6',
              'xp': 120,
              'shape': 'square',
              'desc': ['Giant Cyclopes herd sheep inside coastal caves and pastures, snatching careless '
                       'adventurers off the ground. Wear Disguise Sheep Armor to slip past them '
                       'peacefully, or fire an arrow straight into their single eye to blind them!',
                       "Holding a slain Cyclops' Eye in your offhand continuously inflicts Weakness on "
                       'nearby hostile mobs — an underrated defensive talisman during tough dungeon '
                       'brawls.'],
              'legacy': 'guide_dragons_mythos:dm_cyclops'},
             {'id': 'dm_troll',
              'title': 'Subterranean Trolls & Leather',
              'subtitle': 'Lure cave Trolls into sunlight or slay them for projectile-blocking hide',
              'x': 0.0,
              'y': 5.0,
              'deps': ['dm_cyclops'],
              'item': 'iceandfire:forest_troll_leather_chestplate',
              'icon': 'iceandfire:forest_troll_leather_chestplate',
              'reward': 'iceandfire:troll_weapon_axe iceandfire:troll_tusk*2',
              'xp': 125,
              'shape': 'circle',
              'desc': ['Forest, Frost, and Mountain Trolls lurk in deep caverns wielding tree trunks and '
                       'stone pillars. Direct sunlight turns Trolls instantly into solid stone statues, '
                       'while slaying them in the dark yields Troll Leather and their colossal weapons.',
                       'Troll Leather Armor drastically reduces incoming projectile damage, making it a '
                       'rugged early-mid defense against skeletons, pillagers, and Stymphalian flocks.'],
              'legacy': 'guide_dragons_mythos:dm_troll'},
             {'id': 'dm_gorgon',
              'title': 'Gorgon Temples, Blindfold & Head',
              'subtitle': "Fight blindfolded against Medusa's stone gaze to claim the Gorgon Head",
              'x': 5.0,
              'y': 5.0,
              'deps': ['dm_cyclops'],
              'item': 'iceandfire:gorgon_head',
              'icon': 'iceandfire:gorgon_head',
              'reward': 'iceandfire:blindfold minecraft:golden_apple*2',
              'xp': 175,
              'shape': 'hexagon',
              'desc': ['Ancient ruined temples along coastlines and swamps house the deadly Gorgon, whose '
                       'direct gaze turns unprepared heroes instantly into lifeless Stone Statues! Craft '
                       'and wear a Blindfold before descending the temple stairs so you can fight safely '
                       'without meeting her eyes.',
                       'Victory rewards the single-use Gorgon Head — hold right-click to unleash her '
                       'petrifying stare and turn almost any troublesome non-boss monster into an instant '
                       'decorative Stone Statue.'],
              'legacy': 'guide_dragons_mythos:dm_gorgon'},
             {'id': 'dm_deathworm',
              'title': 'Desert Death Worms & Chitin',
              'subtitle': 'Hunt burrowing desert sandworms for Chitin Armor and the Gauntlet',
              'x': 7.5,
              'y': 5.0,
              'deps': ['dm_gorgon'],
              'item': 'iceandfire:deathworm_gauntlet_yellow',
              'icon': 'iceandfire:deathworm_gauntlet_yellow',
              'reward': 'iceandfire:deathworm_yellow_chestplate iceandfire:deathworm_egg',
              'xp': 160,
              'shape': 'circle',
              'desc': ['Listen for rumbling sand in wide deserts: Yellow, Red, and White Death Worms burst '
                       'upward to swallow prey whole — though dropping TNT lures them into an explosive '
                       'surprise! Harvest their Chitin plates to craft lightweight Death Worm Armor.',
                       'Forge a Death Worm Gauntlet to snap forward with a lunging sandworm bite at '
                       'extended melee reach, or plant a Death Worm Egg on desert sand to raise a loyal '
                       'tunneling pet.'],
              'legacy': 'guide_dragons_mythos:dm_deathworm'},
             {'id': 'dm_hydra',
              'title': 'Swamp Hydras & the Hydra Heart',
              'subtitle': 'Cauterize severed Hydra heads with fire to claim passive regeneration',
              'x': 10.0,
              'y': 5.0,
              'deps': ['dm_deathworm'],
              'item': 'iceandfire:hydra_heart',
              'icon': 'iceandfire:hydra_heart',
              'reward': 'iceandfire:hydra_fang*4 iceandfire:hydra_arrow*16',
              'xp': 200,
              'shape': 'diamond',
              'desc': ['Multi-headed Hydras coil inside mossy swamp caves, spitting pools of venom and '
                       'regrowing two heads for every one you sever — unless you burn the Hydra with Fire '
                       'Aspect, a Fire Gauntlet, or a Flamed Dragonbone Sword to cauterize its wounds!',
                       "Simply carrying the slain monster's Hydra Heart anywhere in your hotbar grants "
                       'escalating Regeneration whenever your health drops low — an extraordinary passive '
                       'lifesaver.'],
              'legacy': 'guide_dragons_mythos:dm_hydra'},
             {'id': 'dm_ghost',
              'title': 'Graveyard Ghosts & Phantasmal Blade',
              'subtitle': 'Confront vengeful spirits and forge the projectile-firing Ghost Sword',
              'x': 5.0,
              'y': 7.5,
              'deps': ['dm_gorgon'],
              'item': 'iceandfire:ghost_sword',
              'icon': 'iceandfire:ghost_sword',
              'reward': 'iceandfire:ectoplasm*6 iceandfire:ghost_ingot*2',
              'xp': 180,
              'shape': 'square',
              'desc': ['Disturbing ancient Graveyard Soil or opening eerie Ghost Chests awakens screaming '
                       'Ghosts that phase through walls and lock onto intruders. Silver weapons cut '
                       'cleanly through their spectral essence to yield Ectoplasm.',
                       'Smelt Ectoplasm into Ghost Ingots and craft the Phantasmal Blade (`ghost_sword`): '
                       'every swing fires a haunting spectral blade projection that passes straight '
                       'through blocks and enemies.'],
              'legacy': 'guide_dragons_mythos:dm_ghost'},
             {'id': 'dm_dread_lich',
              'title': 'Dread Liches & the Lich Staff',
              'subtitle': 'Hunt wintry Dread necromancers and harness frost-bolt sorcery',
              'x': 7.5,
              'y': 7.5,
              'deps': ['dm_ghost'],
              'item': 'iceandfire:lich_staff',
              'icon': 'iceandfire:lich_staff',
              'reward': 'iceandfire:dread_shard*6 iceandfire:dread_key',
              'xp': 215,
              'shape': 'circle',
              'desc': ['Across snowy wastes at night, Dread Liches raise armies of Dread Thralls, Ghouls, '
                       'and Scuttlers from frozen graves. Break through their undead retinue to claim '
                       "Dread Shards and the Dread Lich's Staff.",
                       'Right-clicking the Lich Staff launches piercing icy bolts that chill foes from '
                       'afar, while Dread Shards and the rewarded Dread Key prepare you to unlock frozen '
                       'Dread Mausoleums.'],
              'legacy': 'guide_dragons_mythos:dm_dread_lich'},
             {'id': 'dm_dread_queen',
              'title': 'Dread Mausoleums & Dread Shards',
              'subtitle': 'Breach frozen Dread ruins and collect Dread Shards and Dread Torches',
              'x': 10.0,
              'y': 7.5,
              'deps': ['dm_dread_lich'],
              'item': 'iceandfire:dread_shard*4 iceandfire:dread_torch*2',
              'icon': 'iceandfire:dread_shard',
              'reward': 'iceandfire:dread_stone_bricks*16 iceandfire:dread_shard*4',
              'xp': 265,
              'shape': 'diamond',
              'desc': ['Inside icy Dread Mausoleums wait armored Dread Knights, Dread Beasts, Dread '
                       'Liches, and Dread Thralls. Bring Dragonsteel or Silver-enchanted gear and '
                       'an Antidote Vessel before pushing into the deeper chambers.',
                       'Collect Dread Shards from fallen Dread mobs and craft Dread Torches and Dread '
                       'Stone Bricks as frost-cursed trophies of your raid.'],
              'legacy': 'guide_dragons_mythos:dm_dread_queen'},
             {'id': 'dm_bic_dark_metal',
              'title': 'Born in Chaos: Dark Metal',
              'subtitle': 'Forge Dark Metal from fallen Chaos Knights and cursed night horrors',
              'x': 17.5,
              'y': -2.5,
              'deps': ['dm_apex_trophy'],
              'item': 'born_in_chaos_v1:dark_metal_ingot',
              'icon': 'born_in_chaos_v1:dark_metal_ingot',
              'reward': 'born_in_chaos_v1:seedof_chaos*4 born_in_chaos_v1:pieceofdarkmetal*6',
              'xp': 135,
              'shape': 'square',
              'desc': ['Born in Chaos transforms nighttime survival with relentless undead raiders, Fallen '
                       'Chaos Knights, Bonescallers, and Nightmare horrors. Gather Pieces of Dark Metal '
                       'and Seeds of Chaos from their fallen ranks to smelt Dark Metal Ingots.',
                       "Dark Metal is the backbone of Born in Chaos's sinister arsenal — unlocking heavy "
                       "armor plates, cursed blades, and summoning rituals for the mod's signature world "
                       'bosses.'],
              'legacy': 'guide_dragons_mythos:dm_bic_dark_metal'},
             {'id': 'dm_bic_nightmare',
              'title': 'Nightmare Stalker & Nightmare Scythe',
              'subtitle': 'Survive the invisible midnight predator and wield its Shadow Scythe',
              'x': 20.0,
              'y': -2.5,
              'deps': ['dm_bic_dark_metal'],
              'item': 'born_in_chaos_v1:nightmare_scythe',
              'icon': 'born_in_chaos_v1:nightmare_scythe',
              'reward': 'born_in_chaos_v1:nightmare_claw*2 '
                        'born_in_chaos_v1:nightmare_mantleofthe_night_chestplate',
              'xp': 185,
              'shape': 'circle',
              'desc': ['Once nights grow dark enough, the dreaded Nightmare Stalker hunts lone travelers '
                       'from total invisibility before lunging with blinding ferocity. Listen closely for '
                       'its chilling audio cue and keep a shield or Scroll of True Sight ready.',
                       'Slaying Nightmare Stalkers yields Nightmare Claws and Skulls — forge the sweeping '
                       'Nightmare Scythe and don the Nightmare Mantle of the Night to turn darkness into '
                       'your greatest weapon.'],
              'legacy': 'guide_dragons_mythos:dm_bic_nightmare'},
             {'id': 'dm_bic_pumpkin',
              'title': 'Lord Pumpkinhead',
              'subtitle': 'Summon the headless horseman of infernal pumpkins and win his crown',
              'x': 22.5,
              'y': -2.5,
              'deps': ['dm_bic_nightmare'],
              'item': 'born_in_chaos_v1:lord_pumpkinheads_hat_helmet',
              'icon': 'born_in_chaos_v1:lord_pumpkinheads_hat_helmet',
              'reward': 'born_in_chaos_v1:lord_pumpkinheads_lamp born_in_chaos_v1:pumpkinstaffa',
              'xp': 265,
              'shape': 'diamond',
              'desc': ['Craft and ignite an Infernal Evil Pumpkin (or track Sir Pumpkinhead across autumn '
                       'plains) to face Lord Pumpkinhead — a multi-phase boss who charges atop his burning '
                       'Felsteed before unleashing explosive pumpkin barrages on foot.',
                       'Vanquishing the Lord rewards his iconic Hat, his glowing Lamp, and the Pumpkin '
                       'Staff, letting you summon fiery pumpkin allies and command his infernal power.'],
              'legacy': 'guide_dragons_mythos:dm_bic_pumpkin'},
             {'id': 'dm_bic_dark_armor',
              'title': 'Dark Metal Plate & Warblades',
              'subtitle': 'Arm yourself with Dark Metal Armor, Dark Warblade, and Great Reaper Axe',
              'x': 17.5,
              'y': -5.0,
              'deps': ['dm_bic_dark_metal'],
              'item': 'born_in_chaos_v1:dark_metal_armor_chestplate',
              'icon': 'born_in_chaos_v1:dark_metal_armor_chestplate',
              'reward': 'born_in_chaos_v1:darkwarblade born_in_chaos_v1:great_reaper_axe',
              'xp': 175,
              'shape': 'circle',
              'desc': ['Hammer Dark Metal Ingots into Dark Metal Armor Plates and forge full Dark Metal '
                       'Armor — a dread-forged suit that grants stalwart resilience and sinister synergy '
                       "against Born in Chaos's nocturnal elites.",
                       'Test the rewarded Dark Warblade and Great Reaper Axe in crowded dungeon waves to '
                       'feel their brutal cleaving reach and bonus undead lethality.'],
              'legacy': 'guide_dragons_mythos:dm_bic_dark_armor'},
             {'id': 'dm_bic_krampus',
              'title': 'Krampus & the Winter Hoard',
              'subtitle': "Confront the horned winter fiend and raid Krampus's bottomless bag",
              'x': 20.0,
              'y': -5.0,
              'deps': ['dm_bic_dark_armor'],
              'item': 'born_in_chaos_v1:krampuss_bag',
              'icon': 'born_in_chaos_v1:krampuss_bag',
              'reward': 'born_in_chaos_v1:krampus_horn born_in_chaos_v1:creepy_gift*3',
              'xp': 225,
              'shape': 'circle',
              'desc': ['Deep in snow-swept biomes prowls Krampus alongside his cackling henchmen, swinging '
                       'heavy chains and hurling punishing winter blows. Bring mobility Relics and '
                       'fire-infused blades to break his guard.',
                       "Defeating Krampus drops Krampus's Horn and Krampus's Bag — a prized dark trophy "
                       'stuffed with festive yet eerie loot and Creepy Gifts.'],
              'legacy': 'guide_dragons_mythos:dm_bic_krampus'},
             {'id': 'dm_bic_charms',
              'title': 'Chaos Charms & Death Totem',
              'subtitle': 'Hunt Missioners for Chaos Charms and craft a Death Totem',
              'x': 22.5,
              'y': -5.0,
              'deps': ['dm_bic_krampus', 'dm_bic_pumpkin'],
              'item': 'born_in_chaos_v1:charmof_power born_in_chaos_v1:death_totem',
              'icon': 'born_in_chaos_v1:charmof_power',
              'reward': 'born_in_chaos_v1:charmof_fury born_in_chaos_v1:elixir_of_vampirism*2',
              'xp': 310,
              'shape': 'hexagon',
              'desc': ['Defeat Born in Chaos Missioners (Tier 1 mini-bosses) to loot passive Chaos '
                       'Charms: Fury, Power, Resistance, Endurance, and Stealth. Craft a Death Totem '
                       'from Dark Metal and Ethereal Spirits for extra survival insurance.',
                       'Pair your Charm of Power with the rewarded Charm of Fury and Elixirs of '
                       'Vampirism before diving into Blood Moons and dark towers.'],
              'legacy': 'guide_dragons_mythos:dm_bic_charms'},
             {'id': 'dm_mowzie_wrought',
              'title': "Ferrous Wroughtnaut's Chamber",
              'subtitle': "Bait the living iron colossus's slam to claim its unbreakable Axe & Helm",
              'x': 17.5,
              'y': 2.5,
              'deps': ['dm_apex_trophy'],
              'item': 'mowziesmobs:wrought_axe',
              'icon': 'mowziesmobs:wrought_axe',
              'reward': 'mowziesmobs:wrought_helmet minecraft:iron_block*2',
              'xp': 155,
              'shape': 'square',
              'desc': ['Beneath Overworld hills lies the circular stone chamber of the Ferrous Wroughtnaut '
                       '— a towering iron knight impervious to every frontal blow. Bait its overhead '
                       'vertical slam so its massive halberd jams into the floor, then sprint behind it '
                       'and strike the glowing weak spot on its back!',
                       'Your reward is eternal: the Axe of a Thousand Metals (`wrought_axe`) and Wrought '
                       'Helm are completely unbreakable, letting you unleash shockwave slams and sweeping '
                       'arcs forever.'],
              'legacy': 'guide_dragons_mythos:dm_mowzie_wrought'},
             {'id': 'dm_mowzie_frostmaw',
              'title': 'Frostmaw & the Ice Crystal',
              'subtitle': 'Outwit the hibernating tundra beast and wield its rechargeable Ice Crystal',
              'x': 20.0,
              'y': 2.5,
              'deps': ['dm_mowzie_wrought'],
              'item': 'mowziesmobs:ice_crystal',
              'icon': 'mowziesmobs:ice_crystal',
              'reward': 'minecraft:blue_ice*8 minecraft:packed_ice*16',
              'xp': 195,
              'shape': 'circle',
              'desc': ['Giant white Frostmaws hibernate in snowy mountains clutching a radiant Ice Crystal '
                       'between their paws. Sneak silently to steal the crystal while it sleeps (using '
                       'Scarf of Invisibility!) or duel the enraged colossus head-on through its blizzard '
                       'breath and crushing leaps.',
                       'Hold right-click with the Ice Crystal to blast an unbroken torrent of freezing '
                       'frost that chills and shreds enemies — and automatically recharges over time '
                       'without breaking!'],
              'legacy': 'guide_dragons_mythos:dm_mowzie_frostmaw'},
             {'id': 'dm_mowzie_sun_sculptor',
              'title': "Sun's Blessing & the Sculptor's Monastery",
              'subtitle': "Earn Umvuthi's Sol Visage and master Geomancy at the Monastery",
              'x': 22.5,
              'y': 2.5,
              'deps': ['dm_mowzie_frostmaw'],
              'item': 'mowziesmobs:sol_visage',
              'icon': 'mowziesmobs:sol_visage',
              'reward': 'mowziesmobs:earthrend_gauntlet mowziesmobs:umvuthana_mask_fury',
              'xp': 255,
              'shape': 'diamond',
              'desc': ['In savanna groves, Umvuthi the Sunbird commands masked Umvuthana warriors: defeat '
                       'it to claim the radiant Sol Visage (which summons loyal solar masks and channels '
                       "Sun's Blessing solar beams and flares!), or trade gold to earn its favor.",
                       'Then seek out the cliffside Monastery to spar with Tongbi the Sculptor — mastering '
                       'Geomancy and wielding the rewarded Earthrend Gauntlet to rip boulders straight out '
                       'of the earth.'],
              'legacy': 'guide_dragons_mythos:dm_mowzie_sun_sculptor'},
             {'id': 'dm_aqua_graveyard',
              'title': "Aquamirae: Ice Maze & Captain's Horn",
              'subtitle': 'Explore frozen shipwrecks and sound the Shell Horn for Captain Cornelia',
              'x': 17.5,
              'y': 5.0,
              'deps': ['dm_mowzie_wrought'],
              'item': 'aquamirae:shell_horn',
              'icon': 'aquamirae:shell_horn',
              'reward': 'aquamirae:oxyhelium aquamirae:echo_compass',
              'xp': 150,
              'shape': 'square',
              'desc': ["Aquamirae's haunting Ice Maze biome turns frozen oceans into a labyrinth of "
                       'wrecked galleons, pillager outposts, and deep-sea predators like Anglerfish, Maws, '
                       'and Tortured Souls. Pack warm gear and the rewarded Oxygen Tank before diving '
                       'beneath the ice shelves.',
                       'Loot frozen cabins for the Shell Horn and Echo Compass — when your squad is braced '
                       'for a fierce aquatic boss fight, blow the Shell Horn near Ice Maze waters to '
                       'summon the ghostly Ghost of Captain Cornelia!'],
              'legacy': 'guide_dragons_mythos:dm_aqua_graveyard'},
             {'id': 'dm_aqua_terrible',
              'title': 'Terrible Armor & Abyssal Blades',
              'subtitle': 'Craft razor-finned Terrible Armor and lethal deep-sea weapons',
              'x': 20.0,
              'y': 5.0,
              'deps': ['dm_aqua_graveyard'],
              'item': 'aquamirae:terrible_chestplate',
              'icon': 'aquamirae:terrible_chestplate',
              'reward': 'aquamirae:terrible_blade aquamirae:tidepiercer',
              'xp': 195,
              'shape': 'circle',
              'desc': ['Harvest Sharp Bones, Fins, and Terrible Fangs from Ice Maze monsters and '
                       'deep-ocean Anglerfish to forge Terrible Armor — a ferocious underwater combat suit '
                       'that poisons attackers and thrives in frigid surf.',
                       'Take the rewarded Terrible Blade and Tidepiercer (alongside weapons like the '
                       'Terrible Cleaver and Remnant Saber) into sunken ship vaults to carve cleanly '
                       'through armored maritime foes.'],
              'legacy': 'guide_dragons_mythos:dm_aqua_terrible'},
             {'id': 'dm_aqua_abyssal',
              'title': 'Captain Cornelia & Abyssal Brigandine',
              'subtitle': 'Defeat the ghostly Captain and forge Abyssal Amethyst endgame plate',
              'x': 22.5,
              'y': 5.0,
              'deps': ['dm_aqua_terrible'],
              'item': 'aquamirae:abyssal_brigandine',
              'icon': 'aquamirae:abyssal_brigandine',
              'reward': 'aquamirae:abyssal_heaume aquamirae:tempest_trident',
              'xp': 270,
              'shape': 'diamond',
              'desc': ['The Ghost of Captain Cornelia teleports around Ice Maze waters unleashing freezing '
                       'shockwaves and ghostly volleys — defeating her drops the Frozen Key to open Frozen '
                       'Chests brimming with Abyssal Amethyst and treasure pouches.',
                       'Smith Abyssal Amethyst into the ornate Abyssal Brigandine and Heaume (which curse '
                       'nearby foes with creeping abyssal doom) and wield the rewarded Tempest Trident to '
                       'rule every storm-tossed sea.'],
              'legacy': 'guide_dragons_mythos:dm_aqua_abyssal'},
             {'id': 'dm_species_bestiary',
              'title': 'Species: Peculiar Beasts & Crankbow',
              'subtitle': 'Encounter Species creatures and craft Kinetic Cores, Crankbows & Ricoshields',
              'x': 17.5,
              'y': 7.5,
              'deps': ['dm_aqua_graveyard'],
              'item': 'species:crankbow',
              'icon': 'species:crankbow',
              'reward': 'species:ricoshield species:kinetic_core',
              'xp': 145,
              'shape': 'square',
              'desc': ['The Species mod populates Overworld, Nether, and ancient biomes with imaginative '
                       'creatures — from feather-plucked Wraptors and underground Limpets to armored '
                       'Quakes, Cruncher hatchlings, Bewereagers, and eerie Spectres.',
                       'Gather Kinetic Cores and creature materials to build the rapid-cranking Crankbow, '
                       'the projectile-bouncing Ricoshield, and even seek out the spectral greatsword '
                       'Spectralibur buried on its haunted pedestal!'],
              'legacy': 'guide_dragons_mythos:dm_species_bestiary'},
             {'id': 'dm_critters_companions',
              'title': 'Critters & Companions: Silk & Pearls',
              'subtitle': 'Befriend wildlife, swing on Silk Grappling Hooks, and craft Pearl Necklaces',
              'x': 20.0,
              'y': 7.5,
              'deps': ['dm_species_bestiary'],
              'item': 'crittersandcompanions:grappling_hook',
              'icon': 'crittersandcompanions:grappling_hook',
              'reward': 'crittersandcompanions:pearl_necklace_3 '
                        'crittersandcompanions:diamond_dragonfly_armor',
              'xp': 155,
              'shape': 'circle',
              'desc': ['Across forests, rivers, and reefs you will meet Red Pandas, Otters, Ferrets, Shima '
                       'Enagas, Koi Fish, Dumbo Octopuses, and giant rideable Dragonflies. Collect Silk '
                       'from Silk Cocoons to craft a nimble Grappling Hook and Silk Leads!',
                       'Open river Clams found by playful Otters to gather Pearls and weave Tier 3 Pearl '
                       'Necklaces (enhancing swim speed and aquatic grace), and outfit a tamed Dragonfly '
                       'in the rewarded Diamond Dragonfly Armor.'],
              'legacy': 'guide_dragons_mythos:dm_critters_companions'},
             {'id': 'dm_naturalist_wilder',
              'title': 'Naturalist & WilderNature Expeditions',
              'subtitle': 'Carry a Field Guide, Capture Net, and Blunderbuss across living biomes',
              'x': 22.5,
              'y': 7.5,
              'deps': ['dm_critters_companions'],
              'item': 'wildernature:field_guide',
              'icon': 'wildernature:field_guide',
              'reward': 'wildernature:blunderbuss naturalist:capture_net',
              'xp': 170,
              'shape': 'circle',
              'desc': ['Naturalist and WilderNature bring every biome alive with Bears, Deer, Bison, '
                       'Elephants, Giraffes, Alligators, Fireflies, Butterflies, Turkeys, Beavers, and '
                       'rare wildlife commissions. Open a WilderNature Field Guide to track species and '
                       'take on wilderness Bounty Board contracts.',
                       'Use the rewarded Naturalist Capture Net to safely relocate butterflies, fireflies, '
                       'and tiny critters to your base garden, or pack the WilderNature Blunderbuss and '
                       'Fur Cloak for rugged frontier hunts.'],
              'legacy': 'guide_dragons_mythos:dm_naturalist_wilder'},
             {'id': 'dm_mobs_mythology',
              'title': 'Mobs of Mythology & Drake Hatching',
              'subtitle': 'Consult the Mythical Guide Book to challenge Basilisks, Automatons & Drakes',
              'x': 25.0,
              'y': 7.5,
              'deps': ['dm_naturalist_wilder'],
              'item': 'mekanism:ingot_bronze',
              'icon': 'mekanism:ingot_bronze',
              'reward': 'mobs_of_mythology:gear*4 mobs_of_mythology:kobold_spear',
              'xp': 215,
              'shape': 'diamond',
              'desc': ['Open the Mythical Guide Book from Mobs of Mythology to chronicle classic folklore '
                       'creatures roaming Vyx-Craft: cave-dwelling Kobolds, prowling Chupacabras, '
                       'frost-stalking Wendigos, venomous Basilisks, winged Pegasi, and bronze Automatons.',
                       'Raise the rewarded Drake Egg to hatch a fierce reptilian ally, trade or clash with '
                       'Kobold warriors for Bronze Ingots and Kobold Spears, and mount Basilisk and '
                       'Automaton Heads alongside your Dragon Skulls!'],
              'legacy': 'guide_dragons_mythos:dm_mobs_mythology'}]}]
