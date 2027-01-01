"""Family models: what the game draws by code (chests, beds, signs, pots, shields, worn armor, machine models).

These are unwrapped boxes: many faces lie side by side on one sheet. Every face is moved to a place of its own with empty space
around it (`Spread`), drawn there by the shared renderer, and put back. So nothing reaches over from the face next to it, and
every face gets its own light edge. Where the faces are is known from models_layout.py and models_faces.json.
"""
from __future__ import annotations

import re
from dataclasses import replace

import numpy as np
from scipy import ndimage

from scripts.pixlli import pixlli_engine as eng
from scripts.vyxpack import core, draw32
from scripts.vyxpack import family as F
from scripts.vyxpack.core import LUM, Look, Mat
from scripts.vyxpack.families import models_layout as layout

GAP = 2  # empty pixels between two faces
IRON, GOLD, COPPER, DARK = 230, 231, 234, 255

# ---- what a sheet is made of, by its name; the first match counts
METAL = {
    IRON: r"iron|steel|silver|platinum|tin(?![ty])|lead(?!er)|alumin|zinc|osmium|titan|chain|knight|plate|paladin|heavy|exo"
          r"|faraday|realmite|torridite|mek|jet_?suit|space_?suit|cloggrum"
          r"|pneumatic|jetpack|warrior|salvager|engineer",
    GOLD: r"gold|(^|[/_])divine|angelic|valkyrie|phoenix|halo|tyr_",
    COPPER: r"copper|brass|bronze|steampunk|diving",
    DARK: r"netherite|obsidian|void|thaumium|dark_|draco|bedrock|malignant|soul_stained|black_iron|deepsilver|mortem|cursium|ignitium|sentient|sculkium|eternium"
          r"|wither|warden|resonarium|shadow"
          r"|neptune|terran|arcanium|korma|vemos|mortum|skythern|apalachia|eden|wildwood|halite|arlemite|rupee|froststeel|thermal|monstrous|cursed",
}
CRYSTAL = r"diamond|emerald|zanite|gravitite|ruby|sapphire|amethyst|glacite|ice(?!_and|andfire)|crystal|lapis|prismarine|skyjade|amaramber" \
          r"|frost|utherium|glass|starlit|aethersent|quartz|jade"
CLOTH = r"robe|cloth|cape|scarf|wizard|mage|cultist|priest|mancer|witch|druid|hat(_|$)|santa|sheep|wool|hazmat|plague|warlock|archevoker|silk|weave|wrap|veil|silver_?spell" \
        r"|pirate|chef|scholar|sorcerer" \
        r"|blindfold|bag|battlemage|swiftness|vampire_cl|drip|plushie|curios|goggles"
LEATHER = r"leather|pelt|fur|hide|backpack|quiver|strap|harness|gloves|deathworm|scale|naga|yeti|hunter|boots|rogue|adventurer|elytra|wing|troll|saddle"
MOB = re.compile(r"/(illagers?|siren|gorgon|cockatrice|ghost|wolf|critter|dread|shulker_mimic|enchant_eyes|factory)/|chestnut|enderdragon/|firefly|mysterious_man|_head$")
ARMOR = re.compile(r"armou?r|_layer_?\d|accessor|curios|hippogryph/|hippocampus/|glowmask")
GLOWING = re.compile(r"glow|(^|[/_])(laser|beam|lit|overcharged)|portal|ultrakill|_eyes$|heat_overlay|black_hole")
FLAT = re.compile(r"^(special|font|render)/|portal|black_hole|conduit/wind|riptide|laser(?!_and|_focus)|blank$|invisible")
LAYERED = re.compile(r"_overlay|_over$|dyed|_cloth$|leather_layer|_primary|_secondary|_translucent|_eyepiece|_tier$|tintable")  # drawn over each other: outlines must meet
PLAIN_FACE = re.compile(r"^(ctm|module)/|pottery_pattern|alchemyarrays|_pot_side$|font/")


def material_of(t: F.Tex, gray: bool = False) -> tuple[str, Mat] | None:
    """(name of the rule, material) that the name of the sheet tells, or None."""
    p = t.path
    if re.search(r"/shield/", p) and not (t.ns == "minecraft" and p.endswith("base")) and gray:
        return "paint", Mat("plain", jitter=0.0, grain=0.5)  # a pattern that the game dyes and lays over the shield
    if re.search(r"chest_boat|/signs|sign_posts|everycompat|/bed/|banner_base", p):
        return "wood", Mat("wood")
    tier = re.search(r"(iron|gold|copper|diamond|netherite)_tier$", p)
    if tier:
        k = {"iron": IRON, "gold": GOLD, "copper": COPPER, "netherite": DARK}.get(tier[1])
        return ("metal", Mat("metal", f0=k)) if k else ("crystal", Mat("crystal", gloss=(150, 225), sss=0))
    if MOB.search(p) and "armor" not in p:
        return "skin", Mat("leather", gloss=(40, 80), grain=0.6)
    if re.search(r"gravestone|sarcophagus|altar|pillar|statue|redstone_golem|models/armor/(netherrack|(black)?stone|flint|basalt)", p):
        return "stone", Mat("stone")
    if re.search(r"decorated_pot|_pot(_|/|$)|pottery", p):
        return "pot", Mat("stone" if "gloomslate" in p else "brick", tol=3)
    if re.search(r"shulker", p):
        return "shell", Mat("bone", gloss=(70, 130))
    name = p.split("/armor/")[-1] if "/armor/" in p else t.name
    for what, q in (("cloth", CLOTH), ("leather", LEATHER), ("crystal", CRYSTAL)):
        if re.search(q, name):
            return what, {"cloth": Mat("cloth"), "leather": Mat("leather"), "crystal": Mat("crystal", gloss=(150, 225), sss=0)}[what]
    if "netherite" in name:
        return "metal", Mat("metal", f0=DARK)
    for f0, q in METAL.items():
        if re.search(q, name):
            return "metal", Mat("metal", f0=f0)
    if re.search(r"bone|skull|skeleton|shell", name):
        return "bone", Mat("bone")
    if re.search(r"wood|oak|root|bark", name):
        return "wood", Mat("wood")
    if re.search(r"slime|chorus|swet|moss|fung|bloom|mushroom", name):
        return "plain", Mat("plain")
    return ("metal", Mat("metal", f0=DARK)) if "_layer_" in name else None  # most unknown armor is of some colored metal


def paint(rgb: np.ndarray, solid: np.ndarray, rule: str | None, base: Mat) -> tuple[dict, np.ndarray]:
    """Splits a drawing of several colors into metal, gold, leather and the rest."""
    h, s, v = eng._hsv(rgb.astype(np.float32))
    h = h * 360 if h.max() <= 1.001 else h
    v = v / 255 if v.max() > 1.001 else v
    part = solid.astype(int)
    mats = {1: base}
    gray = (s < 0.17) & (v > 0.2) & (v < 0.93)
    gold = (h > 32) & (h < 58) & (s > 0.45) & (v > 0.62)
    brown = (h > 8) & (h < 42) & (s > 0.28) & (v < 0.62) & ~gold
    if rule == "cloth":  # buckles and seams of gold; a few gray bits on colored cloth are metal too
        few = gray & (v > 0.35)
        gold &= h > 38
        if gold[solid].mean() < 0.3:
            part[solid & gold] = 3
        if few[solid].mean() < 0.15:
            part[solid & few] = 2
        part[solid & brown] = 4 if brown[solid].mean() < 0.5 else 1
    elif rule in ("metal", "crystal"):
        if base.f0 != GOLD and not base.f0 == COPPER and gold[solid].mean() < 0.4:
            part[solid & gold] = 3
        if base.f0 == IRON or base.f0 != COPPER and brown[solid].mean() < 0.4:
            part[solid & brown] = 4
        painted = (s > 0.5) & (v > 0.3) & ~gold & ~brown if base.f0 == IRON else gray & (v > 0.75) & (np.median(v[solid]) < 0.5) if base.f0 == DARK else np.zeros_like(solid)
        if painted[solid].mean() < 0.5:
            part[solid & painted] = 5
        if rule == "crystal" and gray[solid].mean() < 0.4:
            part[solid & gray] = 2
    elif rule == "leather":
        part[solid & gold] = 3
        gray &= v > 0.45
        if gray[solid].mean() < 0.15:
            part[solid & gray] = 2
    elif rule is None:
        part[solid & gray], part[solid & gold], part[solid & brown] = 2, 3, 4
    mats |= {2: Mat("metal", f0=IRON), 3: Mat("metal", f0=GOLD), 4: Mat("leather"), 5: Mat("plain")}
    return mats, part


SOLID = ("stone", "pot", "shell", "paint", "skin")  # of one material, whatever the colors
WOODEN = ("chest", "half", "sign", "hanging", "bed", "boat", "raft")

# ---- faces

class Spread:
    """The faces of a sheet, moved apart. index: for each pixel of the new picture its old pixel (-1: outside of a face, -2: empty part of a face)."""

    def __init__(self, at: np.ndarray, rects: list[tuple], turned: np.ndarray):
        number = np.arange(at.size).reshape(at.shape)
        faces = []
        for i, (y, x, a, b) in enumerate(rects):
            own = at[y:y + a, x:x + b]
            q = np.where(own == i + 1, number[y:y + a, x:x + b], np.where(own, -1, -2))
            faces.append((q.T if turned[i] else q, bool(turned[i])))
        faces.sort(key=lambda f: -f[0].shape[0])
        area = sum((q.shape[0] + GAP) * (q.shape[1] + GAP) for q, _ in faces)
        wide = max(int(np.sqrt(area) * 1.1), max(q.shape[1] for q, _ in faces)) + 2 * GAP
        y, x, high = GAP, GAP, 0
        self.rects = []  # (top, left, height, width) in the new picture
        for q, turn in faces:
            if x + q.shape[1] + GAP > wide:
                y, x, high = y + high + GAP, GAP, 0
            self.rects.append((y, x, *q.shape))
            x, high = x + q.shape[1] + GAP, max(high, q.shape[0])
        self.index = np.full((y + high + GAP, wide), -1)
        self.turn = np.zeros(self.index.shape, bool)
        for (y, x, a, b), (q, turn) in zip(self.rects, faces):
            self.index[y:y + a, x:x + b] = q
            self.turn[y:y + a, x:x + b] = turn
        self.shape = at.shape

    def take(self, a: np.ndarray | None, empty=0) -> np.ndarray | None:
        if a is None:
            return None
        out = a.reshape(-1, *a.shape[2:])[self.index]
        out[self.index < 0] = empty
        return out

    def back(self, maps, c: int):
        """Puts the finished faces back. maps have c texels per pixel."""
        h, w = self.shape
        cy, cx = np.nonzero(self.index >= 0)
        y, x = np.divmod(self.index[cy, cx], w)
        turn = self.turn[cy, cx]
        i, j = np.mgrid[0:c, 0:c]
        at = lambda a, b: (a[:, None, None] * c + b)
        fy = at(cy, np.where(turn[:, None, None], j, i))
        fx = at(cx, np.where(turn[:, None, None], i, j))
        ty, tx = at(y, i), at(x, j)
        empty = ((0, 0, 0, 0), (128, 128, 255, 255), (0, 0, 0, 255))
        out = []
        for k, (m, e) in enumerate(zip(maps, empty)):
            o = np.empty((h * c, w * c, 4), np.uint8)
            o[:] = e
            v = m[fy, fx]
            if k == 1:
                v[turn] = v[turn][..., [1, 0, 2, 3]]
            o[ty, tx] = v
            out.append(o)
        return out


def upright(at: np.ndarray, rects, lum: np.ndarray) -> np.ndarray:
    """Whether the lines of each face run up and down: then wood grain has to as well."""
    out = np.zeros(len(rects), bool)
    for i, (y, x, h, w) in enumerate(rects):
        q, a = at[y:y + h, x:x + w] == i + 1, lum[y:y + h, x:x + w]
        down, across = (np.abs(np.diff(a, axis=0))[q[1:] & q[:-1]], np.abs(np.diff(a, axis=1))[q[:, 1:] & q[:, :-1]])
        lines = np.log2((across.mean() + 2) / (down.mean() + 2)) if len(down) and len(across) else 0
        out[i] = lines + 0.35 * np.log2(h / w) > 0
    return out


def frame_ring(at: np.ndarray, rects, lum: np.ndarray, least: int = 5) -> np.ndarray:
    """The frame around a face: its outermost rows and columns, where their tone differs from what lies inside."""
    out = np.zeros(at.shape, bool)
    for i, (y, x, h, w) in enumerate(rects):
        sl = (slice(y, y + h), slice(x, x + w))
        if min(h, w) < least or not (at[sl] == i + 1).all():
            continue
        a, ring = lum[sl], out[sl]
        for v, r in ((a, ring), (a[::-1], ring[::-1]), (a.T, ring.T), (a.T[::-1], ring.T[::-1])):
            d = v[0, 1:-1] - v[1, 1:-1]
            if abs(np.median(d)) > 9 and (np.sign(d) == np.sign(np.median(d))).mean() > 0.7:
                r[0] = True
    return out


def checkered(lum: np.ndarray, solid: np.ndarray) -> float:
    """Share of places where two light and two dark pixels cross. Such a drawing has no lines that could be made finer."""
    at = lambda a, dy, dx: core.roll(a, dy, dx, False, 0)
    full = solid & at(solid, 0, 1) & at(solid, 1, 0) & at(solid, 1, 1)
    b, c, d = at(lum, 0, 1), at(lum, 1, 0), at(lum, 1, 1)
    cross = (np.minimum(lum, d) - np.maximum(b, c) > 6) | (np.minimum(b, c) - np.maximum(lum, d) > 6)
    return float(cross[full].mean()) if full.any() else 0.0


# ---- what only the 32 grid shows

def lines(lum: np.ndarray, solid: np.ndarray, sign: int) -> np.ndarray:
    """Pixels of level lines one pixel wide (frames, bars, straps), lighter (sign 1) or darker (-1) than both sides, or at the border of the face.
    A line counts along its whole length or not at all, so its profile never breaks off."""
    has_up, has_down = (solid & core.roll(solid, d, 0, False, False) for d in (-1, 1))
    a, b = (np.where(has, sign * (lum - core.roll(lum, d, 0, False, 0)), 0) for has, d in ((has_up, -1), (has_down, 1)))
    clear, weak = (((a > k) | ~has_up) & ((b > k) | ~has_down) & (has_up | has_down) & solid for k in (7, 1.5))
    runs, n = ndimage.label(weak, [[0, 0, 0], [1, 1, 1], [0, 0, 0]])
    size, good = np.bincount(runs.ravel(), minlength=n + 1), np.bincount(runs.ravel(), clear.ravel(), n + 1)
    keep = (size >= 3) & (good >= 0.6 * size)
    keep[0] = False
    return keep[runs]


def half_stairs(art: np.ndarray, part: np.ndarray, out, near: float = 14) -> None:
    """Real diagonals and arcs in the drawing get steps of half the size. The corners of panels and boards stay square."""
    rgb = art[..., :3].astype(np.float32)
    solid = part > 0
    h, w = part.shape
    at = lambda dy, dx: (core.roll(rgb[..., 0], dy, dx, False, -999), core.roll(rgb[..., 1], dy, dx, False, -999), core.roll(rgb[..., 2], dy, dx, False, -999))
    side = {(dy, dx): np.dstack(at(dy, dx)) for dy in (-1, 0, 1) for dx in (-1, 0, 1)}
    like = lambda a, b: np.abs(side[a] - side[b]).max(-1) <= near
    color, new, source = out
    for dy in (-1, 1):
        for dx in (-1, 1):
            q = solid & core.roll(solid, dy, 0, False, False) & core.roll(solid, 0, dx, False, False) & core.roll(solid, dy, dx, False, False)
            q &= ~like((dy, 0), (0, 0)) & like((dy, 0), (0, dx)) & like((dy, 0), (dy, dx)) & like((-dy, 0), (0, 0)) & like((0, -dx), (0, 0))
            q &= like((dy, -dx), (0, 0)) | like((-dy, dx), (0, 0))
            y, x = np.nonzero(q)
            to = 2 * y + (dy > 0), 2 * x + (dx > 0)
            color[to], new[to], source[to] = art[y + dy, x], part[y + dy, x], (y + dy) * w + x


def profile(art: np.ndarray, part: np.ndarray, rects, out, look: Look, seed: int) -> None:
    """A frame or bar of one pixel becomes a light outer and a darker inner line, a single pixel a rivet with a light and a dark side,
    and an even plate gets a few quiet lines one square wide."""
    h, w = part.shape
    solid, lum = part > 0, art[..., :3].astype(np.float32) @ LUM
    color, new, source = out
    big = lambda a: core.up(a, 2)
    wood = np.isin(part, [i for i, m in look.mats.items() if m.kind in ("wood", "bark")])
    ridge = lines(lum, solid, 1), lines(lum.T, solid.T, 1).T
    level, steep = ridge[0] | lines(lum, solid, -1), ridge[1] | lines(lum.T, solid.T, -1).T
    near = lambda a, *d: core.roll(a, *d, False, False) & (np.abs(lum - core.roll(lum, *d, False, -99)) < 12)
    corner = solid & (near(level, 0, 1) | near(level, 0, -1)) & (near(steep, 1, 0) | near(steep, -1, 0))  # where two lines meet
    level, steep, light = level | corner, steep | corner, big(ridge[0] | ridge[1] | corner)
    far_y, far_x = np.zeros((h, w), bool), np.zeros((h, w), bool)  # the outer side is below, or to the right
    for y, x, a, b in rects:
        far_y[y + (a + 1) // 2:y + a, x:x + b] = True
        far_x[y:y + a, x + (b + 1) // 2:x + b] = True
    j, i = np.mgrid[0:2 * h, 0:2 * w]
    own = source == j // 2 * w + i // 2
    inner_y, inner_x = (j % 2 == 1) != big(far_y), (i % 2 == 1) != big(far_x)
    lv, st = big(level) & own, big(steep) & own
    inner = (lv & st & inner_y & inner_x) | (lv & ~st & inner_y) | (st & ~lv & inner_x)
    level_of = np.maximum(big(lum), 1)
    deep, high = np.where(light, np.minimum(0.16, 20 / level_of), 0.07), np.where(light, np.minimum(0.07, 9 / level_of), 0.05)
    tone = np.where(inner, 1 - deep, np.where(lv | st, 1 + high, 1.0))

    beside = [np.where(core.roll(solid, dy, dx, False, False), lum - core.roll(lum, dy, dx, False, 0), np.nan) for dy, dx in core.SIDES]
    low, top = np.nanmin([*beside, np.full((h, w), 999.)], 0), np.nanmax([*beside, np.full((h, w), -999.)], 0)
    full = sum(np.isfinite(b).astype(int) for b in beside) == 4
    for stud, sign in ((full & (low > 14), 1), (full & (top < -14), -1)):
        stud &= ~wood & ~level & ~steep
        if 0 < stud.sum() < 0.05 * solid.sum():
            q = big(stud) & own
            tone[q & (j % 2 == 0) & (i % 2 == 0)] = 1 + 0.12 * sign
            tone[q & (j % 2 == 1) & (i % 2 == 1)] = 1 - 0.2 * sign

    even = solid & ~wood & ~level & ~steep & full & (np.maximum(np.abs(low), np.abs(top)) < 8)
    free = big(even)
    spots = np.argwhere(free)
    rng = np.random.default_rng([seed, 5])
    for y, x in rng.permutation(spots)[:len(spots) // 36]:
        run = slice(x, x + rng.integers(3, 9))
        tone[y, run] = np.where(free[y, run], 1 + rng.choice((-1, 1)) * min(3 / max(lum[y // 2, x // 2], 1), 0.05), tone[y, run])
    color[..., :3] = np.clip(np.rint(color[..., :3] * tone[..., None]), 0, 255)


def redraw(art, part, rects, look: Look, seed: int, thin: bool = True, stairs: bool = True):
    """(art, part, source) on the 32 grid. thin: dark lines of one pixel are joints and get half as wide, except on faces full of such lines."""
    rng = np.random.default_rng([seed, 32])
    out = draw32.redraw(art, part, rng, look) if thin else doubled(art, part, rng, look)
    if look.square:
        if thin:
            plain = doubled(art, part, rng, look)
            j, i = np.mgrid[0:2 * len(part), 0:2 * part.shape[1]] // 2
            moved = out[2] != j * part.shape[1] + i
            for y, x, a, b in rects:
                sl = (slice(2 * y, 2 * (y + a)), slice(2 * x, 2 * (x + b)))
                if moved[sl].mean() > 0.1:
                    for o, q in zip(out, plain):
                        o[sl] = q[sl]
        if stairs:
            half_stairs(art, part, out)
    profile(art, part, rects, out, look, seed)
    return out


def board_seams(art: np.ndarray, part: np.ndarray, spot: Spread, tone: np.ndarray, lift: np.ndarray) -> None:
    """A large even panel of wood (part 1) becomes boards four pixels wide. Panels with a pattern or boards of their own stay as they are."""
    lum = art[..., :3].astype(np.float32) @ LUM
    for y, x, a, b in spot.rects:
        sl = (slice(2 * y, 2 * (y + a)), slice(2 * x, 2 * (x + b)))
        q = part[sl] == 1
        rows, columns = np.nonzero(q.mean(1) > 0.6)[0], np.nonzero(q.mean(0) > 0.6)[0]
        if len(rows) < 12 or len(columns) < 12:
            continue
        v = lum[sl][rows[0]:rows[-1] + 1, columns[0]:columns[-1] + 1]
        if v.std() > min(0.115 * v.mean(), 15) or v.mean(1).std() > 7:
            continue
        for k in range(rows[0] + 7, rows[-1] - 4, 8):
            tone[sl][k, q[k]], tone[sl][k + 1, q[k + 1]] = 0.76, 1.05
            lift[sl][k, q[k]] = -0.8


def fine(art: np.ndarray, part: np.ndarray, spot: Spread, look: Look, boards: bool, worn: bool, steps: bool) -> np.ndarray:
    """What only the 32 grid shows: outlines with steps of half the size, boards in wooden panels, a rolled rim and rivets on armor plates.
    Changes art and part, and returns extra height."""
    whole = spot.index != -1  # the old pixels inside the faces, empty or not
    h, w = part.shape
    lift = np.zeros((h, w), np.float32)
    solid = part > 0
    inside = core.up(whole, 2)  # an empty square in a face is a cut; outside of the faces nothing is known
    at = lambda a, dy, dx, fill=False: core.roll(a, dy, dx, False, fill)
    if steps:
        cut = np.zeros((h, w), bool)
        small = solid[::2, ::2]
        for dy in (-1, 1):
            for dx in (-1, 1):
                corner = small & ~at(small, dy, 0) & ~at(small, 0, dx) & at(whole, dy, 0) & at(whole, 0, dx)
                corner &= (at(small, dy, -dx) | at(small, -dy, dx)) & at(small, 0, -dx) & at(small, -dy, 0)  # never the end of a thin line
                cut[(dy > 0)::2, (dx > 0)::2] |= corner
        art[cut], part[cut] = 0, 0
        solid &= ~cut
    lum = art[..., :3].astype(np.float32) @ LUM
    tone = np.ones((h, w), np.float32)
    metal = np.isin(part, [i for i, m in look.mats.items() if m.kind in ("metal", "crystal")])
    wood = np.isin(part, [i for i, m in look.mats.items() if m.kind in ("wood", "bark")])
    if wood.any():  # streaks along the grain, which always runs from left to right here
        rng = np.random.default_rng([h, w, int(solid.sum())])
        for y, x in rng.permutation(np.argwhere(wood))[:int(wood.sum() / 14)]:
            tone[y, x:x + rng.integers(3, 10)] = 1 + rng.choice((-0.045, -0.025, 0.025, 0.04))
    if boards:
        board_seams(art, part, spot, tone, lift)
    alone = sum(core.roll(solid, dy, dx, False, False).astype(int) for dy, dx in ((0, 2), (0, -2), (2, 0), (-2, 0))) == 0
    if worn and alone.sum() < 0.1 * solid.sum():  # not on mail
        # the rim of a plate is rolled over, with a rivet here and there behind it
        rim, second = np.zeros((h, w), bool), np.zeros((h, w), bool)
        for dy, dx in core.SIDES:
            open_ = inside & ~solid
            rim |= solid & at(open_, dy, dx)
            second |= solid & at(open_, 2 * dy, 2 * dx) & at(solid, dy, dx)
        rim, second = rim & metal, second & metal & ~rim
        tone[rim], tone[second] = 1.06, 0.90
        lift[rim] += 0.45
        y, x = np.mgrid[0:h, 0:w]
        side = at(second, 0, 1) & at(second, 0, -1)
        rivet = second & side & (x % 6 == 2) & (lum > 30)
        tone[rivet] = 1.22
        lift[rivet] += 0.35
    art[..., :3] = np.clip(np.rint(art[..., :3] * tone[..., None]), 0, 255)
    return lift


def raise_part(lie: np.ndarray, spot: np.ndarray, solid: np.ndarray, want: float) -> np.ndarray:
    """Extra height that puts the squares of spot this much above the squares next to them. One number for each group."""
    out = np.zeros(lie.shape, np.float32)
    near = ndimage.binary_dilation(spot) & solid & ~spot
    groups, n = ndimage.label(spot)
    beside = ndimage.grey_dilation(groups, footprint=core.ndimage.generate_binary_structure(2, 1))
    for i in range(1, n + 1):
        a, b = groups == i, near & (beside == i)
        if b.any():
            out[a] = want + np.median(lie[b]) - np.median(lie[a])
    return out


# ---- one sheet

def sheet_look(t: F.Tex, frame: np.ndarray, at: np.ndarray, rects, name: str | None) -> tuple[Look, dict]:
    """(look, pieces) of a sheet. pieces: {height over what lies beside it: squares}."""
    solid = frame[..., 3] > core.CLEAR
    lum = frame[..., :3].astype(np.float32) @ LUM
    look = F.default_look(t, frame)
    look.wrap = look.parallax = False
    look.square = True
    _, s, _ = eng._hsv(frame[..., :3].astype(np.float32))
    told = material_of(t, bool(s[solid].mean() < 0.06))
    rule, mat = told or (None, Mat("plain"))
    pieces = {}
    if name in ("chest", "half") or "chest_boat" in t.path:
        chest_look(t, look, frame, solid, lum, at, rects, pieces, name)
    elif name == "bed":
        y, x = np.mgrid[0:64, 0:64] * 64 // len(frame)
        cloth = ((x >= 2) & (x < 24) & (y >= 6) & (y < 44) & ~((y >= 22) & (y < 28))) | ((x >= 6) & (x < 22) & (y >= 2) & (y < 6)) | ((x >= 22) & (x < 38) & (y >= 24) & (y < 28))
        look.mats, look.part = {1: Mat("wood"), 2: Mat("cloth", tol=5)}, np.where(cloth, 2, 1) * solid
        pieces[0.9] = cloth & solid
    elif name in ("sign", "hanging") or rule == "wood":
        gray = solid & (s < 0.12) & (lum > 40)
        metal = gray if gray[solid].mean() < 0.25 and name == "hanging" else np.zeros_like(solid)
        look.mats, look.part = {1: Mat("wood"), 2: Mat("metal", f0=IRON)}, np.where(metal, 2, solid)
        if "canvas" in t.path:
            look.mats[1] = Mat("cloth")
    elif name == "shield" and t.path.endswith(("shield_base", "shield_base_nopattern")):
        look.mats, look.part = paint(frame[..., :3], solid, None, Mat("wood"))
        look.mats |= {4: Mat("wood"), 5: Mat("plain", jitter=0.004, grain=0.5)}  # 5: the white field that banner patterns are painted on
        look.part[solid & (lum > 222) & (s < 0.1)] = 5
    elif ARMOR.search(t.path) or rule:
        look.mats, look.part = paint(frame[..., :3], solid, rule, mat) if rule not in SOLID else ({1: mat}, solid.astype(int))
        look.square = rule in SOLID or mat.f0 == GOLD or checkered(lum, solid) > 0.13
        for m in look.mats.values():  # many small plates: quiet grain, so that the drawing leads
            m.grain = 0.65
    if GLOWING.search(t.path):
        look.glow = np.where(solid, np.clip(lum * 1.15, 40, 240), 0).astype(np.float32)
    return look, pieces


def chest_look(t, look, frame, solid, lum, at, rects, pieces, name):
    """Boards in a frame with a lock. Ender chests are of obsidian, tiers of our storage mods of metal."""
    wood = not re.search(r"ender|iron|gold|copper|diamond|netherite|crypt|ice|obsidian|ghost", t.name)
    told = material_of(replace(t, id=f"{t.ns}:{t.name}"))
    body = Mat("wood") if wood or not told else told[1]
    look.mats = {1: body, 2: replace(body) if wood else body, 3: Mat("metal", f0=IRON)}
    part = solid.astype(int)
    ring = frame_ring(at, rects, lum) & solid
    part[ring] = 2
    k = len(frame) // 64 if name else 0
    if k:
        lock = np.zeros_like(solid)
        lock[:5 * k, :6 * k] = True
        part[lock & solid] = 3
        r, g, b = frame[:5 * k, :6 * k, :3][solid[:5 * k, :6 * k]].mean(0) if (lock & solid).any() else (1, 1, 1)
        if r > 1.35 * b:
            look.mats[3] = Mat("metal", f0=GOLD)
    if ring.any():
        h, s, v = (float(np.median(q[ring])) for q in eng._hsv(frame[..., :3].astype(np.float32)))
        if 38 < h < 60 and s > 0.35 and v > 165:
            look.mats[2] = Mat("metal", f0=GOLD)
    look.part = part
    pieces[0.95] = ring
    hole = solid & (lum < 12) & ~ring
    if 20 < hole.sum() < 0.4 * solid.sum():
        pieces[-1.6] = hole


def finer(mats: dict[int, Mat], art: np.ndarray) -> dict[int, Mat]:
    """Materials for the 32 grid: its tones in between halve the steps of the drawing, so smaller steps must count as an edge, and single squares differ less.
    Not where most steps are small anyway: that is soft shading, and it would crack."""
    solid, lum = art[..., 3] > core.CLEAR, art[..., :3].astype(np.float32) @ LUM
    step = np.concatenate([np.abs(np.diff(lum, axis=0))[solid[1:] & solid[:-1]], np.abs(np.diff(lum, axis=1))[solid[:, 1:] & solid[:, :-1]]])
    step = step[step > 1.5]
    least = 1.0 if len(step) and (step < 7).mean() > 0.42 else 0.6
    return {i: replace(m, tol=max(least * (core.value(m, 0) if m.tol is None else m.tol), 3.0),
                       jitter=0.0 if m.kind in ("wood", "bark") else 0.25 * (core.value(m, 3) if m.jitter is None else m.jitter)) for i, m in mats.items()}


def draw_sheet(t: F.Tex, frame: np.ndarray, spot: Spread, look: Look, pieces: dict, boards: bool, density: float):
    art = spot.take(frame)
    look.part = spot.take(look.part)
    look.glow = spot.take(look.glow)
    solid = art[..., 3] > core.CLEAR
    lift = np.zeros(solid.shape, np.float32)
    if pieces:
        lie = core.heights(np.where(solid, art[..., :3].astype(np.float32) @ LUM, 0), look.part, look)
        for want, q in pieces.items():
            lift += raise_part(lie, spot.take(q, False), solid, want)
    look.lift = lift
    c = t.c
    if c <= 2:  # little room for the drawing: the grain of wood would only be glitter
        look.mats = {i: replace(m, grain=m.grain * 0.45) if m.kind in ("wood", "bark", "stone", "brick") else m for i, m in look.mats.items()}
    if (t.c > 2 or t.c == 2 and density == 1) and t.grid == 32:  # one pixel is 1/16 of a block
        look.mats = finer(look.mats, art)
        mixed = checkered(art[..., :3].astype(np.float32) @ LUM, solid) > 0.13
        art, part, source = redraw(art, look.part, spot.rects, look, t.seed, True, not boards and not mixed)
        pick = lambda a: None if a is None else a.reshape(-1)[source]
        steps = not boards and not LAYERED.search(t.path) and t.id + "_overlay" not in layout.found()
        more = fine(art, part, spot, look, boards, bool(ARMOR.search(t.path)), steps)
        look = replace(look, part=part, lift=pick(look.lift) + more, glow=pick(look.glow))
        c //= 2
    return spot.back(core.render(art, look, c, t.seed, t.grid), t.c)


def as_it_is(t: F.Tex):
    """Helper pictures whose colors the code of a mod reads (noise, blanks, overlays): only larger, with flat maps."""
    color = core.up(t.rgba, t.c)
    normal, material = np.empty_like(color), np.empty_like(color)
    normal[:], material[:] = (128, 128, 255, 255), (0, 0, 0, 255)
    return color, normal, material


def doubled(art, part, rng, look, sy=None, sx=None):
    """A redraw for the 32 grid that keeps every line as wide as it is. sy, sx: the old pixel of each square, if some differ."""
    h, w = part.shape
    if sy is None:
        sy, sx = np.mgrid[0:2 * h, 0:2 * w] // 2
    solid, new = art[sy, sx, 3] > core.CLEAR, part[sy, sx]
    color = draw32.between(art[sy, sx, :3].astype(np.float32), solid, new, sy, sx, True)
    return np.dstack([np.clip(np.rint(color), 0, 255), art[sy, sx, 3]]).astype(np.uint8), new, sy * w + sx


def striped(frame: np.ndarray) -> bool:
    """Whether thin dark lines are a large share of the drawing (grilles, heating coils): then they are no joints that should get thinner."""
    h, w = frame.shape[:2]
    sy, sx = draw32.seams(frame, frame[..., 3] > core.CLEAR)
    y, x = np.mgrid[0:2 * h, 0:2 * w] // 2
    return ((sy != y) | (sx != x)).mean() > 0.1


def render_tiles(t: F.Tex):
    """Sheets of connected textures: each 16 x 16 tile lies next to tiles from anywhere, so none gets an edge or a wall at its border."""
    h, w = t.rgba.shape[:2]
    _, fh, _ = F.frames(t)
    out = [np.zeros((h * t.c, w * t.c, 4), np.uint8) for _ in range(3)]
    for top in range(0, h - fh + 1, fh):
        look = F.default_look(t, t.rgba[top:top + fh])
        look.square = True
        if t.grid == 32 and t.c > 2:
            look.mats = finer(look.mats, t.rgba[top:top + fh])
            thin = not (striped(t.rgba[top:top + fh]) or t.name.endswith("_led") or t.id + "_led" in layout.found())  # lights lie over the drawing: both must meet
        for y in range(0, fh, 16):
            for x in range(0, w, 16):
                sl = (slice(top + y, top + y + 16), slice(x, x + 16))
                part = np.ones((fh, w), int) * (t.rgba[top:top + fh, :, 3] > core.CLEAR) if look.part is None else look.part
                art, part, glow = t.rgba[sl], part[y:y + 16, x:x + 16], None if look.glow is None else look.glow[y:y + 16, x:x + 16]
                c = t.c
                if t.grid == 32 and c > 2:
                    art, part, source = redraw(art, part, [(0, 0, 16, 16)], look, t.seed, thin)
                    glow, c = None if glow is None else glow.reshape(-1)[source], c // 2
                wide = lambda a: None if a is None else np.pad(a, [(GAP * t.c // c,) * 2] * 2 + [(0, 0)] * (a.ndim - 2), mode="edge")
                maps = core.render(wide(art), replace(look, part=wide(part), glow=wide(glow), lift=None, wrap=False, parallax=False), c, t.seed, t.grid)
                g, a, b = GAP * t.c, 16 * t.c, 16 * t.c
                for o, m in zip(out, maps):
                    o[sl[0].start * t.c:sl[0].start * t.c + a, x * t.c:x * t.c + b] = m[g:g + a, g:g + b]
    return tuple(out)


def flat_look(t: F.Tex, frame: np.ndarray) -> Look:
    """Light, wind and portals: nothing that has outlines of its own."""
    look = F.default_look(t, frame)
    look.mats, look.part = {1: Mat("plain")}, None
    look.square, look.wrap = True, False
    return look


def symbol_look(t: F.Tex, frame: np.ndarray) -> Look:
    """Symbols on empty ground: on the 32 grid their arcs and slants get steps of half the size, and lines that touch at a corner run on."""
    look = F.default_look(t, frame)
    look.square, look.wrap = True, False
    if (frame[..., 3] > core.CLEAR).mean() > 0.95:  # a full tile
        return look
    look.square = False
    look.redraw = lambda art, part, rng, q: draw32.redraw(art, part, rng, replace(q, mats={**q.mats, 99: Mat("plant")}))  # the outline rule of plants
    return look


def pot_redraw(art, part, rng, look):
    """Sides of pots on the 32 grid: the picture keeps its shape (eyes, ends of lines and square corners too), only its stairs get steps of half the size."""
    h = len(part)
    sy, sx = np.mgrid[0:2 * h, 0:2 * part.shape[1]] // 2
    lum = art[..., :3].astype(np.float32) @ LUM
    k = 3 * h // 16  # the painted bands at the top and bottom
    dark = lum < 0.3 * lum[k:-k].min() + 0.7 * np.median(lum)
    dark[:k], dark[-k:] = False, False
    ground, _ = ndimage.label(~dark)
    dark = ground != ground[0, 0]  # holes in the picture, such as eyes, count as picture: nothing is cut there
    at = lambda dy, dx: core.roll(dark, dy, dx, False, False)
    for dy in (-1, 1):
        for dx in (-1, 1):
            stair = dark & ~at(dy, 0) & ~at(0, dx) & ~at(dy, dx) & at(-dy, 0) & at(0, -dx) & (at(dy, -dx) | at(-dy, dx))
            y, x = np.nonzero(stair)
            sy[2 * y + (dy > 0), 2 * x + (dx > 0)] = y + dy
    out = doubled(art, part, rng, look, sy, sx)
    rim = out[0].copy()
    profile(art, part, [(0, 0, *part.shape)], out, look, 0)
    out[0][:2], out[0][-2:] = rim[:2], rim[-2:]  # the clay goes on around the corners and into the neck
    return out


def pot_look(t: F.Tex, frame: np.ndarray) -> Look:
    look = F.default_look(t, frame)
    look.mats = {1: replace(material_of(t)[1], tol=5 if t.grid == 32 else 7, jitter=0.004, grain=0.5)}  # the clay is smooth, the picture leads
    look.square, look.wrap, look.redraw = False, False, pot_redraw
    return look


def render(t: F.Tex):
    fw, fh, _ = F.frames(t)
    if t.path.startswith("special/") and "badge" not in t.name or "creeper_armor" in t.name or not (t.rgba[..., 3] > core.CLEAR).any():
        return as_it_is(t)
    if t.path.startswith("ctm/") and fw % 16 == 0 and fh % 16 == 0:
        return render_tiles(t)
    if re.search(r"pottery_pattern|_pot_side$", t.path):
        return F.render_all(t, pot_look)
    if FLAT.search(t.path):
        return F.render_all(t, flat_look)
    if PLAIN_FACE.search(t.path):
        return F.render_all(t, symbol_look)
    h, w = t.rgba.shape[:2]
    stack = [t.rgba[y:y + fh, x:x + fw] for y in range(0, h - fh + 1, fh) for x in range(0, w - fw + 1, fw)]
    union = np.max([f[..., 3] for f in stack], 0) > core.CLEAR
    if not union.any():
        return F.render_all(t)
    first = stack[0].copy()
    first[..., 3] = union * 255
    name, faces, density = layout.faces_of(t.id, first)
    at, rects = layout.regions(faces, union)
    turned = upright(at, rects, first[..., :3].astype(np.float32) @ LUM)
    spot = Spread(at, rects, turned)
    out = [np.zeros((h * t.c, w * t.c, 4), np.uint8) for _ in range(3)]
    k = 0
    for y in range(0, h - fh + 1, fh):
        for x in range(0, w - fw + 1, fw):
            look, pieces = sheet_look(t, stack[k], at, rects, name)
            sl = (slice(y * t.c, (y + fh) * t.c), slice(x * t.c, (x + fw) * t.c))
            for o, m in zip(out, draw_sheet(t, stack[k], spot, look, pieces, name in WOODEN, density)):
                o[sl] = m
            k += 1
    return tuple(out)
