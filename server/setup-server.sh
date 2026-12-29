#!/usr/bin/env bash
set -euo pipefail

# Vyx-Craft Dedicated Server Installer & Updater
# Installs the exact NeoForge server version defined in pack.toml and syncs all
# server-side mods/configs/scripts via packwiz-installer-bootstrap.
#
# Usage:
#   ./setup-server.sh [TARGET_DIR] [PACK_TOML_URL]
#
# Examples:
#   # From inside the repo (uses local pack.toml + starts temporary packwiz serve):
#   ./server/setup-server.sh /path/to/vyx-server
#
#   # From a hosted GitHub raw URL (no local packwiz binary needed):
#   ./setup-server.sh /path/to/vyx-server https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/pack.toml

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
TARGET_DIR="${1:-$PWD/vyx-server}"
PACK_URL="${2:-}"
DEFAULT_REMOTE_PACK_URL="https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/pack.toml"
BOOTSTRAP_URL="https://github.com/packwiz/packwiz-installer-bootstrap/releases/download/v0.0.3/packwiz-installer-bootstrap.jar"

# 1. Check Java 21+
if ! command -v java >/dev/null 2>&1; then
  echo "ERROR: Java 21+ is required on PATH." >&2
  exit 1
fi
JAVA_MAJOR="$(java -version 2>&1 | awk -F'[".]' '/version/ {print ($2 == "1" ? $3 : $2); exit}')"
if [[ -z "$JAVA_MAJOR" || "$JAVA_MAJOR" -lt 21 ]]; then
  echo "ERROR: Minecraft 1.21.1 / NeoForge requires Java 21 or newer (found Java ${JAVA_MAJOR:-unknown})." >&2
  exit 1
fi

mkdir -p "$TARGET_DIR"
TARGET_DIR="$(cd "$TARGET_DIR" && pwd)"

# 2. Read exact Minecraft + NeoForge versions from pack.toml
if [[ -n "$PACK_URL" ]]; then
  PACK_TOML_CONTENT="$(curl -fsSL "$PACK_URL")"
elif [[ -f "$REPO_ROOT/pack.toml" && -f "$REPO_ROOT/index.toml" ]]; then
  PACK_TOML_CONTENT="$(cat "$REPO_ROOT/pack.toml")"
elif [[ -f "$SCRIPT_DIR/pack.toml" ]]; then
  PACK_TOML_CONTENT="$(cat "$SCRIPT_DIR/pack.toml")"
  PACK_URL="$DEFAULT_REMOTE_PACK_URL"
else
  PACK_URL="$DEFAULT_REMOTE_PACK_URL"
  PACK_TOML_CONTENT="$(curl -fsSL "$PACK_URL")"
fi

MC_VERSION="$(printf '%s\n' "$PACK_TOML_CONTENT" | awk -F'"' '/^minecraft[[:space:]]*=/ {print $2; exit}')"
NEOFORGE_VERSION="$(printf '%s\n' "$PACK_TOML_CONTENT" | awk -F'"' '/^neoforge[[:space:]]*=/ {print $2; exit}')"

if [[ -z "$MC_VERSION" || -z "$NEOFORGE_VERSION" ]]; then
  echo "ERROR: Could not parse minecraft/neoforge versions from pack.toml." >&2
  exit 1
fi

echo "==> Vyx-Craft Server Setup"
echo "    Minecraft : $MC_VERSION"
echo "    NeoForge  : $NEOFORGE_VERSION"
echo "    Target    : $TARGET_DIR"

# 3. Install exact NeoForge server version (skip if already installed)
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

# 4. Copy recommended JVM args & server.properties if not already customized
if [[ -f "$SCRIPT_DIR/user_jvm_args.txt" && ! -f "$TARGET_DIR/.vyx-jvm-applied" ]]; then
  cp "$SCRIPT_DIR/user_jvm_args.txt" "$TARGET_DIR/user_jvm_args.txt"
  touch "$TARGET_DIR/.vyx-jvm-applied"
fi
if [[ -f "$SCRIPT_DIR/server.properties.template" && ! -f "$TARGET_DIR/server.properties" ]]; then
  cp "$SCRIPT_DIR/server.properties.template" "$TARGET_DIR/server.properties"
fi

# 5. Download packwiz-installer-bootstrap.jar
if [[ ! -f "$TARGET_DIR/packwiz-installer-bootstrap.jar" ]]; then
  echo "==> Downloading packwiz-installer-bootstrap.jar..."
  curl -fL --progress-bar "$BOOTSTRAP_URL" -o "$TARGET_DIR/packwiz-installer-bootstrap.jar"
fi

# 6. Sync server-side mods, configs, and scripts
SERVE_PID=""
cleanup() {
  if [[ -n "$SERVE_PID" ]]; then
    kill "$SERVE_PID" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

if [[ -z "$PACK_URL" ]]; then
  if ! command -v packwiz >/dev/null 2>&1; then
    echo "ERROR: Local mode requires 'packwiz' on PATH, or pass a remote PACK_TOML_URL." >&2
    exit 1
  fi
  echo "==> Starting temporary local packwiz server..."
  (cd "$REPO_ROOT" && packwiz serve --port 18080 >/dev/null 2>&1) &
  SERVE_PID=$!
  sleep 2
  PACK_URL="http://127.0.0.1:18080/pack.toml"
fi

echo "==> Syncing server-side mods & configs from $PACK_URL..."
(cd "$TARGET_DIR" && java -jar packwiz-installer-bootstrap.jar -g -s server "$PACK_URL")

echo ""
echo "==> Done! Server ready at: $TARGET_DIR"
echo "    1. Review $TARGET_DIR/eula.txt (set eula=true) and $TARGET_DIR/user_jvm_args.txt"
echo "    2. Start the server: cd \"$TARGET_DIR\" && ./run.sh"
