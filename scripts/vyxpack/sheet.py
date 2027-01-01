#!/usr/bin/env python3
"""Contact sheet to look at: original | 16 grid | lit | normal | 32 grid | lit | normal (and the lit Pixlli texture if it has one).

uv run -q --with pillow --with numpy --with scipy python -m scripts.vyxpack.sheet out.png [--cell 136] [--per 2] [--pixlli] [--tile] ID_OR_REGEX...
A plain name such as stone means minecraft:block/stone; anything with a regex sign matches whole ids, and --n N takes N spread out over the matches.
--tile shows every face 2 x 2, to check that it repeats without a seam. --grid 16 or 32 shows only one grid.
--torch shows the color and the look in torch light with the occlusion map.
"""
from __future__ import annotations

import argparse
import io
import re
import sys
import zipfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from scripts.pixlli import pixlli_engine as eng
from scripts.vyxpack import build

BG = (62, 66, 78)


def light(a, n, s):
    x, y = n[..., 0] / 127.5 - 1, n[..., 1] / 127.5 - 1
    z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
    L = np.array([-.5, -.6, .62]) / np.linalg.norm([-.5, -.6, .62])
    H = (L + [0, 0, 1]) / np.linalg.norm(L + [0, 0, 1])
    d, sp = np.clip(x * L[0] + y * L[1] + z * L[2], 0, 1), np.clip(x * H[0] + y * H[1] + z * H[2], 0, 1) ** 30 * (s[..., 0] / 255.) ** 2
    glow = np.where(s[..., 3] < 255, s[..., 3] / 254., 0)
    k = np.maximum((0.35 + 0.95 * d) * (0.55 + 0.45 * n[..., 2] / 255.), 1.25 * glow)
    o = a.copy()
    o[..., :3] = np.clip(a[..., :3] * k[..., None] + 90 * sp[..., None], 0, 255)
    return o


def torch(a, n):
    """Torch light in Eclipse with Material Ambient Occlusion on: no normal map, only color and occlusion."""
    o = a.copy()
    o[..., :3] = a[..., :3] * (0.5 + 0.5 * n[..., 2:3] / 255.)
    return o


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--cell", type=int, default=136)
    ap.add_argument("--per", type=int, default=2)
    ap.add_argument("--n", type=int, default=24)
    ap.add_argument("--grid", type=int, choices=(16, 32))
    ap.add_argument("--pixlli", action="store_true")
    ap.add_argument("--tile", action="store_true")
    ap.add_argument("--torch", action="store_true")
    a = ap.parse_args()
    textures, plan = build.load()
    ids = []
    for q in a.ids:
        if q in plan:
            ids.append(q)
        elif f"minecraft:block/{q}" in plan:
            ids.append(f"minecraft:block/{q}")
        else:
            m = [t for t in plan if re.search(q, t)]
            ids += [m[i] for i in np.unique(np.linspace(0, len(m) - 1, min(a.n, len(m))).astype(int))]
    grids = (a.grid,) if a.grid else (16, 32)
    pz = zipfile.ZipFile(eng.PIXLLI_ZIP) if a.pixlli else None
    rows, C = [], a.cell
    for t in ids:
        p = plan[t]
        fw, fh = p["frame"]
        cells = []
        tex = build.make(t, p, *textures[t], 16)
        cells.append(tex.rgba[:fh, :fw])
        if pz:
            n = "assets/{}/textures/{}".format(*t.split(":", 1))
            have = set(pz.namelist())
            cells.append((lambda *m: torch(*m[:2]) if a.torch else light(*m))(*[np.array(Image.open(io.BytesIO(pz.read(n + e + ".png"))).convert("RGBA"))[:128 * fh // fw, :128] for e in ("", "_n", "_s")])
                         if all(n + e + ".png" in have for e in ("", "_n", "_s")) else None)
        for g in grids:
            tex.grid = g
            m = [q[:fh * tex.c, :fw * tex.c] for q in build.draw(tex, p["family"])]
            cells += [m[0], light(*m), np.dstack([m[1][..., :3], m[0][..., 3]])] if not a.torch else [m[0], torch(*m[:2])]
        rows.append((t, cells))
    heads = ["original"] + ["Pixlli lit"] * bool(pz) + [x for g in grids for x in ((f"{g} grid", "torch") if a.torch else (f"{g} grid", "lit", "normal"))]
    W = len(heads) * C + 16
    im = Image.new("RGB", (a.per * W, 18 + -(-len(rows) // a.per) * (C + 14)), BG)
    d = ImageDraw.Draw(im)
    font = ImageFont.load_default(12)
    for k in range(a.per):
        for i, h in enumerate(heads):
            d.text((k * W + i * C + 4, 2), h, font=font, fill=(255, 220, 120))
    for k, (t, cells) in enumerate(rows):
        x0, y0 = (k % a.per) * W, 18 + (k // a.per) * (C + 14)
        d.text((x0 + 4, y0), f"{t}  c={plan[t]['c']} {plan[t]['frame']}", font=font, fill=(220, 220, 220))
        for i, q in enumerate(cells):
            if q is None:
                continue
            if a.tile:
                q = np.tile(q, (2, 2, 1))
            s = Image.fromarray(q)
            k2 = (C - 6) / max(s.size)
            s = s.resize((max(int(s.width * k2), 1), max(int(s.height * k2), 1)), Image.NEAREST if k2 >= 1 else Image.BOX)
            im.paste(s, (x0 + i * C, y0 + 14), s)
    im.save(a.out)
    print(a.out, im.size, len(rows), "textures")
    return 0


if __name__ == "__main__":
    sys.exit(main())
