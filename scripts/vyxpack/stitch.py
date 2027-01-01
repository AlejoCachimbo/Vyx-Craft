#!/usr/bin/env python3
"""Does everything fit on the game's one big sheet for block and item textures? Packs it the way Minecraft does (net.minecraft.client.renderer.texture.Stitcher).

Usage: uv run -q --with pillow --with numpy --with scipy python -m scripts.vyxpack.stitch
"""
from __future__ import annotations

import io
import json
import re
import sys
import zipfile
from pathlib import Path

from PIL import Image

from scripts.pixlli import pixlli_engine as eng
from scripts.vyxpack.plan import PLAN, read_cached

LIMIT, MIP = 16384, 4


class Region:
    __slots__ = ("x", "y", "w", "h", "full", "subs", "no")

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h, self.full, self.subs, self.no = x, y, w, h, False, None, None

    def add(self, w, h) -> bool:
        if self.full or w > self.w or h > self.h or self.no == (w, h):
            return False
        if self.subs is None:
            if (w, h) == (self.w, self.h):
                self.full = True
                return True
            x, y, k, r = self.x, self.y, self.w - w, self.h - h
            self.subs = [Region(x, y, w, h)]
            if r > 0 and k > 0:
                if max(self.h, k) >= max(self.w, r):
                    self.subs += [Region(x, y + h, w, r), Region(x + w, y, k, self.h)]
                else:
                    self.subs += [Region(x + w, y, k, h), Region(x, y + h, self.w, r)]
            elif k == 0:
                self.subs.append(Region(x, y + h, w, r))
            else:
                self.subs.append(Region(x + w, y, k, h))
        if any(s.add(w, h) for s in self.subs):
            return True
        self.no = (w, h)  # sizes come sorted, so what does not fit now will not fit for the next one of this size either
        return False


def pot(n: int) -> int:
    return 1 << max(n - 1, 0).bit_length()


def stitch(sizes) -> tuple[int, int] | None:
    X = Y = first = 0
    regions, last = [], None
    for h, w in sorted(sizes, reverse=True):
        first = first if (h, w) == last else 0
        last = (h, w)
        while first < len(regions) and not regions[first].add(w, h):
            first += 1
        if first < len(regions):
            continue
        k, r = pot(X + w), pot(Y + h)
        wide, tall = k <= LIMIT, r <= LIMIT
        if not wide and not tall:
            return None
        a, b = wide and pot(X) != k, tall and pot(Y) != r
        if a if a != b else wide and pot(X) <= pot(Y):
            Y = Y or h
            regions.append(Region(X, 0, w, Y))
            X += w
        else:
            regions.append(Region(0, Y, X, h))
            Y += h
        regions[-1].add(w, h)
    return pot(X), pot(Y)


def sources() -> list[dict]:
    """Everything the game and the mods put on the sheet (assets/*/atlases/blocks.json)."""
    out = []

    def walk(z):
        for n in z.namelist():
            if n.endswith(".jar"):
                walk(zipfile.ZipFile(io.BytesIO(z.read(n))))
            elif re.match(r"assets/minecraft/atlases/blocks\.json$", n):
                out.extend(json.loads(z.read(n).decode("utf-8-sig"), strict=False).get("sources", []))
    for p in [Path(eng.VANILLA_JAR), *sorted(Path(eng.MODS_DIR).glob("*.jar"))]:
        walk(zipfile.ZipFile(p))
    return out


def main() -> int:
    every, _ = read_cached()
    plan = json.loads(PLAN.read_text())
    dirs, single = [], set()
    for s in sources():
        kind = s.get("type", "").removeprefix("minecraft:")
        if kind == "directory":
            dirs.append(s["source"].rstrip("/") + "/")
        elif kind == "single":
            single.add(s["resource"] if ":" in s["resource"] else "minecraft:" + s["resource"])
    dirs = tuple(sorted(set(dirs)))
    sizes, other = [], 0
    for t, (data, _, _) in every.items():
        if not (t.split(":", 1)[1].startswith(dirs) or t in single):
            continue
        if t in plan:
            (w, h), c = plan[t]["frame"], plan[t]["c"]
        else:
            try:
                (w, h), c = Image.open(io.BytesIO(data)).size, 1
            except OSError:
                continue
            other += 1
        up = lambda n: ((n * c + (1 << MIP) - 1) >> MIP) << MIP
        sizes.append((up(h), up(w)))
    got = stitch(sizes)
    print(f"{len(sizes)} textures ({other} not ours), {sum(w * h for w, h in sizes) / 1e6:.0f} megapixels, folders {len(dirs)}: "
          + (f"fits on {got[0]} x {got[1]}" if got else f"DOES NOT FIT on {LIMIT} x {LIMIT}"))
    return 0 if got else 1


if __name__ == "__main__":
    sys.exit(main())
