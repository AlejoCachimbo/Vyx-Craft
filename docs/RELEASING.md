# Releasing Vyx-Craft

Vyx-Craft uses a single standardized release pipeline (`scripts/release.py`) that builds in-repo companion micro-mods, validates quests/configs/scripts/bosses, exports all client & server artifacts, and publishes GitHub Releases with zero manual SHA copy-pasting or chicken-and-egg URL failures.

## One-Command Standard Release

```bash
# 1. Pre-flight check (no file changes):
python3 scripts/release.py --check-only

# 2. Local dry-run / prepare (builds companion mods, bumps version, verifies, exports dist/, no git commit/push):
python3 scripts/release.py --bump patch --prepare-only --summary "Short release headline"

# 3. Full publish (commit, annotated tag, push main + tag, gh release create + live URL check):
python3 scripts/release.py --bump patch --summary "Short release headline"

# Optional: also pull the latest Vyx-Shaders & Vyx-Craft-Textures GitHub Releases first:
python3 scripts/release.py --bump patch --sync-external --summary "Short release headline"
```

### What `scripts/release.py` Does Automatically
1. **Remote Sync Guard:** Fetches `origin` and refuses to publish if your branch is behind `origin/main` (preventing accidental overwrites of newer tags).
2. **External Companion Packs (`--sync-external`):** Runs [`scripts/sync-external-packs.py`](../scripts/sync-external-packs.py) to pull the latest releases from `AlejoCachimbo/Vyx-Shaders` and `AlejoCachimbo/Vyx-Craft-Textures`, compute exact SHA-512 hashes, and update `shaderpacks/vyx-shaders.pw.toml`, all 12 `resourcepacks/vyx-craft-textures-*.pw.toml`, and shader version references in docs.
3. **Version Sync:** Updates the pack version consistently in `pack.toml`, `README.md`, `config/fancymenu/customization/title_screen_layout.txt`, and `server/user_jvm_args.txt`.
4. **In-Repo Companion Micro-Mods:** Runs [`scripts/sync-companion-mods.py`](../scripts/sync-companion-mods.py) across every `scripts/vyx-*/mod.json` (`vyx-veil-patch-fix`, `vyx-client-bridge`, and any future micro-mod):
   - Runs `build.sh` to produce a deterministic JAR in `scripts/vyx-*/dist/`.
   - Preserves existing published URLs whenever the JAR filename and SHA-512 are unchanged.
   - Creates or updates `mods/<slug>.pw.toml` pointing to `releases/download/v<VERSION>/<filename>` whenever a micro-mod is new or changed, staging the JAR in `dist/` and `dist/release-assets.json` for upload.
5. **Pre-Release Verification Gate:** Runs [`scripts/verify-pack.py`](../scripts/verify-pack.py):
   - Companion micro-mod SHA-512 parity (`scripts/sync-companion-mods.py --check`)
   - Strict questbook parity (`scripts/check-quests.py`)
   - L2Hostility 144-boss parity (`scripts/generate-l2hostility-bosses.py --check`)
   - `node --check` on all KubeJS scripts + KubeJS 7.2 global safety + recipe ID/bag collision audit
   - JSON & TOML syntax checks + LabPBR 1.3 texture pair verification
6. **Export (`scripts/export-pack.sh`):** Runs `packwiz refresh`, builds `dist/Vyx-Craft-<VERSION>.mrpack`, updates `server/server-manifest.json` and `prism/client-manifest.json` (+ `.sha256`), and packages `dist/Vyx-Craft-<VERSION>-server-installer.zip`. All three manifest/pack builders check `dist/` and `scripts/vyx-*/dist/` locally (with strict SHA-512 verification) so exports succeed before the GitHub Release exists.
7. **Post-Export Verification & Publish:** Verifies `pack.toml` / `index.toml` / client & server manifests match, generates `dist/RELEASE_NOTES.md`, commits, creates annotated tag `v<VERSION>`, pushes `main` + tag, publishes the GitHub Release attaching `.mrpack`, `-server-installer.zip`, and every queued companion micro-mod JAR, and verifies HTTP 200 on every uploaded companion mod URL.

## Adding a New In-Repo Companion Micro-Mod

To ship any new lightweight Java companion mod as part of the standard release pipeline:
1. Create `scripts/vyx-<slug>/` with:
   - `build.sh`: compiles deterministically (`jar --no-manifest --date=2024-01-01T00:00:00Z`) to `dist/<filename>`.
   - `mod.json`:
     ```json
     {
       "slug": "vyx-<slug>",
       "name": "Human Readable Name",
       "filename": "vyx-<slug>-1.0.0-1.21.1.jar",
       "side": "client"
     }
     ```
     (`side` is `"client"`, `"server"`, or `"both"`.)
2. Run `python3 scripts/release.py --bump patch ...` — `mods/vyx-<slug>.pw.toml`, `index.toml`, client/server manifests, `.mrpack`, and the GitHub Release asset upload are all handled automatically.
