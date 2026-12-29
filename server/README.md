# Vyx-Craft Dedicated Server Setup

The setup scripts automatically read the exact `minecraft` and `neoforge` versions from `pack.toml`, download the matching official **NeoForge server installer** from `maven.neoforged.net`, install the server runtime, and sync all server-side mods (`side = both/server`), configs, and scripts while skipping client-only mods (`Sodium`, `Iris`, `Colorwheel`, `Neat`, etc.).

## Requirements
- **Java 21+** (`java -version`)
- **10–12 GB RAM** recommended for 4–10 players (`server/user_jvm_args.txt` defaults to `-Xms10G -Xmx12G`; 8 GB minimum for 2–4 players)

## Linux / macOS
```bash
# From a local clone (requires packwiz on PATH):
./server/setup-server.sh /path/to/vyx-server

# Or directly from GitHub (no packwiz needed on the server host):
./server/setup-server.sh /path/to/vyx-server https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/pack.toml
```

## Windows (PowerShell)
```powershell
# From a local clone:
.\server\setup-server.ps1 -TargetDir "C:\vyx-server"

# Or directly from GitHub:
.\server\setup-server.ps1 -TargetDir "C:\vyx-server" -PackUrl "https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/pack.toml"
```

## Updating an Existing Server
Re-run the same command against your existing server directory:
- If the NeoForge version in `pack.toml` hasn't changed, the NeoForge reinstall is skipped.
- If `pack.toml` bumped NeoForge, the new NeoForge server version is installed automatically.
- `packwiz-installer-bootstrap.jar -g -s server` adds/updates/removes mods and syncs `config/` and `kubejs/` without touching your `world/` folder.

## Pre-Generating Chunks (Recommended)
Because Vyx-Craft includes Terralith and 8 dimensions, pre-generate spawn chunks with **Chunky** before players join:
```text
/chunky radius 2500
/chunky start
```
