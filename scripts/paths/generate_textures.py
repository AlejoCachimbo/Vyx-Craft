#!/usr/bin/env python3
"""16x16 pixel art for the 35 path emblems and 12 keystones.

Run: uv run --with pillow scripts/paths/generate_textures.py
"""
import math
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "kubejs/assets/vyx/textures/item"
SHEET_PATH = Path.home() / ".cache/vyx-testserver/paths-sheet.png"

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from registry import KEYSTONES, MAIN_PATHS, SPECIAL  # noqa: E402

# Shared symbol colours.
C = {
    "W": (246, 248, 252), "L": (190, 202, 214), "G": (128, 140, 156), "S": (74, 82, 98),
    "K": (18, 14, 22), "Y": (252, 214, 72), "y": (190, 136, 34), "O": (244, 134, 34),
    "R": (222, 46, 50), "r": (134, 20, 36), "B": (156, 104, 56), "b": (92, 58, 34),
    "g": (108, 204, 76), "e": (46, 122, 52), "C": (110, 232, 236), "c": (34, 140, 168),
    "U": (84, 136, 238), "u": (42, 62, 154), "P": (180, 104, 240), "p": (100, 48, 156),
    "M": (248, 150, 214), "T": (232, 208, 164),
}

# Medallion frames by main path: outline, rim shadow, rim mid, rim light, field, gem.
FRAMES = {
    "engineer":  ((44, 24, 14), (128, 68, 36), (196, 112, 56), (240, 190, 96), (50, 36, 32), (110, 232, 236)),
    "archmage":  ((20, 16, 52), (62, 50, 146), (100, 104, 220), (176, 156, 252), (30, 24, 62), (232, 140, 250)),
    "occultist": ((14, 8, 10), (86, 12, 26), (150, 24, 40), (214, 56, 62), (32, 18, 24), (250, 196, 120)),
    "warrior":   ((30, 32, 40), (96, 106, 122), (158, 170, 186), (232, 238, 246), (42, 44, 56), (252, 214, 72)),
    "voyager":   ((8, 34, 40), (20, 98, 108), (38, 158, 158), (126, 230, 214), (16, 28, 52), (255, 250, 200)),
}

# 10x10 symbols, placed at (3, 3) on the medallion.
SYMBOLS = {
    # ---- main paths
    "engineer": [  # cog wheel
        "....YY....",
        ".YY.YY.YY.",
        ".YYYYYYYY.",
        "..YY..yY..",
        "YYY....yYY",
        "YYY....yYY",
        "..Yy..yy..",
        ".YYYyyyyy.",
        ".YY.yy.yy.",
        "....yy....",
    ],
    "archmage": [  # eight-pointed arcane star
        "....WW....",
        ".P..CC..P.",
        "..P.CC.P..",
        "...CWWC...",
        "WCCWWWWCCC",
        "CCCWWWWCcc",
        "...CWWc...",
        "..P.Cc.P..",
        ".P..Cc..P.",
        "....cc....",
    ],
    "occultist": [  # blood chalice
        "..........",
        ".YRRRRRRy.",
        ".YWRRRRry.",
        ".YYYYYYyy.",
        "..YYYYyy..",
        "...YYyy...",
        "....Yy....",
        "....Yy....",
        "..YYYyyy..",
        "..yyyyyy..",
    ],
    "warrior": [  # crossed swords
        "W........W",
        "LW......WL",
        ".LW....WL.",
        "..LW..WL..",
        "...LWWL...",
        "....WW....",
        ".Y.GLLG.Y.",
        "..YG..GY..",
        ".bbY..Ybb.",
        "bb......bb",
    ],
    "voyager": [  # compass rose
        "....RR....",
        "....RR....",
        "...LRrL...",
        "..L.Rr.L..",
        "YYYYWKyyyy",
        "yyyyKWyyyy",
        "..L.WL.L..",
        "...LWLL...",
        "....WL....",
        "....LL....",
    ],
    # ---- engineer
    "contraption": [  # extended mechanical piston
        "BBBBBBBBBB",
        "bBbbBBbbBb",
        "bbbbbbbbbb",
        "....LG....",
        "....LG....",
        "GGGLLGGGGS",
        "LWLLLLLLGS",
        "LGSGGSGGSS",
        "LGGGGGGGGS",
        "SSSSSSSSSS",
    ],
    "railbaron": [  # locomotive, front view
        "...LWWL...",
        "....GG....",
        "..LLLLLG..",
        ".LGGYYGGS.",
        ".LGYWWYGS.",
        ".LGGYYGGS.",
        ".GGGGGGSS.",
        "RRRRRRRRrr",
        "..L.LL.L..",
        ".L.L..L.L.",
    ],
    "industrialist": [  # brick blast furnace with chimney
        "......WW..",
        ".....WW...",
        "......RR..",
        "......Rr..",
        "RRrRRRRRrr",
        "rrrrrrrrrr",
        "RrSSSSSSRr",
        "RrSOYYOSRr",
        "rrSYYYYSrr",
        "RRSOOOOSRr",
    ],
    "atomic": [  # nucleus with orbiting electrons
        "....WW....",
        "....CC....",
        "...c..c...",
        ".cc.gg.cc.",
        "c..gWgg..c",
        "c..gggg..c",
        ".cc.gg.cc.",
        "...c..c...",
        "..WWccWW..",
        "..CC..CC..",
    ],
    "network": [  # one controller feeding three drives
        "...CCCC...",
        "...CWCC...",
        "...CCcc...",
        "....LL....",
        ".LLLLLLLL.",
        ".L..LL..L.",
        ".L..LL..L.",
        "PPP.PP.PPP",
        "PMP.PM.PMP",
        "ppp.pp.ppp",
    ],
    "pressure": [  # pressure gauge
        "...LLLL...",
        ".LWWGGWWL.",
        ".WGWWWWRR.",
        "LWWWWWWRRG",
        "LGWWWWRWRG",
        "LWWWWRWWWG",
        ".WWWKKWWG.",
        ".LWWKKWGG.",
        "..GGGGGG..",
        "....Yy....",
    ],
    # ---- archmage
    "battlemage": [  # flaming spellblade
        ".......WWC",
        "..P...WCCc",
        ".....WCCc.",
        "..P.WCCc.P",
        "...WCCc...",
        ".YWCCc..P.",
        "..YCc.....",
        "..bYY.....",
        ".bb..Y....",
        "YY........",
    ],
    "sourceweaver": [  # source jar
        "..BBBBBB..",
        "..bbbbbb..",
        "...LLLL...",
        ".LL....LL.",
        ".L..M...L.",
        ".LPPPPPPL.",
        ".LPMPPPpL.",
        ".LPPPPppL.",
        ".LPPPpppL.",
        "..LLLLLL..",
    ],
    "thaumic": [  # open tome under a watching eye
        "...PPPP...",
        ".PPWKKWPP.",
        "...PPPP...",
        "..........",
        "bTTT..TTTb",
        "bTGGTTGGTb",
        "bTTTTTTTTb",
        "bTGGTTGGTb",
        "bTTTTTTTTb",
        "bbbbppbbbb",
    ],
    "stargazer": [  # crescent moon over a constellation
        ".....YYY..",
        "...YYy....",
        "..YYy...W.",
        "..YYy..WWW",
        "..YYy...W.",
        "...YYy....",
        "W....YYYY.",
        ".U........",
        "..UW...U.W",
        ".....WU.U.",
    ],
    "witch": [  # crooked witch hat
        "......PP..",
        ".....PPPP.",
        "....PPp.p.",
        "....PPp...",
        "...PPPpp..",
        "...PPPPp..",
        "..ggYYgg..",
        "..PPPPPp..",
        "PPPPPPPPpp",
        ".pppppppp.",
    ],
    "enchanter": [  # cut gem with sparkles
        "W.........",
        "..MMMMMM..",
        ".MWMMMMPP.",
        "MWMMMMPPpp",
        "MMMMMPPPpp",
        ".MMMPPPpp.",
        "..MMPPpp..",
        "...MPpp...",
        "....Pp....",
        "........W.",
    ],
    # ---- occultist
    "vampire": [  # bat
        "..........",
        "...R..R...",
        ".R.RRRR.R.",
        "RRRRYRYRRR",
        "RRRRRRRRRR",
        "RR.RRRR.RR",
        "R...RR...R",
        "R...rr...R",
        "..........",
        "..........",
    ],
    "werewolf": [  # wolf head, front
        "L........L",
        "LL......LG",
        "LSL....LSG",
        "LLLLLLLLGG",
        "LLYLLLLYGG",
        "LLLLLLLLGG",
        ".LLWWWWGG.",
        "..LWKKWG..",
        "...WWWW...",
        "....RR....",
    ],
    "necromancer": [  # skull with soul-green eyes
        "..TTTTTT..",
        ".TWWTTTTT.",
        "TWWTTTTTTB",
        "TKKKTTKKKB",
        "TKgKTTKgKB",
        "TKKTTTTKKB",
        ".TTTKKTTB.",
        "..TTTTTB..",
        "..TKTKTB..",
        "..TKTKTB..",
    ],
    "bloodmage": [  # great blood drop
        "....RR....",
        "....Rr....",
        "...RRRr...",
        "..RRRRRr..",
        "..RWRRRr..",
        ".RWRRRRRr.",
        ".RWRRRRRr.",
        ".RRRRRRrr.",
        "..RRRRrr..",
        "...rrrr...",
    ],
    "reaper": [  # scythe
        "..LLLLWb..",
        ".LWWWWWBb.",
        "LWGGGGGBb.",
        "LG....Bb..",
        "G.....Bb..",
        ".....Bb...",
        ".....BbC..",
        "....Bb.CC.",
        "...Bb..CC.",
        "..Bb......",
    ],
    "demonologist": [  # chalk pentacle
        "...WWWW...",
        ".WW.RR.WW.",
        ".W..RR..W.",
        "WRRRRRRRRW",
        "W.RR..RR.W",
        "W..R..R..W",
        "W..RRRR..W",
        ".WRR..RRW.",
        ".WR....RW.",
        "...WWWW...",
    ],
    # ---- warrior
    "bladeforged": [  # plumed great helm
        "....RR....",
        "....RRRr..",
        "..LLrrLL..",
        ".LWWLLLLG.",
        ".LKKKYKKG.",
        ".LLLLYLLG.",
        ".LLKLYKGG.",
        ".LLKLYKGG.",
        ".LLLLYGGG.",
        "..GGGGGG..",
    ],
    "ranger": [  # drawn bow with arrow
        "..BBB.....",
        "..W.bBB...",
        "..W...bB..",
        "g.W....bB.",
        "gWBBBBBBLW",
        "gWbbbbbBLW",
        "g.W....bB.",
        "..W...bB..",
        "..W.bBB...",
        "..BBB.....",
    ],
    "artillerist": [  # field cannon on a spoked wheel
        "........SS",
        ".......LGS",
        "......LGGS",
        ".....LGGS.",
        "....LGGS..",
        "..yYYyS...",
        ".yY.y.Yy..",
        ".YyyYyyY..",
        ".yY.y.Yy..",
        "..yYYyy...",
    ],
    "dragonlord": [  # slit dragon eye
        "..........",
        "...eeee...",
        ".eeggggee.",
        "egYYKKYYge",
        "gYYYKKYYYg",
        "gOYYKKYYOg",
        "egOYKKYOge",
        ".eeggggee.",
        "...eeee...",
        "..........",
    ],
    "relichunter": [  # jewelled ring
        "...CWCC...",
        "...CCCc...",
        "....Cc....",
        "..YYYYYY..",
        ".YY....yY.",
        "YY......yy",
        "Y........y",
        "YY......yy",
        ".YY....yy.",
        "..yyyyyy..",
    ],
    "slayer": [  # trophy cup
        "YYYYYYYYyy",
        "Y.YWYYYy.y",
        "Y.YWYYYy.y",
        ".YYWYYYyy.",
        "...YYYy...",
        "....Yy....",
        "....Yy....",
        "...YYyy...",
        "..BBBBbb..",
        "..BBBBbb..",
    ],
    # ---- voyager
    "starpath": [  # rocket
        "....RR....",
        "...RRRr...",
        "...WWLG...",
        "...WCCG...",
        "...WCcG...",
        "...WWLG...",
        "..RWWLGr..",
        ".RRWWLGrr.",
        ".R.OYYO.r.",
        "....OO....",
    ],
    "skycaptain": [  # airship envelope with a hanging ship hull
        "...TTTTT..",
        ".TTWWTTTT.",
        "TTWTTTTTTy",
        "TTTTTTTTyy",
        ".yyyyyyyy.",
        "..L....L..",
        "..L....L..",
        ".BBBBBBBB.",
        "..BbbbbB..",
        "...bbbb...",
    ],
    "realmwalker": [  # arched portal with a swirl
        "...GGGG...",
        ".GGppppGG.",
        ".GpPPPPpS.",
        "GpPMMMMPpS",
        "GpMPPPPMpS",
        "GpMPMMPMpS",
        "GpMPMPPMpS",
        "GpMPPMMPpS",
        "GpPMPPPPpS",
        "SSSSSSSSSS",
    ],
    "divine": [  # winged sun
        "....YY....",
        "...YWOy...",
        "W..YOOy..W",
        "WWWLyyLWWW",
        "LWWWLLWWWL",
        ".LWWLLWWL.",
        "..LL..LL..",
        ".L......L.",
        "....YY....",
        "....yy....",
    ],
    "governor": [  # colony banner
        "YyyyyyyyyY",
        ".UUUUUUUu.",
        ".UUUYYUUu.",
        ".UUYYYYUu.",
        ".UUYbbYUu.",
        ".UUYbbYUu.",
        ".UUUUUUUu.",
        ".UUUuuUUu.",
        ".UUu..uUu.",
        ".Uu....uu.",
    ],
    "chef": [  # chef hat
        "...WWWW...",
        ".WWWWWWWW.",
        "WWWWWWWWLW",
        "WWWLWWLWLL",
        "LWWLWWLWLL",
        ".LWLWWLLL.",
        "..WWWWWL..",
        "..RRRRRr..",
        "..WWWWWL..",
        "..LLLLLL..",
    ],
}

# Keystones: free silhouettes up to 14x14 (16x16 canvas); the 1 px outline is added by code.
# name: (outline colour, rows)
KEYSTONE_ART = {
    "keystone_starbound": ((18, 12, 44), [  # night-blue alloy ingot full of stars
        "................",
        "................",
        "............W...",
        "...........WWW..",
        "........PPPPWP..",
        ".....PPPMMPPPp..",
        "..PPPMMPPPPPpp..",
        ".PMMPPPPPPppuu..",
        ".UPPPPPPppuuWu..",
        ".UUUPPppuuuuuu..",
        ".UWUUUuuWuuu....",
        ".UUUUUuuuu......",
        "..uWuuu.........",
        "..uuu...........",
        "................",
        "................",
    ]),
    "keystone_celestial": ((8, 24, 30), [  # circuit board with a gold-wired constellation
        "................",
        "....Y..Y..Y.....",
        "...eeeeeeeeee...",
        "..YeggggggggeY..",
        "...eguuuuuuue...",
        "...eguWyuuuue...",
        "..YeguuuyuuueY..",
        "...eguuuuWuue...",
        "...eguuuuyyue...",
        "..YeguuWuuuWeY..",
        "...eguyyyyyue...",
        "...eguWuuuuue...",
        "..YeeeeeeeeeeY..",
        "....y..y..y.....",
        "................",
        "................",
    ]),
    "keystone_sanguine": ((34, 10, 18), [  # half silver, half blood ingot
        "................",
        "................",
        "................",
        "....WWWWWRRRR...",
        "...WWWWWWRMRRr..",
        "..WWWWWWRRRRRr..",
        ".LLLLLLLrrrrrr..",
        ".LGGGGGGRRRRrr..",
        ".GGGGGGGGRRrrr..",
        ".SSSSSSSSrrrr...",
        "..........R.....",
        ".........RRr....",
        ".........Rrr....",
        "..........r.....",
        "................",
        "................",
    ]),
    "keystone_necrotic": ((10, 6, 14), [  # bone claws clutching a dark soul core
        "................",
        "..TT........TT..",
        "..TTT..TT..TTB..",
        "...TTppTTppTB...",
        "....ppPPPPpp....",
        "...pPPggggPPp...",
        ".TTpPggWWgePpTB.",
        ".TTpPgWWggePpTB.",
        "...pPggggeePp...",
        "...pPPgeeePPp...",
        "....ppPPPPpp....",
        "...TTppTTppBB...",
        "..TTB..TT..TBB..",
        "..TB...BB...BB..",
        "................",
        "................",
    ]),
    "keystone_coven": ((16, 34, 16), [  # tied herb bundle with a wax seal
        "................",
        "...M..g.....g...",
        "..MMM.gg..gge...",
        "...Mg.gge.gee...",
        "..gg.eggeggeg...",
        "...ggeegeegee...",
        "....ggeeeeee....",
        ".....TTTTTT.....",
        ".....yyyyyy.....",
        ".....beebRRR....",
        "....bbeeRROOr...",
        "....be.eRRORr...",
        "...bb..e.rrr....",
        "...b....b.......",
        "................",
        "................",
    ]),
    "keystone_thaumic": ((30, 18, 36), [  # rolled pact with a purple eye seal
        "................",
        "..BBBBBBBBBBBB..",
        "..TTTTTTTTTTTT..",
        "..bbbbbbbbbbbb..",
        "...TTTTTTTTTT...",
        "...TbbbbTbbbT...",
        "...TTTTTTTTTT...",
        "...TbbpPPpbbT...",
        "...TTpPYYPpTT...",
        "...TTpPYYPpTT...",
        "...TbbpPPpbbT...",
        "..BBBBBppBBBBB..",
        "..TTTTTppPTTTT..",
        "..bbbbbp.pbbbb..",
        "................",
        "................",
    ]),
    "keystone_skyforged": ((24, 20, 22), [  # two-bladed propeller on a finned engine
        "................",
        ".......TB.......",
        "......TTBB......",
        "......TTBB......",
        ".......TB.......",
        ".TTTTTLWWGTTTTT.",
        ".BBBbbLWGGBBbbb.",
        ".......GG.......",
        "....LLLLLLLL....",
        "..LLGGGGGGGGGS..",
        "..LOGSLGSLGSOS..",
        "..LLGSLGSLGSGS..",
        "..LOGGGGGGGGOS..",
        "...SSSSSSSSSS...",
        "................",
        "................",
    ]),
    "keystone_pressure": ((14, 24, 34), [  # open diamond lattice with pressurised nodes
        "................",
        ".......CC.......",
        "......CWcc......",
        ".....LLccLL.....",
        "....LL....LL....",
        "...CC..CC..CC...",
        "..CWccCWccCWcc..",
        "..CccLLccLLccc..",
        "...LL..cc..LG...",
        "....LL....LG....",
        ".....LLCCGG.....",
        "......CWcc......",
        ".......cc.......",
        "................",
        "................",
        "................",
    ]),
    "keystone_ballistic": ((30, 18, 12), [  # artillery shell with driving bands
        "................",
        ".........LLLL...",
        "........LWWLGG..",
        ".......LWLLGGS..",
        "......OOOOGGSS..",
        ".....YOOOOOSS...",
        "....YYYOOOOO....",
        "...SGYYYOOO.....",
        "..SGLGYYYO......",
        "..GLLGGYG.......",
        "..GLGGSG........",
        "..yyGSS.........",
        "..yyyy..........",
        "................",
        "................",
        "................",
    ]),
    "keystone_divine": ((48, 26, 8), [  # golden reliquary holding a dragon core
        "................",
        ".......WW.......",
        "......YWWy......",
        ".......Yy.......",
        "..Y..YYYYyy..y..",
        "..YYYYPPPPyyyy..",
        "...YYPPMMPPyy...",
        "....YPMWMPpy....",
        "....YPMMPPpy....",
        ".....YPPPpy.....",
        "......Yyyy......",
        ".......Yy.......",
        ".....YYYyyy.....",
        "....YyRyyRyy....",
        "................",
        "................",
    ]),
    "keystone_spellsteel": ((14, 16, 40), [  # rune-lit steel crystal billet
        "................",
        ".......WW.......",
        "......WWLG......",
        ".....WWLLGG.....",
        "....WWLUULGG....",
        "....WLUCCUGS....",
        "....WLLCULGS....",
        "....WLUCCUGS....",
        "....WLUCLLGS....",
        "....WLUCCUGS....",
        "....WLLUULGS....",
        ".....LLLGGS.....",
        "...P..LGGS..P...",
        ".......SS.......",
        "................",
        "................",
    ]),
    "keystone_beast": ((38, 14, 14), [  # fire-and-frost heart with three claw slashes
        "................",
        "................",
        "...OOO....CCC...",
        "..OYYOO..CCWWC..",
        ".OYOOOORCCCKCCc.",
        ".OOOOOORCCKCCKc.",
        ".OOOOOORCKCCKCc.",
        ".rOOOOORKCCKCCc.",
        "..rOOOORCCKCcc..",
        "...rOOORCKccc...",
        "....rrORccc.....",
        "......rRcc......",
        ".......Rc.......",
        "................",
        "................",
        "................",
    ]),
}


def rgba(c):
    return (*c, 255)


def medallion(main, is_main, rows):
    outline, shadow, mid, light, field, gem = FRAMES[main]
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y in range(16):
        for x in range(16):
            r = math.hypot(x - 7.5, y - 7.5)
            if r > 8.0:
                continue
            if r > 6.9:
                px[x, y] = rgba(outline)
            elif r > 5.9:
                d = (x - 7.5) + (y - 7.5)
                px[x, y] = rgba(light if d < -3 else shadow if d > 3 else mid)
            else:
                px[x, y] = rgba(field)
    if is_main:
        # Richer frame: four gold-tipped corner prongs and four gems set in the rim.
        for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            for dx, dy, tone in (
                (0, 0, outline), (1, 0, outline), (2, 0, outline), (0, 1, outline), (0, 2, outline),
                (1, 1, light), (2, 1, mid), (1, 2, mid), (3, 1, outline), (1, 3, outline),
                (2, 2, gem),
            ):
                x = 15 - dx if sx else dx
                y = 15 - dy if sy else dy
                px[x, y] = rgba(tone)
        for x, y in ((7, 1), (8, 1), (1, 7), (1, 8), (14, 7), (14, 8), (7, 14), (8, 14)):
            px[x, y] = rgba(gem)
    for gy, row in enumerate(rows):
        for gx, ch in enumerate(row):
            if ch in C:
                px[gx + 3, gy + 3] = rgba(C[ch])
    return img


def keystone(outline, rows):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    filled = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch in C}
    for x, y in filled:
        px[x, y] = rgba(C[rows[y][x]])
    for y in range(16):
        for x in range(16):
            if (x, y) not in filled and any(
                n in filled for n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            ):
                px[x, y] = rgba(outline)
    return img


def check_grid(name, rows, size):
    if len(rows) != size or any(len(r) != size for r in rows):
        raise SystemExit(f"{name}: grid is not {size}x{size}: {[len(r) for r in rows]}")


def build():
    icons = {}
    for main, (_, _, specials) in MAIN_PATHS.items():
        for slug in [main] + [s[0] for s in specials]:
            check_grid(slug, SYMBOLS[slug], 10)
            icons[f"emblem_{slug}"] = medallion(main, slug == main, SYMBOLS[slug])
    for name in KEYSTONES:
        outline, rows = KEYSTONE_ART[name]
        check_grid(name, rows, 16)
        icons[name] = keystone(outline, rows)
    assert len(icons) == 5 + len(SPECIAL) + len(KEYSTONES) == 47
    return icons


def contact_sheet(icons):
    """Each icon at 1x and 8x on an inventory-grey slot; one row per main path, then keystones."""
    cols, cw, ch = 7, 190, 150
    names = list(icons)
    sheet = Image.new("RGB", (cols * cw, math.ceil(len(names) / cols) * ch), (198, 198, 198))
    draw = ImageDraw.Draw(sheet)

    def slot(x, y, size, b):
        draw.rectangle([x, y, x + size + 2 * b - 1, y + size + 2 * b - 1], fill=(255, 255, 255))
        draw.rectangle([x, y, x + size + b - 1, y + size + b - 1], fill=(55, 55, 55))
        draw.rectangle([x + b, y + b, x + size + b - 1, y + size + b - 1], fill=(139, 139, 139))

    for i, name in enumerate(names):
        x, y = (i % cols) * cw, (i // cols) * ch
        img = icons[name]
        slot(x + 4, y + 4, 128, 4)
        big = img.resize((128, 128), Image.NEAREST)
        sheet.paste(big, (x + 8, y + 8), big)
        slot(x + 150, y + 4, 16, 1)
        sheet.paste(img, (x + 151, y + 5), img)
        draw.text((x + 6, y + 138), name, fill=(20, 20, 20))
    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(SHEET_PATH)


def main():
    icons = build()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, img in icons.items():
        img.save(OUT_DIR / f"{name}.png")
    contact_sheet(icons)
    bad = []
    for name in icons:
        with Image.open(OUT_DIR / f"{name}.png") as im:
            colours = im.getcolors(256)
            alphas = {c[1][3] for c in colours}
            if im.size != (16, 16) or im.mode != "RGBA" or alphas != {0, 255} or len(colours) > 17:
                bad.append((name, im.size, im.mode, alphas, len(colours)))
    print(f"{len(icons)} textures written, problems: {bad or 'none'}")
    print(f"sheet: {SHEET_PATH}")


if __name__ == "__main__":
    main()
