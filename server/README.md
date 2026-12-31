# Vyx-Craft Dedicated Server Setup

## Requirements
- **Java 21** (automatically detected on Windows even if system `PATH` points to Java 17; on Linux/macOS it checks `JAVA_HOME`, then `PATH`, then `/usr/lib/jvm`)
- **RAM:** `12 GB` default in `user_jvm_args.txt` (`-Xms12G -Xmx12G`; use `8–10 GB` for 2–4 players or `14–16 GB` for 10+)

## Windows (Recommended)
1. Extract the `Vyx-Craft-<version>-server-installer.zip` into your server folder (e.g. `F:\Other\MineCraft\Servers\Vyx-Craft-server`).
2. **Double-click `install-server.bat`**.
   - Auto-detects Java 21+, installs the pinned NeoForge version, patches `run.bat` to use Java 21, downloads all server-side Modrinth & CurseForge mods with SHA-1 verification, and syncs all server configs/quests/KubeJS scripts.
3. Open `eula.txt` and change `eula=false` to `eula=true`.
4. **Double-click `run.bat`** to start the server.

## Linux / macOS
```bash
chmod +x setup-server.sh
./setup-server.sh
# Edit eula.txt -> eula=true, then:
./run.sh
```

## Updating Later (1 Click)
- **Windows:** Stop the server, then double-click **`update-server.bat`**.
- **Linux / macOS:** Stop the server, then run **`./update-server.sh`**.

The setup scripts refuse to run while the server is up (they check `world/session.lock`), so stop the server first.

Both pull the latest `server-manifest.json` from GitHub `main`, download only new/updated mods and configs, and remove retired mods that Vyx-Craft installed. Jars you added yourself stay in `mods/` with a warning printed. They keep your `world/`, `ops.json`, `whitelist.json`, `eula.txt`, `user_jvm_args.txt`, and `server.properties` untouched, except `world/serverconfig/tombstone-server.toml`, which is refreshed from the pack. If an update overwrites a config you changed, the old copy is saved next to it with a `.vyx-bak` ending.

**Worlds made before 0.1.8:** start the updated server once, then restart it. The first start puts the new biome packs in the right order, and the second start uses them. New land will not match the borders of land you already explored, because the terrain generator changed.
