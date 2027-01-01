"""Items in the style of the Pixlli pack, built from parts (LabPBR 1.3). No pixels of Pixlli are copied.

  tiles     every pixel of the drawing stays one tile of its own color, with a thin rim; corners that stick out are rounded
            and a light pixel between darker ones becomes a round stud (see tiles()).
  parts     the drawing is taken apart (blade, guard, grip, knob, head, gem; shoulders, chest, belt, legs, soles ...) and every
            part gets a real form and lies at its own height: a blade has a ridge, a shaft is round, a guard lies on top.
  height    faces stay flat; only a blade has a ridge, a shaft is round and a pearl is a ball. Where one part lies on another
            its edge is crisp and steep, and the part below it is shaded (RANK says what lies on top).
  normal    those slopes and a thin rim around every tile.
  occlusion the rims, and a band along each joint.
  color     as Pixlli does it, no light or shadow is painted on: flat tiles, a light and a dark line where two tones meet, a
            touch of light on the outline. Each material has a surface of its own (see surface()).
  specular  gloss, reflectance and glow of each part's material. Cutting edges are polished, faces duller, grips matte.
Do not run deepen.py on the result: the relief is meant to be this calm.
The height itself is not stored for the 3D depth effect of shaders (Pixlli does not either: it tears items at their outline).
"""
from __future__ import annotations

import re

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ARMOR = re.compile(r"helm|chestplate|legging|boots|tunic|robe|_hood|_cap(_|$|\.)|pants|trousers|shoes|jacket")
TINTED = re.compile(r"gold(?!en_(apple|carrot))|brass|bronze|copper")
ROUND = re.compile(r"(^|_)egg(\.|$)|snowball|slime_?ball|magma_cream|(^|_)ball(\.|$)")
STUFF = [(re.compile(q), m) for q, m in ((r"dust|powder|redstone|sugar|(^|_)dye|salt|ash(\.|$)|clay|sherd|brick", "stone"), (r"rocket|firework|banner|paper", "cloth"), (r"(^|_)egg(\.|$)", "bone"))]
CLEAR = 8  # alpha up to here is empty
LUM = np.array([0.30, 0.59, 0.11], np.float32)
#         gloss (dark, light tone), gloss of a polished edge, f0 (None: from the engine), difference between tiles of one tone
LOOK = {
    "metal": ((92, 126), 188, None, 0.050), "crystal": ((205, 250), 254, 10, 0.045), "glass": ((244, 254), 254, 10, 0.030),
    "wood": ((52, 82), 96, 10, 0.045), "leather": ((48, 78), 90, 10, 0.045), "stone": ((40, 84), 104, 10, 0.050),
    "bone": ((105, 138), 150, 11, 0.018), "cloth": ((24, 48), 48, 9, 0.025), "cord": ((35, 65), 65, 9, 0.035),
    "food": ((66, 112), 112, 10, 0.045), "plain": ((70, 124), 140, 10, 0.040),
}
GLOSS_OF = {231: ((112, 146), 200), 234: ((98, 130), 190), 255: ((50, 84), 172)}  # gold, copper, and dark metals such as netherite
# what gives off light, and how much at its brightest place (1 to 254)
GLOW = [(re.compile(q), v) for q, v in ((r"glowstone|blaze|glow_?(ink|berr)|(^|_)lava|magma", 130), (r"redstone(?!_(block|ore))", 80),
                                        (r"ender_(pearl|eye)|eye_of_ender|nether_star|end_crystal", 55), (r"lantern|torch|(^|_)lamp", 110))]
GEM_GLOW = 45  # a gem set into a tool
# tone curve: what a brightness of 100 becomes, and the contrast around it. Pixlli has gray, flat iron and gold with deep shades
TONE = {"metal": (102, 1.06), "crystal": (103, 1.12), "glass": (96, 1.06), "wood": (102, 1.16), "leather": (100, 1.12), "stone": (99, 1.16),
        "bone": (90, 1.20), "cloth": (96, 1.06), "cord": (98, 1.05), "food": (94, 1.08), "plain": (98, 1.10)}
TONE_OF = {230: (87, 0.80), 231: (84, 1.08), 234: (90, 1.06)}
# which part lies on which
RANK = {"dish": -1, "handle": 0, "orb": 0, "string": 1, "hook": 1, "body": 1, "blade": 1, "head": 2, "pommel": 2, "belt": 2, "cuff": 2, "sole": 2,
        "shoulder": 2, "guard": 3, "lump": 3, "gem": 4}
FULL = {"blade": 0.50, "orb": 0.42, "handle": 0.34, "pommel": 0.16, "gem": 0.50}  # how much of its form a part keeps, others 0.10
STEPS = {"tool": (0.42, 0.14, 1.05), "armor": (0.52, 0.55, 1.20), "other": (0.52, 0.36, 1.10)}  # step between two tones, more for a big difference, between two parts
WORN = {"tool": (0.0, 0.20), "armor": (0.24, 0.55), "other": (0.26, 0.55)}  # how far the edge of a plate wanders (texels), how uneven its height is
ROUGH = {"food": 0.33, "cloth": 0.34, "cord": 0.25, "stone": 0.26, "metal": 0.13, "crystal": 0.07, "wood": 0.10, "leather": 0.20, "bone": 0.18, "glass": 0.06}  # fine noise in the height
FINE = 2  # the height is built with this many samples per texel


def _up(a: np.ndarray, k: int) -> np.ndarray:
    return np.repeat(np.repeat(a, k, 0), k, 1)


def _shift(a: np.ndarray, dy: int, dx: int, fill=0) -> np.ndarray:
    """a[y + dy, x + dx], with fill beyond the edge."""
    out = np.full_like(a, fill)
    h, w = a.shape[:2]
    ys, yd = (slice(dy, h), slice(0, h - dy)) if dy >= 0 else (slice(0, h + dy), slice(-dy, h))
    xs, xd = (slice(dx, w), slice(0, w - dx)) if dx >= 0 else (slice(0, w + dx), slice(-dx, w))
    out[yd, xd] = a[ys, xs]
    return out


def _cloud(rng, size: int, cell: float) -> np.ndarray:
    """Soft noise with grains of about cell texels. Mean 0, spread 1."""
    n = max(int(round(size / cell)), 2)
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) * n / size
    out = ndimage.map_coordinates(rng.standard_normal((n, n)).astype(np.float32), [y, x], order=3, mode="grid-wrap")
    return out / max(float(out.std()), 1e-3)


def tiles(frame: np.ndarray, c: int, round_: float | None = None):
    """Which pixel of the drawing each texel shows (y, x), and where the thing is. A pixel is a tile with corners rounded by
    a quarter of its width where it sticks out; a light pixel with darker ones on all four sides is a round stud."""
    h, w = frame.shape[:2]
    solid = frame[..., 3] > CLEAR
    rgb = frame[..., :3].astype(np.int16)
    lum = np.where(solid, frame[..., :3].astype(np.float32) @ LUM, -1.0)
    sy, sx = np.mgrid[0:h * c, 0:w * c] // c
    big = _up(solid, c)
    u = (np.arange(c) + 0.5)
    around = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    darker = [solid & _shift(solid, *d) & (_shift(lum, *d, fill=-1) < lum - 12) for d in around]
    stud = darker[0] & darker[1] & darker[2] & darker[3]
    for dy in (-1, 1):
        for dx in (-1, 1):
            a_s, b_s = _shift(solid, dy, 0), _shift(solid, 0, dx)
            a_l, b_l = _shift(lum, dy, 0, fill=-1), _shift(lum, 0, dx, fill=-1)
            a_d = ~a_s | (np.abs(_shift(rgb, dy, 0) - rgb).max(-1) > 10)
            b_d = ~b_s | (np.abs(_shift(rgb, 0, dx) - rgb).max(-1) > 10)
            out = solid & a_d & b_d & (a_s == b_s) & (lum > np.maximum(a_l, b_l) + 4)  # this corner sticks out
            for r, which in ((round_ or c / 4, out & ~stud), (round_ or 0.40 * c, out & stud)):
                if r < 1 or not which.any():
                    continue
                # texels of the corner that lie outside the quarter circle
                cy, cx = np.meshgrid(u, u, indexing="ij")
                cut = ((r - cy) > 0) & ((r - cx) > 0) & ((r - cy) ** 2 + (r - cx) ** 2 > r * r)
                cut = cut[::-dy, ::-dx]
                for y, x in zip(*np.nonzero(which)):
                    ty, tx = np.nonzero(cut)
                    ty, tx = ty + y * c, tx + x * c
                    if not a_s[y, x] and not b_s[y, x]:
                        big[ty, tx] = False
                    else:  # the neighbor that is closer in tone shows through
                        take_a = a_s[y, x] and (not b_s[y, x] or a_l[y, x] >= b_l[y, x])
                        sy[ty, tx], sx[ty, tx] = (y + dy, x) if take_a else (y, x + dx)
    return sy, sx, big


def armor_parts(frame: np.ndarray, solid: np.ndarray, part: np.ndarray, roles: dict, name: str):
    """Takes a piece of armor apart by its outline: shoulders and chest, belt and legs, cuff and sole, the opening of a helmet."""
    part, roles = part.copy(), dict(roles)
    lum = frame[..., :3].astype(np.float32) @ LUM
    bodies = sorted((i for i, r in roles.items() if r == "body"), key=lambda i: -(part == i).sum())
    tint = lambda q: (lambda v: v / max(v.max(), 1))(np.median(frame[q & (lum >= np.median(lum[q]))][:, :3].astype(np.float32), 0))
    for i in bodies[1:]:  # lighter and darker shades of one plate are one plate
        if np.abs(tint(part == i) - tint(part == bodies[0])).max() < 0.42:
            part[part == i] = bodies[0]
    h, w = solid.shape
    if re.search(r"helm|hood|_cap", name) and bodies:  # the opening: dark places that are not the outline
        side = ~ndimage.binary_erosion(np.pad(solid, 1), np.ones((1, 3), bool))[1:-1, 1:-1]
        hole = solid & (lum < 0.6 * np.percentile(lum[solid], 75)) & ~side & (np.mgrid[0:h, 0:w][0] > np.nonzero(solid)[0].min() + 1)
        spots, count = ndimage.label(hole)
        size = np.bincount(spots.ravel(), minlength=count + 1)[1:]
        part[np.isin(part, [i for i, r in roles.items() if r == "dish"])] = bodies[0]
        if count and size.max() >= 5:
            i = max(roles) + 1
            part[spots == size.argmax() + 1], roles[i] = i, "dish"
    plate = solid & np.isin(part, [i for i, r in roles.items() if r == "body"])
    ys, xs = np.nonzero(solid)
    y0, y1 = ys.min(), ys.max()
    yy, xx = np.mgrid[0:h, 0:w]
    new = []
    if re.search(r"chest|tunic|robe|jacket|shirt|_top|torso", name):
        low = xs[ys > (y0 + y1) / 2]
        if len(low) and (low.min() > xs.min() or low.max() < xs.max()):
            new.append(("shoulder", plate & ((xx < low.min() + 1) | (xx > low.max() - 1)) & (yy <= (y0 + y1) / 2)))
    elif re.search(r"legg|pants|trousers|greaves", name):
        split = [y for y in range(y0, y1 + 1) if ndimage.label(solid[y])[1] > 1]
        if split and split[0] > y0:
            new.append(("belt", plate & (yy < min(split[0], y0 + 3))))
    elif re.search(r"boots|shoes|sandals", name):
        new += [("sole", plate & (yy >= y1 - 1)), ("cuff", plate & (yy <= y0 + 1))]
    for role, m in new:
        if m.sum() >= 3 and (plate & ~m).sum() >= 6:
            i = max(roles) + 1
            part[m], roles[i] = i, role
    return part, {i: r for i, r in roles.items() if (part == i).any()}


def _facets(rng, mask: np.ndarray, cell: float, tall: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The flat faces of a cut crystal: random heights joined by triangles. Returns the height, a tone for each face (-1 to 1)
    and the cracks between faces (0 to 1), which run together in a glint."""
    from scipy.interpolate import LinearNDInterpolator
    y, x = np.nonzero(mask)
    height, tone, crack = (np.zeros(mask.shape, np.float32) for _ in range(3))
    if len(y) < 8:
        return height, tone, crack
    a = np.arange(y.min() - 2 * cell, y.max() + 2.01 * cell, cell)
    b = np.arange(x.min() - 2 * cell, x.max() + 2.01 * cell, cell)
    pts = np.stack(np.meshgrid(a, b, indexing="ij"), -1).reshape(-1, 2)
    pts = pts + rng.uniform(-0.42, 0.42, pts.shape) * cell
    made = LinearNDInterpolator(pts, rng.uniform(-tall, tall, len(pts)), fill_value=0)
    height[y, x] = made(y, x)
    net = made.tri
    face = np.full(mask.shape, -1)
    face[y, x] = net.find_simplex(np.stack([y, x], 1).astype(float))
    tone[y, x] = rng.uniform(-1, 1, len(net.simplices))[face[y, x]]
    bright = 0.9 * rng.random((len(net.simplices), 3)) ** 3.2
    inside = ndimage.distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1]
    middle = [q for q in pts if 0 <= int(q[0]) < mask.shape[0] and 0 <= int(q[1]) < mask.shape[1]]
    star = max(middle, key=lambda q: inside[int(q[0]), int(q[1])]) if middle else pts[0]
    lines = np.zeros(mask.shape, np.float32)
    for axis in (0, 1):
        other = np.roll(face, 1, axis)
        q = (other != face) & (face >= 0) & (other >= 0)
        pair = (np.minimum(face, other) * 7 + np.maximum(face, other) * 13)[q] % bright.size
        lines[q] = np.maximum(lines[q], bright.ravel()[pair])
    yy, xx = np.mgrid[0:mask.shape[0], 0:mask.shape[1]]
    near = np.exp(-np.hypot(yy - star[0], xx - star[1]) / (0.9 * cell))
    lines = np.where(lines > 0, np.maximum(lines, 1.0 * near), 0)
    tone = tone - 2.6 * _shift(ndimage.gaussian_filter(lines, 1.5), 2, 2) * mask  # a fold: dark on one side
    crack = 2.3 * ndimage.gaussian_filter(lines, 0.65) + 4.5 * ndimage.gaussian_filter(lines * (0.06 + near ** 1.3), 0.09 * cell)
    far = np.hypot(yy - star[0], xx - star[1]) / cell
    size = min(float(inside.max()) / (0.55 * cell), 1.0)  # a narrow blade has a small one
    crack = crack + size * (1.3 * np.exp(-((far / 0.14) ** 2)) + 0.55 * np.exp(-far / 0.22))
    return height, tone, np.clip(crack, 0, 1) * mask


def tone_step(d: np.ndarray, sort: str, grid: int = 16) -> np.ndarray:
    """How much higher a tone lies than a neighbor that is d levels darker."""
    base, more, _ = STEPS[sort]
    low, full = (3, 8) if grid == 16 else (2, 4)  # on the fine grid small differences of tone carry the squares
    return np.sign(d) * np.clip((np.abs(d) - low) / full, 0, 1) * (base + more * np.clip(np.abs(d) / 90, 0, 1))


def levels(lum: np.ndarray, part: np.ndarray, roles: dict, sort: str, grid: int = 16) -> np.ndarray:
    """The height map of the drawing: how high each pixel lies, in texels at 128 px. Lighter tones are higher, and a part on top
    is higher than what is below it. Neighbors of one tone are one plate. All steps are solved together, so that they agree."""
    joint = STEPS[sort][2]
    h, w = lum.shape
    solid = part > 0
    rank = np.zeros((h, w))
    for i, role in roles.items():
        rank[part == i] = RANK[role]
    a = np.arange(h * w).reshape(h, w)
    pairs = np.concatenate([np.stack([a[:, :-1].ravel(), a[:, 1:].ravel()], 1), np.stack([a[:-1].ravel(), a[1:].ravel()], 1)])
    pairs = pairs[solid.ravel()[pairs].all(1)]
    i, j = pairs.T
    d, over = (lum.ravel()[i] - lum.ravel()[j]), (rank.ravel()[i] - rank.ravel()[j])
    one = (np.abs(d) <= (3 if grid == 16 else 2)) & (over == 0)
    _, plate = connected_components(coo_matrix((np.ones(one.sum()), (i[one], j[one])), shape=(h * w, h * w)), directed=False)
    step = tone_step(d, sort, grid)
    step = np.where(over != 0, np.sign(over) * joint, step)
    force = np.where(over != 0, 4.0, 1.0)
    i, j, step, force = plate[i[~one]], plate[j[~one]], step[~one], force[~one]
    n = plate.max() + 1
    m, v = np.eye(n) * 1e-3, np.zeros(n)
    for x, y, t in ((i, i, 1), (j, j, 1), (i, j, -1), (j, i, -1)):
        np.add.at(m, (x, y), t * force)
    np.add.at(v, i, force * step)
    np.add.at(v, j, -force * step)
    return np.linalg.solve(m, v)[plate].reshape(h, w).astype(np.float32)


def _form(role: str, kind: str, m: np.ndarray, c: float, rng) -> np.ndarray:
    """Height of one part in samples; c samples are one tile. The steps of its outline do not show in the form."""
    soft = ndimage.gaussian_filter(np.pad(m, 1).astype(np.float32), 0.55 * c) > 0.5
    soft = soft if (soft[1:-1, 1:-1] & m).sum() > 0.5 * m.sum() else np.pad(m, 1)
    d = ndimage.distance_transform_edt(soft)[1:-1, 1:-1].astype(np.float32)
    d = ndimage.gaussian_filter(d, 0.10 * c)
    top = max(float(np.percentile(d[m], 97)), 0.3 * c)
    bar = np.sqrt(np.clip(1 - (1 - np.clip(d / top, 0, 1)) ** 2, 0, 1)) * top
    if role == "blade":  # two ground faces that meet in a ridge, and a steeper cutting edge
        z = 0.34 * d + 0.25 * np.minimum(d, 0.55 * c)
    elif role in ("handle", "string", "hook"):
        z = 0.62 * bar
    elif role == "pommel":
        z = 0.55 * bar
    elif role == "gem":
        z = 0.75 * np.minimum(d, 0.9 * c)
    elif role == "orb":
        y, x = np.nonzero(m)
        cy, cx, ry, rx = (y.min() + y.max()) / 2, (x.min() + x.max()) / 2, np.ptp(y) / 2 + 1, np.ptp(x) / 2 + 1
        yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
        z = 0.62 * min(ry, rx) * np.sqrt(np.clip(1.10 - ((yy - cy) / ry) ** 2 - ((xx - cx) / rx) ** 2, 0.03, None))
    elif role == "dish":
        z = -0.10 * np.minimum(d, 1.5 * c)
    elif role == "lump":
        z = 0.45 * bar
    elif role == "head":  # a plate that is ground toward its edge
        z = 0.42 * np.minimum(d, 1.1 * c) + 0.10 * d
    elif role in ("guard", "belt", "sole", "cuff"):
        z = 0.50 * np.minimum(d, 0.7 * c) + 0.10 * d
    else:  # a plate that bulges a little
        r = max(top, 1.5 * c)
        z = 0.20 * np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1)) * r + 0.25 * np.minimum(d, 0.6 * c)
    return z


def _pool(a: np.ndarray, f: int) -> np.ndarray:
    h, w = a.shape[:2]
    return a.reshape(h // f, f, w // f, f, *a.shape[2:]).mean((1, 3))


def _unit(q: np.ndarray) -> np.ndarray:
    return q / max(float(q.std()), 1e-3)


def _axis(m: np.ndarray) -> np.ndarray:
    """Direction (y, x) in which a part is long."""
    y, x = np.nonzero(m)
    return np.linalg.eigh(np.cov(np.stack([y, x]).astype(np.float32)) + 1e-3 * np.eye(2))[1][:, 1] if len(y) > 20 else np.array([0.0, 1.0])


def _fibres(rng, size: int, v: np.ndarray, long: float, thin: float, bend: np.ndarray | float = 0.0) -> np.ndarray:
    """Noise that is stretched along v."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    along, across = yy * v[0] + xx * v[1], yy * v[1] - xx * v[0] + bend
    q = rng.standard_normal((256, 256)).astype(np.float32)
    return _unit(ndimage.map_coordinates(q, [across / thin % 256, along / long % 256], order=1, mode="grid-wrap"))


def _scratches(rng, m: np.ndarray, count: int, scale: float) -> np.ndarray:
    """Fine straight scratches (0 to 1), most of them in about one direction."""
    size = m.shape[0]
    out = np.zeros((size, size), np.float32)
    spots = np.argwhere(m)
    main = rng.uniform(0, np.pi)
    for _ in range(count if len(spots) else 0):
        y, x = spots[rng.integers(len(spots))]
        a, long = main + rng.normal(0, 0.45), rng.uniform(5, 16) * scale
        t = np.arange(-long / 2, long / 2, 0.5)
        yy, xx = np.rint(y + np.sin(a) * t).astype(int), np.rint(x + np.cos(a) * t).astype(int)
        q = (yy >= 0) & (yy < size) & (xx >= 0) & (xx < size)
        out[yy[q], xx[q]] = np.maximum(out[yy[q], xx[q]], rng.uniform(0.4, 1.0) * (1 - np.abs(t[q]) / (0.5 * long + 1)))
    return out


def surface(rng, kind: str, f0, role: str, m: np.ndarray, scale: float):
    """What the surface of one part looks like: (brightness in levels, relief in texels, gloss). At 64 px it has less and larger grain."""
    size = m.shape[0]
    small = scale < 0.75
    white = lambda: rng.standard_normal((size, size)).astype(np.float32)
    speck = lambda soft=0.55: _unit(white() + soft * _unit(ndimage.gaussian_filter(white(), 0.8)))
    cloud = lambda cell: _unit(_cloud(rng, size, max(cell * scale, 2.0)))
    k = 0.85 if small else 1.0
    area = m.sum() / (64 * scale * scale)  # in tiles
    zero = np.zeros((size, size), np.float32)
    if kind == "metal" and f0 == 231:  # gold is soft: round dents, few specks
        dent = ndimage.gaussian_filter(cloud(3.6), 0.5 * scale)
        lines = _scratches(rng, m, int(area * 0.25) + 1, scale)
        return 6.5 * k * speck() + 5.0 * dent + 4.5 * cloud(9) + 16 * lines, 0.20 * dent + 0.08 * k * speck() - 0.3 * lines, 6 * dent
    if kind == "metal" and f0 == 255:  # netherite: dark and matte, with pits
        pit = np.clip(cloud(2.6) - 1.25, 0, 1.2)
        lines = _scratches(rng, m, int(area * 0.35) + 1, scale)
        worn = np.clip((cloud(4) - 0.5) / 0.3, 0, 1)
        return 5.0 * k * speck(0.8) + 3.4 * cloud(8) - 9 * pit + 9 * worn + 17 * lines, 0.25 * worn - 0.7 * pit - 0.3 * lines, -5 * np.abs(speck())
    if kind == "metal":  # iron, steel: the skin is worn off in patches, and scratched
        q = _unit(0.75 * cloud(5.5) + 0.50 * cloud(2.4) + (0.10 if small else 0.20) * white())  # with a ragged edge
        worn, left = np.clip((q - 0.55) / 0.22, 0, 1), np.clip((-q - 0.75) / 0.22, 0, 1)  # dull hollows, and bright skin that is left
        lines = _scratches(rng, m, int(area * (0.35 if small else 0.60)) + 1, scale)
        return 6.6 * k * speck() + 4.5 * cloud(10) - 19 * worn + 15 * left + 28 * lines, 0.08 * k * speck() - 0.24 * worn + 0.20 * left - 0.35 * lines, -26 * worn + 10 * left + 24 * lines
    if kind == "wood":
        v = _axis(m) if role in ("handle", "blade", "head") else np.array([1.0, 0.0])
        bend = 1.1 * scale * cloud(9)
        fibre = _fibres(rng, size, v, 15 * scale, max(1.25 * scale, 1.0), bend)
        pore = np.clip(_fibres(rng, size, v, 7 * scale, max(1.0 * scale, 1.0), bend) - 1.3, 0, 1.5)
        return 6.4 * fibre - 10 * pore + 4.0 * k * speck() + 2.5 * cloud(9), 0.15 * fibre - 0.3 * pore, 5 * fibre
    if kind == "leather":  # a net of fine creases
        q, w = cloud(5), cloud(3.6)
        crease = np.maximum(np.clip(1 - np.abs(q) / 0.20, 0, 1), 0.7 * np.clip(1 - np.abs(w) / 0.18, 0, 1))
        return 3.4 * k * speck() + 3.5 * cloud(8) - 9 * crease, -0.65 * crease, -12 * crease
    if kind == "stone":
        chip = np.clip(cloud(3.4) - 1.0, 0, 1)
        return 8.4 * k * speck(0.8) + 4.5 * cloud(8) - 9 * chip, 0.22 * speck(0.8) - 0.8 * chip, -8 * chip
    if kind in ("crystal", "glass"):  # clean
        return (4.4 if kind == "crystal" else 3.4) * k * speck() + (4.6 if kind == "crystal" else 2.6) * cloud(9), zero, zero
    if kind == "bone":
        line = _fibres(rng, size, _axis(m), 12 * scale, max(1.3 * scale, 1.0))
        return 2.4 * k * speck() + 3.0 * cloud(9) + 1.6 * line, 0.08 * line, zero
    if kind in ("cloth", "cord"):  # threads
        yy, xx = np.mgrid[0:size, 0:size]
        weave = zero if small else np.where((yy + xx) % 2 == 0, 1.0, -1.0).astype(np.float32) * np.where((yy // 2) % 2 == 0, 1, 0.5)
        return 2.6 * weave + 6.0 * k * speck() + 3 * cloud(8), 0.12 * weave, zero
    if kind == "food":  # crumbs and pores
        pore = np.clip(cloud(2.8) - 1.1, 0, 1.2)
        return 10.0 * k * speck(0.8) + 4 * cloud(7) - 10 * pore, 0.20 * speck(0.8) - 0.8 * pore, -8 * pore
    return 5.0 * k * speck() + 4.5 * cloud(8), 0.15 * speck(), zero


def split_by_shape(solid: np.ndarray, part: np.ndarray, roles: dict) -> tuple[np.ndarray, dict]:
    """A tool drawn in one color: its parts are told apart by how wide it is along the line from lower left to upper right."""
    if solid.shape != (16, 16) or not set(roles.values()) <= {"blade", "head"}:
        return part, roles
    main, role = max(roles), max(roles.items(), key=lambda q: (part == q[0]).sum())[1]
    yy, xx = np.mgrid[0:16, 0:16]
    u, v = (xx - yy + 16) // 2, xx + yy
    steps = np.unique(u[solid])
    if len(steps) < 10 or abs(float(np.median(v[solid])) - 15) > 3.5:
        return part, roles
    wide = np.array([np.ptp(v[solid & (u == i)]) / 2 + 1 for i in steps])
    new = part.copy()
    if role == "blade":
        usual = float(np.median(wide[len(wide) // 2:]))
        low = wide[1:int(0.55 * len(wide))]
        if low.max() < usual + 1.5:
            return part, roles
        at = 1 + int(low.argmax())
        a = b = at
        while a > 1 and wide[a - 1] > usual + 0.5:
            a -= 1
        while b < len(wide) - 1 and wide[b + 1] > usual + 0.5:
            b += 1
        if a < 2 or b - a > 5:
            return part, roles
        new[solid & (u >= steps[a]) & (u <= steps[b])] = main + 1
        new[solid & (u < steps[a])] = main + 2
        return new, {**{i: r for i, r in roles.items() if (new == i).any()}, main + 1: "guard", main + 2: "handle"}
    shaft = float(np.median(wide[1:len(wide) // 2]))
    thick = np.nonzero(wide[3:] > shaft + 1.5)[0]
    if shaft > 4 or not len(thick) or thick[0] < 2:
        return part, roles
    new[solid & (u < steps[thick[0] + 3])] = main + 1
    return new, {**{i: r for i, r in roles.items() if (new == i).any()}, main + 1: "handle"}


def bow_grip(solid: np.ndarray, part: np.ndarray, roles: dict) -> tuple[np.ndarray, dict]:
    """The grip in the middle of a bow: a raised part of its limbs."""
    if solid.shape != (16, 16) or "guard" in roles.values():
        return part, roles
    limbs = np.isin(part, [i for i, r in roles.items() if r in ("head", "handle", "body")])
    yy, xx = np.mgrid[0:16, 0:16]
    along, out = xx + 15 - yy, xx + yy
    middle = limbs & (np.abs(along - 15) <= 2)
    if not middle.any():
        return part, roles
    grip = middle & (out <= out[middle].min() + 4)
    if not 3 <= grip.sum() <= 14 or (limbs & ~grip).sum() < 12:
        return part, roles
    i = max(roles) + 1
    part = np.where(grip, i, part)
    return part, {**{j: r for j, r in roles.items() if (part == j).any()}, i: "guard"}


def find_parts(frame: np.ndarray, name: str, path: str, params: dict, sub, stats):
    """(part number of each pixel, {number: role}, {number: (material, f0)})"""
    from scripts.pixlli import double_grid as D
    from scripts.pixlli import pixlli_engine as eng
    solid = frame[..., 3] > CLEAR
    twice = _up(frame, 2)
    armor = bool(ARMOR.search(name))
    if D.TOOL.search(name) and not armor:
        wood = eng._segment_mask(frame, params["segment"], stats) if sub else np.zeros(solid.shape, bool)
        big, roles = D.tool_parts(frame, wood, twice.copy(), name)
    else:
        big, roles = D.item_parts(twice, name)
        if ROUND.search(name):
            big, roles = _up(solid, 2).astype(int), {1: "orb"}
    part = np.where(big[::2, ::2] > 0, big[::2, ::2], big[1::2, 1::2])
    roles = {i: r for i, r in roles.items() if (part == i).any()}
    if (solid & (part == 0)).any():
        iy, ix = ndimage.distance_transform_edt(part == 0, return_distances=False, return_indices=True)
        part = np.where(solid, part[iy, ix], 0)
    if not armor and D.TOOL.search(name) and not D.STRUNG.search(name):
        part, roles = split_by_shape(solid, part, roles)
    elif re.search(r"(^|[^s])bow(_|\.|$)", name) and "crossbow" not in name:
        part, roles = bow_grip(solid, part, roles)
    if armor:
        part, roles = armor_parts(frame, solid, part, roles, name)
    # the end of a wooden shaft that shows in a head of another material belongs to the shaft
    grip = [i for i, r in roles.items() if r == "handle"]
    rgb = frame[..., :3].astype(np.float32)
    hue, sat, val = eng._hsv(rgb)
    brown = solid & (hue >= 14) & (hue <= 46) & (sat > 0.45) & (val < 185)
    for i in [i for i, r in roles.items() if r in ("head", "guard")] if grip else []:
        q = part == i
        if (brown & q).sum() < 0.35 * q.sum() and (brown & (part == grip[0])).sum() > 0.6 * (part == grip[0]).sum():
            part = np.where(brown & q, grip[0], part)
    made = D.materials(_up(part, 2), roles, twice, params, name, path or name)
    for q, kind in STUFF:
        if q.search(name) and not armor and not D.TOOL.search(name):
            made = {i: (kind, None) if m[0] in ("wood", "stone", "plain", "leather") or kind == "bone" else m for i, m in made.items()}
    if "netherite" in name:  # no such metal in the list of LabPBR: it mirrors in its own dark color
        made = {i: ("metal", 255) if m[0] == "metal" else m for i, m in made.items()}
    if armor:  # inside a helmet it is the same metal
        plate = max((i for i, role in roles.items() if role == "body"), key=lambda i: (part == i).sum(), default=None)
        made = {i: made[plate] if roles[i] == "dish" and plate is not None else m for i, m in made.items()}
    shiny = TINTED.search(name)
    for i, role in roles.items():  # dark gold and copper look like wood, but a guard or a helmet of them is metal
        if shiny and (armor or role != "dish") and role not in ("handle", "string", "gem", "orb") and made[i][0] in ("wood", "leather", "plain", "bone"):
            made[i] = ("metal", 234 if "copper" in shiny.group() else 231)
    return part, roles, made


def render(frame: np.ndarray, name: str, path: str, params: dict, sub, stats, spec0: np.ndarray, seed: int = 0, size: int = 128, grid: int = 16):
    """(albedo, normal, specular) of one 16 x 16 frame. spec0: the gloss map of the engine for this frame, at this size.
    grid 32: the thing is first drawn again on squares of half the size (grid32.py)."""
    from scripts.pixlli import double_grid as D
    small, roles, made = find_parts(frame, name, path, params, sub, stats)
    if grid == 32:
        from scripts.pixlli import grid32
        frame, small = grid32.draw(frame, name, small, roles, made, seed)
        roles = {i: role for i, role in roles.items() if (small == i).any()}
    c = size // frame.shape[0]  # texels across one tile
    px = size // 16  # texels across one pixel of the old drawing: the size of forms and materials does not change with the grid
    half = size < 96
    rng = np.random.default_rng(seed)
    scale, f = size / 128, FINE
    solid = frame[..., 3] > CLEAR
    sy, sx, big = tiles(frame, c, 0.5 if grid == 32 else None)  # on the fine grid a corner is sharp
    sort = "armor" if ARMOR.search(name) else "tool" if D.TOOL.search(name) else "other"
    wander, uneven = WORN[sort] if grid == 16 else (0.0, 0.5 * WORN[sort][1])  # a square of 4 texels has no room for a worn edge
    # the edges between plates are worn: their height wanders by a texel here and there; the colors stay square
    yy, xx = np.mgrid[0:size, 0:size]
    off = [np.rint(wander * max(scale, 0.7) * _unit(ndimage.gaussian_filter(rng.standard_normal((size, size)), 0.8))).clip(-1, 1).astype(int) for _ in range(2)]
    yy, xx = (yy + off[0]).clip(0, size - 1), (xx + off[1]).clip(0, size - 1)
    yy, xx = np.where(big[yy, xx] & big, yy, np.mgrid[0:size, 0:size][0]), np.where(big[yy, xx] & big, xx, np.mgrid[0:size, 0:size][1])
    hy, hx = sy[yy, xx], sx[yy, xx]
    color = frame[sy, sx, :3].astype(np.float32)
    alpha = np.where(big, frame[sy, sx, 3], 0)
    level = color @ LUM
    part = np.where(big, small[sy, sx], 0)

    # ---- height, in texels at 128 px, f samples per texel
    n, cf = size * f, px * f
    unit = f * scale  # samples per texel at 128 px
    fine = _up(part, f)
    height = np.zeros((n, n), np.float32)
    faces, tint, cracks = (np.zeros((n, n), np.float32) for _ in range(3))
    stone = np.isin(fine, [i for i, role in roles.items() if made[i][0] == "crystal" and role != "orb"])
    if stone.any() and grid == 32:  # cut once, for 128 px, so that both sizes show the same faces and cracks
        cut = _up(np.isin(small, np.unique(fine[stone])), 128 // grid * f)
        faces, tint, cracks = (_pool(q, 128 // size) * stone for q in _facets(np.random.default_rng([seed, 7]), cut, 2.5 * 8 * f, 0.55 * 8))
    elif stone.any():  # the faces run on across the parts
        faces, tint, cracks = _facets(rng, stone, 2.5 * cf, 0.55 * cf / unit)
    riders = ("lump", "dish", "gem")  # these lie on or in another part: first that part runs on below them
    below = np.isin(fine, [i for i, role in roles.items() if role in riders])
    for i, role in sorted(roles.items(), key=lambda q: q[1] in riders):
        m = fine == i
        if not m.any():
            continue
        if role in riders:
            height[m] += (FULL.get(role, 0.10) * _form(role, made[i][0], m, cf, rng) / unit)[m]
        else:
            full = m | below
            spots, _ = ndimage.label(full)
            full &= np.isin(spots, np.unique(spots[m]))
            z = FULL.get(role, 0.10) * _form(role, made[i][0], full, cf, rng) / unit
            height[m] = z[m]
            height[below & full] = np.maximum(height, z)[below & full]
    height = height + faces

    # ---- tiles lie at different heights: a lighter tone is higher, and a part on top is higher than what is below it.
    # The wall between two heights covers one texel on each side and falls one way on both; if both sides fell, it would be a groove.
    lum = np.where(solid, frame[..., :3].astype(np.float32) @ LUM, -99.0)
    tile = sy * frame.shape[1] + sx
    lie = levels(lum, small, roles, sort, grid)[hy, hx]
    shade = lum[hy, hx]
    wear = np.clip(1 + uneven * _unit(ndimage.gaussian_filter(rng.standard_normal((size, size)), 0.9 * scale)), 0.10, 2.1).astype(np.float32)
    gx, gy, rim, outer = (np.zeros((size, size), np.float32) for _ in range(4))
    rank = np.full((size, size), -9, np.float32)
    for i, role in roles.items():
        rank[part == i] = RANK[role]
    joint = np.zeros((size, size), np.float32)
    near = ndimage.distance_transform_edt(np.pad(big, 1))[1:-1, 1:-1]
    ball = np.isin(part, [i for i, role in roles.items() if role == "orb" and made[i][0] == "glass"]) & ("eye" not in name)
    calm = np.where(ball, np.clip(1 - (near / px - 1.2), 0.1, 1) * 0.7, 1.0)
    for dy, dx in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        there = _shift(big, dy, dx, fill=False)
        edge = big & there & (rank != _shift(rank, dy, dx, fill=-9))
        drop, want = lie - _shift(lie, dy, dx), 0.8 * tone_step(shade - _shift(shade, dy, dx), sort, grid)
        drop = np.where(~edge & (drop * np.sign(want) < np.abs(want)), want, drop)  # where the steps do not add up, each one still shows
        drop = np.where(there, drop, 0.82) * big * calm * wear
        over = rank - _shift(rank, dy, dx, fill=-9)
        joint = np.maximum(joint, edge & (over > 0))
        if grid == 32 and half:  # a square of 2 texels: only the higher one of two squares slopes, so the lower one stays flat and both stay apart
            gx, gy = gx - 0.75 * dx * np.maximum(drop, 0), gy - 0.75 * dy * np.maximum(drop, 0)
        else:
            force = 0.5 if grid == 16 else 0.58
            gx, gy = gx - force * dx * drop, gy - force * dy * drop
        rim = np.maximum(rim, np.abs(drop) * np.where(drop > 0, 0.6, 1.0))  # the foot of a wall is darker than its top
        outer = np.maximum(outer, big & ~there)
    if grid == 16 and half:  # at half the size a wall of one texel is a quarter of the tile: a little gentler
        gx, gy, rim = 0.95 * gx, 0.95 * gy, 0.9 * rim

    # ---- occlusion: the part below is shaded along a joint
    dark = np.zeros((size, size), np.float32)
    runs = np.ones((size, size), np.float32)  # a part runs on flat below the part that lies on it
    for top in sorted(set(rank[big]))[1:]:
        upper = big & (rank >= top)
        low = big & (rank < top)
        far = ndimage.distance_transform_edt(~upper)
        step = np.clip((top - rank) / 2, 0.6, 1.2)
        runs = np.where(low, np.minimum(runs, np.clip((far - 1) / (3.5 * scale), 0, 1)), runs)
        dark = np.maximum(dark, np.where(low, step * np.exp(-np.maximum(far - 1, 0) / (2.6 * max(scale, 0.7))), 0))
    dark = np.clip(dark, 0, 1)
    fill = lie[tuple(ndimage.distance_transform_edt(~big, return_distances=False, return_indices=True))]
    deep = sum(np.clip(ndimage.gaussian_filter(fill, q * scale) - fill, 0, 1) for q in (1.2, 3.0))  # what lies lower than its surroundings

    # ---- slopes
    hy, hx = np.zeros((size, size), np.float32), np.zeros((size, size), np.float32)
    for i in roles:  # inside each part on its own, so joints do not blur
        m = fine == i
        if not m.any():
            continue
        iy, ix = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True)
        wall = ndimage.gaussian_filter(height[iy, ix], 0.35 * f)
        q = part == i
        for out, g in zip((hy, hx), np.gradient(wall)):
            out[q] = (_pool(g, f) * unit)[q]
    steep = np.hypot(hx, hy)
    k = runs * 0.75 * np.tanh(steep / 0.75) / np.maximum(steep, 1e-6)
    gx, gy = gx + hx * k, gy + hy * k

    # ---- surface
    grit, bump, sheen, differ = (np.zeros((size, size), np.float32) for _ in range(4))
    pits = rng.standard_normal((size, size)).astype(np.float32).clip(-2.6, 2.6)
    pits = pits * np.abs(pits) / 1.6  # most of it is fine, with single pits and grains
    spec = np.zeros((size, size, 4), np.float32)
    spec[..., 3] = spec0[..., 3]  # glow
    crystal, solid_kind = (np.zeros((size, size), bool) for _ in range(2))  # solid_kind: hard things, where relief is baked in
    curve = level.copy()
    for i, role in roles.items():
        m = part == i
        if not m.any():
            continue
        kind, f0 = made[i]
        gloss, polish, f0_fixed, vary = LOOK[kind]
        if kind == "metal" and f0 in GLOSS_OF:
            gloss, polish = GLOSS_OF[f0]
        differ[m] = vary
        for out, q in zip((grit, bump, sheen), surface(rng, kind, f0, role, m, scale)):
            out[m] = q[m]
        bump[m] += ((0.6 if scale < 0.75 else 1.0) * (0.5 if sort == "tool" else 1.0) * ROUGH.get(kind, 0.15) * pits)[m]
        if sort == "other" and (kind == "metal" or re.search(r"sherd|disc", name)):
            grit[m] *= 0.55  # small works, not a worn plate
        crystal |= m & (kind == "crystal")
        solid_kind |= m & (kind in ("metal", "leather"))
        at, steep = TONE_OF.get(f0, TONE["metal"]) if kind == "metal" else TONE[kind]
        curve[m] = np.maximum(at + steep * (level[m] - 100), 0.55 * level[m])
        lo, hi = gloss
        lit = np.clip((level[m] - np.percentile(level[m], 10)) / max(float(np.ptp(np.percentile(level[m], (10, 95)))), 30.0), 0, 1)
        spec[m, 0] = lo + (hi - lo) * lit
        if role in ("blade", "head", "guard", "pommel", "shoulder", "belt", "cuff", "sole", "body") and kind != "food":
            # an edge is polished by use: the cutting edge of a blade a whole tile wide, other edges only their rim
            wide = (1.15 * px) if role in ("blade", "head") else 0.35 * px
            shine = np.clip((wide - near) / (0.25 * px) + 0.5, 0, 1)
            spec[..., 0] = np.where(m, spec[..., 0] + shine * (polish - spec[..., 0]), spec[..., 0])
        spec[m, 1] = f0 if kind == "metal" else f0_fixed
        if role == "orb" and kind == "glass" and "eye" not in name:  # a polished ball: the tiles melt into each other inside
            w = np.where(m, 1.0, 0.0)[..., None]
            melt = ndimage.gaussian_filter(color * w, (0.55 * px, 0.55 * px, 0)) / np.maximum(ndimage.gaussian_filter(w, (0.55 * px, 0.55 * px, 0)), 1e-3)
            inner = np.clip(near / px - 1.6, 0, 1)[..., None] * w
            color = color + inner * (melt - color)
    gain = curve / np.maximum(level, 1)
    color = color * gain[..., None]
    level = color @ LUM
    if grid == 32:  # the surface must not drown the squares
        bump, grit = (0.5 if half else 0.6) * bump, 0.7 * grit
    relief = ndimage.gaussian_filter(bump, 0.5)
    by, bx = np.gradient(relief)
    grit = grit + 14 * np.clip(by + bx, -0.7, 0.7) * solid_kind
    other = rng.standard_normal(frame.shape[0] * frame.shape[1]).astype(np.float32).clip(-1.6, 1.6)[tile]
    add = grit * np.clip(0.72 + level / 420, 0, 1.25)
    knee = np.where(level > 225, (225 + 0.5 * (level - 225)) / np.maximum(level, 1), 1.0)  # no tile is plain white: its surface shows
    edge = np.where(outer > 0, 1.0, np.where(near <= 2.0, 0.3, 0)) if not half else 0.6 * outer
    add = add + edge * (9 + 30 * crystal)
    # where two tones meet, the rim of the lighter tile is a little lighter and the darker tile next to it a little darker
    lighter, darker = {8: ((0.5, 4.4, 1.2), (-6.5, -4.8, -1.4)), 4: ((3.0,), (-5.5,)), 2: ((2.0,), (-4.5,))}[c]
    if grid == 32 and not half:
        lighter, darker = (2.4, 2.2), (-6.2, -2.4)
    at = np.arange(size) % c
    for dy, dx in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        step = (_shift(lum, dy, dx, fill=-99.0) - lum)
        step = np.where(_shift(solid, dy, dx, fill=False) & solid, step, 0)
        force = np.clip((np.abs(step) - 6) / 34, 0, 1)
        t = at if dx + dy < 0 else c - 1 - at
        t = np.broadcast_to(t[None, :] if dx else t[:, None], (size, size))
        for j, (a, b) in enumerate(zip(lighter, darker)):
            q = (t == j) & big
            add = add + np.where(q, _up(np.where(step < 0, a, b) * force, c), 0) * calm
    light = np.maximum(level, 14)
    color = color * (knee * (1 + differ * other) * (1 - 0.07 * dark - 0.20 * np.minimum(deep, 1)) * (1 + np.clip(add / light, -0.6, 1.5)))[..., None]
    if crystal.any():
        tint, cracks = _pool(tint, f), _pool(cracks, f)
        color = color * np.where(crystal, 1 + np.clip(0.15 * tint, -0.34, 0.2), 1)[..., None]
        glint = np.where(crystal, np.clip(1.1 * cracks, 0, 1) * np.clip(0.34 + level / 190, 0, 1), 0)[..., None]
        color = color + glint * (np.array([235, 255, 252]) * 0.55 + 0.45 * color * (255 / np.maximum(color.max(-1, keepdims=True), 40)) - color)
    albedo = np.dstack([np.clip(np.rint(color), 0, 255), alpha]).astype(np.uint8)
    albedo[~big] = 0

    by, bx = np.gradient(ndimage.gaussian_filter(bump, 0.38))
    if scale < 0.75:  # the same relief on half the texels is steeper
        by, bx = (0.5 if grid == 16 else 0.28) * by, (0.5 if grid == 16 else 0.28) * bx
    gx, gy = gx + 0.55 * bx, gy + 0.55 * by
    nz = 1 / np.sqrt(1 + gx * gx + gy * gy)
    normal = np.dstack([127.5 - 127.5 * gx * nz, 127.5 - 127.5 * gy * nz, 252 - 18 * np.minimum(rim, 1) - 26 * np.minimum(deep, 1) - 88 * dark + 5 * np.clip(bump, -2, 0), np.full((size, size), 255)])
    normal = np.clip(np.rint(normal), 0, 255).astype(np.uint8)
    normal[~big] = (128, 128, 255, 255)
    spec[..., 0] = (spec[..., 0] + sheen + 22 * joint) * (1 - 0.12 * np.minimum(rim, 1) * (1 - joint) - 0.30 * dark)
    spec[..., 0] = np.clip(spec[..., 0], 5, 254)
    # ---- glow: bright places more than dark ones
    glow = next((v for q, v in GLOW if q.search(name)), 0)
    shown = albedo[..., :3].max(-1).astype(np.float32)
    top = max(float(np.percentile(shown[big], 97)), 1.0)
    for i, role in roles.items():
        v = glow if role not in ("handle", "string") else 0
        if role == "gem":
            v = max(v, GEM_GLOW)
        q = (part == i) & (spec[..., 3] == 255)
        if v and q.any():
            light = v * np.clip((shown / top - 0.35) / 0.65, 0, 1) ** 1.5
            spec[..., 3] = np.where(q & (light >= 2), np.minimum(light, 254), spec[..., 3])
    spec[~big] = (0, 0, 0, 255)
    return albedo, normal, np.clip(np.rint(spec), 0, 255).astype(np.uint8)


def process(rgba: np.ndarray, namespace: str, rel_path: str, spec="auto", target: int = 128, meta=None, kind: str = "item", grid: int = 16):
    """Same contract as pixlli_engine.process_texture, for 16 x 16 item drawings (also strips of such frames)."""
    import zlib

    from scripts.pixlli import pixlli_engine as eng
    a0, n0, s0, info = eng.process_texture(rgba, namespace, rel_path, kind, spec, target, meta)
    fw, fh = info["frame"]
    if kind != "item" or fw != 16 or fh != 16 or info["out_frame"][0] % 16:
        return a0, n0, s0, info
    _, params, sub = eng.resolve_params(spec, namespace, rel_path, kind, rgba)
    stats = eng._global_stats(rgba, params, sub)
    seed = zlib.crc32(f"{namespace}:{rel_path}".encode())
    size = info["out_frame"][0]
    name = rel_path.rsplit("/", 1)[-1]
    out = [a0.copy(), n0.copy(), s0.copy()]
    for j in range(rgba.shape[0] // 16):
        for i in range(rgba.shape[1] // 16):
            frame = rgba[16 * j:16 * j + 16, 16 * i:16 * i + 16]
            sl = (slice(j * size, (j + 1) * size), slice(i * size, (i + 1) * size))
            if not (frame[..., 3] > CLEAR).any():
                continue
            maps = render(frame, name, rel_path, params, sub, stats, s0[sl], seed, size, grid)
            for q, m in zip(out, maps):
                q[sl] = m
    return out[0], out[1], out[2], info
