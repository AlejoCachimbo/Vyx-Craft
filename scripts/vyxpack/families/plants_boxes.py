#!/usr/bin/env python3
"""Lists the cutout textures that lie on the sides of small boxes (a candle, a carved pot, a crab). Their outline must stay as it is:
a corner cut off by the 32 grid would be a hole in the model. Writes plants_boxes.txt; run again after a mod update.

python -m scripts.vyxpack.families.plants_boxes
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.pixlli import pixlli_engine as eng
from scripts.pixlli import refresh_gear_and_parts as old
from scripts.vyxpack.plan import PLAN

LIST = Path(__file__).with_name("plants_boxes.txt")


def resolve(models: dict, name: str) -> tuple[dict, list, bool]:
    """(textures, elements, drawn by a special loader) of a model with everything it inherits."""
    textures, elements, special = {}, [], False
    for _ in range(12):
        j = models.get(name)
        if j is None:
            break
        special |= "loader" in j
        textures = {**{k: v for k, v in (j.get("textures") or {}).items() if isinstance(v, str)}, **textures}
        elements = elements or j.get("elements") or []
        if "parent" not in j:
            break
        name = old.full(str(j["parent"]))
    return textures, elements, special


def on_boxes(models: dict) -> set[str]:
    out = set()
    for name in models:
        textures, elements, special = resolve(models, name)

        def real(t):
            for _ in range(8):
                if not t.startswith("#"):
                    return old.full(t)
                t = textures.get(t[1:], "")
            return ""

        if special:
            out |= {real(t) for t in textures.values()}
        for e in elements:
            a, b = e.get("from", [0] * 3), e.get("to", [0] * 3)
            if min(abs(p - q) for p, q in zip(a, b)) < 0.3:  # a flat plane
                continue
            for face in (e.get("faces") or {}).values():
                uv = face.get("uv")
                size = (abs(uv[2] - uv[0]), abs(uv[3] - uv[1])) if uv else sorted(abs(p - q) for p, q in zip(a, b))[1:]
                if min(size) < 15.9:
                    out.add(real(str(face.get("texture", ""))))
    return out


if __name__ == "__main__":
    mine = {t for t, p in json.loads(PLAN.read_text()).items() if p["family"] == "plants"}
    found = sorted(on_boxes(old.Assets(Path(eng.MODS_DIR)).models) & mine)
    LIST.write_text("\n".join(found) + "\n")
    print(len(found), "textures on boxes")
