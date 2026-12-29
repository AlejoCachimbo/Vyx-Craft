#!/usr/bin/env bash
set -euo pipefail

# Uploads Vyx-Craft-Pixlli-Complete.zip and Eclipse-Shader-Unstable.zip to a GitHub Release,
# replaces the local bundled zips in packwiz with SHA-512 .pw.toml download metafiles,
# and rebuilds a lean (~1 MB) dist/Vyx-Craft-0.1.0.mrpack.
#
# Prerequisite: gh must be logged into an account with write access to AlejoCachimbo/Vyx-Craft
# (e.g., `gh auth login` as AlejoCachimbo, or grant Alejandro-TVG collaborator write access).

REPO="${1:-AlejoCachimbo/Vyx-Craft}"
TAG="${2:-assets-v0.1.0}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

PIXLLI_ZIP="resourcepacks/Vyx-Craft-Pixlli-Complete.zip"
ECLIPSE_ZIP="shaderpacks/Eclipse-Shader-Unstable.zip"

[[ -f "$PIXLLI_ZIP" ]] || { echo "Missing $PIXLLI_ZIP"; exit 1; }
[[ -f "$ECLIPSE_ZIP" ]] || { echo "Missing $ECLIPSE_ZIP"; exit 1; }

PERM="$(gh repo view "$REPO" --json viewerPermission -q .viewerPermission 2>/dev/null || echo NONE)"
if [[ "$PERM" != "ADMIN" && "$PERM" != "MAINTAIN" && "$PERM" != "WRITE" ]]; then
  echo "ERROR: Current gh account only has '$PERM' access on $REPO."
  echo "Switch gh to AlejoCachimbo ('gh auth login') or grant collaborator write access, then re-run:"
  echo "  ./scripts/publish-assets-release.sh $REPO $TAG"
  exit 1
fi

echo "==> Creating or updating GitHub Release $TAG on $REPO..."
if gh release view "$TAG" -R "$REPO" >/dev/null 2>&1; then
  gh release upload "$TAG" "$PIXLLI_ZIP" "$ECLIPSE_ZIP" --clobber -R "$REPO"
else
  gh release create "$TAG" "$PIXLLI_ZIP" "$ECLIPSE_ZIP" \
    -R "$REPO" \
    --title "Vyx-Craft PBR & Shader Assets ($TAG)" \
    --notes "Hosted large assets for Vyx-Craft (auto-downloaded by Prism Launcher via .mrpack and packwiz):
- \`Vyx-Craft-Pixlli-Complete.zip\` (trimmed LabPBR 1.3 modded + 1.21.1 companion pack)
- \`Eclipse-Shader-Unstable.zip\` (default Balanced + Shader Grass shaderpack)"
fi

PIXLLI_SHA512="$(sha512sum "$PIXLLI_ZIP" | awk '{print $1}')"
ECLIPSE_SHA512="$(sha512sum "$ECLIPSE_ZIP" | awk '{print $1}')"
BASE_URL="https://github.com/$REPO/releases/download/$TAG"

echo "==> Writing .pw.toml metafiles..."
cat > resourcepacks/vyx-craft-pixlli-complete.pw.toml <<EOF
name = "Vyx-Craft Pixlli Complete PBR"
filename = "Vyx-Craft-Pixlli-Complete.zip"
side = "client"

[download]
url = "$BASE_URL/Vyx-Craft-Pixlli-Complete.zip"
hash-format = "sha512"
hash = "$PIXLLI_SHA512"
EOF

cat > shaderpacks/eclipse-shader-unstable.pw.toml <<EOF
name = "Eclipse Shader Unstable"
filename = "Eclipse-Shader-Unstable.zip"
side = "client"

[download]
url = "$BASE_URL/Eclipse-Shader-Unstable.zip"
hash-format = "sha512"
hash = "$ECLIPSE_SHA512"
EOF

echo "==> Backing up local zips to archive/ and keeping them out of .mrpack overrides..."
mkdir -p archive
cp -f "$ECLIPSE_ZIP" archive/Eclipse-Shader-Unstable.zip
sed -i '/^!shaderpacks\/\*\.zip$/d; /^!resourcepacks\/\*\.zip$/d' .packwizignore .gitignore
git rm --cached -f "$ECLIPSE_ZIP" 2>/dev/null || true

echo "==> Rebuilding lean .mrpack and server installer..."
./scripts/export-pack.sh

echo ""
echo "==> Done! Verify release URLs and commit the updated .pw.toml & index.toml."
