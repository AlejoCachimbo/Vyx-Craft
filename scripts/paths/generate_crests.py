#!/usr/bin/env python3
"""16x16 pixel art for the 50 Triple Apex Crests (10 Pure Path Masters + 40 Cross-Path Hybrids).

A Crest is a cut shield-shaped rune stone:
  - Cross-path Apexes split the border into 3 radial/tri-color segments matching their 3 parent paths.
  - Pure Path Master Apexes use their main path's frame accented with gilded gold corners & peak.

Retired legacy crest textures (hearthwitch, lichregent, railmagnate) are left untouched on disk.

Run: uv run --with pillow scripts/paths/generate_crests.py
"""
import math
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
    # ---- 8 new Pure Path Masters ----
    "grandartificer": [  # gilded winged brass cog
        "W...YY...W",
        "LW.YYYY.WL",
        "LLYYWWYYLL",
        ".LYYCCYYL.",
        "..YCWWCY..",
        "..YCWWCY..",
        ".LYYCCYYL.",
        "..YYYYyy..",
        "..YY..yy..",
        "...yyyy...",
    ],
    "singularityarch": [  # antimatter singularity orb inside brass rings
        "...GGGG...",
        ".GGCCCCGG.",
        ".GCWWWWCG.",
        "GCWPPPPWCG",
        "GCWPWWPWCG",
        "GCWPPPPWCG",
        "GCWCCCCWCG",
        ".GCWWWWCG.",
        ".GGccccGG.",
        "...SSSS...",
    ],
    "grandmagister": [  # crowned spellbook overflowing with starlight
        "..Y.YY.y..",
        "..YYYYyy..",
        "..........",
        "PPTTTTTTPP",
        "PMTWTTWTMP",
        "PPTTMMTTPP",
        "PMTWTTWTMP",
        "PPTTTTTTPP",
        "pPGGGGGGPp",
        "..pppppp..",
    ],
    "astralthaumaturge": [  # four-point astral star with orbiting sparks
        "....WW....",
        ".C..WW..C.",
        "..C.WW.C..",
        "....MM....",
        "WWWWMMWWWW",
        ".YWWMMPPY.",
        "....PP....",
        "..c.PP.c..",
        ".c..PP..c.",
        "....yy....",
    ],
    "bloodbinder": [  # crimson pentacle chalice
        "..YRRRRy..",
        "..YWRRry..",
        ".WWYYYYWW.",
        "W..RRRR..W",
        "WRRRRRRRRW",
        "W.R.YY.R.W",
        "..R.Yy.R..",
        "..RYYYYR..",
        ".W.yyyy.W.",
        "...WWWW...",
    ],
    "undyingsovereign": [  # vampiric crowned skull with soul eyes
        "Y..RYYR..y",
        "YY.YYYY.yy",
        "YYYYRRYYyy",
        ".TTTTTTTT.",
        "TWWTTTTTTB",
        "TRRKTTRRKB",
        "TCWKTTCWKB",
        ".TTTKKTTB.",
        "..TKTKTB..",
        "..TTTTBB..",
    ],
    "warmaster": [  # crossed sword, arrow & cannon barrel
        "W...GG...Y",
        "LW.LGGS.YY",
        ".LW.GG.YY.",
        "..LWWWWY..",
        ".G.LWWL.G.",
        "GGGGLLGGGG",
        "..YG..GY..",
        ".bbY..Ybb.",
        "bb..GG..bb",
        "...G..G...",
    ],
    "worldshaper": [  # living globe wrapped in ocean & vine
        "...CCCC...",
        ".CCgGGgCC.",
        "CCggWWggCC",
        "CCgGGGGgCC",
        "cCCeYYeCCc",
        "cCCeYYeCCc",
        "cCgGGGGgCc",
        ".CggccggC.",
        ".ccggggcc.",
        "...eeee...",
    ],
    # ---- 2 new Magitech & Industry ----
    "biomachinist": [  # verdant brass flask with gear collar
        "...YYYY...",
        "..YY..yy..",
        "...LLLL...",
        "..LLggLL..",
        ".LggMMggL.",
        "LggMWWMggL",
        "LggMMMMgeL",
        "LgggeegeeL",
        ".LeeeeeeL.",
        "..LLLLLL..",
    ],
    "riftrail": [  # portal arch framing perspective steel rails
        "..PPPPPP..",
        ".PPCCCCPP.",
        "PPCWWWWCPP",
        "PC..LL..CP",
        "PC..bb..CP",
        "PC.L..L.CP",
        "PC.BBBB.CP",
        "PCL....LCP",
        "PBBBBBBBBP",
        "ppBBBBBBpp",
    ],
    # ---- 3 new War, Steel & Ordnance ----
    "radiantpaladin": [  # golden sunburst shield with white cross
        "..YYYYYY..",
        ".YYWWWWYY.",
        "YYWWYYWWYY",
        "YWYYWWYYWY",
        "YWWWWWWWWY",
        "YWYYWWYYWY",
        ".YWWYYWWY.",
        "..YWWWWY..",
        "...YYYY...",
        "....yy....",
    ],
    "ironcommando": [  # armored rail front with sniper crosshairs
        "....RR....",
        "..LLRRLL..",
        ".LGGWWGGL.",
        "RLGWWWWGLR",
        "RLGWRRWGLR",
        ".LGGWWGGL.",
        ".SSSSSSSS.",
        "RRRRRRRRrr",
        "..L.RR.L..",
        ".L.L..L.L.",
    ],
    "aegisvanguard": [  # glowing blue chevron shield with claw slash
        ".CCCCCCCC.",
        "CCWWLLWWCC",
        "CWLLWWLLWC",
        "CWLWWWWLWC",
        "CWLWRRWLWC",
        "CWLRRWLWCC",
        ".CRRLWWCC.",
        "..RLWWCC..",
        "...CCCC...",
        "....cc....",
    ],
    # ---- 4 new Blood, Soul & Dark Arts ----
    "sanguineoverlord": [  # crimson crown floating over blood drop
        "Y...YY...y",
        "YY.YYYY.yy",
        "YYRRRRRRyy",
        "....RR....",
        "...RRRR...",
        "..RWRRRR..",
        ".RWRRRRRr.",
        ".RRRRRRrr.",
        "..RRRRrr..",
        "...rrrr...",
    ],
    "soulreaver": [  # glowing crimson-soul scythe blade
        ".CCWWWWb..",
        "CCWWWWWRb.",
        "CWRRRRWRb.",
        "cR....Rb..",
        "......Bb..",
        ".....Bb...",
        "....Bb.C..",
        "...Bb.CC..",
        "..Bb..c...",
        ".Bb.......",
    ],
    "abyssalsovereign": [  # drowned skull crowning a trident
        "..TTTTTT..",
        ".TWWTTTTT.",
        "TKKKTTKKKB",
        "TCWKTTCWKB",
        ".TTTKKTTB.",
        "C..BBBB..C",
        "CC..cc..CC",
        ".CC.cc.CC.",
        "...cccc...",
        "....cc....",
    ],
    "dreadmechanist": [  # soul-green cog around a steel axle with a soul core
        "....gg....",
        ".gg.gg.gg.",
        ".ggPPPPgg.",
        "..PSSSSSP.",
        "ggPSCCSPgg",
        "ggPSCCSPgg",
        "..PSSSSSP.",
        ".eePPPPee.",
        ".ee.ee.ee.",
        "....ee....",
    ],
    # ---- 7 new Beasts, Wilds & Primal ----
    "wildwarden": [  # drawn bow framing a green paw
        "..BBB.....",
        "..W.bBB...",
        ".gW.g.bB..",
        ".gWg.g.bB.",
        "gWBBBBBBLW",
        "gWbbgbbBLW",
        ".gWggg.bB.",
        "..Wggg.bB.",
        "..W.bBB...",
        "..BBB.....",
    ],
    "wyrmbinder": [  # dragon eye coiled with sea serpent wave
        "...eeee...",
        ".eeggggee.",
        "egYYKKYYge",
        "gOYYKKYYOg",
        ".eeggggee.",
        "C..cccc..C",
        "CCcCCCCcCC",
        ".CCCCCCCC.",
        "..cc..cc..",
        ".uu....uu.",
    ],
    "cursebreaker": [  # cracked purple hex seal over bright potion
        "P...LL...p",
        ".P.LLLL.p.",
        "..P.LL.p..",
        "..LWggWL..",
        ".LggWWggL.",
        "LggWWWWggL",
        ".LgWWWWgL.",
        "..LLWWLL..",
        ".p.LLLL.P.",
        "p...YY...P",
    ],
    "tidecaller": [  # curling ocean wave beneath a glyph star
        "....MM....",
        "...MWWM...",
        "....MM....",
        "..CCCCCC..",
        ".CCWWWWCC.",
        "CCWWccWWCC",
        "CCcCCCCcCC",
        "cCCc..cCCc",
        ".ccu..ucc.",
        "..uuuuuu..",
    ],
    "soulskinner": [  # spectral wolf mask split by a rift slash
        "L...WW...P",
        "LL..PP..PP",
        "LSL.CC.PSP",
        "LLLLCCPPPP",
        "LLCLLCCYPP",
        "LLLLCCPPPP",
        ".LLWWWWPP.",
        "..LWKKWP..",
        "...WWWW...",
        "....CC....",
    ],
    "relictamer": [  # feathered winged jewelled ring
        "W...CC...W",
        "LW.CWCC.WL",
        "LLW.CC.WLL",
        ".L.YYYY.L.",
        "..YY..YY..",
        ".YY....yy.",
        ".Y......y.",
        ".YY....yy.",
        "..YY..yy..",
        "...yyyy...",
    ],
    "hexstalker": [  # crossed cursed dagger dripping flame
        "O........R",
        "LO......RL",
        ".LO....RL.",
        "..Lg..gR..",
        "...gWWg...",
        "..PPWWPP..",
        ".Y.GLLG.Y.",
        "..YG..GY..",
        ".bbY..Ybb.",
        "bb..gg..bb",
    ],
    # ---- 5 new Arcana, Realms & Relics ----
    "starforged": [  # radiant star inside an anvil silhouette
        "....WW....",
        "...YWWy...",
        "WYYWWWWYYW",
        "...YWWy...",
        "....CC....",
        "LWWLLLLLLL",
        ".GLLLLLLGG",
        "...SGGGS..",
        "...LLLGG..",
        "..LGGGGGS.",
    ],
    "frontierfleet": [  # brass rail wheel crossed with cannon muzzle
        "........SS",
        "...YY..LGS",
        ".yYYYYLGGS",
        ".YY..YLGS.",
        "YY.YY.YY..",
        "YY.YY.YY..",
        ".YY..YY...",
        ".yYYYYy...",
        "...yy..B..",
        "...bb..BB.",
    ],
    "runicmainframe": [  # purple AE2 node framed by vampire fangs
        "...CCCC...",
        "..CWCCWC..",
        ".PPCCCCPP.",
        "P..LLLL..P",
        "P.WWLLWW.P",
        "P..W..W..P",
        "P..R..R..P",
        "PPP.PP.PPP",
        "PMP.PM.PMP",
        "ppp.pp.ppp",
    ],
    "dimensionalstalker": [  # portal ring with wolf ears & red eyes
        "P.L....L.p",
        "PPLLLLLLpp",
        "PLRRLLRRLp",
        "P.LLLLLL.p",
        "p.PMMMMP.P",
        "p.MPPPPM.P",
        "p.MPMMPM.P",
        "p.PMMMMP.P",
        ".pPPPPPPp.",
        "..pppppp..",
    ],
    "chronoartificer": [  # golden hourglass filled with soul flame
        "YYYYYYYYyy",
        ".LWWWWWGL.",
        "..LCCCCL..",
        "...CWCC...",
        "....CC....",
        "....gg....",
        "...gWWg...",
        "..gGGGGg..",
        ".LggggggL.",
        "YYYYYYYYyy",
    ],
}


PURE_GOLD = ((44, 28, 6), (174, 118, 22), (242, 192, 52), (255, 246, 168))


def tones_triple(slug):
    """Frame (light, mid, shadow) triples for the 3 parent paths (and is_pure flag)."""
    entry = HYBRIDS[slug]
    parents = entry[1]
    is_pure = bool(entry[3])
    t = []
    for p in parents:
        main_p = SPECIAL[p][0]
        f = FRAMES[main_p]
        t.append((f[3], f[2], f[1]))
    return t, is_pure


def inside(x, y):
    return 0 <= y < 16 and SHAPE[y][0] <= x <= SHAPE[y][1]


def depth(x, y):
    """0 on the outline, 1 and 2 on the frame, 3 in the field."""
    for d in range(1, 4):
        if any(not inside(x + dx, y + dy)
               for dx in range(-d, d + 1) for dy in range(-d, d + 1) if abs(dx) + abs(dy) <= d):
            return d - 1
    return 3


def sector_index(x, y):
    """Split shield border into 3 balanced sectors (0=top-left, 1=top-right, 2=bottom)."""
    ang = math.atan2(y - 7.5, x - 7.5)  # [-pi, pi]
    if -math.pi <= ang < -math.pi / 2:
        return 0
    if -math.pi / 2 <= ang < math.pi / 6:
        return 1
    return 2


def stone(slug):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    triples, is_pure = tones_triple(slug)
    for y in range(16):
        for x in range(16):
            if not inside(x, y):
                continue
            d = depth(x, y)
            if is_pure:
                light, mid, shadow = triples[0]
                if d == 0:
                    tone = PURE_GOLD[0]
                elif d == 1:
                    tone = light if x + y < 15 else mid
                elif d == 2:
                    tone = mid if x + y < 15 else shadow
                else:
                    tone = FIELD if x + y < 17 else FIELD_DEEP
            else:
                sec = sector_index(x, y)
                light, mid, shadow = triples[sec]
                if d == 0:
                    tone = OUTLINE
                elif d == 1:
                    tone = light
                elif d == 2:
                    tone = mid if sec == 0 else shadow
                else:
                    tone = FIELD if x + y < 17 else FIELD_DEEP
            px[x, y] = rgba(tone)
    if is_pure:
        # Gilded gold corners & bottom point distinguishing Pure Path Master Apexes
        for x, y, tone in (
            (3, 0, PURE_GOLD[3]), (4, 0, PURE_GOLD[2]), (11, 0, PURE_GOLD[2]), (12, 0, PURE_GOLD[3]),
            (1, 1, PURE_GOLD[3]), (14, 1, PURE_GOLD[3]),
            (7, 0, PURE_GOLD[3]), (8, 0, PURE_GOLD[3]),
            (7, 1, PURE_GOLD[2]), (8, 1, PURE_GOLD[2]),
            (6, 14, PURE_GOLD[2]), (9, 14, PURE_GOLD[2]),
            (7, 15, PURE_GOLD[3]), (8, 15, PURE_GOLD[3]),
        ):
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
    missing = set(HYBRIDS) - set(SYMBOLS)
    assert not missing, f"missing crest symbols: {sorted(missing)}"
    assert len(HYBRIDS) == 50, f"expected 50 active crests, got {len(HYBRIDS)}"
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
