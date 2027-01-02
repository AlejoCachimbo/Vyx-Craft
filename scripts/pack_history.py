"""Facts both manifest builders share about the pack's files."""
from __future__ import annotations

import fnmatch
from pathlib import Path
import subprocess

REPO_ROOT = Path(__file__).resolve().parents[1]
RETIRED_DIRS = ("config/ftbquests/quests", "config/paxi", "kubejs")

# Each player's own preferences. The updaters write these only when missing, so an update never resets them.
SEED_ONCE = (
    "config/iris.properties",
    "config/sodium-options.json",
    "config/DistantHorizons.toml",
    "config/clientsort.json",
    "config/ftbchunks-client.snbt",
    "config/sound_physics_remastered/soundphysics.properties",
    "config/xaero/*",
    "config/jade/*",
    "config/*-client.toml",
    "shaderpacks/*.txt",
)

# No longer part of the pack, but instances that have them keep them: the updaters neither download nor delete these.
# The sizes and hashes are those of the last shipped files. "once" stops updaters that do not know "keep" yet.
KEPT = (
    {
        "path": "shaderpacks/Eclipse-Shader-Unstable.zip",
        "url": "https://github.com/AlejoCachimbo/Vyx-Craft/releases/download/assets-v0.1.0/Eclipse-Shader-Unstable.zip",
        "sha256": "78eaaab64c057b38a58f910a63c89c117fa3ac26bf55a7582e0cf97451dc9923",
        "size": 47063604,
        "once": True,
        "keep": True,
    },
    {
        "path": "shaderpacks/Eclipse-Shader-Unstable.zip.txt",
        "url": "https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/shaderpacks/Eclipse-Shader-Unstable.zip.txt",
        "sha256": "cedefdfe913ff52cfc1f32b465e89f5b4415df2e611a183971758ff941264928",
        "size": 2046,
        "once": True,
        "keep": True,
    },
)


def is_seed_once(rel: str) -> bool:
    return any(fnmatch.fnmatchcase(rel, pattern) for pattern in SEED_ONCE)


def retired_files() -> list[str]:
    """Every quest, script and datapack file an older commit shipped that the pack no longer has."""

    def git(*args: str) -> list[str]:
        out = subprocess.run(["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, check=True).stdout
        return [line for line in out.splitlines() if line]

    names = set(git("log", "--no-renames", "--diff-filter=D", "--name-only", "--format=", "--", *RETIRED_DIRS))
    names |= set(git("diff", "--no-renames", "--diff-filter=D", "--name-only", "HEAD", "--", *RETIRED_DIRS))
    return sorted(n for n in names if not (REPO_ROOT / n).exists())
