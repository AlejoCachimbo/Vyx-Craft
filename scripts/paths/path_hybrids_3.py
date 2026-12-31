"""Apex Specialization pages (apex_occult — Blood, Soul & Dark Arts):
Sanguine Overlord, Blood Knight, Warlock, Plague Witch,
Grave Hunter, Soul Reaver, Abyssal Sovereign, Dread Mechanist.
"""

TREES = [
    {
        "slug": "hybrid_sanguineoverlord",
        "group": "apex_occult",
        "title": "Sanguine Overlord",
        "icon": "vyx:crest_sanguineoverlord",
        "crest": ["vampirism:blood_infused_enhanced_iron_ingot", "neovitae:tabula_robur", "evilcraft:dark_power_gem", "cataclysm:ancient_metal_ingot", "cataclysm:black_steel_ingot", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "vampirism",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "neovitae_sanguine",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "wild_hunts",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "so_intro",
                "title": "Throne of the Sanguine Overlord",
                "subtitle": "Unite Vampire Lord, Blood Mage & Boss Slayer",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_sanguineoverlord",
                "reward": "vampirism:blood_bottle*4 neovitae:tabula_rasa*4",
                "xp": 60,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Play a boss duelist who never leaves the arena at half health. Kill a boss to trigger the kill heal, then let Boss Echoes top up the systems you carry into the fight.", "Always On: +8% attack damage, +6 max health. Trait: Deal 10% more damage to bosses; kills heal 10% of max health (8s CD). Slot the Occultist emblem in Slot 1 for +10% Elemental Resonance damage (Vampire Lord and Blood Mage match), or Warrior for the same +10% (Boss Slayer matches)."]
            },
            {
                "id": "so_bridge_a",
                "title": "Crimson Vessels & Vitae Slates",
                "subtitle": "Vampire Lord + Blood Mage bridge",
                "x": 2.5,
                "y": -2.5,
                "deps": ["so_intro"],
                "item": "vampirism:blood_infused_iron_ingot*4 neovitae:tabula_robur*2 evilcraft:dark_tank",
                "icon": "neovitae:tabula_robur",
                "reward": "evilcraft:condensed_blood*6 vampirism:vampire_fang*4",
                "xp": 170,
                "shape": "square",
                "desc": ["Press mob organs into Bloody Mass with Create Vampirism, then forge Tabula Robur in the Hellfire Forge from Bloody Mass, Tabula Rasa, and crushed Dark Gem. Each craft makes 2 slates for your altar upgrades.", "Fill the Dark Tank with blood for your EvilCraft machines. Boss Echoes tops up carried fluid containers when a boss dies, so enter every arena with an empty container slot."]
            },
            {
                "id": "so_bridge_b",
                "title": "Hellfire Forge & Black Steel",
                "subtitle": "Blood Mage + Boss Slayer bridge",
                "x": 2.5,
                "y": 0.0,
                "deps": ["so_intro"],
                "item": "neovitae:hellfire_forge evilcraft:dark_power_gem*2 cataclysm:black_steel_ingot*2",
                "icon": "evilcraft:dark_power_gem",
                "reward": "cataclysm:black_steel_ingot*2 minecraft:experience_bottle*8",
                "xp": 180,
                "shape": "square",
                "desc": ["Build the Hellfire Forge and carry Dark Power Gems. Loot Black Steel Ingots from Cataclysm chests and carry at least 2 into every boss contract.", "Black Steel plate and blood-fueled gems let a Blood Mage stay in melee range long enough for the kill heal to pay off."]
            },
            {
                "id": "so_bridge_c",
                "title": "Enhanced Blood & Desert Sight",
                "subtitle": "Vampire Lord + Boss Slayer bridge",
                "x": 2.5,
                "y": 2.5,
                "deps": ["so_intro"],
                "item": "vampirism:blood_infused_enhanced_iron_ingot*2 vampiresdelight:blood_wine_bottle*2 cataclysm:desert_eye",
                "icon": "vampirism:blood_infused_enhanced_iron_ingot",
                "reward": "vampiresdelight:blood_pie*2 minecraft:golden_carrot*6",
                "xp": 160,
                "shape": "square",
                "desc": ["Craft Enhanced Blood-Infused Iron shapeless from 1 Blood-Infused Iron Ingot, 1 Condensed Blood, 1 Black Steel Ingot, and 1 Redstone for 3 ingots. This Vyx-Craft recipe replaces the slow Pure Blood grind.", "Drink Blood Wine Bottles to restore your blood saturation between pulls. Craft an Eye of Desert to find the Cursed Pyramid in the sand."]
            },
            {
                "id": "so_trial",
                "title": "Trial of the Ancient Remnant",
                "subtitle": "Optional Boss Trial",
                "x": 5.0,
                "y": 0.0,
                "deps": ["so_bridge_a", "so_bridge_b", "so_bridge_c"],
                "item": "cataclysm:ancient_metal_ingot",
                "icon": "cataclysm:ancient_metal_ingot",
                "reward": "neovitae:tabula_robur*4 minecraft:experience_bottle*16",
                "xp": 300,
                "shape": "diamond",
                "desc": ["Follow the Eye of Desert to a Cursed Pyramid guarded by Koboletons and Wadjets. Awaken the Ancient Remnant inside with a Necklace of the Desert.", "Break its Ancient Metal Block drop into nine ingots and hold one Ancient Metal Ingot. Pack knockback resistance and a full Dark Tank for its lunges and sandstorms."]
            },
            {
                "id": "so_capstone",
                "title": "Crest of the Sanguine Overlord",
                "subtitle": "Craft & attune into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["so_trial"],
                "item": "vyx:crest_sanguineoverlord",
                "icon": "vyx:crest_sanguineoverlord",
                "reward": "vampiresdelight:blood_wine_bottle*4 minecraft:experience_bottle*20",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Enhanced Blood-Infused Iron, Tabula Robur, Dark Power Gem, Ancient Metal Ingot, Black Steel Ingot, and a Tier 3 Catalyst in a shapeless recipe to forge the Crest of the Sanguine Overlord.", "Right-click the Crest to attune it into Slot 2 for +8% attack damage, +6 max health, +10% boss damage, and 10% max-health healing on kills (8s CD). Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_bloodknight",
        "group": "apex_occult",
        "title": "Blood Knight",
        "icon": "vyx:crest_bloodknight",
        "crest": ["vampirism:blood_infused_iron_ingot", "vampiresdelight:blood_pie", "silentgear:crimson_steel_ingot", "simplyswords:runic_tablet", "hexerei:blood_sigil", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "vampirism",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "silent_gear_forging",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "hexerei",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "bk_intro",
                "title": "Oath of the Blood Knight",
                "subtitle": "Unite Vampire Lord, Blade-Forged Knight & Dark Covenist",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_bloodknight",
                "reward": "vampirism:blood_bottle*4 silentgear:crimson_iron_ingot*4",
                "xp": 60,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Play an armored vampire knight. Swing the wide runic claymore in melee to trigger Wither and kill heals, and eat Blood Pie to keep your blood saturation up.", "Always On: +8% attack damage, +3 armor, +2 max health. Trait: Kills heal 10% max health (10s CD) and melee strikes have a 15% chance to inflict Wither for 4s. Slot Occultist in Slot 1 for +10% Elemental Resonance damage (Vampire Lord and Dark Covenist match), or Warrior for +10% (Blade-Forged Knight matches)."]
            },
            {
                "id": "bk_bridge_a",
                "title": "Blood-Pressed Crimson Steel",
                "subtitle": "Vampire Lord + Blade-Forged Knight bridge",
                "x": 2.5,
                "y": -2.5,
                "deps": ["bk_intro"],
                "item": "vampirism:blood_infused_iron_ingot*4 hexerei:blood_bottle*2 silentgear:crimson_steel_ingot*2",
                "icon": "silentgear:crimson_steel_ingot",
                "reward": "silentgear:crimson_repair_kit vampirism:vampire_fang*4",
                "xp": 170,
                "shape": "square",
                "desc": ["Craft 4 Dark Power Gems shapeless from 1 Blood Pie, 1 Crimson Iron Ingot, 1 Hexerei Blood Bottle, and 1 Dark Gem. This Vyx-Craft recipe links your vampire kitchen, Silent Gear metal, and Hexerei cauldron.", "Alloy Crimson Iron into Crimson Steel Ingots for heavy plate. Hold 4 Blood-Infused Iron Ingots and 2 Crimson Steel Ingots plus the bottled blood to prove the full line."]
            },
            {
                "id": "bk_bridge_b",
                "title": "Runic Edges & Blood Sigils",
                "subtitle": "Blade-Forged Knight + Dark Covenist bridge",
                "x": 2.5,
                "y": 0.0,
                "deps": ["bk_intro"],
                "item": "simplyswords:runic_claymore hexerei:blood_sigil hexerei:infused_fabric*2",
                "icon": "simplyswords:runic_claymore",
                "reward": "simplyswords:runic_tablet hexerei:dried_belladonna_flowers*4",
                "xp": 180,
                "shape": "square",
                "desc": ["Smith a Runic Claymore: use a Runic Tablet as the template on a Netherite Claymore with a diamond as the addition. Wide cleave swings give Wither procs more targets per swing.", "Set a Blood Sigil in your Hexerei Mixing Cauldron. Entities jumping in the cauldron give blood you can bottle for the Dark Power Gem recipe and coven brews."]
            },
            {
                "id": "bk_bridge_c",
                "title": "Bloodlust Brews & Rations",
                "subtitle": "Vampire Lord + Dark Covenist bridge",
                "x": 2.5,
                "y": 2.5,
                "deps": ["bk_intro"],
                "item": "vampiresdelight:blood_pie*2 hexalia:brew_of_bloodlust hexerei:mixing_cauldron",
                "icon": "vampiresdelight:blood_pie",
                "reward": "vampiresdelight:blood_syrup*4 minecraft:nether_wart*8",
                "xp": 190,
                "shape": "square",
                "desc": ["Brew a Brew of Bloodlust in a Hexalia small cauldron from mandrake, spirit powder, tree resin, and rotten flesh. Drink it before long boss fights that drain your blood fast.", "Bake Blood Pies and keep Blood Syrup in your pack. Food triggers no trait by itself, but a fed vampire does not lose melee pressure mid-fight."]
            },
            {
                "id": "bk_trial",
                "title": "Duel Helvar, the Underworld Knight",
                "subtitle": "Optional Boss Trial",
                "x": 5.0,
                "y": 0.0,
                "deps": ["bk_bridge_a", "bk_bridge_b", "bk_bridge_c"],
                "item": "block_factorys_bosses:knight_sword",
                "icon": "block_factorys_bosses:knight_sword",
                "reward": "silentgear:crimson_steel_ingot*4 minecraft:experience_bottle*16",
                "xp": 300,
                "shape": "diamond",
                "desc": ["Seek an Underworld Arena deep in the Nether and unlock its door with an Underworld Arena Key. Bring fire resistance, Crimson Steel plate, and shield timing against Helvar's sweeping soul slashes.", "Counterattack during his recovery frames between blade waves. Hold Helvar's Knight Sword, guaranteed on victory and able to launch slashes on right-click."]
            },
            {
                "id": "bk_capstone",
                "title": "Crest of the Blood Knight",
                "subtitle": "Craft & attune into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["bk_trial"],
                "item": "vyx:crest_bloodknight",
                "icon": "vyx:crest_bloodknight",
                "reward": "vampiresdelight:blood_pie*4 minecraft:experience_bottle*20",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Blood-Infused Iron, Blood Pie, Crimson Steel Ingot, Runic Tablet, Blood Sigil, and a Tier 3 Catalyst in a shapeless recipe to forge the Crest of the Blood Knight.", "Right-click the Crest to attune it into Slot 2 for +8% attack damage, +3 armor, +2 max health, 10% kill healing (10s CD), and a 15% Wither chance on melee strikes. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_warlock",
        "group": "apex_occult",
        "title": "Warlock",
        "icon": "vyx:crest_warlock",
        "crest": ["irons_spellbooks:arcane_ingot", "create_wizardry:arcane_sheet", "occultism:afrit_essence", "goety:mystic_core", "draconicevolution:module_core", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "irons_spellbooks",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "occultism",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "divinerpg",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "wl_intro",
                "title": "The Warlock's Forbidden Pact",
                "subtitle": "Unite Battlemage, Demonologist & Divine Champion",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_warlock",
                "reward": "irons_spellbooks:arcane_ingot*2 goety:ectoplasm*4",
                "xp": 60,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Play a glass cannon caster. Cast Iron's spells to farm spell kills, which pay out mana and Goety soul energy, then spend as the Apex boss bonus piles on.", "Always On: +15% spell power, +50 max mana, -4 max health. Trait: Spell kills restore 35 mana, grant 15 Goety soul energy, and deal +8% bonus damage to bosses. Slot Archmage, Occultist, or Warrior in Slot 1 for +10% Elemental Resonance damage (each parent matches a different main path)."]
            },
            {
                "id": "wl_bridge_a",
                "title": "Pressed Arcana & Afrit Ash",
                "subtitle": "Battlemage + Demonologist bridge",
                "x": 2.5,
                "y": -2.5,
                "deps": ["wl_intro"],
                "item": "irons_spellbooks:arcane_ingot*4 create_wizardry:arcane_sheet*4 occultism:afrit_essence",
                "icon": "occultism:afrit_essence",
                "reward": "irons_spellbooks:epic_ink*2 occultism:chalk_purple",
                "xp": 170,
                "shape": "square",
                "desc": ["Press Arcane Ingots into Arcane Sheets with a Create Mechanical Press. Sheets and ingots both feed Iron's spellbook upgrades.", "Craft Afrit Essence shapeless from 1 Infernal Spirit, 1 Hallowed Gold Ingot, 1 Spirit-Attuned Gem, and 1 Blaze Rod for 2 essence. This Vyx-Craft recipe replaces the full Occultism summon grind."]
            },
            {
                "id": "wl_bridge_b",
                "title": "Mystic Cores & Draconium",
                "subtitle": "Demonologist + Divine Champion bridge",
                "x": 2.5,
                "y": 0.0,
                "deps": ["wl_intro"],
                "item": "goety:mystic_core*2 occultism:chalk_red draconicevolution:draconium_core",
                "icon": "goety:mystic_core",
                "reward": "draconicevolution:draconium_ingot*6 minecraft:blaze_rod*6",
                "xp": 160,
                "shape": "square",
                "desc": ["Burn impure red chalk in spirit fire to make red chalk for Occultism rituals, and forge Goety Mystic Cores. Craft a Draconium Core from Draconium Ingots, gold, and diamonds for the Divine side of the pact.", "Combine 1 Epic Ink, 1 Afrit Essence, 1 Torridite Ingot, and 1 Mystic Core shapeless for 2 Legendary Ink. Keep the ink for your highest Iron's spells."]
            },
            {
                "id": "wl_bridge_c",
                "title": "Flame Runes & Divine Arcana",
                "subtitle": "Battlemage + Divine Champion bridge",
                "x": 2.5,
                "y": 2.5,
                "deps": ["wl_intro"],
                "item": "irons_spellbooks:fire_rune*2 divinerpg:arcanium*4 draconicevolution:module_core",
                "icon": "divinerpg:arcanium",
                "reward": "irons_spellbooks:eldritch_manuscript minecraft:experience_bottle*8",
                "xp": 165,
                "shape": "square",
                "desc": ["Extract Arcanium from raw Arcanium in a DivineRPG extractor and inscribe Iron's Fire Runes for your fire spell rotation. Fire spells are your main spell-kill engine before boss pulls.", "Craft a Module Core from draconium, gold, iron, and redstone for Draconic modules. Draconic defenses offset the -4 max health from this Crest."]
            },
            {
                "id": "wl_trial",
                "title": "Summon the Apostle",
                "subtitle": "Optional Boss Trial • Tier 3 Boss",
                "x": 5.0,
                "y": 0.0,
                "deps": ["wl_bridge_a", "wl_bridge_b", "wl_bridge_c"],
                "item": {
                    "type": "kill",
                    "entity": "goety:apostle",
                    "value": 1
                },
                "icon": "goety:unholy_blood",
                "reward": "goety:unholy_fabric*2 minecraft:experience_bottle*16",
                "xp": 300,
                "shape": "diamond",
                "desc": ["Build a Sabbath Ritual ring around your Dark Altar: 16 obsidian, 8 crying obsidian, and 4 soul fires. The ritual also takes a Crone Hat from a Crone, a Malefic Helm from a Heresiarch, a Warlock Sash from a Warlock, and an Infernal Tome from a Heretic, activated with a netherite ingot. Summon the Apostle, a Tier 3 Goety boss, and expect arrows, Hell Blasts, and teleports.", "At half health it heals and calls meteors. Kill it to claim Unholy Blood for Lichdom work."]
            },
            {
                "id": "wl_capstone",
                "title": "Crest of the Warlock",
                "subtitle": "Craft & attune into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["wl_trial"],
                "item": "vyx:crest_warlock",
                "icon": "vyx:crest_warlock",
                "reward": "irons_spellbooks:epic_ink*4 minecraft:experience_bottle*20",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Arcane Ingot, Arcane Sheet, Afrit Essence, Mystic Core, Module Core, and a Tier 3 Catalyst in a shapeless recipe to forge the Crest of the Warlock.", "Right-click the Crest to attune it into Slot 2 for +15% spell power, +50 max mana, -4 max health, +8% boss damage, and 35 mana plus 15 Goety soul energy on every spell kill. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_plaguewitch",
        "group": "apex_occult",
        "title": "Plague Witch",
        "icon": "vyx:crest_plaguewitch",
        "crest": ["hexerei:infused_fabric", "hexalia:ghost_powder", "goety:cursed_ingot", "tombstone:grave_dust", "undergarden:utherium_crystal", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "hexerei",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "goety",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "hexalia",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "pw_intro",
                "title": "Blight of the Plague Witch",
                "subtitle": "Unite Dark Covenist, Necromancer & Verdant Druid",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_plaguewitch",
                "reward": "tombstone:grave_dust*8 goety:ectoplasm*4",
                "xp": 60,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Play a swarm caster who never fights alone. Raise undead with Goety, brew curses in Hexalia cauldrons, and let every hit roll for Wither while your summons hit harder.", "Always On: +8% spell power, +4 max health. Trait: Hits have an 18% chance to apply Wither for 5s; your nearby undead summons gain Strength I. Slot Occultist in Slot 1 for +10% Elemental Resonance damage (Dark Covenist and Necromancer match), or Primordial for +10% (Verdant Druid matches)."]
            },
            {
                "id": "pw_bridge_a",
                "title": "Infused Cloth & Grave Poppets",
                "subtitle": "Dark Covenist + Necromancer bridge",
                "x": 2.5,
                "y": -2.5,
                "deps": ["pw_intro"],
                "item": "hexerei:infused_fabric*4 goety:cursed_ingot*4 tombstone:voodoo_poppet",
                "icon": "tombstone:voodoo_poppet",
                "reward": "goety:brew_bag hexerei:dried_belladonna_flowers*4",
                "xp": 170,
                "shape": "square",
                "desc": ["Run iron through a Goety Cursed Infuser fed by mob souls to make Cursed Ingots. Infused Fabric from your Hexerei cauldron covers the coven wardrobe side.", "Activate a Voodoo Poppet on a grave soul before risky delves. It prevents your next death once, which buys your undead swarm time to finish the pull."]
            },
            {
                "id": "pw_bridge_b",
                "title": "Swarm Focuses & Rot Crystals",
                "subtitle": "Necromancer + Verdant Druid bridge",
                "x": 2.5,
                "y": 0.0,
                "deps": ["pw_intro"],
                "item": "goety:swarm_focus goety:wither_skull_focus undergarden:utherium_crystal*2",
                "icon": "goety:wither_skull_focus",
                "reward": "undergarden:cloggrum_ingot*6 goety:spirit_fabric*4",
                "xp": 180,
                "shape": "square",
                "desc": ["Craft a Swarm Focus from an empty focus, rotten flesh, and corpse blossoms. Pair it with a Wither Skull Focus and cast through your Goety focuses while undead hold the front line.", "Mine utherium ore in the Undergarden for utheric clusters, then convert clusters to Utherium Crystals in an infuser. Your Crest gives nearby undead Strength I, so spend focuses on numbers, not on staying alive yourself."]
            },
            {
                "id": "pw_bridge_c",
                "title": "Gravebloom & Wither Candles",
                "subtitle": "Dark Covenist + Verdant Druid bridge",
                "x": 2.5,
                "y": 2.5,
                "deps": ["pw_intro"],
                "item": "hexalia:ghost_powder*4 hexalia:brew_of_gravebloom hexalia:wither_candle_skull",
                "icon": "hexalia:brew_of_gravebloom",
                "reward": "hexalia:foul_sac*2 hexalia:mandrake_stew*2",
                "xp": 190,
                "shape": "square",
                "desc": ["Craft Ghost Powder shapeless from dried belladonna, grave dust, ectoplasm, and salt for 4 powder. This Vyx-Craft recipe joins your witch garden, Tombstone graves, and Goety kills.", "Brew a Brew of Gravebloom in a Hexalia small cauldron from spirit powder, rotten flesh, witchweed, and bone meal. Craft a Wither Candle Skull for blight rituals and carry Mandrake Stew to recover health."]
            },
            {
                "id": "pw_trial",
                "title": "Fell the Withered Abomination",
                "subtitle": "Optional Boss Trial",
                "x": 5.0,
                "y": 0.0,
                "deps": ["pw_bridge_a", "pw_bridge_b", "pw_bridge_c"],
                "item": "legendary_monsters:withered_bone",
                "icon": "legendary_monsters:withered_bone",
                "reward": "tombstone:grave_dust*12 minecraft:experience_bottle*16",
                "xp": 300,
                "shape": "diamond",
                "desc": ["Craft an Eye of Soul by surrounding an ender pearl with four soul sand, then follow it across the Nether to the Soul Fortress Remains. Bring milk or cleansing charms for wither and heavy armor for its charges.", "Stay clear of sweeping wither blasts while your Strength I undead burn it down. Hold the Withered Bone guaranteed on defeat, used for the Withered Scythe and Ribcage."]
            },
            {
                "id": "pw_capstone",
                "title": "Crest of the Plague Witch",
                "subtitle": "Craft & attune into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["pw_trial"],
                "item": "vyx:crest_plaguewitch",
                "icon": "vyx:crest_plaguewitch",
                "reward": "hexalia:brew_of_gravebloom*2 minecraft:experience_bottle*20",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Infused Fabric, Ghost Powder, Cursed Ingot, Grave's Dust, Utherium Crystal, and a Tier 3 Catalyst in a shapeless recipe to forge the Crest of the Plague Witch.", "Right-click the Crest to attune it into Slot 2 for +8% spell power, +4 max health, an 18% Wither chance (5s) on hits, and Strength I for nearby undead summons. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_gravehunter",
        "group": "apex_occult",
        "title": "Grave Hunter",
        "icon": "vyx:crest_gravehunter",
        "crest": ["malum:hallowed_gold_ingot", "tombstone:impregnated_diamond", "cataclysm:black_steel_ingot", "mowziesmobs:naga_fang", "simplybows:upgrades/reinforced_bow_frame", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "malum",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "arsenal_combat",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "wild_hunts",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "gh_intro",
                "title": "The Grave Hunter's Contract",
                "subtitle": "Unite Soul Reaper, Boss Slayer & Ranger",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_gravehunter",
                "reward": "malum:spirit_jar*2 minecraft:ender_pearl*4",
                "xp": 60,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Play a long-range finisher. Open at range with bow and crossbow, then switch to burst damage when a boss falls below 35% health to cash the execute bonus.", "Always On: +6% crit chance, +8% projectile damage, +5% attack damage. Trait: Deal 14% more damage to bosses and enemies below 35% health. Slot Warrior in Slot 1 for +10% Elemental Resonance damage (Ranger and Boss Slayer match), or Occultist for +10% (Soul Reaper matches)."]
            },
            {
                "id": "gh_bridge_a",
                "title": "Boss Echoes & Black Steel",
                "subtitle": "Soul Reaper + Boss Slayer bridge",
                "x": 2.5,
                "y": -2.5,
                "deps": ["gh_intro"],
                "item": "malum:soulwoven_pouch evilcraft:dark_power_gem*2 cataclysm:black_steel_ingot*2",
                "icon": "malum:soulwoven_pouch",
                "reward": "malum:wicked_spirit*6 cataclysm:black_steel_ingot*2",
                "xp": 170,
                "shape": "square",
                "desc": ["Carry a Soulwoven Pouch into every boss fight. Boss Echoes fills the pouch with spirits when a boss dies, which you spend at Malum altars without a separate harvest run.", "Pair Dark Power Gems with Cataclysm Black Steel looted from Cataclysm chests. Both fund the trophy kit that the trial and Crest recipe need."]
            },
            {
                "id": "gh_bridge_b",
                "title": "Venom Fangs & Siege Bolts",
                "subtitle": "Boss Slayer + Ranger bridge",
                "x": 2.5,
                "y": 0.0,
                "deps": ["gh_intro"],
                "item": "mowziesmobs:naga_fang*2 bosses_of_mass_destruction:charged_ender_pearl spartan_weaponry_unofficial:heavy_crossbow_diamond_strengthened",
                "icon": "spartan_weaponry_unofficial:heavy_crossbow_diamond_strengthened",
                "reward": "minecraft:golden_apple*2 minecraft:experience_bottle*8",
                "xp": 180,
                "shape": "square",
                "desc": ["Take Naga Fangs from Mowzie's Naga. Blink with the Charged Ender Pearl to reposition, then gain brief resistance after teleporting between shots.", "Shoot from clean sightlines with the Diamond-Strengthened Heavy Crossbow. Below 35% health, every bolt hits with the execute bonus once attuned."]
            },
            {
                "id": "gh_bridge_c",
                "title": "Impregnated Strings & Gold",
                "subtitle": "Soul Reaper + Ranger bridge",
                "x": 2.5,
                "y": 2.5,
                "deps": ["gh_intro"],
                "item": "tombstone:impregnated_diamond*2 malum:hallowed_gold_ingot*4 simplybows:upgrades/enchanted_bow_string",
                "icon": "simplybows:upgrades/enchanted_bow_string",
                "reward": "malum:eldritch_spirit*4 tombstone:scroll_of_preservation",
                "xp": 190,
                "shape": "square",
                "desc": ["Craft Impregnated Diamonds shapeless from 1 Hallowed Gold Ingot, 1 Naga Fang, 1 Spartan iron arrow, and 1 diamond for 2 diamonds. This Vyx-Craft recipe is the Ranger and Soul Reaper half of your Crest.", "Fit an Enchanted Bow String to your main bow. Carrying Tombstone gear also pays Knowledge of Death on boss kills through Boss Echoes."]
            },
            {
                "id": "gh_trial",
                "title": "Claim the Possessed Paladin",
                "subtitle": "Optional Boss Trial • T3 Trophy",
                "x": 5.0,
                "y": 0.0,
                "deps": ["gh_bridge_a", "gh_bridge_b", "gh_bridge_c"],
                "item": "legendary_monsters:corrupted_soul",
                "icon": "legendary_monsters:corrupted_soul",
                "reward": "malum:wicked_spirit*8 minecraft:experience_bottle*16",
                "xp": 300,
                "shape": "diamond",
                "desc": ["Craft an Eye of Ghost from soul torches and an ender pearl to find the underground Collapsed Kingdom. Duel the two-phase Possessed Paladin and kite its sword combos.", "Hold the Corrupted Soul dropped on victory, your T3 trophy and a reagent for Simply Swords Runic Tablets."]
            },
            {
                "id": "gh_capstone",
                "title": "Crest of the Grave Hunter",
                "subtitle": "Craft & attune into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["gh_trial"],
                "item": "vyx:crest_gravehunter",
                "icon": "vyx:crest_gravehunter",
                "reward": "malum:hallowed_gold_ingot*4 minecraft:experience_bottle*20",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Hallowed Gold Ingot, Impregnated Diamond, Black Steel Ingot, Naga Fang, Reinforced Bow-Frame, and a Tier 3 Catalyst in a shapeless recipe to forge the Crest of the Grave Hunter.", "Right-click the Crest to attune it into Slot 2 for +6% crit chance, +8% projectile damage, +5% attack damage, and +14% damage to bosses and enemies below 35% health. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_soulreaver",
        "group": "apex_occult",
        "title": "Soul Reaver",
        "icon": "vyx:crest_soulreaver",
        "crest": ["malum:soul_stained_steel_ingot", "malum:void_salts", "irons_spellbooks:blood_rune", "neovitae:tabula_robur", "evilcraft:condensed_blood", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "malum",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "irons_spellbooks",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "neovitae_sanguine",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "sr_intro",
                "title": "Edge of the Soul Reaver",
                "subtitle": "Unite Soul Reaper, Battlemage & Blood Mage",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_soulreaver",
                "reward": "malum:spirit_jar*2 evilcraft:condensed_blood*4",
                "xp": 60,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Play a melee spellweaver. Swing the wide scythe to refill mana on every melee hit, cast blood spells to spend it, and let the 12% heal procs keep you in the fight.", "Always On: +8% spell power, +6% crit chance, +4 max health. Trait: Melee hits restore 4 mana and have a 12% chance to heal 2 health. Slot Occultist in Slot 1 for +10% Elemental Resonance damage (Soul Reaper and Blood Mage match), or Archmage for +10% (Battlemage matches)."]
            },
            {
                "id": "sr_bridge_a",
                "title": "Soul-Stained Scythe & Runes",
                "subtitle": "Soul Reaper + Battlemage bridge",
                "x": 2.5,
                "y": -2.5,
                "deps": ["sr_intro"],
                "item": "malum:soul_stained_steel_scythe malum:soul_stained_steel_ingot*4 irons_spellbooks:blood_rune*2",
                "icon": "malum:soul_stained_steel_scythe",
                "reward": "malum:hex_ash*6 irons_spellbooks:arcane_ingot*2",
                "xp": 170,
                "shape": "square",
                "desc": ["Forge a Soul-Stained Steel Scythe and ingots at your Malum spirit setups. Wide scythe swings hit several targets per swing, so mana and heal procs scale with pack size.", "Inscribe Iron's Blood Runes for your spell list. Alternate scythe cleaves with blood spells instead of drinking mana potions mid-fight."]
            },
            {
                "id": "sr_bridge_b",
                "title": "Blood Staff & Spellbreaker",
                "subtitle": "Battlemage + Blood Mage bridge",
                "x": 2.5,
                "y": 0.0,
                "deps": ["sr_intro"],
                "item": "irons_spellbooks:blood_staff irons_spellbooks:spellbreaker neovitae:blood_orb_apprentice",
                "icon": "irons_spellbooks:blood_staff",
                "reward": "neovitae:tabula_robur*2 minecraft:lapis_lazuli*12",
                "xp": 180,
                "shape": "square",
                "desc": ["Upgrade your blood orb through the NeoVitae altar tiers to Apprentice and carry the Blood Staff for blood spells. Keep the Spellbreaker for melee outside spell range.", "Melee hits restore 4 mana once attuned, so one scythe combo pays for the next blood spell. Stock Tabula Robur slates for the next altar tier."]
            },
            {
                "id": "sr_bridge_c",
                "title": "Void Salts & Sentient Steel",
                "subtitle": "Soul Reaper + Blood Mage bridge",
                "x": 2.5,
                "y": 2.5,
                "deps": ["sr_intro"],
                "item": "malum:void_salts*4 neovitae:sentient_sword evilcraft:blood_extractor",
                "icon": "malum:void_salts",
                "reward": "malum:refined_soulstone*6 evilcraft:condensed_blood*4",
                "xp": 190,
                "shape": "square",
                "desc": ["Offer Hex Ash through Malum's Void Favor to refine Void Salts. Run a Sentient Sword awakened in the Hellfire Forge from an iron sword and a petty spiritus gem.", "Set an EvilCraft Blood Extractor where dungeon mobs die. Kills feed Malum spirits, Demon Will, and stored blood at the same time."]
            },
            {
                "id": "sr_trial",
                "title": "Trial of Daemonium Doloris",
                "subtitle": "Optional Boss Trial • Tier 3 Boss",
                "x": 5.0,
                "y": 0.0,
                "deps": ["sr_bridge_a", "sr_bridge_b", "sr_bridge_c"],
                "item": {
                    "type": "kill",
                    "entity": "neovitae:daemonium_doloris",
                    "value": 1
                },
                "icon": "neovitae:frozen_marrow_shard",
                "reward": "malum:void_salts*6 minecraft:experience_bottle*16",
                "xp": 300,
                "shape": "diamond",
                "desc": ["Breach the Edge of the Demon Realm, then perform the Highway to Hell ritual to enter the Endless Demon Realm dungeon. Carry a Mine Entrance Key forged from a Tabula Animata, echo shard, diamond, and simple dungeon key, or looted in dungeon chests.", "Unlock the Foreman's chamber and defeat Daemonium Doloris, the Tier 3 boss. It drops Frozen Marrow Shards and raw demonite for your blood kit."]
            },
            {
                "id": "sr_capstone",
                "title": "Crest of the Soul Reaver",
                "subtitle": "Craft & attune into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["sr_trial"],
                "item": "vyx:crest_soulreaver",
                "icon": "vyx:crest_soulreaver",
                "reward": "malum:soul_stained_steel_ingot*4 minecraft:experience_bottle*20",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Soul-Stained Steel Ingot, Void Salts, Blood Rune, Tabula Robur, Condensed Blood, and a Tier 3 Catalyst in a shapeless recipe to forge the Crest of the Soul Reaver.", "Right-click the Crest to attune it into Slot 2 for +8% spell power, +6% crit chance, +4 max health, 4 mana on melee hit, and a 12% chance to heal 2 health per strike. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_abyssalsovereign",
        "group": "apex_occult",
        "title": "Abyssal Sovereign",
        "icon": "vyx:crest_abyssalsovereign",
        "crest": ["goety:rotting_focus", "goety_cataclysm:abyss_essence", "aquamirae:abyssal_amethyst", "bettertridents:trident_fragment", "neovitae:blood_tank", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "goety",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "realms_t4",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "neovitae_sanguine",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "as_intro",
                "title": "Crown of the Abyssal Sovereign",
                "subtitle": "Unite Necromancer, Abyssal Mariner & Blood Mage",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_abyssalsovereign",
                "reward": "aquamirae:fin*4 goety:ectoplasm*4",
                "xp": 60,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Play an undead deep-sea commander. Raise a drowned host, fight submerged for the water damage bonus, and let Strength I and Resistance I turn summons into the front line.", "Always On: +4 max health, +3 armor, +40 max mana. Trait: Water Breathing and +14% damage in water; nearby summons gain Strength I and Resistance I. Slot Occultist in Slot 1 for +10% Elemental Resonance damage (Necromancer and Blood Mage match), or Primordial for +10% (Abyssal Mariner matches)."]
            },
            {
                "id": "as_bridge_a",
                "title": "Drowned Hosts & Ice Mazes",
                "subtitle": "Necromancer + Abyssal Mariner bridge",
                "x": 2.5,
                "y": -2.5,
                "deps": ["as_intro"],
                "item": "goety:necro_staff goety_cataclysm:abyssal_orb_focus aquamirae:abyssal_amethyst*2",
                "icon": "aquamirae:abyssal_amethyst",
                "reward": "aquamirae:fin*4 minecraft:prismarine_shard*8",
                "xp": 170,
                "shape": "square",
                "desc": ["Raise undead with a Necro Staff and an Abyssal Orb Focus. Take Abyssal Amethyst from the Maze Mother in the Ice Maze, or from treasure pouches in frozen chests opened with Captain Cornelia's Frozen Key.", "Craft Ship Graveyard Echoes shapeless from 2 ectoplasm, 1 condensed blood, and 1 fin for 3 echoes. Spend echoes on Aquamirae gear before the Sunken City trial."]
            },
            {
                "id": "as_bridge_b",
                "title": "Tempest Trident & Crimson Tides",
                "subtitle": "Abyssal Mariner + Blood Mage bridge",
                "x": 2.5,
                "y": 0.0,
                "deps": ["as_intro"],
                "item": "aquamirae:shell_horn cataclysm:abyssal_sacrifice evilcraft:bucket_blood",
                "icon": "aquamirae:shell_horn",
                "reward": "bettertridents:trident_fragment evilcraft:condensed_blood*4",
                "xp": 160,
                "shape": "square",
                "desc": ["Find a Shell Horn in frozen pirate ships and blow it near open icy water in the Ice Maze to summon Captain Cornelia. Fight her from the water so your summoned host soaks her shockwaves.", "Craft an Abyssal Sacrifice shapeless from a heart of the sea, nautilus shell, athame, coral, and diamond, emerald, iron, and gold blocks plus an amethyst block. Convert an Essentia Vitae Bucket into a bucket of EvilCraft blood. Save the reward Trident Fragment for your Crest."]
            },
            {
                "id": "as_bridge_c",
                "title": "Rotting Focus & Blood Tanks",
                "subtitle": "Necromancer + Blood Mage bridge",
                "x": 2.5,
                "y": 2.5,
                "deps": ["as_intro"],
                "item": "goety:rotting_focus goety_cataclysm:abyss_essence*2 neovitae:blood_tank",
                "icon": "goety_cataclysm:abyss_essence",
                "reward": "goety:spirit_fabric*4 neovitae:tabula_robur*2",
                "xp": 190,
                "shape": "square",
                "desc": ["Carry a Rotting Focus for Goety decay spells and gather Abyss Essence from The Leviathan. Store blood in a Blood Tank for rituals back on shore.", "Your summons gain Strength I and Resistance I near you once attuned. March them ahead into shipwrecks while you cast from the water line."]
            },
            {
                "id": "as_trial",
                "title": "Conquer The Leviathan",
                "subtitle": "Optional Boss Trial",
                "x": 5.0,
                "y": 0.0,
                "deps": ["as_bridge_a", "as_bridge_b", "as_bridge_c"],
                "item": "cataclysm:abyssal_egg",
                "icon": "cataclysm:abyssal_egg",
                "reward": "aquamirae:abyssal_amethyst*4 minecraft:experience_bottle*18",
                "xp": 280,
                "shape": "diamond",
                "desc": ["Follow an Eye of Abyss across deep oceans to a Sunken City. Offer your Abyssal Sacrifice at the Altar of Abyss to wake The Leviathan. Pack Depth Strider, Respiration, and Night Vision.", "Dodge its dimensional rifts and crushing bite while your bolstered drowned servants hold it. Hold the Abyssal Egg dropped on victory, alongside Tidal Claws."]
            },
            {
                "id": "as_capstone",
                "title": "Crest of the Abyssal Sovereign",
                "subtitle": "Craft & attune into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["as_trial"],
                "item": "vyx:crest_abyssalsovereign",
                "icon": "vyx:crest_abyssalsovereign",
                "reward": "goety_cataclysm:abyss_essence*4 minecraft:experience_bottle*20",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Rotting Focus, Abyss Essence, Abyssal Amethyst, Trident Fragment, Blood Tank, and a Tier 3 Catalyst in a shapeless recipe to forge the Crest of the Abyssal Sovereign.", "Right-click the Crest to attune it into Slot 2 for +4 max health, +3 armor, +40 max mana, Water Breathing and +14% water damage, plus Strength I and Resistance I for nearby summons. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_dreadmechanist",
        "group": "apex_occult",
        "title": "Dread Mechanist",
        "icon": "vyx:crest_dreadmechanist",
        "crest": ["goety:cursed_ingot", "goety:spirit_fabric", "create_connected:control_chip", "create:precision_mechanism", "occultism:spirit_attuned_gem", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "goety",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "create_production",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "occultism",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "dm_intro",
                "title": "Foundry of the Dread Mechanist",
                "subtitle": "Unite Necromancer, Contraption Engineer & Demonologist",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_dreadmechanist",
                "reward": "create:brass_ingot*8 goety:ectoplasm*4",
                "xp": 60,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Play a factory necromancer. Automate Cursed Ingots and brass parts with Create lines, staff the floor with bound demons and undead, and let kills refund Goety soul energy.", "Always On: +3 armor, +0.75 block reach, +40 max mana. Trait: Nearby summons gain Strength I; spell and melee kills grant 12 Goety soul energy. Slot Occultist in Slot 1 for +10% Elemental Resonance damage (Necromancer and Demonologist match), or Engineer for +10% (Contraption Engineer matches)."]
            },
            {
                "id": "dm_bridge_a",
                "title": "Cursed Infusers & Brass Gears",
                "subtitle": "Necromancer + Contraption Engineer bridge",
                "x": 2.5,
                "y": -2.5,
                "deps": ["dm_intro"],
                "item": "goety:cursed_infuser goety:cursed_ingot*4 create:precision_mechanism*2",
                "icon": "create:precision_mechanism",
                "reward": "create:brass_ingot*6 goety:spirit_fabric*4",
                "xp": 170,
                "shape": "square",
                "desc": ["Feed iron into a Goety Cursed Infuser above a mob spawner to mass-produce Cursed Ingots from harvested souls. Assemble Create Precision Mechanisms on a brass line next door.", "Cursed Ingots feed summoning focuses and dark machine casings. Keep spare precision mechanisms for your Crest recipe."]
            },
            {
                "id": "dm_bridge_b",
                "title": "Blaze Furnaces & Spirit Vaults",
                "subtitle": "Contraption Engineer + Demonologist bridge",
                "x": 2.5,
                "y": 0.0,
                "deps": ["dm_intro"],
                "item": "create:blaze_burner create_connected:control_chip occultism:storage_controller",
                "icon": "create_connected:control_chip",
                "reward": "occultism:chalk_gold minecraft:diamond*2",
                "xp": 180,
                "shape": "square",
                "desc": ["Superheat a Blaze Burner for your brass and steel lines and link a Dimensional Storage Actuator, whose bound Foliot works a dimensional storage matrix. Run Control Chips in your Create sequencing.", "Craft Spirit Fabric shapeless from ectoplasm, a brass sheet, a spirit-attuned gem, and string for 4 fabric. This Vyx-Craft recipe turns factory brass sheet into summoner cloth."]
            },
            {
                "id": "dm_bridge_c",
                "title": "Cursed Cages & Command Focus",
                "subtitle": "Necromancer + Demonologist bridge",
                "x": 2.5,
                "y": 2.5,
                "deps": ["dm_intro"],
                "item": "goety:cursed_cage goety:command_focus occultism:spirit_attuned_gem*3",
                "icon": "occultism:spirit_attuned_gem",
                "reward": "occultism:iesnium_ingot*2 goety:ectoplasm*6",
                "xp": 190,
                "shape": "square",
                "desc": ["Place soul totems in a Cursed Cage to hold souls, and bind servants with a Command Focus: left-click a servant to save it, then right-click a block or entity to send it there.", "Cut Spirit-Attuned Gems for Occultism rituals and direct undead workers onto factory jobs. Kills near your base refund 12 Goety soul energy once attuned."]
            },
            {
                "id": "dm_trial",
                "title": "Dismantle the Nether Gauntlet",
                "subtitle": "Optional Boss Trial • T2 Trophy",
                "x": 5.0,
                "y": 0.0,
                "deps": ["dm_bridge_a", "dm_bridge_b", "dm_bridge_c"],
                "item": "bosses_of_mass_destruction:blazing_eye",
                "icon": "bosses_of_mass_destruction:blazing_eye",
                "reward": "create:precision_mechanism*2 minecraft:experience_bottle*16",
                "xp": 300,
                "shape": "diamond",
                "desc": ["Explore Incendium's Nether wastes for a Gauntlet Arena. Drink fire resistance, shatter the seal to wake the Nether Gauntlet, and punish its glowing open eye whenever it reveals itself.", "Let Strength I undead draw its sweeping hands while you shoot the eye. Loot the Blazing Eye from the victory chest, your Tier 2 trophy."]
            },
            {
                "id": "dm_capstone",
                "title": "Crest of the Dread Mechanist",
                "subtitle": "Craft & attune into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["dm_trial"],
                "item": "vyx:crest_dreadmechanist",
                "icon": "vyx:crest_dreadmechanist",
                "reward": "occultism:spirit_attuned_gem*4 minecraft:experience_bottle*20",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Cursed Ingot, Spirit Fabric, Control Chip, Precision Mechanism, Spirit-Attuned Gem, and a Tier 3 Catalyst in a shapeless recipe to forge the Crest of the Dread Mechanist.", "Right-click the Crest to attune it into Slot 2 for +3 armor, +0.75 block reach, +40 max mana, Strength I for nearby summons, and 12 Goety soul energy on spell and melee kills. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    }
]
