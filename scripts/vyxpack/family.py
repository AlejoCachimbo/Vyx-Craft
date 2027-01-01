"""What every texture family builds on: sorting a texture, its default look, and rendering all its frames."""
from __future__ import annotations

import re
import zlib
from dataclasses import dataclass, replace

import numpy as np

from scripts.pixlli import pixlli_engine as eng
from scripts.vyxpack import core, draw32
from scripts.vyxpack.core import Look, Mat


@dataclass
class Tex:
    """One texture to draw."""
    id: str  # "create:block/cogwheel"
    rgba: np.ndarray  # the whole original image
    meta: dict | None  # parsed .mcmeta
    grid: int  # 16 or 32
    c: int  # texels across one ORIGINAL pixel in the result (4 for a 16 x 16 face in 64x)
    spec: object = "auto"  # material preset from the rules_*.py files of the old engine, or "auto"

    @property
    def ns(self) -> str:
        return self.id.split(":", 1)[0]

    @property
    def path(self) -> str:
        return self.id.split(":", 1)[1]

    @property
    def name(self) -> str:
        return self.path.rsplit("/", 1)[-1]

    @property
    def seed(self) -> int:
        return zlib.crc32(self.id.encode())


PRESET = {  # material preset of the old rules -> kind
    "stone": "stone", "deepslate": "stone", "cobble": "stone", "brick": "brick", "terracotta": "brick", "obsidian": "crystal", "netherrack": "stone", "endstone": "stone",
    "wood_planks": "wood", "wood_log": "bark", "wood_stripped": "wood", "crystal_gem": "crystal", "ice_packed": "ice", "glass": "glass", "stained_glass": "glass",
    "soil_dirt": "soil", "sand_gravel": "sand", "grass_top": "leaf", "snow": "snow", "foliage_leaves": "leaf", "plant_cutout": "plant", "mushroom_organic": "flesh",
    "fabric_wool": "cloth", "leather_hide": "leather", "bone_fossil": "bone", "sculk_organic": "flesh", "slime_gel": "slime", "magic_stone_glow": "stone",
    "emissive_lamp": "glass", "emissive_crystal": "crystal", "emissive_fire": "fire", "fluid_lava": "fluid", "fluid_water": "fluid", "item_wood": "wood",
    "item_tool_wood": "wood", "item_food": "soil", "item_fabric": "cloth", "item_potion": "glass", "item_gem": "crystal", "item_armor_leather": "leather",
}
OPAQUE_ALPHA = 250


def frames(t: Tex) -> tuple[int, int, bool]:
    """Width and height of one frame, and whether the texture is animated."""
    h, w = t.rgba.shape[:2]
    return eng._frame_layout(w, h, t.meta)


def default_look(t: Tex, frame: np.ndarray) -> Look:
    """Materials from the rules of the old engine: one material, or two where its masks find metal or ore."""
    kind = "item" if t.path.startswith("item") else "block"
    preset, params, sub = eng.resolve_params(t.spec, t.ns, t.path + ".png", kind, t.rgba)
    stats = eng._global_stats(t.rgba, params, sub)
    solid = frame[..., 3] > core.CLEAR
    part = solid.astype(int)
    base = PRESET.get(preset) or ("metal" if params.get("f0") and params.get("metal_mask") else "metal" if preset.startswith("metal_") else "plain")
    f0 = params.get("f0") or None
    mats = {1: Mat(base, f0=f0 if base == "metal" else None)}
    if preset in ("ore_gem", "ore_metal"):
        vein = eng._segment_mask(frame, params["segment"], stats) & solid
        part = np.where(vein, 2, part)
        mats = {1: Mat("stone"), 2: Mat("crystal") if preset == "ore_gem" else Mat("metal", f0=(sub or {}).get("f0") or 230)}
    elif preset.startswith("machine_"):  # paint, wood and stone on a machine are not metal
        bare, alloy = eng._metal_mask(frame, params["metal_mask"] or "neutral")
        part = np.where(solid & ~bare, 2, part)
        mats = {1: Mat("metal", f0=f0 or 230), 2: Mat("plain")}
        if alloy is not None:  # steel next to brass
            part = np.where(solid & bare & (alloy > 0), 3, part)
            mats[3] = Mat("metal", f0=230)
    see_through = bool((frame[..., 3] < OPAQUE_ALPHA).any())
    return Look(mats=mats, part=part, wrap=not see_through and repeats(frame), parallax=not see_through, glow=glow_of(t, frame, params),
                square=base in ("brick", "wood", "metal", "glass", "plain"))


def repeats(frame: np.ndarray) -> bool:
    """Whether the face goes on at its own opposite edge, like stone does and a furnace front does not."""
    a = frame[..., :3].astype(np.float32)
    for q in (a, a.swapaxes(0, 1)):
        if len(q) < 4:
            return False
        inside = np.abs(np.diff(q, axis=0)).mean((1, 2))
        if np.abs(q[0] - q[-1]).mean() > max(1.25 * np.percentile(inside, 90), 6):
            return False
    return True


def glow_of(t: Tex, frame: np.ndarray, params: dict) -> np.ndarray | None:
    """Light given off, by the thresholds of the material preset."""
    e = params.get("emit")
    if not e:
        return None
    _, sat, val = eng._hsv(frame[..., :3].astype(np.float32))
    full = t.rgba[t.rgba[..., 3] > core.CLEAR]
    if not len(full):
        return None
    top = full[:, :3].max(1).astype(np.float32)
    low = max(float(e["v"]), float(np.percentile(top, e["q"])))
    lit = ((val >= low) & (sat >= e["s"])) | (val >= e["white"])
    lit &= frame[..., 3] > core.CLEAR
    return np.where(lit, e["floor"] + (e["max"] - e["floor"]) * np.clip((val - low) / max(float(top.max()) - low, 1), 0, 1), 0).astype(np.float32)


def render_frame(t: Tex, frame: np.ndarray, look: Look):
    """One frame on the grid of the pack."""
    part = (frame[..., 3] > core.CLEAR).astype(int) if look.part is None else look.part
    look = replace(look, part=part)
    native = t.c <= 2 or t.grid == 16  # drawings with more pixels than 16 per block are already fine enough
    if native:
        return core.render(frame, look, t.c, t.seed, t.grid)
    draw = look.redraw or draw32.redraw
    art, new, source = draw(frame, part, np.random.default_rng([t.seed, 32]), look)
    pick = lambda a: None if a is None else a.reshape(-1)[source]
    fine = replace(look, part=new, lift=pick(look.lift), glow=pick(look.glow))
    return core.render(art, fine, t.c // 2, t.seed, t.grid)


def render_all(t: Tex, look_of=default_look):
    """(color, normal, material) of the whole image. look_of(t, frame) -> Look is called for every frame."""
    fw, fh, _ = frames(t)
    h, w = t.rgba.shape[:2]
    out = [np.zeros((h * t.c, w * t.c, 4), np.uint8) for _ in range(3)]
    for y in range(0, h - fh + 1, fh):
        for x in range(0, w - fw + 1, fw):
            frame = t.rgba[y:y + fh, x:x + fw]
            sl = (slice(y * t.c, (y + fh) * t.c), slice(x * t.c, (x + fw) * t.c))
            for o, m in zip(out, render_frame(t, frame, look_of(t, frame))):
                o[sl] = m
    return tuple(out)


def has(t: Tex, pattern: str) -> bool:
    return bool(re.search(pattern, t.id))
