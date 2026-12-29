"""Playable FTB quest guide for Apothic Enchanting and mod enchanting alternatives."""

GUIDES = [
    (
        "enchanting",
        "Enchanting",
        "apothic_enchanting:library",
        [
            (
                "Table Stats and Early Shelves",
                "minecraft:enchanting_table",
                "Surround the table with fifteen bookshelves, leaving a one-block gap. Check for 30 Eterna. Insert gear and click the question mark to inspect rolls. Follow the right branch to upgrade shelves or pick any station on the left.",
                "Eterna sets the level cap. Quanta widens the roll range and Quantic Stability limits bad rolls. Arcana improves rarity and guarantees two enchantments at 25% or three at 75%. Clues show more of the result. Try candles for Arcana or skulls for Quanta.",
            ),
            (
                "Tomes and Scrapping",
                "apothic_enchanting:scrap_tome",
                "Craft class Tomes such as Helmet, Chestplate, Leggings, Boots, Weapon, Pickaxe, Bow, Fishing, or Other Tomes when you want to roll a narrower pool. Enchanting any class Tome converts it into a normal Enchanted Book ready for an anvil.",
                "Surround an anvil with eight books to craft eight Tomes of Scrapping, then combine one with unwanted gear in an anvil to destroy the gear and pull half its enchantments rounded up based on your current Enchanting Seed. Enchant anything at a table to refresh that seed. Later infuse them into Tomes of Superior Scrapping for every enchant or Tomes of Extraction to keep the gear intact, and use a Prismatic Cobweb in an anvil to strip curses.",
            ),
            (
                "Hellshelves and Seashelves",
                "apothic_enchanting:hellshelf",
                "Push past Eterna 30 by mixing in Hellshelves crafted from nether bricks, a blaze rod, a regeneration potion, and a bookshelf, or Seashelves crafted from prismarine bricks, a water bottle, a pufferfish, and a bookshelf. In this pack you can also craft two Seashelves from one bookshelf, two Abyssal Amethysts, and two Ship Graveyard Echoes dropped by Captain Cornelia.",
                "Each Hellshelf grants 3 Eterna and 3 Quanta up to max Eterna 45, while each Seashelf grants 3 Eterna and 3 Arcana up to max Eterna 45. Place Amethyst Clusters for a cheap 1 Eterna and minus 1 Quanta up to 40, or craft a Hellshelf of Sight and later a Hellshelf of Masterful Sight whenever you want extra Clues on the preview screen.",
            ),
            (
                "Infusion Enchanting",
                "apothic_enchanting:infused_hellshelf",
                "Infusion Enchanting upgrades items straight inside the Enchanting Table once your setup meets the minimum and optional maximum Eterna, Quanta, and Arcana stats shown in JEI. Place the input item into the table with three Lapis Lazuli and click the lit third slot, paying levels equal to the recipe Eterna requirement with a minimum of three.",
                "Infuse a Hellshelf at Eterna 45 and Quanta 30 into an Infused Hellshelf, or infuse a Seashelf at Eterna 45, Quanta 15, and Arcana 10 into an Infused Seashelf. Upgrade those further into Blazing, Glowing, Crystalline, or Heart-Forged shelves to push up to max Eterna 60 or 65, and build a Seashelf of Aquatic Filtration to hold up to six single-enchantment books and blacklist unwanted rolls.",
            ),
            (
                "Deepshelves and Sculkshelves",
                "apothic_enchanting:deepshelf",
                "Craft a Dormant Deepshelf from six cracked deepslate tiles and three books, then infuse it at Eterna 60, Quanta 40, and Arcana 40 to create a Deepshelf that raises max Eterna to 70. Combine a Deepshelf with gold blocks, an emerald block, and diamonds to build a Deepshelf of Arcane Treasures if you want treasure enchants to appear at the table, keeping in mind most curses are treasure enchants too.",
                "Upgrade a Deepshelf with echo shards and candles into an Echoing Deepshelf, or with a soul lantern and sculk into a Soul-Touched Deepshelf, reaching max Eterna 75. Add a Warden Tendril, sculk, and a sculk catalyst to upgrade either one into a Sculkshelf for max Eterna 80. This pack also lets you craft two Echoing Sculkshelves from a bookshelf, two Soul Crystals, a Reinforced Echo Shard, and a Warden Carapace.",
            ),
            (
                "Endshelves and Max Power",
                "apothic_enchanting:endshelf",
                "Infuse Dragon's Breath at Eterna 80, Quanta 15 to 30, and Arcana 60 to produce three Infused Dragon's Breath. Combine one with six end stone bricks, a bookshelf, and an ender pearl to craft an Endshelf, or use this pack's synergy recipe of four Source Gems, two Thaumium Ingots, two end stone bricks, and a bookshelf to craft two Endshelves directly.",
                "Endshelves unlock max Eterna 90. Upgrade one with end rods and ender pearls into a Pearlescent Endshelf for stronger balanced stats, or pair an Endshelf with a Dragon Head and ender pearls for a Draconic Endshelf. The Draconic Endshelf is the only block in Apothic Enchanting that pushes your table all the way to max Eterna 100.",
            ),
            (
                "Enchantment Library",
                "apothic_enchanting:library",
                "Craft an Enchantment Library from four ender chests, four infused shelves such as Infused Hellshelves, Infused Seashelves, or Deepshelves, and an Enchanting Table. Feed enchanted books inside to store each enchantment as points up to level 16, noting that any levels above the cap are voided.",
                "Click a stored enchantment to pull out one level, shift-click to withdraw the highest level you have ever inserted, or place an existing Enchanted Book in the output slot to combine levels onto it. When your table reaches exact Eterna 100, Quanta 45 to 50, and Arcana 100, infuse the library to preserve its stored books and upgrade it into a Library of Alexandria with a cap of level 31.",
            ),
            (
                "Ars Nouveau Apparatus Enchanting",
                "ars_nouveau:enchanting_apparatus",
                "Build a separate deterministic enchanting station by placing an Enchanting Apparatus directly over an Arcane Core surrounded by Arcane Pedestals, with a filled Source Jar within range. Put the listed reagents on the pedestals and right-click the apparatus with your target gear to apply the exact enchantment you want with no table randomness.",
                "Use the apparatus for core vanilla enchants alongside Mana Boost and Mana Regen, plus a separate Reactive recipe fueled by Spell Parchment. Use the same setup to upgrade a diamond sword into an Enchanter's Sword while keeping its NBT, or craft the Enchanter's Shield, Mirror, Fishing Rod, and Gauntlet for spell-linked equipment.",
            ),
            (
                "MineColonies Enchanter's Tower",
                "minecolonies:blockhutenchanter",
                "Craft the Enchanter's Tower hut block from planks, a Build Tool, and an Enchanting Table, then have your Builder construct it and assign a citizen. Open the hut menu and select other colony workers as Gather Targets so the Enchanter drains their experience into mana instead of standing idle.",
                "Supply Ancient Tomes found in loot chests so the Enchanter turns them into Enchanted Books scaled to building levels 1 through 5. Higher hut levels and the More Scrolls research also unlock colony teleport, group teleport, highlight, and guard reinforcement scrolls crafted automatically inside your town.",
            ),
            (
                "EvilCraft Purifier and Blooks",
                "evilcraft:purifier",
                "Craft a Purifier from hardened blood shards, Dark Gems, a Dark Block, and a Blood Infusion Core. Load at least one bucket of Blood inside to strip bad effects such as curses from tools damaged by a Blood Chest, keeping your main gear clean without touching an anvil.",
                "Fill the Purifier completely with Blood and insert an enchanted item alongside a Blook, made by infusing a book with 500 mB of Blood in a tier 1 Blood Infuser, to move one random enchantment onto the Blook for three buckets of Blood. Try this on a freshly crafted Vengeance Pickaxe, which comes with Fortune 5 and Vengeance 3, to pull high-level Fortune books early. The Purifier can also bottle potion effects from creatures inside or revert corrupted mob heads.",
            ),
            (
                "Oritech Stabilized Enchanter",
                "oritech:enchanter_block",
                "Start by crafting an Arcane Catalyst from fluxite, obsidian, adamant ingots, unholy intelligence, and an Enchanting Table, then place it within 16 blocks of a mob kill floor or Soul Flowers to gather souls. A catalyst holds 50 souls unpowered and gains one extra soul of capacity per 20 RF per tick supplied continuously, but losing power while overloaded causes an explosion after three seconds.",
                "Place a Stabilized Enchanter crafted from duratium ingots, energite ingots, books, and an Arcane Catalyst within 16 blocks of fueled catalysts and supply 512 RF per tick. Pick the exact standard enchantment you want from its interface and feed an item into the left slot. For pushing past normal caps, place a max-vanilla-level Enchanted Book and item directly inside the Arcane Catalyst to hyper-enchant at steep soul cost, consuming the book and ignoring usual restrictions.",
            ),
            (
                "Draconic Disenchanter",
                "draconicevolution:disenchanter",
                "Craft a Draconic Evolution Disenchanter from emeralds, a Draconium Core, two Enchanted Books, an Enchanting Table, and three bookshelves for a clean late-game workshop tool. Unlike scrapping tomes or random blood extraction, it needs neither Blood nor sacrificial gear.",
                "Put an enchanted item and a regular book inside the Disenchanter to strip an enchantment onto the book while keeping the item intact. Each pull charges the XP levels shown in the interface, giving you a reliable way to rescue rare rolls from loot drops and bank them inside your Enchantment Library.",
            ),
        ],
    )
]
