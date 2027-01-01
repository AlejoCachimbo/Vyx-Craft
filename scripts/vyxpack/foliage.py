#!/usr/bin/env python3
"""Writes our own block models for bushy leaves and grass into static/. The same mods always give the same files.

Leaves keep their cube and get leaning leaf planes, one on each side but the bottom. A plane leans around a line on its side of the cube, so one
edge sticks out by 4 or 5 pixels. It is not drawn when a full block covers that side ("cullface"; the mod MoreCulling also hides it between leaves).
  leaves of the game   the block state picks one of 3 models and 4 turns by chance; the item keeps the plain cube
  leaves of mods       only where the model is nothing but a cube with one texture: the model FILE is replaced, so block states stay as they are,
                       and the item, if it points at the block, gets the plain cube as its own model
  short grass, fern    two smaller leaning planes next to the cross

uv run -q --with pillow --with numpy --with scipy python -m scripts.vyxpack.foliage
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import zlib
from pathlib import Path

from scripts.pixlli import pixlli_engine as eng
from scripts.pixlli import refresh_gear_and_parts as old

OUT = Path(__file__).parent / "static/assets"
LEAVES = "oak spruce birch jungle acacia dark_oak mangrove cherry azalea flowering_azalea".split()
SIDES = ("up", "north", "south", "west", "east")
BACK = {"up": "down", "north": "south", "south": "north", "west": "east", "east": "west"}
# side: (width, height, shift along the side, shift up, out, axis, angle): three sets, so that no two neighbors look the same
SETS = (
    {"up": (13, 14, -1, 1, 1.3, "x", 22.5), "north": (14, 12, 1, -1, 1.5, "x", 22.5), "south": (12, 14, -2, 1, 1.2, "y", -22.5),
     "west": (13, 13, 1, 1, 1.4, "y", 22.5), "east": (14, 12, -1, -2, 1.3, "z", 22.5)},
    {"up": (14, 12, 1, -1, 1.2, "z", -22.5), "north": (12, 14, 2, 1, 1.4, "y", 22.5), "south": (14, 12, 1, 2, 1.5, "x", -22.5),
     "west": (12, 13, -2, -1, 1.3, "z", -22.5), "east": (13, 14, 1, 1, 1.2, "y", -22.5)},
    {"up": (12, 13, 2, 1, 1.1, "x", -45), "north": (13, 13, -1, 1, 1.3, "x", -22.5), "south": (13, 12, 1, -2, 1.4, "y", 22.5),
     "west": (14, 12, 1, 2, 1.2, "z", 22.5), "east": (12, 14, 2, 0, 1.5, "y", 22.5)},
)
PLAIN = {"minecraft:block/leaves": True, "minecraft:block/cube_all": False}  # parent -> tinted


def plane(side: str, shape: tuple, tinted: bool) -> dict:
    """One leaf plane that leans around the middle of its side of the cube. Its texture is a cut of the leaf texture at the normal scale."""
    w, h, u, v, out, axis, angle = shape
    a0, a1, b0, b1 = 8 + u - w / 2, 8 + u + w / 2, 8 + v - h / 2, 8 + v + h / 2
    at = 16 + out if side in ("up", "south", "east") else -out
    place = {"up": lambda a, b: [a, at, b], "north": lambda a, b: [a, b, at], "south": lambda a, b: [a, b, at],
             "west": lambda a, b: [at, b, a], "east": lambda a, b: [at, b, a]}[side]
    x = (8 - w / 2, 8 - h / 2)
    uv = [x[0], x[1], x[0] + w, x[1] + h]
    face = {"uv": uv, "texture": "#all", **({"tintindex": 0} if tinted else {}), "cullface": side}
    return {"from": place(a0, b0), "to": place(a1, b1), "rotation": {"origin": place(8 + u, 8 + v), "axis": axis, "angle": angle}, "faces": {side: face, BACK[side]: face}}


def bush(shapes: dict, tinted: bool) -> dict:
    tint = {"tintindex": 0} if tinted else {}
    cube = {"from": [0, 0, 0], "to": [16, 16, 16],
            "faces": {s: {"uv": [0, 0, 16, 16], "texture": "#all", **tint, "cullface": s} for s in ("down", "up", "north", "south", "west", "east")}}
    return {"parent": "minecraft:block/block", "textures": {"particle": "#all"}, "elements": [cube] + [plane(s, shapes[s], tinted) for s in SIDES]}


def blade(a: list, b: list, origin: list, axis: str, angle: float, uv: list, texture: str, **more) -> dict:
    side = ("north", "south") if a[2] == b[2] else ("west", "east")
    face = {"uv": uv, "texture": texture, "tintindex": 0, **more}
    return {"from": a, "to": b, "rotation": {"origin": origin, "axis": axis, "angle": angle}, "shade": False, "faces": {s: face for s in side}}


def tall(kind: int) -> dict:
    """The cross of a plant, and two leaning planes that show the middle of the same picture."""
    cross = [{"from": [0.8, 0, 8], "to": [15.2, 16, 8]}, {"from": [8, 0, 0.8], "to": [8, 16, 15.2]}]
    for e, sides in zip(cross, (("north", "south"), ("west", "east"))):
        e.update(rotation={"origin": [8, 8, 8], "axis": "y", "angle": 45, "rescale": True}, shade=False,
                 faces={s: {"uv": [0, 0, 16, 16], "texture": "#cross", "tintindex": 0} for s in sides})
    s = (-1, 1)[kind]
    more = [blade([2, 0, 8 + 3 * s], [14, 12, 8 + 3 * s], [8, 0, 8 + 3 * s], "x", 22.5 * s, [2, 4, 14, 16], "#cross"),
            blade([8 - 3 * s, 0, 3], [8 - 3 * s, 11, 13], [8 - 3 * s, 0, 8], "z", 22.5 * s, [3, 5, 13, 16], "#cross")]
    return {"ambientocclusion": False, "textures": {"particle": "#cross"}, "elements": cross + more}


def path(name: str, kind: str = "models") -> Path:
    ns, rel = name.split(":", 1)
    return OUT / ns / kind / f"{rel}.json"


def write(p: Path, data: dict) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=1) + "\n")


def plain_leaves(a: old.Assets, model: str) -> bool:
    """Whether a model is nothing but a cube of leaves with one texture."""
    j = a.models.get(model, {})
    textures = {k: old.full(v) for k, v in (j.get("textures") or {}).items()}
    return (old.full(str(j.get("parent", ""))) in PLAIN and set(j) <= {"parent", "textures", "render_type", "ambientocclusion"}
            and set(textures) <= {"all", "particle"} and textures.get("all") in a.png)


def main() -> int:
    a = old.Assets(Path(eng.MODS_DIR))
    for p in [*OUT.glob("*/models"), *OUT.glob("*/blockstates")]:  # all models in static/ come from here
        shutil.rmtree(p)
    for i, shapes in enumerate(SETS):
        write(path(f"minecraft:block/vyx/bush_tinted_{i}"), bush(shapes, True))
        write(path(f"minecraft:block/vyx/bush_{i}"), bush(shapes, False))
    for n in LEAVES:
        name = f"minecraft:block/{n}_leaves"
        assert plain_leaves(a, name) and list(a.states[f"minecraft:{n}_leaves"]["variants"]) == [""], name
        kind = "bush_tinted" if PLAIN[old.full(a.models[name]["parent"])] else "bush"
        for i in range(len(SETS)):
            write(path(f"minecraft:block/vyx/{n}_leaves_{i}"), {"parent": f"minecraft:block/vyx/{kind}_{i}", "textures": {"all": name}})
        turns = [{"model": f"minecraft:block/vyx/{n}_leaves_{i}", **({"y": y} if y else {}), "uvlock": True} for i in range(len(SETS)) for y in (0, 90, 180, 270)]
        write(path(f"minecraft:{n}_leaves", "blockstates"), {"variants": {"": turns}})
    for i in range(2):
        write(path(f"minecraft:block/vyx/tall_{i}"), tall(i))
        for n in ("short_grass", "fern"):
            write(path(f"minecraft:block/vyx/{n}_{i}"), {"parent": f"minecraft:block/vyx/tall_{i}", "textures": {"cross": f"minecraft:block/{n}"}})
    for n in ("short_grass", "fern"):
        assert list(a.states[f"minecraft:{n}"]["variants"]) == [""]
        write(path(f"minecraft:{n}", "blockstates"), {"variants": {"": [{"model": f"minecraft:block/vyx/{n}_{i}"} for i in range(2)]}})

    # leaves of mods
    users: dict[str, set[str]] = {}
    for m, j in a.models.items():
        if "parent" in j:
            users.setdefault(old.full(str(j["parent"])), set()).add(m)
    done, left = [], []
    for s, state in sorted(a.states.items()):
        if s.startswith("minecraft:") or not re.search(r"(^|_)leaves(_|$)", s.split(":")[1]):
            continue
        models = sorted({old.full(v["model"]) for d in old.dicts(state.get("variants", {})) for v in [d] if "model" in d})
        for m in models or [""]:
            items = {u for u in users.get(m, ()) if u.split(":")[1].startswith("item/")}
            other = users.get(m, set()) - items
            if "multipart" in state or not plain_leaves(a, m) or m.startswith("minecraft:") or other:
                why = "drawn in several parts" if "multipart" in state else f"{m} is also used by {sorted(other)[:2]}" if other else f"{m} is not a plain cube"
                left.append(f"{s}: {why}")
                continue
            j = a.models[m]
            kind = "bush_tinted" if PLAIN[old.full(j["parent"])] else "bush"
            write(path(m), {**j, "parent": f"minecraft:block/vyx/{kind}_{zlib.crc32(m.encode()) % len(SETS)}"})
            for u in sorted(items):  # in the hand and in the bag the plain cube, as before
                write(path(u), {**j, **{k: v for k, v in a.models[u].items() if k not in ("parent", "textures")}, "textures": {**j["textures"], **a.models[u].get("textures", {})}})
            done.append(m)
    print(f"{len(LEAVES)} leaves of the game and {len(done)} of mods are bushy; {len(left)} were left alone:")
    print("\n".join(left))
    return check(a)


def check(a: old.Assets) -> int:
    """Every file parses, every model, parent and texture it names exists, and the numbers are ones the game takes."""
    bad, files = [], sorted(OUT.rglob("*.json"))
    have = {f"{p.relative_to(OUT).parts[0]}:{Path(*p.relative_to(OUT).parts[2:]).with_suffix('').as_posix()}": json.loads(p.read_text()) for p in files if "models" in p.parts}
    models = {**a.models, **have}
    for p in files:
        for d in old.dicts(json.loads(p.read_text())):
            if "model" in d and old.full(d["model"]) not in models:
                bad.append(f"{p}: no model {d['model']}")
            if "parent" in d and old.full(d["parent"]) not in models:
                bad.append(f"{p}: no parent {d['parent']}")
            for t in (d.get("textures") or {}).values():
                if not t.startswith("#") and old.full(t) not in a.png:
                    bad.append(f"{p}: no texture {t}")
            for e in d.get("elements", ()):
                r = e.get("rotation", {"angle": 0})
                if abs(r["angle"]) not in (0, 22.5, 45) or not all(-16 <= x <= 32 for x in e["from"] + e["to"]) or any(x > y for x, y in zip(e["from"], e["to"])):
                    bad.append(f"{p}: element {e['from']} {e['to']} {r}")
                if any(not 0 <= x <= 16 for f in e["faces"].values() for x in f.get("uv", ())):
                    bad.append(f"{p}: uv")
    print(f"{len(files)} files, {len(bad)} faults")
    print("\n".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
