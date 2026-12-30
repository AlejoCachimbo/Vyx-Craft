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
    "config/sound_physics_remastered/*",
    "config/xaero/*",
    "config/jade/*",
    "config/*-client.toml",
    "shaderpacks/*.txt",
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
