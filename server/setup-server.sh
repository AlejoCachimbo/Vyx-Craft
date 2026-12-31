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

# 1. Find a Java 21+ binary: JAVA_HOME, then PATH, then common install dirs (PATH often points at an old Java).
java_major_of() {
  "$1" -version 2>&1 | awk -F'[".]' '/version/ {print ($2 == "1" ? $3 : $2); exit}'
}
JAVA_BIN=""
JAVA_CANDIDATES=()
[[ -n "${JAVA_HOME:-}" && -x "${JAVA_HOME}/bin/java" ]] && JAVA_CANDIDATES+=("${JAVA_HOME}/bin/java")
command -v java >/dev/null 2>&1 && JAVA_CANDIDATES+=("$(command -v java)")
for d in /usr/lib/jvm/*/bin/java "$HOME"/.sdkman/candidates/java/*/bin/java /opt/java*/bin/java; do
  [[ -x "$d" ]] && JAVA_CANDIDATES+=("$d")
done
for cand in "${JAVA_CANDIDATES[@]:-}"; do
  [[ -n "$cand" && -x "$cand" ]] || continue
  major="$(java_major_of "$cand")"
  if [[ "$major" =~ ^[0-9]+$ ]] && [[ "$major" -ge 21 ]]; then
    JAVA_BIN="$cand"
    break
  fi
done
if [[ -z "$JAVA_BIN" ]]; then
  echo "ERROR: Minecraft 1.21.1 / NeoForge requires Java 21+. None found in JAVA_HOME, PATH, or /usr/lib/jvm." >&2
  echo "Install a JDK 21 (e.g. Temurin) or point JAVA_HOME at one, then re-run." >&2
  exit 1
fi
echo "==> Using Java: $JAVA_BIN"

mkdir -p "$TARGET_DIR"
TARGET_DIR="$(cd "$TARGET_DIR" && pwd)"

# Refuse to rewrite mods while the server is running: the live world would keep old classes
# loaded and the next restart could crash on a half-swapped mod set. session.lock is POSIX-locked
# by the running server, so a non-blocking lock probe tells us without touching player processes.
SESSION_LOCK="$TARGET_DIR/world/session.lock"
if [[ -f "$SESSION_LOCK" ]]; then
  lock_rc=0
  python3 - "$SESSION_LOCK" <<'PY' || lock_rc=$?
import fcntl, os, sys
try:
    fd = os.open(sys.argv[1], os.O_RDWR)
except OSError:
    sys.exit(0)
try:
    fcntl.lockf(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError:
    sys.exit(3)
PY
  if [[ "$lock_rc" -eq 3 ]]; then
    echo "ERROR: The server looks like it is running (world/session.lock is locked) in: $TARGET_DIR" >&2
    echo "Stop the server first, then re-run this installer." >&2
    exit 1
  fi
fi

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
  # Download beside the target name and move into place, so an interrupted download can never
  # be mistaken for the real installer on the next run.
  curl -fL --progress-bar --retry 3 --retry-delay 2 "$INSTALLER_URL" -o "$TARGET_DIR/$INSTALLER_NAME.part"
  [[ -s "$TARGET_DIR/$INSTALLER_NAME.part" ]] || { echo "ERROR: NeoForge installer download is empty." >&2; rm -f "$TARGET_DIR/$INSTALLER_NAME.part"; exit 1; }
  mv -f "$TARGET_DIR/$INSTALLER_NAME.part" "$TARGET_DIR/$INSTALLER_NAME"
  echo "==> Running NeoForge --installServer..."
  (cd "$TARGET_DIR" && "$JAVA_BIN" -jar "$INSTALLER_NAME" --installServer)
  rm -f "$TARGET_DIR/$INSTALLER_NAME" "$TARGET_DIR/${INSTALLER_NAME}.log"
  printf '%s\n' "$NEOFORGE_VERSION" > "$NF_MARKER"
else
  echo "==> NeoForge $NEOFORGE_VERSION already installed; skipping server reinstall."
fi

# Bind run.sh to the Java 21 found above. NeoForge generates a bare `java` launch line, which
# fails on machines whose PATH java is older. Rewriting that one line on every run keeps the
# binding correct when the NeoForge installer regenerates run.sh, and is a no-op when unchanged.
RUN_SH="$TARGET_DIR/run.sh"
if [[ -f "$RUN_SH" ]]; then
  VYX_JAVA_BIN="$JAVA_BIN" python3 - "$RUN_SH" <<'PY'
import os, re, sys
from pathlib import Path

run_sh = Path(sys.argv[1])
java_bin = os.environ["VYX_JAVA_BIN"]
escaped = java_bin.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("`", "\\`")
replacement = '"' + escaped + '"'
lines = run_sh.read_text(encoding="utf-8").splitlines(keepends=True)
bound = False
for i, line in enumerate(lines):
    m = re.match(r"^(?:java|\"[^\"]+\"|'[^']+')(?=\s+@user_jvm_args\.txt(?:\s|$))", line)
    if m:
        lines[i] = replacement + line[m.end():]
        bound = True
        break
if bound:
    tmp = run_sh.with_name(run_sh.name + ".vyx-tmp")
    tmp.write_text("".join(lines), encoding="utf-8")
    os.chmod(tmp, run_sh.stat().st_mode & 0o7777)
    tmp.replace(run_sh)
else:
    print(f"    WARNING: no java launch line found in {run_sh}; run.sh left unchanged.", file=sys.stderr)
PY
  echo "==> Bound run.sh to Java: $JAVA_BIN"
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
import hashlib, json, posixpath, shutil, sys, time, urllib.request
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

def fetch_verified(url: str, dst: Path, algo: str, want: str, timeout: int) -> None:
    # Downloads to a .part file, verifies the hash, then moves into place. Retries transient
    # failures (503, rate limits, dropped connections); raises on the last failure.
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    last_err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Vyx-Craft-ServerSetup/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r, tmp.open("wb") as out:
                shutil.copyfileobj(r, out)
            if fhash(tmp, algo) != want.lower():
                raise RuntimeError(f"checksum mismatch for {dst} ({algo})")
            tmp.replace(dst)
            return
        except Exception as e:
            last_err = e
            tmp.unlink(missing_ok=True)
            if attempt < 2:
                time.sleep(1 + attempt * 2)
    raise RuntimeError(str(last_err))

def safe_rel(rel) -> bool:
    # Manifest paths must stay inside the target folder: refuse absolute paths and any
    # path that resolves outside it (for example a pack path of ../../options.txt).
    if not rel or not str(rel).strip():
        return False
    r = str(rel).replace("\\", "/")
    if r.startswith("/") or (len(r) >= 2 and r[1] == ":"):
        return False
    norm = posixpath.normpath(r)
    return norm not in (".", "..") and not norm.startswith("../") and not posixpath.isabs(norm)

# Jars and override hashes this installer wrote last time, kept in the server folder.
# Only jars recorded here are deleted when they leave the manifest; anything else in
# mods/ belongs to the owner and is left in place with a warning.
state_file = target / ".vyx-server-state.json"
prev_mods = set()
prev_hashes = {}
state_ok = False
if state_file.is_file():
    try:
        saved = json.loads(state_file.read_text(encoding="utf-8"))
        prev_mods = {str(x) for x in saved.get("mods", [])}
        prev_hashes = {str(k): str(v).lower() for k, v in saved.get("overrideHashes", {}).items()}
        state_ok = True
    except Exception as e:
        prev_mods = set()
        prev_hashes = {}
        print(f"    WARNING: could not read {state_file.name} ({e}); treating unknown jars as yours.")
if not state_ok:
    # First run with this state file: the manifest retired list names the jars older
    # installs shipped, so those still count as ours.
    for rel in manifest.get("retired", []):
        r = str(rel).replace("\\", "/")
        if r.startswith("mods/") and r.lower().endswith(".jar"):
            prev_mods.add(Path(r).name)
new_hashes = {}

def backup_if_changed(dst: Path, rel_key: str) -> None:
    # Before an update overwrites a file, save the old copy next to it as .vyx-bak when
    # the owner changed it since we wrote it (or when we have no record of writing it).
    # One backup per file: a later backup replaces the earlier one.
    if not dst.is_file():
        return
    prev_hash = prev_hashes.get(rel_key)
    if prev_hash is not None and fhash(dst, "sha256") == prev_hash:
        return
    bak = dst.with_name(dst.name + ".vyx-bak")
    shutil.copy2(dst, bak)
    print(f"    Backed up your changed file to {rel_key}.vyx-bak")

def sync_mod(m: dict) -> str:
    dst = target / m["path"]
    if dst.exists() and fhash(dst, "sha1") == m["sha1"].lower():
        return "skip"
    fetch_verified(m["url"], dst, "sha1", m["sha1"], 120)
    return "dl"

mods_to_sync = []
for m in manifest["mods"]:
    if not safe_rel(m["path"]):
        print(f"    WARNING: skipping mod with unsafe path in manifest: {m['path']}")
        continue
    mods_to_sync.append(m)
print(f"==> Syncing {len(mods_to_sync)} server mods...")
dl = sk = 0
expected = {Path(m["path"]).name for m in mods_to_sync}
with ThreadPoolExecutor(max_workers=6) as ex:
    for res in as_completed([ex.submit(sync_mod, m) for m in mods_to_sync]):
        if res.result() == "dl": dl += 1
        else: sk += 1
rm = kept = 0
for p in (target / "mods").glob("*.jar"):
    if p.name in expected:
        continue
    if p.name in prev_mods:
        print(f"    Removing retired jar installed by Vyx-Craft: {p.name}")
        p.unlink()
        rm += 1
    else:
        kept += 1
        print(f"    WARNING: keeping {p.name} in mods/ - Vyx-Craft did not install it. Delete it yourself if you do not want it.")
print(f"    Mods synced: {dl} downloaded, {sk} unchanged, {rm} removed, {kept} unknown kept.")

print(f"==> Syncing {len(manifest['overrides'])} server configs & scripts...")
ov_u = ov_s = 0
for ov in manifest["overrides"]:
    if not safe_rel(ov["path"]):
        print(f"    WARNING: skipping override with unsafe path in manifest: {ov['path']}")
        continue
    dst = target / ov["path"]
    if dst.exists() and fhash(dst, "sha256") == ov["sha256"].lower():
        new_hashes[ov["path"]] = ov["sha256"].lower()
        ov_s += 1
        continue
    dst.parent.mkdir(parents=True, exist_ok=True)
    local_src = repo_root / ov["path"]
    if use_local and local_src.exists():
        if local_src.resolve() == dst.resolve():
            new_hashes[ov["path"]] = fhash(dst, "sha256")
            ov_s += 1
            continue
        backup_if_changed(dst, ov["path"])
        shutil.copy2(local_src, dst)
    else:
        backup_if_changed(dst, ov["path"])
        # Overrides were previously installed unverified: a truncated config landed silently.
        fetch_verified(ov["url"], dst, "sha256", ov["sha256"], 60)
    new_hashes[ov["path"]] = fhash(dst, "sha256")
    ov_u += 1
# Files older versions shipped and this one no longer has. A leftover quest chapter would clash with the new ones.
gone = 0
for rel in manifest.get("retired", []):
    if not safe_rel(rel):
        print(f"    WARNING: skipping retired path with unsafe path in manifest: {rel}")
        continue
    p = target / rel
    if p.is_file() and not (use_local and target == repo_root):
        p.unlink()
        gone += 1
print(f"    Overrides synced: {ov_u} updated, {ov_s} unchanged, {gone} removed.")
# Vyx-Craft resource pack zips are client-only: drop copies an older install left here. Only files
# with our own name are touched; anything else in these folders belongs to the owner.
if not (use_local and target == repo_root):
    for rel in ("resourcepacks", "config/paxi/resourcepacks"):
        for p in sorted((target / rel).glob("Vyx-Craft-*.zip")):
            if p.is_file():
                p.unlink()
                print(f"    Removed client-only pack left by an older install: {rel}/{p.name}")
tomb_def = target / "defaultconfigs" / "tombstone-server.toml"
world_sc = target / "world" / "serverconfig"
tomb_key = "world/serverconfig/tombstone-server.toml"
if tomb_def.exists() and world_sc.exists():
    tomb_dst = world_sc / "tombstone-server.toml"
    if not (tomb_dst.exists() and fhash(tomb_dst, "sha256") == fhash(tomb_def, "sha256")):
        backup_if_changed(tomb_dst, tomb_key)
        shutil.copy2(tomb_def, tomb_dst)
    new_hashes[tomb_key] = fhash(tomb_def, "sha256")
state_tmp = state_file.with_name(state_file.name + ".tmp")
state_tmp.write_text(json.dumps({"mods": sorted(expected), "overrideHashes": new_hashes}, indent=2) + "\n", encoding="utf-8")
state_tmp.replace(state_file)
PY

echo ""
echo "==> Done! Server ready at: $TARGET_DIR"
echo "    1. Set eula=true in $TARGET_DIR/eula.txt and check user_jvm_args.txt"
echo "    2. Start the server: cd \"$TARGET_DIR\" && ./run.sh"
