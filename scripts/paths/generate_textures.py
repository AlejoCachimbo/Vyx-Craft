#!/usr/bin/env python3
"""16x16 pixel art + LabPBR 1.3 normal (_n.png) & specular (_s.png) maps for:
  - 35 active path emblems (5 Main + 30 Spec), 5 Paragon emblems, and 12 keystones
  - LabPBR 1.3 companion maps for the 5 retired legacy emblems, 5 tier catalysts, and twilight_key

Retired legacy emblem base textures (voyager, pressure, starpath, governor, chef) and
tier_1..5_catalyst / twilight_key base textures are preserved untouched on disk.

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
from registry import KEYSTONES, MAIN_PATHS, RETIRED_MAIN_SLUGS, RETIRED_SPEC_SLUGS, SPECIAL  # noqa: E402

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
    "engineer":   ((44, 24, 14), (128, 68, 36), (196, 112, 56), (240, 190, 96), (50, 36, 32), (110, 232, 236)),
    "archmage":   ((20, 16, 52), (62, 50, 146), (100, 104, 220), (176, 156, 252), (30, 24, 62), (232, 140, 250)),
    "occultist":  ((14, 8, 10), (86, 12, 26), (150, 24, 40), (214, 56, 62), (32, 18, 24), (250, 196, 120)),
    "warrior":    ((30, 32, 40), (96, 106, 122), (158, 170, 186), (232, 238, 246), (42, 44, 56), (252, 214, 72)),
    "primordial": ((14, 34, 18), (38, 104, 48), (72, 164, 78), (154, 228, 120), (20, 34, 24), (252, 214, 72)),
    "voyager":    ((8, 34, 40), (20, 98, 108), (38, 158, 158), (126, 230, 214), (16, 28, 52), (255, 250, 200)),
}

# Paragon gilded crest accents (outline, dark gold, mid gold, bright gold)
PARAGON_GOLD = ((36, 22, 6), (164, 112, 18), (238, 188, 48), (255, 244, 156))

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
    "slayer": [  # sword driven up through a crown (boss slayer)
        "....WW....",
        "...LWWL...",
        ".Y..WW..y.",
        ".YY.WW.YYy",
        "YYYYWWyyyy",
        "YRRRWWRRRy",
        ".YYYYYYyy.",
        "....WW....",
        "...LWWL...",
        ".....W....",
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
    # ---- primordial & new specializations
    "primordial": [  # antlered primal totem
        "T........T",
        ".T..gg..T.",
        ".TTgWWgTT.",
        "..TgYYgT..",
        "...gWWg...",
        "..eggWge..",
        ".e.gYYg.e.",
        "...eWWg...",
        "..ee..ee..",
        ".ee....ee.",
    ],
    "riftarcanist": [  # fractured planar rift
        "....PP....",
        "...PWWP...",
        "..PMCCMP..",
        ".PMWKKWMP.",
        ".PMCWWCMP.",
        ".pMCWWCMp.",
        ".pMWKKWMp.",
        "..pMCCMp..",
        "...pPPp...",
        "....pp....",
    ],
    "mariner": [  # abyssal trident
        ".C..WW..C.",
        ".C..CC..C.",
        ".CC.CC.CC.",
        "..CCCCCC..",
        "...cCCc...",
        "....cc....",
        "...uccu...",
        "....cc....",
        "....cc....",
        "....uu....",
    ],
    "beasttamer": [  # paw print with heart pad
        ".Y......Y.",
        "YY.Y..Y.YY",
        "Y..Y..Y..Y",
        "...YYYY...",
        "..........",
        "..BBOOBB..",
        ".BBOYYOBB.",
        ".BBYYYYBB.",
        "..bbbbbb..",
        "...bbbb...",
    ],
    "druid": [  # blossoming verdant sprig
        "....MM....",
        "...MWWM...",
        ".gg.MM.gg.",
        "ggge..eggg",
        ".gggeeggg.",
        "...egee...",
        "....ee..g.",
        "....ee.gg.",
        "...egee...",
        "...eee....",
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


# LabPBR 1.3 metallic F0 codes per main path rim:
# 230=iron/steel, 231=gold, 234=copper/brass, 237=silver
PATH_METAL_F0 = {
    "engineer": 234,
    "archmage": 237,
    "occultist": 230,
    "warrior": 230,
    "primordial": 231,
    "voyager": 237,
}

# Symbol palette LabPBR material table: char -> (smoothness, f0, porosity_sss, emissive_alpha)
# LabPBR 1.3: alpha=255 means NO emission; 1..254 is linear emissive strength.
SYMBOL_SPEC = {
    "W": (240, 40, 85, 175),    # radiant white highlight / starlight
    "L": (225, 230, 0, 255),    # bright steel
    "G": (185, 230, 0, 255),    # mid steel
    "S": (140, 230, 0, 255),    # dark steel
    "K": (70, 12, 0, 255),      # matte dark crevice
    "Y": (235, 231, 0, 255),    # polished gold
    "y": (195, 231, 0, 255),    # shaded gold
    "O": (225, 40, 75, 165),    # ember / molten orange glow
    "R": (220, 38, 85, 145),    # crimson / ruby glow
    "r": (175, 34, 65, 255),    # deep ruby
    "B": (110, 14, 24, 255),    # wood / leather
    "b": (85, 12, 32, 255),     # dark wood / leather
    "g": (225, 40, 85, 155),    # verdant / soul-green glow
    "e": (165, 26, 65, 255),    # deep emerald / botanical
    "C": (240, 40, 95, 185),    # arcane cyan / plasma glow
    "c": (205, 36, 80, 130),    # deep cyan crystal
    "U": (225, 38, 85, 155),    # sapphire glow
    "u": (175, 30, 65, 255),    # deep sapphire
    "P": (230, 40, 90, 165),    # arcane violet glow
    "p": (180, 32, 70, 255),    # deep violet
    "M": (240, 40, 95, 185),    # magenta / mystic glow
    "T": (135, 16, 20, 255),    # bone / parchment / ivory
}


def clamp_byte(v):
    return max(0, min(255, int(round(v))))


def build_labpbr_normal(height_grid, mask_grid, strength=2.5):
    """Compute LabPBR 1.3 normal+AO+height map (_n.png) from a 16x16 height field."""
    h_img = Image.new("RGBA", (16, 16), (128, 128, 255, 255))
    px = h_img.load()

    def sample(x, y, fallback):
        if 0 <= x < 16 and 0 <= y < 16 and mask_grid[y][x]:
            return height_grid[y][x]
        return fallback

    for y in range(16):
        for x in range(16):
            if not mask_grid[y][x]:
                px[x, y] = (128, 128, 255, 255)
                continue
            hc = height_grid[y][x]
            edge_h = hc * 0.42
            tl = sample(x - 1, y - 1, edge_h)
            tc = sample(x,     y - 1, edge_h)
            tr = sample(x + 1, y - 1, edge_h)
            ml = sample(x - 1, y,     edge_h)
            mr = sample(x + 1, y,     edge_h)
            bl = sample(x - 1, y + 1, edge_h)
            bc = sample(x,     y + 1, edge_h)
            br = sample(x + 1, y + 1, edge_h)

            gx = (tr + 2.0 * mr + br) - (tl + 2.0 * ml + bl)
            gy = (bl + 2.0 * bc + br) - (tl + 2.0 * tc + tr)
            nx = -gx * strength * 0.25
            ny = -gy * strength * 0.25
            nz = 1.0
            inv = 1.0 / math.sqrt(nx * nx + ny * ny + nz * nz)
            nx *= inv
            ny *= inv

            # Ambient occlusion: darken recessed crevices next to taller neighbors
            n_sum, n_cnt = 0.0, 0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nxp, nyp = x + dx, y + dy
                if 0 <= nxp < 16 and 0 <= nyp < 16 and mask_grid[nyp][nxp]:
                    n_sum += height_grid[nyp][nxp]
                    n_cnt += 1
            diff = max(0.0, (n_sum / n_cnt - hc)) if n_cnt else 0.0
            ao = clamp_byte(255.0 - diff * 210.0)
            height_b = max(1, clamp_byte(hc * 254.0 + 1.0))

            px[x, y] = (
                clamp_byte((nx * 0.5 + 0.5) * 255.0),
                clamp_byte((ny * 0.5 + 0.5) * 255.0),
                ao,
                height_b,
            )
    return h_img


def build_labpbr_spec(spec_grid, mask_grid):
    """Build LabPBR 1.3 specular+F0+porosity/SSS+emissive map (_s.png)."""
    s_img = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    px = s_img.load()
    for y in range(16):
        for x in range(16):
            if mask_grid[y][x]:
                px[x, y] = spec_grid[y][x]
            else:
                px[x, y] = (0, 0, 0, 255)
    return s_img


def labpbr_from_rgba(img, emissive_boost=0.0):
    """Generate LabPBR 1.3 (_n, _s) maps for an existing RGBA PNG using luminance, saturation & bevels."""
    w, h = img.size
    im = img.convert("RGBA")
    src = im.load()
    mask = [[src[x, y][3] > 16 for x in range(w)] for y in range(h)]
    height = [[0.0] * w for _ in range(h)]
    spec = [[(0, 0, 0, 255)] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            r, g, b, _ = src[x, y]
            mx, mn = max(r, g, b), min(r, g, b)
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            sat = (mx - mn) / float(mx) if mx > 0 else 0.0

            # Edge bevel detection
            is_edge = any(
                not (0 <= x + dx < w and 0 <= y + dy < h and mask[y + dy][x + dx])
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge and lum < 0.25:
                height[y][x] = 0.52
                spec[y][x] = (90, 230, 0, 255)
            else:
                height[y][x] = min(1.0, 0.38 + lum * 0.52 + (0.10 if is_edge else 0.0))
                is_gold = (r > 180 and g > 130 and b < 115 and sat > 0.30)
                is_metal = (sat < 0.20 and lum > 0.35)
                if is_gold:
                    em = clamp_byte(140 + emissive_boost * 60) if (emissive_boost > 0.5 and lum > 0.78) else 255
                    spec[y][x] = (230, 231, 0, em)
                elif is_metal:
                    em = clamp_byte(175 + emissive_boost * 50) if (emissive_boost > 0.4 and lum > 0.88) else 255
                    spec[y][x] = (215, 230, 0, em)
                elif (sat > 0.35 and lum > 0.42) or (emissive_boost > 0.2 and lum > 0.65):
                    em_val = clamp_byte(min(225, 130 + lum * 65 + emissive_boost * 55))
                    spec[y][x] = (235, 40, 88, em_val)
                else:
                    spec[y][x] = (115, 18, 16, 255)

    # Support arbitrary size (16x16 standard) via same Sobel logic
    n_img = Image.new("RGBA", (w, h), (128, 128, 255, 255))
    npx = n_img.load()
    s_img = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    spx = s_img.load()

    def sample(xx, yy, fb):
        if 0 <= xx < w and 0 <= yy < h and mask[yy][xx]:
            return height[yy][xx]
        return fb

    for y in range(h):
        for x in range(w):
            spx[x, y] = spec[y][x]
            if not mask[y][x]:
                npx[x, y] = (128, 128, 255, 255)
                continue
            hc = height[y][x]
            eb = hc * 0.45
            gx = (sample(x+1, y-1, eb) + 2*sample(x+1, y, eb) + sample(x+1, y+1, eb)) - (sample(x-1, y-1, eb) + 2*sample(x-1, y, eb) + sample(x-1, y+1, eb))
            gy = (sample(x-1, y+1, eb) + 2*sample(x, y+1, eb) + sample(x+1, y+1, eb)) - (sample(x-1, y-1, eb) + 2*sample(x, y-1, eb) + sample(x+1, y-1, eb))
            nx, ny, nz = -gx * 0.62, -gy * 0.62, 1.0
            inv = 1.0 / math.sqrt(nx * nx + ny * ny + nz * nz)
            nx *= inv
            ny *= inv
            n_sum, n_cnt = 0.0, 0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if 0 <= x+dx < w and 0 <= y+dy < h and mask[y+dy][x+dx]:
                    n_sum += height[y+dy][x+dx]
                    n_cnt += 1
            diff = max(0.0, (n_sum / n_cnt - hc)) if n_cnt else 0.0
            ao = clamp_byte(255.0 - diff * 210.0)
            npx[x, y] = (
                clamp_byte((nx * 0.5 + 0.5) * 255.0),
                clamp_byte((ny * 0.5 + 0.5) * 255.0),
                ao,
                max(1, clamp_byte(hc * 254.0 + 1.0)),
            )
    return n_img, s_img


def rgba(c):
    return (*c, 255)


def medallion_with_pbr(main, is_main, rows, is_paragon=False):
    outline, shadow, mid, light, field, gem = FRAMES[main]
    rim_f0 = 231 if is_paragon else PATH_METAL_F0.get(main, 230)
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    mask = [[False] * 16 for _ in range(16)]
    height = [[0.0] * 16 for _ in range(16)]
    spec = [[(0, 0, 0, 255)] * 16 for _ in range(16)]

    for y in range(16):
        for x in range(16):
            r = math.hypot(x - 7.5, y - 7.5)
            if r > 8.0:
                continue
            mask[y][x] = True
            if r > 6.9:
                px[x, y] = rgba(PARAGON_GOLD[0] if is_paragon else outline)
                height[y][x] = 0.62
                spec[y][x] = (105, rim_f0, 0, 255)
            elif r > 5.9:
                d = (x - 7.5) + (y - 7.5)
                if is_paragon:
                    px[x, y] = rgba(PARAGON_GOLD[3] if d < -3 else PARAGON_GOLD[1] if d > 3 else PARAGON_GOLD[2])
                    height[y][x] = 0.94 if d < -2 else 0.86
                    spec[y][x] = (235, 231, 0, 255)
                else:
                    px[x, y] = rgba(light if d < -3 else shadow if d > 3 else mid)
                    height[y][x] = 0.90 if d < -2 else 0.82
                    spec[y][x] = (220 if d < -2 else 195, rim_f0, 0, 255)
            else:
                px[x, y] = rgba(field)
                height[y][x] = 0.35
                spec[y][x] = (75, 12, 0, 255)

    if is_main or is_paragon:
        p_out, p_dark, p_mid, p_light = PARAGON_GOLD if is_paragon else (outline, shadow, mid, light)
        p_f0 = 231 if is_paragon else rim_f0
        for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            for dx, dy, tone, role in (
                (0, 0, p_out, "out"), (1, 0, p_out, "out"), (2, 0, p_out, "out"),
                (0, 1, p_out, "out"), (0, 2, p_out, "out"),
                (1, 1, p_light, "hi"), (2, 1, p_mid, "mid"), (1, 2, p_mid, "mid"),
                (3, 1, p_out, "out"), (1, 3, p_out, "out"),
                (2, 2, gem, "gem"),
            ):
                x = 15 - dx if sx else dx
                y = 15 - dy if sy else dy
                px[x, y] = rgba(tone)
                mask[y][x] = True
                if role == "gem":
                    height[y][x] = 0.96
                    spec[y][x] = (242, 40, 92, 195 if is_paragon else 165)
                elif role == "hi":
                    height[y][x] = 0.95
                    spec[y][x] = (235, p_f0, 0, 255)
                elif role == "mid":
                    height[y][x] = 0.86
                    spec[y][x] = (210, p_f0, 0, 255)
                else:
                    height[y][x] = 0.60
                    spec[y][x] = (100, p_f0, 0, 255)
        for x, y in ((7, 1), (8, 1), (1, 7), (1, 8), (14, 7), (14, 8), (7, 14), (8, 14)):
            px[x, y] = rgba(gem)
            mask[y][x] = True
            height[y][x] = 0.95
            spec[y][x] = (242, 40, 92, 195 if is_paragon else 165)

    if is_paragon:
        g_out, g_dark, g_mid, g_light = PARAGON_GOLD
        crown = [
            (5, 0, g_light, "hi"), (6, 0, g_out, "out"), (7, 0, g_light, "hi"),
            (8, 0, g_light, "hi"), (9, 0, g_out, "out"), (10, 0, g_light, "hi"),
            (5, 1, g_mid, "mid"), (6, 1, g_light, "hi"), (7, 1, gem, "gem"),
            (8, 1, gem, "gem"), (9, 1, g_light, "hi"), (10, 1, g_mid, "mid"),
            (4, 0, g_out, "out"), (11, 0, g_out, "out"),
            (6, 15, g_dark, "mid"), (7, 15, g_mid, "mid"), (8, 15, g_mid, "mid"), (9, 15, g_dark, "mid"),
        ]
        for x, y, tone, role in crown:
            px[x, y] = rgba(tone)
            mask[y][x] = True
            if role == "gem":
                height[y][x] = 1.0
                spec[y][x] = (245, 40, 96, 215)
            elif role == "hi":
                height[y][x] = 1.0
                spec[y][x] = (240, 231, 0, 145)
            elif role == "mid":
                height[y][x] = 0.90
                spec[y][x] = (225, 231, 0, 255)
            else:
                height[y][x] = 0.62
                spec[y][x] = (105, 231, 0, 255)

    for gy, row in enumerate(rows):
        for gx, ch in enumerate(row):
            if ch in C:
                x, y = gx + 3, gy + 3
                px[x, y] = rgba(C[ch])
                mask[y][x] = True
                height[y][x] = 0.78 if ch in ("W", "Y", "C", "M", "P", "R", "O", "g") else 0.70
                sm, f0, ps, em = SYMBOL_SPEC[ch]
                if is_paragon and em < 255:
                    em = min(225, em + 25)
                spec[y][x] = (sm, f0, ps, em)

    return img, build_labpbr_normal(height, mask), build_labpbr_spec(spec, mask)


def medallion(main, is_main, rows, is_paragon=False):
    return medallion_with_pbr(main, is_main, rows, is_paragon)[0]


def keystone_with_pbr(outline, rows):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    mask = [[False] * 16 for _ in range(16)]
    height = [[0.0] * 16 for _ in range(16)]
    spec = [[(0, 0, 0, 255)] * 16 for _ in range(16)]

    filled = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch in C}
    for x, y in filled:
        ch = rows[y][x]
        px[x, y] = rgba(C[ch])
        mask[y][x] = True
        sm, f0, ps, em = SYMBOL_SPEC[ch]
        height[y][x] = 0.90 if em < 255 else (0.82 if f0 >= 230 else 0.72)
        spec[y][x] = (sm, f0, ps, em)
    for y in range(16):
        for x in range(16):
            if (x, y) not in filled and any(
                n in filled for n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            ):
                px[x, y] = rgba(outline)
                mask[y][x] = True
                height[y][x] = 0.50
                spec[y][x] = (95, 230, 0, 255)
    return img, build_labpbr_normal(height, mask), build_labpbr_spec(spec, mask)


def keystone(outline, rows):
    return keystone_with_pbr(outline, rows)[0]


def check_grid(name, rows, size):
    if len(rows) != size or any(len(r) != size for r in rows):
        raise SystemExit(f"{name}: grid is not {size}x{size}: {[len(r) for r in rows]}")


def build():
    icons, pbr = {}, {}
    for main, (_, _, specials) in MAIN_PATHS.items():
        for slug in [main] + [s[0] for s in specials]:
            check_grid(slug, SYMBOLS[slug], 10)
            base, norm, spec = medallion_with_pbr(main, slug == main, SYMBOLS[slug])
            icons[f"emblem_{slug}"] = base
            pbr[f"emblem_{slug}"] = (norm, spec)
        base, norm, spec = medallion_with_pbr(main, True, SYMBOLS[main], is_paragon=True)
        icons[f"paragon_{main}"] = base
        pbr[f"paragon_{main}"] = (norm, spec)
    for name in KEYSTONES:
        outline, rows = KEYSTONE_ART[name]
        check_grid(name, rows, 16)
        base, norm, spec = keystone_with_pbr(outline, rows)
        icons[name] = base
        pbr[name] = (norm, spec)
    assert len(icons) == 5 + 5 + len(SPECIAL) + len(KEYSTONES) == 52
    return icons, pbr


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


def emit_existing_companions():
    """Emit LabPBR 1.3 _n.png / _s.png for legacy emblems, Tier 1-5 Catalysts, and Twilight Key."""
    extra = [
        ("twilight_key", 0.55),
        ("tier_1_catalyst", 0.35),
        ("tier_2_catalyst", 0.50),
        ("tier_3_catalyst", 0.65),
        ("tier_4_catalyst", 0.80),
        ("tier_5_catalyst", 0.95),
    ]
    for slug in (*RETIRED_MAIN_SLUGS, *RETIRED_SPEC_SLUGS):
        extra.append((f"emblem_{slug}", 0.15))

    written = 0
    for name, boost in extra:
        base_path = OUT_DIR / f"{name}.png"
        if not base_path.exists():
            continue
        with Image.open(base_path) as im:
            n_img, s_img = labpbr_from_rgba(im, emissive_boost=boost)
        n_img.save(OUT_DIR / f"{name}_n.png")
        s_img.save(OUT_DIR / f"{name}_s.png")
        written += 1
    return written


def main():
    icons, pbr = build()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, img in icons.items():
        img.save(OUT_DIR / f"{name}.png")
        n_img, s_img = pbr[name]
        n_img.save(OUT_DIR / f"{name}_n.png")
        s_img.save(OUT_DIR / f"{name}_s.png")
    extra_pbr = emit_existing_companions()
    contact_sheet(icons)
    bad = []
    for name in icons:
        with Image.open(OUT_DIR / f"{name}.png") as im:
            colours = im.getcolors(256)
            alphas = {c[1][3] for c in colours}
            max_cols = 24 if name.startswith("paragon_") else 17
            if im.size != (16, 16) or im.mode != "RGBA" or alphas != {0, 255} or len(colours) > max_cols:
                bad.append((name, im.size, im.mode, alphas, len(colours)))
        for suf in ("_n.png", "_s.png"):
            p = OUT_DIR / f"{name}{suf}"
            if not p.exists():
                bad.append((name + suf, "missing"))
    print(f"{len(icons)} base + LabPBR triplets written (+{extra_pbr} existing-item LabPBR pairs), problems: {bad or 'none'}")
    print(f"sheet: {SHEET_PATH}")


if __name__ == "__main__":
    main()
