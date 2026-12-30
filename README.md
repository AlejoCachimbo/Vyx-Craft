# Vyx-Craft

**Minecraft `1.21.1` · NeoForge `21.1.269` · 412 Mods · One shared questbook · 2,718 quests · 111 tabs · 15 groups · 5 main paths · 30 specialized paths · 24 subspecializations · 147 Scaled Bosses · 15 Ascendants**

## Recommended RAM, Java & Shaders
- **Java:** **Java 21** (required for both client and server)
- **Client (Prism Launcher):** **6–10 GB RAM** (`Min: 6144 MiB`, `Max: 10240 MiB`) with Java 21 **tuned low-pause G1GC** — ready-to-paste settings in [`prism/client-ram.cfg`](prism/client-ram.cfg)
- **Shaders, Distant Horizons & PBR Textures:** Ships with **Eclipse Shader `Unstable`** (default, Balanced + Shader Grass + Seasons + LabPBR/POM) + **Moderate Distant Horizons (`128` chunks, CPU-safe 2-thread / low-priority `PRE_EXISTING_ONLY`)** + **Pixlli V58 [3D Foliage] (128x LabPBR)** + **four Vyx-Craft Pixlli packs (Essentials Blocks, Essentials Tools & Items, Add-ons Blocks, Add-ons Tools & Items; switch each on or off in *Options → Resource Packs*)** + 4 alternate shaders (**Complementary Unbound `r5.10.1`**, **Photon `v1.4`**, **Solas `V3.10`**, **Rethinking Voxels `r0.1-beta9`** — press **`Ctrl+O`** to toggle or **`Shift+O`** to switch shaders)
- **Dedicated Server:** **12 GB RAM** (`-Xms12G -Xmx12G`, pre-configured in [`server/user_jvm_args.txt`](server/user_jvm_args.txt); `8G–10G` for 2–4 players, `14G–16G` for 10+)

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

Start at **Welcome to Vyx-Craft** on the Campaign Map. To win, conquer **all 36 boss contracts** on the Hunt Board (**Master Hunter**) **and** complete the campaign to defeat **The Chaos Guardian** and recover a Chaos Shard. Return to **Champions of Vyx-Craft** below the starting quest for your victory reward. The 5 main paths, 30 specialized paths, 24 subspecializations and all mod pages are optional. See [Paths](docs/PATHS.md).

Open [the shared map guide](docs/VYX_CRAFT_PLAYBOOK.md#7-one-questbook-five-paths) for path locations, milestone rewards and optional joint projects. The [materials guide](docs/VYX_CRAFT_PLAYBOOK.md#shared-materials-and-recipe-changes) covers interchangeable ingredients and changed crafting patterns.

For an existing installation, back up the world and replace the old `config/ftbquests/quests` directory with this version while Minecraft is stopped. Keep the world's FTB team data. When upgrading from the 200-quest map, 197 quest IDs carry forward. The Yeti, Eye of the Storm and Ender Guardian have new objectives. Update the matching KubeJS scripts on the server and clients together.

### Pack maintenance

- Edit `scripts/paths/` (registry and path pages), `scripts/trees/` (mod pages), `scripts/hunt_notes.py` or `scripts/generate-quests.py`, then run `python3 scripts/generate-quests.py`. This also generates the eight shared KubeJS crafting projects.
- Run `python3 scripts/check-quests.py` to check generated files, IDs, dependencies, rewards, spacing and alternate campaign routes.
- Run `python3 scripts/audit-recipes.py /path/to/jars` with Python 3.11+ and Node. Put the server-side mod jars, Minecraft 1.21.1 extra jar and NeoForge universal jar together in that directory. The check models pack changes before comparing crafting grids, furnace recipes, smithing and duplicate stonecutter results. It treats special ingredient predicates as equal only when serialized identically. Runtime tag changes, mod-specific machines and recipes generated during play still need a game test.
