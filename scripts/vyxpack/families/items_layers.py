#!/usr/bin/env python3
"""Finds the item pictures that the game stacks on top of each other, and where the whole stack has something.

On the 32 grid the outline of a thing gets finer steps. Layers that were drawn one by one would lose corners in the middle of the thing,
so a layer needs to know the outline of the whole. Writes items_fits.py (16 rows of 16 bits, and the layers that share them).
Run again after mods changed: uv run -q --with pillow --with numpy --with scipy python -m scripts.vyxpack.families.items_layers
"""
from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import ndimage

from scripts.pixlli import grid32
from scripts.pixlli import pixlli_engine as eng
from scripts.pixlli import refresh_gear_and_parts as old
from scripts.vyxpack import build

NO_STRING = np.zeros((16, 16), bool)
SILENT = re.compile(r"silentgear:item/(\w+)(/broken|/cast)?/(main|rod|tip|guard|binding|grip|adornment)_(?!splotches|highlight)[a-z]+(?:_[a-z]+)?(_\d)?$")  # parts of one tool
STRING = re.compile(r"silentgear:item/(\w+)(/broken|/cast)?/(bowstring_string|line)(_\d)?$")  # runs from limb to limb; the limbs do not know of it


def stacks(a: old.Assets) -> set[tuple[str, ...]]:
    """Layers of every flat item model."""
    def textures(m, depth=0):
        j = a.models.get(m) or {}
        up = textures(old.full(str(j["parent"])), depth + 1) if "parent" in j and depth < 12 else {}
        return {**up, **{k: v for k, v in (j.get("textures") or {}).items() if isinstance(v, str)}}

    out = set()
    for m in a.models:
        if a.root(m).endswith(("builtin/generated", "item/generated")):
            out.add(tuple(old.full(v) for k, v in sorted(textures(m).items()) if k.startswith("layer")))
    return {s for s in out if len(s) > 1}


def main() -> None:
    pictures, plan = build.load()
    on = {}
    for t, p in plan.items():
        if p["family"] == "items" and p["frame"] == [16, 16] and p["c"] == 4:
            try:
                on[t] = build.make(t, p, *pictures[t], 32).rgba[:16, :16, 3] > 8
            except Exception:  # a broken picture
                continue
    whole = defaultdict(lambda: np.zeros((16, 16), bool))

    def outline(q, name):
        frame = np.zeros((16, 16, 4), np.uint8)
        frame[q] = 255
        return grid32.outline(frame, name, NO_STRING) if q.any() else np.zeros((32, 32), bool)

    for s in stacks(old.Assets(Path(eng.MODS_DIR))):
        if any(t not in on for t in s):
            continue
        every = np.any([on[t] for t in s], 0)
        name = s[0].rsplit("/", 1)[-1] + ".png"
        lost = outline(every, name) & ~np.any([outline(on[t], t.rsplit("/", 1)[-1] + ".png") for t in s], 0)
        inner = ndimage.binary_erosion(np.pad(outline(every, name), 1), np.ones((3, 3)))[1:-1, 1:-1]
        if (lost & inner).any():  # drawn one by one, they leave holes
            for t in s:
                whole[t] |= every
    tools = defaultdict(list)
    for t in on:
        if m := SILENT.match(t):
            tools[m[1], m[2] or "", m[4] or ""].append(t)
    for (tool, state, pull), parts in tools.items():
        rest = [t for t in tools.get((tool, "", pull), []) if "/main_" not in t and "/tip_" not in t] if state else []
        for t in parts:
            whole[t] |= np.any([on[q] for q in parts + rest], 0)
    for t in on:
        if m := STRING.match(t):
            parts = tools.get((m[1], m[2] or "", m[4] or ""), []) + tools.get((m[1], "", m[4] or ""), [])
            whole[t] |= np.any([on[q] for q in [t, *parts]], 0)
    same = defaultdict(list)
    for t, q in sorted(whole.items()):
        if (q & ~on[t]).any():
            same[" ".join(f"{int(row @ (1 << np.arange(15, -1, -1))):04x}" for row in q)].append(t)
    with open(Path(__file__).with_name("items_fits.py"), "w") as f:
        f.write('"""Made by items_layers.py: the outline of a whole stack (16 rows of 16 bits) -> the layers in it."""\nFITS = {\n')
        for rows, ts in sorted(same.items(), key=lambda q: q[1]):
            f.write(f'    "{rows}":\n')
            line = ""
            for i, t in enumerate(ts):
                line += t + ("" if i == len(ts) - 1 else " ")
                if len(line) > 150:
                    f.write(f'        "{line}"\n')
                    line = ""
            f.write(f'        "{line}",\n')
        f.write("}\n")
    print(len(same), "outlines for", sum(map(len, same.values())), "layers")


if __name__ == "__main__":
    main()
