# Vyx-Craft Progression & Cross-Mod Interconnect Design

**Target:** Minecraft `1.21.1` · NeoForge `21.1.269` · 429 Mods
**Paths & Crests:** See [`docs/PLAYSTYLES.md`](./PLAYSTYLES.md) and [`docs/PATHS.md`](./PATHS.md)  
**Core Pillars:**
1. **5 Main Paths** — *The Engineer*, *The Archmage*, *The Occultist*, *The Warrior*, and *The Primordial* — with travel woven into every path, optional **MineColonies** on the Campaign Map, and **Farmer's Delight + Campfire Feasts** as baseline utilities.
2. **30 Multi-Route Specializations & 110 Triple-Combined Apexes** — 6 Staged-Diamond branches per Main Path (each with a **Tier-3 Gateway Milestone** reachable via multiple mod lanes), feeding into **110 Apex Specializations** (**30 Pure Path Masters** inline on their Main Path pages + **80 Cross-Path Hybrids** across **8 unified Cross-Path Atlases**, headlined by **Blood Dragon** and **Dragon Sorcerer**), backed by **139 cross-mod Apex Synergy Recipes** (`vyx_apex_recipes.js`), **110 Emblem-catalyzed Crest shortcuts** (`vyx_cohesion_recipes.js`), and the **2-Slot Buff System + 2-of-6 Paragon Ascension + Path Harmony**.
3. **Synergies & Keystones** — You can skip one side of a Keystone pairing. Base solo routes stay playable, cross-mod shortcuts give higher yields, and every late-game **Keystone** (`vyx:keystone_*`) has a Tier 4 boss-material fallback recipe.
4. **Zero Obsolescence** — Earlier systems (Create, Immersive Engineering, MineColonies, Silent Gear, Ars Nouveau, Astral Sorcery, Occultism, Malum, Thaumaturge, Hexerei) keep feeding Tier 4–5 recipes.
5. **Tag-Based Branching Dimension Gates** — Realm gates use tier catalyst tags (`#vyx:tier_1_catalyst` through `#vyx:tier_5_catalyst`), boss trophy tags (`#vyx:boss_t1` through `#vyx:boss_t4`), and realm material tags (`#vyx:realm_t1` through `#vyx:realm_t5`). You can reach the endgame through multiple realm routes without being forced into every dimension.

---

## Main Story Bosses

Complete these **15 Hunt Board contracts** across Tiers 1–5. The table lists the bosses required for victory, including Goety and DivineRPG encounters.

| Tier | Main Story Bosses |
| --- | --- |
| 1 | Ferrous Wroughtnaut, Void Blossom, Ur-Ghast |
| 2 | Valkyrie Queen, The Vizier (Goety), Ancient Entity (DivineRPG) |
| 3 | Wither Reincarnated, Fire Dragon, The Apostle (Goety) |
| 4 | Warden, Ender Dragon, The Harbinger, Twilight Demon (DivineRPG) |
| 5 | Ignis, Ender Guardian |

For **Champions of Vyx-Craft**, also finish **The Chaos Guardian** by recovering a Chaos Shard in the outer End. This finale is separate from the Hunt Board.

The remaining **27 Optional Bosses**, including The Ender Keeper and Lady Luna, offer specific endgame unlocks and appear as trials inside the **110 Apex Specialization** trees. Complete all **42 contracts** for **Master Hunter**, the optional 100% Hunt Board badge.

## 1. The Five Paths & Cross-Mod Bridges

Each of the **5 Main Paths** has six Staged-Diamond multi-route branches on its quest tree (**30 Specializations** in total — each ending in a highlighted **Tier-3 Gateway Milestone**) plus **6 Pure Path Masters** inline on its Right Wing. The **110 Triple-Combined Apex Specializations** (30 Pure inline + 80 Cross-Path Hybrids across **8 unified Cross-Path Atlases**, exact **11 per Specialization**: 3 Pure + 8 Cross-Path, zero duplicate triples) each require **all 3 parent Tier-3 Gateways** (unlockable cooperatively in 3-player **FTB Teams**!). Equip a Main Path Emblem (or **Paragon Emblem** after finishing **any 2 of 6** Pure Masters of that path) in **Slot 1**, and a Specialization Emblem or **Apex Crest** in **Slot 2** for **Path Harmony** (`+10%` Resonance for 1–2 matching parents, `+20%` & `-1s` cooldown for 3/3 Pure Mastery). Run **`/vyx buffs`** to inspect active slots or **Shift+Right-Click** to clear one. Visit **Crossroads** for Keystones and shared projects, or open a mod page for detailed instructions.

> **Implementation rule:** Base recipes stay accessible (or keep a boss/realm fallback). Combining sibling mods rewards you with 2×–8× batch shortcuts (`vyx_synergies.js`), 139 Triple-Apex cross-mod recipes (`vyx_apex_recipes.js`), boss remembrances (`vyx_remembrances.js`), and the 12 path Keystones (`vyx_new_integrations.js`).

### The Engineer *(Mechanical, Rail, Airships, Pressure, Industrial & Orbital Tech)*
`Create` · `Railways` · `Create Aeronautics` · `Immersive Aircraft` · `Immersive Engineering` · `PneumaticCraft` · `Mekanism` · `Powah!` · `Ender IO` · `AE2` · `Oritech` · `Stellaris` · `Ad Astra` · `Hostile Neural Networks` · `Tesseract`
- **Create → AE2, Oritech & Mekanism:** Precision Mechanisms stamp 2× AE2 Processors. Create Brass Casing + Powah materials double Oritech Machine Core 2 and Mekanism Steel Casing yields.
- **PneumaticCraft + Mekanism + Ender IO (`vyx:keystone_pressure`):** Pressure Lattice connects pressurized armor and drones, Mekanism Quantum Entangloporter and Atomic Disassembler, and Ender IO Octadic Capacitors and Staff of Travelling.
- **Immersive Engineering Bridges:** `vyx:keystone_skyforged` links Create Aeronautics with IE HV Capacitors and Tesla Coils. `vyx:keystone_ballistic` links Create Big Cannons with IE Railguns and Gun Turrets.
- **Star Path (`vyx:keystone_starbound`):** Stellaris and Ad Astra share unified Desh, oils, and rocket fuels, with Astral Sorcery Starmetal gating orbital entry (plus a boss-material Starmetal route).
- **Storage & Power Bridges:** Sophisticated Storage connects to AE2 Storage Buses early; Applied Mekanistics, Applied Pneumatics, and Ender IO conduits tie gas, pressure, and item logistics together.

### The Archmage *(Spellcasting, Starlight, Planar Rifts & Enchanting)*
`Iron's Spellbooks` · `Cataclysm: Spellbooks` · `Ars Nouveau` · `Thaumaturge` · `Astral Sorcery` · `Eternal Starlight` · `Apotheosis` · `Forbidden & Arcanus` · `Waystones` · `Enderscape` · `The Aether`
- **Ars Nouveau + Thaumaturge → Iron's Spells:** Source Gems and Thaumaturge reagents produce deterministic Arcane Essence, Epic/Legendary Ink, Upgrade Orbs, and Apothic Endshelves.
- **Astral Sorcery Bridges:** `vyx:keystone_celestial` links Astral Sorcery with AE2 and Applied Astral Sorcery. `vyx:keystone_starbound` links Astral Sorcery Starmetal with Stellaris and Ad Astra rockets.
- **Spellsteel (`vyx:keystone_spellsteel`):** Joins Iron's Spellbooks, Ars Nouveau, and Silent Gear for melee-caster loadouts.
- **Rift & Waystone Networks:** Rift Arcanist weaves Waystones, Forbidden & Arcanus, Enderscape, and The Aether into fast planar travel and cross-realm gear.

### The Occultist *(Dark Rituals, Blood, Souls, Demons & Coven Witchcraft)*
`Goety` · `Vampirism` · `Neo Vitae` · `EvilCraft` · `Malum` · `Occultism` · `Hexerei` · `Hexalia` · `Corail Tombstone`
- **Blood Ecosystem (`vyx:keystone_sanguine`):** Vampirism, Werewolves, Neo Vitae, EvilCraft, and Hexerei share unified blood fluids (`#c:blood`, `#neovitae:essentia_vitae`) and cross-mod shortcuts for slates, runes, and faction weapons.
- **Undead & Soul Ecosystem (`vyx:keystone_necrotic`):** Goety, Corail Tombstone, and Malum feed into Necrotic Core for Goety's Philosopher's Stone and Abyss Crown, plus renewable Grave's Dust and Essence of Undeath.
- **Hexerei + Hexalia + Farmer's Delight (`vyx:keystone_coven`):** Coven's Concord bridges herbal brews, brooms, and rituals into top-tier Hexerei, Hexalia, and culinary upgrades.
- **Thaumic Pact (`vyx:keystone_thaumic`):** Joins Thaumaturge and Occultism for Tier 4 Storage Stabilizers and Dimensional Mineshafts.
- **Dark Tech Bridges:** Sanguine Networks pairs Neo Vitae with Hostile Neural Networks, and Occultism crushers/mineshafts feed Oritech and Mekanism ore lines.

### The Warrior *(Martial Gear, Artillery, Relics, Boss Hunting & Divine Ascension)*
`Better Combat` · `Silent Gear` · `Simply Swords` · `Spartan Weaponry` · `Simply Bows` · `Create Big Cannons` · `Apotheosis` · `Relics` · `Artifacts` · `Jewelry` · `Cataclysm` · `DivineRPG` · `Draconic Evolution`
- **Gear Calibration:** Silent Gear alloys craft Apotheosis Gem Dust, Sigils of Socketing, and Simply Swords Runic Tablets. All melee weapons follow the 5-tier DPS bands in `vyx_combat_balance.js`.
- **Divine Relic (`vyx:keystone_divine`):** Bridges DivineRPG endgame realms and Awakened Halite gear with Draconic Evolution.
- **Boss Remembrances:** Overworld and dimension boss trophies unlock 2×–8× cross-path shortcuts (`vyx_remembrances.js`) and satisfy `#vyx:boss_t1` through `#vyx:boss_t4` gates so pure combat players never have to touch tech or magic.

### The Primordial *(Beasts, Dragons, Abyssal Seas, Wild Flora & Untamed Realms)*
`Werewolves` · `Ice & Fire` · `Aquamirae` · `Naturalist` · `Critters & Companions` · `Species` · `Mobs of Mythology` · `Twilight Forest` · `The Aether` · `The Undergarden` · `The Otherside` · `Hexalia` · `Hexerei`
- **Beastheart (`vyx:keystone_beast`):** Links Werewolves hunting gear with Ice & Fire dragon materials.
- **Primal Ecology & Realms:** Commands lunar transformations, mythical mounts, dragonsteel bloodlines, abyssal ocean raids, botanical rituals, and mastery across Twilight, Aether, Undergarden, and the Otherside.
- **Baseline Utilities (Campaign Map):** Optional **MineColonies** settlements and **Farmer's Delight + Campfire Feasts** support every path equally; MineColonies Ancient Tomes accelerate wizardry and dark magic crafting.

---

## 2. Five-Tier Master Progression Matrix

Real dimension gates below match [`kubejs/server_scripts/vyx_dimension_gates.js`](../kubejs/server_scripts/vyx_dimension_gates.js).

### Tier 1 — Frontier & Awakening
- **Realms & Bosses:** **Overworld** (`Terralith`, `Towns & Towers`, `YUNG's`, `Explorify`, `Born in Chaos`, `Mowzie's Mobs`, `Mobs of Mythology`, `Bosses of Mass Destruction`, `Bosses' Rise`, `Goety` Brood Mother & Crone). Unlocks **The Twilight Forest** via `vyx:twilight_key` (`#vyx:boss_t1` + `#vyx:tier_1_catalyst` + Diamond + Ender Pearl) and **DivineRPG Iceika** via `divinerpg:snow_globe` or `divinerpg:ice_stone` (`#vyx:realm_t1` + `#vyx:boss_t1` + `#vyx:tier_1_catalyst`). **The Nether** and **The Aether** are open without a custom key.
- **Tech:** **Create** (waterwheels, windmills, basic processing), **Mekanism** (Metallurgic Infuser, Osmium, Basic Control Circuit), **Immersive Engineering** (Coke Oven, Blast Furnace, steel, Iron Mechanical Components), **PneumaticCraft** (Compressed Iron, basic pressure), **Ender IO** (Conductive Alloy, basic conduits), **Sophisticated Storage/Backpacks**, **Pipez**.
- **Magic:** **Ars Nouveau** (Tier 1, Starbuncles), **Thaumaturge** (early research), **Iron's Spells** (Copper/Iron), **Astral Sorcery** (Rock Crystals, Luminous Crafting Table), **Hexerei** (Mixing Cauldron, Infused Fabric, early brooms), **Hexalia** (Salt, Small Cauldron, Herbalist Huts).
- **Occult:** **Goety** (Ectoplasm, Soul Energy, early focuses), **Vampirism** (Vampire/Hunter initiation, Blood-Infused Iron), **Werewolves** (initiation, Pelts, silver gear), **Neo Vitae** (early altar & weak orbs), **EvilCraft** (Dark Gems, Blood Extractor), **Malum** (Spirit Altar), **Occultism** (Foliot 2× crusher), **Corail Tombstone**.
- **Warrior & Primordial:** **MineColonies** (Tier 1–2, optional baseline), **Farmer's Delight + Campfire Feasts**, **Silent Gear** (Crimson Iron, Blaze Gold), **Simply Swords**, **Spartan Weaponry**, **Immersive Armors**, **DivineRPG** Overworld ores (Realmite, Arlemite, Rupee), **Immersive Aircraft**, **HT's TreeChop** / **Panda's Falling Trees**.

### Tier 2 — Fire, Sky & Deep Roots
- **Realms & Bosses:** **The Nether** (`Incendium`, `Cataclysm` Netherite Monstrosity), **The Twilight Forest** (Hydra, Snow Queen), **The Aether & Deep Aether** (Valkyrie Queen, Sun Spirit, Eye of the Storm), **DivineRPG Iceika** (and Overworld/Nether bosses: Ancient Entity, Kitra, The Watcher, King of Scorchers), **Aquamirae**, **The Graveyard**, **Ice & Fire** Stage 1–3 Dragons, **Goety** Vizier, **Vampirism** Vampire Baron, **Werewolves** Alpha Werewolf, and **Tier 2 Ascendants** (*Oberyx*, *Zephyrion*, *Cinderlord Azhgar*, *Thalassor*). *(Note: **Ur-Ghast** is a **Tier 1** Main Story Boss.)*
- **Tech:** **Create** (Brass Age, Trains, `Ice & Fire x Create`), **Mekanism** (Steel Casing, Advanced Control Circuit, Reinforced Alloy), **Immersive Engineering** (Electronic Components, Diesel Generator, Crusher), **PneumaticCraft** (Printed Circuit Board, Pressure Chamber, oil refining), **Ender IO** (Energetic Alloy, Source/Pressure Conduits), **Powah!** (Starter → Hardened + Blazing), early **AE2** (`fluix_pearl` via Aether Gravitite), **Oritech** (`machine_core_2`), **Create Aeronautics** (Levitite).
- **Magic:** **Ars Nouveau** (Tier 2, Drygmys, `Ars Creo`), **Thaumaturge** (Thaumium, Infusion Altar), **Astral Sorcery** (Starmetal, Resonating Gems, Starlight Altar, constellation attunement), **Hexerei** (Moon Dust, Dark Coven), **Hexalia** (Mutavis), **Iron's Spells** (Cinder Essence, Epic Ink, `upgrade_orb` via Deep Aether Skyjade + Aether Victory Medal).
- **Occult:** **Goety** (Cursed Metal, early servants & brews), **Vampirism** (Enhanced Blood-Infused Iron, Altar of Infusion, Pure Blood 3), **Werewolves** (Dark Pelt, Beast/Survivalist forms), **Neo Vitae** (Master Ritual Stone, Apprentice/Magician orbs), **EvilCraft** (`dark_power_gem`), **Malum** (Soul-Stained Steel), **Occultism** (Djinni 3× crushers), **Forbidden & Arcanus** (Hephaestus Forge Tier 1–2).
- **Warrior & Primordial:** **MineColonies** (Tier 3), **Silent Gear** (Crimson Steel, Netherite/Fiery/Gravitite), **Dragonbone**, **DivineRPG** Shadow Bar & Torridite, **Create Big Cannons** (Nethersteel), **Immersive Machinery**, **Apotheosis** (Rare–Epic + Gems).

### Tier 3 — The Under-Realms & Industrial Awakening
- **Realms & Bosses:** All four Tier 3 realms open **in parallel** from `#vyx:realm_t2` + `#vyx:boss_t2` + `#vyx:tier_2_catalyst`:
  - **The Undergarden** (`undergarden:catalyst`, + Gold + Diamond)
  - **Eternal Starlight** (`eternal_starlight:seeking_eye`, + Amethyst + Eye of Ender — **not** gated behind the Undergarden)
  - **DivineRPG Arcana** (`divinerpg:arcana_portal_frame`)
  - **DivineRPG Eden** (`divinerpg:divine_stone` & `divinerpg:eden_block`) → **Wildwood** (`divinerpg:wildwood_block`, `#vyx:tier_3_catalyst`)
  - Plus **Ice & Fire** Stage 4–5 Dragons, **Wither: Reincarnated**, mid **Cataclysm** (Ancient Remnant, Maledictus, Leviathan, Scylla), **Goety** Apostle & Redstone Monstrosity, **DivineRPG** Sunstorm/Termasect/Parasecta/Dramix, **Legendary Monsters**, and **Tier 3 Ascendants** (*Morgrath*, *Astraea*, *Haemarch*).
- **Tech:** **Mekanism** (Digital Miner via Undergarden Utherium; Fission Reactor Casing via Eternal Starlight Aethersent; Elite Circuit, Atomic Alloy, Refined Obsidian, HDPE, Applied Mekanistics), **Oritech** (`machine_core_4`, Oil Refinery, Enderic Laser), **AE2** full Autocrafting + Wireless Terminals + **Ars Énergistique** (`source_acceptor` via Eternal Starlight), **Powah!** (`crystal_niotic` via Eternal Starlight), **PneumaticCraft** (Advanced Pressure Tube, Drones, Aerial Interface & Pneumatic Chestplate via `vyx:keystone_pressure`), **Immersive Engineering** (Advanced Electronic Components, Arc Furnace, Duroplast; HV Capacitor/Tesla Coil via `vyx:keystone_skyforged`; Railgun/Gun Turret via `vyx:keystone_ballistic`), **Ender IO** (Vibrant Alloy, End Steel, Staff of Travelling), **Hostile Neural Networks** (`prediction_matrix` via Undergarden Cloggrum), **CC: Tweaked**.
- **Magic:** **Ars Nouveau** (Tier 3 Archmage), **Thaumaturge** (`ingot_void` via Eternal Starlight), **Astral Sorcery** (Celestial & Lumen Crystals, Celestial Altar, Applied Astral Sorcery), **Hexerei** (Crystal Ball, Netherite Broom Tip via `vyx:keystone_coven`), **Hexalia** (Celestial Crystal, Morphora & Sage Pendant via `vyx:keystone_coven`), **Iron's Spells** (Legendary Ink) + early **Cataclysm: Spellbooks**.
- **Occult:** **Goety** (Dark Metal, Lichdom, Philosopher's Stone & Abyss Crown via `vyx:keystone_necrotic`), **Vampirism** (Pure Blood 4, Ultimate Heart Seeker & Improved Garlic Diffuser via `vyx:keystone_sanguine`), **Werewolves** (White Pelt template via `vyx:keystone_sanguine`, Dark Pelt Chestplate via `vyx:keystone_beast`), **Neo Vitae** (`sanguine_crafter` via Undergarden Utherium, Hellforged Ingots) + **Sanguine Networks**, **Occultism** (Afrit 4× crushers, Dimensional Mineshaft via `vyx:keystone_thaumic`), **Malum** (Malignant Pewter), **Forbidden & Arcanus** (Hephaestus Forge Tier 3–4).
- **Warrior & Primordial:** **MineColonies** (Tier 4–5), **Dragonsteel**, **Simply Swords** (`runic_tablet` via Undergarden Froststeel + Apotheosis), **DivineRPG** Hellstone & Bloodgem, **Apotheosis** Mythic + Flawless Gems.

### Tier 4 — The Abyss & The Void
- **Realms & Bosses:**
  - **The Otherside** (`deeperdarker:heart_of_the_deep` — drops from the Warden, or craft with `#vyx:realm_t3` + `#vyx:boss_t3` + `#vyx:tier_3_catalyst` + Echo Shards + Sculk Catalyst)
  - **The End & Enderscape** (12 unique `endrem:*` Eyes — 8 have crafting recipes in `vyx_dimension_gates.js`, the rest come from loot; **Ender Dragon**, **Obsidilith**, **Cataclysm** Harbinger, **Goety** Ender Keeper)
  - **Thaumaturge Outer Lands** (Eldritch Warden, Hierophant, Golem)
  - **DivineRPG Twilight Chain:** **Apalachia** (`divinerpg:apalachia_block`, `#vyx:boss_t3` + `#vyx:tier_3_catalyst`) → **Skythern** (`divinerpg:skythern_block`, `#vyx:realm_t4` + `#vyx:tier_4_catalyst`) → **Mortum** (`divinerpg:mortum_block`, `#vyx:boss_t4` + `#vyx:tier_4_catalyst`)
  - **Tier 4 Ascendants:** *Yth'agul*, *The Hollow Choir*, *Vesper*.
- **Tech:** **Mekanism** (QIO Drive Array & SPS Casing via Enderscape Nebulite; MekaSuit & Meka-Tool via Otherside Reinforced Echo; Ultimate Circuit, Polonium, Plutonium, Antimatter), **Oritech** (`machine_core_6`, Nuclear & Particle Accelerator), **Powah!** (Spirited → Nitro), **AE2** (`quantum_entangled_singularity` via Nebulite, Quantum Ring & Spatial Anchor via `vyx:keystone_celestial`), **Tesseract** (Nebulite), **Ender IO** (Octadic Capacitor).
- **Magic:** **Astral Sorcery** (Attuned Celestial Crystal, Iridescent Altar & Celestial Gateway via `vyx:keystone_starbound`; Lumen Crystallizer & Resplendent Prism via `vyx:keystone_celestial`), **Iron's Spells** (`eldritch_manuscript` via Otherside Echo) + endgame **Cataclysm: Spellbooks** (`technomancy_upgrade_orb` via Eternal Starlight + Harbinger Witherite), **Apothic Enchanting** (`echoing_sculkshelf`).
- **Occult:** **Occultism** (`marid_essence` 6× crushers via Otherside Soul Crystal & Warden Carapace), **Forbidden & Arcanus** (`eternal_stella` via Heart of the Deep & Reinforced Echo, Hephaestus Forge Tier 5), **Goety** (Void Echo, Blade of Ender), **Neo Vitae** (Archmage & Transcendent Blood Orbs), **Malum** (Void Salts).
- **Warrior & Primordial:** Perfect-Gem Mythic **Cataclysm / Dragonsteel / Warden / Resonarium / Simply Swords** loadouts, **DivineRPG** Apalachia/Skythern/Mortum gear, maxed **MineColonies** Tier 5.

### Tier 5 — Orbit, Vethea & Chaos *(Endgame Pinnacle)*
- **Realms & Bosses:**
  - **Space (Stellaris & Ad Astra):** `stellaris:rocket_station` and `ad_astra:nasa_workbench` require `#vyx:realm_t4` + `#vyx:boss_t4` + `#vyx:tier_4_catalyst` + Steel + `astralsorcery:starmetal_ingot` (with a boss-material Starmetal fallback and Nether Star option for the Resonating Gem). `ad_astra:launch_pad` takes Steel + Starmetal + `#vyx:tier_4_catalyst`. Ad Astra Tier 2 Rockets take Starmetal; Tier 3 and Tier 4 Rockets require `vyx:keystone_starbound`. Explore the **Moon** (Desh), **Mars** (Ostrum), **Venus & Mercury** (Calorite, Plutonium), **Jupiter** (Corronium, Neptunium), and **Glacio**, plus **Tier 5 Ascendants** (*Ares Prime*, *Ishtar*, *Hermaion*, *Jove*).
  - **DivineRPG Vethea:** `divinerpg:nightmare_bed` requires Mortum Heart + Mortum Block + `#vyx:boss_t4` + `#vyx:realm_t4` + `#vyx:tier_4_catalyst` (separate inventory realm; Hive Queen, Quadro, Karos, Raglok, Wreck, Lady Luna).
  - **Endgame Finale:** **Cataclysm** Ignis & Ender Guardian, **Draconic Evolution** **Chaos Guardian** (outer End Chaos Islands), and **Tier 6 Ascendant** (*VYX, the Convergence*).
- **Endgame Gates & Gear:**
  - `draconicevolution:wyvern_core` requires `#vyx:realm_t5` + `#vyx:boss_t4` + `#vyx:tier_4_catalyst` + Draconium Core + Nether Star.
  - `draconicevolution:crafting_core` requires `draconicevolution:wyvern_core` + `#vyx:realm_t4` + `#vyx:boss_t4` + `#vyx:tier_4_catalyst` + Draconium Ingots.
  - `mekanismgenerators:fusion_reactor_controller` requires `#vyx:realm_t5` + Antimatter + `#vyx:boss_t4`.
  - `apotheosis:godforged_pearl` requires Desh + `#vyx:boss_t4` + `#vyx:bruiser_t3` + Sigil of Socketing.
  - **Awakened Halite** (`vyx:keystone_divine`), **Ad Astra Jet Suit** (`vyx:keystone_starbound`), **Draconic Evolution** (Wyvern → Draconic → Chaotic), and maxed **Apotheosis / Spellbook / Relic** kits share endgame parity.

---

## 3. Tag-Driven KubeJS Architecture

All KubeJS gates and synergies in [`kubejs/server_scripts/vyx_tags.js`](../kubejs/server_scripts/vyx_tags.js) use tiered tags so you can substitute whichever mods you invested in:

- **Domain Tags:**
  - `#vyx:tech_t1`, `#vyx:tech_t2`, `#vyx:tech_t3`, `#vyx:tech_t4` — Create, Mekanism, Immersive Engineering, PneumaticCraft, Ender IO, Powah!, AE2, Oritech, HNN, CC: Tweaked, Create Aeronautics, Applied Mekanistics, Applied Astral Sorcery.
  - `#vyx:wizardry_t1`, `#vyx:wizardry_t2`, `#vyx:wizardry_t3`, `#vyx:wizardry_t4` — Ars Nouveau, Thaumaturge, Iron's Spellbooks, Cataclysm: Spellbooks, Astral Sorcery, Hexerei, Hexalia, Ars Énergistique.
  - `#vyx:dark_t1`, `#vyx:dark_t2`, `#vyx:dark_t3`, `#vyx:dark_t4` — Goety, Vampirism, Werewolves, Neo Vitae, Corail Tombstone, EvilCraft, Malum, Occultism, Forbidden & Arcanus, The Graveyard.
  - `#vyx:bruiser_t1`, `#vyx:bruiser_t2`, `#vyx:bruiser_t3`, `#vyx:bruiser_t4` — Silent Gear, Simply Swords, Apotheosis, Relics, Ice & Fire, DivineRPG, Create Big Cannons, Werewolves, Born in Chaos, Aquamirae, Legendary Monsters, Cataclysm.
  - `#vyx:colony_t1`, `#vyx:colony_t2` — Farmer's Delight feasts, Waystones, Domum Ornamentum, MineColonies Ancient Tomes, Immersive Aircraft/Machinery.
- **Boss & Realm Tags:**
  - `#vyx:boss_t1`, `#vyx:boss_t2`, `#vyx:boss_t3`, `#vyx:boss_t4` — Boss trophies and Ascendant Remembrances (`vyx:remembrance_*`).
  - `#vyx:realm_t1`, `#vyx:realm_t2`, `#vyx:realm_t3`, `#vyx:realm_t4`, `#vyx:realm_t5` — Materials from any dimension in that tier (including Twilight Forest, Nether, Aether, Undergarden, Eternal Starlight, Otherside, End/Enderscape, Stellaris, Ad Astra, and DivineRPG realms).
- **Convergence Catalyst Tags:**
  - `#vyx:tier_1_catalyst` through `#vyx:tier_5_catalyst` — Accept both the corresponding `vyx:tier_1_catalyst`..`vyx:tier_5_catalyst` item and direct domain milestones from that tier.
- **Keystones (12):** `vyx:keystone_starbound`, `vyx:keystone_celestial`, `vyx:keystone_sanguine`, `vyx:keystone_necrotic`, `vyx:keystone_coven`, `vyx:keystone_thaumic`, `vyx:keystone_skyforged`, `vyx:keystone_pressure`, `vyx:keystone_ballistic`, `vyx:keystone_divine`, `vyx:keystone_spellsteel`, `vyx:keystone_beast` — each craftable from its paired mods or via the Tier 4 boss fallback.
