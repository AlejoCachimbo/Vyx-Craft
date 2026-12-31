"""Hunt Board contracts as (title, target, two paragraphs separated by "|").

KILL_ICONS maps entity hunts to their display items. Other contracts check trophies.
"""

STORY_TIERS = (
    ("b_wroughtnaut", "b_void_blossom", "b_ur_ghast"),
    ("b_valkyrie_queen", "b_vizier", "b_ancient_entity"),
    ("b_wither", "b_fire_dragon", "b_apostle"),
    ("b_warden", "b_dragon", "b_harbinger", "b_twilight_demon"),
    ("b_ignis", "b_ender_guardian"),
)

OPTIONAL_TIERS = (
    ("b_automaton", "b_yeti", "b_umvuthi", "b_chaos_night"),
    ("b_graveyard_lich", "b_night_lich", "b_eots", "b_cornelia", "b_frostmaw",
     "b_sun_spirit", "b_snow_queen", "b_sandworm", "b_kraken", "b_lord_pumpkinhead", "b_krampus"),
    ("b_gauntlet", "b_infernal_dragon", "b_doppelganger", "b_legendary", "b_remnant",
     "b_leviathan", "b_underworld_knight", "b_withered_abomination", "b_scylla"),
    ("b_obsidilith", "b_ender_keeper"),
    ("b_lady_luna",),
)

KILL_ICONS = {
    "b_warden": "minecraft:sculk_shrieker",
    "b_dragon": "minecraft:dragon_head",
    "b_vizier": "goety:soul_ruby",
    "b_apostle": "goety:unholy_blood",
    "b_ender_keeper": "goety:void_shard",
    "b_ancient_entity": "divinerpg:mysterious_clock",
    "b_twilight_demon": "divinerpg:twilight_demon_crystal",
    "b_lady_luna": "divinerpg:moon_clock",
}

HUNTS = {
    "b_wroughtnaut": (
        "Ferrous Wroughtnaut",
        "mowziesmobs:wrought_helmet",
        "Search underground in Overworld forests and mountains for a Wrought Chamber. Bring a shield, strong food, and a spare weapon because this knight only takes real damage from behind during recovery windows.|"
        "Wait for its vertical axe slam, dodge past while the blade is stuck, and strike its exposed back. This item check accepts the Wrought Helm, which drops on a player kill and satisfies a T1 boss slot or makes four Sigils of Socketing with gem dust and a diamond.",
    ),
    "b_automaton": (
        "Bronze Automaton",
        "mobs_of_mythology:automaton_head",
        "Explore mountain biomes for an Automaton Structure guarding this bronze construct. Prepare sturdy armor, food, and knockback control because it hits hard in melee range.|"
        "Pick up the Automaton Head before spending it. Combine it with a gear and a gold ingot to make three Create Precision Mechanisms, or save it for a T1 boss slot.",
    ),
    "b_void_blossom": (
        "Void Blossom",
        "bosses_of_mass_destruction:void_thorn",
        "Craft a Void Lily from a lily of the valley and an amethyst shard, then follow its pollen underground to the boss cavern. Bring a fast axe or pickaxe, torches, and healing food for the spike waves.|"
        "Destroy the glowing thorns on the walls when the flower shields itself so you can finish it off. Hold a Void Thorn from the drop, which fills a T1 boss slot or combines with a Source Gem and amethyst shard for four Source Gem Blocks.",
    ),
    "b_yeti": (
        "Skor, The Yeti",
        "block_factorys_bosses:ice_gauntlet",
        "Look across snowy plains for a Yeti Hideout and pack cold-weather gear, mobility, and strong healing. Skor fights with ground smashes, sweeping punches, leaping slams, and ice-spike barrages.|"
        "Dodge the snowstorm and take the Skor Gauntlet home. Keep it for combat or spend it with Crimson Iron and blaze powder for four Crimson Steel ingots.",
    ),
    "b_umvuthi": (
        "Umvuthi the Sunbird",
        "mowziesmobs:sol_visage",
        "Use Nature’s Compass to find a savanna and search it for an Umvuthana Grove. Prepare fire resistance, ranged damage, and plenty of food before disturbing the shrine and its tribal guards.|"
        "Clear summoned minions and break off solar beams behind cover while chipping down the Sunbird. Hold the Sol Visage dropped on a player kill, which fills a T1 boss slot for the Twilight Key and early Oritech progression.",
    ),
    "b_chaos_night": (
        "Born in Chaos Nightmares",
        "born_in_chaos_v1:dark_metal_ingot",
        "Nightmares patrol the Overworld after dark and gather near Born in Chaos towers and camps. Carry bright torches, a shield, and clean melee gear before hunting Missioners, Fallen Chaos Knights, Nightmare Stalkers, or Skeleton Thrashers.|"
        "Blast Pieces of Dark Metal into nuggets and combine nine into an ingot, or blast a Pile of Dark Metal directly. This item check accepts any Dark Metal Ingot you hold, which satisfies a T1 martial component and crafts dark gear.",
    ),
    "b_graveyard_lich": (
        "Corrupted Champion",
        "graveyard:corruption",
        "Track down a Lich Prison on deep or frozen oceans and gather all three Bone Staff fragments plus a full Vial of Blood filled with a Bone Dagger on villagers. Wait for nightfall on a non-peaceful difficulty to activate the altar.|"
        "Place the middle fragment between the two ends and pour the full vial at night to wake the Corrupted Champion. Hold Corruption, which Graveyard mobs and crypts drop and pack loot also adds directly to the Lich for EvilCraft Dark Power Gems and a T1 dark or boss slot.",
    ),
    "b_night_lich": (
        "Night Lich",
        "bosses_of_mass_destruction:ancient_anima",
        "Follow Soul Stars toward a Night Lich Tower in cold biomes. Bring ranged weapons, ender pearls or mobility, and fire or burst resistance for the floating volley attacks.|"
        "Interrupt telegraphed projectiles and keep moving along the tower rim while wearing down the Lich. Hold Ancient Anima, which fills a T3 boss slot and crafts four Legendary Ink with epic ink and a diamond.",
    ),
    "b_eots": (
        "Eye of the Storm",
        "deep_aether:brass_dungeon_key",
        "Seek a Brass Dungeon in the Deep Aether cloud biomes for the Eye of the Storm, which drops the Brass Dungeon Key, Cold Aerclouds, and bonus Skyjade in this pack. Bring knockback resistance and reliable ranged attacks against its wind charges.|"
        "Hold the Brass Dungeon Key before opening the treasure room. For the separate Medal of Honor recipe, defeat the Valkyrie Queen in a Silver Dungeon without taking a hit.",
    ),
    "b_cornelia": (
        "Captain Cornelia",
        "aquamirae:abyssal_amethyst",
        "Explore frozen ocean Ice Maze shipwrecks to find a Shell Horn, then blow it near water in the Ice Maze to summon Captain Cornelia. Pack frost protection, water breathing, and burst healing for the tight icy waters.|"
        "Cornelia drops a Frozen Key and six to ten Treasure Pouches, each with a chance at Abyssal Amethyst, while Maze Mothers drop two to six directly. Hold Abyssal Amethyst for a T2 boss or martial slot, the Exotic Eye, and two Apothic Seashelves.",
    ),
    "b_frostmaw": (
        "Frostmaw",
        "mowziesmobs:ice_crystal",
        "Search snowy forests, taiga, and tundra biomes for a sleeping Frostmaw guarding its crystal. Bring fire gear, knockback defense, and speed or invisibility if you plan to snatch the prize first.|"
        "You can either kill a Frostmaw that still holds its crystal or try to steal the crystal while it sleeps. Hold the Ice Crystal, which fills a T1 boss slot and crafts eight Relic Experience Bottles with an experience bottle and lapis.",
    ),
    "b_fire_dragon": (
        "Fire Dragon",
        "iceandfire:fire_dragon_heart",
        "Explore deserts, jungles, plains, and stony peaks far from base for surface Fire Dragon Roosts or underground caverns. Bring fire resistance, long-range weapons, and a fireproof escape plan before waking a sleeping dragon.|"
        "After slaying the dragon, harvest its corpse directly to collect blood, bones, scales, and its heart. Hold a Fire Dragon Heart, which fills a T3 boss slot and combines with a T2 tech component for three Fluxite.",
    ),
    "b_gauntlet": (
        "Nether Gauntlet",
        "bosses_of_mass_destruction:blazing_eye",
        "Search the Nether for a Gauntlet Arena and prepare fire resistance, high-mobility boots, and strong melee or bow damage. Clear nearby ledges before breaking the seal so you have clean sightlines.|"
        "Dodge its sweeping hand and strike the open eye when it reveals itself, then loot the arena reward chest afterward. Hold the Blazing Eye from that chest, which fills a T2 boss slot for tier upgrades and T3 realm gates.",
    ),
    "b_infernal_dragon": (
        "Infernal Dragon",
        "block_factorys_bosses:dragon_skull",
        "Look for a Dragon Tower in plains, jungles, swamps, savannas, or windswept hills. Bring fire resistance, projectile cover, and ranged weapons for aerial phases.|"
        "Slay the Infernal Dragon to claim dragon bones and the Ashlord Skull. Hold that skull, which fills a T3 boss slot and crafts three Fire Dragonsteel Ingots with a Netherite ingot and a blaze rod.",
    ),
    "b_doppelganger": (
        "Dark Doppelganger",
        "darkdoppelganger:shadow_orb",
        "Craft a Shadow Altar from obsidian, crying obsidian, eyes of ender, and a lodestone, then place it in The End because the altar only awakens there. Prepare your best End gear and healing because the boss mirrors its challenger.|"
        "Craft the Shadow Orb from an echo shard, Nether Star, dragon breath, ghast tear, and blackstone to trigger the ritual, noting pack loot also gives the boss a 50 percent chance to drop an orb. Hold the orb itself, which fills a T3 boss or martial slot and crafts two Eldritch Manuscripts.",
    ),
    "b_legendary": (
        "Possessed Paladin",
        "legendary_monsters:corrupted_soul",
        "Craft an Eye of Ghost from soul torches and an ender pearl to locate the underground Collapsed Kingdom in forests, birch forests, or plains. Bring strong armor, shield timing, and burst healing for the two-phase duel in its arena.|"
        "Defeat the Possessed Paladin to claim its Soul Great Sword and Corrupted Soul. Hold the Corrupted Soul, which fills a T3 boss or martial slot and pairs with a Withered Horn, Froststeel, and a diamond for two Runic Tablets.",
    ),
    "b_remnant": (
        "Ancient Remnant",
        "cataclysm:ancient_metal_ingot",
        "Use an Eye of Desert to locate a Cursed Pyramid in desert biomes. Pack knockback resistance, strong armor, and healing for the tomb guards and the giant bone guardian inside.|"
        "Break down the Ancient Metal Block dropped by the Ancient Remnant into nine ingots, or collect extra ingots and nuggets from Koboletons, Kobolediators, Wadjets, and desert treasure chests. Hold one ingot, which fits a T3 martial slot.",
    ),
    "b_leviathan": (
        "The Leviathan",
        "cataclysm:abyssal_egg",
        "Follow an Eye of Abyss to a Sunken City across deep oceans and craft an Abyssal Sacrifice from a nautilus shell, Athame, Heart of the Sea, coral, and metal or gem blocks. Bring depth strider, respiration, night vision, and potions suited for underwater combat.|"
        "Offer the Abyssal Sacrifice at the Altar of Abyss inside the Sunken City to summon The Leviathan. Hold the Abyssal Egg dropped alongside Tidal Claws on victory.",
    ),
    "b_wither": (
        "Wither Reincarnated",
        "minecraft:nether_star",
        "Gather three Wither Skeleton Skulls and four soul sand or soul soil, then pick a reinforced underground arena away from your base. Wither Reincarnated adds charges, barrages, and a beam attack, so bring milk or wither resistance, golden apples, and high burst damage.|"
        "Play cautiously through its phase shifts and keep room to dodge across the arena. Hold the Nether Star, which fills a T3 boss slot and feeds the Wither Eye, Wyvern Core, and Shadow Orb recipes.",
    ),
    "b_obsidilith": (
        "Obsidilith",
        "bosses_of_mass_destruction:obsidian_heart",
        "Explore outer End islands to find an Obsidilith Arena. Bring a sharp pickaxe, blast protection, slow falling or ender pearls, and solid ranged damage for its defensive pillars.|"
        "Shatter the active runes to break its shield and open the reward chest once the monument falls. Hold the Obsidian Heart from that chest, which fills a T2 boss slot.",
    ),
    "b_harbinger": (
        "The Harbinger",
        "cataclysm:witherite_ingot",
        "Follow an Eye of Mech underground to locate an Ancient Factory and clear nearby machines before waking the boss. Pack wither protection, shield timing, and strong armor against its lasers and missiles.|"
        "Craft the Witherite Block dropped by The Harbinger into nine ingots. Hold a Witherite Ingot, which fills a T4 boss or martial slot and unlocks the Technomancy Upgrade Orb and double Wyvern Core remembrance.",
    ),
    "b_ignis": (
        "Ignis",
        "cataclysm:ignitium_ingot",
        "Use an Eye of Flame to locate a Burning Arena in Nether Wastes and pack maximum fire resistance, healing, and mobility. Clear a clean fighting ring before waking Ignis at the Altar of Fire.|"
        "Expect brutal melee combos and flames that punish greed, earning three Ignitium Ingots on victory. Hold one ingot, which fills a T4 boss or martial slot and crafts two Godforged Pearls with Desh, gem dust, and an ender pearl.",
    ),
    "b_ender_guardian": (
        "Ender Guardian",
        "cataclysm:gauntlet_of_guard",
        "Follow an Eye of Void into outer End highlands to find the Ruined Citadel. Bring ender pearls or slow falling, knockback resistance, and heavy sustain for the guardians inside.|"
        "Fight the Ender Guardian and recover the Gauntlet of Guard. Keep the Void Core from the smaller Ender Golem for a separate Wyvern Core recipe with Witherite.",
    ),
    "b_warden": (
        "The Warden",
        "minecraft:warden",
        "Sneak into an Ancient City in the deep dark with plenty of wool, silent escape routes, and top armor or potions. Avoid triggering extra shriekers until your party is ready to fight in an open corridor.|"
        "Your team must kill the Warden. Its sonic boom passes through cover, so keep an escape route clear. Save a Heart of the Deep for the Otherside portal.",
    ),
    "b_dragon": (
        "Ender Dragon",
        "minecraft:ender_dragon",
        "Fill the End portal frame with any twelve distinct End Remastered Eyes, then bring water buckets, slow falling, a bow, blocks, and empty glass bottles. Destroy the End crystals first so the dragon cannot heal during the fight.|"
        "Your team must kill the Ender Dragon. Bottle dragon breath from the purple clouds before the final blow. If you missed credit, summon the dragon again with four End crystals around the exit portal.",
    ),
    "b_valkyrie_queen": (
        "Valkyrie Queen",
        "aether:silver_dungeon_key",
        "Explore the floating Aether islands to locate a grand Silver Dungeon temple and defeat Valkyries inside until you hold ten Victory Medals. Speak to the Valkyrie Queen in her throne room with all ten medals to begin the duel.|"
        "Dodge her lightning strikes and dash combos while punishing her openings. Hold the Silver Dungeon Key she drops before unlocking the treasure chest, and save spare Victory Medals for the Upgrade Orb remembrance recipe.",
    ),
    "b_sun_spirit": (
        "Sun Spirit",
        "aether:gold_dungeon_key",
        "Search the Aether skies for a spherical Gold Dungeon island crowned with Golden Oak trees and enter its fiery sanctum. Bring fire resistance, strong food, and clean melee timing before provoking the Sun Spirit through dialogue.|"
        "The Sun Spirit shrugs off direct hits until you knock its pale blue ice balls back into it to stun it. Hold the Gold Dungeon Key dropped alongside the Sun Altar before opening the dungeon's golden reward chest.",
    ),
    "b_ur_ghast": (
        "Ur-Ghast",
        "twilightforest:ur_ghast_trophy",
        "Ascend a Dark Tower in the Twilight Forest after conquering the Knight Phantoms in the Goblin Knight Stronghold. Pack a strong bow, fire resistance, and blocks for the towering Carminite corridors and roof arena.|"
        "Slay Carminite Ghastlings near the roof's Ghast Traps to charge them, then trigger the traps with redstone to yank the Ur-Ghast down into melee range. Hold the Ur-Ghast Trophy alongside its Carminite and Fiery Tears.",
    ),
    "b_snow_queen": (
        "Snow Queen",
        "twilightforest:snow_queen_trophy",
        "First defeat an Alpha Yeti inside a Snowy Forest Yeti Lair to lift the frost curse protecting the Twilight Glacier, then climb the towering Aurora Palace. Bring knockback resistance, feather falling, and reliable ranged burst.|"
        "Her floating ice-block sled shields her from underneath, so time shots from the sides or leap cleanly to strike her directly. Hold the Snow Queen Trophy dropped on victory to claim credit for conquering the frozen summit.",
    ),
    "b_sandworm": (
        "Sirok, The Sandworm",
        "block_factorys_bosses:sandworm_gauntlet",
        "Scout expansive Overworld deserts for a sunken Sandworm Nest and bring mobility boots, poison antidotes, and high-burst melee or ranged weapons. Keep moving across open sand so Sirok's underground ambushes never trap you.|"
        "Strike Sirok during its surfaced lunge and recovery windows while sidestepping its poison barrages. Hold the Sirok Gauntlet guaranteed on defeat—a venom-slinging weapon and mark of desert mastery.",
    ),
    "b_kraken": (
        "Nerakyss, The Kraken",
        "block_factorys_bosses:kraken_tooth",
        "Sail across open oceans in search of a colossal Kraken Ship haunted by Nerakyss, The Kraken. Pack Depth Strider, Water Breathing, shield timing, and strong ranged damage for tentacles and cannon volleys.|"
        "Clear summoned tentacles and punish the Kraken whenever it exposes itself beside the vessel. Hold a Kraken Tooth from its guaranteed drop—six to eight teeth fall per kill and forge the Kraken Trident.",
    ),
    "b_underworld_knight": (
        "Helvar, the Underworld Knight",
        "block_factorys_bosses:knight_sword",
        "Seek an Underworld Arena deep within the Nether and unlock its Underworld Arena Door with an Underworld Arena Key. Bring fire resistance, strong armor, and disciplined shield timing against Helvar's sweeping soul slashes.|"
        "Watch for his glowing blade waves and counterattack during recovery frames until the fallen knight falls. Hold Helvar's Sword guaranteed on victory—capable of launching powerful slashes on right-click.",
    ),
    "b_lord_pumpkinhead": (
        "Lord Pumpkinhead",
        "born_in_chaos_v1:soulbane",
        "Craft an Infernal Evil Pumpkin from an Evil Carved Pumpkin, a Smoldering Infernal Ember, and a candle, then place and activate it at night on a wide, well-lit Overworld battlefield. Pack fire resistance, ranged pressure, and high sustain.|"
        "Battle through Lord Pumpkinhead's mounted Felsteed charge, dismounted assault, and final floating head phase. Hold Soulbane, which drops guaranteed from its final phase alongside Pumpkin Handgun and holiday loot.",
    ),
    "b_krampus": (
        "Krampus",
        "born_in_chaos_v1:krampus_horn",
        "Patrol snowy plains, taigas, and frozen peaks after dark to track down Krampus and his Krampus Henchmen. Bring fire weapons, knockback defense, and burst healing to weather his heavy frost strikes and bag slams.|"
        "Cut down his henchmen quickly so you can kite and punish Krampus cleanly in open snow. Hold the Krampus Horn guaranteed on defeat alongside Krampus's Bag and Permafrost Shards.",
    ),
    "b_withered_abomination": (
        "Withered Abomination",
        "legendary_monsters:withered_bone",
        "Craft an Eye of Soul by surrounding an ender pearl with four soul sand, then follow it across the Nether to the Soul Fortress Remains. Prepare wither-clearing milk or charms, heavy armor, and burst damage for its arena.|"
        "Stay clear of its sweeping wither blasts and relentless charges while burning down its health pool. Hold a Withered Bone guaranteed on defeat, which pairs with Withered Horns to forge the Withered Scythe and Withered Ribcage.",
    ),
    "b_scylla": (
        "Scylla",
        "cataclysm:essence_of_the_storm",
        "Craft an Eye of Storm with prismarine shards, a water bucket, and an eye of ender (check EMI) to locate the towering Acropolis suspended high above deep oceans. Bring reliable flight or elytra, mobility, and top late-game armor.|"
        "Weather Scylla's hurricane lunges, lightning volleys, and Ceraunus throws across the storm-swept sky arena. Hold an Essence of the Storm from her guaranteed drop to seal mastery over Cataclysm's tempest queen.",
    ),
    "b_vizier": (
        "The Vizier",
        "goety:vizier",
        "Craft a Dark Scroll with black dye, Magic Fabric and a Totem of Undying. Use it inside a Woodland Mansion to call the Vizier. Clear a room first so you have space to dodge sword charges and snapping fangs.|"
        "Shoot the flying Irks before the Vizier can drain them to heal. Close in after a charge and finish the fight for kill credit. Save the Soul Ruby for Goety gear.",
    ),
    "b_apostle": (
        "The Apostle",
        "goety:apostle",
        "Set up Goety’s Sabbath Ritual around a Dark Altar with 16 obsidian, eight crying obsidian and four soul fires. Check the Black Book for offerings and activate with a netherite ingot. The Nether fight is harder but can also earn a Night Beacon.|"
        "Keep moving through arrows and Hell Blasts, and save healing for the meteor barrage when the Apostle recovers at half health. Defeat both phases for credit and keep the Unholy Blood for Lichdom or Unholy Regalia.",
    ),
    "b_ender_keeper": (
        "The Ender Keeper",
        "goety:ender_keeper",
        "Find a Final Terminal in the End. Use Void Keys on the arena frames and defeat the summoned guards for Void Shards. Insert four shards into the Void Shrine on the roof to call the Keeper.|"
        "Recall servants before the Keeper can draw them in and drain their health. Blink away from the pull and the explosion that follows. After the kill, check the shrine for a Shrouded Blueprint.",
    ),
    "b_ancient_entity": (
        "Ancient Entity",
        "divinerpg:ancient_entity",
        "Combine a Hellstone Ingot, three Corrupted Stones and a clock to craft a Mysterious Clock. Use it in a wide clearing in the Overworld, well away from your base.|"
        "The Ancient Entity launches you into the air on melee hits. Bring Slow Falling and circle at bow range. Kill it for credit and save Divine Shards for the Divine Rock frame and Divine Stone that open Eden.",
    ),
    "b_twilight_demon": (
        "Twilight Demon",
        "divinerpg:twilight_demon",
        "Save two Wildwood Souls on the way to Mortum. Combine them with two Mortum Souls and a Base Spawn Crystal to make the Twilight Demon Crystal. Use it in Mortum to summon the boss.|"
        "Dodge the ranged attacks to avoid harmful effects and leave room to back away from melee swings. Kill the Twilight Demon for credit and look for a Mortum Heart or Halite armor among the drops.",
    ),
    "b_lady_luna": (
        "Lady Luna",
        "divinerpg:lady_luna",
        "Climb to the fourth layer of Vethea and find a Lunic Altar. Buy a Moon Clock from The Hunger for 40 Shiny Pearls. Equip a melee weapon, a ranged weapon and an arcana weapon before using the Moon Clock at the altar.|"
        "Match your damage to Lady Luna’s color. Use melee against red, ranged attacks against green and arcana against blue. Defeat her for credit and collect the Ever-series weapons.",
    ),
}
