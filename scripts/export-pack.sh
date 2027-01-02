#!/usr/bin/env bash
set -euo pipefail

# Builds companion micro-mods, refreshes packwiz, and exports distributable client (.mrpack),
# Prism/server manifests, and server-pack (.zip) artifacts into dist/.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

SKIP_COMPANION_MODS=0
NO_BUILD_COMPANION_MODS=0
RELEASE_TAG=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --skip-companion-mods)
      SKIP_COMPANION_MODS=1
      shift
      ;;
    --no-build-companion-mods)
      NO_BUILD_COMPANION_MODS=1
      shift
      ;;
    --tag)
      RELEASE_TAG="$2"
      shift 2
      ;;
    *)
      echo "Unknown option: $1" >&2
      echo "Usage: $0 [--tag vX.Y.Z] [--skip-companion-mods] [--no-build-companion-mods]" >&2
      exit 1
      ;;
  esac
done

VERSION="$(awk -F'"' '/^version[[:space:]]*=/ {print $2; exit}' pack.toml)"
NAME="$(awk -F'"' '/^name[[:space:]]*=/ {print $2; exit}' pack.toml)"
[[ -n "$VERSION" && -n "$NAME" ]] || { echo "ERROR: Could not read name/version from pack.toml." >&2; exit 1; }
SAFE_NAME="${NAME// /-}"
RELEASE_TAG="${RELEASE_TAG:-v${VERSION}}"
DIST_DIR="$REPO_ROOT/dist"
mkdir -p "$DIST_DIR"

if [[ "$SKIP_COMPANION_MODS" -eq 0 ]]; then
  echo "==> Syncing in-repo companion micro-mods for ${RELEASE_TAG}..."
  SYNC_ARGS=(--tag "$RELEASE_TAG")
  if [[ "$NO_BUILD_COMPANION_MODS" -eq 1 ]]; then
    SYNC_ARGS+=(--no-build)
  fi
  python3 "$SCRIPT_DIR/sync-companion-mods.py" "${SYNC_ARGS[@]}"
fi

echo "==> Refreshing packwiz index..."
packwiz refresh

echo "==> Exporting Modrinth pack (.mrpack)..."
python3 "$SCRIPT_DIR/build-mrpack.py" "$DIST_DIR/${SAFE_NAME}-${VERSION}.mrpack"

echo "==> Generating dedicated server manifest..."
python3 "$SCRIPT_DIR/build-server-manifest.py"

echo "==> Generating Prism auto-update client manifest..."
python3 "$SCRIPT_DIR/build-client-manifest.py"

echo "==> Packaging standalone NeoForge server installer bundle..."
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$STAGE/${SAFE_NAME}-${VERSION}-server"
cp server/install-server.bat server/update-server.bat server/update-server.sh server/setup-server.sh server/setup-server.ps1 server/server-manifest.json server/user_jvm_args.txt server/server.properties.template server/README.md "$STAGE/${SAFE_NAME}-${VERSION}-server/"
cp pack.toml "$STAGE/${SAFE_NAME}-${VERSION}-server/"
(cd "$STAGE" && python3 -m zipfile -c "$DIST_DIR/${SAFE_NAME}-${VERSION}-server-installer.zip" "${SAFE_NAME}-${VERSION}-server")

echo ""
echo "==> Exports ready in $DIST_DIR:"
ls -lh "$DIST_DIR"
