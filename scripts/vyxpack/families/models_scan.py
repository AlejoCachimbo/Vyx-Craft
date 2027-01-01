#!/usr/bin/env python3
"""Finds out which rectangles of a model sheet are the faces of its boxes, and writes them to models_faces.json.

The boxes come from three places: the code of the mods (texOffs and addBox in their class files), their geo.json files and their
block models. Every model of a mod is tried on every sheet of that mod, and the one that fits the picture best wins.
Run it again after a mod update: uv run -q --with pillow --with numpy --with scipy python -W ignore -m scripts.vyxpack.families.models_scan
"""
from __future__ import annotations

import io
import json
import re
import struct
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

from scripts.pixlli import pixlli_engine as eng
from scripts.vyxpack import build
from scripts.vyxpack.families.models_layout import FACES, KNOWN, box, fit, known_for

WIDE = {0x10: 1, 0x11: 2, 0x12: 1, 0x13: 2, 0x14: 2, 0x84: 2, 0xa8: 2, 0xa9: 1, 0xb2: 2, 0xb3: 2, 0xb4: 2, 0xb5: 2, 0xb6: 2, 0xb7: 2, 0xb8: 2, 0xb9: 4, 0xba: 4,
        0xbb: 2, 0xbc: 1, 0xbd: 2, 0xc0: 2, 0xc1: 2, 0xc5: 3, 0xc6: 2, 0xc7: 2, 0xc8: 4, 0xc9: 4}
WIDE |= {k: 1 for k in (*range(0x15, 0x1a), *range(0x36, 0x3b))} | {k: 2 for k in range(0x99, 0xa8)}
NUMBERS = re.compile(r"\[*(?:L[^;]+;|[BCDFIJSZ])")


def pool_of(d: bytes):
    """The constants of a class file, and where they end."""
    n, p, pool = struct.unpack(">H", d[8:10])[0], 10, {}
    i = 1
    while i < n:
        t = d[p]
        if t == 1:
            k = struct.unpack(">H", d[p + 1:p + 3])[0]
            pool[i], p = d[p + 3:p + 3 + k].decode("utf8", "replace"), p + 3 + k
        elif t in (3, 4):
            pool[i], p = struct.unpack(">i" if t == 3 else ">f", d[p + 1:p + 5])[0], p + 5
        elif t in (5, 6):
            pool[i], p, i = struct.unpack(">q" if t == 5 else ">d", d[p + 1:p + 9])[0], p + 9, i + 1
        elif t in (7, 8, 16, 19, 20):
            pool[i], p = ("ref", struct.unpack(">H", d[p + 1:p + 3])[0]), p + 3
        elif t == 15:
            p += 4
        else:
            pool[i], p = ("pair", *struct.unpack(">HH", d[p + 1:p + 5])), p + 5
        i += 1
    return pool, p


def methods(d: bytes):
    """(name, code) of every method."""
    pool, p = pool_of(d)
    p += 6
    p += 2 + 2 * struct.unpack(">H", d[p:p + 2])[0]
    for what in ("field", "method"):
        count = struct.unpack(">H", d[p:p + 2])[0]
        p += 2
        for _ in range(count):
            _, name, _, attrs = struct.unpack(">HHHH", d[p:p + 8])
            p += 8
            for _ in range(attrs):
                a, size = struct.unpack(">HI", d[p:p + 6])
                if what == "method" and pool.get(a) == "Code":
                    yield pool, pool[name], d[p + 14:p + 14 + struct.unpack(">I", d[p + 10:p + 14])[0]]
                p += 6 + size


def boxes_of(pool, code: bytes):
    """([(u, v, w, h, d)], (sheet width, height) or None, whether the plain body of a player belongs to it) built by one method."""
    st, at, out, size, human, p = [], (0, 0), [], None, False, 0
    while p < len(code):
        o = code[p]
        if o in (0xaa, 0xab):  # a switch: no model code
            break
        if o == 0xc4:
            p += 6 if code[p + 1] == 0x84 else 4
            continue
        n = WIDE.get(o, 0)
        arg = code[p + 1:p + 1 + n]
        p += 1 + n
        if 0x02 <= o <= 0x08:
            st.append(o - 3)
        elif 0x0b <= o <= 0x0d:
            st.append(o - 0x0b)
        elif o == 0x10:
            st.append(struct.unpack(">b", arg)[0])
        elif o == 0x11:
            st.append(struct.unpack(">h", arg)[0])
        elif o in (0x12, 0x13):
            v = pool.get(arg[0] if o == 0x12 else struct.unpack(">H", arg)[0])
            if isinstance(v, (int, float)):
                st.append(v)
        elif o == 0x76 and st and st[-1] is not None:
            st[-1] = -st[-1]
        elif o in (0x15, 0x17, *range(0x1a, 0x1e), *range(0x22, 0x26)):
            st.append(None)
        elif o in (0x62, 0x66, 0x6a, 0x6e, 0x60, 0x64, 0x68, 0x6c) and len(st) > 1:  # sums of two numbers
            b, a = st.pop(), st.pop()
            k = {0x62: 0, 0x60: 0, 0x66: 1, 0x64: 1, 0x6a: 2, 0x68: 2}.get(o, 3)
            st.append(None if a is None or b is None or (k == 3 and not b) else (a + b, a - b, a * b, a / (b or 1))[k])
        elif o in (0xb6, 0xb7, 0xb8, 0xb9):
            ref = pool.get(struct.unpack(">H", arg[:2])[0])
            _, cls, nt = ref
            owner, (_, a, b) = pool[pool[cls][1]], pool[nt]
            name, desc = pool[a], pool[b]
            kinds = NUMBERS.findall(desc[1:desc.index(")")])
            want = sum(k in "BCDFIJSZ" for k in kinds)
            got = [st.pop() if st else None for _ in range(want)][::-1]
            if name == "texOffs" and want == 2:
                at = got
            elif name == "addBox" and want >= 6:
                u, v = got[6:8] if "String" in desc and want >= 8 else at
                if None not in (u, v, *got[3:6]):
                    out.append([u, v, *got[3:6]])
            elif name == "create" and owner.endswith("LayerDefinition") and want == 2 and None not in got:
                size = tuple(got)
            elif owner.endswith(("HumanoidModel", "PlayerModel", "HumanoidArmorModel")) and name.startswith("create"):
                human = True
            if desc[-1] in "FIDZ" and desc[-2] == ")":
                st.append(None)
    return out, size, human


def geo_faces(raw: bytes):
    """Models of a geo.json: (name, width, height, faces)."""
    try:
        q = json.loads(raw)
    except ValueError:
        return
    for g in q.get("minecraft:geometry", []) if isinstance(q, dict) else []:
        d, faces = g.get("description", {}), []
        for bone in g.get("bones", []):
            for c in bone.get("cubes", []):
                uv, s = c.get("uv"), c.get("size")
                if isinstance(uv, list) and s:
                    faces += box(*uv, *[int(a) for a in s])
                elif isinstance(uv, dict):
                    for f in uv.values():
                        (u, v), (a, b) = f.get("uv", (0, 0)), f.get("uv_size", (0, 0))
                        faces.append((min(v, v + b), min(u, u + a), abs(b), abs(a)))
        if faces:
            yield d.get("texture_width", 64), d.get("texture_height", 64), faces


def model_faces(name: str, models: dict[str, bytes]):
    """Faces by texture of a block model: {texture: [(y, x, h, w)]} in parts of 16."""
    chain, n = [], name
    while n in models and len(chain) < 9:
        try:
            chain.append(json.loads(models[n]))
        except ValueError:
            break
        n = chain[-1].get("parent", "") if isinstance(chain[-1], dict) else ""
        n = n if ":" in n else "minecraft:" + n
    names, out = {}, defaultdict(list)
    for q in reversed(chain):
        if isinstance(q.get("textures"), dict):
            names |= q["textures"]
    parts = next((q["elements"] for q in chain if isinstance(q.get("elements"), list)), [])
    for e in parts:
        a, b = e.get("from", [0] * 3), e.get("to", [16] * 3)
        for side, f in e.get("faces", {}).items():
            uv = f.get("uv") or {"up": (a[0], a[2], b[0], b[2]), "down": (a[0], a[2], b[0], b[2])}.get(
                side, (a[0], 16 - b[1], b[0], 16 - a[1]) if side in ("north", "south") else (a[2], 16 - b[1], b[2], 16 - a[1]))
            t = f.get("texture", "")
            for _ in range(6):
                t = names.get(t[1:], "") if isinstance(t, str) and t.startswith("#") else t
            if isinstance(t, str) and t:
                u0, v0, u1, v1 = uv
                out[t if ":" in t else "minecraft:" + t].append((min(v0, v1), min(u0, u1), abs(v1 - v0), abs(u1 - u0)))
    return out


def read_jars():
    """Per jar: layouts [(width, height, faces)]; and the faces that block models take from each texture."""
    layouts, models = defaultdict(list), {}

    def walk(z, label):
        for n in z.namelist():
            if n.endswith(".jar"):
                walk(zipfile.ZipFile(io.BytesIO(z.read(n))), label)
            elif n.endswith(".class"):
                d = z.read(n)
                if b"texOffs" not in d:
                    continue
                loose = []
                for pool, _, code in methods(d):
                    b, size, human = boxes_of(pool, code)
                    f = [q for a in b for q in box(*a)]
                    if size and (f or human):
                        layouts[label].append((*size, f))
                        if human:
                            layouts[label].append((*size, f + KNOWN["armor"][2]))
                    loose += f
                if loose:
                    layouts[label].append((0, 0, loose))
            elif re.match(r"assets/.*geo.*\.json$", n):
                layouts[label] += geo_faces(z.read(n))
            elif m := re.match(r"assets/([^/]+)/models/(.+)\.json$", n):
                models[f"{m[1]}:{m[2]}"] = z.read(n)

    for jar in sorted(Path(eng.MODS_DIR).glob("*.jar")):
        walk(zipfile.ZipFile(jar), jar.name)
    used = defaultdict(list)
    for n in models:
        for t, f in model_faces(n, models).items():
            used[t] += f
    return layouts, used


def main() -> int:
    textures, plan = build.load()
    layouts, used = read_jars()
    out, by = {}, defaultdict(list)
    for t, p in plan.items():
        if p["family"] != "models":
            continue
        fw, fh = p["frame"]
        if max(fw, fh) <= 16 or re.search(r"alchemyarrays|:module/|_symbol$|:(special|font|render)/|portal|dragon$", t):  # not boxes
            continue
        rgba = np.array(Image.open(io.BytesIO(textures[t][0])).convert("RGBA"))[:fh, :fw]
        mark, best = known_for(t, rgba)
        tries = layouts[p["jar"]] + list(KNOWN.values()) + [(16, 16, used.get(t, []))]
        for w, h, f in tries:
            q, faces = fit(rgba, w or fw, h or fh, f)
            if q > mark:
                mark, best = q, [fw / (w or fw), *faces]
        kind = "none" if not best or mark < 0.3 else "known" if isinstance(best, str) else "found"
        out[t] = best if kind != "none" else []
        by[kind].append((t, round(mark, 2)))
    FACES.write_text("{\n" + ",\n".join(f"{json.dumps(t)}: {json.dumps(f, separators=(',', ':'))}" for t, f in sorted(out.items())) + "\n}\n")
    print({k: len(v) for k, v in by.items()}, FACES.stat().st_size)
    Path(sys.argv[1] if len(sys.argv) > 1 else "/dev/null").write_text("\n".join(map(str, by["none"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
