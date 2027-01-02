#!/usr/bin/env python3
"""16x16 pixel art + LabPBR 1.3 normal (_n.png) & specular (_s.png) maps for all
110 Triple Apex Crests (30 Pure Path Masters + 80 Cross-Path Hybrids).

A Crest is a cut shield-shaped rune stone:
  - Cross-path Apexes split the border into 3 radial/tri-color segments matching their 3 parent paths.
  - Pure Path Master Apexes use their main path's frame accented with gilded gold corners & peak.

Retired legacy crest base textures (hearthwitch, lichregent, railmagnate) are preserved untouched
on disk, with LabPBR 1.3 companion _n.png / _s.png maps emitted alongside them.

Run: uv run --with pillow scripts/paths/generate_crests.py
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from generate_textures import (  # noqa: E402
    C,
    FRAMES,
    OUT_DIR,
    PATH_METAL_F0,
    SYMBOL_SPEC,
    build_labpbr_normal,
    build_labpbr_spec,
    check_grid,
    labpbr_from_rgba,
    rgba,
)
from registry import HYBRIDS, RETIRED_CREST_SLUGS, SPECIAL  # noqa: E402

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

    # =========================================================================
    # 20 NEW PURE PATH MASTERS
    # =========================================================================
    # --- Engineer (4) ---
    "titanfoundry": [  # molten crucible pouring glowing slag over gears
        "..O.YY.O..",
        ".OOYYYYOO.",
        "SSLLLLLLSS",
        "SLOOYYOOLS",
        "SLOYWWYOLS",
        "SSLOOOOLSS",
        "..SGOOGS..",
        ".YYSOOSYY.",
        "YY.SOOS.yy",
        "...yyyy...",
    ],
    "omnigridadmiral": [  # winged naval helm with glowing ME network node
        "W...CC...W",
        "LW.CWWC.WL",
        "LLWCCCCWLL",
        "..YLLLLy..",
        ".YLYCCYLy.",
        "YYLCCWWLYy",
        ".YLYCCYLy.",
        "..yLLLLy..",
        ".y..YY..y.",
        "....yy....",
    ],
    "ironfreightmaster": [  # heavy steel cowcatcher front with brass pistons
        "YYYYYYYYyy",
        ".SLLLLLLS.",
        "SLGWWWWGLS",
        "SLGWYYWGLS",
        "SGGGGGGGGS",
        "SSLLGGLLSS",
        "S.L.SS.L.S",
        "O.L.SS.L.O",
        "OOLLLLLLOO",
        ".yY....Yy.",
    ],
    "stratospheresov": [  # orbital rocket nose framed by golden delta wings
        "....WW....",
        "...WCCW...",
        "..WWCCWW..",
        ".W.WLLW.W.",
        "YW.WCCW.WY",
        "YYWWLLWWYY",
        "YYYWLLWYYY",
        ".yyOYYOyy.",
        "...OYYO...",
        "....OO....",
    ],
    # --- Archmage (4) ---
    "spellforgesavant": [  # flaming rune blade crossing a crescent star
        "..YY...WWC",
        ".YYy..WCCc",
        "YYy..WCCc.",
        "YYy.WCCc..",
        "YYy.WMP...",
        ".YYYWMP...",
        "..yYPP....",
        "..bYY..W..",
        ".bb.Y.WWW.",
        "YY.....W..",
    ],
    "nexusarchon": [  # triple interlocking arcane rings around a bright nexus
        "...PPPP...",
        ".PP.CC.PP.",
        "P..CWWC..P",
        "P.CWMMWC.P",
        "PCWMYYMWCP",
        "PCWMYYMWCP",
        "P.CWMMWC.P",
        "P..CWWC..P",
        ".pp.cc.pp.",
        "...pppp...",
    ],
    "arcaneinquisitor": [  # glowing balance staff crowned by lightning sigil
        "....YY....",
        "..CCWWCC..",
        ".CWWYYWWC.",
        "C..YMMY..C",
        "...YWWY...",
        ".PP.YY.PP.",
        "PMP.YY.PMP",
        ".P..YY..P.",
        "....yy....",
        "...yyyy...",
    ],
    "celestialartificer": [  # armillary sphere enclosing a glowing faceted gem
        "....YY....",
        "..YYYYYY..",
        ".Y.PMMP.y.",
        "Y.PMWWMP.y",
        "YPMWCCWMPy",
        "YPMWCCWMPy",
        "Y.PMWWMP.y",
        ".y.pPPp.y.",
        "..yyyyyy..",
        "....yy....",
    ],
    # --- Occultist (4) ---
    "nightmaredemon": [  # horned crimson demon visage with glowing soul eyes
        "R........R",
        "RR.PPPP.rr",
        "rRPPPPPPrr",
        ".RPPKKPPR.",
        ".RPKgKgPR.",
        ".RPPPPPPp.",
        "..PRWWPR..",
        "..pRKKRp..",
        "...pRRp...",
        "....pp....",
    ],
    "crimsonsoulwitch": [  # crimson witch hat over a floating soul lantern
        ".....RR...",
        "....RRRR..",
        "...RRr.r..",
        "..RRRRr...",
        ".RRYRRYr..",
        "RRRRRRRRrr",
        "...LCCL...",
        "..LCWWCL..",
        "..LCggCL..",
        "...LLLL...",
    ],
    "sanguinepactlord": [  # crimson seal pentagram dripping into a scythe edge
        "..RRRRRR..",
        ".RWW..WWR.",
        "RW.RRRR.WR",
        "R.R.WW.R.R",
        "R.RWWWWp.R",
        "R..RWWp..R",
        ".R.rRRr.R.",
        "..rRRRRr..",
        "...rRrr...",
        "....rr....",
    ],
    "nightshadevampire": [  # spread crimson bat wings over a glowing skull
        "R........R",
        "RR.TTTT.RR",
        "RRRTWWTRRR",
        "RRKTKKTKRR",
        "RRTgTTgTRR",
        ".RRTTTTRR.",
        "..rTKKTr..",
        "..rTTTTr..",
        "...r..r...",
        "..........",
    ],
    # --- Warrior (4) ---
    "vanguardparagon": [  # radiant golden-steel crest shield & upward greatsword
        "....WW....",
        "...LWWL...",
        ".Y.LWWL.Y.",
        "YYYLWWLYYY",
        "YLLWWWWLLY",
        "YLLWWWWLLY",
        ".YLWWWWLY.",
        "..YLWWLY..",
        "...YbbY...",
        "....YY....",
    ],
    "siegestalker": [  # sniper reticle locked over a heavy artillery barrel
        "....RR....",
        "..LLRRLL..",
        ".L..RR..L.",
        "L..WWWW..L",
        "RRRWGGRRRR",
        "L..GGGG..L",
        ".L.GYYG.L.",
        "..LGRRGL..",
        "...G..G...",
        "..yY..Yy..",
    ],
    "dreadnoughtknight": [  # heavy steel war-helm flanked by twin cannons
        "SS.LLLL.SS",
        "SG.LWWL.GS",
        "SSLLLLLLSS",
        ".SLKKKKLS.",
        ".SLRLLRLS.",
        ".SLLLLLLS.",
        "SSLLKKLLSS",
        "SGLLLLLLGS",
        "SS.GGGG.SS",
        "...SSSS...",
    ],
    "relicmarksman": [  # golden winged bow drawing a radiant starlight arrow
        "W..YYYY...",
        "LW..W.YY..",
        "LLW.W..YY.",
        ".LW.W...Y.",
        "..WWWWWWWW",
        "..WCCWWWWC",
        ".LW.W...y.",
        "LLW.W..yy.",
        "LW..W.yy..",
        "W..yyyy...",
    ],
    # --- Primordial (4) ---
    "wyrmtidesovereign": [  # dragon crest rising from frozen tidal waves
        "..CC..CC..",
        ".CWWCCWWC.",
        "C..CYYC..C",
        "..CYYYYC..",
        ".CCYKKYCC.",
        "CCcCCCCcCC",
        "CWWCCCCWWC",
        "cCCuuuuCCc",
        ".ccuWWucc.",
        "..uuuuuu..",
    ],
    "moongrovealpha": [  # golden crescent cradling an antlered forest wolf
        ".Y......Y.",
        "YY.g..g.YY",
        "Y..gggg..Y",
        "..gLLLLg..",
        ".gLLWWLLg.",
        ".gLYLLYLg.",
        "..gLLLLg..",
        "..eLWWLe..",
        "...eKKe...",
        "....ee....",
    ],
    "primalleviathan": [  # horned sea-dragon maw breathing blazing fire
        ".C......C.",
        "CC.OOOO.CC",
        "C.OOYYOO.C",
        ".OOYWWYOO.",
        "COOYKKYOOC",
        "CCOOOOOOCC",
        ".CCrRRrCC.",
        "..cWWWWc..",
        "...cRRc...",
        "....cc....",
    ],
    "wildwoodpilgrim": [  # glowing verdant portal arch with golden stag antlers
        "T........T",
        ".T.gggg.T.",
        "..TggggT..",
        ".ggPPPPgg.",
        ".gPMWWMPg.",
        ".gPWWWWPg.",
        ".gPMWWMPg.",
        ".egPPPPge.",
        "..eePPee..",
        "...eeee...",
    ],

    # =========================================================================
    # 40 NEW CROSS-PATH HYBRIDS (DRAMATIC SIGNATURE EMBLEMS)
    # =========================================================================
    "blooddragon": [  # fierce crimson dragon head dripping scarlet blood, gold slit eye
        "R........R",
        "RR......rR",
        "RRR.RR.RRR",
        ".RRRRRRRR.",
        ".RRYKKYRR.",
        "RRRYKKYRRR",
        ".RRRWWWRR.",
        "..RRRRRr..",
        "...rRRr...",
        "....RR....",
    ],
    "dragonsorcerer": [  # starlight-crowned dragon wings framing a radiant arcane star
        "P...WW...P",
        "PP.YWWY.PP",
        "PMPWWWWPMP",
        "PP.WCCW.PP",
        ".PWWMMWWP.",
        ".PPWCCWPP.",
        "..PPWWPP..",
        "...pPPp...",
        "..Y.pp.Y..",
        "....YY....",
    ],
    "dracolich": [  # horned ivory dragon skull with blazing purple soul eyes
        "T........T",
        "TT.YYYY.TT",
        ".TTYYYYTT.",
        ".TTTTTTTT.",
        "TTKKTTKKTT",
        "TTPKTTKPTT",
        ".TTTKKTTT.",
        "..TTTTTT..",
        "..TKTKTT..",
        "...TTTT...",
    ],
    "riftwyrmadmiral": [  # purple rift wings flanking a golden dragonship compass
        "P...YY...P",
        "PP.PWWP.PP",
        "PMPYOOYPMP",
        "PP.OYYO.PP",
        ".PPOYYOPP.",
        ".PP.YY.PP.",
        "..PBBBBP..",
        "...BBBB...",
        "....bb....",
        "..........",
    ],
    "sanguinemainframe": [  # crimson blood-core inside a glowing cyan AE2 grid
        "CC..RR..CC",
        "CW.RRRR.WC",
        "..RWRRRR..",
        "CCRRRRRRCC",
        "CWWRWWRWWC",
        "CCRRRRRRCC",
        "..RRRRrr..",
        "cc.rrrr.cc",
        "cc..rr..cc",
        "..........",
    ],
    "abyssalautomaton": [  # brass diving helmet with glowing cyan visor & gears
        "...YYYY...",
        "..YYLLYY..",
        ".YLCCCCLY.",
        "YYLCWWCLYY",
        "YYLCCCCLYY",
        "YYLCccCLYY",
        ".YLGGGGSY.",
        "..yySSyy..",
        ".Y..SS..y.",
        "....yy....",
    ],
    "arcreactorsmith": [  # blazing cyan arc-reactor ring crossed by a spellhammer
        "...CCCC...",
        ".CCWWWWCC.",
        "CCWYYYYWCC",
        "CWYYWWYYWC",
        "CWYWWWWYWC",
        "CCWYYYYWCC",
        ".CCWWWWCC.",
        "...cBBc...",
        "....BB....",
        "...bbbb...",
    ],
    "crimsonreactor": [  # nuclear trefoil pulsing with scarlet blood & violet vis
        "...RRRR...",
        "..RRWWRR..",
        ".P.RRRR.P.",
        "PP..YY..PP",
        "PP.YWWY.PP",
        ".p..YY..p.",
        ".RR.pp.RR.",
        "RRRR..RRRR",
        ".rrr..rrr.",
        "..........",
    ],
    "cyberspellblade": [  # neon-cyan runed katana framed by digital circuit nodes
        ".......CCC",
        "..C...CCWW",
        "..c..CCWW.",
        "....CCWW..",
        "...CCWW..C",
        ".PP.WW...c",
        "..PPWW....",
        "..bYYPP...",
        ".bb..Y....",
        "YY........",
    ],
    "starlitironlich": [  # crowned iron skull under a four-point starlight halo
        "....WW....",
        "..Y.WW.Y..",
        "...YYYY...",
        "..LLLLLL..",
        ".LWWLLLLG.",
        "LKKKLLKKKG",
        "LKCKLLCKKG",
        ".LLLKKLLG.",
        "..LKLKLG..",
        "..GGGGGG..",
    ],
    "clockworkenchanter": [  # brass gear teeth surrounding a radiant pink-cyan gem
        "....YY....",
        ".Y.YYYY.Y.",
        "..YYCCYY..",
        ".YYMWWMYY.",
        "YYMWCCWMYY",
        "YYMWCCWMYY",
        ".YYMWWMYY.",
        "..yyCCyy..",
        ".y.yyyy.y.",
        "....yy....",
    ],
    "arcanefoundry": [  # blazing artillery shell wrapped in violet thaumic runes
        ".......PP.",
        "......PWWP",
        ".....LWWLL",
        "....LOOOLL",
        "...LYYOOL.",
        "..PPYYOO..",
        ".PWWYYO...",
        ".PPPGG....",
        "..yGG.....",
        ".yy.......",
    ],
    "spiritlineexpress": [  # verdant ghost locomotive with glowing emerald headlamp
        "...gggg...",
        "..ggWWgg..",
        ".gLLLLLLg.",
        "gLGgWWgGLe",
        "gLGGGGGGLe",
        ".ePPPPPPee",
        ".eeEEEEee.".replace("E", "e"),
        "..g.LL.g..",
        ".g.L..L.g.",
        "....ee....",
    ],
    "phantomcovenline": [  # ghostly rail lantern dripping purple witch-fire
        "....YY....",
        "..YYYYYY..",
        ".LPPPPPPGL",
        ".LPWWWWPGL",
        ".LPWCCWPGL",
        ".LPPPPPPGL",
        "..GGGGGG..",
        "..L.PP.L..",
        ".L..pp..L.",
        "....pp....",
    ],
    "crimsoncorsair": [  # red-sailed airship crest with crescent vampire fangs
        "...RRRR...",
        "..RRWWRR..",
        ".RRRRRRRR.",
        "RRRRRRRRrr",
        ".yyyyyyyy.",
        "..W....W..",
        ".BBBBBBBB.",
        "..BBRRBB..",
        "...bbbb...",
        "..........",
    ],
    "covenskyfleet": [  # winged purple broomstick blazing across clouds
        "W........W",
        "LW..PP..WL",
        "LLWPPPPWLL",
        ".L.PPPP.L.",
        "..PPYYPP..",
        "bbbbYYbbbb",
        "...bYYb...",
        "..YYOOYY..",
        ".YYOYYOYY.",
        "..yyyyyy..",
    ],
    "hellfirewartrain": [  # demonic iron train front breathing magma flames
        "R........R",
        "RR.LLLL.RR",
        ".RLGGGGSR.",
        ".RGOYYOGR.",
        ".RGYWWYGR.",
        ".RGOOOOGS.",
        "SSSSSSSSSS",
        ".ROOYYOOR.",
        "..RROORR..",
        "...rrrr...",
    ],
    "orbitalexterminator": [  # planetary ring pierced by a glowing crimson laser beam
        "....RR....",
        "....RR....",
        "..CCWWCC..",
        ".CCWWWWCC.",
        "YYCWWRWCYY",
        "Y.CWWRWC.y",
        ".CCWWWWCC.",
        "..ccRRcc..",
        "....RR....",
        "....rr....",
    ],
    "ironrelichunter": [  # riveted steel reliquary ring set with an emerald-gold gem
        "...gggg...",
        "..gWWWWg..",
        "...gYYg...",
        "..LLLLLL..",
        ".LLYYYYLL.",
        "LLY....YLL",
        "LL......LL",
        "LLY....YGG",
        ".GGYYYYGG.",
        "..GGGGGG..",
    ],
    "leviathanhunter": [  # greatsword splitting a giant curling abyssal wave
        "....WW....",
        "...LWWL...",
        "C..LWWL..C",
        "CC.LWWL.CC",
        "CWWLWWLWWC",
        "CCCLWWLCCC",
        ".CCYYYYCC.",
        "..ccbbcc..",
        "...ubbu...",
        "....YY....",
    ],
    "mythiclycan": [  # radiant golden-fanged wolf mask crowned with a pink gem
        "...MMMM...",
        "..MWWWWM..",
        "Y..MMMM..y",
        "YYLLLLLLyy",
        "YLGLLLLGGL",
        "YLYLLLLYGL",
        ".LLWWWWGG.",
        "..LWKKWG..",
        "...WWWW...",
        "....YY....",
    ],
    "soulexecutioner": [  # golden-hilted soul axe cleaving a bright wisp
        ".CCWWWWCC.",
        "CWWLLLLWWC",
        "CWLGGGGSWC",
        "CWLGGGGSWC",
        ".CC.YY.CC.",
        "....YY....",
        "....bb....",
        "....bb....",
        "...YbbY...",
        "....YY....",
    ],
    "planarbombardier": [  # purple dimensional portal firing a blazing cannonball
        "..PPPPPP..",
        ".PPWWWWPP.",
        "PPWSSSSWPP",
        "PWSSLLSSWP",
        "PWSSSSSSWP",
        "PPWOOOOOPP",
        ".PPYYYYPP.",
        "..ppOOpp..",
        "...pppp...",
        "..........",
    ],
    "arcanerelicshot": [  # jewelled golden bow firing a glowing violet-cyan arrow
        "..YYYY....",
        ".YY..YY...",
        ".W....YY..",
        ".W..P..Y..",
        "CWPPWWPPCC",
        "CWPPWWPPCC",
        ".W..P..y..",
        ".W....yy..",
        ".yy..yy...",
        "..yyyy....",
    ],
    "dreadartillerist": [  # ghostly turquoise anchor crossed with a black cannon
        "....CC....",
        "...CWWC...",
        "....CC..SS",
        ".CC.CC.LGS",
        "..C.CCLGGS",
        "...LCCGGS.",
        "C.LGGCC..C",
        "CCGG.CC.CC",
        ".CGGCCCCc.",
        "...cccc...",
    ],
    "bloodmoonpredator": [  # crimson full moon silhouette with twin glowing eyes & arrow
        "...RRRR...",
        ".RRRRRRRR.",
        "RRRRRRRRRr",
        "RRYYRRYYRr",
        "RRRRRRRRRr",
        "WWWWWWWWWW",
        "RRRRRRRRrr",
        "RRRRRRRRrr",
        ".RRRRRRrr.",
        "...rrrr...",
    ],
    "eclipseharbinger": [  # black sun eclipsed by a golden corona & crimson drip
        "...YYYY...",
        ".YYWWWWYY.",
        "YWWKKKKWWY",
        "YWKKKKKKWY",
        "YWKKKKKKWY",
        "YWWKKKKWWY",
        ".YYRRRRYY.",
        "...RRRR...",
        "....RR....",
        "....rr....",
    ],
    "demonberserker": [  # twin blazing demonic cleavers crossed over wolf fangs
        "O........O",
        "RO......OR",
        ".RO....OR.",
        "..RO..OR..",
        "...RYYR...",
        "..YRWWYR..",
        ".Y.RYYR.Y.",
        "..bW..Wb..",
        ".bb....bb.",
        "R........R",
    ],
    "sanguinebotanist": [  # crimson thorny rose blooming on an arrow shaft
        "...RRRR...",
        "..RRWWRR..",
        ".RRRYYRRR.",
        "..RRRRRR..",
        ".g..RR..g.",
        "ggg.ee.ggg",
        ".gg.ee.gg.",
        "....ee....",
        "...eeee...",
        "....WW....",
    ],
    "celestialoracle": [  # radiant golden-star all-seeing eye framed by moons
        "....YY....",
        ".Y..WW..Y.",
        "..YYYYYY..",
        ".YYWWWWYY.",
        "YYWWPPWWYY",
        "YYWPKKPWYY",
        ".YYWWWWYY.",
        "..YYYYYY..",
        ".y..PP..y.",
        "....yy....",
    ],
    "familiararchon": [  # glowing arcane fox/spirit familiar wearing a golden halo
        "..YYYYYY..",
        ".Y......Y.",
        "P........P",
        "PP.MMMM.PP",
        "PMMWWWWMPP",
        "PMCWMMCWWP",
        ".PMMMMMMP.",
        "..pWWWWp..",
        "...pppp...",
        "..........",
    ],
    "blightedreaver": [  # jade-venomed scythe looping around a golden relic ring
        "..gggggg..",
        ".ggWWWWgg.",
        "ggWeeeeWgg",
        "gW..YYYY..",
        "g..YY..YY.",
        "...Y.bb.Y.",
        "...Y.bb.Y.",
        "...YYbbYY.",
        "....bbbb..",
        "...bb.....",
    ],
    "riftbladetamer": [  # purple rift-edged sword bisecting a golden beast paw
        "....PP....",
        "...PWWP...",
        ".Y.PWWP.Y.",
        "YY.PWWP.YY",
        "...PWWP...",
        "..BPWWPB..",
        ".BBPWWPBB.",
        "..bYYYYb..",
        "....bb....",
        "....PP....",
    ],
    "radiantwildhunter": [  # golden solar stag head crowned by crossed arrows
        "W..Y..Y..W",
        ".WY....YW.",
        "..YYYYYY..",
        ".Y.YWWY.Y.",
        "..YWWWWY..",
        "..YYKKYY..",
        "...YYYY...",
        "..B.YY.B..",
        ".B......B.",
        "..........",
    ],
    "tidalbotanist": [  # verdant waterwheel paddle wrapped in cyan coral kelp
        "...gggg...",
        ".ggYYYYgg.",
        "gY.YCCY.Yg",
        "gYCCWWCCYg",
        "YYCWWWWCYY",
        "gYCCWWCCYg",
        "gY.YCCY.Yg",
        ".eeYYYYee.",
        "...eeee...",
        "..cccccc..",
    ],
    "astralmonarch": [  # radiant jewelled sky-crown resting on angel wings
        "W..YYYY..W",
        "LW.YWWY.WL",
        "LLYYYYYYLL",
        "LLYYCCYYLL",
        ".LYYYYYYL.",
        ".LLWWWWLL.",
        "..LLWWLL..",
        "...LLLL...",
        "....YY....",
        "....yy....",
    ],
    "voidspellsinger": [  # glowing arcane lyre/tuning-fork resonating with dark souls
        ".P......P.",
        ".PP.CC.PP.",
        ".P.CWWC.P.",
        ".P.CWWC.P.",
        ".PP.CC.PP.",
        "..PPPPPP..",
        "...pPPp...",
        "....PP....",
        "...pppp...",
        "..pp..pp..",
    ],
    "solarforgewarden": [  # sun-blazing cauldron radiating golden fusion rings
        "...OYYO...",
        "..OYYYYO..",
        ".GGGGGGGG.",
        "GGOYYYYOGG",
        "GGOWWWWOGG",
        ".GGGGGGGG.",
        ".SSSSSSSS.",
        "..PPSSPP..",
        ".PP.OO.PP.",
        "..pOOOOp..",
    ],
    "safarifoundry": [  # riveted steel trophy horn mounted on a brass shield
        "T........T",
        "TT......TT",
        ".TTLLLLTT.",
        "..LWWWWL..",
        ".YLGGGGSY.",
        ".YLGYYGSY.",
        ".YLGGGGSY.",
        "..ySSSSy..",
        "...yyyy...",
        "..........",
    ],
    "moonrailstalker": [  # silver crescent moon hanging over twin glowing railway tracks
        "..WWWW....",
        ".WWLL.....",
        "WWL...YY..",
        "WWL..YWWY.",
        "WWLL..YY..",
        ".WWLLLL...",
        "..LBBBB...",
        ".L......L.",
        "LBBBBBBBBL",
        "L........L",
    ],
}


PURE_GOLD = ((44, 28, 6), (174, 118, 22), (242, 192, 52), (255, 246, 168))


def tones_triple(slug):
    """Frame (light, mid, shadow, metal_f0) quads for the 3 parent paths (and is_pure flag)."""
    entry = HYBRIDS[slug]
    parents = entry[1]
    is_pure = bool(entry[3])
    t = []
    for p in parents:
        main_p = SPECIAL[p][0]
        f = FRAMES[main_p]
        t.append((f[3], f[2], f[1], PATH_METAL_F0.get(main_p, 230)))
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


def stone_with_pbr(slug):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    mask = [[False] * 16 for _ in range(16)]
    height = [[0.0] * 16 for _ in range(16)]
    spec = [[(0, 0, 0, 255)] * 16 for _ in range(16)]
    triples, is_pure = tones_triple(slug)

    for y in range(16):
        for x in range(16):
            if not inside(x, y):
                continue
            mask[y][x] = True
            d = depth(x, y)
            if is_pure:
                light, mid, shadow, f0 = triples[0]
                if d == 0:
                    tone = PURE_GOLD[0]
                    height[y][x] = 0.60
                    spec[y][x] = (110, 231, 0, 255)
                elif d == 1:
                    tone = light if x + y < 15 else mid
                    height[y][x] = 0.92 if x + y < 15 else 0.86
                    spec[y][x] = (230 if x + y < 15 else 210, f0, 0, 255)
                elif d == 2:
                    tone = mid if x + y < 15 else shadow
                    height[y][x] = 0.80
                    spec[y][x] = (195, f0, 0, 255)
                else:
                    tone = FIELD if x + y < 17 else FIELD_DEEP
                    height[y][x] = 0.34
                    spec[y][x] = (75, 12, 0, 255)
            else:
                sec = sector_index(x, y)
                light, mid, shadow, f0 = triples[sec]
                if d == 0:
                    tone = OUTLINE
                    height[y][x] = 0.56
                    spec[y][x] = (95, f0, 0, 255)
                elif d == 1:
                    tone = light
                    height[y][x] = 0.90
                    spec[y][x] = (222, f0, 0, 255)
                elif d == 2:
                    tone = mid if sec == 0 else shadow
                    height[y][x] = 0.78
                    spec[y][x] = (192, f0, 0, 255)
                else:
                    tone = FIELD if x + y < 17 else FIELD_DEEP
                    height[y][x] = 0.34
                    spec[y][x] = (75, 12, 0, 255)
            px[x, y] = rgba(tone)

    if is_pure:
        # Gilded gold corners & bottom point distinguishing Pure Path Master Apexes
        for x, y, tone, is_hi in (
            (3, 0, PURE_GOLD[3], True), (4, 0, PURE_GOLD[2], False),
            (11, 0, PURE_GOLD[2], False), (12, 0, PURE_GOLD[3], True),
            (1, 1, PURE_GOLD[3], True), (14, 1, PURE_GOLD[3], True),
            (7, 0, PURE_GOLD[3], True), (8, 0, PURE_GOLD[3], True),
            (7, 1, PURE_GOLD[2], False), (8, 1, PURE_GOLD[2], False),
            (6, 14, PURE_GOLD[2], False), (9, 14, PURE_GOLD[2], False),
            (7, 15, PURE_GOLD[3], True), (8, 15, PURE_GOLD[3], True),
        ):
            px[x, y] = rgba(tone)
            height[y][x] = 1.0 if is_hi else 0.92
            spec[y][x] = (242, 231, 0, 150 if is_hi else 255)
    return img, mask, height, spec, is_pure


def crest_with_pbr(slug):
    img, mask, height, spec, is_pure = stone_with_pbr(slug)
    px = img.load()
    rows = SYMBOLS[slug]
    check_grid(slug, rows, 10)
    symbol = {(x + 3, y + 2): ch for y, row in enumerate(rows) for x, ch in enumerate(row) if ch in C}
    for x, y in symbol:
        for n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if n not in symbol and inside(*n):
                px[n] = rgba(OUTLINE)
                height[n[1]][n[0]] = 0.42
                spec[n[1]][n[0]] = (68, 12, 0, 255)
    for (x, y), ch in symbol.items():
        assert inside(x, y), f"{slug}: symbol pixel {(x, y)} is outside the stone"
        px[x, y] = rgba(C[ch])
        sm, f0, ps, em = SYMBOL_SPEC[ch]
        if is_pure and em < 255:
            em = min(220, em + 20)
        height[y][x] = 0.84 if em < 255 else (0.78 if f0 >= 230 else 0.72)
        spec[y][x] = (sm, f0, ps, em)
    return img, build_labpbr_normal(height, mask), build_labpbr_spec(spec, mask)


def crest(slug):
    return crest_with_pbr(slug)[0]


def contact_sheet(icons):
    """Each icon at 8x and 1x on a slot-grey background, ten per row, with its slug."""
    cols, cw, ch = 10, 190, 156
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


def emit_legacy_crest_pbr():
    written = 0
    for slug in RETIRED_CREST_SLUGS:
        name = f"crest_{slug}"
        base_path = OUT_DIR / f"{name}.png"
        if not base_path.exists():
            continue
        with Image.open(base_path) as im:
            n_img, s_img = labpbr_from_rgba(im, emissive_boost=0.2)
        n_img.save(OUT_DIR / f"{name}_n.png")
        s_img.save(OUT_DIR / f"{name}_s.png")
        written += 1
    return written


def main():
    missing = set(HYBRIDS) - set(SYMBOLS)
    assert not missing, f"missing crest symbols: {sorted(missing)}"
    assert len(HYBRIDS) == 110, f"expected 110 active crests, got {len(HYBRIDS)}"
    icons, pbr = {}, {}
    for slug in HYBRIDS:
        base, norm, spec = crest_with_pbr(slug)
        icons[f"crest_{slug}"] = base
        pbr[f"crest_{slug}"] = (norm, spec)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, img in icons.items():
        img.save(OUT_DIR / f"{name}.png")
        n_img, s_img = pbr[name]
        n_img.save(OUT_DIR / f"{name}_n.png")
        s_img.save(OUT_DIR / f"{name}_s.png")
    legacy_cnt = emit_legacy_crest_pbr()
    contact_sheet(icons)

    bad, seen = [], set()
    for name in icons:
        with Image.open(OUT_DIR / f"{name}.png") as im:
            alphas = {c[1][3] for c in im.getcolors(256)}
            if im.size != (16, 16) or im.mode != "RGBA" or alphas != {0, 255}:
                bad.append((name, im.size, im.mode, alphas))
            seen.add(im.tobytes())
        for suf in ("_n.png", "_s.png"):
            if not (OUT_DIR / f"{name}{suf}").exists():
                bad.append((name + suf, "missing"))
    if len(seen) != len(icons):
        bad.append(("duplicates", len(icons) - len(seen)))
    print(f"{len(icons)} base + LabPBR triplets written (+{legacy_cnt} legacy LabPBR pairs), {len(seen)} distinct, problems: {bad or 'none'}")
    print(f"sheet: {SHEET_PATH}")


if __name__ == "__main__":
    main()
