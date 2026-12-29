#!/usr/bin/env bash
# Vyx-Craft Automatic Pre-Launch Updater for Prism Launcher (Linux / macOS)
# Prism Pre-launch command: bash "$INST_MC_DIR/vyx-auto-update.sh"
set -euo pipefail

TARGET_DIR="${1:-${INST_MC_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}}"
BASE_URL="https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/prism"
LOCAL_SHA_FILE="$TARGET_DIR/.vyx-client-manifest.sha256"

REMOTE_SHA="$(curl -fsSL --max-time 6 "$BASE_URL/client-manifest.sha256" 2>/dev/null | tr -d '[:space:]' || true)"
if [[ -z "$REMOTE_SHA" ]]; then
  echo "[Vyx-Craft] Offline or GitHub unreachable — launching with existing files."
  exit 0
fi

if [[ -f "$LOCAL_SHA_FILE" && "$(tr -d '[:space:]' < "$LOCAL_SHA_FILE")" == "$REMOTE_SHA" ]]; then
  echo "[Vyx-Craft] Up to date (${REMOTE_SHA:0:8}) — launching!"
  exit 0
fi

echo "[Vyx-Craft] Update detected (${REMOTE_SHA:0:8}) — syncing changes..."
python3 - "$TARGET_DIR" "$BASE_URL/client-manifest.json" "$REMOTE_SHA" <<'PY'
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib, json, shutil, sys, urllib.request
from pathlib import Path

target = Path(sys.argv[1])
manifest_url = sys.argv[2]
remote_sha = sys.argv[3]
state_file = target / ".vyx-sync-manifest.json"

req = urllib.request.Request(manifest_url, headers={"User-Agent": "Vyx-Craft-AutoUpdate/1.0"})
manifest = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))

prev = set()
if state_file.exists():
    try:
        prev = set(json.loads(state_file.read_text(encoding="utf-8")).get("files", []))
    except Exception:
        pass

def fhash(p: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1024 * 1024), b""):
            h.update(c)
    return h.hexdigest()

current = set()
def sync_item(item: dict) -> str:
    dst = target / item["path"]
    if dst.exists() and fhash(dst, "sha1") == item["sha1"].lower():
        return "skip"
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    r = urllib.request.Request(item["url"], headers={"User-Agent": "Vyx-Craft-AutoUpdate/1.0"})
    with urllib.request.urlopen(r, timeout=180) as resp, tmp.open("wb") as out:
        shutil.copyfileobj(resp, out)
    if fhash(tmp, "sha1") != item["sha1"].lower():
        tmp.unlink(missing_ok=True)
        return "err"
    tmp.replace(dst)
    return "dl"

for it in manifest["files"]:
    current.add(it["path"])
dl = sk = 0
with ThreadPoolExecutor(max_workers=6) as ex:
    for res in as_completed([ex.submit(sync_item, it) for it in manifest["files"]]):
        if res.result() == "dl": dl += 1
        elif res.result() == "skip": sk += 1

ov_u = ov_s = 0
for ov in manifest["overrides"]:
    current.add(ov["path"])
    dst = target / ov["path"]
    if dst.exists() and fhash(dst, "sha256") == ov["sha256"].lower():
        ov_s += 1
        continue
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    r = urllib.request.Request(ov["url"], headers={"User-Agent": "Vyx-Craft-AutoUpdate/1.0"})
    with urllib.request.urlopen(r, timeout=60) as resp, tmp.open("wb") as out:
        shutil.copyfileobj(resp, out)
    tmp.replace(dst)
    ov_u += 1

rm = 0
for old in prev - current:
    p = target / old
    if p.exists() and p.is_file():
        p.unlink()
        rm += 1

state_file.write_text(json.dumps({"files": sorted(current)}, indent=2) + "\n", encoding="utf-8")
(target / ".vyx-client-manifest.sha256").write_text(remote_sha + "\n", encoding="utf-8")
print(f"[Vyx-Craft] Synced v{manifest['version']}: {dl} downloads ({sk} unchanged), {ov_u} overrides ({ov_s} unchanged), {rm} removed.")
PY
