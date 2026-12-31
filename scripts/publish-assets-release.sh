#!/usr/bin/env bash
set -euo pipefail

# Uploads Eclipse-Shader-Unstable.zip to a GitHub Release, replaces the local bundled zip in
# packwiz with a SHA-512 .pw.toml download metafile, and rebuilds a lean .mrpack.
# The Vyx-Craft Pixlli texture packs have their own script: scripts/publish-resourcepacks.sh
# An existing release tag is refused unless --force is given: installed clients pin the asset by hash.
#
# Prerequisite: gh must be logged into an account with write access to AlejoCachimbo/Vyx-Craft
# (e.g., `gh auth login` as AlejoCachimbo, or grant Alejandro-TVG collaborator write access).

FORCE=0
POSITIONAL=()
for arg in "$@"; do
  if [[ "$arg" == "--force" ]]; then
    FORCE=1
  else
    POSITIONAL+=("$arg")
  fi
done
REPO="${POSITIONAL[0]:-AlejoCachimbo/Vyx-Craft}"
TAG="${POSITIONAL[1]:-assets-v0.1.0}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

ECLIPSE_ZIP="shaderpacks/Eclipse-Shader-Unstable.zip"

[[ -s "$ECLIPSE_ZIP" ]] || { echo "Missing or empty $ECLIPSE_ZIP"; exit 1; }

PERM="$(gh repo view "$REPO" --json viewerPermission -q .viewerPermission 2>/dev/null || echo NONE)"
if [[ "$PERM" != "ADMIN" && "$PERM" != "MAINTAIN" && "$PERM" != "WRITE" ]]; then
  echo "ERROR: Current gh account only has '$PERM' access on $REPO."
  echo "Switch gh to AlejoCachimbo ('gh auth login') or grant collaborator write access, then re-run:"
  echo "  ./scripts/publish-assets-release.sh $REPO $TAG"
  exit 1
fi

echo "==> Creating or updating GitHub Release $TAG on $REPO..."
if gh release view "$TAG" -R "$REPO" >/dev/null 2>&1; then
  if [[ "$FORCE" != "1" ]]; then
    echo "ERROR: Release $TAG already exists on $REPO. Refusing to replace its assets:"
    echo "installed clients pin the current asset by hash and would fail to download it."
    echo "Use a new tag, or re-run with --force only if replacing the asset is intended:"
    echo "  ./scripts/publish-assets-release.sh $REPO $TAG --force"
    exit 1
  fi
  echo "==> Release $TAG exists and --force was given; replacing its asset..."
  gh release upload "$TAG" "$ECLIPSE_ZIP" --clobber -R "$REPO"
else
  gh release create "$TAG" "$ECLIPSE_ZIP" \
    -R "$REPO" \
    --title "Vyx-Craft PBR & Shader Assets ($TAG)" \
    --notes "Hosted large assets for Vyx-Craft (auto-downloaded by Prism Launcher via .mrpack and packwiz):
- \`Eclipse-Shader-Unstable.zip\` (default Balanced + Shader Grass shaderpack)"
fi

ECLIPSE_SHA512="$(sha512sum "$ECLIPSE_ZIP" | awk '{print $1}')"
BASE_URL="https://github.com/$REPO/releases/download/$TAG"

echo "==> Writing .pw.toml metafiles..."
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
