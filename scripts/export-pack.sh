#!/usr/bin/env bash
set -euo pipefail

# Builds distributable client (.mrpack) and server-pack (.zip) artifacts into dist/
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

VERSION="$(awk -F'"' '/^version[[:space:]]*=/ {print $2; exit}' pack.toml)"
NAME="$(awk -F'"' '/^name[[:space:]]*=/ {print $2; exit}' pack.toml)"
DIST_DIR="$REPO_ROOT/dist"
mkdir -p "$DIST_DIR"

echo "==> Refreshing packwiz index..."
packwiz refresh

echo "==> Exporting Modrinth pack (.mrpack)..."
python3 "$SCRIPT_DIR/build-mrpack.py" "$DIST_DIR/${NAME}-${VERSION}.mrpack"

echo "==> Generating dedicated server manifest..."
python3 "$SCRIPT_DIR/build-server-manifest.py"

echo "==> Generating Prism auto-update client manifest..."
python3 "$SCRIPT_DIR/build-client-manifest.py"

echo "==> Packaging standalone NeoForge server installer bundle..."
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$STAGE/${NAME}-${VERSION}-server"
cp server/install-server.bat server/update-server.bat server/update-server.sh server/setup-server.sh server/setup-server.ps1 server/server-manifest.json server/user_jvm_args.txt server/server.properties.template server/README.md "$STAGE/${NAME}-${VERSION}-server/"
cp pack.toml "$STAGE/${NAME}-${VERSION}-server/"
(cd "$STAGE" && python3 -m zipfile -c "$DIST_DIR/${NAME}-${VERSION}-server-installer.zip" "${NAME}-${VERSION}-server")

echo ""
echo "==> Exports ready in $DIST_DIR:"
ls -lh "$DIST_DIR"
