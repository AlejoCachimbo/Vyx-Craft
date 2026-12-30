#!/usr/bin/env python3
"""
Vyx-Craft Ascendant Bosses 16x16 Pixel Art Texture Generator.
Generates crisp, unblurred 16x16 PNGs for all 15 Sigils, 15 Remembrances,
and 2 Convergence Synthesis Seals, plus a labeled contact sheet for inspection.
"""
import os
from PIL import Image, ImageDraw

OUT_DIR = "/home/alejo/Vyx-Craft/kubejs/assets/vyx/textures/item"
SHEET_PATH = "/home/alejo/.cache/vyx-testserver/ascendants-sheet.png"

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(SHEET_PATH), exist_ok=True)

# Tier border palettes: (dark_outline, mid_metal, highlight)
TIER_FRAMES = {
    2: ((38, 42, 48, 255), (124, 134, 146, 255), (204, 214, 224, 255)),
    3: ((62, 44, 20, 255), (186, 142, 54, 255), (248, 220, 122, 255)),
    4: ((36, 18, 52, 255), (118, 62, 168, 255), (206, 152, 255, 255)),
    5: ((58, 24, 34, 255), (214, 118, 72, 255), (255, 232, 168, 255)),
    6: ((24, 14, 38, 255), (196, 156, 255, 255), (255, 248, 200, 255)),
}

# Boss palettes: (id, tier, bg_dark, primary, accent, glow)
BOSSES = [
    ("briar_king",           2, (16, 36, 18, 255),  (58, 138, 52, 255),  (138, 198, 72, 255), (212, 248, 130, 255)),
    ("tempest_wyrm",         2, (28, 46, 68, 255),  (118, 178, 228, 255),(210, 236, 255, 255),(255, 255, 255, 255)),
    ("cinderlord",           2, (46, 14, 10, 255),  (204, 62, 24, 255),  (248, 148, 36, 255), (255, 236, 120, 255)),
    ("drowned_regent",       2, (10, 32, 48, 255),  (28, 124, 156, 255), (68, 212, 196, 255), (180, 255, 242, 255)),
    ("rotking",              3, (28, 34, 14, 255),  (108, 136, 34, 255), (176, 212, 52, 255), (232, 255, 136, 255)),
    ("fallen_constellation", 3, (14, 20, 48, 255),  (72, 114, 216, 255), (156, 204, 255, 255),(255, 244, 186, 255)),
    ("sanguine_sovereign",   3, (42, 8, 14, 255),   (162, 20, 38, 255),  (228, 56, 74, 255),  (255, 168, 176, 255)),
    ("outer_warden",         4, (24, 12, 38, 255),  (106, 46, 164, 255), (164, 96, 232, 255), (224, 188, 255, 255)),
    ("hollow_choir",         4, (8, 28, 36, 255),   (18, 108, 122, 255), (56, 216, 210, 255), (192, 255, 250, 255)),
    ("void_herald",          4, (16, 8, 28, 255),   (84, 32, 138, 255),  (196, 72, 242, 255), (248, 192, 255, 255)),
    ("mars_broodmother",     5, (48, 16, 12, 255),  (186, 68, 42, 255),  (236, 124, 72, 255), (255, 204, 152, 255)),
    ("venus_matriarch",      5, (46, 36, 10, 255),  (196, 164, 32, 255), (246, 218, 68, 255), (255, 252, 178, 255)),
    ("mercury_courier",      5, (30, 30, 36, 255),  (138, 146, 158, 255),(208, 216, 228, 255),(255, 222, 164, 255)),
    ("jupiter_storm",        5, (44, 22, 34, 255),  (196, 98, 122, 255), (248, 164, 120, 255),(255, 240, 216, 255)),
    ("convergence",          6, (18, 10, 30, 255),  (148, 72, 232, 255), (255, 196, 72, 255), (255, 255, 240, 255)),
]

# 10x10 inner glyphs for sigils ('.' transparent, 'P' primary, 'A' accent, 'G' glow)
SIGIL_GLYPHS = {
    "briar_king": [
        "..A....A..",
        ".APA..APA.",
        "..PPPPPP..",
        ".PAAGGGAP.",
        "..PAGGAP..",
        ".P.PPPP.P.",
        "...PGGP...",
        "..PP..PP..",
        ".P..AA..P.",
        "....PP....",
    ],
    "tempest_wyrm": [
        "...AAAA...",
        ".AAAGGGA..",
        "AA....GAA.",
        "A..PPP..A.",
        "A.PGGGP...",
        ".APG.GPA..",
        "..APPPA...",
        "....AAA...",
        ".AA...AA..",
        "..AAAAA...",
    ],
    "cinderlord": [
        "....GG....",
        "...AGGA...",
        "..AAPGAA..",
        ".PAAGGAAP.",
        ".P.GGGG.P.",
        "PPAGGGGAPP",
        ".PPAGGAPP.",
        "..PPGGPP..",
        "...PPPP...",
        "....PP....",
    ],
    "drowned_regent": [
        ".G..GG..G.",
        ".A..AA..A.",
        ".A..AA..A.",
        ".AAAGGAAA.",
        "..PPGGPP..",
        "....AA....",
        "...PGGP...",
        "....AA....",
        "...P..P...",
        "....PP....",
    ],
    "rotking": [
        "..AA..AA..",
        ".A..GG..A.",
        "..PPPPPP..",
        ".PPAGGGPP.",
        ".P.G..G.P.",
        ".PPAGGGPP.",
        "..PPPPPP..",
        ".A.P..P.A.",
        "..A.PP.A..",
        "....AA....",
    ],
    "fallen_constellation": [
        "....GG....",
        "....AA....",
        "..A.AA.A..",
        "...AGGA...",
        "GAAGGGGAAG",
        "...AGGA...",
        "..A.AA.A..",
        ".P..AA..P.",
        "....GG....",
        "..........",
    ],
    "sanguine_sovereign": [
        "....GG....",
        "...AGGA...",
        "..AAGGAA..",
        ".PAAGGAPP.",
        ".PPGGGGPP.",
        ".PPAGGAPP.",
        "..PPGGPP..",
        "...PPPP...",
        "....AA....",
        "....PP....",
    ],
    "outer_warden": [
        "..PPPPPP..",
        ".PAAAAAAAP",
        "PA..GG..AP",
        "P.AGGGGA.P",
        "P.AG..GA.P",
        "P.AGGGGA.P",
        "PA..GG..AP",
        ".PAAAAAAP.",
        "..PPPPPP..",
        "..........",
    ],
    "hollow_choir": [
        ".A......A.",
        ".AA.GG.AA.",
        "..AAGGAA..",
        ".P.AGGA.P.",
        ".PP.GG.PP.",
        "..P.AA.P..",
        "...PGGP...",
        "...P..P...",
        "..PP..PP..",
        "..........",
    ],
    "void_herald": [
        "....PP....",
        "...PGGP...",
        "..PA..AP..",
        ".PA.GG.AP.",
        "PA.GGGG.AP",
        "PA.GGGG.AP",
        ".PA.GG.AP.",
        "..PA..AP..",
        "...PGGP...",
        "....PP....",
    ],
    "mars_broodmother": [
        ".A......A.",
        ".PA....AP.",
        "..PA..AP..",
        ".PPPGGPPP.",
        "PP.AGGA.PP",
        ".P.GGGG.P.",
        "..PA..AP..",
        ".P.A..A.P.",
        "P........P",
        "..........",
    ],
    "venus_matriarch": [
        "...AAAA...",
        "..AG..GA..",
        ".AG.GG.GA.",
        "..AG..GA..",
        "...AAAA...",
        "....PP....",
        "..PPGGPP..",
        "....PP....",
        "...P..P...",
        "....PP....",
    ],
    "mercury_courier": [
        "G........G",
        "AG......GA",
        ".AAG..GAA.",
        "..AAGGAA..",
        "...PGGP...",
        "..PPGGPP..",
        ".P..AA..P.",
        "....AA....",
        "...P..P...",
        "..........",
    ],
    "jupiter_storm": [
        "..AAAAAA..",
        ".AA....AA.",
        "A..PPPP..A",
        "A.PPGGPP.A",
        "A.PG..GP.A",
        "A.PPGGPP.A",
        "A..PPPP..A",
        ".AA....AA.",
        "..AAAAAA..",
        "..........",
    ],
    "convergence": [
        "....GG....",
        "..A.GG.A..",
        ".APAGGGPA.",
        "AP.GGGG.PA",
        "GG.G..G.GG",
        "GG.G..G.GG",
        "AP.GGGG.PA",
        ".APAGGGPA.",
        "..A.GG.A..",
        "....GG....",
    ],
}

# 16x16 full silhouettes for remembrances ('.' transparent, 'D' dark outline, 'P' primary, 'A' accent, 'G' glow)
REMEMBRANCE_ART = {
    "briar_king": [
        "................",
        "..D....DD....D..",
        ".DAD..DAAD..DAD.",
        ".DPAD.DGGD.DAPD.",
        "..DPPPDGGDPPPD..",
        "..DPAAGGGGAAPD..",
        "..DPPAGGGGAPPD..",
        "...DPPPGGPPPD...",
        "...DPPAAGAPPD...",
        "....DPPPPPPD....",
        "...D.DPPPPD.D...",
        "..D...DGGD...D..",
        "......DAAD......",
        ".......DD.......",
        "................",
        "................",
    ],
    "tempest_wyrm": [
        "................",
        ".....DDDDDD.....",
        "...DDAAAAAADD...",
        "..DAAGGGGGGAAD..",
        ".DAGGD....DGGAD.",
        ".DAGD..DD..DGAD.",
        ".DAPD.DGGD.DPAD.",
        "..DPD.DGAD.DPD..",
        "...DD..DD.DPPD..",
        "....D....DPPD...",
        "...DAD..DPPD....",
        "..DGGDDDDPD.....",
        "...DDAAADD......",
        ".....DDDD.......",
        "................",
        "................",
    ],
    "cinderlord": [
        "................",
        ".......DD.......",
        "......DGGD......",
        ".....DAGGGD.....",
        "....DAAGGAAD....",
        "...DPAGGGGAPD...",
        "..DPPAGGGGAPPD..",
        "..DPPAGGGGAPPD..",
        "..DPPPAGGGPPPD..",
        "...DPPPGGPPPD...",
        "....DPPPPPPD....",
        ".....DPPPPD.....",
        "......DAAD......",
        ".......DD.......",
        "................",
        "................",
    ],
    "drowned_regent": [
        "................",
        "..DD...DD...DD..",
        ".DGGD.DGGD.DGGD.",
        ".DAAD.DAAD.DAAD.",
        ".DPAD.DAAD.DAPD.",
        "..DPPPAGAPPPD...",
        "...DDPPGGPPDD...",
        ".....DAAGAD.....",
        ".....DPGGPD.....",
        "......DAAD......",
        "......DPPD......",
        "......DPPD......",
        "......DAAD......",
        ".......DD.......",
        "................",
        "................",
    ],
    "rotking": [
        "................",
        "....DD....DD....",
        "...DGGD..DGGD...",
        "..DDDDDDDDDDDD..",
        ".DPAAAAAAAAAAPD.",
        ".DPPAAGGGGAAPPD.",
        "..DPPPAGGGPPPD..",
        "...DPPPGGPPPD...",
        "....DDPPPPDD....",
        "......DPPD......",
        "......DPPD......",
        ".....DAAGAD.....",
        "....DPPPPPPD....",
        "....DDDDDDDD....",
        "................",
        "................",
    ],
    "fallen_constellation": [
        "................",
        ".......DD.......",
        "......DGGD......",
        "...D..DAAD..D...",
        "..DGD.DGGD.DGD..",
        "...DDDAAGADDD...",
        ".DDDAAGGGGAAADD.",
        "DGGGGGGDDGGGGGGD",
        ".DDDAAGGGGAAADD.",
        "...DDDAAGADDD...",
        "..DPD.DGGD.DPD..",
        "...D..DAAD..D...",
        "......DGGD......",
        ".......DD.......",
        "................",
        "................",
    ],
    "sanguine_sovereign": [
        "................",
        ".......DD.......",
        "......DGGD......",
        ".....DAGGAD.....",
        "....DAAGGAAD....",
        "...DPAGGGGAPD...",
        "...DPPAGGGPPD...",
        "..DPPPAGGGPPPD..",
        "..DPPPAGGGPPPD..",
        "..DPPPAGGGPPPD..",
        "...DPPPGGPPPD...",
        "....DPPPPPPD....",
        ".....DDPPDD.....",
        ".......DD.......",
        "................",
        "................",
    ],
    "outer_warden": [
        "................",
        "......DDDD......",
        "....DDPPPPDD....",
        "...DPAAAAAAPD...",
        "..DPADGGGGDAPD..",
        "..DPAGDGGDGAPD..",
        "..DPADGGGGDAPD..",
        "...DPAAAAAAPD...",
        "....DDPPPPDD....",
        "...DPD.DD.DPD...",
        "..DPAD.DP.DAPD..",
        "..DAD..DP..DAD..",
        "..D...DGGD...D..",
        "......DAAD......",
        ".......DD.......",
        "................",
    ],
    "hollow_choir": [
        "................",
        "......DDDD......",
        ".....DGGGGD.....",
        "....DAAGGAA.....",
        "...DPPAAGPPD....",
        "...DPPAGGGPD....",
        "..DPPPAGGGPPD...",
        "..DPPAAGGGPPD...",
        "..DPPPAGGGPPD...",
        ".DPPPPAAGGPPPD..",
        ".DDDDDDDDDDDDD..",
        ".....DDGGDD.....",
        "....D..GG..D....",
        "...D...AA...D...",
        ".......DD.......",
        "................",
    ],
    "void_herald": [
        "................",
        "......DDDD......",
        ".....DPPPPD.....",
        "....DPAGGAPD....",
        "...DPAAGGPPPD...",
        "..DPPAGGGGAPPD..",
        "..DPAGGGGGGPAD..",
        "..DPAGGDDGGPAD..",
        "..DPAGGGGGGPAD..",
        "..DPPAGGGGAPPD..",
        "...DPPAAGAPPD...",
        "....DPAGGAPD....",
        ".....DPPPPD.....",
        "......DDDD......",
        "................",
        "................",
    ],
    "mars_broodmother": [
        "................",
        "..DD........DD..",
        ".DAAD......DAAD.",
        "..DPAD....DAPD..",
        "..DPPAD..DAPPD..",
        ".DPPPPADDPPPPD..",
        ".DPPAAGGGGAPPD..",
        "..DPPAGGGGPPD...",
        "...DPPPGGPPPD...",
        "..DPPD.DD.DPPD..",
        ".DPAD......DAPD.",
        ".DAD........DAD.",
        "..D..........D..",
        "................",
        "................",
        "................",
    ],
    "venus_matriarch": [
        "................",
        "......DDDD......",
        "....DDAAAADD....",
        "...DAAGGGGAAAD..",
        "..DAGGDDDDGGAD..",
        "..DAGDGGGGDGAD..",
        "..DAGGDDDDGGAD..",
        "...DAAGGGGAAAD..",
        "....DDAAAADD....",
        "......DPPD......",
        "....DDPGGPDD....",
        "....DPPPPPPD....",
        "......DPPD......",
        "......DDDD......",
        "................",
        "................",
    ],
    "mercury_courier": [
        "................",
        ".DD..........DD.",
        "DGGD........DGGD",
        "DAAGD......DGAAD",
        ".DPAGD....DGAPD.",
        "..DPAGD..DGAPD..",
        "...DPAGGGGAPD...",
        "....DPAGGGPD....",
        "....DPPAAPPD....",
        ".....DPGGPD.....",
        ".....DAAGAD.....",
        "......DPPD......",
        "......DAAD......",
        ".......DD.......",
        "................",
        "................",
    ],
    "jupiter_storm": [
        "................",
        "......DDDDDD....",
        "....DDAAAAAGD...",
        "...DAAPPPPGGD...",
        "..DAPPDDDDDD....",
        "..DAPD.DDDD.....",
        ".DAPPD.DGGD.DD..",
        ".DAPP.DGDDG.DGD.",
        ".DGD..DGDDG.PPAD",
        "..DD..DGGD.PPAD.",
        "......DDDD.DPAD.",
        ".....DDDDDDPPAD.",
        "...DGGPPPPAAAD..",
        "...DGAAAAADD....",
        "....DDDDDD......",
        "................",
    ],
    "convergence": [
        ".......DD.......",
        "......DGGD......",
        "..DD..DAAD..DD..",
        ".DGGDDAAGADDGGD.",
        "..DAAPAGGGPAAD..",
        "...DPAGGGGAPD...",
        "DD.DAGGDDGGAD.DD",
        "GGDAGGDGGDGGADGG",
        "DD.DAGGDDGGAD.DD",
        "...DPAGGGGAPD...",
        "..DAAPAGGGPAAD..",
        ".DGGDDAAGADDGGD.",
        "..DD..DAAD..DD..",
        "......DGGD......",
        ".......DD.......",
        "................",
    ],
}

def make_sigil(boss_id, tier, bg_dark, primary, accent, glow):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    d_out, m_met, h_met = TIER_FRAMES[tier]

    # Octagonal / diamond-cut ornate seal frame (16x16)
    for y in range(16):
        for x in range(16):
            dx = abs(x - 7.5)
            dy = abs(y - 7.5)
            dist = dx + dy
            cheb = max(dx, dy)
            if cheb > 7.5 or dist > 11.5:
                continue
            # Outer dark outline
            if cheb >= 6.5 or dist >= 10.5:
                px[x, y] = d_out
            # Metallic rim
            elif cheb >= 5.5 or dist >= 9.5:
                # Top-left highlight, bottom-right mid-metal
                px[x, y] = h_met if (x + y < 14) else m_met
            else:
                px[x, y] = bg_dark

    # Corner tier gems on the bezel corners so inner 10x10 glyph has clean breathing room
    for cx, cy in [(2, 2), (13, 2), (2, 13), (13, 13)]:
        px[cx, cy] = glow if tier >= 5 else accent

    # Draw 10x10 inner glyph at offset (3, 3)
    glyph = SIGIL_GLYPHS[boss_id]
    cmap = {'P': primary, 'A': accent, 'G': glow}
    for gy, row in enumerate(glyph):
        for gx, ch in enumerate(row):
            if ch in cmap:
                px[gx + 3, gy + 3] = cmap[ch]

    return img

def make_remembrance(boss_id, bg_dark, primary, accent, glow):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    art = REMEMBRANCE_ART[boss_id]
    cmap = {'D': bg_dark, 'P': primary, 'A': accent, 'G': glow}
    for y, row in enumerate(art):
        for x, ch in enumerate(row):
            if ch in cmap:
                px[x, y] = cmap[ch]
    return img

def make_synthesis_seal(is_cosmos):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    if not is_cosmos:
        # Seal of Realms (emerald/gold/cyan)
        d, p, a, g = (18, 34, 28, 255), (46, 152, 118, 255), (224, 188, 72, 255), (220, 255, 210, 255)
    else:
        # Seal of Cosmos (void/amethyst/solar gold)
        d, p, a, g = (26, 12, 42, 255), (122, 54, 198, 255), (242, 162, 62, 255), (255, 242, 196, 255)
    art = [
        ".....DDDDDD.....",
        "...DDAAAAAADD...",
        "..DAPPGGGGPPAD..",
        ".DAPGDD..DDGPAD.",
        ".DAGD.DGGD.DGAD.",
        "DAPGD.GDDG.DGPAD",
        "DAPG.GDGGDG.GPAD",
        "DAPG.GDDDDG.GPAD",
        "DAPG.GDGGDG.GPAD",
        "DAPGD.GDDG.DGPAD",
        ".DAGD.DGGD.DGAD.",
        ".DAPGDD..DDGPAD.",
        "..DAPPGGGGPPAD..",
        "...DDAAAAAADD...",
        ".....DDDDDD.....",
        "................",
    ]
    cmap = {'D': d, 'P': p, 'A': a, 'G': g}
    for y, row in enumerate(art):
        for x, ch in enumerate(row):
            if ch in cmap:
                px[x, y] = cmap[ch]
    return img

def main():
    saved = []
    for boss_id, tier, bg_dark, primary, accent, glow in BOSSES:
        sig = make_sigil(boss_id, tier, bg_dark, primary, accent, glow)
        sig_path = os.path.join(OUT_DIR, f"sigil_{boss_id}.png")
        sig.save(sig_path)

        rem = make_remembrance(boss_id, bg_dark, primary, accent, glow)
        rem_path = os.path.join(OUT_DIR, f"remembrance_{boss_id}.png")
        rem.save(rem_path)

        saved.append((boss_id, tier, sig, rem))

    seal_realms = make_synthesis_seal(False)
    seal_realms.save(os.path.join(OUT_DIR, "seal_of_realms.png"))
    seal_cosmos = make_synthesis_seal(True)
    seal_cosmos.save(os.path.join(OUT_DIR, "seal_of_cosmos.png"))

    # Build contact sheet: 4x scale (64x64 per icon) with crisp nearest-neighbor
    scale = 4
    icon_sz = 16 * scale
    cols = 5
    rows = 3
    cell_w = icon_sz * 2 + 28
    cell_h = icon_sz + 32
    sheet_w = cols * cell_w + 20
    sheet_h = rows * cell_h + cell_h + 24

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 24, 30, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (boss_id, tier, sig, rem) in enumerate(saved):
        r = idx // cols
        c = idx % cols
        x0 = 10 + c * cell_w
        y0 = 10 + r * cell_h
        draw.rectangle([x0, y0, x0 + cell_w - 8, y0 + cell_h - 8], fill=(36, 36, 46, 255), outline=(72, 72, 92, 255))
        sheet.paste(sig.resize((icon_sz, icon_sz), Image.NEAREST), (x0 + 6, y0 + 20), sig.resize((icon_sz, icon_sz), Image.NEAREST))
        sheet.paste(rem.resize((icon_sz, icon_sz), Image.NEAREST), (x0 + icon_sz + 14, y0 + 20), rem.resize((icon_sz, icon_sz), Image.NEAREST))
        draw.text((x0 + 6, y0 + 4), f"T{tier} {boss_id}", fill=(220, 224, 235, 255))

    # Bottom row: 2 synthesis seals
    y_bot = 10 + rows * cell_h
    for i, (label, img) in enumerate([("seal_of_realms", seal_realms), ("seal_of_cosmos", seal_cosmos)]):
        x0 = 10 + i * cell_w
        draw.rectangle([x0, y_bot, x0 + cell_w - 8, y_bot + cell_h - 8], fill=(36, 36, 46, 255), outline=(72, 72, 92, 255))
        sheet.paste(img.resize((icon_sz, icon_sz), Image.NEAREST), (x0 + 6, y_bot + 20), img.resize((icon_sz, icon_sz), Image.NEAREST))
        draw.text((x0 + 6, y_bot + 4), label, fill=(220, 224, 235, 255))

    sheet.save(SHEET_PATH)
    print(f"Generated {len(saved)*2 + 2} textures in {OUT_DIR}")
    print(f"Contact sheet saved to {SHEET_PATH}")

if __name__ == "__main__":
    main()
