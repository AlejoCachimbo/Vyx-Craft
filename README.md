# Vyx-Craft

**Minecraft `1.21.1` · NeoForge `21.1.269` · 199 Mods · 15 FTB Quests Chapters (Main Campaign + Elden Boss Hunts + 12 Playstyles)**

## Recommended RAM & Java
- **Java:** **Java 21** (required for both client and server)
- **Client (Prism Launcher):** **6–8 GB RAM** (`Min: 6144 MiB`, `Max: 8192 MiB`) — ready-to-paste settings & G1GC flags in [`prism/client-ram.cfg`](prism/client-ram.cfg)
- **Dedicated Server:** **10–12 GB RAM** (`-Xms10G -Xmx12G`, pre-configured in [`server/user_jvm_args.txt`](server/user_jvm_args.txt); `8G` minimum for 2–4 players, `14G–16G` for 10+)

## Quickstart
- **Build client `.mrpack` & server installer zip:** `./scripts/export-pack.sh` (outputs to `dist/`)
- **Install/update dedicated server (auto-downloads exact NeoForge server version):** see [`server/README.md`](server/README.md)
- **Design docs:** [`docs/PROGRESSION.md`](docs/PROGRESSION.md) · [`docs/PLAYSTYLES.md`](docs/PLAYSTYLES.md)
