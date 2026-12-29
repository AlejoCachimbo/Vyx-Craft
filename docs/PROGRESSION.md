# Vyx-Craft Progression & Cross-Mod Interconnect Design

**Target:** Minecraft `1.21.1` · NeoForge `21.1.269` · 191 Mods  
**Playstyle Breakdown (12 Pure, Hybrid & Colony Lanes):** See [`docs/PLAYSTYLES.md`](./PLAYSTYLES.md)  
**Core Pillars:**
1. **Four Parallel Progression Lanes** — *Tech*, *Wizardry*, *Dark Magic*, and *Bruiser / Colony* — each offering competitive **resource gathering** and **combat** at every tier.
2. **Synergy Accelerators, Never Hard Mod-Locks** — Avoiding *any* individual mod is never game-breaking. Mods remain playable standalone (just slower or pricier), while feeding sibling mods together unlocks **faster, cheaper, or higher-yield shortcut recipes**.
3. **Zero Obsolescence** — Earlier investments (Create lines, MineColonies, Silent Gear, Ars Nouveau, Occultism, Malum, Thaumaturge) stay permanently valuable through Tier 5.
4. **Tag-Based Parallel Dimension Gates** — Every dimension gate uses tier catalyst tags (`#vyx:tier_1_catalyst` … `#vyx:tier_5_catalyst`) craftable via **any of the 4 lanes** (plus a pricier pure-exploration/boss-drop fallback), so skipping any mod only slows progression slightly—never soft-locks it.

---

## 1. Intra-Lane Synergy Webs *(Accelerators, Not Hard Locks)*

> **Implementation rule for KubeJS:** Keep base recipes working (or add a pure-realm/vanilla fallback) and reward cross-mod investment with **2× yield, skipped intermediates, or deterministic recipes** that replace RNG grinds.

### Lane A — Energy & Mechanical Tech
`Create` → `Powah!` & `AE2` → `Oritech` & `Hostile Neural Networks` & `Tesseract` → `Stellaris` → `Draconic Evolution`
- **Create → AE2:** Standard AE2 Inscriber works standalone; Create `Precision Mechanism` / `Electron Tube` unlocks faster bulk processor & controller shortcuts.
- **Create + Powah → Oritech:** Oritech works standalone; combining Create `Brass Casing` / `Sturdy Sheet` + Powah `Energized Steel` yields **2× Machine Cores / Frames**.
- **AE2 + Powah + Oritech → Tesseract & HNN:** Each remains craftable via its base/tier recipe; cross-mod recipes with Powah `Ender Core`, AE2 `Fluix Pearl`, and Oritech frames are significantly cheaper.
- **Tier 4–5 Convergence (Stellaris & Draconic):** Gated by **Dimension Tier** (End / Otherside / Space metals) + `#vyx:tier_4_catalyst` / `#vyx:tier_5_catalyst` (satisfiable by *any* lane, with Tech synergy recipes offering the highest output efficiency).
- **Sophisticated Storage/Backpacks → AE2:** Early tiered storage hooks directly into AE2 Storage Buses rather than being replaced.

### Lane B — Wizardry / Arcane Magic
`Ars Nouveau` ↔ `Thaumaturge` ↔ `Iron's Spells 'n Spellbooks` ↔ `Cataclysm: Spellbooks`
- **Ars Nouveau ↔ Thaumaturge:** Both play cleanly solo; Ars `Source Gem` / `Archwood` and Thaumaturge reagents unlock cheaper cross-crafting shortcuts (`Create: Thaumaturgy` & `Ars Énergistique` add automation bridges).
- **Ars Nouveau + Thaumaturge → Iron's Spells:** Solo Iron's Spells relies on dungeon looting & salvaging; feeding Ars `Source Gem` / `Magebloom` or Thaumaturge catalysts lets you **deterministically craft** Upgrade Orbs, Arcane Essence, and higher-tier Spellbooks much faster.
- **Iron's Spells + Eternal Starlight + Ice & Fire + Cataclysm → Cataclysm: Spellbooks:** Boss drops and Starlight crystals unlock deterministic endgame spell upgrades.

### Lane C — Dark / Occult Magic
`EvilCraft` → `Malum` → `Occultism` → `Forbidden & Arcanus`
- **EvilCraft ↔ Malum ↔ Occultism:** Each mod progresses normally solo; feeding EvilCraft `Dark Gem`/Blood into Malum and Malum Spirits/`Runewood` into Occultism chalks/matrices gives cheaper, higher-yield shortcuts.
- **Forbidden & Arcanus Accelerator:** `Hephaestus Forge` upgrades & `Eternal Stella` remain obtainable through standard F&A exploration, while combining EvilCraft `Dark Power Gem` + Malum `Malignant Pewter` + Occultism `Iesnium` provides a reliable craftable shortcut.

### Lane D — Bruiser / Martial / Colony
`MineColonies` + `Farmer's Delight` ↔ `Silent Gear` ↔ `Simply Swords` ↔ `Apotheosis` ↔ Boss Mods (`Mowzie's`, `Aquamirae`, `Ice & Fire`, `Born in Chaos`, `Legendary Monsters`, `Cataclysm`, `Relics`)
- **MineColonies + Farmer's Delight:** Completely optional to run a colony, but running one automates bulk materials, enchanted books, and high-saturation raid feasts.
- **Silent Gear + Dimension Metals → Simply Swords:** Alloyed dimension metals upgrade Silent Gear and unlock deterministic crafting/upgrading of Simply Swords runic & unique weapons (supplementing dungeon RNG).
- **Boss Trophies → Apotheosis & Dimension Keys:** Boss drops craft Apotheosis socketing/reforging materials and satisfy every `#vyx:tier_X_catalyst` tag so pure combat/exploration players never have to touch tech or magic mods.

---

## 2. Five-Tier Master Progression Matrix

### Tier 1 — Frontier & Awakening
- **Environment:** **Overworld** (`Terralith`, `Towns & Towers`, `YUNG's` Dungeons/Mineshafts/Temples, `Explorify`, `Naturalist`, `Species`, `Friends&Foes`, `Creeper/Enderman Overhaul`, `Born in Chaos`, early `Mowzie's Mobs`) → unlocks **The Twilight Forest** (Naga, Lich) via custom 4-lane `vyx:twilight_key` (`#twilightforest:portal/activator`).
- **Resource Gathering & Processing:**
  - *Tech:* **Create** (Waterwheels, Windmills, Press/Mixer/Crusher, farms), **Sophisticated Storage & Backpacks**, basic **Pipez**.
  - *Wizardry:* **Ars Nouveau** (Tier 1, Starbuncles, Imbuement), **Thaumaturge** (early research & crucible), **Create: Thaumaturgy**.
  - *Dark Magic:* **EvilCraft** (Blood Extractor, Dark Gems), **Malum** (Spirit Altar), **Occultism** (Foliot 2× crusher).
  - *Colony / Gathering:* **MineColonies** (Tier 1–2), **Farmer's Delight**, **Silent Gear** (early custom tools), **FallingTree**.
- **Combat:** **Better Combat**, **Simply Swords** (base), **Silent Gear**, **Immersive Armors**, **Better Tridents**, early **Artifacts/Relics**, **Apotheosis** (Common–Uncommon), **Iron's Spells** (Copper/Iron), **Ars** Tier 1, **Malum** crude scythe, **Immersive Aircraft**.

### Tier 2 — Fire, Sky & Deep Roots
- **Environment:** **The Nether** (`Incendium`, `YUNG's` Fortresses, early `Cataclysm` Netherite Monstrosity), **Twilight Forest** climax (Hydra, Ur-Ghast, Snow Queen), **The Aether** (Bronze/Silver/Gold dungeons, Valkyrie Queen, Sun Spirit), Overworld **Aquamirae**, **Illager Invasion**, **Mutant Monsters**, **Ice & Fire** Stage 1–3 Dragons.
- **Resource Gathering & Processing:**
  - *Tech:* **Create** (Brass Age, Blaze Burners, Trains, `Ice & Fire x Create`), **Powah!** (Starter → Hardened + Player Transmitter), early **AE2** (Storage Bus onto Sophisticated Storage), **Easy Mob Farm**.
  - *Wizardry:* **Ars Nouveau** (Tier 2, Enchanting Apparatus, Drygmys, **Ars Creo**), **Thaumaturge** (Infusion Altar).
  - *Dark Magic:* **Occultism** (Djinni 3× crushers, spirit storage, familiars), **Malum** (Soul-Stained Steel), **Forbidden & Arcanus** (Hephaestus Forge Tier 1–2).
  - *Colony / Gathering:* **MineColonies** Tier 3 (University, Blacksmith, Smeltery), **Silent Gear** Netherite/Fiery/Zanite/Gravitite alloys.
- **Combat:** **Simply Swords** (Netherite/Runic), **Dragonbone**, **Mowzie's/Aquamirae** weapons, **Apotheosis** (Rare–Epic + Gems), **Iron's Spells** (Gold/Diamond/Netherite), **Ars** Tier 2, **Malum** Soul-Stained Steel, **Immersive Machinery**.

### Tier 3 — The Under-Realms & Industrial Awakening
- **Environment:** **The Undergarden** (`undergarden:catalyst` gated behind Tier 2 + any 1 lane catalyst) → **Eternal Starlight** (`seeking_eye` / portal gated behind Undergarden + Tier 2), **When Dungeons Arise**, **Ice & Fire** Stage 4–5 Dragons (**Dragonsteel**), **Cataclysm** mid bosses (Ancient Remnant, Maledictus, Leviathan), **Legendary Monsters**.
- **Resource Gathering & Processing:**
  - *Tech:* **Oritech** (powered multiblocks, Oil/Fuel, Enderic Laser quarry), **AE2** full Autocrafting + **Wireless Terminals** + **Ars Énergistique**, **Powah!** (Blazing → Niotic), **Tesseract**, **Hostile Neural Networks**, **CC: Tweaked**.
  - *Wizardry:* **Ars Nouveau** (Tier 3 Archmage, Source-to-ME), **Thaumaturge** advanced alchemy/infusion.
  - *Dark Magic:* **Occultism** (Afrit 4× crushers + **Dimensional Mineshafts**), **Malum** (Malignant Pewter), **Forbidden & Arcanus** (Hephaestus Forge Tier 3–4 + **Eternal Stella**), **EvilCraft** advanced blood processing.
  - *Colony / Gathering:* **MineColonies** Tier 4–5 autonomous supply network, **Silent Gear** Utherium/Forgotten/Starlight/Dragonsteel upgrades.
- **Combat:** **Dragonsteel**, **Cataclysm** weapons, **Simply Swords** Uniques, **Relics** mid-high trees, **Apotheosis** Mythic + Flawless Gems, **Iron's Spells** (Legendary/Eldritch + **Cataclysm: Spellbooks**), **Malum** Malignant gear, **Draco Arcanus**, **Oritech** exo-gear.

### Tier 4 — The Abyss & The Void
- **Environment:** **The Otherside** (`Deeper & Darker` — Warden `Heart of the Deep` + Tier 3 upgrade) → **The End** (`End Remastered` 12 unique Eyes woven across Tiers 1–4 realms/bosses + `Enderscape` + `YUNG's` End Island Dragon + `Cataclysm` Ignis, Harbinger & Ender Guardian).
- **Resource Gathering & Processing:**
  - *Tech:* **Oritech** Nuclear & Particle Accelerator, **Powah!** (Spirited → Nitro), **AE2 Quantum Bridge**, **HNN** boss predictions (Wither/Warden/Dragon).
  - *Wizardry:* Endgame **Ars Nouveau** + **Ars Énergistique** + **Thaumaturge** void catalysis.
  - *Dark Magic:* **Occultism** (**Marid 6× crushers** & Eldritch Mineshafts), **Forbidden & Arcanus** (Hephaestus Forge Tier 5), **Malum** / **EvilCraft** void-soul catalysis.
  - *Colony / Gathering:* Maxed **MineColonies** Tier 5 + **Otherside/Enderscape** rare harvesting.
- **Combat:** **Apotheosis** Perfect Gems + Mythic Reforged **Cataclysm / Dragonsteel / Warden / Simply Swords** Uniques (made unbreakable via **Eternal Stella**), Endgame **Cataclysm: Spellbooks** + **Iron's Spells**, maxed **Malum / F&A / EvilCraft**, Endgame **Oritech** exo-suit.

### Tier 5 — Orbit & Chaos *(Endgame Pinnacle)*
- **Environment:** **Stellaris** (Moon → Mars → Venus → Mercury; Desh, Ostrum, Calorite) → **Draconic Evolution** (Chaos Islands & **Chaos Guardian** ultimate party raid).
- **Resource Gathering & Processing:**
  - Cross-lane convergence for **Stellaris** Rockets and **Draconic Fusion Crafting** (Create precision assemblies + Oritech fuel/nuclear + AE2 autocrafting + Powah Nitro + Ars/Thaumaturge + Occultism/Malum/Hephaestus + MineColonies/Silent Gear).
  - **Draconic Energy Core** & **Draconic Reactor**.
- **Combat:** **Draconic Evolution** (**Wyvern → Draconic → Chaotic** modular gear — strictly gated to Tier 5) balanced alongside **Apotheosis Perfect Mythic + Cataclysm: Spellbooks + Iron's Spells + Calorite/Chaos Silent Gear + maxed Relics**.

---

## 3. Tag-Driven KubeJS Implementation Architecture *(Flexible Across All 12 Playstyles)*

To guarantee that avoiding *any* individual mod never breaks progression—and that any Tech, Wizardry, Dark Magic, Bruiser, or Colony player can substitute whichever advanced mod(s) in their domain they invested in—all KubeJS gates and synergy accelerators use **Tiered Domain Tags** instead of rigid single-mod ingredients:

- **Domain Tags (Tiers 1–4):**
  - `#vyx:tech_t1` … `#vyx:tech_t4` — accepts equivalent tier milestones from **Create**, **Powah!**, **AE2**, **Oritech**, **HNN**, **Tesseract**, **Immersive Aircraft/Machinery**
  - `#vyx:wizardry_t1` … `#vyx:wizardry_t4` — accepts **Ars Nouveau**, **Thaumaturge**, **Iron's Spells**, **Cataclysm: Spellbooks**
  - `#vyx:dark_t1` … `#vyx:dark_t4` — accepts **EvilCraft**, **Malum**, **Occultism**, **Forbidden & Arcanus**
  - `#vyx:bruiser_t1` … `#vyx:bruiser_t4` — accepts **Silent Gear** alloys, **Simply Swords** runic materials, **Apotheosis** rarity materials, and Boss trophies (**Mowzie's**, **Aquamirae**, **Ice & Fire**, **Born in Chaos**, **Legendary Monsters**, **Cataclysm**)
  - `#vyx:colony_t1` … `#vyx:colony_t4` — accepts **MineColonies** milestones (`Ancient Tomes`, `Domum Ornamentum`, `Structurize`) & **Farmer's Delight** feasts
- **Realm Tags (`#vyx:realm_t1` … `#vyx:realm_t5`):** accepts drops from any dimension in that tier (e.g., T2 = Nether / Twilight Climax / Aether; T3 = Undergarden / Eternal Starlight; T4 = Otherside / End / Enderscape; T5 = Stellaris planets / Draconic).
- **Convergence Tags (`#vyx:tier_1_catalyst` … `#vyx:tier_5_catalyst`):** Every playstyle's tier catalyst—plus a pure-realm/boss fallback—is tagged into `#vyx:tier_X_catalyst`, which unlocks that tier's dimension key and endgame shortcuts.
- **Hybrid Synergy Accelerators:** Combine any two domain tags (e.g., `#vyx:tech_t3` + `#vyx:wizardry_t3` for Techno-Arcanist, `#vyx:dark_t3` + `#vyx:tech_t3` for Soulforge Mechanist, `#vyx:colony_t2` + `#vyx:dark_t2` for Sanguine Cult, `#vyx:tech_t3` + `#vyx:bruiser_t3` for Mecha Warlord) to unlock **2× yield, skipped intermediates, or deterministic recipes** without ever deleting base solo paths.

