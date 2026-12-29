# Vyx-Craft Master Playbook & Player Guide

**Minecraft `1.21.1` · NeoForge `21.1.269` · 217 Mods · 12 Playstyles · 8 Branching Realms · 26+ Scaled Bosses**

Welcome to the official **Vyx-Craft** Master Playbook. Whether you're spinning up a fresh server with your party or plotting a brand-new replay route, this guide explains how every system interlocks—from RAM & shader tuning to branching dimensions, boss scaling, custom loot tables, intertwined cross-mod crafting, Better Combat weapon animations, and all 12 Playstyles.

---

## 1. Quick Start, RAM, Shaders & Multiplayer Setup

### Client Setup (Prism Launcher)
1. Import **`Vyx-Craft-0.1.0.mrpack`** into Prism Launcher (`Add Instance → Import`).
2. **Java:** Java 21 (Temurin or Zulu recommended).
3. **Client RAM:** `6144–8192 MiB` (`6–8 GB` — preset reference in [`prism/client-ram.cfg`](../prism/client-ram.cfg)). Do not exceed 10 GB on clients unless using very high render distance.
4. **Shaders Baseline (Pre-Tuned):** **Complementary Shaders – Unbound `r5.10.1`** ships pre-configured via [`config/iris.properties`](../config/iris.properties) and [`shaderpacks/ComplementaryUnbound_r5.10.1.zip.txt`](../shaderpacks/ComplementaryUnbound_r5.10.1.zip.txt) for **maximum visual quality at the lowest GPU cost**:
   - Real-Time Shadows set to `Low` + `Very Smooth` filtering at `7 chunks` (sharp, smooth shadows at +30–40% FPS over High).
   - `Entity Shadows: OFF`, `Advanced Color Tracing: OFF`, `World-Space Reflections: OFF`, `Rain Puddles: OFF`, `Night Nebulae: OFF` (huge FPS savings in MineColonies towns, mob farms, and boss raids).
   - Keeps **Medium Water Reflections (Half-Res)**, **Low Light Shafts (Godrays)**, **Medium Unbound Clouds**, **Glowing Vanilla + Modded Ores**, **Full Special Portal Effects**, **Unbound Aurora**, **Subtle Bloom**, and **FXAA**.
   - Press **`K`** in-game anytime to toggle shaders on or off.
5. **Custom Start Screen:** FancyMenu v3 displays pack version, RAM/shader tips, and multiplayer features cleanly on the title screen with Realms clutter hidden.

### Dedicated Server Setup
- Run [`server/setup-server.sh`](../server/setup-server.sh) (Linux/macOS) or [`server/setup-server.ps1`](../server/setup-server.ps1) (Windows).
- Automatically downloads the exact **NeoForge `21.1.269`** installer and syncs server-only mods via `packwiz-installer-bootstrap.jar` (client-only mods like FancyMenu, Iris, Sodium, and Complementary Shaders are automatically skipped).
- **Server RAM:** Pre-configured in [`server/user_jvm_args.txt`](../server/user_jvm_args.txt) at **`-Xms10G -Xmx12G`** with Java 21 G1GC tuning (recommended for 4–8 players).

### Co-op Party & Base Protection Rules
- **Map & Waypoints:** **Xaero's Minimap**, **Xaero's World Map**, and **XaeroPlus** handle minimap, fullscreen world mapping, cave mode, and cross-dimension boss/Waystone waypoints (FTB Chunks' built-in minimap HUD is pre-disabled in [`config/ftbchunks-client.snbt`](../config/ftbchunks-client.snbt) so there is zero HUD overlap while keeping FTB Chunks base claiming & force-loading active).
- **FTB Teams:** Click the top-left inventory icon (or run `/ftbteams party create`) to form a Party. Party members share **Main Campaign** quest progress and **FTB Chunks** claims while choosing completely different **Playstyle Questbooks**.
- **Lootr:** Every dungeon, structure, and stronghold chest generates **private per-player loot**—nobody steals your party's early Relics, Spellbooks, or End Remastered Eyes.
- **Smart Monsters, Zero Base Griefing:**
  - `Enhanced AI` makes monsters genuinely tactical, while [`kubejs/server_scripts/vyx_base_protection.js`](../kubejs/server_scripts/vyx_base_protection.js) blocks miner tunneling, Ravager wall-smashing, and creeper wall-breaching.
  - `Ice & Fire` spawns Dragons and deadly roosts at **`> 700 blocks`** from spawn (`worldgen.dangerousDistanceLimit: 700.0`) with **dragon block griefing disabled**.
  - Claim your base and MineColony via **FTB Chunks** for full explosion & protection coverage.

---

## 2. Branching World Progression (Not Every Dimension Is Required!)

Vyx-Craft uses a **Branching Diamond Progression** so every playthrough can follow a completely different route to **The End**, **Stellaris Space**, and the **Chaos Guardian**—while still gating major tier jumps behind **Boss Kills (`#vyx:boss_t1..t4`)** and giving **every single dimension mandatory mod progression lines**.

```
                          [ TIER 1: OVERWORLD & ELDEN HUNTS ]
                           Kill >= 1 Tier 1 Boss (#vyx:boss_t1)
                                           |
             +-----------------------------+-----------------------------+
             v                             v                             v
   [ TIER 2A: TWILIGHT ]          [ TIER 2B: NETHER ]         [ TIER 2C: AETHER + ]
   (Powah Ender Core,            (Create Brass, Powah,         DEEP AETHER
    EvilCraft Dark Power,         Iron's Cinder, Silent        (AE2 Fluix Pearl,
    Waystones Shortcuts)          Crimson, BOMD/Cataclysm)      Iron's Upgrade Orbs,
             |                             |                    Aircraft Hulls)
             +--------------+--------------+--------------+--------------+
                            | (Pick >= 1 T2 Realm + #vyx:boss_t2)
             +--------------+--------------+--------------+
             v                             v              v
   [ TIER 3A: UNDERGARDEN ]      [ TIER 3B: OTHERSIDE ]  [ TIER 3C: ETERNAL STARLIGHT ]
   (Oritech Core 4, HNN          (Eternal Stella,        (Powah Niotic, Thaumaturge
    Matrices, Simply Swords       Marid 6x, Malum         Void Metal, Ars Energistique,
    Runic Tablets)                Malignant, Eldritch)    Cataclysm Technomancy Orbs)
             |                             |                             |
             +-----------------------------+-----------------------------+
                                           v
                  [ TIER 4 CONVERGENCE: 12 UNIQUE END REMASTERED EYES ]
                  (Any mix of Dungeon Loot Eyes + 8 Realm-Crafted Eyes)
                                           |
                                           v
                        [ TIER 4: THE END + ENDERSCAPE ]
                  (AE2 Quantum Singularity, Oritech Core 6, Tesseracts)
                                           |
                     (Requires #vyx:realm_t4 + #vyx:boss_t4 + T4 Catalyst)
                                           v
               [ TIER 5: STELLARIS SPACE -> DRACONIC EVOLUTION -> CHAOS ]
                  (Desh/Heavy Metal -> Wyvern Core & Godforged Pearls
                   -> Fusion Crafting -> Chaos Guardian Party Raid)
```

### Main Progression Gate Keys
| Transition | Gate Item | Recipe Requirement |
|---|---|---|
| T1 → Twilight Forest | `vyx:twilight_key` | `#vyx:boss_t1` + `#vyx:tier_1_catalyst` + Diamond + Ender Pearl |
| T2 → Undergarden *(Branch 3A)* | `undergarden:catalyst` | `#vyx:realm_t2` + `#vyx:boss_t2` + `#vyx:tier_2_catalyst` |
| T2 → Eternal Starlight *(Branch 3C)* | `eternal_starlight:seeking_eye` | `#vyx:realm_t2` + `#vyx:boss_t2` + `#vyx:tier_2_catalyst` *(decoupled from Undergarden!)* |
| T3 → The Otherside *(Branch 3B)* | `deeperdarker:heart_of_the_deep` | Drop from Warden **OR** craft with `#vyx:realm_t3` + `#vyx:boss_t3` + `#vyx:tier_3_catalyst` + Echo Shards |
| T4 → The End | 12 Unique `endrem:*` Eyes | Dungeon/structure loot **OR** 8 deterministic realm/playstyle craftable Eyes |
| T4 → Stellaris Space | `stellaris:rocket_station` | `#vyx:realm_t4` + `#vyx:boss_t4` + `#vyx:tier_4_catalyst` + Steel |
| T5 → Draconic Evolution | `draconicevolution:wyvern_core` & `crafting_core` | `#vyx:realm_t5` (Space) + `#vyx:boss_t4` + `#vyx:tier_4_catalyst` |

---

## 3. Dimension → Mod Requirement Matrix

Even though you can skip dimensions on your **Main Campaign** route, **every single dimension is required for specific mid/late mod progression milestones**:

| Dimension | Key Materials & Boss Drops | Mods Requiring This Realm |
|---|---|---|
| **Overworld Bosses** | `wrought_helmet`, `automaton_head`, `void_thorn`, `corruption`, `yeti_ice`, `abyssal_amethyst`, `*_dragon_heart`, `shadow_orb` | **Oritech** (`machine_core_2`), **EvilCraft** (`dark_power_gem`), **Silent Gear** (Dragonsteel), **Apotheosis** Socketing, `#vyx:boss_t1..t3` Gates |
| **Twilight Forest** | `naga_scale`, `fiery_ingot`, `carminite`, `lich_trophy`, `hydra_trophy` | **Powah!** (`ender_core`), **EvilCraft** (`dark_power_gem`), **Waystones** (`warp_stone` 4×), **End Remastered** (`nether_eye` / `cursed_eye`) |
| **Incendium Nether** | `blaze_rod`, `netherite_scrap`, `blazing_eye`, `underworld_arena_key`, `dragon_skull`, `ignitium_ingot` | **Create** (Blaze Burners / `sturdy_sheet`), **Powah!** (`crystal_blazing`), **Iron's Spells** (`cinder_essence`), **Silent Gear** (`crimson_steel`), **Cataclysm** (Ignis / Monstrosity) |
| **Aether + Deep Aether** | `zanite_gemstone`, `enchanted_gravitite`, `victory_medal`, `deep_aether:skyjade`, `bio_crystal`, `medal_of_honor` | **AE2** (`fluix_pearl`), **Iron's Spellbooks** (`upgrade_orb`), **Immersive Aircraft** (`hull_reinforcement`), **End Remastered** (`exotic_eye`) |
| **The Undergarden** | `cloggrum_ingot`, `froststeel_ingot`, `utherium_crystal`, `forgotten_ingot` | **Oritech** (`machine_core_4`), **Hostile Neural Networks** (`prediction_matrix`), **Simply Swords** (`runic_tablet`), **End Remastered** (`cold_eye` / `cursed_eye`) |
| **Eternal Starlight** | `aethersent_ingot`, `thermal_springstone` | **Powah!** (`crystal_niotic`), **Thaumaturge** (`ingot_void`), **Ars Énergistique** (`source_acceptor`), **Cataclysm: Spellbooks** (`technomancy_upgrade_orb`), **End Remastered** (`lost_eye`) |
| **The Otherside** | `heart_of_the_deep`, `reinforced_echo_shard`, `warden_carapace`, `soul_crystal` | **Forbidden & Arcanus** (`eternal_stella`), **Occultism** (`marid_essence` 6×), **Malum** (`malignant_pewter_ingot`), **Iron's Spellbooks** (`eldritch_manuscript`), **Apothic Enchanting** (`echoing_sculkshelf`) |
| **The End + Enderscape** | `enderscape:nebulite`, `dragon_breath`, `obsidian_heart`, `void_core` | **AE2** (`quantum_entangled_singularity`), **Oritech** (`machine_core_6`), **Tesseract**, **Stellaris** (`rocket_station`) |
| **Stellaris Space** | `desh_ingot`, `heavy_metal_ingot`, `corronium_ingot`, `neptunium_ingot`, `plutonium_ingot` | **Draconic Evolution** (`wyvern_core`, `crafting_core`), **Apotheosis** (`godforged_pearl`), **Oritech** Nuclear, **Chaos Guardian** Finale |

---

## 4. Five-Tier Scaled Boss Encyclopedia & Custom Loot Tables

All **26+ major bosses** are scaled cleanly by Danger Tier in [`kubejs/server_scripts/vyx_boss_scaling.js`](../kubejs/server_scripts/vyx_boss_scaling.js) (**difficult, tactical, and doable**—never bullet-sponge nonsense) and inject guaranteed progression loot via [`kubejs/server_scripts/vyx_loot_tables.js`](../kubejs/server_scripts/vyx_loot_tables.js).

### Tier Multipliers & Guaranteed LootJS Drops
| Tier | HP | Damage | Armor (Mult / Cap) | Guaranteed & Bonus Boss Drops (LootJS) |
|---|---|---|---|---|
| **Tier 1** *(Frontier)* | `1.20×` | `1.15×` | `1.10×` (cap 10) | `1× Tier 1 Catalyst`, `2–4 Gem Dust`, `1–2 Relic XP (75%)`, `3–6 Arcane Essence (65%)`, `2–4 Warp Dust (50%)` |
| **Tier 2** *(Sky & Fire)* | `1.35×` | `1.25×` | `1.20×` (cap 14) | `1× Tier 2 Catalyst`, `4–6 Gem Dust`, `1× Sigil of Socketing (60%)`, `2–4 Relic XP (85%)`, `1× Runic Tablet (45%)`, `1–2 Epic Ink (50%)` |
| **Tier 3** *(Under-Realms)* | `1.55×` | `1.35×` | `1.25×` (cap 18) | `1× Tier 3 Catalyst`, `1–2 Sigils`, `4–6 Relic XP`, `1–2 Runic Tablets (75%)`, `1–2 Legendary Ink (70%)`, `1× Stellarite (35%)` |
| **Tier 3 Special** *(Wither & I&F Dragons)* | `1.30×` | `1.20×` | `1.15×` (cap 16) | Same as Tier 3 *(lighter multiplier because Wither: Reincarnated has overhauled AI and Dragons scale Stages 1–5)* |
| **Tier 4** *(Abyss & Void)* | `1.85×` | `1.50×` | `1.30×` (cap 22) | `1× Tier 4 Catalyst`, `1× Godforged Pearl (85%)`, `2–3 Legendary Ink`, `1× Upgrade Orb (55%)`, `6–8 Relic XP`, `2× Runic Tablets (80%)` |
| **Tier 5** *(Pinnacle)* | `2.10×` | `1.65×` | `1.35×` (cap 26) | `1× Tier 5 Catalyst`, `2–3 Godforged Pearls`, `1× Eldritch Manuscript (60%)`, `4–8 Draconium Ingots`, `8–12 Relic XP` *(Chaos Guardian uses `1.25×` HP override for fair shield pacing)* |

*Dungeon & Lootr Chests are strictly tiered across **4 Dungeon Difficulty Tiers** ([`vyx_dungeon_difficulty.js`](../kubejs/server_scripts/vyx_dungeon_difficulty.js) + [`vyx_loot_tables.js`](../kubejs/server_scripts/vyx_loot_tables.js) + [`config/lootr-common.toml`](../config/lootr-common.toml)) so early Overworld Lootr chests NEVER leak Netherite, Runic Tablets, Godforged Pearls, or Legendary Ink:*

| Dungeon Difficulty | Example Structures & Zones | Non-Boss Mob Scaling | Lootr Chest Rewards |
|---|---|---|---|
| **Tier 1 — Frontier** | Villages, Shipwrecks, Mineshafts, Small Dungeons, Towns & Towers, Seven Seas Small Ships, Surface Camps | `1.0×` baseline | Starter nudges only (`Warp Dust`, `Gem Dust`, `Arcane Essence`, `Source/Dark Gems`, `Ancient Tomes`); **Netherite/Totems/Endgame drops scrubbed!** |
| **Tier 2 — Contested** | Strongholds, Mansions, Trial Chambers, Temples, Graveyard Crypts, Aquamirae, Mid *Dungeons Arise* (Thornborn, Coliseum, Plague Asylum, Shiraz), Twilight/Nether/Aether | `1.25× HP` · `1.15× DMG` · `+2 Armor` | `Gem Dust`, `Epic Ink`, `Blank Runes`, `Relic XP`, rare `Sigil of Socketing` & `Tier 1 Catalyst` |
| **Tier 3 — Perilous** | Hard *Dungeons Arise* (Foundry, Keep Kayra, Infested Temple, Heavenly Fleet, Aviary), Bastions/Fortresses, Undergarden, Eternal Starlight, Bosses' Rise, Mid Cataclysm | `1.55× HP` · `1.30× DMG` · `+4 Armor` | `Runic Tablets`, `Sigils`, `Legendary Ink`, `Stellarite`, `Relic XP (2–3)`, `Tier 2 Catalyst` *(raw Overworld Netherite still downgraded to Diamond!)* |
| **Tier 4 — Abyssal** | Ancient Cities, The Otherside, End Cities & Enderscape, Cataclysm Ancient Factory / Burning Arena / Ruined Citadel | `1.85× HP` · `1.45× DMG` · `+6 Armor` | High-rate `Runic Tablets`, `Legendary Ink`, `Sigils`, `Godforged Pearls`, `Upgrade Orbs`, `Tier 3 Catalyst` |

### Boss Roster & Elden Remembrance Recipes
| Tier | Bosses & Where to Find Them | Key Trophy / Tag | Prestige Remembrance Unlock (`vyx_remembrances.js`) |
|---|---|---|---|
| **T1** | **Ferrous Wroughtnaut** (Underground), **Umvuthi** (Savanna), **Bronze Automaton** *(Mobs of Mythology)*, **Void Blossom** *(BOMD Caves)*, **Yeti & Pirate Captain** *(Bosses' Rise)*, **Naga / Twilight Lich / Minoshroom**, **Aether Slider**, **Starlight Gatekeeper**, **Cloud Golem / Skeletosaurus / Dune Sentinel** | `#vyx:boss_t1` | Wrought Helmet → `4× Sigils`; Automaton Head → `3× Precision Mechanisms`; Void Thorn → `4× Source Gem Blocks`; Yeti Ice → `4× Crimson Steel`; Lich Trophy → `4× Warp Stones` |
| **T2** | **Frostmaw & Sculptor** *(Mowzie's)*, **Captain Cornelia** *(Aquamirae)*, **Night Lich** *(BOMD Cold Towers)*, **Corrupted Champion / Lich** *(The Graveyard)*, **Sandworm & Kraken** *(Bosses' Rise)*, **Lord Pumpkinhead & Krampus** *(Born in Chaos)*, **Hydra / Ur-Ghast / Alpha Yeti / Snow Queen**, **Valkyrie Queen & Sun Spirit**, **Eye of the Storm** *(Deep Aether Brass Dungeon)*, **Netherite Monstrosity**, **Legendary Monsters T2** | `#vyx:boss_t2` | Frostmaw Crystal → `8× Relic XP`; Cornelia Amethyst → `2× Apothic Seashelves`; Graveyard Corruption → `4× Soul-Stained Steel`; Ancient Anima → `4× Legendary Ink`; Hydra Trophy → `4× Powah Ender Cores`; Victory Medal / Medal of Honor → `2–3× Upgrade Orbs` |
| **T3** | **Wither: Reincarnated** *(Overhauled multi-phase Wither)*, **Ice & Fire Fire/Ice/Lightning Dragons**, **Nether Gauntlet** *(BOMD)*, **Underworld Knight & Infernal Dragon** *(Bosses' Rise)*, **Dark Doppelganger**, **Forgotten Guardian** *(Undergarden)*, **Starlight Golem / Lunar Monstrosity / Permafrost**, **Ancient Remnant / Maledictus / The Leviathan / Scylla** *(Cataclysm)*, **Withered Abomination / Lava Eater / Shulker Mimic** | `#vyx:boss_t3` | Fire/Ice/Lightning Dragon Hearts → `3× Oritech Fluxite / Legendary Ink / Powah Niotic`; Infernal Dragon Skull → `3× Fire Dragonsteel`; Shadow Orb → `2× Eldritch Manuscripts`; Corrupted Soul + Withered Horn → `2× Runic Tablets` |
| **T4** | **The Warden** *(Ancient Cities / Otherside)*, **Ender Dragon** *(YUNG's End Island)*, **Obsidilith** *(BOMD End Pillars)*, **The Harbinger** *(Cataclysm Ancient Factory)* | `#vyx:boss_t4` | Warden Carapace + Soul Crystal → `2× Echoing Sculkshelves`; Witherite + Void Core → `2× Wyvern Cores` |
| **T5** | **Ignis** *(Nether Burning Arena)*, **Ender Guardian** *(End Ruined Citadel)*, **Chaos Guardian** *(End Chaos Island, 10,000 blocks)* | `vyx:tier_5_catalyst` / `chaos_shard` | Ignitium Ingot → `2× Godforged Pearls`; Chaos Shard → Ultimate Pack Finale |

---

## 5. Intertwined Crafting & Synergy Accelerators

Vyx-Craft balances **crunchy cross-mod recipes** ([`vyx_intertwined_recipes.js`](../kubejs/server_scripts/vyx_intertwined_recipes.js)) with **non-locking domain tags** (`#vyx:tech_t1..t4`, `#vyx:wizardry_t1..t4`, `#vyx:dark_t1..t4`, `#vyx:bruiser_t1..t4`, `#vyx:colony_t1..t2`) and **2×–8× Synergy Accelerators** ([`vyx_synergies.js`](../kubejs/server_scripts/vyx_synergies.js)):

- **Tech Intertwining:**
  - `oritech:machine_core_2` unites **Create Brass Casing + Powah Dielectric Casing + `#vyx:boss_t1`** *(2× yield via synergy)*.
  - `ae2:fluix_pearl` binds **AE2 Fluix + Aether Enchanted Gravitite + `#vyx:tech_t1`**.
  - `powah:ender_core` requires **Twilight Forest Carminite + `#vyx:boss_t2`**, while `powah:crystal_niotic` uses **Eternal Starlight Aethersent**.
  - `oritech:machine_core_4` & `hostilenetworks:prediction_matrix` tap **Undergarden** (`Utherium`, `Forgotten`, `Cloggrum`).
  - `ae2:quantum_entangled_singularity`, `oritech:machine_core_6`, and `tesseract:tesseract` converge in **The End / Enderscape** (`Nebulite`).
- **Wizardry & Magitek Intertwining:**
  - `irons_spellbooks:upgrade_orb` requires **Deep Aether Skyjade + Aether Victory Medal + `#vyx:wizardry_t2`**.
  - `thaumaturge:ingot_void` & `arseng:source_acceptor` weave **Eternal Starlight** (`Aethersent`, `Thermal Springstone`) with `#vyx:wizardry_t2` / `#vyx:tech_t2`.
  - `cataclysm_spellbooks:technomancy_upgrade_orb` fuses **Eternal Starlight + `#vyx:tech_t3` + Harbinger Witherite**.
  - `irons_spellbooks:eldritch_manuscript` fuses **The Otherside Reinforced Echo + `#vyx:boss_t3` + Legendary Ink**.
- **Dark Magic Intertwining:**
  - `evilcraft:dark_power_gem` combines **Twilight Fiery Ingots + Graveyard Corruption + `#vyx:dark_t1`**.
  - `malum:malignant_pewter_ingot`, `occultism:marid_essence`, and `forbidden_arcanus:eternal_stella` culminate in **The Otherside** (`Reinforced Echo`, `Soul Crystal`, `Warden Carapace`, `Heart of the Deep`).
- **Bruiser & Colony Intertwining:**
  - `immersive_aircraft:hull_reinforcement` blends **Create Sturdy Sheet + Aether Zanite + Deep Aether Bio Crystal + `#vyx:colony_t1`**.
  - `simplyswords:runic_tablet` blends **Undergarden Froststeel + Apotheosis Sigil + `#vyx:bruiser_t2`**.
  - `apotheosis:godforged_pearl` blends **Stellaris Heavy Metal + `#vyx:boss_t4` + `#vyx:bruiser_t3`**.
- **Avoiding one mod never soft-locks you:** Every cross-mod slot uses a tiered domain tag (`#vyx:*_t*`), so any sibling mod in that tier works—and combining sibling mods unlocks 2×–8× EMI shortcuts!

### Tuned Magic & Tech Numerical Power Curves
Beyond recipe & dimension gating, Vyx-Craft directly dials in numerical scaling so upgrading tiers feels dramatically stronger:
- **Ars Nouveau ([`defaultconfigs/ars_nouveau-server.toml`](../defaultconfigs/ars_nouveau-server.toml)):** Novice starts disciplined (`75` max mana, `4` regen), while upgrading Spell Book tiers (`+125` max mana, `+4` regen per tier) and unlocking deep glyphs (`+20` max mana, `+0.5` regen per glyph) scales into massive Archmage pools.
- **Iron's Spells 'n Spellbooks ([`defaultconfigs/irons_spellbooks-server.toml`](../defaultconfigs/irons_spellbooks-server.toml) + [`config/irons_spellbooks_spell_config/`](../config/irons_spellbooks_spell_config/irons_spellbooks/)):** `spellGriefing = false` protects bases, `swordsCooldownMultiplier = 0.85` rewards Arcane Spellblades, and 34 core spells are power-tiered: **T1 Starter Spells (`0.85×`) → T2 Baseline (`1.00×`) → T3 High-Tier Spells (`1.20×`) → T4–5 Apex & Eldritch Spells (`1.40×`)**.
- **Powah! ([`config/powah.json5`](../config/powah.json5)):** Steep 7-tier exponential FE/t curve—Starter/Basic/Hardened generators stay lean (`15–1,600 FE/t`), Blazing holds Tier 2, and **Niotic (`16k FE/t` reactor, Eternal Starlight) → Spirited (`48k`) → Nitro (`160k`, Enderscape)** surge dramatically.
- **Oritech ([`config/oritech-common.toml`](../config/oritech-common.toml)):** Early Basic (`24 RF/t`) & Bio (`48 RF/t`) generators stay modest while Fuel (`384 RF/t`) and **Nuclear Reactors (`45,000 RF/t`, `1.5×` pulse output)** deliver huge late-game leaps.

---

## 6. Better Combat Universal Weapon Support

Every melee weapon across all 214 mods works seamlessly with **Better Combat** combos, weapon reach, sweeping arcs, and dual-wielding via:
1. Native mod `weapon_attributes` (e.g., Simply Swords, Cataclysm, etc. preserved untouched).
2. Our custom global Paxi datapack **[`config/paxi/datapacks/vyx_better_combat/`](../config/paxi/datapacks/vyx_better_combat/)** assigning curated Better Combat movesets (`sword`, `claymore`, `katana`, `cutlass`, `dagger`, `axe`, `heavy_axe`, `double_axe`, `hammer`, `mace`, `spear`, `halberd`, `glaive`, `lance`, `scythe`, `sickle`, `claw`, `fist`, `anchor`, `staff`, `battlestaff`, `wand`, `trident`) to every modded weapon that lacked native attributes (including all 7 new boss mods, Draconic Evolution, Ice & Fire, Oritech, EvilCraft, Malum, Forbidden & Arcanus, Mowzie's, Aquamirae, Born in Chaos, Legendary Monsters, Deep Aether, Undergarden, Eternal Starlight, and Deeper & Darker).
3. Tuned **[`config/bettercombat/fallback_compatibility.json`](../config/bettercombat/fallback_compatibility.json)** ensuring custom-crafted Silent Gear blades, hammers, spears, katanas, scythes, and axes inherit full Better Combat combos automatically.

---

## 7. All 12 Playstyles Quick-Pick Guide

Open the **FTB Quests** book in-game—each playstyle has a dedicated 19-quest chapter with a bold **Central Focus Spine** (large hexagons) plus upper/lower exploration tracks so you can explore every supporting mod at your own pace.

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
