# Vyx-Craft Progression & Cross-Mod Interconnect Design

**Target:** Minecraft `1.21.1` · NeoForge `21.1.269` · 191 Mods  
**Core Pillars:**
1. **Four Parallel Progression Lanes** — *Tech*, *Wizardry*, *Dark Magic*, and *Bruiser / Colony* — each offering competitive **resource gathering** and **combat** at every tier.
2. **Intra-Lane Feeding** — Similar mods in the same lane feed directly into one another rather than acting as isolated silos.
3. **Zero Obsolescence** — Earlier investments (Create lines, MineColonies, Silent Gear, Ars Nouveau, Occultism, Malum, Thaumaturge) stay permanently valuable through Tier 5.
4. **Parallel ("OR") Dimension Gates** — Every dimension key requires a previous-tier realm/boss drop + a catalyst from **any 1 of the 4 lanes**, so specialists aren't forced off-lane while parties combining lanes advance faster.

---

## 1. Intra-Lane Feeding Webs

### Lane A — Energy & Mechanical Tech
`Create` → `Powah!` & `AE2` → `Oritech` & `Hostile Neural Networks` & `Tesseract` → `Stellaris` → `Draconic Evolution`
- **Create → AE2:** Create `Precision Mechanism` & `Electron Tube` feed into AE2 `ME Controller`, `Inscriber`, and `Wireless Receiver`.
- **Create + Powah → Oritech:** Oritech `Basic Machine Frame` / `Machine Core` combines Create `Brass Casing` / `Sturdy Sheet` with Powah `Energized Steel` / `Dielectric Casing`.
- **AE2 + Powah + Oritech → Tesseract & HNN:** Tesseract requires Powah `Ender Core` + AE2 `Fluix Pearl` + Oritech alloy; HNN `Simulation Chamber` uses an Oritech frame + AE2 processors.
- **Oritech + Create + AE2 → Stellaris:** Stellaris `Rocket Station`, `Launch Pad`, and `Rocket Engine` require Oritech alloys/fuel + Create `Precision Mechanism` + AE2 processors + Tier 4 End/Otherside drops.
- **Stellaris + Powah Nitro + Oritech → Draconic Evolution:** Wyvern Core & Fusion Crafting Core require Stellaris planet metals (`Desh` / `Ostrum` / `Calorite`) + Powah `Nitro Crystal` + Oritech endgame alloys.
- **Sophisticated Storage/Backpacks → AE2:** Early tiered storage hooks directly into AE2 Storage Buses rather than being replaced.

### Lane B — Wizardry / Arcane Magic
`Ars Nouveau` ↔ `Thaumaturge` ↔ `Iron's Spells 'n Spellbooks` ↔ `Cataclysm: Spellbooks`
- **Ars Nouveau ↔ Thaumaturge:** Ars `Source Gem` & `Archwood` feed into Thaumaturge arcane catalysts (`Create: Thaumaturgy` links Create too), while Thaumaturge arcane dust/crystals feed into Ars Tier 2–3 Spellbooks and `Ars Énergistique` (`Source Acceptor`).
- **Ars Nouveau + Thaumaturge → Iron's Spells:** Iron's Spells `Scroll Forge`, `Arcane Anvil`, `Alchemist Cauldron`, and `Upgrade Orbs` incorporate Ars `Source Gem` / `Magebloom Fiber` and Thaumaturge reagents.
- **Iron's Spells + Eternal Starlight + Ice & Fire + Cataclysm → Cataclysm: Spellbooks:** High-tier spellbooks and Eldritch/Cataclysm spells weave in Eternal Starlight crystals, Dragon Scales, and Cataclysm boss drops.

### Lane C — Dark / Occult Magic
`EvilCraft` → `Malum` → `Occultism` → `Forbidden & Arcanus`
- **EvilCraft → Malum:** EvilCraft `Dark Gem` & blood-infused items feed into Malum `Spirit Altar` and `Soul-Stained Steel`.
- **Malum → Occultism:** Malum spirits & `Runewood` feed into Occultism higher-tier chalks, `Dimensional Matrix`, and `Dimensional Mineshaft`.
- **EvilCraft + Malum + Occultism → Forbidden & Arcanus:** The `Hephaestus Forge` and `Eternal Stella` (unbreakable gear) combine EvilCraft `Dark Power Gem`, Malum `Hallowed Gold` / `Malignant Pewter`, and Occultism `Iesnium`.

### Lane D — Bruiser / Martial / Colony
`MineColonies` + `Farmer's Delight` ↔ `Silent Gear` ↔ `Simply Swords` ↔ `Apotheosis` ↔ Boss Mods (`Mowzie's`, `Aquamirae`, `Ice & Fire`, `Born in Chaos`, `Legendary Monsters`, `Cataclysm`, `Relics`)
- **MineColonies + Farmer's Delight:** Autonomous colonies supply raw materials, enchanted books, and high-saturation combat feasts for raids.
- **Silent Gear + Boss Metals → Simply Swords & Immersive Armors:** Alloyed dimension metals (Twilight Fiery, Aether Gravitite, Undergarden Forgotten/Utherium, Starlight, Dragonsteel, Calorite) upgrade Silent Gear tools/weapons and craft Simply Swords runic/unique upgrades.
- **Boss Trophies → Apotheosis & Dimension Keys:** Boss drops craft Apotheosis `Sigil of Socketing` / `Gem Dust` / `Mythic Reforging` catalysts and act as the Bruiser lane's dimension entry keys.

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
