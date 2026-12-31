#!/usr/bin/env bash
set -euo pipefail

# Uploads the four Vyx-Craft Pixlli texture packs to a new GitHub Release and writes their .pw.toml files.
# Build them first:
#   uv run --with pillow --with numpy --with scipy python scripts/pixlli/split_resourcepack.py \
#     <Vyx-Craft-Pixlli-Complete.zip> <dir> <mods dir of an installed client>
# Use a new tag every time. Players on an older version still download from the older tags.
#
# Usage: ./scripts/publish-resourcepacks.sh <tag, e.g. assets-v0.1.3> <dir with the four zips>

REPO="AlejoCachimbo/Vyx-Craft"
[[ $# -eq 2 ]] || { echo "Usage: $0 <tag, e.g. assets-v0.1.3> <dir with the four zips>"; exit 1; }
TAG="$1"
DIR="$2"
cd "$(dirname "${BASH_SOURCE[0]}")/.."

ZIPS=("$DIR"/Vyx-Craft-Pixlli-[1-4]-*.zip)
[[ ${#ZIPS[@]} -eq 4 ]] || { echo "Expected 4 packs in $DIR, found ${#ZIPS[@]}"; exit 1; }
for zip in "${ZIPS[@]}"; do
  [[ -s "$zip" ]] || { echo "Pack zip is missing or empty: $zip"; exit 1; }
done
if gh release view "$TAG" -R "$REPO" >/dev/null 2>&1; then
  echo "Release $TAG already exists. Pick a new tag."
  exit 1
fi

gh release create "$TAG" "${ZIPS[@]}" -R "$REPO" --latest=false \
  --title "Vyx-Craft texture packs ($TAG)" \
  --notes "The four Vyx-Craft Pixlli texture packs (LabPBR 1.3). The launcher downloads them automatically."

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
# The four packs replace the old single one.
rm -f resourcepacks/vyx-craft-pixlli-complete.pw.toml
echo "Done. Now run packwiz refresh and ./scripts/export-pack.sh."
