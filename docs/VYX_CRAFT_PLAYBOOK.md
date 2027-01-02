# Vyx-Craft Master Playbook & Player Guide

**Minecraft `1.21.1` · NeoForge `21.1.269` · 429 Mods · One shared questbook · 5 Main Paths · 30 Specializations · 50 Triple-Combined Apex Specializations (6 folders) · 147 Scaled Bosses · 15 Ascendants**

**How to win** — Check **Welcome to Vyx-Craft** in FTB Quests. Complete the [15 Main Story Boss contracts across Tiers 1–5](PROGRESSION.md#main-story-bosses) and defeat **The Chaos Guardian** in the End to recover a Chaos Shard. Space travel is optional. Claim **Champions of Vyx-Craft** just below Welcome. You can keep playing after winning.

---

## 1. Quick Start, RAM, Shaders & Multiplayer Setup

### Client Setup (Prism Launcher)
1. Import **`Vyx-Craft-0.1.27.mrpack`** into Prism Launcher (`Add Instance → Import`).
2. **Keep the instance updated:** In Prism, open **Edit Instance**, go to **Settings**, then **Custom Commands**, enable **Custom commands**, and set **Pre-launch command** to `powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$INST_MC_DIR/vyx-auto-update.ps1"` on Windows or `bash "$INST_MC_DIR/vyx-auto-update.sh"` on Linux/macOS. Prism runs it before each launch. It downloads changed mods and configs and leaves your saves, options, and added mods alone.
3. **Java:** Java 21 (Temurin or Zulu recommended).
4. **Client RAM & GC:** `6144–10240 MiB` (`6–10 GB`) with Java 21 **tuned low-pause G1GC** (`-XX:+UseG1GC -XX:MaxGCPauseMillis=50`, preset in [`prism/client-ram.cfg`](../prism/client-ram.cfg)) for smooth frametimes without Generational ZGC crashes.
5. **Default Shader, Distant Horizons & Textures (Pre-Tuned):**
   - **Default Shader:** our own **[Vyx Shaders](https://github.com/AlejoCachimbo/Vyx-Shaders) `0.3.4`** on profile **High**: grass blades, seasons (8 in-game days each), colored light from every modded lamp, a sky and air for every modded world, AgX filmic color grading, sweeping painterly clouds, smooth volumetric light shafts, moody steel-blue rainstorms with clear raindrops, wet-ground puddles and concentric ripples, dynamic snowfall and blizzards that melt into puddles before evaporating, and **LabPBR 1.3** textures with deep bilinear parallax occlusion mapping, sculpted cliff slope normals, crisp self-shadows, and cavity-deepened material AO. Too slow? Pick **Medium**, **Low** or **Potato** under *Options → Video Settings → Shader Packs → Shader Pack Settings*; **Ultra** is for strong cards. Alternate shaders (**Complementary Unbound `r5.10.1`**, **Photon `v1.4`**, **Solas `V3.10`**, **Rethinking Voxels `r0.1-beta9`**) are included — press **`Ctrl+O`** to toggle or **`Shift+O`** to switch. New installs no longer include Eclipse Shader. Instances that have it keep it and its settings. The 0.1.23+ update switches every instance to Vyx Shaders once; after that your shader choice is left alone.
   - **Moderate Distant Horizons (`config/DistantHorizons.toml`):** Active by default at **`128`-chunk radius**, `MEDIUM` horizontal/vertical quality, **`PRE_EXISTING_ONLY`** chunk generation capped at **2 low-priority threads (`threadPriority = 2`, `50%` duty cycle)**, with non-terrain pocket/orbit dimensions ignored and DH clouds/SSAO handed off to the shader so your CPU never pegs at 100%.
   - **Texture Packs:** Our own **Vyx-Craft textures** cover every block and item of the base game and of all mods, in 64x with normal and material maps (LabPBR), so seams, rivets and edges stand out with shaders. There are six packs: **Terrain**, **Building Blocks**, **Plants**, **Machines**, **Items**, and **Chests, Armor & Models**. Each comes in two versions:
     - **16x** (on by default) keeps the 16 x 16 drawing of the game and the mods, with real depth and materials.
     - **32x** is redrawn on a 32 x 32 grid, with finer edges and details. To use it, swap a 16x pack for its 32x twin in *Options → Resource Packs*. You can mix them, for example 16x blocks with 32x items. Keep only one version of each pack on.
     - Mobs, menus, particles and paintings keep their original look.
     - Low on video memory? Block and item textures take about 4.3 GB with shaders and 1.4 GB without, so on cards with 6 GB or less turn shaders off first (`Ctrl+O`), or turn off the **Items**, **Building Blocks** and **Machines** packs.
6. **Custom Start Screen:** FancyMenu v3 displays pack version, RAM/shader tips, and multiplayer features cleanly on the title screen with Realms clutter hidden.

### Dedicated Server Setup
- Run [`server/setup-server.sh`](../server/setup-server.sh) (Linux/macOS) or [`server/setup-server.ps1`](../server/setup-server.ps1) (Windows).
- Automatically downloads the exact **NeoForge `21.1.269`** installer and syncs server-only mods, configs, and KubeJS scripts from `server-manifest.json` with hash checks (client-only mods like FancyMenu, Iris, Sodium, and Complementary Shaders are automatically skipped).
- **Server RAM:** Pre-configured in [`server/user_jvm_args.txt`](../server/user_jvm_args.txt) at **`-Xms12G -Xmx12G`** with Java 21 G1GC tuning (recommended default for 4–10 players; `8G–10G` for 2–4 players, `14G–16G` for 10+).

### Exploring the new terrain

Tectonic and Terralith shape mountain ranges, island chains and deep ocean basins. Follow rivers through mountain tunnels, scout broad plains for a colony, or take a submarine to Hybrid Aquatic's reefs and trenches. Regions Unexplored adds landscapes such as chalk cliffs and autumnal maple forests. Geophilic and Terraphilic add detail to familiar biomes, and YUNG's Cave Biomes adds Frosted Caves and Lost Caves.

Watch for ducks and dragonflies in bayous, moose among autumn maples and fireflies near willow forests at dusk. Flower fields carry pollen and fungal caves shed spores. Our texture packs give the new woods, cave blocks and underwater plants the same surface detail as everything else.

For the Cursed Pyramid and Sandworm Nest, scout Joshua and Saguaro deserts as well as vanilla desert. Yeti Hideouts can also appear in tundra, wintry lowlands and cold shrubland. A suitable biome gives a structure a chance to generate there. Take a boat on longer trips, since several ocean biomes can run together.

Before upgrading a shared world, stop the server and back up the save. Update everyone to the same pack version. New terrain appears in unexplored chunks and can meet existing terrain abruptly. For uninterrupted terrain, start a separate world with the updated pack before pregenerating chunks with Chunky.

### Co-op Party & Base Protection Rules
- **Map & Waypoints:** **Xaero's Minimap**, **Xaero's World Map**, and **XaeroPlus** handle minimap, fullscreen world mapping, cave mode, and cross-dimension boss/Waystone waypoints (FTB Chunks' built-in minimap HUD is pre-disabled in [`config/ftbchunks-client.snbt`](../config/ftbchunks-client.snbt) so there is zero HUD overlap while keeping FTB Chunks base claiming & force-loading active).
- **Keybinds:** the pack ships one conflict-checked layout with Shift/Ctrl/Alt families. See [`KEYBINDS.md`](KEYBINDS.md) or the **Controls & Keybinds** quest next to Welcome. Keys you changed yourself are kept.
- **FTB Teams:** Click the top-left inventory icon (or run `/ftbteams party create`) to form a Party. Party members share quest progress across the entire map and can work on different paths. Each member claims their own rewards.
- **Quest to recipe:** left-click an item under **Tasks** in any quest, even a locked one, to open its recipe in EMI. With the mouse over it, `R` shows recipes and `U` shows uses. Close the recipe to return to the quest. Boss trophies, relics and other drops have no recipe page.
- **Waystone waypoints:** every waystone you can warp to, including ones your team shares, appears on the minimap, the world map and in the world. Renaming or removing the waystone updates its waypoint. To hide them, turn off **Discovered Waystone Waypoints** in Xaero's Minimap settings.
- **Hand restock:** when you use up the stack in your hand, or your tool breaks, a matching one from your inventory takes its place. Dropping the last item with `Q` or emptying a bucket does not trigger it. Backpacks have their own refill upgrade.
- **Faster ladders:** look up while climbing to go up about four times faster. To slide down fast, look down and let go of forward. The steeper you look, the faster you move.
- **Lootr & Starter Sovereign Pack:** Every dungeon, structure, and stronghold chest generates **private per-player loot**—nobody steals your party's early Relics, Spellbooks, or End Remastered Eyes. Every player automatically receives their own unique **✦ Vyx-Craft Sovereign Pack ✦** on first join (120-slot / 7-upgrade Astral Obsidian & Cyan Netherite Backpack, pre-fitted with Everlasting, 4× Stack, Crafting, and Sleeping upgrades, and pre-packed with every essential mod guidebook, compasses, Waystones, starter tools, and rations).
- **Smart Monsters, Zero Base Griefing:**
  - `Enhanced AI` makes monsters genuinely tactical, while [`kubejs/server_scripts/vyx_base_protection.js`](../kubejs/server_scripts/vyx_base_protection.js) blocks miner tunneling, Ravager wall-smashing, and creeper wall-breaching.
  - `Ice & Fire` spawns Dragons and deadly roosts at **`> 700 blocks`** from spawn (`worldgen.dangerousDistanceLimit: 700.0`) with **dragon block griefing disabled**.
  - Claim your base and MineColony via **FTB Chunks** for full explosion & protection coverage.

---

## 2. Branching world progression

1. Start at **Welcome to Vyx-Craft**. Visit the Nether, the Aether or the Twilight Forest. Only the Twilight Key takes a T1 trophy.
2. Read **Choose your next realm** after any first visit. The Undergarden and Eternal Starlight open independently. You can reach the Otherside using a Warden drop or the backup recipe.
3. To enter the End, collect **12 distinct End Remastered Eyes**. Eight types have extra crafting recipes. Find the rest while exploring. The book checks your arrival in the End, so any valid combination works.
4. Visiting either the End or the Otherside opens the Rocket Station quest. The crafting recipe still needs a T4 trophy, realm materials and a catalyst.
5. Completing **The End** opens the Chaos Guardian quest. Space is an optional way to get stronger gear first: reach the Moon, then visit Mars or make the Fusion Crafting Core. Either one also opens the quest. For help, open **Stellaris • First launch** or **Draconic Evolution • Fusion**.
6. Defeat the Chaos Guardian, mine the Chaos Crystal and escape the island. Hold a Chaos Shard to complete **The Chaos Guardian**. The book checks possession of the shard, so a teammate can bring it back. Return to **Champions of Vyx-Craft** on the Campaign Map.

The Chaos Guardian is separate from the 42 Hunt Board contracts. Only the 15 Main Story Bosses count toward the victory requirement on the board.

### Main Progression Gate Keys
| Transition | Gate Item | Recipe Requirement |
|---|---|---|
| T1 → Twilight Forest | `vyx:twilight_key` | `#vyx:boss_t1` + `#vyx:tier_1_catalyst` + Diamond + Ender Pearl |
| T1 → Iceika *(DivineRPG)* | `divinerpg:snow_globe` or `divinerpg:ice_stone` | `#vyx:realm_t1` (Snow Globe) + `#vyx:boss_t1` + `#vyx:tier_1_catalyst` |
| T2 → Undergarden *(Branch 3A)* | `undergarden:catalyst` | `#vyx:realm_t2` + `#vyx:boss_t2` + `#vyx:tier_2_catalyst` + Gold + Diamond |
| T2 → Eternal Starlight *(Branch 3C)* | `eternal_starlight:seeking_eye` | `#vyx:realm_t2` + `#vyx:boss_t2` + `#vyx:tier_2_catalyst` + Amethyst + Eye of Ender *(independent of Undergarden)* |
| T2 → Arcana / Eden *(DivineRPG)* | `divinerpg:arcana_portal_frame`, `divinerpg:divine_stone`, `divinerpg:eden_block` | `#vyx:realm_t2` + `#vyx:boss_t2` + `#vyx:tier_2_catalyst` *(Wildwood uses `#vyx:tier_3_catalyst`)* |
| T3 → The Otherside *(Branch 3B)* | `deeperdarker:heart_of_the_deep` | Drop from Warden **OR** craft with `#vyx:realm_t3` + `#vyx:boss_t3` + `#vyx:tier_3_catalyst` + Echo Shards + Sculk Catalyst |
| T3 → Apalachia *(DivineRPG)* | `divinerpg:apalachia_block` | Apalachia Chunks + `#vyx:boss_t3` + `#vyx:tier_3_catalyst` *(Skythern uses `#vyx:realm_t4` + `#vyx:tier_4_catalyst`; Mortum uses `#vyx:boss_t4` + `#vyx:tier_4_catalyst`)* |
| T4 → The End | 12 Unique `endrem:*` Eyes | Mix loot and crafting. Eight types have extra recipes. |
| T4 → Space *(Stellaris & Ad Astra)* | `stellaris:rocket_station`, `ad_astra:nasa_workbench`, `ad_astra:launch_pad` | `#vyx:realm_t4` + `#vyx:boss_t4` + `#vyx:tier_4_catalyst` + Steel + Starmetal *(Rocket Station also takes Resonating Gem or Nether Star; Starmetal has a boss-material recipe. Ad Astra Tier 2 Rocket needs Starmetal; Tiers 3–4 need `vyx:keystone_starbound`)* |
| T4 → Vethea *(DivineRPG)* | `divinerpg:nightmare_bed` | Mortum Heart + Mortum Block + `#vyx:boss_t4` + `#vyx:realm_t4` + `#vyx:tier_4_catalyst` |
| T5 → Draconic Evolution | `draconicevolution:wyvern_core` & `draconicevolution:crafting_core` | `wyvern_core` takes `#vyx:realm_t5` (Space) + `#vyx:boss_t4` + `#vyx:tier_4_catalyst` + Draconium Core + Nether Star; `crafting_core` takes `wyvern_core` + `#vyx:realm_t4` + `#vyx:boss_t4` + `#vyx:tier_4_catalyst` + Draconium Ingots |

---

## 3. Dimension → Mod Requirement Matrix

Even though you can skip dimensions on your **Main Campaign** route, **every single dimension is required for specific mid/late mod progression milestones**:

| Dimension | Key Materials & Boss Drops | Mods Requiring This Realm |
|---|---|---|
| **Overworld Bosses** | `wrought_helmet`, `automaton_head`, `void_thorn`, `corruption`, `ice_gauntlet`, `abyssal_amethyst`, `*_dragon_heart`, `shadow_orb` | **Oritech** (`machine_core_2`), **EvilCraft** (`dark_power_gem`), **Silent Gear** (Dragonsteel), **Apotheosis** Socketing, `#vyx:boss_t1`–`#vyx:boss_t3` Gates |
| **Twilight Forest** | `naga_scale`, `fiery_ingot`, `carminite`, `lich_trophy`, `hydra_trophy` | **Powah!** (`ender_core`), **EvilCraft** (`dark_power_gem`), **Waystones** (`warp_stone`), **End Remastered** (`nether_eye` / `cursed_eye`) |
| **Incendium Nether** | `blaze_rod`, `netherite_scrap`, `blazing_eye`, `underworld_arena_key`, `dragon_skull`, `ignitium_ingot` | **Create** (Blaze Burners / `sturdy_sheet`), **Powah!** (`crystal_blazing`), **Iron's Spells** (`cinder_essence`), **Silent Gear** (`crimson_steel`), **Cataclysm** (Ignis / Monstrosity) |
| **Aether + Deep Aether** | `zanite_gemstone`, `enchanted_gravitite`, `victory_medal`, `deep_aether:skyjade`, `bio_crystal`, `medal_of_honor` | **AE2** (`fluix_pearl`), **Iron's Spellbooks** (`upgrade_orb`), **Immersive Aircraft** (`hull_reinforcement`), **End Remastered** (`exotic_eye`) |
| **The Undergarden** | `cloggrum_ingot`, `froststeel_ingot`, `utherium_crystal`, `forgotten_ingot` | **Oritech** (`machine_core_4`), **Mekanism** (`digital_miner`), **Neo Vitae** (`sanguine_crafter`), **Hostile Neural Networks** (`prediction_matrix`), **Simply Swords** (`runic_tablet`), **End Remastered** (`cold_eye` / `cursed_eye`) |
| **Eternal Starlight** | `aethersent_ingot`, `thermal_springstone` | **Powah!** (`crystal_niotic`), **Mekanism** (`fission_reactor_casing`), **Thaumaturge** (`ingot_void`), **Ars Énergistique** (`source_acceptor`), **Cataclysm: Spellbooks** (`technomancy_upgrade_orb`), **End Remastered** (`lost_eye`) |
| **The Otherside** | `heart_of_the_deep`, `reinforced_echo_shard`, `warden_carapace`, `soul_crystal` | **Mekanism** (`mekasuit`, `meka_tool`), **Forbidden & Arcanus** (`eternal_stella`), **Occultism** (`marid_essence` 6×), **Malum** (`malignant_pewter_ingot`), **Iron's Spellbooks** (`eldritch_manuscript`), **Apothic Enchanting** (`echoing_sculkshelf`) |
| **The End + Enderscape** | `enderscape:nebulite`, `dragon_breath`, `obsidian_heart`, `void_core` | **AE2** (`quantum_entangled_singularity`), **Mekanism** (`qio_drive_array`, `sps_casing`), **Oritech** (`machine_core_6`), **Tesseract**, **Stellaris** (`rocket_station`), **Ad Astra** (`nasa_workbench`) |
| **Stellaris & Ad Astra Space** | `desh_ingot`, `ostrum_ingot`, `calorite_ingot`, `corronium_ingot`, `neptunium_ingot`, `plutonium_ingot` | **Draconic Evolution** (`wyvern_core`, `crafting_core`), **Mekanism** (`fusion_reactor_controller`), **Apotheosis** (`godforged_pearl`), **Oritech** Nuclear, **Chaos Guardian** Finale |

---

## 4. Five-Tier Scaled Boss Encyclopedia & Custom Loot Tables

All **109 major bosses** and **38 mini-bosses** are listed once in [`vyx_boss_registry.js`](../kubejs/startup_scripts/vyx_boss_registry.js) and scaled by Danger Tier in [`vyx_boss_scaling.js`](../kubejs/server_scripts/vyx_boss_scaling.js) (**difficult, tactical, and doable**—never bullet-sponge nonsense) and inject guaranteed progression loot via [`kubejs/server_scripts/vyx_loot_tables.js`](../kubejs/server_scripts/vyx_loot_tables.js).

### Tier Multipliers & Guaranteed LootJS Drops
| Tier | HP | Damage | Armor / biggest single hit | Guaranteed & Bonus Boss Drops (LootJS) |
|---|---|---|---|---|
| **Tier 1** *(Frontier)* | `1.20×` | `1.12×` | `+2` / no limit | `1× Tier 1 Catalyst`, `2–4 Gem Dust`, `1–2 Relic XP (75%)`, `3–6 Arcane Essence (65%)`, `2–4 Warp Dust (50%)` |
| **Tier 2** *(Sky & Fire)* | `1.85×` | `1.45×` | `+4` / no limit | `1× Tier 2 Catalyst`, `4–6 Gem Dust`, `1× Sigil of Socketing (60%)`, `2–4 Relic XP (85%)`, `1× Runic Tablet (45%)`, `1–2 Epic Ink (50%)` |
| **Tier 3** *(Under-Realms)* | `2.75×` | `1.80×` | `+6` / 20% of max HP | `1× Tier 3 Catalyst`, `1–2 Sigils`, `4–6 Relic XP`, `1–2 Runic Tablets (75%)`, `1–2 Legendary Ink (70%)`, `1× Stellarite (35%)` |
| **Tier 4** *(Abyss & Void)* | `3.85×` | `2.15×` | `+8` / 15% of max HP | `1× Tier 4 Catalyst`, `1× Godforged Pearl (85%)`, `2–3 Legendary Ink`, `1× Upgrade Orb (55%)`, `6–8 Relic XP`, `2× Runic Tablets (80%)` |
| **Tier 5** *(Pinnacle)* | `5.00×` | `2.55×` | `+10` / 12% of max HP | `1× Tier 5 Catalyst`, `2–3 Godforged Pearls`, `1× Eldritch Manuscript (60%)`, `4–8 Draconium Ingots`, `8–12 Relic XP` |

### Boss bars, party scaling & hit limits
- **Every major boss has its own themed bar** with its name at the top of the screen. Mini-bosses show one only while they fight.
- **Party scaling:** each extra player nearby adds `+30%` boss HP, up to `+120%`.
- **Same tier, same kind of fight:** boss health, damage and armor stay inside a range for their tier, whatever mod the boss comes from. Major bosses have `120–420` HP in Tier 1, `280–950` in Tier 2, `480–1,400` in Tier 3, `900–2,250` in Tier 4 and `1,700–4,200` in Tier 5 (solo). Mini-bosses have about half that. Dragons, group bosses and the Chaos Guardian keep their own rules.
- **Hit limit:** from Tier 3 up, one hit can remove only part of a boss's HP (see the table), so endgame gear still means a fight. Tier 1–2 bosses have no limit.

### The 15 Ascendants
Custom bosses you summon yourself. Craft the **Sigil** (cross-mod recipe around that tier's catalyst), go to the listed dimension, and right-click with it. The ritual takes 5 seconds and only then uses up the sigil. Everyone who took part gets their own **Remembrance** and loot. If your party dies or leaves for 45 seconds, the boss departs and the sigil drops back at the altar (or goes straight to the summoner if everyone is too far away). Friends who join late still count for party scaling and loot. Read the ground: every big attack draws its area before it lands.

| Tier | Ascendant | Where | Base HP |
|---|---|---|---|
| T2 | Oberyx, the Briar King | Twilight Forest | 600 |
| T2 | Zephyrion, the Tempest Wyrm | The Aether | 600 |
| T2 | Cinderlord Azhgar | The Nether | 600 |
| T2 | Thalassor, the Drowned Regent | Overworld | 600 |
| T3 | Morgrath, the Rotking | The Undergarden | 1,000 |
| T3 | Astraea, the Fallen Constellation | Eternal Starlight | 1,000 |
| T3 | Haemarch, the Sanguine Sovereign | Neo Vitae Dungeon or Overworld | 1,000 |
| T4 | Yth'agul, Warden Between | Outer Lands | 1,800 |
| T4 | The Hollow Choir | The Otherside | 1,800 |
| T4 | Vesper, Herald of the Void | The End | 1,800 |
| T5 | Ares Prime, the Red Brood | Mars | 3,000 |
| T5 | Ishtar, Matriarch of Sulphur | Venus | 3,000 |
| T5 | Hermaion, the Ashen Courier | Mercury | 3,000 |
| T5 | Jove, the Unending Storm | Jupiter | 3,000 |
| T6 | VYX, the Convergence | The End | 5,000 |

### Elemental Resonance: combine two mods' damage
Your hit marks the target with its element for 6 seconds. A hit of another element sets off a reaction. It is `50%` stronger when a **different player** triggers it. Area effects only touch hostile mobs.

| Reaction | Combine | Effect |
|---|---|---|
| Thermal Shock | Fire + Frost | Burst damage, target loses 4 armor for 5 s |
| Superconduct | Lightning + Frost | Chains to 3 more enemies |
| Wildfire | Fire + Nature | Burning explosion |
| Judgement | Soul + Holy | Big hit, `+50%` against undead |
| Exsanguinate | Blood + Soul | Heals you |
| Shatter | Any element, then a steel weapon | Heavy physical burst |
| Overload | Tech + any other | Short stun, charges your energy items |
| Overcharge | Arcane + any other | Restores Iron's and Ars mana and Thaumaturge vis |

Every damage mod takes part, from Iron's Spells and Goety to Astral Sorcery, Immersive Engineering and Create Big Cannons. Each Specialization Emblem / Apex Crest also favors one element, and **Path Harmony** boosts Resonance by **`+10%`** (1–2 matching parents) or **`+20%` & `-1s` cooldown** (3/3 Pure Mastery).

### Boss Echoes & Dimensional Surges
- **Boss Echoes:** a boss kill also feeds the mods each participant uses, such as energy items, mana, Neo Vitae blood, Goety soul energy, PneumaticCraft air, Relics experience, and food for your MineColonies citizens. Vampires are fed by the kill.
- **Dimensional Surges:** every 3–5 in-game days, one dimension gets a 20-minute event with waves away from your base, better drops and a cache for those who joined. Types range from **Colony Festival** in the Overworld to **Solar Flare** in space. `/vyxsurge` shows the current one, `/vyxsurge off` opts you out.
- **Blood Moon:** separate from the other surges. Each night has its own 1 in 20 chance, and it always happens at night. Nobody in the Overworld can sleep until it ends, though beds still set your respawn point.
- **Campfire Feasts:** right-click a lit campfire, soul campfire or Farmer's Delight stove with a cooked meal. For 30 seconds anyone who sneaks within 10 blocks joins. Alone: `+2` max health for 10 minutes, Haste I and Speed I for 3. With two or more: `+4` max health and Absorption I. 15-minute cooldown per player.
- **Waystone Contracts:** sneak and right-click a Waystone with Warp Dust to start a 12-minute team job: 4 Resonances, 12 hostile mobs, 2 elites or 20 natural ores. Everyone who helps gets a kit for that dimension's tier, plus an extra Relic Experience Bottle if two or more helped. 12-minute cooldown.

*Dungeon & Lootr Chests are strictly tiered across **5 Dungeon Difficulty Tiers** ([`vyx_dungeon_difficulty.js`](../kubejs/server_scripts/vyx_dungeon_difficulty.js) + [`vyx_loot_tables.js`](../kubejs/server_scripts/vyx_loot_tables.js) + [`config/lootr-common.toml`](../config/lootr-common.toml)) so early Overworld Lootr chests NEVER leak Netherite, Runic Tablets, Godforged Pearls, or Legendary Ink:*

| Dungeon Difficulty | Example Structures & Zones | Non-Boss Mob Scaling | Lootr Chest Rewards |
|---|---|---|---|
| **Tier 1 — Frontier** | Villages, Shipwrecks, Mineshafts, Small Dungeons, Towns & Towers, Seven Seas Small Ships, Surface Camps | `1.0×` baseline | Starter nudges only (`Warp Dust`, `Gem Dust`, `Arcane Essence`, `Source/Dark Gems`, `Ancient Tomes`); **Netherite/Totems/Endgame drops scrubbed!** |
| **Tier 2 — Contested** | Strongholds, Mansions, Trial Chambers, Temples, Graveyard Crypts, Aquamirae, Iron's Catacombs, Goety Crypts & Dark Manor, Vampire Crypts, Iceika, Mid *Dungeons Arise* (Thornborn, Coliseum, Plague Asylum, Shiraz), Twilight, Aether and the Nether with its Bastions and Fortresses | `1.45× HP` · `1.25× DMG` · `+3 Armor` | `Gem Dust`, `Epic Ink`, `Blank Runes`, `Relic XP`, rare `Sigil of Socketing` & `Tier 1 Catalyst` |
| **Tier 3 — Perilous** | Hard *Dungeons Arise* (Foundry, Keep Kayra, Infested Temple, Heavenly Fleet, Aviary), Undergarden, Eternal Starlight, Bosses' Rise, Mid Cataclysm, Iron's Citadel, Goety Sorcerous Keep, Dragon Caves, Eden & Wildwood | `2.00× HP` · `1.50× DMG` · `+6 Armor` | `Runic Tablets`, `Sigils`, `Legendary Ink`, `Stellarite`, `Relic XP (1–2)`, `Tier 2 Catalyst` *(raw Overworld Netherite still downgraded to Diamond!)* |
| **Tier 4 — Abyssal** | Ancient Cities, The Otherside, End Cities & Enderscape, Cataclysm Ancient Factory / Burning Arena / Ruined Citadel | `2.75× HP` · `1.80× DMG` · `+9 Armor` | High-rate `Runic Tablets`, `Legendary Ink`, `Sigils`, `Godforged Pearls`, `Upgrade Orbs`, `Relic XP (2–3)`, `Tier 3 Catalyst` |
| **Tier 5 — Cosmic** | Every Stellaris and Ad Astra planet and orbit | `3.60× HP` · `2.15× DMG` · `+12 Armor` | `Legendary Ink`, `Godforged Pearls`, `Upgrade Orbs`, `Relic XP (2–4)`, rare `Eldritch Manuscript` & `Tier 4 Catalyst` |

In Tier 4 and 5 dimensions L2Hostility levels already make mobs much tougher, so there the script adds only `2.00× HP` · `1.45× DMG` (Tier 4) and `2.40× HP` · `1.60× DMG` (Tier 5). Vethea keeps its own difficulty, because you enter it without your gear.

### Boss Roster & Elden Remembrance Recipes
| Tier | Bosses & Where to Find Them | Key Trophy / Tag | Prestige Remembrance Unlock (`vyx_remembrances.js`) |
|---|---|---|---|
| **T1** | **Ferrous Wroughtnaut** (Underground), **Umvuthi** (Savanna), **Bronze Automaton** *(Mobs of Mythology)*, **Void Blossom** *(BOMD Caves)*, **Yeti & Pirate Captain** *(Bosses' Rise)*, **Naga / Twilight Lich / Minoshroom / Ur-Ghast**, **Aether Slider**, **Starlight Gatekeeper**, **Cloud Golem / Skeletosaurus / Dune Sentinel** | `#vyx:boss_t1` | Wrought Helmet → `4× Sigils`; Automaton Head → `3× Precision Mechanisms`; Void Thorn → `4× Source Gem Blocks`; Yeti Ice → `4× Crimson Steel`; Lich Trophy → `1× Warp Stone` |
| **T2** | **Frostmaw & Sculptor** *(Mowzie's)*, **Captain Cornelia** *(Aquamirae)*, **Night Lich** *(BOMD Cold Towers)*, **Corrupted Champion / Lich** *(The Graveyard)*, **Sandworm & Kraken** *(Bosses' Rise)*, **Lord Pumpkinhead & Krampus** *(Born in Chaos)*, **Hydra / Alpha Yeti / Snow Queen**, **Valkyrie Queen & Sun Spirit**, **Eye of the Storm** *(Deep Aether Brass Dungeon)*, **Netherite Monstrosity**, **Legendary Monsters T2** | `#vyx:boss_t2` | Frostmaw Crystal → `8× Relic XP`; Cornelia Amethyst → `2× Apothic Seashelves`; Graveyard Corruption → `4× Soul-Stained Steel`; Ancient Anima → `4× Legendary Ink`; Hydra Trophy → `4× Powah Ender Cores`; Victory Medal / Medal of Honor → `2–3× Upgrade Orbs` |
| **T3** | **Wither: Reincarnated** *(Overhauled multi-phase Wither)*, **Ice & Fire Fire/Ice/Lightning Dragons**, **Nether Gauntlet** *(BOMD)*, **Underworld Knight & Infernal Dragon** *(Bosses' Rise)*, **Dark Doppelganger**, **Forgotten Guardian** *(Undergarden)*, **Starlight Golem / Lunar Monstrosity / Permafrost**, **Ancient Remnant / Maledictus / The Leviathan / Scylla** *(Cataclysm)*, **Withered Abomination / Lava Eater / Shulker Mimic**, **Goety Apostle**, **DivineRPG Eden/Wildwood/Arcana** | `#vyx:boss_t3` | Fire and ice hearts make `3× Fluxite` and `3× Legendary Ink`; lightning heart + Aethersent + energized steel makes `3× Niotic Crystals`; Infernal Dragon Skull → `3× Fire Dragonsteel`; Shadow Orb + reinforced echo shard → `2× Eldritch Manuscripts`; Corrupted Soul + Withered Horn + Froststeel → `2× Runic Tablets`; Goety Forbidden Fragment → `4× Marid Essence`; DivineRPG Eden Heart → `1× Astral Celestial Crystal` |
| **T4** | **The Warden** *(Ancient Cities / Otherside)*, **Ender Dragon** *(YUNG's End Island)*, **Obsidilith** *(BOMD End Pillars)*, **The Harbinger** *(Cataclysm Ancient Factory)*, **Goety Ender Keeper**, **DivineRPG Twilight/Mortum** | `#vyx:boss_t4` | Warden Carapace + Soul Crystal → `2× Echoing Sculkshelves`; Witherite + Void Core + `#vyx:realm_t5` → `2× Wyvern Cores`; Goety Void Echo → `3× Ender IO Octadic Capacitors`; DivineRPG Mortum Heart → `6× Draconium Ingots` |
| **T5** | **Ignis** *(Nether Burning Arena)*, **Ender Guardian** *(End Ruined Citadel)*, **Chaos Guardian** *(End Chaos Island, 10,000 blocks)* | `vyx:tier_5_catalyst` / `draconicevolution:chaos_shard` | Ignitium Ingot + Desh → `2× Godforged Pearls`; Chaos Shard → Ultimate Pack Finale |

---

## 5. Intertwined Crafting & Synergy Accelerators

Vyx-Craft balances **crunchy cross-mod recipes** ([`vyx_intertwined_recipes.js`](../kubejs/server_scripts/vyx_intertwined_recipes.js)) with **non-locking domain tags** (`#vyx:tech_t1`–`#vyx:tech_t4`, `#vyx:wizardry_t1`–`#vyx:wizardry_t4`, `#vyx:dark_t1`–`#vyx:dark_t4`, `#vyx:bruiser_t1`–`#vyx:bruiser_t4`, `#vyx:colony_t1`–`#vyx:colony_t2`), **12 Keystones** ([`vyx_new_integrations.js`](../kubejs/server_scripts/vyx_new_integrations.js)), **64 Apex Synergy Recipes** ([`vyx_apex_recipes.js`](../kubejs/server_scripts/vyx_apex_recipes.js)), and **2×–8× Synergy Accelerators** ([`vyx_synergies.js`](../kubejs/server_scripts/vyx_synergies.js)):

- **Tech Intertwining:**
  - `oritech:machine_core_2` unites **Create Brass Casing + Powah Dielectric Casing + `#vyx:boss_t1`** *(2× yield via synergy)*.
  - `ae2:fluix_pearl` binds **AE2 Fluix + Aether Enchanted Gravitite + `#vyx:tech_t1`**.
  - `powah:ender_core` requires **Twilight Forest Carminite + `#vyx:boss_t2`**, while `powah:crystal_niotic` uses **Eternal Starlight Aethersent**.
  - `oritech:machine_core_4` & `hostilenetworks:prediction_matrix` tap **Undergarden** (`Utherium`, `Forgotten`, `Cloggrum`).
  - `ae2:quantum_entangled_singularity`, `oritech:machine_core_6`, and `tesseract:tesseract` converge in **The End / Enderscape** (`Nebulite`).
  - **Mekanism** bridges across realms: `steel_casing` (`#vyx:tech_t1`), `digital_miner` (Undergarden Utherium), `fission_reactor_casing` (Eternal Starlight Aethersent), `qio_drive_array` & `sps_casing` (Enderscape Nebulite), `mekasuit` & `meka_tool` (Otherside Reinforced Echo), and `fusion_reactor_controller` (`#vyx:realm_t5` + Antimatter).
- **Wizardry & Magitek Intertwining:**
  - `irons_spellbooks:upgrade_orb` requires **Deep Aether Skyjade + Aether Victory Medal + `#vyx:wizardry_t2`**.
  - `thaumaturge:ingot_void` & `arseng:source_acceptor` weave **Eternal Starlight** (`Aethersent`, `Thermal Springstone`) with `#vyx:wizardry_t2` / `#vyx:tech_t2`.
  - `cataclysm_spellbooks:technomancy_upgrade_orb` fuses **Eternal Starlight + `#vyx:tech_t3` + Harbinger Witherite**.
  - `irons_spellbooks:eldritch_manuscript` fuses **The Otherside Reinforced Echo + `#vyx:boss_t3` + Legendary Ink**.
- **Dark Magic Intertwining:**
  - `evilcraft:dark_power_gem` combines **Twilight Fiery Ingots + Graveyard Corruption + `#vyx:dark_t1`**.
  - **Neo Vitae & Sanguine Networks** bridge across `master_ritual_stone` (`#vyx:boss_t1` + `#vyx:dark_t1`), `sanguine_crafter` (Undergarden Utherium), and `virtual_sacrificer` / `suffering_incorporated` (HNN Prediction Matrix + `#vyx:tech_t2` + `#vyx:dark_t2`).
  - `malum:malignant_pewter_ingot`, `occultism:marid_essence`, and `forbidden_arcanus:eternal_stella` culminate in **The Otherside** (`Reinforced Echo`, `Soul Crystal`, `Warden Carapace`, `Heart of the Deep`).
- **Bruiser & Colony Intertwining:**
  - `immersive_aircraft:hull_reinforcement` blends **Create Sturdy Sheet + Aether Zanite + Deep Aether Bio Crystal + `#vyx:colony_t1`**.
  - `simplyswords:runic_tablet` blends **Undergarden Froststeel + Apotheosis Sigil + `#vyx:bruiser_t2`**.
  - `apotheosis:godforged_pearl` blends **Desh + `#vyx:boss_t4` + `#vyx:bruiser_t3`**.
### Shared materials and recipe changes

- **Metals & Plastic.** Almost Unified (`config/almostunified/unification/materials.json`) sets priority overrides for **PneumaticCraft** plastic (`c:plates/plastic`), **Oritech** steel (`c:ingots/steel`), **Mekanism** uranium ingots (`c:ingots/uranium`), **Occultism** silver (`c:ingots/silver`), and **Stellaris** desh (`c:ingots/desh`). Mod priority order also favors **Create** brass and copper nuggets, **Create: Crafts & Additions** electrum, **Oritech** nickel and raw uranium, **Mekanism** lead and bronze, **Immersive Engineering** aluminum and constantan, and **Ad Astra** ostrum and calorite. Use any mod's equivalent inputs in tagged recipes: any `#c:ingots/steel` works for the Rocket Station and NASA Workbench, Stellaris and Ad Astra desh/oil/rocket fuels interchange, and PneumaticCraft plastic, Oritech plastic sheets, and IE Duroplast share `#c:plates/plastic`. `oritech:biosteel_ingot` and `mekanism:hdpe_sheet` stay separate (`ignored_items`). Keep Draconium for the forge, since it does not substitute for space metal.
- **Wood.** Mix Aether, Deep Aether, Graveyard and Wisewood boards with regular planks for supplies. A stonecutter swaps matching mangrove and scorched planks, logs, wood and stripped variants one for one. This preserves the choice of furniture style.
- **Stone.** Try planetary cobble in a piston, lever or stone tool. Use solid stone variants in a repeater, computer or stonecutter. A stonecutter also exchanges the Cataclysm and Enderscape versions of polished End Stone.
- **Tools and food.** A diagonal iron spear uses an iron ingot and two sticks. Add redstone beside the bottom stick for the Structurize build tool. Two large milk bottles side by side give feta. Stack them vertically for yogurt. Craft a Farmer’s Delight milk bottle alone to switch to Easy Mob Farm milk.
- **Aether.** Two diagonal sky planks make Skyroot Sticks. Add a Skyroot Stick as a handle above a wooden bowl pattern for the Skyroot Bucket. Give a Skyroot Bed two stick legs. Put books in a vertical column between planks for the Skyroot Bookshelf.
- **Building.** Put the honeycomb in the center column for a wood-specific beehive. A horizontal row gives a generic hive. Four End Stone blocks in a square make bricks. Three across with one below the center make polished End Stone. Runic Malum walls take runic blocks.
- **Infernal Wings.** At a smithing table, leave the template slot empty. Put the Infernal Feather from the Hovering Inferno in the middle and the elytra on the right. Equip the result to finish the upgrade.
- **Scribing.** Pantomime takes seven glass blocks and one Arcane Essence. Phantom Block takes eight glass blocks. Linger replaces one of Wall’s two blaze rods with a clock.
- **Travel.** A Twilight Lich Trophy, ender pearl and amethyst shard make one Warp Stone. Four amethyst shards around a Powah Ender Core also make one. Warp Stones do not stack.
- **Rare finds.** Items an Apex path needs can always be crafted if chests let you down: the Rider Flute, Hunting Belt and Ring of the Seven Deadly Sins each take Relic Experience Bottles. A Karkinos claw, black pearl, echo shard and three nautilus shells make the Ominous Conch that calls the Shell Beast. The Dragon Egg stays in the grid when you use it for a Tier 5 Catalyst.

Check EMI before spending a trophy. The batch Core 4 still takes a T2 trophy and a Forgotten Ingot. Both prediction matrix shortcuts take a T2 catalyst. A separate loot roll can still provide some crafted items.

### Weapon and Armor Tiers
Every melee weapon with a tier is held inside that tier's damage range ([`vyx_combat_balance.js`](../kubejs/startup_scripts/vyx_combat_balance.js)), so the tier matters more than the mod. Swing speed never changes: daggers stay fast, hammers stay heavy. Numbers are before enchantments.

| Tier | Example gear | Damage per second (sword types) | Damage per second (slow weapons) |
|---|---|---|---|
| **1** | Iron, diamond | about `10–11` | about `8–9` |
| **1.5** | Steel, silver, osmium, ironwood | `11–17` | `10–15` |
| **2** | Netherite, fiery, gravitite, dragonbone | `14–20` | `11–18` |
| **3** | Undergarden, Starlight, Black Steel, Iesnium | `18–26` | `15–24` |
| **4** | Warden, Cursium, Witherite, Dragonsteel | `23–34` | `19–30` |
| **5** | Ignitium, Eternium, Halite | `29–43` | `24–38` |

Armor sets that were far off their tier were moved too: Refined Obsidian, Dark Metal, Dragonsteel and Tyr came down, while Warden, Resonarium, Malignant Stronghold and the Stellaris Jet Suit went up. Vethea gear keeps its own numbers, because you enter Vethea without your items.

### Tuned Magic & Tech Numerical Power Curves
Beyond recipe & dimension gating, Vyx-Craft directly dials in numerical scaling so upgrading tiers feels dramatically stronger:
- **Ars Nouveau ([`defaultconfigs/ars_nouveau-server.toml`](../defaultconfigs/ars_nouveau-server.toml)):** Novice starts disciplined (`75` max mana, `4` regen), while upgrading Spell Book tiers (`+125` max mana, `+4` regen per tier) and unlocking deep glyphs (`+20` max mana, `+0.5` regen per glyph) scales into massive Archmage pools.
- **Iron's Spells 'n Spellbooks ([`config/irons_spellbooks-server.toml`](../config/irons_spellbooks-server.toml) + [`config/irons_spellbooks_spell_config/`](../config/irons_spellbooks_spell_config/irons_spellbooks/)):** `spellGriefing = false` protects bases, `swordsCooldownMultiplier = 0.75` rewards Arcane Spellblades, and 34 core spells are power-tiered: **T1 Starter Spells (`0.85×`) → T2 Baseline (`1.00×`) → T3 High-Tier Spells (`1.20×`) → T4–5 Apex & Eldritch Spells (`1.40×`)**.
- **Powah! ([`config/powah.json5`](../config/powah.json5)):** Steep 7-tier exponential FE/t curve—Starter/Basic/Hardened generators stay lean (`15–1,600 FE/t`), Blazing holds Tier 2, and **Niotic (`16k FE/t` reactor, Eternal Starlight) → Spirited (`48k`) → Nitro (`160k`, Enderscape)** surge dramatically.
- **Oritech ([`config/oritech-common.toml`](../config/oritech-common.toml)):** Early Basic (`24 RF/t`) & Bio (`48 RF/t`) generators stay modest while Fuel (`384 RF/t`) and **Nuclear Reactors (`45,000 RF/t`, `1.5×` pulse output)** deliver huge late-game leaps.

---

## 6. Better Combat Universal Weapon Support

Every melee weapon in the pack (including **Simply Swords**, **Simply Swords: Cataclysm**, **Spartan Weaponry**, **L2 Weaponry**, and **Musket with Bayonet**) works seamlessly with **Better Combat** combos, weapon reach, sweeping arcs, and dual-wielding via:
1. Native mod `weapon_attributes` (e.g., Simply Swords, Cataclysm, etc. preserved untouched).
2. Our custom global Paxi datapack **[`config/paxi/datapacks/vyx_better_combat/`](../config/paxi/datapacks/vyx_better_combat/)** assigning curated Better Combat movesets (`sword`, `claymore`, `katana`, `cutlass`, `dagger`, `axe`, `heavy_axe`, `double_axe`, `hammer`, `mace`, `spear`, `halberd`, `glaive`, `lance`, `scythe`, `sickle`, `claw`, `fist`, `anchor`, `staff`, `battlestaff`, `wand`, `trident`) to every modded weapon that lacked native attributes (including all 7 new boss mods, Draconic Evolution, Ice & Fire, Oritech, EvilCraft, Malum, Forbidden & Arcanus, Mowzie's, Aquamirae, Born in Chaos, Legendary Monsters, Deep Aether, Undergarden, Eternal Starlight, and Deeper & Darker).
3. Tuned **[`config/bettercombat/fallback_compatibility.json`](../config/bettercombat/fallback_compatibility.json)** ensuring custom-crafted Silent Gear blades, hammers, spears, katanas, scythes, and axes inherit full Better Combat combos automatically.

---

## 7. One questbook, five paths

**Campaign Map** holds the story. Start at **Welcome to Vyx-Craft**. Follow the story to the right or use the shortcuts to open your hunts and paths. The links on every page jump to related pages and share the same progress.

Check **The hunt board** before fighting the Warden or Ender Dragon so those kills count. Hold quest items such as the Skor Gauntlet, Brass Dungeon Key and Gauntlet of Guard before using them. Alongside the 15 Main Story Bosses, the board offers **27 Optional Bosses**, including The Ender Keeper and Lady Luna — they are also featured as trials inside the **110 Apex Specialization** trees. Clear all 42 contracts for **Master Hunter**, the optional 100% Hunt Board badge.

The book has four layers across **10 sidebar folders (66 tabs)**. The full auto-generated list with every bonus is in **[Paths](PATHS.md)**.

| Layer | What the pages hold |
|---|---|
| **5 Main Paths** | **Engineer**, **Archmage**, **Occultist**, **Warrior**, and **The Primordial** each feature a capability-based trunk, six multi-route Staged-Diamond Specialization branches, and their **6 Pure Path Masters** inline on the Right Wing (travel is baked into the 5 paths; **MineColonies** is optional on the Campaign Map and **Farmer's Delight + Campfire Feasts** are baseline). |
| **30 Specializations** | Follow any parallel mod lane on a Specialization branch to its highlighted **Tier-3 Gateway Milestone** and earn its Emblem (`vyx:emblem_<slug>`). |
| **110 Triple-Combined Apex Specializations** | **30 Pure Path Masters** (6 inline on each Main Path page — finish **any 2 of 6** for Paragon Ascension) + **80 Cross-Path Hybrids** organized into **8 unified Cross-Path Atlases** of 10 Apexes each (`Magitech & Forge`, `Engines, Rails & Sky`, `War, Steel & Ordnance`, `Blood, Blade & Shadow`, `Coven, Soul & Necromancy`, `Dragon, Beast & Tide`, `Starlight, Rift & Runes`, `Realms, Relics & Convergence`), headlined by **Blood Dragon** and **Dragon Sorcerer**. Exact **11 per Specialization** (3 Pure + 8 Cross-Path, zero duplicate triples). Each requires **all 3 parent Tier-3 Gateways** (3-player **FTB Teams** can split one Gateway each to unlock it together!). |
| **Mod pages** | One detailed page per big mod, from its first item to its endgame. Links under the page show which paths use it. |

**2-Slot Active Buff System, Paragon Ascension & Path Harmony:**
- **Slot 1:** Equip 1 Main Path Emblem (`vyx:emblem_<main>`). Completing **both Pure Path Masters** of that path upgrades it to a **Paragon Emblem** (`vyx:paragon_<main>`).
- **Slot 2:** Equip 1 Specialization Emblem (`vyx:emblem_<spec>`) **or** 1 Apex Crest (`vyx:crest_<apex>`).
- **Path Harmony:** Matching Slot 2's parents to Slot 1 grants **`+10%` Resonance** (1–2 matching parents) or **`+20%` Resonance & `-1s` cooldown** (3/3 Pure Mastery).
- **Commands & Clearing:** Run **`/vyx buffs`** to inspect your active slots and Harmony bonus; **Shift+Right-Click** to clear a slot.

**Crossroads** holds the 12 keystones and the shared projects. A keystone is crafted from a pairing of mods and late recipes of those mods need it. If you skip one of the mods, craft the keystone from Tier 4 boss materials instead: four catalysts, a Tier 4 trophy, a Nether Star and one vanilla item. This route costs more.

Work on any number of paths, and hold each target before placing or using it. Item checks leave it in your inventory.

**Rewards.** Claim rewards individually, even on a team. The welcome quest gives bread and torches. Master Hunter and The Chaos Guardian each award a beacon and 1,000 XP. **Champions of Vyx-Craft** pays a dragon head and 500 XP once per player. The head can go on display or into a Draconic Endshelf.

**Shared projects.** You find them on the Crossroads page. The recipes work at any time and the quest accepts items from any source.

| Project | Combine | Batch |
|---|---|---|
| Warehouse sorters | Iron and brass plates, logic processor, glass | 8 Pipez item pipes |
| Airmail | Create propeller, canvas, brass plate | 2 aircraft propellers |
| Crystal electronics | Charged Certus Quartz, Source Gem, iron plate, redstone | 3 electron tubes |
| Academy rune press | Ancient Tome, Source Gem, Certus Quartz, obsidian | 3 blank runes |
| Spirit capacitors | Arcane Spirit, energized steel, diamond | 3 spirit-attuned gems |
| The colony mint | Ancient Tome, condensed blood, Arcane Spirit, two gold ingots | 3 Hallowed Gold ingots |
| Field workshop | Crimson Iron, brass plate, cogwheel | 2 industrial gears |
| An arcane alloy | Gold sheet, Source Gem, arcane essence, two iron ingots | 2 arcane ingots |

### Build ideas

Twelve older cross-mod ideas that still work alongside the five paths. For picking a path and Crest, see **[Playstyles](PLAYSTYLES.md)** and **[Paths](PATHS.md)**.

| # | Playstyle | Category | Core Mods | Endgame Win-Condition |
|---|---|---|---|---|
| **1** | **Industrial Artificer** | Pure Tech | Create, AE2, Powah!, Oritech, HNN, Tesseract, Stellaris, Draconic | Automated Draconic Fusion & Quantum Energy Grid |
| **2** | **Grand Archmage** | Pure Wizardry | Ars Nouveau, Thaumaturge, Iron's Spells, Cataclysm: Spellbooks, Apotheosis | Maxed Cataclysm/Eldritch Spellbooks & Apothic Library |
| **3** | **Dread Occultist** | Pure Dark Magic | EvilCraft, Malum, Occultism, Forbidden & Arcanus | Marid 6× Ore + Eternal Stella + Hephaestus Tier 5 |
| **4** | **Warlord & Colony Sovereign** | Pure Bruiser/Colony | MineColonies, Farmer's Delight, Simply Swords, Silent Gear, Apotheosis, Relics | T5 Stronghold + Perfect-Mythic Dragonsteel/Cataclysm Arsenal |
| **5** | **Techno-Arcanist** | Wizardry + Tech | Ars Creo, Ars Énergistique, AE2, Thaumaturge, Oritech, CC: Tweaked | ME Source Autocrafting + Cataclysm Technomancy |
| **6** | **Soulforge Mechanist** | Dark + Tech | EvilCraft, Malum, Occultism → Create, Pipez, AE2, Oritech, Draconic | Marid 6× & Dimensional Mineshafts feeding Oritech Nuclear |
| **7** | **Arcane Spellblade** | Wizardry + Bruiser | Iron's Spells, Ars Nouveau, Simply Swords, Better Combat, Silent Gear, Apotheosis | Spell-Imbued Runic/Cataclysm Melee Combos |
| **8** | **Sky-Captain Expeditionist** | Aerial + Exploration | Immersive Aircraft/Machinery, Waystones, Create, Aether/Deep Aether, Stellaris | Sky-Fleet Logistics from Aether to Orbital Starships |
| **9** | **Sanguine Cult Sovereign** | Dark + Colony | MineColonies + EvilCraft Blood Engines + Malum + Occultism + Forbidden & Arcanus | Living Colony powering Sanguine/Occult Rituals |
| **10** | **Mecha Warlord** | Tech + Bruiser | Oritech Exo-Suit, Powah Wireless, Create, Silent Gear, Cataclysm, Draconic | Powered Exo-Armor + Meat Shredder / Dragonsteel Melee |
| **11** | **Arcane Citadel Archon** | Wizardry + Colony | MineColonies Enchanter/University + Ars Familiars + Thaumaturge + Iron's Spells | Self-Sustaining Wizard City & Drygmy Boss Shrines |
| **12** | **Industrial Governor** | Tech + Colony | MineColonies Warehouse + Create Trains + AE2 Autocrafting + Oritech + Stellaris | Fully Automated Industrial City Launching Rockets |

---

## 8. Three Zero-Overlap Replayability Routes

Because not every dimension is required for the Main Campaign, replaying Vyx-Craft feels like a brand-new pack:

1. **Route A — *The Sky-Tech Space Race* (Industrial Governor / Sky-Captain)**
   - **Realms:** Overworld Automaton → **Nether** → **Aether + Deep Aether** *(AE2 Fluix & Aircraft)* → **The End / Enderscape** *(AE2 Quantum & Tesseracts)* → **Stellaris Space** → **Draconic Chaos**.
   - *Completely skips:* Twilight Forest, Undergarden, Eternal Starlight, and The Otherside!
2. **Route B — *The Cursed Occult Citadel* (Sanguine Cult / Dread Occultist)**
   - **Realms:** Overworld Graveyard Lich & Void Blossom → **Twilight Forest** *(EvilCraft Dark Power)* → **The Undergarden** *(HNN & Runic Blades)* → **The Otherside** *(Eternal Stella, Marid 6× & Malignant Pewter)* → **Cataclysm Apex Raids**.
   - *Completely skips:* Aether, Eternal Starlight, Tech Factories, and Space!
3. **Route C — *The Nomad Elden Boss-Rush* (Arcane Spellblade / Grand Archmage)**
   - **Realms:** Overworld Bosses (Wroughtnaut, Night Lich, Dragons) → **Aether + Deep Aether** *(Upgrade Orbs)* → **Eternal Starlight** *(Void Metal, Powah Niotic & Technomancy)* → **Wither: Reincarnated & Cataclysm** → **The End** → **Chaos Guardian**.
   - *Completely skips:* Twilight Forest, Undergarden, MineColonies, and Heavy Factories!
