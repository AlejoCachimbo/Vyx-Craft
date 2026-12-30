#!/usr/bin/env bash
set -euo pipefail

# Vyx-Craft Dedicated Server Installer & Updater (Linux / macOS)
# Downloads exact NeoForge server version + ALL server-side Modrinth & CurseForge mods
# and configs from server-manifest.json with full SHA verification.
#
# Usage:
#   ./setup-server.sh [TARGET_DIR] [MANIFEST_URL]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
DEFAULT_MANIFEST_URL="https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/server/server-manifest.json"

if [[ -n "${1:-}" ]]; then
  TARGET_DIR="$1"
elif [[ -f "$SCRIPT_DIR/server-manifest.json" && ! -f "$REPO_ROOT/pack.toml" ]]; then
  TARGET_DIR="$SCRIPT_DIR"
else
  TARGET_DIR="$PWD/vyx-server"
fi
MANIFEST_URL="${2:-$DEFAULT_MANIFEST_URL}"

# 1. Check Java 21+
if ! command -v java >/dev/null 2>&1; then
  echo "ERROR: Java 21+ is required on PATH." >&2
  exit 1
fi
JAVA_MAJOR="$(java -version 2>&1 | awk -F'[".]' '/version/ {print ($2 == "1" ? $3 : $2); exit}')"
if [[ -z "$JAVA_MAJOR" || "$JAVA_MAJOR" -lt 21 ]]; then
  echo "ERROR: Minecraft 1.21.1 / NeoForge requires Java 21+ (found Java ${JAVA_MAJOR:-unknown})." >&2
  exit 1
fi

mkdir -p "$TARGET_DIR"
TARGET_DIR="$(cd "$TARGET_DIR" && pwd)"

MANIFEST_FILE="$SCRIPT_DIR/server-manifest.json"
TMP_MANIFEST=""
if [[ ! -f "$MANIFEST_FILE" ]]; then
  TMP_MANIFEST="$(mktemp)"
  trap 'rm -f "$TMP_MANIFEST"' EXIT
  echo "==> Fetching server-manifest.json from $MANIFEST_URL..."
  curl -fsSL "$MANIFEST_URL" -o "$TMP_MANIFEST"
  MANIFEST_FILE="$TMP_MANIFEST"
fi

MC_VERSION="$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d["minecraft"])' "$MANIFEST_FILE")"
NEOFORGE_VERSION="$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d["neoforge"])' "$MANIFEST_FILE")"

echo "==> Vyx-Craft Dedicated Server Setup"
echo "    Minecraft : $MC_VERSION"
echo "    NeoForge  : $NEOFORGE_VERSION"
echo "    Target    : $TARGET_DIR"

# 2. Install NeoForge server
NF_MARKER="$TARGET_DIR/.neoforge-version"
if [[ ! -f "$NF_MARKER" || "$(cat "$NF_MARKER")" != "$NEOFORGE_VERSION" || ! -f "$TARGET_DIR/run.sh" ]]; then
  INSTALLER_NAME="neoforge-${NEOFORGE_VERSION}-installer.jar"
  INSTALLER_URL="https://maven.neoforged.net/releases/net/neoforged/neoforge/${NEOFORGE_VERSION}/${INSTALLER_NAME}"
  echo "==> Downloading NeoForge server installer ($NEOFORGE_VERSION)..."
  curl -fL --progress-bar "$INSTALLER_URL" -o "$TARGET_DIR/$INSTALLER_NAME"
  echo "==> Running NeoForge --installServer..."
  (cd "$TARGET_DIR" && java -jar "$INSTALLER_NAME" --installServer)
  rm -f "$TARGET_DIR/$INSTALLER_NAME" "$TARGET_DIR/${INSTALLER_NAME}.log"
  printf '%s\n' "$NEOFORGE_VERSION" > "$NF_MARKER"
else
  echo "==> NeoForge $NEOFORGE_VERSION already installed; skipping server reinstall."
fi

# 3. Copy JVM args & server.properties
if [[ -f "$SCRIPT_DIR/user_jvm_args.txt" && ! -f "$TARGET_DIR/.vyx-jvm-applied" && "$SCRIPT_DIR/user_jvm_args.txt" != "$TARGET_DIR/user_jvm_args.txt" ]]; then
  cp "$SCRIPT_DIR/user_jvm_args.txt" "$TARGET_DIR/user_jvm_args.txt"
  touch "$TARGET_DIR/.vyx-jvm-applied"
fi
if [[ -f "$SCRIPT_DIR/server.properties.template" && ! -f "$TARGET_DIR/server.properties" ]]; then
  cp "$SCRIPT_DIR/server.properties.template" "$TARGET_DIR/server.properties"
fi
if [[ ! -f "$TARGET_DIR/eula.txt" ]]; then
  printf '# Change eula=false to eula=true to agree to Minecraft EULA (https://aka.ms/MinecraftEULA)\neula=false\n' > "$TARGET_DIR/eula.txt"
fi

# 4. Sync all server mods (Modrinth + CurseForge) and overrides via Python 3 stdlib
python3 - "$MANIFEST_FILE" "$TARGET_DIR" "$REPO_ROOT" <<'PY'
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib, json, shutil, sys, urllib.request
from pathlib import Path

manifest = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
target = Path(sys.argv[2])
repo_root = Path(sys.argv[3])
use_local = (repo_root / "pack.toml").exists() and (repo_root / "kubejs").exists()

def fhash(p: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1024 * 1024), b""):
            h.update(c)
    return h.hexdigest()

def sync_mod(m: dict) -> str:
    dst = target / m["path"]
    if dst.exists() and fhash(dst, "sha1") == m["sha1"].lower():
        return "skip"
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    req = urllib.request.Request(m["url"], headers={"User-Agent": "Vyx-Craft-ServerSetup/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r, tmp.open("wb") as out:
        shutil.copyfileobj(r, out)
    if fhash(tmp, "sha1") != m["sha1"].lower():
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"SHA1 mismatch for {m['path']}")
    tmp.replace(dst)
    return "dl"

print(f"==> Syncing {len(manifest['mods'])} server mods...")
dl = sk = 0
expected = {Path(m["path"]).name for m in manifest["mods"]}
with ThreadPoolExecutor(max_workers=6) as ex:
    for res in as_completed([ex.submit(sync_mod, m) for m in manifest["mods"]]):
        if res.result() == "dl": dl += 1
        else: sk += 1
rm = 0
for p in (target / "mods").glob("*.jar"):
    if p.name not in expected:
        p.unlink()
        rm += 1
print(f"    Mods synced: {dl} downloaded, {sk} unchanged, {rm} removed.")

print(f"==> Syncing {len(manifest['overrides'])} server configs & scripts...")
ov_u = ov_s = 0
for ov in manifest["overrides"]:
    dst = target / ov["path"]
    if dst.exists() and fhash(dst, "sha256") == ov["sha256"].lower():
        ov_s += 1
        continue
    dst.parent.mkdir(parents=True, exist_ok=True)
    local_src = repo_root / ov["path"]
    if use_local and local_src.exists():
        shutil.copy2(local_src, dst)
    else:
        tmp = dst.with_name(dst.name + ".part")
        req = urllib.request.Request(ov["url"], headers={"User-Agent": "Vyx-Craft-ServerSetup/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r, tmp.open("wb") as out:
            shutil.copyfileobj(r, out)
        tmp.replace(dst)
    ov_u += 1
# Files older versions shipped and this one no longer has. A leftover quest chapter would clash with the new ones.
gone = 0
for rel in manifest.get("retired", []):
    p = target / rel
    if p.is_file() and not (use_local and target == repo_root):
        p.unlink()
        gone += 1
print(f"    Overrides synced: {ov_u} updated, {ov_s} unchanged, {gone} removed.")
tomb_def = target / "defaultconfigs" / "tombstone-server.toml"
world_sc = target / "world" / "serverconfig"
if tomb_def.exists() and world_sc.exists():
    shutil.copy2(tomb_def, world_sc / "tombstone-server.toml")
PY

echo ""
echo "==> Done! Server ready at: $TARGET_DIR"
echo "    1. Set eula=true in $TARGET_DIR/eula.txt and check user_jvm_args.txt"
echo "    2. Start the server: cd \"$TARGET_DIR\" && ./run.sh"
