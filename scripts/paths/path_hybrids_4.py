"""Apex Specializations (batch 4): the 8 apex_primal triple-combined trees.

Moonseer, Wild Warden, Wyrmbinder, Cursebreaker, Tidecaller, Soul Skinner,
Relic Tamer, and Hex Stalker.
"""

TREES = [
    {
        "slug": "hybrid_moonseer",
        "group": "apex_primal",
        "title": "Moonseer",
        "icon": "vyx:crest_moonseer",
        "crest": ["astralsorcery:starmetal_ingot", "eternal_starlight:aethersent_ingot", "werewolves:white_pelt", "hexerei:moon_dust", "hexalia:celestial_bloom", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "astral_sorcery",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "werewolves",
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
                "id": "ms_intro",
                "title": "Moonseer Awakening",
                "subtitle": "Stargazer + Werewolf + Verdant Druid • 3 Gateways Required",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_moonseer",
                "reward": "astralsorcery:stardust*4 hexerei:moon_dust*4",
                "xp": 60,
                "shape": "hexagon",
                "desc": ["Play a night-sky werewolf mage. Fight outdoors after dark with Strength I, Regeneration I, and Night Vision, and cast starlight spells from the same open ground.", "Always On: +7% attack damage, +7% spell power, +4% movement speed. Trait: Strength I, Regeneration I, and Night Vision at night under the open sky. Slot Primordial or Archmage in Slot 1 for +10% Elemental Resonance damage."]
            },
            {
                "id": "ms_bridge_a",
                "title": "Celestial Fang",
                "subtitle": "Stargazer + Werewolf • Starlight meets lunar hunt",
                "x": 2.5,
                "y": -2.5,
                "deps": ["ms_intro"],
                "item": "astralsorcery:starmetal_ingot*2 werewolves:werewolf_tooth*2",
                "icon": "werewolves:werewolf_tooth",
                "reward": "astralsorcery:stardust*4 werewolves:pelt*2",
                "xp": 170,
                "shape": "square",
                "desc": ["Smelt Starmetal Ingots from raw starmetal and take Werewolf Teeth from an Alpha Werewolf. Infuse a dark pelt with liquid starlight to make a white pelt. Open-air fights after dusk line up with the Crest trait conditions.", "Keep spare ingots for the Crest. Teeth also feed werewolf pack upgrades on the Alpha Werewolf path."]
            },
            {
                "id": "ms_bridge_b",
                "title": "Wolfsbane & Moonward",
                "subtitle": "Werewolf + Verdant Druid • Lunar herbs and silver wards",
                "x": 2.5,
                "y": 0.0,
                "deps": ["ms_intro"],
                "item": "werewolves:wolfsbane*2 hexalia:moonward_ring",
                "icon": "hexalia:moonward_ring",
                "reward": "hexalia:mandrake_stew*2 werewolves:liver*2",
                "xp": 180,
                "shape": "square",
                "desc": ["Gather wolfsbane, or grow it with a Hexalia nature ritual from an oxeye daisy, salt, spirit powder, silver nuggets, and bone meal. Find a Moonward Ring for your druid kit. Carry Mandrake Stew on night hunts so food healing stacks with the night-sky Regeneration.", "The Moonward Ring protects against Darkness and Blindness, so wear it while you learn the werewolf forms on the parent path."]
            },
            {
                "id": "ms_bridge_c",
                "title": "Starlit Grove",
                "subtitle": "Stargazer + Verdant Druid • Aethersent and celestial flora",
                "x": 2.5,
                "y": 2.5,
                "deps": ["ms_intro"],
                "item": "eternal_starlight:aethersent_ingot*2 hexalia:celestial_crystal*2",
                "icon": "hexalia:celestial_crystal",
                "reward": "hexalia:celestial_bloom*2 eternal_starlight:thermal_springstone*4",
                "xp": 160,
                "shape": "square",
                "desc": ["Smelt Aethersent Ingots from raw aethersent dropped by Aethersent Golems in Eternal Starlight. Make Celestial Crystals with a Hexalia nature ritual: an amethyst shard center with glowstone dust, quartz, and lapis lazuli offerings. Work both outdoors after dusk, where the trait is active.", "Craft Stardust shapeless from illumination powder, a werewolves silver ingot, a celestial crystal, and lapis for 4 stardust. Save one Celestial Bloom for the Crest."]
            },
            {
                "id": "ms_trial",
                "title": "Trial of the Lunar Monstrosity",
                "subtitle": "Optional Boss Trial • Tier 3 Boss",
                "x": 5.0,
                "y": 0.0,
                "deps": ["ms_bridge_a", "ms_bridge_b", "ms_bridge_c"],
                "item": {
                    "type": "kill",
                    "entity": "eternal_starlight:lunar_monstrosity",
                    "value": 1
                },
                "icon": "eternal_starlight:lunar_berries",
                "reward": "minecraft:experience_bottle*20 minecraft:golden_apple*3",
                "xp": 280,
                "shape": "diamond",
                "desc": ["Search Eternal Starlight for a Cursed Garden and wake the Lunar Monstrosity, a Tier 3 boss. Bring fire weapons or fire spells and scorch its thorny hide to break its heavy defenses.", "Watch for spore clouds and vine eruptions across the garden floor. Kill it at night under the open sky to prove the Moonseer build."]
            },
            {
                "id": "ms_capstone",
                "title": "Crest of the Moonseer",
                "subtitle": "Craft & attune the Moonseer Crest into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["ms_trial"],
                "item": "vyx:crest_moonseer",
                "icon": "vyx:crest_moonseer",
                "reward": "minecraft:experience_bottle*24 astralsorcery:starmetal_ingot*2",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Starmetal Ingot, Aethersent Ingot, White Pelt, Moon Dust, Celestial Bloom, and a Tier 3 Catalyst in a shapeless crafting grid to forge the Moonseer Crest.", "Right-click to attune it into Slot 2 for +7% attack damage, +7% spell power, +4% movement speed, and Strength I, Regeneration I, and Night Vision at night under the open sky. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_wildwarden",
        "group": "apex_primal",
        "title": "Wild Warden",
        "icon": "vyx:crest_wildwarden",
        "crest": ["naturalist:antler", "wildernature:bison_horn", "spartan_weaponry_unofficial:large_arrow_quiver", "simplybows:upgrades/enchanted_bow_string", "hexalia:verdant_grimoire", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "arsenal_combat",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "hexalia",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "rpg_adventure",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "ww_intro",
                "title": "Wild Warden Calling",
                "subtitle": "Beast Tamer + Ranger + Verdant Druid • 3 Gateways Required",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_wildwarden",
                "reward": "minecraft:arrow*32 farmersdelight:chicken_sandwich*4",
                "xp": 60,
                "shape": "hexagon",
                "desc": ["Play a bow-led pack hunter. Send tamed companions into melee, shoot from cover outdoors for Regeneration I, and let mounts and pets soak hits with Resistance I.", "Always On: +10% projectile damage, +4 max health, +6% movement speed. Trait: Regeneration I outdoors; your tamed companions and mounts gain Resistance I and Strength I. Slot Primordial or Warrior in Slot 1 for +10% Elemental Resonance damage."]
            },
            {
                "id": "ww_bridge_a",
                "title": "Trail Pack & Broadheads",
                "subtitle": "Beast Tamer + Ranger • Field gear for long hunts",
                "x": 2.5,
                "y": -2.5,
                "deps": ["ww_intro"],
                "item": "naturalist:knapsack wildernature:diamond_ammunition*4",
                "icon": "wildernature:diamond_ammunition",
                "reward": "naturalist:cooked_venison*8 minecraft:arrow*24",
                "xp": 170,
                "shape": "square",
                "desc": ["Pack a Naturalist Knapsack for field storage and load WilderNature diamond ammunition for long hunts. Let your pack hold ground in the open while you volley from cover.", "Eat the cooked venison from the reward. A fed hunter and fed companions stay out between contracts longer."]
            },
            {
                "id": "ww_bridge_b",
                "title": "Living Draw & Thornbrew",
                "subtitle": "Ranger + Verdant Druid • Enchanted strings and bark elixirs",
                "x": 2.5,
                "y": 0.0,
                "deps": ["ww_intro"],
                "item": "simplybows:upgrades/enchanted_bow_string hexalia:brew_of_spikeskin",
                "icon": "simplybows:upgrades/enchanted_bow_string",
                "reward": "hexalia:rustic_bottle*4 minecraft:amethyst_shard*6",
                "xp": 180,
                "shape": "square",
                "desc": ["Craft Enchanted Bow Strings shapeless from an antler, Critters and Companions silk, mutavis, and string for 4 strings. This Vyx-Craft recipe makes 4 strings at once, so fit one to your main bow.", "Brew a Brew of Spikeskin in a Hexalia small cauldron from rabbage, an iron nugget, sweet berries, and tree resin. It punishes anything that closes into melee while you draw."]
            },
            {
                "id": "ww_bridge_c",
                "title": "Warden's Pelt & Grove Idol",
                "subtitle": "Beast Tamer + Verdant Druid • Armored hides and living wards",
                "x": 2.5,
                "y": 2.5,
                "deps": ["ww_intro"],
                "item": "wildernature:fur_cloak hexalia:clarity_idol",
                "icon": "wildernature:fur_cloak",
                "reward": "naturalist:fur*6 hexalia:salt*8",
                "xp": 190,
                "shape": "square",
                "desc": ["Earn a Fur Cloak from the Winter Pelt guild commission by hunting 30 swift foxes, and carry a Clarity Idol to clear the sky on pack expeditions. Outdoor Regeneration I does the healing once attuned, so stay in open terrain.", "Keep salt for Hexalia brews. The pair proves beast and druid gear in one kit."]
            },
            {
                "id": "ww_trial",
                "title": "Trial of the Wilds: Sirok",
                "subtitle": "Optional Boss Trial",
                "x": 5.0,
                "y": 0.0,
                "deps": ["ww_bridge_a", "ww_bridge_b", "ww_bridge_c"],
                "item": "block_factorys_bosses:sandworm_gauntlet",
                "icon": "block_factorys_bosses:sandworm_gauntlet",
                "reward": "minecraft:experience_bottle*20 minecraft:golden_carrot*12",
                "xp": 300,
                "shape": "diamond",
                "desc": ["Scout wide Overworld deserts for a sunken Sandworm Nest and bring mobility boots and poison antidotes. Keep moving across open sand so Sirok's underground ambushes never trap you.", "Strike Sirok during its surfaced lunge and recovery windows while sidestepping poison barrages. Hold the Sirok Gauntlet guaranteed on defeat."]
            },
            {
                "id": "ww_capstone",
                "title": "Crest of the Wild Warden",
                "subtitle": "Craft & attune the Wild Warden Crest into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["ww_trial"],
                "item": "vyx:crest_wildwarden",
                "icon": "vyx:crest_wildwarden",
                "reward": "minecraft:experience_bottle*24 spartan_weaponry_unofficial:large_arrow_quiver",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Antler, Bison Horn, Large Arrow Quiver, Enchanted Bow String, Verdant Grimoire, and a Tier 3 Catalyst in a shapeless crafting grid to forge the Wild Warden Crest.", "Right-click to attune it into Slot 2 for +10% projectile damage, +4 max health, +6% movement speed, outdoor Regeneration I, and Resistance I + Strength I for tamed companions and mounts. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_wyrmbinder",
        "group": "apex_primal",
        "title": "Wyrmbinder",
        "icon": "vyx:crest_wyrmbinder",
        "crest": ["iceandfire:dragonsteel_fire_ingot", "iceandfire:sea_serpent_fang", "irons_spellbooks:cinder_essence", "cataclysm_spellbooks:abyss_spell_book", "aquamirae:abyssal_amethyst", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "iceandfire",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "irons_spellbooks",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "realms_t4",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "wb_intro",
                "title": "Wyrmbinder Oath",
                "subtitle": "Dragonlord + Battlemage + Abyssal Mariner • 3 Gateways Required",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_wyrmbinder",
                "reward": "irons_spellbooks:blank_rune*2 iceandfire:dragonbone*4",
                "xp": 60,
                "shape": "hexagon",
                "desc": ["Play a dragon-back battle mage. Cast fire and abyss spells, stay mounted or submerged, and let burning targets take the extra 12% damage.", "Always On: +9% spell power, +3 armor toughness, burn time halved. Trait: Deal 12% more damage while mounted, underwater, or against burning targets. Slot Primordial or Archmage in Slot 1 for +10% Elemental Resonance damage."]
            },
            {
                "id": "wb_bridge_a",
                "title": "Flamebound Sigils",
                "subtitle": "Dragonlord + Battlemage • Dragonblood etched into spell runes",
                "x": 2.5,
                "y": -2.5,
                "deps": ["wb_intro"],
                "item": "iceandfire:fire_dragon_blood*2 irons_spellbooks:fire_rune*2",
                "icon": "irons_spellbooks:fire_rune",
                "reward": "irons_spellbooks:cinder_essence*2 iceandfire:dragon_meal*4",
                "xp": 170,
                "shape": "square",
                "desc": ["Bottle fire dragon blood by interacting with a dragon corpse while holding an empty bottle. Inscribe Iron's Fire Runes to aim your fire spell rotation at burning targets. Forge one fire dragonsteel ingot in a dragon forge from iron and fire dragon blood for the Crest.", "Craft Cinder Essence shapeless from fire dragon blood, arcane essence, blue sea serpent scales, and a blaze rod for 3 essence. Save one for the Crest."]
            },
            {
                "id": "wb_bridge_b",
                "title": "Tempest Runecraft",
                "subtitle": "Battlemage + Abyssal Mariner • Deep-sea sorcery",
                "x": 2.5,
                "y": 0.0,
                "deps": ["wb_intro"],
                "item": "cataclysm_spellbooks:abyssal_upgrade_orb aquamirae:rune_of_the_storm",
                "icon": "cataclysm_spellbooks:abyssal_upgrade_orb",
                "reward": "cataclysm_spellbooks:abyssal_rune*2 aquamirae:abyssal_amethyst*2",
                "xp": 165,
                "shape": "square",
                "desc": ["Upgrade an abyss spell with a Cataclysm Spellbooks abyssal upgrade orb and loot a Rune of the Storm from a frozen chest in the Ice Maze. Attach the rune at a smithing table to deal 40% more damage in cold biomes. Cast abyss and storm spells underwater, where the Crest bonus applies.", "Stock Abyssal Amethysts from the reward for the Crest and for Seashelf infusions on the parent path."]
            },
            {
                "id": "wb_bridge_c",
                "title": "Fang & Trident",
                "subtitle": "Dragonlord + Abyssal Mariner • Sky wyrms and ocean serpents",
                "x": 2.5,
                "y": 2.5,
                "deps": ["wb_intro"],
                "item": "iceandfire:dragonbone_sword iceandfire:tide_trident",
                "icon": "iceandfire:tide_trident",
                "reward": "iceandfire:sea_serpent_fang*4 iceandfire:sea_serpent_scales_blue*4",
                "xp": 160,
                "shape": "square",
                "desc": ["Craft a Tide Trident from three sea serpent fangs, sea serpent scales, a trident, a diamond, and dragonbone, then carry it with a dragonbone sword for mounted melee. Mounted and underwater are both bonus conditions, so switch weapons with the terrain.", "Save a Sea Serpent Fang from coastal hunts for the Crest recipe."]
            },
            {
                "id": "wb_trial",
                "title": "Trial of the Ice Dragon",
                "subtitle": "Optional Boss Trial • Tier 3 Boss",
                "x": 5.0,
                "y": 0.0,
                "deps": ["wb_bridge_a", "wb_bridge_b", "wb_bridge_c"],
                "item": {
                    "type": "kill",
                    "entity": "iceandfire:ice_dragon",
                    "value": 1
                },
                "icon": "iceandfire:ice_dragon_heart",
                "reward": "minecraft:experience_bottle*24 minecraft:golden_apple*3",
                "xp": 290,
                "shape": "diamond",
                "desc": ["Search frozen plains, snowy mountains, and underground ice caverns for wild Ice Dragon roosts and dens. Bring fire weapons, ranged damage, and cold resistance.", "Kill the ice dragon and harvest its corpse for scales, blood, and its Ice Dragon Heart. Fire damage also serves the burning-target bonus on this build."]
            },
            {
                "id": "wb_capstone",
                "title": "Crest of the Wyrmbinder",
                "subtitle": "Craft & attune the Wyrmbinder Crest into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["wb_trial"],
                "item": "vyx:crest_wyrmbinder",
                "icon": "vyx:crest_wyrmbinder",
                "reward": "minecraft:experience_bottle*24 irons_spellbooks:upgrade_orb",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Fire Dragonsteel Ingot, Sea Serpent Fang, Cinder Essence, Abyss Spell Book, Abyssal Amethyst, and a Tier 3 Catalyst in a shapeless crafting grid to forge the Wyrmbinder Crest.", "Right-click to attune it into Slot 2 for +9% spell power, +3 armor toughness, halved burn time, and +12% damage while mounted, underwater, or against burning foes. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_cursebreaker",
        "group": "apex_primal",
        "title": "Cursebreaker",
        "icon": "vyx:crest_cursebreaker",
        "crest": ["hexerei:dried_sage_bundle", "hexalia:purity_idol", "relics:relic_experience_bottle", "artifacts:antidote_vessel", "werewolves:wolfsbane", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "hexerei",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "relics",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "werewolves",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "cb_intro",
                "title": "Cursebreaker Ward",
                "subtitle": "Dark Covenist + Relic Hunter + Alpha Werewolf • 3 Gateways Required",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_cursebreaker",
                "reward": "relics:relic_experience_bottle*4 hexerei:sage_seed*4",
                "xp": 60,
                "shape": "hexagon",
                "desc": ["Play a hex-warded treasure hunter. Eat mid-fight to cleanse a harmful effect and heal, and let luck plus kill drops from relics fuel the next delve.", "Always On: +2 luck, +6% attack damage, +6% movement speed. Trait: Eating cleanses a negative effect and heals 2 HP (20s CD); 4% chance for kills to drop Relic XP Bottles. Slot Occultist, Warrior, or Primordial in Slot 1 for +10% Elemental Resonance damage."]
            },
            {
                "id": "cb_bridge_a",
                "title": "Ward-Smoked Relics",
                "subtitle": "Dark Covenist + Relic Hunter • Purify cursed finds",
                "x": 2.5,
                "y": -2.5,
                "deps": ["cb_intro"],
                "item": "hexerei:herb_drying_rack artifacts:cross_necklace",
                "icon": "artifacts:cross_necklace",
                "reward": "hexerei:dried_sage_bundle*2 relics:relic_experience_bottle*4",
                "xp": 170,
                "shape": "square",
                "desc": ["Cure sage on a Hexerei herb drying rack and wear an Artifacts Cross Necklace, which extends your invincibility ticks after taking damage. Keep one dried sage bundle for the Crest.", "Craft Moon Dust shapeless from dried sage, jade, a dark pelt, and glowstone dust for 4 dust. This Vyx-Craft recipe joins coven herbs, jewelry, and werewolf hide."]
            },
            {
                "id": "cb_bridge_b",
                "title": "Trophy Belt & Fang",
                "subtitle": "Relic Hunter + Alpha Werewolf • Loot fast, strike hard",
                "x": 2.5,
                "y": 0.0,
                "deps": ["cb_intro"],
                "item": "relics:hunting_belt werewolves:werewolf_tooth*2",
                "icon": "relics:hunting_belt",
                "reward": "apotheosis:gem_dust*6 werewolves:pelt*2",
                "xp": 180,
                "shape": "square",
                "desc": ["Wear a Hunting Belt beside tamed beasts: their strikes hit harder, and at the Leader rank nearby pets reduce your damage taken, up to 5 pets. It also raises your maximum equipped charms. Find a Hunting Belt in village chests.", "Spend Relic Experience Bottles to level curios early. Extra luck does the rest in treasure rooms."]
            },
            {
                "id": "cb_bridge_c",
                "title": "Purging Brew & Silver Pelt",
                "subtitle": "Dark Covenist + Alpha Werewolf • Cleanse every hex mid-fight",
                "x": 2.5,
                "y": 2.5,
                "deps": ["cb_intro"],
                "item": "hexalia:mandrake_stew*2 werewolves:white_pelt",
                "icon": "hexalia:mandrake_stew",
                "reward": "hexalia:purity_idol werewolves:wolfsbane*2",
                "xp": 190,
                "shape": "square",
                "desc": ["Simmer Mandrake Stew and eat it during fights: once attuned, eating cleanses one negative effect and heals 2 HP on a 20s cooldown. Carry stew, not only potions.", "Take a White Pelt from an Alpha Werewolf for lunar beast form. The reward Purity Idol and wolfsbane go straight into the Crest."]
            },
            {
                "id": "cb_trial",
                "title": "Hexed Trial: Lord Pumpkinhead",
                "subtitle": "Optional Boss Trial",
                "x": 5.0,
                "y": 0.0,
                "deps": ["cb_bridge_a", "cb_bridge_b", "cb_bridge_c"],
                "item": "born_in_chaos_v1:soulbane",
                "icon": "born_in_chaos_v1:soulbane",
                "reward": "minecraft:experience_bottle*20 relics:relic_experience_bottle*6",
                "xp": 300,
                "shape": "diamond",
                "desc": ["Craft an Infernal Evil Pumpkin from an evil carved pumpkin, a smoldering infernal ember, and a candle. Place and ignite it at night on a wide, well-lit battlefield and pack fire resistance.", "Battle through the mounted Felsteed charge, dismounted pumpkin barrages, and final floating head phase. Hold Soulbane, guaranteed from the final phase."]
            },
            {
                "id": "cb_capstone",
                "title": "Crest of the Cursebreaker",
                "subtitle": "Craft & attune the Cursebreaker Crest into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["cb_trial"],
                "item": "vyx:crest_cursebreaker",
                "icon": "vyx:crest_cursebreaker",
                "reward": "minecraft:experience_bottle*24 relics:relic_experience_bottle*8",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Dried Sage Bundle, Purity Idol, Relic Experience Bottle, Antidote Vessel, Wolfsbane, and a Tier 3 Catalyst in a shapeless crafting grid to forge the Cursebreaker Crest.", "Right-click to attune it into Slot 2 for +2 luck, +6% attack damage, +6% movement speed, eat-to-cleanse (+2 HP, 20s CD), and a 4% kill chance for Relic XP Bottles. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_tidecaller",
        "group": "apex_primal",
        "title": "Tidecaller",
        "icon": "vyx:crest_tidecaller",
        "crest": ["aquamirae:shell_horn", "bettertridents:trident_fragment", "ars_nouveau:source_gem_block", "ars_nouveau:apprentice_spell_book", "railways:portable_fuel_interface", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "ars_nouveau",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "steam_n_rails",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "realms_t4",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "tc_intro",
                "title": "Tidecaller Charter",
                "subtitle": "Abyssal Mariner + Source Weaver + Rail Baron • 3 Gateways Required",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_tidecaller",
                "reward": "ars_nouveau:source_gem*6 create:track*16",
                "xp": 60,
                "shape": "hexagon",
                "desc": ["Play a port mage who runs spells and freight on one timetable. Cast glyphs at the coast, ride rails inland, and use spell-kill haste to build the next terminal faster.", "Always On: +8% spell power, +50 max mana, +6% movement speed. Trait: Dolphin's Grace & Water Breathing in water; spell kills grant Speed I and Haste I for 8s. Slot Primordial, Archmage, or Engineer in Slot 1 for +10% Elemental Resonance damage."]
            },
            {
                "id": "tc_bridge_a",
                "title": "Tidal Source Brazier",
                "subtitle": "Abyssal Mariner + Source Weaver • Deep echoes fuel glyphs",
                "x": 2.5,
                "y": -2.5,
                "deps": ["tc_intro"],
                "item": "aquamirae:ship_graveyard_echo*2 ars_nouveau:ritual_brazier",
                "icon": "aquamirae:ship_graveyard_echo",
                "reward": "ars_nouveau:source_gem_block*2 aquamirae:fin*4",
                "xp": 170,
                "shape": "square",
                "desc": ["Collect Ship Graveyard Echoes from Aquamirae mobs in frozen oceans and build an Ars Nouveau ritual brazier at the harbor. Anchor storm spells and Source relays where the water trait is active.", "Craft water essence shapeless from a fin, source gem, copper casing, and prismarine crystals for 3 essence. Keep a Source Gem Block from the reward for the Crest."]
            },
            {
                "id": "tc_bridge_b",
                "title": "Glyph Freight Relay",
                "subtitle": "Source Weaver + Rail Baron • Automate arcane port logistics",
                "x": 2.5,
                "y": 0.0,
                "deps": ["tc_intro"],
                "item": "arseng:source_acceptor create:package_frogport",
                "icon": "arseng:source_acceptor",
                "reward": "create:packager ars_nouveau:source_jar",
                "xp": 180,
                "shape": "square",
                "desc": ["Pair an Ars Energistique source acceptor with a Create package frogport. Source and rail parcels then move between shoreline docks and inland factories on addresses.", "Spell kills grant Speed I and Haste I for 8s once attuned. Lay track and stock terminals during that window instead of idling at the dock."]
            },
            {
                "id": "tc_bridge_c",
                "title": "Coastal Signal Line",
                "subtitle": "Abyssal Mariner + Rail Baron • Chart waves and rail timetables",
                "x": 2.5,
                "y": 2.5,
                "deps": ["tc_intro"],
                "item": "aquamirae:echo_compass railways:conductor_whistle",
                "icon": "railways:conductor_whistle",
                "reward": "railways:track_coupler*2 bettertridents:trident_fragment",
                "xp": 190,
                "shape": "square",
                "desc": ["Carry an Aquamirae echo compass on Ice Maze wreck hunts and a Steam 'n' Rails conductor whistle on your freight line. Navigation and timetables share one kit slot.", "Stash the reward Trident Fragment. It is a required Crest ingredient with no other source on this page."]
            },
            {
                "id": "tc_trial",
                "title": "Storm Trial: Scylla",
                "subtitle": "Optional Boss Trial • Tier 3 Boss",
                "x": 5.0,
                "y": 0.0,
                "deps": ["tc_bridge_a", "tc_bridge_b", "tc_bridge_c"],
                "item": "cataclysm:essence_of_the_storm",
                "icon": "cataclysm:essence_of_the_storm",
                "reward": "minecraft:experience_bottle*24 minecraft:diamond*4",
                "xp": 295,
                "shape": "diamond",
                "desc": ["Craft an Eye of Storm from prismarine shards and crystals, a water bucket, diamonds, an eye of ender, and a lightning rod. Follow it to the Acropolis suspended high above deep oceans and bring flight or elytra plus fast glyph combos.", "Weather Scylla's hurricane lunges, lightning volleys, and anchor throws across the sky arena. Hold the Essence of the Storm guaranteed on defeat."]
            },
            {
                "id": "tc_capstone",
                "title": "Crest of the Tidecaller",
                "subtitle": "Craft & attune the Tidecaller Crest into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["tc_trial"],
                "item": "vyx:crest_tidecaller",
                "icon": "vyx:crest_tidecaller",
                "reward": "minecraft:experience_bottle*24 create:track*32",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Shell Horn, Trident Fragment, Source Gem Block, Apprentice Spell Book, Portable Fuel Interface, and a Tier 3 Catalyst in a shapeless crafting grid to forge the Tidecaller Crest.", "Right-click to attune it into Slot 2 for +8% spell power, +50 max mana, +6% movement speed, Dolphin's Grace and Water Breathing in water, and Speed I + Haste I for 8s on spell kills. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_soulskinner",
        "group": "apex_primal",
        "title": "Soul Skinner",
        "icon": "vyx:crest_soulskinner",
        "crest": ["malum:soul_stained_steel_ingot", "evilcraft:vengeance_ring", "werewolves:dark_pelt", "forbidden_arcanus:aureal_bottle", "enderscape:nebulite", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "malum",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "werewolves",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "forbidden_arcanus",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "ss_intro",
                "title": "Soul Skinner Pact",
                "subtitle": "Soul Reaper + Alpha Werewolf + Rift Arcanist • 3 Gateways Required",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_soulskinner",
                "reward": "malum:wicked_spirit*4 waystones:warp_dust*4",
                "xp": 60,
                "shape": "hexagon",
                "desc": ["Play a planar predator. Hunt spirits and weakened targets in outer dimensions, where the damage reduction applies, and finish fights below 35% health for the execute bonus.", "Always On: +6% crit chance, +7% attack damage, +6% movement speed. Trait: Take 8% less damage outside the Overworld; deal 12% more damage to enemies below 35% health. Slot Occultist, Primordial, or Archmage in Slot 1 for +10% Elemental Resonance damage."]
            },
            {
                "id": "ss_bridge_a",
                "title": "Feral Spirit Snare",
                "subtitle": "Soul Reaper + Alpha Werewolf • Harvest wicked spirits on the prowl",
                "x": 2.5,
                "y": -2.5,
                "deps": ["ss_intro"],
                "item": "malum:wicked_spirit*4 werewolves:werewolf_minion_charm",
                "icon": "malum:wicked_spirit",
                "reward": "malum:soul_stained_steel_ingot*2 werewolves:dark_pelt",
                "xp": 170,
                "shape": "square",
                "desc": ["As a werewolf lord, take the minion task from a Werewolf Representative: 4 advanced hunters, 6 advanced vampires, and 32 gold ingots pay a Moon Charm. Use it on a werewolf to make it your follower. Your pack softens targets into execute range.", "Harvest wicked spirits with Malum tools on the same hunts. Spend the reward ingots and dark pelt toward the Crest."]
            },
            {
                "id": "ss_bridge_b",
                "title": "Moon-Rift Tracking",
                "subtitle": "Alpha Werewolf + Rift Arcanist • Stalk portals by night",
                "x": 2.5,
                "y": 0.0,
                "deps": ["ss_intro"],
                "item": "werewolves:white_pelt_helmet waystones:warp_dust*4",
                "icon": "waystones:warp_dust",
                "reward": "waystones:bound_scroll*2 werewolves:werewolf_tooth*2",
                "xp": 180,
                "shape": "square",
                "desc": ["Wear a white pelt helmet for werewolf hunts and carry warp dust for Waystone contracts in outer dimensions. The 8% damage reduction outside the Overworld covers the trip in.", "Use the reward bound scrolls to return to a bound waystone with full spirit jars. Keep teeth for pack upgrades."]
            },
            {
                "id": "ss_bridge_c",
                "title": "Planar Soul Harvest",
                "subtitle": "Soul Reaper + Rift Arcanist • Aureal and Enderscape alloys",
                "x": 2.5,
                "y": 2.5,
                "deps": ["ss_intro"],
                "item": "forbidden_arcanus:soul_extractor enderscape:shadoline_ingot*2",
                "icon": "forbidden_arcanus:soul_extractor",
                "reward": "forbidden_arcanus:aureal_bottle*2 enderscape:nebulite*2",
                "xp": 165,
                "shape": "square",
                "desc": ["Carry a Soul Extractor on rift hunts in the End and mine Enderscape shadoline there. Planar materials keep the rift side of the build supplied outside the Overworld.", "Craft Eldritch Spirits shapeless from an umbral spirit, dark pelt, warp dust, and an ender eye for 4 spirits. Set aside the reward aureal bottle and nebulite for the Crest."]
            },
            {
                "id": "ss_trial",
                "title": "Shadow Trial: Dark Doppelganger",
                "subtitle": "Optional Boss Trial • Tier 3 Boss",
                "x": 5.0,
                "y": 0.0,
                "deps": ["ss_bridge_a", "ss_bridge_b", "ss_bridge_c"],
                "item": {
                    "type": "kill",
                    "entity": "darkdoppelganger:dark_doppelganger",
                    "value": 1
                },
                "icon": "darkdoppelganger:shadow_orb",
                "reward": "minecraft:experience_bottle*24 malum:malignant_pewter_ingot*2",
                "xp": 290,
                "shape": "diamond",
                "desc": ["Craft a Shadow Altar and place it in The End. Craft a Shadow Orb from an echo shard, nether star, dragon's breath, ghast tear, and blackstone, then use it to summon your mirror rival.", "The Dark Doppelganger copies your combat rhythm, so burst crits and executes decide the duel. Kill it to prove the Soul Skinner build."]
            },
            {
                "id": "ss_capstone",
                "title": "Crest of the Soul Skinner",
                "subtitle": "Craft & attune the Soul Skinner Crest into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["ss_trial"],
                "item": "vyx:crest_soulskinner",
                "icon": "vyx:crest_soulskinner",
                "reward": "minecraft:experience_bottle*24 enderscape:nebulite*4",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Soul-Stained Steel Ingot, Vengeance Ring, Dark Pelt, Aureal Bottle, Nebulite, and a Tier 3 Catalyst in a shapeless crafting grid to forge the Soul Skinner Crest.", "Right-click to attune it into Slot 2 for +6% crit chance, +7% attack damage, +6% movement speed, 8% less damage outside the Overworld, and +12% execute damage below 35% HP. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_relictamer",
        "group": "apex_primal",
        "title": "Relic Tamer",
        "icon": "vyx:crest_relictamer",
        "crest": ["artifacts:cloud_in_a_bottle", "relics:rider_flute", "crittersandcompanions:dragonfly_wing", "wildernature:deer_trophy", "immersive_aircraft:gyroscope", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "relics",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "aeronautics",
                "x": 2.5,
                "y": 5.0
            },
            {
                "to": "artifacts",
                "x": 5.0,
                "y": -5.0
            }
        ],
        "quests": [
            {
                "id": "rt_intro",
                "title": "Relic Tamer Expedition",
                "subtitle": "Relic Hunter + Beast Tamer + Sky & Sea Architect • 3 Gateways Required",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_relictamer",
                "reward": "relics:relic_experience_bottle*4 create:brass_sheet*8",
                "xp": 60,
                "shape": "hexagon",
                "desc": ["Play a mounted safari collector. Ride or glide to keep Resistance I and Regeneration I on both you and your mount, and spend +2 luck on artifact and relic hunts.", "Always On: +2 luck, +6 safe fall distance, +5% movement speed. Trait: You and your mount gain Resistance I and Regeneration I while riding or gliding. Slot Warrior, Primordial, or Engineer in Slot 1 for +10% Elemental Resonance damage."]
            },
            {
                "id": "rt_bridge_a",
                "title": "Bonded Pack Relics",
                "subtitle": "Relic Hunter + Beast Tamer • Curios built for companions",
                "x": 2.5,
                "y": -2.5,
                "deps": ["rt_intro"],
                "item": "relics:hunting_belt crittersandcompanions:silk_lead",
                "icon": "relics:hunting_belt",
                "reward": "relics:relic_experience_bottle*4 crittersandcompanions:dragonfly_wing*2",
                "xp": 170,
                "shape": "square",
                "desc": ["Wear a Hunting Belt so your tamed animals hit harder. Find one in village chests, or craft it (check EMI). Bring a silk lead for small animals across cliffs, airship decks, and treasure ruins. Craft a silk lead from glow goop and four silk.", "Hold one dragonfly wing from the reward for the Crest recipe."]
            },
            {
                "id": "rt_bridge_b",
                "title": "Sky-Mount Hangar",
                "subtitle": "Beast Tamer + Sky & Sea Architect • Winged steeds and smart props",
                "x": 2.5,
                "y": 0.0,
                "deps": ["rt_intro"],
                "item": "iceandfire:hippogryph_egg aeronautics:smart_propeller",
                "icon": "aeronautics:smart_propeller",
                "reward": "immersive_aircraft:gyroscope create:precision_mechanism*2",
                "xp": 160,
                "shape": "square",
                "desc": ["Tame wild hippogryphs by dropping rabbit feet near them, then breed a tamed pair for a hippogryph egg. Hatch it for a fast living sky-mount on gadget expeditions.", "Assemble a smart propeller for heavier airship hauls beside the living mount. Save the reward gyroscope for the Crest."]
            },
            {
                "id": "rt_bridge_c",
                "title": "Glide-Rig & Biplane",
                "subtitle": "Relic Hunter + Sky & Sea Architect • Relics for high altitude",
                "x": 2.5,
                "y": 2.5,
                "deps": ["rt_intro"],
                "item": "artifacts:helium_flamingo immersive_aircraft:biplane",
                "icon": "immersive_aircraft:biplane",
                "reward": "artifacts:lucky_scarf immersive_aircraft:improved_landing_gear",
                "xp": 190,
                "shape": "square",
                "desc": ["Pair a Helium Flamingo, which lets you fly for a short burst before recharging, with an Immersive Aircraft biplane for island-to-ruin hops. The Crest adds +6 safe fall distance on top of the flamingo once attuned.", "Craft gyroscopes shapeless from sapphire, dragonfly wing, levitite, and a compass for 3 gyroscopes. This Vyx-Craft recipe feeds both flight gear and the Crest."]
            },
            {
                "id": "rt_trial",
                "title": "Sky Trial: Eye of the Storm",
                "subtitle": "Optional Boss Trial",
                "x": 5.0,
                "y": 0.0,
                "deps": ["rt_bridge_a", "rt_bridge_b", "rt_bridge_c"],
                "item": "deep_aether:brass_dungeon_key",
                "icon": "deep_aether:brass_dungeon_key",
                "reward": "minecraft:experience_bottle*20 deep_aether:skyjade*4",
                "xp": 300,
                "shape": "diamond",
                "desc": ["Pilot your mount or airship into Deep Aether and find a Brass Dungeon. Bring knockback resistance and ranged weapons for the Eye of the Storm's wind blasts near ledges.", "Hold the Brass Dungeon Key dropped on defeat, plus bonus skyjade. Wind gusts punish still targets, so keep gliding between shots."]
            },
            {
                "id": "rt_capstone",
                "title": "Crest of the Relic Tamer",
                "subtitle": "Craft & attune the Relic Tamer Crest into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["rt_trial"],
                "item": "vyx:crest_relictamer",
                "icon": "vyx:crest_relictamer",
                "reward": "minecraft:experience_bottle*24 relics:relic_experience_bottle*8",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Cloud in a Bottle, Rider Flute, Dragonfly Wing, Deer Trophy, Gyroscope, and a Tier 3 Catalyst in a shapeless crafting grid to forge the Relic Tamer Crest. Find a Rider Flute in village or cave chests, or craft one. Check EMI for the recipe.", "Right-click to attune it into Slot 2 for +2 luck, +6 safe fall distance, +5% movement speed, and Resistance I + Regeneration I while riding or gliding. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    },
    {
        "slug": "hybrid_hexstalker",
        "group": "apex_primal",
        "title": "Hex Stalker",
        "icon": "vyx:crest_hexstalker",
        "crest": ["goety:brew_bag", "hexerei:sage_burning_plate", "mowziesmobs:naga_fang", "iceandfire:dragonsteel_lightning_ingot", "iceandfire:dragonsteel_fire_ingot", "vyx:tier_3_catalyst"],
        "links": [
            {
                "to": "goety",
                "x": 2.5,
                "y": -5.0
            },
            {
                "to": "iceandfire",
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
                "id": "hs_intro",
                "title": "Hex Stalker Creed",
                "subtitle": "Dark Covenist + Boss Slayer + Dragonlord • 3 Gateways Required",
                "x": 0.0,
                "y": 0.0,
                "deps": [],
                "item": {
                    "type": "checkmark"
                },
                "icon": "vyx:crest_hexstalker",
                "reward": "goety:cursed_ingot*4 iceandfire:dragonbone*4",
                "xp": 60,
                "shape": "hexagon",
                "desc": ["Play a brew-fortified dragon hunter. Drink bloodlust brews into dragon and boss fights, land repeated hits for Wither procs, and cash the boss damage bonus on every arena pull.", "Always On: +8% attack damage, +2 armor toughness, burn time halved. Trait: Deal 10% more damage to bosses; hits have a 15% chance to inflict Wither for 4s. Slot Occultist, Warrior, or Primordial in Slot 1 for +10% Elemental Resonance damage."]
            },
            {
                "id": "hs_bridge_a",
                "title": "Trophy-Brewed Venoms",
                "subtitle": "Dark Covenist + Boss Slayer • Boss reagents in the cauldron",
                "x": 2.5,
                "y": -2.5,
                "deps": ["hs_intro"],
                "item": "goety:brew_bag mowziesmobs:ice_crystal",
                "icon": "goety:brew_bag",
                "reward": "hexerei:sage_burning_plate hexalia:rustic_bottle*4",
                "xp": 170,
                "shape": "square",
                "desc": ["Pack a Goety brew bag so witch brews stay in one slot, and take an ice crystal from Mowzie's Frostmaw as a trophy reagent. Restock the bag before every boss pull.", "Set aside the reward sage burning plate. It is a required Crest ingredient on this page."]
            },
            {
                "id": "hs_bridge_b",
                "title": "Wyrmslayer Alloy",
                "subtitle": "Boss Slayer + Dragonlord • Boss fire meets dragonsteel",
                "x": 2.5,
                "y": 0.0,
                "deps": ["hs_intro"],
                "item": "bosses_of_mass_destruction:blazing_eye iceandfire:dragonsteel_fire_ingot*2",
                "icon": "iceandfire:dragonsteel_fire_ingot",
                "reward": "iceandfire:dragonsteel_lightning_ingot minecraft:netherite_scrap*2",
                "xp": 165,
                "shape": "square",
                "desc": ["Loot a Blazing Eye from the Gauntlet Arena victory chest in the Nether and forge fire dragonsteel ingots in a dragon forge with fire dragon blood. Fire resistance gear covers both arena and dragon fights.", "Keep the reward lightning dragonsteel ingot for the Crest. A boss-ready fire set plus a spare lightning ingot is the full material check."]
            },
            {
                "id": "hs_bridge_c",
                "title": "Hexed Wyrm Call",
                "subtitle": "Dark Covenist + Dragonlord • Bloodlust brews for dragon hunts",
                "x": 2.5,
                "y": 2.5,
                "deps": ["hs_intro"],
                "item": "hexalia:brew_of_bloodlust iceandfire:dragon_horn",
                "icon": "hexalia:brew_of_bloodlust",
                "reward": "iceandfire:dragon_meal*6 hexerei:dried_sage_bundle",
                "xp": 190,
                "shape": "square",
                "desc": ["Brew a Brew of Bloodlust in a Hexalia small cauldron from mandrake, spirit powder, tree resin, and rotten flesh. Drink it before dragon charges, then call your dragon with a dragon horn.", "Stacked on the Crest boss bonus and Wither procs, bloodlust turns long dragon fights into a race you win."]
            },
            {
                "id": "hs_trial",
                "title": "Drake Trial: Infernal Dragon",
                "subtitle": "Optional Boss Trial • Tier 3 Trophy",
                "x": 5.0,
                "y": 0.0,
                "deps": ["hs_bridge_a", "hs_bridge_b", "hs_bridge_c"],
                "item": "block_factorys_bosses:dragon_skull",
                "icon": "block_factorys_bosses:dragon_skull",
                "reward": "minecraft:experience_bottle*24 minecraft:golden_apple*3",
                "xp": 285,
                "shape": "diamond",
                "desc": ["Locate a stone Dragon Tower across plains, savannas, or windswept hills and prepare fire resistance plus ranged weapons before waking the Infernal Dragon.", "Slaying it drops dragon bones and the Ashlord Dragon Skull, a Tier 3 trophy that crafts three fire dragonsteel ingots with a netherite ingot and blaze rod."]
            },
            {
                "id": "hs_capstone",
                "title": "Crest of the Hex Stalker",
                "subtitle": "Craft & attune the Hex Stalker Crest into Slot 2",
                "x": 7.5,
                "y": 0.0,
                "deps": ["hs_trial"],
                "item": "vyx:crest_hexstalker",
                "icon": "vyx:crest_hexstalker",
                "reward": "minecraft:experience_bottle*24 iceandfire:dragonsteel_fire_ingot*2",
                "xp": 380,
                "shape": "hexagon",
                "size": 1.35,
                "desc": ["Combine Brew Bag, Sage Burning Plate, Naga Fang, Lightning Dragonsteel Ingot, Fire Dragonsteel Ingot, and a Tier 3 Catalyst in a shapeless crafting grid to forge the Hex Stalker Crest.", "Right-click to attune it into Slot 2 for +8% attack damage, +2 armor toughness, halved burn time, +10% boss damage, and a 15% chance to inflict Wither for 4s. Shift+Right-Click clears Slot 2 anytime."]
            }
        ]
    }
]
