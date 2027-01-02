# Vyx-Craft

**Minecraft `1.21.1` · NeoForge `21.1.269` · 429 Mods · One shared questbook · 5 Main Paths · 30 Specializations · 50 Triple-Combined Apex Specializations (6 folders) · 147 Scaled Bosses · 15 Ascendants**

## World generation in 0.1.9

Tectonic shapes the continents, mountains and oceans around Terralith's biomes. Regions Unexplored adds new landscapes, while Geophilic and Terraphilic bring more detail to familiar forests and plains. Look underground for YUNG's Cave Biomes and offshore for Hybrid Aquatic's reefs and trenches.

Biomes are about twice as wide as in 0.1.8. Across two 10,240-block squares of a test world, half of the land lay in east–west stretches of a single biome at least 320 blocks wide, up from 160. One tenth lay in stretches of 830 blocks or more, and the longest was about 2,300. Oceans can span several biomes, and rare destinations such as swamps and deserts can be thousands of blocks away.

Three files set the sizes: [`config/tectonic.json`](config/tectonic.json) for continents and climate (higher scale means smaller biomes), [`config/terrablender.toml`](config/terrablender.toml) for how often each biome mod takes over (each step doubles the area's width), and [`overworld.json`](kubejs/data/lithostitched/lithostitched/fast_noise_config/region/overworld.json) for the Regions Unexplored and Thaumaturge areas (lower frequency means larger).

Update clients and servers together. Back up an existing world before upgrading. Explored chunks keep their terrain, so newly generated land can have visible seams at the boundary. Start a fresh world for continuous terrain from spawn.

## Recommended RAM, Java & Shaders
- **Java:** **Java 21** (required for both client and server)
- **Client (Prism Launcher):** **6–10 GB RAM** (`Min: 6144 MiB`, `Max: 10240 MiB`) with Java 21 **tuned low-pause G1GC** — ready-to-paste settings in [`prism/client-ram.cfg`](prism/client-ram.cfg)
- **Shaders, Distant Horizons & PBR Textures:** Ships with our own **[Vyx Shaders](https://github.com/AlejoCachimbo/Vyx-Shaders) `0.3.5`** (default, profile High: grass, seasons, colored lamplight, a sky for every modded world, AgX filmic color grading, sweeping volumetric clouds, smooth volumetric light shafts, deep bilinear LabPBR POM grooves & cavity AO, moody steel-blue rainstorms with clear raindrops & wet-ground puddles/ripples, and snowfall/blizzards that melt into puddles before evaporating) + **Moderate Distant Horizons (`128` chunks, CPU-safe 2-thread / low-priority `PRE_EXISTING_ONLY`)** + **our own Vyx-Craft textures for every block and item of the game and all mods (64x LabPBR; six packs drawn on a 16 x 16 grid are on by default, and the same six redrawn on a 32 x 32 grid can be swapped in under *Options → Resource Packs*; [how they are made](https://github.com/AlejoCachimbo/Vyx-Craft-Textures))** + 4 alternate shaders (**Complementary Unbound `r5.10.1`**, **Photon `v1.4`**, **Solas `V3.10`**, **Rethinking Voxels `r0.1-beta9`** — press **`Ctrl+O`** to toggle or **`Shift+O`** to switch shaders)
- **Dedicated Server:** **12 GB RAM** (`-Xms12G -Xmx12G`, pre-configured in [`server/user_jvm_args.txt`](server/user_jvm_args.txt); `8G–10G` for 2–4 players, `14G–16G` for 10+)

## Install
Download `Vyx-Craft-0.1.30.mrpack` from the [GitHub Releases page](https://github.com/AlejoCachimbo/Vyx-Craft/releases). In Prism Launcher, choose **Add Instance**, then **Import**, and select the file. Use Java 21 and set client memory to 6144-10240 MiB (see Recommended RAM above).

Set a pre-launch command so Prism updates the instance before each launch. In Prism, open **Edit Instance**, go to **Settings**, then **Custom Commands**, enable **Custom commands**, and set **Pre-launch command** to one of these:
- Windows: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$INST_MC_DIR/vyx-auto-update.ps1"`
- Linux/macOS: `bash "$INST_MC_DIR/vyx-auto-update.sh"`

## Quickstart
- **Master Playbook & Player Guide:** [`docs/VYX_CRAFT_PLAYBOOK.md`](docs/VYX_CRAFT_PLAYBOOK.md)
- **Build client `.mrpack`, server installer zip & auto-update manifests:** `./scripts/export-pack.sh` (outputs to `dist/`, `server/`, and `prism/`)
- **Prism Launcher Auto-Update from GitHub (Windows):** In Prism → **Edit Instance → Settings → Custom Commands**, enable **Custom commands** and set **Pre-launch command** to:
  ```
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$INST_MC_DIR/vyx-auto-update.ps1"
  ```
  *(Linux/macOS: `bash "$INST_MC_DIR/vyx-auto-update.sh"` — checks GitHub in <0.5s on launch, downloads only changed mods/configs including CurseForge & GitHub Release packs, never touches saves or options.)*
- **Fast local WSL Prism sync:** `./scripts/sync-prism.sh`
- **Install/update dedicated server (auto-downloads exact NeoForge server version):** see [`server/README.md`](server/README.md)
- **Deep-Dive Design Docs:** [`docs/PROGRESSION.md`](docs/PROGRESSION.md) · [`docs/PLAYSTYLES.md`](docs/PLAYSTYLES.md)

- **Default keybinds (one cheat sheet, Shift/Ctrl/Alt families):** [`docs/KEYBINDS.md`](docs/KEYBINDS.md)

## Questbook and recipes

Start at **Welcome to Vyx-Craft** on the Campaign Map. To win, complete the [15 Main Story Boss contracts across Tiers 1–5](docs/PROGRESSION.md#main-story-bosses), then defeat **The Chaos Guardian** and recover a Chaos Shard. Claim **Champions of Vyx-Craft** below Welcome.

The Hunt Board has **42 contracts** (**15 Main Story Bosses** + **27 Optional Bosses**). The 27 Optional Bosses, including The Ender Keeper and Lady Luna, unlock specific endgame items and appear as trials inside the **110 Apex Specialization** trees. Complete all 42 for **Master Hunter**, the optional 100% Hunt Board badge.

The **5 Main Paths** (**Engineer**, **Archmage**, **Occultist**, **Warrior**, and **The Primordial**) each feature a capability-based trunk, **6 multi-route Staged-Diamond Specializations** (**30 total**, each ending in a highlighted **Tier-3 Gateway Milestone**), and **6 Pure Path Masters** directly on their Right Wing. Travel is built into all 5 paths; **MineColonies** is an optional baseline line on the Campaign Map, and **Farmer's Delight + Campfire Feasts** are baseline utilities.

**110 Triple-Combined Apex Specializations** span **30 Pure Path Masters** (6 inline on each Main Path page) and **80 Cross-Path Hybrids** organized into **8 unified Cross-Path Atlases** (10 Apexes each, headlined by **Blood Dragon** and **Dragon Sorcerer**) across a streamlined **10-folder, 66-tab** questbook. Every Specialization feeds exact **11 Apexes** (3 Pure + 8 Cross-Path, zero duplicate triples), and each Apex requires all 3 parent Tier-3 Gateways (unlockable together in 3-player **FTB Teams** co-op!).

Equip your **2-Slot Active Buffs** right in game: **Slot 1** holds a Main Path Emblem (upgradable to a **Paragon Emblem** by finishing **any 2 of the 6** Pure Masters of that path), and **Slot 2** holds a Specialization Emblem or **Apex Crest** (craftable via classic 6-item or 3-Emblem Catalyst shortcut). Matching parents trigger **Path Harmony** (`+10%` Resonance for 1–2 matching parents, `+20%` & `-1s` cooldown for 3/3 Pure Mastery). Run **`/vyx buffs`** to inspect active slots or **Shift+Right-Click** to clear one. Explore [Paths](docs/PATHS.md) for combinations, **Crossroads** for shared projects, and the mod pages for detailed guides.

Open [the shared map guide](docs/VYX_CRAFT_PLAYBOOK.md#7-one-questbook-five-paths) for path locations, milestone rewards and optional joint projects. The [materials guide](docs/VYX_CRAFT_PLAYBOOK.md#shared-materials-and-recipe-changes) covers interchangeable ingredients and changed crafting patterns.

For an existing installation, back up the world and replace the old `config/ftbquests/quests` directory with this version while Minecraft is stopped. Keep the world's FTB team data. When upgrading from 0.1.7, all quest IDs carry forward. The Yeti, Eye of the Storm and Ender Guardian have new objectives. Update the matching KubeJS scripts on the server and clients together.

### Pack maintenance & releasing

- Edit `scripts/paths/` (registry and path pages), `scripts/trees/` (mod pages), `scripts/hunt_notes.py` or `scripts/generate-quests.py`, then run `python3 scripts/generate-quests.py`. This also generates `vyx_crest_recipes.js` and `vyx_joint_projects.js`.
- Run `python3 scripts/verify-pack.py` to run the full pre-release validation suite (companion micro-mods, quests, L2Hostility bosses, KubeJS syntax/globals/recipes, JSON/TOML, LabPBR textures).
- Run `python3 scripts/release.py --bump patch --summary "..."` (or `--prepare-only` for a local dry run, and `--sync-external` to also pull the latest Vyx Shaders & Textures releases) to build companion micro-mods, verify, export `.mrpack` + server installer + manifests, tag, and publish to GitHub Releases. See [`docs/RELEASING.md`](docs/RELEASING.md).
- Run `python3 scripts/audit-recipes.py /path/to/jars` with Python 3.11+ and Node. Put the server-side mod jars, Minecraft 1.21.1 extra jar and NeoForge universal jar together in that directory. The check models pack changes before comparing crafting grids, furnace recipes, smithing and duplicate stonecutter results. It treats special ingredient predicates as equal only when serialized identically. Runtime tag changes, mod-specific machines and recipes generated during play still need a game test.
