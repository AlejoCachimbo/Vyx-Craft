#!/usr/bin/env python3
"""Lists which parts of a texture the block models show as one face, so that faces that only lie side by side on a sheet stay apart.

Writes ~/.cache/vyxpack/machines_faces.json: texture id -> [[left, top, right, bottom], ...] in pixels of one frame.
Run it again after every mod update (after plan): python -m scripts.vyxpack.families.machines_faces
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from scripts.pixlli import pixlli_engine as eng
from scripts.pixlli import refresh_gear_and_parts as old
from scripts.vyxpack.plan import CACHE, PLAN

FACES = CACHE / "machines_faces.json"


def faces(a: old.Assets, frame: dict[str, list[int]]) -> dict[str, list[list[int]]]:
    found: dict[str, set] = defaultdict(set)

    def inherited(m, key, depth=0):
        j = a.models.get(m) or {}
        up = inherited(old.full(str(j["parent"])), key, depth + 1) if "parent" in j and depth < 12 else None
        if key == "elements":
            return j.get(key) or up
        own = j.get(key)
        return {**(up or {}), **{k: v for k, v in own.items() if isinstance(v, str)}} if isinstance(own, dict) else up

    def resolve(ref, names):
        for _ in range(8):
            if not ref.startswith("#"):
                break
            ref = names.get(ref[1:], "")
        return old.full(ref) if ref else None

    for m in a.models:
        names = inherited(m, "textures") or {}
        for e in inherited(m, "elements") or []:
            try:
                p, q, sides = e["from"], e["to"], e.get("faces", {}).items()
                auto = {"north": (16 - q[0], 16 - q[1], 16 - p[0], 16 - p[1]), "south": (p[0], 16 - q[1], q[0], 16 - p[1]), "west": (p[2], 16 - q[1], q[2], 16 - p[1]),
                        "east": (16 - q[2], 16 - q[1], 16 - p[2], 16 - p[1]), "up": (p[0], p[2], q[0], q[2]), "down": (p[0], 16 - q[2], q[0], 16 - p[2])}
                for side, face in sides:
                    t = resolve(str(face.get("texture", "")), names)
                    if t not in frame:
                        continue
                    u = face.get("uv") or auto[side]
                    w, h = frame[t]
                    x0, x1, y0, y1 = min(u[0], u[2]) * w / 16, max(u[0], u[2]) * w / 16, min(u[1], u[3]) * h / 16, max(u[1], u[3]) * h / 16
                    r = (max(int(x0 + 0.3), 0), max(int(y0 + 0.3), 0), min(int(x1 + 0.7), w), min(int(y1 + 0.7), h))
                    if r[2] > r[0] and r[3] > r[1]:
                        found[t].add(r)
            except (KeyError, TypeError, ValueError, IndexError, AttributeError):  # broken models are ignored by the game too
                continue
    return {t: sorted(map(list, r)) for t, r in sorted(found.items())}


def main() -> None:
    frame = {t: p["frame"] for t, p in json.loads(PLAN.read_text()).items() if p["atlas"]}
    out = faces(old.Assets(Path(eng.MODS_DIR)), frame)
    FACES.write_text(json.dumps(out))
    print(f"{len(out)} textures with known faces, {FACES}")


if __name__ == "__main__":
    main()
