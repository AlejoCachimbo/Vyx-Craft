#!/usr/bin/env python3
"""Redraw tools and weapons (64x) and moving block parts (128x) and put them into the master pack.

  gear    every tool and weapon (sprites, pulling and charged frames, Silent Gear layers, 3D sheets): smooth_gear.py
  moving  block textures that rotate, slide or play an animation: pixlli_engine at 128x, without the light that is
          painted on the top left of each tile, because that light would turn with the part
  parts   sheets of chests, reactors, altars and other block models that sit outside textures/block
Left out: half-built items (track_incomplete, incomplete_*), creative-only blocks and unused "old" or "test" art.

items.json and block entities.json are dumps from a running server: every item as id|size|damage|food|tool|attributes|
use animation|kind|tags, and every block that has a block entity as id|render shape.
Run it after build_resourcepack.py and pick_textures.py. It can run again on a master it already changed.

Writes hires.txt (textures split_resourcepack.py must not shrink) and updates keep.txt.
Usage: uv run --with pillow --with numpy --with scipy python scripts/pixlli/refresh_gear_and_parts.py \
         <master.zip> <new master.zip> <items.json> <block entities.json> <mods dir> [--only gear|moving|parts] [--stage DIR]
"""
from __future__ import annotations

import argparse
import importlib
import io
import json
import math
import re
import shutil
import sys
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.pixlli import pixlli_engine as eng  # noqa: E402
from scripts.pixlli import smooth_gear  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
GEAR_RES = 64
MOVING_RES = 128
# Longest side of a sheet that holds several faces. All sheets at 128 pixels per block would not fit in the game's
# one big texture sheet (16384x16384 = 268 megapixels), so only the Neo Vitae altars and forges get 512.
MAX_SHEET = 256
MAX_SHEET_BIG = 512
MAX_MAP_FRAMES = 24  # longer animations share one normal and one material map, or they would fill the memory

HALF_BUILT = re.compile(
    r"(track_incomplete|(^|[/_])incomplete_|unfinished|unprocessed|[/_]creative(_|$)|(^|/)creative_|hat_test|_old$|(^|/)example_|placeholder)")
TOOL = re.compile(
    r"(sword|blade|dagger|katana|rapier|sabre|saber|scythe|spear|lance|halberd|glaive|mace|hammer|axe|shovel|hoe|paxel|bow"
    r"|trident|staff|wand|knife|club|flail|whip|claw|gauntlet|chakram|sai\b|claymore|cutlass|gun|rifle|pistol|musket|blunderbuss"
    r"|cannon|launcher|drill|chainsaw|wrench|sickle|excavator|mattock|shield|scepter|sceptre|rod|cleaver|machete|katar"
    r"|warglaive|boomerang|javelin|battle|tool|cutter|saw|shears|flint_and_steel|fishing|slingshot|arrow|bolt|quiver|fang|athame)", re.I)
NOT_TOOL = re.compile(
    r"(helmet|chestplate|leggings|boots|template|spawn_egg|bucket|_head$|broken_tool|rod_of_|curio|ring$|amulet|necklace|charm$|_book"
    r"|banner|schematic|cooked|arrow_sign|blueprint|_mold|cast$|incomplete|gun_ammo|dark_charge|toolupgrade|tablet_|salve|_focus$|^focus_"
    r"|orb|blasting|catalyst|_tier|frozen_clock|shifting_star|staff_core|_rod_core|fishing_reel|hook$|spoon$|_seal|sigil|filter|ammo"
    r"|dust|upgrade|part$|_parts$|fragment|shard|ingot|nugget|creative)")
TOOL_TAGS = re.compile(
    r" (c:tools(/|\b)|c:weapons|minecraft:(swords|axes|pickaxes|shovels|hoes|enchantable/(weapon|bow|crossbow|trident|mace|sword"
    r"|sharp_weapon|mining))|c:ranged_weapon|c:melee_weapon|c:mining_tool)")
WORN_TAGS = re.compile(r"(c:armors|_armor|enchantable/(armor|head|chest|leg|foot|equippable)|curios:|accessories:)")
FRAME_NAME = r"_(\w*_)?(pull\w*|\d+|overlay|handheld|gui|inventory|held|blocking|cast|charged|active|activated|arrow|loaded|standby|firework|blade|glow|string|broken|open|on|off|lit)$"

# Mods whose block models are mostly moving parts
KINETIC = set("""create aeronautics simulated createbigcannons createaddition neovitae createdieselgenerators createpropulsion
create_submarine create_radar trackwork createoreexcavation create_connected railways createcasing create_enchantment_industry
offroad aeroworks create_high_seas create_hypertube escalated mechanicals""".split())
# Used by code or by moving models, so pick_textures.py did not see them
KEEP_ALSO = re.compile(
    r"^(create:block/(vault/vault_\w+_(medium|large)|funnel_(open|closed)|indicator/\d)"
    r"|neovitae:block/(athanor_\w+_lit|\w+_(still|flowing))|railways:block/bogeys/standard/medium/shared/axis_top"
    r"|ae2:block/spatial_pylon/\w+|hexerei:block/(\w+_)?altar_top_connected|legendary_monsters:block/teleport_machine_(top|bottom|side))$")
NOT_MOVING = re.compile(
    r"(palettes|copycat|seat/|toolbox/|table_cloth|postbox|locometal|valve_handle/|_diagonal|casing(_\w+)?$|crate|vault|ladder|scaffold|girder"
    r"|placard|clipboard|bars|door|window|glass|smokestack|/track/|track_|_ore|raw_|_block$|bracket|encased_pipe|sheet)")
PARTS = re.compile(
    r"^(lootr:(chest|shulker)\w*|\w+:(entity|model)/(tiles/)?chest/.+|sophisticatedstorage:entity/shulker_box/.+"
    r"|goety:entity/arca/.+|goety_cataclysm:entity/fabricator/.+|twilightforest:entity/(casket|brazier)/.+"
    r"|eternal_starlight:entity/alloy_furnace/.+|forbidden_arcanus:entity/quantum_injector(_layer)?"
    r"|thaumaturge:(entity/(arcanebore|golembuilder|restable2|dioptra_side|decontable|obelisk\w*|research_inkwell)|misc/(gear_brass|frame_\w+))"
    r"|hexerei:entity/mixing_cauldron|createoreexcavation:entity/shaft|powah:model/tile/(reactor|energy_cable)\w*"
    r"|evilcraft:model/.+|immersiveengineering:entity/\w+/windmill|deeperdarker:entity/(anger|fear|sorrow)_pot|undergarden:entity/pot"
    r"|(apotheosis|apothic_enchanting):blocks/.+)$")


def full(s: str) -> str:
    return s if ":" in s else "minecraft:" + s


def dicts(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from dicts(v)
    elif isinstance(o, list):
        for v in o:
            yield from dicts(v)


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)


class Assets:
    """Original textures, models and block states of the game, every mod and our own scripts."""

    def __init__(self, mods: Path):
        self.png: dict[str, tuple[bytes, dict | None]] = {}
        self.models: dict[str, dict] = {}
        self.states: dict[str, dict] = {}
        self.obj: dict[str, str] = {}
        self._jar(zipfile.ZipFile(eng.VANILLA_JAR))
        for jar in sorted(mods.glob("*.jar")):
            self._jar(zipfile.ZipFile(jar))
        root = REPO / "kubejs/assets"
        for p in root.rglob("*"):
            ns, _, rel = p.relative_to(root).as_posix().partition("/")
            if p.suffix == ".json" and rel.startswith("models/"):
                self.models[f"{ns}:{rel[7:-5]}"] = json.loads(p.read_text())
            elif p.suffix == ".png" and rel.startswith("textures/"):
                meta = p.with_name(p.name + ".mcmeta")
                self.png[f"{ns}:{rel[9:-4]}"] = (p.read_bytes(), json.loads(meta.read_text()) if meta.exists() else None)

    def _jar(self, z: zipfile.ZipFile) -> None:
        names = set(z.namelist())
        for n in names:
            if n.endswith(".jar"):
                self._jar(zipfile.ZipFile(io.BytesIO(z.read(n))))
                continue
            if n.startswith("assets/") and n.endswith(".obj"):
                self.obj["{1}:{2}".format(*n.split("/", 2))] = z.read(n).decode("utf-8", "replace")
                continue
            m = re.match(r"assets/([^/]+)/(textures|models|blockstates)/(.+)\.(png|json)$", n)
            if not m:
                continue
            ns, kind, rel, ext = m.groups()
            if kind == "textures" and ext == "png":
                if re.search(r"_[ns]$", rel) and n[:-6] + ".png" in names or rel.startswith(("gui/", "particle/", "painting/")):
                    continue
                meta = eng._parse_meta(z.read(n + ".mcmeta")) if n + ".mcmeta" in names else None
                self.png[f"{ns}:{rel}"] = (z.read(n), meta)
            elif ext == "json" and kind != "textures":
                try:
                    data = json.loads(z.read(n).decode("utf-8-sig"), strict=False)
                except Exception:  # broken files in mods are ignored by the game too
                    continue
                if isinstance(data, dict):
                    (self.models if kind == "models" else self.states)[f"{ns}:{rel}"] = data

    def root(self, m, depth=0) -> str:
        j = self.models.get(m) if isinstance(m, str) else m
        if j is None:
            return str(m)
        if j.get("elements") or "obj" in str(j.get("loader", "")):
            return "ELEMENTS"
        if "parent" in j and depth < 12:
            return self.root(full(str(j["parent"])), depth + 1)
        return "OTHER"

    def item_textures(self, m: str, seen: set) -> set:
        """(texture, drawn as a sprite, sprites stacked with it) for a model and everything it points at."""
        out = set()
        if m in seen or m not in self.models:
            return out
        seen.add(m)
        for d in dicts(self.models[m]):
            t = d.get("textures")
            if isinstance(t, dict):
                r = self.root(d)
                sprite = r.endswith("builtin/generated") or r == "minecraft:item/generated"
                layers = tuple(sorted(full(v) for k, v in t.items() if isinstance(v, str) and k.startswith("layer") and full(v) in self.png))
                for k, v in t.items():
                    if isinstance(v, str) and full(v) in self.png:
                        out.add((full(v), sprite and k.startswith("layer") or k == "coating", layers if sprite and k != "coating" else ()))
            for v in d.values():
                if isinstance(v, str) and full(v) in self.models:
                    out |= self.item_textures(full(v), seen)
        return out

    def block_textures(self, m: str, memo: dict) -> set:
        if m in memo:
            return memo[m]
        memo[m] = out = set()
        for s in strings(self.models.get(m, {})):
            s = full(s)
            if s in self.png:
                out.add(s)
            if s in self.models and s != m:
                out |= self.block_textures(s, memo)
        return out


def frame_size(data: bytes, meta: dict | None) -> tuple[int, int]:
    try:
        w, h = Image.open(io.BytesIO(data)).size
    except OSError:  # a few mods ship a broken image; the game shows none either
        return 16, 16
    return eng._frame_layout(w, h, meta)[:2]


def densities(a: Assets) -> dict[str, float]:
    """Pixels each original texture has per 1/16 of a block on the models that use it (a plain 16x16 face has 1).

    A sheet that holds all sides of a machine needs more pixels than one face to look equally sharp.
    """
    found: dict[str, list[tuple[float, float]]] = defaultdict(list)
    sizes: dict[str, tuple[int, int]] = {}

    def size(t):
        if t not in sizes:
            sizes[t] = frame_size(*a.png[t])
        return sizes[t]

    def inherited(m, key, depth=0):
        j = a.models.get(m) or {}
        up = inherited(full(str(j["parent"])), key, depth + 1) if "parent" in j and depth < 12 else None
        if key == "elements":
            return j.get(key) or up
        own = j.get(key)
        return {**(up or {}), **{k: v for k, v in own.items() if isinstance(v, str)}} if isinstance(own, dict) else up

    def resolve(ref, names):
        for _ in range(8):
            if not ref.startswith("#"):
                break
            ref = names.get(ref[1:], "")
        return full(ref) if ref and full(ref) in a.png else None

    for m, j in a.models.items():
        names = inherited(m, "textures") or {}
        for e in inherited(m, "elements") or []:
            try:
                sx, sy, sz = (abs(q - p) for p, q in zip(e["from"], e["to"]))
                faces = e.get("faces", {}).items()
            except (KeyError, TypeError, ValueError):
                continue
            for side, face in faces:
                uv, t = face.get("uv"), resolve(str(face.get("texture", "")), names)
                if not uv or not t:
                    continue
                w, h = (sx, sy) if side in ("north", "south") else (sz, sy) if side in ("east", "west") else (sx, sz)
                if face.get("rotation", 0) % 180:
                    w, h = h, w
                for u, length, px in ((abs(uv[2] - uv[0]), w, size(t)[0]), (abs(uv[3] - uv[1]), h, size(t)[1])):
                    if length >= 1 and u > 0:
                        found[t].append((u * px / 16 / length, length))
        if isinstance(j.get("model"), str) and full(j["model"]) in a.obj:
            used = {resolve(v, names) for v in names.values()} - {None}
            if len(used) != 1:
                continue
            t = used.pop()
            pw, ph = size(t)
            v, vt = [], []
            for line in a.obj[full(j["model"])].splitlines():
                c = line.split()
                if c[:1] == ["v"]:
                    v.append(np.array([float(x) for x in c[1:4]]) * 16)
                elif c[:1] == ["vt"]:
                    vt.append(np.array([float(c[1]) * pw, float(c[2]) * ph]))
                elif c[:1] == ["f"]:
                    ids = [x.split("/") for x in c[1:]]
                    if any(len(x) < 2 or not x[1] for x in ids):
                        continue
                    for (p, q, *_), (r, s, *_) in zip(ids, ids[1:]):
                        length = float(np.linalg.norm(v[int(p) - (int(p) > 0)] - v[int(r) - (int(r) > 0)]))
                        px = float(np.linalg.norm(vt[int(q) - (int(q) > 0)] - vt[int(s) - (int(s) > 0)]))
                        if length >= 1 and px > 0:
                            found[t].append((px / length, length))
    out = {}
    for t, seen in found.items():  # the middle value, weighted by edge length
        seen.sort()
        half, total = sum(n for _, n in seen) / 2, 0.0
        for d, n in seen:
            total += n
            if total >= half:
                out[t] = d
                break
    return out


def sheet_target(size: tuple[int, int], density: float, per_block: int, longest: int) -> int:
    """Output length of the short side that gives a sheet per_block pixels for each block of its model."""
    scale = 2 ** round(math.log2(max(1.0, per_block / (16 * density))))
    while scale > 1 and scale * max(size) > longest:
        scale //= 2
    return scale * min(size)


def find_gear(a: Assets, items_json: Path) -> dict[str, dict]:
    """texture -> {"flat": bool, "stack": textures drawn on top of each other}"""
    by_ns = defaultdict(list)
    for t in a.png:
        ns, p = t.split(":", 1)
        if p.startswith("item/"):
            by_ns[ns].append(t)
    layers = {t for m in a.models if ":item/" in m for t, flat, _ in a.item_textures(m, set()) if flat}
    out: dict[str, dict] = {}

    def add(t, flat, stack=()):
        o = out.setdefault(t, {"flat": True, "stack": set()})
        o["flat"] &= flat
        o["stack"] |= set(stack)

    for line in json.loads(items_json.read_text())["items"]:
        iid, size, dmg, food, tool, attr, anim, kind, tags = line.split("|")
        ns, p = iid.split(":")
        tagged = TOOL_TAGS.search(f" {tags} ")
        if kind != "item" or food != "0" or NOT_TOOL.search(p) or (WORN_TAGS.search(tags) and not tagged):
            continue
        if not (tool == "1" or tagged or anim.upper() in ("BOW", "CROSSBOW", "SPEAR", "BLOCK", "BRUSH")
                or ((int(dmg) > 0 or attr == "1" or size == "1") and TOOL.search(p))):
            continue
        named = set()
        for t, flat, stack in a.item_textures(f"{ns}:item/{p}", set()):
            if t.split(":")[1].startswith("item/"):
                named.add(t)
                add(t, flat, stack)
        for t in by_ns[ns]:  # frames and parts picked by code
            b = t.rsplit("/", 1)[-1]
            if t not in named and (b == p or re.match(re.escape(p) + FRAME_NAME, b)):
                add(t, t in layers)
    tools = defaultdict(list)
    for t in by_ns["silentgear"]:  # one tool is a stack of tinted layers
        m = re.match(r"silentgear:item/(?!blueprint|template|part|fragment|helmet|chestplate|leggings|boots|elytra)(\w+(/broken|/cast)?)/", t)
        if m:
            tools[m[1]].append(t)
    for group in tools.values():
        for t in group:
            add(t, True, group)
    return {t: o for t, o in out.items() if not HALF_BUILT.search(t) and not re.search(r"item/(package/|empty_)", t)}


def find_moving(a: Assets, entities_json: Path) -> set[str]:
    memo: dict[str, set] = {}
    placed: set[str] = set()
    for s in a.states.values():
        for x in strings(s):
            if full(x) in a.models:
                placed.add(full(x))
    out = {t for t, (_, meta) in a.png.items() if t.split(":")[1].startswith(("block/", "part/")) and meta and "animation" in meta}
    for m in a.models:
        ns, p = m.split(":", 1)
        # Parts drawn by code: no block state points at them.
        if p.startswith("block/") and ns in KINETIC and m not in placed:
            out |= {t for t in a.block_textures(m, memo) if t.split(":")[0] == ns}
    for line in json.loads(entities_json.read_text())["blocks"]:
        b, shape = line.split("|")
        ns, p = b.split(":")
        if ns != "minecraft" and (shape != "MODEL" or ns in KINETIC):
            for x in strings(a.states.get(b, {})):
                out |= {t for t in a.block_textures(full(x), memo) if t.split(":")[0] == ns}
    return {t for t in out if t.split(":")[1].startswith(("block/", "part/")) and not t.startswith("minecraft:")
            and (a.png[t][1] or not NOT_MOVING.search(t.split(":")[1])) and not HALF_BUILT.search(t)}


def classifiers() -> dict:
    out = {}
    for f in sorted(HERE.glob("rules_*.py")):
        m = importlib.import_module("scripts.pixlli." + f.stem)
        for ns in getattr(m, "NAMESPACES", []):
            out[ns] = m.classify
    return out


def part_spec(t: str):
    """Materials for sheets no rule file knows."""
    if re.search(r"reactor|energy_cable|quantum|shaft|gear_brass|fabricator|alloy_furnace|(copper|iron|gold|diamond|netherite)_tier", t):
        return {"preset": "machine_metal"}
    if re.search(r"chest|casket|shulker|restable|golembuilder|frame_|windmill", t):
        return {"preset": "wood_stripped", "grain": "wood_h"}
    if re.search(r"obelisk|pot|brazier|blocks/", t):
        return {"preset": "stone"}
    return "auto"


def png(a: np.ndarray) -> bytes:
    buf = io.BytesIO()
    Image.fromarray(a).save(buf, "PNG", compress_level=9)
    return buf.getvalue()


def work(job):
    t, mode, data, meta, spec, flat, stack = job
    ns, p = t.split(":", 1)
    try:
        spec, target = spec
        rgba = np.asarray(Image.open(io.BytesIO(data)).convert("RGBA"))
        if mode == "gear":
            union = None
            for other in stack:
                o = np.asarray(Image.open(io.BytesIO(other)).convert("RGBA"))[..., 3] > 8
                if o.shape == rgba.shape[:2]:
                    union = o if union is None else union | o
            maps = smooth_gear.process(rgba, ns, p + ".png", spec, target, meta, not flat, union)
        elif mode == "moving":
            s = dict(spec) if isinstance(spec, dict) else {"preset": spec}
            s.update(highlight=0.0, target_res=target)
            maps = eng.process_texture(rgba, ns, p + ".png", "block", s, target, meta)
        else:
            atlas = p.startswith("blocks/")
            maps = eng.process_texture(rgba, ns, p + ".png" if atlas else f"entity/{p}.png", "block",
                                       {**(spec if isinstance(spec, dict) else {"preset": spec}), "target_res": target} if atlas else spec, 64, meta)
        albedo, normal, specular, info = maps
        n = f"assets/{ns}/textures/{p}"
        files = {n + ".png": png(albedo)}
        ow, oh = info["out_frame"]
        anim = meta.get("animation") if isinstance(meta, dict) else None
        one = anim is not None and info["frames"] > MAX_MAP_FRAMES
        if one:
            normal, specular = normal[:oh, :ow], specular[:oh, :ow]
        files[n + "_n.png"], files[n + "_s.png"] = png(normal), png(specular)
        if meta is not None:
            meta = json.loads(json.dumps(meta))
            if anim is not None:
                fw, fh = info["frame"]
                for key, new, old in (("width", ow, fw), ("height", oh, fh)):
                    if key in anim:
                        meta["animation"][key] = anim[key] * new // old
            raw = json.dumps(meta).encode()
            files[n + ".png.mcmeta"] = raw
            if anim is not None and not one:
                files[n + "_n.png.mcmeta"] = files[n + "_s.png.mcmeta"] = raw
        return t, mode, files, info["out_frame"], None
    except Exception as e:  # one broken image must not stop the rest
        return t, mode, {}, None, f"{type(e).__name__}: {e}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs=5, type=Path)
    ap.add_argument("--only")
    ap.add_argument("--stage", type=Path, help="write loose files here instead of a new master")
    ap.add_argument("--match", help="only textures whose id matches this pattern (for trials with --stage)")
    ap.add_argument("--plan", action="store_true", help="only print how big the sheets would get")
    ap.add_argument("--workers", type=int, default=10)
    args = ap.parse_args()
    master, out_zip, items, entities, mods = args.paths
    a = Assets(mods)
    with zipfile.ZipFile(eng.PIXLLI_ZIP) as z:
        pixlli = set(z.namelist())
    gear = find_gear(a, items)
    moving = find_moving(a, entities) - set(gear)
    parts = {t for t in a.png if PARTS.match(t)}
    rules = classifiers()
    keep = set((HERE / "keep.txt").read_text().split())
    density = densities(a)
    jobs = []
    for mode, group in (("gear", gear), ("moving", moving), ("parts", parts)):
        for t in sorted(group):
            ns, p = t.split(":", 1)
            if f"assets/{ns}/textures/{p}.png" in pixlli or args.only not in (None, mode):
                continue
            if args.match and not re.search(args.match, t):
                continue
            if mode == "moving" and t not in keep and not KEEP_ALSO.match(t):
                continue  # fluids and blocks pick_textures.py left out on purpose
            spec = "auto"
            if mode == "parts":
                spec = part_spec(t)
            elif ns in rules:
                spec = rules[ns](ns, p + ".png", "item" if mode == "gear" else "block")
                if spec is None:
                    if mode == "moving":
                        continue
                    spec = "auto"
            data, meta = a.png[t]
            g = gear.get(t, {"flat": False, "stack": ()})
            target = 64 if mode == "parts" else MOVING_RES if mode == "moving" else GEAR_RES
            if t in density and not g["flat"]:
                per_block = 128 if mode != "gear" and ns in KINETIC else 64
                longest = MAX_SHEET_BIG if ns == "neovitae" else MAX_SHEET
                target = max(target, sheet_target(frame_size(data, meta), density[t], per_block, longest))
            jobs.append((t, mode, data, meta, (spec, target), g["flat"], [a.png[s][0] for s in sorted(g["stack"]) if s != t] if mode == "gear" else ()))
    print(Counter(j[1] for j in jobs))
    if args.plan:
        cost = defaultdict(lambda: [0, 0.0])
        for t, mode, data, meta, (_, target), *_ in jobs:
            w, h = frame_size(data, meta)
            if re.search(r":(block|item|part|blocks)/", t):
                k = max(1, target / min(w, h))
                c = cost[mode, target, t.split(":")[0] if target > 128 else ""]
                c[0] += 1
                c[1] += w * h * k * k / 1e6
        for k, (n, mpx) in sorted(cost.items(), key=lambda x: -x[1][1]):
            print(*k, n, round(mpx, 1))
        print("total Mpx", round(sum(c[1] for c in cost.values()), 1))
        return
    jobs.sort(key=lambda j: -len(j[2]))
    made: dict[str, bytes] = {}
    hires, errors, done = set(), [], defaultdict(set)
    eng._prewarm_hosts()
    with ProcessPoolExecutor(args.workers) as ex:
        for t, mode, files, size, err in ex.map(work, jobs, chunksize=8):
            if err:
                errors.append((t, err))
                continue
            made.update(files)
            done[mode].add(t)
            hires.add(t)
    for e in errors[:30]:
        print("ERROR", *e)
    print({k: len(v) for k, v in done.items()}, "errors", len(errors), "MB", round(sum(map(len, made.values())) / 1e6))
    if args.stage:
        for n, data in made.items():
            (args.stage / n).parent.mkdir(parents=True, exist_ok=True)
            (args.stage / n).write_bytes(data)
        return
    dropped = {t for t in keep if HALF_BUILT.search(t)}
    with zipfile.ZipFile(master) as z:
        drawn = set(z.namelist())
    also = {t for t in a.png if KEEP_ALSO.match(t) and "assets/{}/textures/{}.png".format(*t.split(":", 1)) in drawn}
    keep = (keep - dropped) | hires | also
    (HERE / "keep.txt").write_text("\n".join(sorted(keep)) + "\n")
    (HERE / "hires.txt").write_text("\n".join(sorted(hires)) + "\n")
    print("left out", len(dropped), "half-built or unused; keeping", len(keep))
    prefixes = {re.sub(r"\.png$", "", n) for n in made if n.endswith(".png") and not re.search(r"_[ns]\.png$", n)}
    tmp = out_zip.with_suffix(".tmp")
    with zipfile.ZipFile(master) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_STORED) as zo:
        for info in zi.infolist():
            base = re.sub(r"(_[ns])?\.png(\.mcmeta)?$", "", info.filename)
            if base not in prefixes:
                zo.writestr(zipfile.ZipInfo(info.filename, (2026, 1, 1, 0, 0, 0)), zi.read(info.filename))
        for n in sorted(made):
            zo.writestr(zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)), made[n])
    shutil.move(tmp, out_zip)


if __name__ == "__main__":
    main()
