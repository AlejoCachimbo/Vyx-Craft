# Vyx-Craft

**Minecraft `1.21.1` · NeoForge `21.1.269` · 217 Mods · 15 FTB Quests Chapters · 12 Playstyles · 8 Branching Realms · 26+ Scaled Bosses**

## Recommended RAM, Java & Shaders
- **Java:** **Java 21** (required for both client and server)
- **Client (Prism Launcher):** **6–8 GB RAM** (`Min: 6144 MiB`, `Max: 8192 MiB`) — ready-to-paste settings & G1GC flags in [`prism/client-ram.cfg`](prism/client-ram.cfg)
- **Shaders Baseline:** Pre-tuned **Complementary Shaders – Unbound `r5.10.1`** ([`shaderpacks/ComplementaryUnbound_r5.10.1.zip.txt`](shaderpacks/ComplementaryUnbound_r5.10.1.zip.txt)) for maximum visual quality at minimal GPU cost (press **`K`** in-game to toggle)
- **Dedicated Server:** **10–12 GB RAM** (`-Xms10G -Xmx12G`, pre-configured in [`server/user_jvm_args.txt`](server/user_jvm_args.txt); `8G` minimum for 2–4 players, `14G–16G` for 10+)

## Quickstart
- **Master Playbook & Player Guide:** [`docs/VYX_CRAFT_PLAYBOOK.md`](docs/VYX_CRAFT_PLAYBOOK.md)
- **Build client `.mrpack` & server installer zip:** `./scripts/export-pack.sh` (outputs to `dist/`)
- **Install/update dedicated server (auto-downloads exact NeoForge server version):** see [`server/README.md`](server/README.md)
- **Deep-Dive Design Docs:** [`docs/PROGRESSION.md`](docs/PROGRESSION.md) · [`docs/PLAYSTYLES.md`](docs/PLAYSTYLES.md)
