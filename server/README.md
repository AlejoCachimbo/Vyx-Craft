# Vyx-Craft Dedicated Server Setup

## Requirements
- **Java 21** (automatically detected on Windows even if system `PATH` points to Java 17)
- **RAM:** `6–10 GB` default in `user_jvm_args.txt` (bump to `10–12 GB` for 5–10 players or `14–16 GB` for 10+)

## Windows (Recommended)
1. Extract `Vyx-Craft-0.1.2-server-installer.zip` into your server folder (e.g. `F:\Other\MineCraft\Servers\Vyx-Craft-0.1.0-server`).
2. **Double-click `install-server.bat`**.
   - Auto-detects Java 21+, installs NeoForge `21.1.269`, patches `run.bat` to use Java 21, downloads all **233** server-side Modrinth & CurseForge mods with SHA-1 verification, and syncs all server configs/quests/KubeJS scripts.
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

Both pull the latest `server-manifest.json` from GitHub `main`, download only new/updated mods and configs, remove retired mods, and keep your `world/`, `ops.json`, `whitelist.json`, `eula.txt`, `user_jvm_args.txt`, and `server.properties` untouched.
