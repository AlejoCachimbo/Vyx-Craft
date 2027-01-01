#!/usr/bin/env python3
"""Draws textures and puts a pack together.

  draw      python -m scripts.vyxpack.build draw --grid 32 --family terrain [--match REGEX] [--workers 3]
            writes ~/.cache/vyxpack/out/<grid>/<family>.zip (with --match: <family>.part.zip) and prints every fault it finds
  pack      python -m scripts.vyxpack.build pack --grid 32 --out <dir>
            writes one resource pack per family: Vyx-Craft-Textures-32x-Terrain.zip and so on

Run with: uv run -q --with pillow --with numpy --with scipy python -m scripts.vyxpack.build ...
"""
from __future__ import annotations

import argparse
import importlib
import io
import json
import os
import pickle
import re
import sys
import time
import traceback
import zipfile
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from scripts.pixlli import pixlli_engine as eng  # noqa: E402
from scripts.vyxpack.family import Tex  # noqa: E402
from scripts.vyxpack.plan import CACHE, FAMILIES, PLAN, TEXTURES, picture  # noqa: E402

MAX_MAP_FRAMES = 24  # longer animations share one normal and one material map, or they would fill the memory
STAMP = (2026, 1, 1, 0, 0, 0)  # fixed, so the same textures always give the same file
PACKS = {  # family: (name of the pack, what it says, the texture on its icon)
    "terrain": ("Terrain", "Stone, soil, sand, ores, crystals", "block/diamond_ore"),
    "built": ("Building-Blocks", "Bricks, wood, metal, glass, cloth", "block/bricks"),
    "plants": ("Plants", "3D leaves, flowers, crops, fluids", "block/poppy"),
    "machines": ("Machines", "Work stations, machines, furniture", "block/furnace_front"),
    "items": ("Items", "Tools, weapons, food, materials", "item/diamond_sword"),
    "models": ("Chests-Armor-Models", "Chests, beds, signs, worn armor", "entity/shield_base"),
}
ROOT = Path(__file__).resolve().parents[2]


def load() -> tuple[dict, dict]:
    return pickle.loads(TEXTURES.read_bytes()), json.loads(PLAN.read_text())


def make(t: str, p: dict, data: bytes, raw: bytes | None, grid: int) -> Tex:
    return Tex(t, picture(data), eng._parse_meta(raw) if raw else None, grid, p["c"], p["spec"])


def draw(t: Tex, family: str):
    """(color, normal, material) from the family's module. Every module has render(t)."""
    maps = importlib.import_module(f"scripts.vyxpack.families.{family}").render(t)
    return (keep_white(t, maps[0]), *maps[1:]) if family == "items" else maps


def keep_white(t: Tex, color: np.ndarray) -> np.ndarray:
    """The shading of the item style makes white things (milk, bone, space suits) grey. This gives the light back."""
    solid, on = t.rgba[..., 3] > 8, color[..., 3] > 8
    if not solid.any() or not on.any():
        return color
    before, now = t.rgba[solid][:, :3].mean(), color[on][:, :3].mean()
    if before < 165 or before - now < 16:
        return color
    out = color.astype(float)
    out[..., :3] *= (before - 12) / now
    return np.minimum(out + 0.5, 255).astype(np.uint8)


def encode(a: np.ndarray) -> bytes:
    buf = io.BytesIO()
    Image.fromarray(a[..., :3] if (a[..., 3] == 255).all() else a).save(buf, "PNG", optimize=True)
    return buf.getvalue()


def slim(normal: np.ndarray, spec: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Rounds values nobody can see the difference of. This makes the files a quarter smaller."""
    n, s = normal.astype(int), spec.copy()
    xy = 128 + np.fix((n[..., :2] - 128) / 2).astype(int) * 2
    z = np.minimum((n[..., 2:3] + 2) // 4 * 4, 255)
    up = np.where(n[..., 3:] == 255, 255, n[..., 3:] // 2 * 2)
    s[..., 0] = np.minimum((spec[..., 0].astype(int) + 2) // 5 * 5, 250)
    return np.concatenate([xy, z, up], 2).astype(np.uint8), s


def deepen(normal: np.ndarray, holes: bool) -> np.ndarray:
    """Height map for parallax. Shaders like Eclipse light torch-lit rooms without the normal map, so there only
    the depth makes relief visible. Small steps grow 3.6 times, deep joints less, down to 35% of the full range."""
    d = 255.0 - normal[..., 3]
    top, curve = (45, 25) if holes else (90, 25)  # a hole seen from the side must not eat the edge around it
    out = normal.copy()
    out[..., 3] = np.round(255 - top * (1 - np.exp(-d / curve)))
    return out


def faults(t: Tex, maps, family: str) -> list[str]:
    """What is wrong with a finished texture, in words."""
    a, n, s = maps
    h, w = t.rgba.shape[:2]
    out = []
    for q, name in zip(maps, ("color", "normal", "material")):
        if q.shape != (h * t.c, w * t.c, 4) or q.dtype != np.uint8:
            return [f"{name} map is {q.shape} {q.dtype}, not {(h * t.c, w * t.c, 4)} uint8"]
    solid = t.rgba[..., 3] > 8
    on = a[..., 3].reshape(h, t.c, w, t.c).mean((1, 3)) / 255
    if solid.any():
        gone = (solid & (on < 0.02) & (t.rgba[..., 3] > 60)).sum() / solid.sum()
        if gone > 0.06:
            out.append(f"{gone:.0%} of the drawing is gone")
        if solid.all() and (a[..., 3] < t.rgba[..., 3].min()).any():
            out.append("holes in a full face")
        before = t.rgba[solid][:, :3].mean(0)
        drawn = a[a[..., 3] > 8]
        if len(drawn):
            off = np.abs(drawn[:, :3].mean(0) - before).max()
            if off > (46 if family == "items" else 22):  # the item style has strong contrast
                out.append(f"mean color is off by {off:.0f} levels")
        x, y = n[..., 0] / 127.5 - 1, n[..., 1] / 127.5 - 1
        flat = a[..., 3] > 8
        if (x * x + y * y)[flat].max() > 1.0:
            out.append("normal map points below the surface")
        if flat.sum() > 64 and abs(float(x[flat].mean())) + abs(float(y[flat].mean())) > 0.25:
            out.append("normal map leans to one side")
    if (s[..., 0] == 255).any():
        out.append("smoothness 255 is not allowed in LabPBR")
    return out


def files_of(t: Tex, maps, frame: list[int], animated: bool, family: str) -> dict[str, bytes]:
    base = f"assets/{t.ns}/textures/{t.path}"
    fh, fw = frame[1] * t.c, frame[0] * t.c
    color, normal, spec = maps
    if family not in ("items", "plants"):  # shaders use no parallax on things in the hand
        normal = deepen(normal, bool((t.rgba[..., 3] < 128).any()))
    if family != "items":
        normal = normal.copy()
        normal[spec[..., 3] < 255, 2] = 255  # what glows is not shaded
    normal, spec = slim(normal, spec)
    one = animated and (normal.shape[0] // fh) * (normal.shape[1] // fw) > MAX_MAP_FRAMES
    if one:
        normal, spec = normal[:fh, :fw], spec[:fh, :fw]
    out = {base + ".png": encode(color), base + "_n.png": encode(normal), base + "_s.png": encode(spec)}
    if t.meta is not None:
        meta = json.loads(json.dumps(t.meta))
        anim = meta.get("animation")
        if isinstance(anim, dict):
            for k in ("width", "height"):
                if k in anim:
                    anim[k] = anim[k] * t.c
        raw = json.dumps(meta).encode()
        out[base + ".png.mcmeta"] = raw
        if isinstance(anim, dict) and not one:
            out[base + "_n.png.mcmeta"] = out[base + "_s.png.mcmeta"] = json.dumps({"animation": anim}).encode()
    return out


def work(job):
    t, p, data, raw, grid = job
    try:
        tex = make(t, p, data, raw, grid)
        maps = draw(tex, p["family"])
        return t, files_of(tex, maps, p["frame"], p["animated"], p["family"]), faults(tex, maps, p["family"])
    except Exception:
        return t, {}, ["ERROR " + traceback.format_exc(limit=-3)]


def put(z: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(name, STAMP)
    info.compress_type = zipfile.ZIP_STORED if name.endswith(".png") else zipfile.ZIP_DEFLATED
    z.writestr(info, data)


def cmd_draw(a) -> int:
    textures, plan = load()
    jobs = [(t, p, *textures[t], a.grid) for t, p in plan.items() if p["family"] == a.family and (not a.match or re.search(a.match, t))]
    out = CACHE / "out" / str(a.grid) / (a.family + (".part.zip" if a.match else ".zip"))
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(f".{os.getpid()}.tmp")
    start, bad = time.time(), []
    with zipfile.ZipFile(tmp, "w") as z, ProcessPoolExecutor(a.workers, mp_context=get_context("spawn")) as ex:
        for t, files, wrong in ex.map(work, jobs, chunksize=8):
            for n, d in files.items():
                put(z, n, d)
            if wrong:
                bad.append((t, wrong))
    os.replace(tmp, out)
    for t, wrong in bad[:a.show]:
        print(t, "|", "; ".join(wrong))
    print(f"{a.family} on the {a.grid} grid: {len(jobs)} textures, {len(bad)} with faults, {time.time() - start:.0f} s, {out} {out.stat().st_size / 1e6:.0f} MB")
    return 1 if bad else 0


def icon(z: zipfile.ZipFile, name: str) -> bytes:
    """One texture of the pack itself."""
    im = Image.open(io.BytesIO(z.read(f"assets/minecraft/textures/{name}.png"))).convert("RGBA")
    im = im.crop((0, 0, min(im.size), min(im.size)))
    buf = io.BytesIO()
    im.resize((128, 128), Image.NEAREST).save(buf, "PNG")
    return buf.getvalue()


def cmd_pack(a) -> int:
    _, plan = load()
    a.out.mkdir(parents=True, exist_ok=True)
    done, total = set(), 0
    static = Path(__file__).parent / "static"  # models and other files that are not drawn
    for f, (name, what, face) in PACKS.items():
        target = a.out / f"Vyx-Craft-Textures-{a.grid}x-{name}.zip"
        tmp = target.with_suffix(".tmp")
        meta = {"pack": {"pack_format": 34, "supported_formats": {"min_inclusive": 34, "max_inclusive": 99},
                         "description": f"\u00a7b\u00a7lVyx-Craft {a.grid}x \u00a7f{name.replace('-', ' ')}\n\u00a77{what}"}}
        with zipfile.ZipFile(CACHE / "out" / str(a.grid) / f"{f}.zip") as part, zipfile.ZipFile(tmp, "w") as z:
            put(z, "pack.mcmeta", (json.dumps(meta, indent=2) + "\n").encode())
            put(z, "pack.png", icon(part, face))
            # Without this file shaders do not know that the maps are LabPBR and ignore glow, skin light and wetness.
            put(z, "assets/minecraft/optifine/texture.properties", b"format=lab-pbr/1.3\n")
            for n in part.namelist():
                if n in done:
                    raise SystemExit(f"{n} is in two families")
                done.add(n)
                put(z, n, part.read(n))
            if f == "plants":
                for extra in sorted(static.rglob("*")):
                    if extra.is_file():
                        put(z, extra.relative_to(static).as_posix(), extra.read_bytes())
        with zipfile.ZipFile(tmp) as z:
            if z.testzip():
                raise SystemExit(f"damaged zip: {tmp}")
        os.replace(tmp, target)
        total += target.stat().st_size
        print(f"{target.name}: {target.stat().st_size / 1e6:.0f} MB")
    missing = [t for t in plan if "assets/{}/textures/{}.png".format(*t.split(":", 1)) not in done]
    extra = [n for n in done if n.endswith(".png") and not n.endswith(("_n.png", "_s.png")) and "{}:{}".format(*re.match(r"assets/([^/]+)/textures/(.+)\.png$", n).groups()) not in plan]
    print(f"{a.grid} grid: {len(plan) - len(missing)} of {len(plan)} textures, {len(extra)} that are not in the plan, {total / 1e6:.0f} MB")
    if missing:
        print("missing, for example", missing[:8])
    return 1 if missing or extra else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("draw")
    d.add_argument("--family", choices=FAMILIES, required=True)
    d.add_argument("--match")
    d.add_argument("--workers", type=int, default=3)
    d.add_argument("--show", type=int, default=40)
    k = sub.add_parser("pack")
    k.add_argument("--out", type=Path, required=True)
    for s in (d, k):
        s.add_argument("--grid", type=int, choices=(16, 32), required=True)
    a = ap.parse_args()
    return cmd_draw(a) if a.cmd == "draw" else cmd_pack(a)


if __name__ == "__main__":
    sys.exit(main())
