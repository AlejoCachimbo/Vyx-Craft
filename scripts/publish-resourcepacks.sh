#!/usr/bin/env bash
set -euo pipefail

# Uploads the twelve Vyx-Craft texture packs (six for each grid) to a new GitHub Release and writes their .pw.toml files.
# Build them first, see scripts/vyxpack/README.md.
# Use a new tag every time. Players on an older version still download from the older tags.
#
# Usage: ./scripts/publish-resourcepacks.sh <tag, e.g. assets-v0.1.15> <dir with the zips>

REPO="AlejoCachimbo/Vyx-Craft"
[[ $# -eq 2 ]] || { echo "Usage: $0 <tag, e.g. assets-v0.1.15> <dir with the zips>"; exit 1; }
TAG="$1"
DIR="$(cd "$2" && pwd)"
cd "$(dirname "${BASH_SOURCE[0]}")/.."

ZIPS=()
for grid in 16x 32x; do
  for part in Terrain Building-Blocks Plants Machines Items Chests-Armor-Models; do
    ZIPS+=("$DIR/Vyx-Craft-Textures-$grid-$part.zip")
  done
done
for zip in "${ZIPS[@]}"; do
  [[ -s "$zip" ]] || { echo "Pack zip is missing or empty: $zip"; exit 1; }
  python3 -c 'import sys, zipfile; sys.exit(zipfile.ZipFile(sys.argv[1]).testzip() is not None)' "$zip" || { echo "Damaged zip: $zip"; exit 1; }
  (( $(stat -c %s "$zip") < 2147483648 )) || { echo "GitHub takes files up to 2 GB: $zip"; exit 1; }
done
if gh release view "$TAG" -R "$REPO" >/dev/null 2>&1; then
  echo "Release $TAG already exists. Pick a new tag."
  exit 1
fi

gh release create "$TAG" "${ZIPS[@]}" -R "$REPO" --latest=false \
  --title "Vyx-Craft texture packs ($TAG)" \
  --notes "The Vyx-Craft texture packs (64x, LabPBR 1.3), drawn on a 16 x 16 grid (16x) and on a 32 x 32 grid (32x). Six packs of one grid together cover every block and item of the modpack. The launcher downloads them automatically."

for zip in "${ZIPS[@]}"; do
  file="$(basename "$zip" .zip)"
  cat > "resourcepacks/$(echo "$file" | tr '[:upper:]' '[:lower:]').pw.toml" <<EOF
name = "$(echo "$file" | tr '-' ' ')"
filename = "$file.zip"
side = "client"

[download]
url = "https://github.com/$REPO/releases/download/$TAG/$file.zip"
hash-format = "sha512"
hash = "$(sha512sum "$zip" | awk '{print $1}')"
EOF
done
# They replace Pixlli and the four packs that went with it.
rm -f resourcepacks/pixlli.pw.toml resourcepacks/vyx-craft-pixlli-*.pw.toml
echo "Done. Now run packwiz refresh and ./scripts/export-pack.sh."
