#!/usr/bin/env python3
"""16x16 pixel art for the 24 Advanced Specialization Crests.

A Crest is a cut shield-shaped rune stone, split along a diagonal: the top-left half of the frame
carries the colours of the first parent's main path, the bottom-right half those of the second.

Run: uv run --with pillow scripts/paths/generate_crests.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from generate_textures import C, FRAMES, OUT_DIR, check_grid, rgba  # noqa: E402
from registry import HYBRIDS, SPECIAL  # noqa: E402

SHEET_PATH = Path.home() / ".cache/vyx-testserver/crests-sheet.png"

# First and last filled column of every row: clipped top corners, straight sides, pointed foot.
SHAPE = [
    (3, 12), (1, 14), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15), (0, 15),
    (0, 15), (0, 15), (0, 15), (1, 14), (2, 13), (3, 12), (5, 10), (7, 8),
]
OUTLINE = (18, 14, 22)
FIELD = (34, 30, 42)
FIELD_DEEP = (26, 22, 32)

# Symbols: 10x10, placed at (3, 2). The dark outline around them is added by code.
SYMBOLS = {
    "technomancer": [  # circuit star: a bright core wired to four nodes
        "....CC....",
        "....CC....",
        "..P.cc.P..",
        "...PCCP...",
        "CCcCWWCcCC",
        "CCcCWWCcCC",
        "...PCCP...",
        "..P.cc.P..",
        "....CC....",
        "....CC....",
    ],
    "spellwright": [  # brass cog holding an enchanting gem
        "....YY....",
        ".Y.YYYY.y.",
        "..YYMMyy..",
        ".YYMWMPyy.",
        "YYMWMMPPyy",
        "YYMMMPPpyy",
        ".YYMPPpyy.",
        "..yyPpyy..",
        ".y.yyyy.y.",
        "....yy....",
    ],
    "soulmachinist": [  # bound spirit with a reactor core
        "...WWWL...",
        "..WWWWWL..",
        ".WWKWWKWL.",
        ".WWKWWKWL.",
        ".WWWWWWLL.",
        "CWWeggeLLc",
        "CWWgWWgLLc",
        ".WWeggeLc.",
        ".CCCCCccc.",
        ".C..Cc..c.",
    ],
    "bloodengineer": [  # riveted copper tank of blood with a side pipe
        ".OOOOOOO..",
        "OBBBBBBBb.",
        ".L.....L..",
        ".LRRRRRLOO",
        ".LWRRRrL.O",
        ".LWRRRrL.O",
        ".LRRRRrLOO",
        ".LRRRrrL..",
        "OBBBBBBBb.",
        "bbbbbbbbbb",
    ],
    "siegemaster": [  # pale stone tower on wheels with a black cannon run far out
        "LL.LL.....",
        "LL.LL.....",
        "LLLLLG....",
        "LGGGGG....",
        "SSSSSSSSOO",
        "SLLSSSSSOy",
        "LGGGGG....",
        "LGGGGG....",
        "yYy..yYy..",
        "yby..yby..",
    ],
    "powertrooper": [  # pressurised chestplate with a glowing tank
        "LWL....LLG",
        "LWLL..LLGG",
        "LWLLLLLLGG",
        "GGLLccLLSS",
        "..LcCCcL..",
        "..LcWCcG..",
        "..LcCCcG..",
        "..LLccGG..",
        "..GOGGOS..",
        "..SSSSSS..",
    ],
    "dragonsmith": [  # anvil in dragon fire
        "....R.....",
        "...RR..R..",
        "..ROR.RR..",
        "..ROORROR.",
        ".ROYYOYOR.",
        "LWWLLLLLLL",
        ".GLLLLLLGG",
        "...SGGGS..",
        "...LLLGG..",
        "..LGGGGGS.",
    ],
    "rocketeer": [  # rocket circled by an atom orbit
        "....RR....",
        "...RRRr...",
        "...WWLG...",
        ".ggWCcGgg.",
        "g..WCcG..g",
        "g..WWLG..e",
        ".ggWWLGee.",
        "..RWWLGr..",
        ".RROYYOrr.",
        "....OO....",
    ],
    "railmagnate": [  # crown over steel rails and sleepers running into the distance
        "Y...YY...y",
        "YY.YYYY.yy",
        "YYYYRRYYyy",
        "yyyyyyyyyy",
        "..........",
        "..WbBBbW..",
        "..W....W..",
        ".WbBBBBbW.",
        ".W......W.",
        "WbBBBBBBbW",
    ],
    "moonseer": [  # crescent moon cradling a silver wolf's paw
        "..YYY.....",
        ".YYy......",
        "YYy..W..W.",
        "YYy.WL.WL.",
        "YYy.......",
        "YYy..WWL..",
        "YYy.WWWLG.",
        "YYYy.LGG..",
        ".YYYyyyyy.",
        "..yyyyyy..",
    ],
    "warlock": [  # horned orb of pact fire
        "R........R",
        "RR......rr",
        "rRR....Rrr",
        ".rRPPPPRr.",
        "..PMMPPp..",
        ".PMWMPPPp.",
        ".PMMPPPPp.",
        ".PPPPPPpp.",
        "..PPPPpp..",
        "...pppp...",
    ],
    "plaguewitch": [  # flask of plague with a skull floating in it
        "...BBBb...",
        "...LLLL...",
        "....LL....",
        "..LLggLL..",
        ".LgWWWWgL.",
        "LggKWWKgeL",
        "LggWWWWgeL",
        "LgggWWgeeL",
        ".LegKKeeL.",
        "..LLLLLL..",
    ],
    "thaumicwarrior": [  # steel sword beside a violet rune
        ".......WWW",
        "......WWLG",
        ".PP..WWLG.",
        "PMMPWWLG..",
        "PMPYWLG...",
        ".PPYyG....",
        "...bYY....",
        "..bb.Y.PP.",
        ".bb...PMMP",
        "YY.....PP.",
    ],
    "arcanearcher": [  # glyph-tipped arrow nocked on a tall bow
        ".BB.......",
        "..BB...P..",
        "..W.B.....",
        "..W..B.M..",
        "..W..B.MM.",
        "ggbbbbbWMM",
        "..W..B.MP.",
        "..W..B.P..",
        "..W.B.....",
        "..BB...P..",
    ],
    "astralnavigator": [  # spoked ship's wheel with a star at the hub
        "....YY....",
        ".Y..Yy..y.",
        "..YYYYYy..",
        "..Y.yy.y..",
        "YYYyWWyyyy",
        "yyYyWWyyyy",
        "..Y.yy.y..",
        "..yyyyyy..",
        ".y..yy..y.",
        "....yy....",
    ],
    "hearthwitch": [  # round iron cauldron of green brew over the fire
        "..g....W..",
        "....gg....",
        ".LLLLLLLG.",
        "LGgggWggGS",
        ".SGGGGGGS.",
        "GLGGGGGGSS",
        "GLGGGGGSSS",
        ".GGGGSSSS.",
        "..ROYYOR..",
        ".bbbOObbb.",
    ],
    "bloodknight": [  # great helm weeping one drop of blood
        "..LLLLLL..",
        ".LWWLLLLG.",
        "LWLLLLLLGG",
        "LKKKKKKKKG",
        "LLLLRRLLGG",
        "LKLRRRrLKG",
        "LKRWRRRrKG",
        "LLRRRRRrGG",
        ".GLrRRrGS.",
        "...GrrS...",
    ],
    "beastrider": [  # armoured rider on a running beast
        "....RR....",
        "....LL....",
        "...LLLG...",
        "...GLLG.B.",
        "....LGBBBB",
        "..BRRRBYBB",
        ".BBBBBBBbb",
        "BBBBBBBBT.",
        "b.BB..BB..",
        "..b....b..",
    ],
    "gravehunter": [  # cross-marked headstone with a caught soul
        ".......C..",
        "......CWC.",
        "..LLL.cCc.",
        ".LWWLL.c..",
        "LWLKLLL...",
        "LLKKKLG...",
        "LLLKLGG...",
        "LLLKLGG...",
        "LLLLLGG...",
        "eggegeggee",
    ],
    "lichregent": [  # crowned skull
        "Y...YY...y",
        "YY.YYYY.yy",
        "YYYYPPYYyy",
        ".TTTTTTTT.",
        "TWWTTTTTTB",
        "TKKKTTKKKB",
        "TKgKTTKgKB",
        ".TTTKKTTB.",
        "..TKTKTB..",
        "..TTTTBB..",
    ],
    "voidpilgrim": [  # open third eye shedding light
        "....PP....",
        ".P..PP..P.",
        "..P....P..",
        "...WWWW...",
        ".WWPMMPWW.",
        "WWPMKKMPWW",
        ".LLPKKPLL.",
        "...LLLL...",
        "..P....P..",
        ".P..PP..P.",
    ],
    "skyraider": [  # winged bomb on its way down
        "....RR....",
        "...RRRr...",
        "....GG....",
        "W..LGGS..W",
        "WWLWGGGSLW",
        "LWWWGGGSWL",
        ".LLLGGGSL.",
        "...LGGSS..",
        "....GSS...",
        ".....Y....",
    ],
    "godslayer": [  # sword driven down through a golden halo
        "....bb....",
        "....BB....",
        "..LLLLLL..",
        "....WL....",
        "YYY.WL.YYy",
        "Y...WL...y",
        "YYYYWLyyyy",
        "....WL....",
        "....WL....",
        ".....L....",
    ],
    "treasurehunter": [  # open chest with a gem rising out of it
        "...CCCC...",
        "..CWCCCc..",
        "...CCCc...",
        "....cc....",
        "YYYYYYYYYy",
        "BKKKKKKKKb",
        "YyyyYYyyyy",
        "BBBBYKBBbb",
        "BBBBBBBbbb",
        "yyyyyyyyyy",
    ],
}


def tones(slug):
    """Frame (light, mid, shadow) for each half. Same main path twice: a bright and a dim version."""
    _, a, b = HYBRIDS[slug][:3]
    main_a, main_b = SPECIAL[a][0], SPECIAL[b][0]
    first = tuple(FRAMES[main_a][i] for i in (3, 2, 1))
    second = tuple(FRAMES[main_b][i] for i in (3, 2, 1))
    if main_a == main_b:
        second = (second[1], second[2], FRAMES[main_b][0])
    return first, second


def inside(x, y):
    return 0 <= y < 16 and SHAPE[y][0] <= x <= SHAPE[y][1]


def depth(x, y):
    """0 on the outline, 1 and 2 on the frame, 3 in the field."""
    for d in range(1, 4):
        if any(not inside(x + dx, y + dy)
               for dx in range(-d, d + 1) for dy in range(-d, d + 1) if abs(dx) + abs(dy) <= d):
            return d - 1
    return 3


def stone(slug):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    first, second = tones(slug)
    for y in range(16):
        for x in range(16):
            if not inside(x, y):
                continue
            d = depth(x, y)
            top_left = x + y < 15
            light, mid, shadow = first if top_left else second
            if d == 0:
                tone = OUTLINE
            elif d == 1:
                tone = light if top_left else mid
            elif d == 2:
                tone = mid if top_left else shadow
            else:
                tone = FIELD if x + y < 17 else FIELD_DEEP
            # The cut: a dark seam through the frame where the two halves meet.
            if x + y == 15 and d in (1, 2):
                tone = OUTLINE
            px[x, y] = rgba(tone)
    return img


def crest(slug):
    img = stone(slug)
    px = img.load()
    rows = SYMBOLS[slug]
    check_grid(slug, rows, 10)
    symbol = {(x + 3, y + 2): C[ch] for y, row in enumerate(rows) for x, ch in enumerate(row) if ch in C}
    for x, y in symbol:
        for n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if n not in symbol and inside(*n):
                px[n] = rgba(OUTLINE)
    for xy, colour in symbol.items():
        assert inside(*xy), f"{slug}: symbol pixel {xy} is outside the stone"
        px[xy] = rgba(colour)
    return img


def contact_sheet(icons):
    """Each icon at 8x and 1x on a slot-grey background, six per row, with its slug."""
    cols, cw, ch = 6, 190, 156
    names = list(icons)
    sheet = Image.new("RGB", (cols * cw, -(-len(names) // cols) * ch), (198, 198, 198))
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        x, y = (i % cols) * cw, (i // cols) * ch
        img = icons[name]
        draw.rectangle([x + 4, y + 4, x + 139, y + 139], fill=(139, 139, 139))
        big = img.resize((128, 128), Image.NEAREST)
        sheet.paste(big, (x + 8, y + 8), big)
        draw.rectangle([x + 150, y + 4, x + 167, y + 21], fill=(139, 139, 139))
        sheet.paste(img, (x + 151, y + 5), img)
        draw.text((x + 6, y + 143), name, fill=(20, 20, 20))
    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(SHEET_PATH)


def main():
    assert set(SYMBOLS) == set(HYBRIDS) and len(HYBRIDS) == 24
    icons = {f"crest_{slug}": crest(slug) for slug in HYBRIDS}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, img in icons.items():
        img.save(OUT_DIR / f"{name}.png")
    contact_sheet(icons)

    bad, seen = [], set()
    for name in icons:
        with Image.open(OUT_DIR / f"{name}.png") as im:
            alphas = {c[1][3] for c in im.getcolors(256)}
            if im.size != (16, 16) or im.mode != "RGBA" or alphas != {0, 255}:
                bad.append((name, im.size, im.mode, alphas))
            seen.add(im.tobytes())
    if len(seen) != len(icons):
        bad.append(("duplicates", len(icons) - len(seen)))
    print(f"{len(icons)} textures written, {len(seen)} distinct, problems: {bad or 'none'}")
    print(f"sheet: {SHEET_PATH}")


if __name__ == "__main__":
    main()
