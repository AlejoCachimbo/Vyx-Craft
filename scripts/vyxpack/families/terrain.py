"""Family terrain: stone, soil, sand, ores, crystals, ice, snow, and the blocks carved from them.

look_of() sorts a texture by name and by picture:
  built    bricks, pillars, tiles, fronts: corners stay square, joints are thin (BUILT, or many long straight lines in the picture)
  natural  everything else: free outlines on the 32 grid
  ore      a texture that shares its pixels with a plain stone (its host): the host is drawn exactly like the stone block, the ore lies on it
  cover    grass, snow or moss that hangs over the side of a block
"""
from __future__ import annotations

import re
import zlib
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy import ndimage

from scripts.pixlli import pixlli_engine as eng
from scripts.vyxpack import family as F
from scripts.vyxpack.core import CLEAR, LUM, Mat
from scripts.vyxpack.families import terrain_draw as T

ORE = re.compile(r"(^|_)ores?(_|$|\d)|resource_node|gem_vein|gilded_blackstone|infested_|budding|metal_deposit")
OVER = re.compile(r"mossy|moss_|_moss|snowy|snow_|dirty|soiled|grassy|washed|worn|suspicious|overgrown|silt_marble|mixed|roots?ed|cracked|gold_holder|grown|blood")
BUILT = re.compile(r"brick|tile|pillar|chisel|polished|(^|_)cut(_|$)|smooth(?!_basalt)|slab|furnace|smoker|stove|crafter|spawner|vault|observer|dispenser|dropper"
                   r"|command_block|structure_block|jigsaw"
                   r"|shelf|lectern|altar|pedestal|anchor|frame|lamp|bulb|lodestone|door|rune_|runic_forge|totem|trap|column|window|towerdev|machine|stand|arch(_|$)"
                   r"|paving|pavement|plinth|shingle|plank"
                   r"|table|beehive|rail|core|trim|engrav|mosaic|geometric|capstone|raked|lightning_rod|repeater|comparator|mural|curved_seastone|grindstone|stonecutter"
                   r"|athanor|ritual_stone|teleposer|dungeon_(?!stone|ore)")
NATURAL = re.compile(r"(^|_)ore(_|$)|cobbl|gravel|dirt(?!y)|(^|_)sand(_|$)|^raw_|cluster|_bud(_|$)|pointed|icicle|spike|grass_block|nylium|concrete_powder"
                     r"|crying_obsidian|ice$|(^|_)mud$|geyser|magma|melting|molten_stell|netherrack|(stone|rock|slate|stones|rocks)(_block|_top|_side)?(_?\d)?$"
                     r"|(andesite|diorite|granite|tuff|calcite|basalt|marble|dripstone_block|schist|chalk|clorite|scoria|scorchia|ochrum|veridium|asurine|crimsite|clay"
                     r"|ash|moss|moss_block|soil|snow|cloud)(_?\d)?$")
COBBLE = re.compile(r"cobble|conglomerate|cobbled|pebble|cragrock")
COVER = re.compile(r"grass|nylium|mycelium|podzol|turf|path|moss|snow|frozen|sod|overhang|litter|dripping|cursed_earth|blighted")
GEM = re.compile(r"budding|dark_(power_)?(gem|ore)|diamond|emerald|lapis|quartz|amethyst|ruby|sapphire|fluorite|gem|crystal|shard|redstone|amber|topaz|peridot|rupee"
                 r"|cinnabar|jade|onyx|certus|ambrosium|zanite|gravitite|skyjade"
                 r"|coal|uranium|uraninite|solerium|saltpeter|starlit|starcore|nebulite|shadoline|dravite|azurite|thioquartz|malachite|utherium|regalium|soulstone"
                 r"|brilliant|blazing|rutile|arcane|energ|ice|salt|opal|source|rune|stella|spirit|apatite|niter|sulfur")
METAL_ID = ((r"gold|brass|electrum", 231), (r"copper|bronze|rose_gold", 234), (r"iron|steel|tin|silver|nickel|lead|zinc|osmium|aluminum|aluminium|platinum|desh"
             r"|titanium", 230), (r".", 255))
KIND = (  # first match wins; checked on the name of the texture
    (r"planks?(_|$)|beehive|crafter|shelf|(^|_)log(_|$)|towerwood|composter", "wood"),
    (r"^(chiseled_|smooth_)?quartz_(block|pillar|bricks)(_|$)|sculk_stone|gloomslate|sky_stone|ice_shard_ore|siltstone|mudstone|sandstone|snowstone|(^|_)ash_vent", "stone"),
    (r"concrete_powder|(^|_)(red_|white_|black_)?sand(_|$|\d)|gravel|sawdust|grit_sand|(^|_)ash(_|$)|(^|_)salt(_|$)", "sand"),
    (r"(^|_)(powder_)?snow(_block)?(_\d)?$|cloud(?!y)|snow_block|grass_block_snow_top", "snow"),
    (r"dirt(?!y)|(^|_)soil|(^|_)mud(_|$)|farmland|(^|_)peat|podzol|mycelium|dirt_path|blighted_earth|compost|(^|_)clay$|termite|ant_hill|(^|_)silt(_|$)", "soil"),
    (r"(^|_)(blue_|packed_|frosted_|eternal_|haze_|rare_)?ice(_\d)?$|icicle|(^|_)frozen(_|$)", "ice"),
    (r"grass_top|grass_block_top|nylium(_top)?$|moss(_block)?$|turf_block_top|(^|_)grass$|leaves|hedge", "leaf"),
    (r"^(ruined_|budding_|block_of_)?(amethyst|diamond|emerald|lapis|redstone|fluix|ruby|sapphire|jade|amber)(_block)?$|cluster|(^|_)(small|medium|large)_\w*bud|(^"
     r"|_)crystal(?!_(sea|hell|deep|end)shelf)|budding_|prismarite|selenite|gem_block|flowglaze", "crystal"),
    (r"(^|_)bone|skull|fossil_block|(^|_)egg(_|$)|ivory", "bone"),
    (r"pumpkin|melon|cactus|hay_block|wart_block|honeycomb|gourd", "plain"),
)
KIND = tuple((re.compile(a), b) for a, b in KIND)
GLOSS = {"polished": (118, 176), "smooth": (100, 156), "quartz": (128, 190), "marble": (118, 180), "obsidian": (150, 220), "calcite": (80, 130)}
GROWN = re.compile(r"cluster|(^|_)bud(_|$)|pointed|icicle|spike|(^|_)(tall_)?\w*grass(_top)?$|quartz_bud|geode|overhang|_overlay$|^polar_crystal|crystal_shard|moss$"
                   r"|lichen")  # drawn as crossed or hanging sheets
MOLTEN = re.compile(r"magma|melting|molten|lava|smoldering|smouldering")
JOINED = re.compile(r"connected|_ctm?$")
HOT = re.compile(r"(_on|_lit|_active|_ominous|burning|_glow)(_|$)|magma|molten|ember|lava|melting|smoldering|smouldering|firelight")


# ---------------------------------------------------------------- pictures of all plain blocks, to find the stone under an ore

@lru_cache(1)
def library():
    """(ids, pictures N x 256 x 3) of every full 16 x 16 face that could lie under something."""
    import io

    from PIL import Image

    from scripts.vyxpack import build
    textures, plan = build.load()
    ids, pics = [], []
    for t, p in plan.items():
        name = t.rsplit("/", 1)[-1]
        if p["frame"] != [16, 16] or not p["atlas"] or ":item" in t or ORE.search(name) or OVER.search(name) or re.search(r"side|snow|overlay|diamondort|deepslated", name):
            continue
        try:
            a = np.array(Image.open(io.BytesIO(textures[t][0])).convert("RGBA"))[:16, :16]
        except OSError:  # a few mods ship a broken picture
            continue
        if (a[..., 3] > 250).all():
            ids.append(t)
            pics.append(a[..., :3].reshape(256, 3).astype(np.int16))
    return ids, np.stack(pics), {t: (textures[t], plan[t]) for t in ids}


def host_of(t: F.Tex, frame: np.ndarray, least: float):
    """(Tex of the plain block that shares most pixels, mask of the pixels that differ), or None."""
    if frame.shape[:2] != (16, 16) or not (frame[..., 3] > 250).all():
        return None
    ids, pics, store = library()
    off = np.abs(pics - frame[..., :3].reshape(256, 3).astype(np.int16)).max(-1)
    share = (off <= 8).mean(1)
    varied = pics.std(1).max(-1) > 1.5
    score = share + 0.2 * np.array([i.split(":")[0] in (t.ns, "minecraft") for i in ids]) - 0.002 * np.array([len(i) for i in ids]) / 10 - 9 * (~varied)
    score[[i == t.id for i in ids]] = -9
    k = int(score.argmax())
    if share[k] < least:
        return None
    from scripts.vyxpack import build
    (data, raw), p = store[ids[k]]
    q = build.make(ids[k], p, data, raw, t.grid)
    host = Face(q.id, q.rgba, q.meta, q.grid, q.c, q.spec)
    return host, (off[k] > 8).reshape(16, 16)


# ---------------------------------------------------------------- what the picture shows

def straightness(frame: np.ndarray) -> float:
    """Share of all tone borders that lie in straight lines of six pixels or more. Natural shapes stay below 0.2."""
    s = frame[..., 3] > CLEAR
    lum = np.where(s, frame[..., :3].astype(np.float32) @ LUM, 0)
    if not s.any():
        return 0.0
    least, total, long = max(7.0, 0.35 * float(lum[s].std())), 0, 0
    for q in (lum, lum.T):
        d = np.diff(q, axis=0)
        sign = np.where(np.abs(d) > least, np.sign(d), 0)
        total += int((sign != 0).sum())
        for v in (-1, 1):
            runs, n = ndimage.label(sign == v, [[0, 0, 0], [1, 1, 1], [0, 0, 0]])
            size = np.bincount(runs.ravel(), minlength=n + 1)[1:]
            long += int(size[size >= 6].sum())
    return long / max(total, 1)


def symmetric(frame: np.ndarray) -> bool:
    """Whether the left half mirrors the right, or the upper half the lower: somebody carved this."""
    a = frame[..., :3].astype(np.float32) * (frame[..., 3:] > CLEAR)
    spread = np.abs(a - np.roll(a, 3, 1)).mean() + np.abs(a - np.roll(a, 3, 0)).mean()
    return spread > 6 and min(np.abs(a - a[:, ::-1]).mean(), np.abs(a - a[::-1]).mean()) < 0.3 * spread


def cover_mask(frame: np.ndarray) -> np.ndarray | None:
    """What hangs over a side from above: grass, snow, moss."""
    h, w = frame.shape[:2]
    solid = frame[..., 3] > CLEAR
    if h != w or h < 16:
        return None
    k = h // 16
    empty = int(solid.all(1).argmax())  # the side of a path starts one row lower
    if 0 < empty <= 2 * k and solid[empty:].all() and not solid[:empty].any():
        q = cover_mask(np.vstack([frame[empty:], frame[-empty:]]))
        return None if q is None else np.vstack([np.zeros((empty, w), bool), q[:-empty]])
    if not solid.all():
        top = solid[:k].mean() > 0.9 and solid[h // 2:].mean() < 0.3
        return solid if top else None
    rgb = frame[..., :3].astype(np.float32)
    flat = rgb.reshape(-1, 3)
    far = lambda pal: np.sort(np.abs(flat[:, None] - pal[None]).sum(-1), 1)[:, :3].mean(1).reshape(h, w)
    above, below = far(rgb[:2 * k].reshape(-1, 3)[::k]), far(rgb[10 * k:].reshape(-1, 3)[::k])
    q = above < below
    q[:k] = True
    spots, _ = ndimage.label(q)
    q = np.isin(spots, np.unique(spots[0]))
    q = ndimage.binary_fill_holes(np.vstack([np.ones((1, w), bool), q]))[1:]
    share = q.mean()
    if not 0.1 < share < 0.6 or q[11 * k:].mean() > 0.12 or q[:2 * k].mean() < 0.65:
        return None
    gap = np.abs(rgb[q].mean(0) - rgb[~q].mean(0)).max()
    return q if gap > 0.8 * max(rgb[q].std(0).max(), rgb[~q].std(0).max(), 20) else None


def joints(frame: np.ndarray) -> np.ndarray:
    """The dark gaps between cobbles."""
    lum = frame[..., :3].astype(np.float32) @ LUM
    local = ndimage.uniform_filter(lum, 5, mode="wrap")
    return lum < np.minimum(local - 0.15 * lum.std(), np.percentile(lum, 46))


# ---------------------------------------------------------------- looks

def kind_of(t: F.Tex, base: str) -> str:
    if t.ns == "iceandfire" and t.name.startswith("frozen"):  # everything a dragon froze is ice
        return "ice"
    for p, k in KIND:
        if p.search(t.name):
            return k
    return base


def ore_mat(name: str, frame: np.ndarray, q: np.ndarray) -> tuple[Mat, float]:
    """(material, lean of the faces) of an ore."""
    name = re.sub(r"deepslate|nether(rack|ite_)?|(^|_)end(_|$)|sculk_stone|gloomslate|ice_(?=\w+_ore)", "_", name)
    if re.search(r"coal", name):
        return Mat("crystal", gloss=(96, 150), tol=6, step=0.2, more=0.3, grain=1.4), 0.34
    if GEM.search(name) and not re.search(r"iron|gold(?!_gem)|copper|zinc|nickel|(^|_)tin(_|$)|osmium|silver|lead", name):
        return Mat("crystal", tol=6, step=0.15, more=0.25, jitter=0.012), 0.50
    if "cheese" in name:
        return Mat("plain"), 0.0
    f0 = next(i for p, i in METAL_ID if re.search(p, name))
    return Mat("metal", f0=f0, gloss=(96, 168), tol=5, step=0.25, more=0.3, grain=0.5), 0.30


def crystal(m: Mat) -> Mat:
    m.tol, m.step, m.more = 7, 0.12, 0.18
    return m


def base_look(t: F.Tex, frame: np.ndarray) -> T.Ground:
    """The look of a texture of one material."""
    old = F.default_look(t, frame)
    solid = frame[..., 3] > CLEAR
    first = old.mats[1]
    kind = kind_of(t, first.kind)
    plainly = bool(NATURAL.search(t.name))
    natural = kind in ("crystal", "ice", "soil", "sand", "snow", "leaf")
    square = t.joined or bool(BUILT.search(t.name) or BUILT.search(t.path.rsplit("/", 2)[-2])) \
        or straightness(frame) > (0.5 if natural else 0.16) or symmetric(frame)
    if plainly and not t.joined and not re.search(r"raked|ritual_stone|brick|tile|pillar|chisel|polished", t.name):
        square = False
    alloy = re.search(r"copper_bulb|draconium_block|enderite_block|dark_metal", t.name)
    if alloy:
        kind, first.f0 = "metal", 234 if "copper" in t.name else 255
    elif kind == "metal" and not re.search(r"gold|gilded|iron|steel|copper|brass|metal", t.name):
        kind = "stone"
    if kind in ("soil", "sand") and not re.search(r"glow|uberous|magical|arcane|echo|infused|twilight|smou?ldering", t.name):
        old.glow = None
    mats, part = dict(old.mats), old.part
    if first.kind in ("crystal", "ice") and kind == "stone" and square:
        kind = "crystal"
    mats[1] = m = Mat(kind, f0=first.f0 if kind == "metal" else None)
    if kind in ("stone", "brick"):
        given = t.spec.get("smooth") if isinstance(t.spec, dict) else None
        m.gloss = tuple(given) if given else next((g for k, g in GLOSS.items() if k in t.name), None)
    look = T.Ground(mats=mats, part=part, glow=old.glow, parallax=bool(solid.all()), square=square)
    if kind == "crystal":
        if square:  # cut and polished: plates like any other block, with a slight shine from face to face
            m.step, m.more, look.facet[1] = 0.26, 0.4, 0.10
        else:
            crystal(m)
            look.facet[1] = 0.22 if "obsidian" in t.name else 0.30
    look.chunk = {"stone": 0.06, "crystal": 0.12, "ice": 0.04}.get(kind, 0.03)
    look.rough = {"soil": 0.12, "sand": 0.14, "leaf": 0.10, "stone": 0.04, "crystal": 0.05, "ice": 0.02, "snow": 0.05}.get(kind, 0.05)
    look.plates = {"soil": (0.55, 0.22, 3), "sand": (0.5, 0.14, 2), "stone": (0.3, 0.16, 5), "leaf": (0.5, 0.2, 3),
                   "ice": (0.25, 0.08, 5), "snow": (0.35, 0.10, 4)}.get(kind, (0.4, 0.14, 4))
    full = bool(solid.all())
    if square:
        look.around = (full and not t.joined and repeats(frame, 0), full and not t.joined and repeats(frame, 1))
        look.rough = 0
        look.plates = (0.28, 0.09, 4)
        m.jitter = 0.6 * T.value(m, 3)
    else:
        look.around = (full, full)
    if COBBLE.search(t.name) and not square and full:
        j = joints(frame)
        look.lift = np.where(j, -0.95, 0).astype(np.float32)
        m.step, m.more, m.tol, look.grow = 0.18, 0.35, 7, 0.06
    if re.search("(^|_)clay$", t.name):
        m.step, m.grain = 0.28, 0.6
    look.free = full or bool(GROWN.search(t.name)) and straightness(np.repeat(solid[..., None] * np.uint8(255), 4, 2)) < 0.6  # a box on a sheet keeps its corners
    if re.search("cloud", t.name):
        look.plates = (0.15, 0.04, 6)
        m.jitter = 0.004
    if look.glow is None and HOT.search(t.name):
        look.glow = hot(frame)
    if "copper_bulb" in t.name and look.glow is not None and (look.glow > 40).any():  # the lit glass sits in the copper
        look.part, look.mats[2], look.rise[2] = np.where(look.glow > 40, 2, look.part), Mat("glass"), -0.7
    if MOLTEN.search(t.name) and look.glow is not None and not square and not ORE.search(t.name):  # the crust lies on the melt
        melt = look.glow > 60
        if 0.05 < melt.mean() < 0.7:
            look.part, look.mats[2], look.rise[2] = np.where(melt, 2, look.part), Mat("fluid", jitter=0.01), -1.1
    return look


def repeats(frame: np.ndarray, axis: int) -> bool:
    """Whether the last row (0) or column (1) goes on in the first one, like in F.repeats."""
    a = frame[..., :3].astype(np.float32).swapaxes(0, axis)
    return len(a) >= 4 and np.abs(a[0] - a[-1]).mean() <= max(1.25 * np.percentile(np.abs(np.diff(a, axis=0)).mean((1, 2)), 90), 6)


def hot(frame: np.ndarray) -> np.ndarray | None:
    """Light of glowing parts: bright and strong in color, and the white heat next to them."""
    _, sat, val = eng._hsv(frame[..., :3].astype(np.float32))
    lit = (val > 185) & (sat > 0.42) & (frame[..., 3] > CLEAR)
    if not lit.any() or lit.mean() > 0.6:
        return None
    lit |= (val > 225) & ndimage.binary_dilation(lit, iterations=2)
    return np.where(lit, 110 + 110 * np.clip((val - 190) / 65, 0, 1), 0).astype(np.float32)


def look_of(t: F.Tex, frame: np.ndarray):
    """(look, host) of a frame. host: (Tex, its look, mask of what is drawn over it) or None."""
    look = base_look(t, frame)
    name = t.name
    cover = None
    if COVER.search(name) and not BUILT.search(name) and not ORE.search(name):
        cover = cover_mask(frame)
    if cover is not None:
        return cover_look(t, frame, look, cover), None
    ore, over = bool(ORE.search(name)), bool(OVER.search(name))
    if not (ore or over):
        return look, None
    found = host_of(t, frame, 0.30 if ore else 0.45)
    if found is None:
        if ore:
            vein(t, frame, look)
        return look, None
    host, other = found
    below = base_look(host, host.rgba[:16, :16])
    rgb, under = frame[..., :3].astype(np.float32), host.rgba[:16, :16, :3].astype(np.float32)
    gray = lambda a: a - (a @ LUM)[..., None]
    strong = other & ((np.abs(gray(rgb) - gray(under)).max(-1) > 11) | (np.abs((rgb - under) @ LUM) > 34))
    if not strong.any():
        return look, None
    part = np.where(strong, 2, 1)
    top = T.Ground(mats={1: below.mats[1]}, part=part, around=below.around, square=below.square, rough=below.rough, plates=below.plates, lift=below.lift, grow=below.grow,
                   parallax=True, glow=look.glow if ore else below.glow, facet=dict(below.facet), seeds={1: host.seed})
    if ore:
        top.mats[2], top.facet[2] = ore_mat(name, frame, strong)
        top.rise[2] = 1.1
        if top.lift is not None:
            top.lift = np.where(strong, 0, top.lift)
    else:
        kind = "snow" if "snow" in name else "leaf" if re.search("moss|grass|grown", name) else "soil" if re.search("dirt|soil|silt|mixed", name) else below.mats[1].kind
        top.mats[2] = Mat(kind)
        top.rise[2] = 0.7 if kind != below.mats[1].kind else 0.0
        if kind == below.mats[1].kind:
            top.part = np.ones_like(part)
    top.edge = zlib.crc32(name.encode())
    return top, (host, below, other)


def vein(t: F.Tex, frame: np.ndarray, look: T.Ground) -> None:
    """Ore in a stone that no other texture shows: found by its color."""
    if (frame[..., 3] <= CLEAR).any():  # the ore alone, drawn over a stone by the game
        look.mats[1], look.facet[1] = ore_mat(t.name, frame, frame[..., 3] > CLEAR)
        return
    stats = eng._global_stats(t.rgba, {"segment": "ore", "emit": None}, None)
    q = eng._segment_mask(frame, "ore", stats)
    if q.any():
        look.part = np.where(q, 2, 1)
        look.mats[1] = Mat("stone") if look.mats[1].kind in ("crystal", "metal") else look.mats[1]
        look.facet.pop(1, None)
        look.mats[2], look.facet[2] = ore_mat(t.name, frame, q)
        look.rise[2] = 1.1


def cover_look(t: F.Tex, frame: np.ndarray, look: T.Ground, q: np.ndarray) -> T.Ground:
    solid = frame[..., 3] > CLEAR
    name = t.name
    kind = "snow" if "snow" in name or "frozen" in name else "soil" if "path" in name else "leaf"
    ground = look.mats[1] if look.mats[1].kind in ("stone", "soil", "sand", "ice") else Mat("stone" if re.search("stone|slate|rock|chalk|nylium", name) else "soil")
    look.mats = {1: ground, 2: Mat(kind)}
    look.part = np.where(q, 2, np.where(solid, 1, 0))
    look.rise, look.facet, look.lift, look.square = {2: 0.5 if kind == "soil" else 1.5}, {}, None, False
    look.around = (False, True)
    look.rough, look.hang = 0.08, True
    look.edge = zlib.crc32(re.sub(r"_overlay|_layer", "", t.id).encode())
    return look


# ---------------------------------------------------------------- drawing

def draw(t: F.Tex, frame: np.ndarray, look: T.Ground, host) -> T.Art:
    if t.grid == 16 or t.c == 1 or t.c == 2 and not t.joined:
        return T.plain(frame, look)
    art = T.fine(frame, look, np.random.default_rng([t.seed, 32]))
    if host:  # every square that is not ore is the very square of the plain stone
        tex, below, other = host
        under = T.fine(tex.rgba[:16, :16], below, np.random.default_rng([tex.seed, 32]))
        same = (art.part == 1) & ~other.ravel()[art.source]
        for a, b in ((art.rgba, under.rgba), (art.high, under.high), (art.extra, under.extra)):
            a[same] = b[same]
    return art


@dataclass
class Face(F.Tex):
    joined: bool = False  # one cell of a sheet of 16 x 16 faces that join up in the world


def render(t: F.Tex):
    fw, fh, _ = F.frames(t)
    joined = fw > 16 and fw % 16 == fh % 16 == 0 and bool(t.c == 4 or JOINED.search(t.path))
    if joined:  # each cell is a face like the plain block, with the same grain
        fw = fh = 16
    t = Face(re.sub(r"_(connected|ctm?)$", "", t.id) if joined else t.id, t.rgba, t.meta, t.grid, t.c, t.spec, joined)
    h, w = t.rgba.shape[:2]
    out = [np.zeros((h * t.c, w * t.c, 4), np.uint8) for _ in range(3)]
    for y in range(0, h - fh + 1, fh):
        for x in range(0, w - fw + 1, fw):
            frame = t.rgba[y:y + fh, x:x + fw]
            if not (frame[..., 3] > CLEAR).any():
                out[1][y * t.c:(y + fh) * t.c, x * t.c:(x + fw) * t.c] = (128, 128, 255, 255)
                out[2][y * t.c:(y + fh) * t.c, x * t.c:(x + fw) * t.c, 3] = 255
                continue
            look, host = look_of(t, frame)
            art = draw(t, frame, look, host)
            maps = T.render(art, look, t.c * fw // art.part.shape[1], t.seed, t.grid)
            for o, m in zip(out, maps):
                o[y * t.c:(y + fh) * t.c, x * t.c:(x + fw) * t.c] = m
    return tuple(out)
