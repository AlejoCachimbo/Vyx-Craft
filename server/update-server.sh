#!/usr/bin/env bash
# Pulls the latest server-manifest.json & setup-server.sh from GitHub main and updates this server in-place.
# Keeps world/, eula.txt, ops.json, whitelist.json, server.properties, and user_jvm_args.txt.
# One exception inside world/: the pack copy of world/serverconfig/tombstone-server.toml is
# refreshed, saving your changed copy first as tombstone-server.toml.vyx-bak when you edited it.
# Changed pack configs get the same .vyx-bak backup before being overwritten.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAW="https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/server"

echo "==> Fetching latest Vyx-Craft server manifest from GitHub..."
curl -fsSL --retry 3 --retry-delay 2 "$RAW/server-manifest.json" -o "$HERE/server-manifest.json.tmp"
mv -f "$HERE/server-manifest.json.tmp" "$HERE/server-manifest.json"

curl -fsSL --retry 3 --retry-delay 2 "$RAW/setup-server.sh" -o "$HERE/setup-server.sh.tmp"
chmod +x "$HERE/setup-server.sh.tmp"
mv -f "$HERE/setup-server.sh.tmp" "$HERE/setup-server.sh"

exec "$HERE/setup-server.sh" "$HERE"
