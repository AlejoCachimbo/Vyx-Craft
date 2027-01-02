"""Pixel-art color palettes for Vyx-Craft boss bar frames.

Each palette defines:
  O: outline (deepest tinted dark)
  D: dark shadow
  M: midtone base
  L: bright highlight
  H: specular / edge glint
  A: primary accent (glow / gem / magic)
  B: secondary bright accent (core / spark)
  S: secondary shadow accent
"""

def hex_rgba(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def make_pal(O, D, M, L, H, A, B, S):
    return {
        "O": hex_rgba(O),
        "D": hex_rgba(D),
        "M": hex_rgba(M),
        "L": hex_rgba(L),
        "H": hex_rgba(H),
        "A": hex_rgba(A),
        "B": hex_rgba(B),
        "S": hex_rgba(S),
    }


THEME_PALETTES = {
    "bone": make_pal("#161218", "#5c534d", "#9e9386", "#d8cfc2", "#f5f0e4", "#98d8b0", "#d8ffe4", "#3d5e4d"),
    "thorn": make_pal("#101712", "#264028", "#426e3c", "#6ea052", "#a8cf74", "#c4384e", "#ff7a8a", "#6e1c2c"),
    "ice": make_pal("#0d1826", "#254a6e", "#4b86b4", "#8ecae6", "#e0f7ff", "#5ce1e6", "#d4ffff", "#1d5c78"),
    "magma": make_pal("#170d0f", "#3d2226", "#633638", "#8c514d", "#bf7a68", "#ff6a1a", "#ffe066", "#a8240c"),
    "sculk": make_pal("#071014", "#0e2a36", "#164654", "#287482", "#52b2bf", "#2ef2e0", "#b8fff8", "#0c5e63"),
    "void": make_pal("#100818", "#2d1645", "#542a7d", "#884fc2", "#c494f5", "#e848d8", "#ffb8ff", "#7a1b78"),
    "holy_gold": make_pal("#1f1508", "#734b14", "#b88224", "#e8bd48", "#fff0a6", "#66d9ff", "#e8fbff", "#2c749e"),
    "blood": make_pal("#17080c", "#4f101b", "#8a1c2e", "#c43548", "#f07582", "#ff2a44", "#ffadb8", "#660a18"),
    "storm": make_pal("#0f1420", "#29354d", "#4a5d80", "#7c94bd", "#c2d4f0", "#48c9ff", "#f2fbff", "#22659c"),
    "machine": make_pal("#1a120c", "#593c22", "#8f6538", "#c49558", "#edd098", "#ff9e2c", "#fff0a8", "#8c4a14"),
    "ocean": make_pal("#0a1924", "#1b4a5e", "#2d7a8c", "#54b0b8", "#a2e6e0", "#ff7582", "#ffd4b8", "#9e3848"),
    "sand": make_pal("#1f160c", "#6e4e2a", "#ad8347", "#dec078", "#fae7b4", "#38b6c4", "#b8f7ff", "#1e6370"),
    "pumpkin": make_pal("#1a100c", "#5e2a10", "#a64b17", "#e07b24", "#ffba52", "#74d62e", "#d4ff78", "#356e14"),
    "cosmic": make_pal("#0c0b1c", "#242254", "#43428c", "#7478c9", "#c7ccff", "#ffd452", "#fff7c2", "#9e6f1e"),
    "eldritch": make_pal("#110918", "#301842", "#572e73", "#854fa8", "#bd8ee0", "#78f06c", "#d8ffba", "#2e7330"),
}

# Unique palettes for the 15 Ascendant bosses: (phase1, phase2_ignited_damaged)
ASCENDANT_PALETTES = {
    "rotking": (
        make_pal("#12140d", "#3d4726", "#6b7a3d", "#a6b562", "#dde3a8", "#8ce838", "#e2ff99", "#366916"),
        make_pal("#160e0a", "#4d2f18", "#825c24", "#b89635", "#f5e378", "#b8ff29", "#ffffff", "#4c8a14"),
    ),
    "hollow_choir": (
        make_pal("#0e1218", "#36404f", "#647285", "#9daec2", "#dce7f5", "#6ef2ff", "#e8ffff", "#28768c"),
        make_pal("#0b1420", "#224661", "#3e7b9e", "#7ec4e6", "#d6f6ff", "#a6ffff", "#ffffff", "#1e5c82"),
    ),
    "void_herald": (
        make_pal("#0a0612", "#24143b", "#45236e", "#7342ad", "#b488eb", "#ff3be2", "#ffc2fb", "#8a167c"),
        make_pal("#140414", "#420e4a", "#781d82", "#bd42c9", "#ff9eff", "#ff52a8", "#ffffff", "#a31458"),
    ),
    "cinderlord": (
        make_pal("#170b0a", "#451e18", "#783526", "#b55638", "#e89264", "#ff6e1a", "#ffe66b", "#9e250b"),
        make_pal("#1c0806", "#661b0e", "#b53614", "#f06e1f", "#ffbf47", "#ffea52", "#ffffff", "#bd3208"),
    ),
    "mars_broodmother": (
        make_pal("#1a0909", "#591b18", "#963026", "#cf5844", "#f59c84", "#ff2643", "#ffc2b8", "#7d0e1d"),
        make_pal("#1f0608", "#75141a", "#bf2429", "#ff5447", "#ffba94", "#ff7838", "#ffffff", "#9c1414"),
    ),
    "venus_matriarch": (
        make_pal("#181608", "#544c16", "#8c8024", "#c9ba3e", "#f5eb84", "#c4ff2e", "#f2ffad", "#5e8010"),
        make_pal("#1c1406", "#6e5610", "#b5911b", "#f0cf35", "#fff799", "#e6ff42", "#ffffff", "#858f0e"),
    ),
    "mercury_courier": (
        make_pal("#121317", "#424652", "#757c8c", "#b0b8c9", "#e8eef7", "#ffae38", "#fff0ad", "#8f4e14"),
        make_pal("#1a110a", "#5c422c", "#9c7246", "#deab68", "#ffe4a8", "#ffd447", "#ffffff", "#a85612"),
    ),
    "jupiter_storm": (
        make_pal("#1a100c", "#5e3322", "#9e5938", "#d68c5e", "#f5c89e", "#48c9ff", "#e0f9ff", "#216794"),
        make_pal("#1c0d0a", "#782b18", "#c25027", "#f58842", "#ffcf87", "#7ae6ff", "#ffffff", "#2487c4"),
    ),
    "outer_warden": (
        make_pal("#080d14", "#183045", "#295473", "#4987ad", "#91c9e8", "#a854ff", "#ebd1ff", "#531f94"),
        make_pal("#0d081a", "#2b1b59", "#4f3296", "#865ce0", "#c8adff", "#52f7e8", "#ffffff", "#1d7a82"),
    ),
    "sanguine_sovereign": (
        make_pal("#14060a", "#4a0c1c", "#851530", "#c4294a", "#f2748b", "#ffd24d", "#fff6bd", "#8c5c12"),
        make_pal("#1c0408", "#6b0a18", "#b51226", "#f53144", "#ff949c", "#ff5266", "#ffffff", "#8f0a1a"),
    ),
    "fallen_constellation": (
        make_pal("#090b1a", "#1e2654", "#38488f", "#667ec7", "#b5c9fa", "#ffd44d", "#fff8c4", "#9c6d16"),
        make_pal("#0d0c24", "#2d2e75", "#565cb5", "#939cf0", "#dde3ff", "#ffe56b", "#ffffff", "#c28818"),
    ),
    "tempest_wyrm": (
        make_pal("#091716", "#1a4a46", "#2c7d74", "#54b8a9", "#a3ede0", "#42d4ff", "#e8fbff", "#1c6c94"),
        make_pal("#091b20", "#1c5e69", "#349aad", "#73d6e6", "#ccf9ff", "#fff066", "#ffffff", "#a38314"),
    ),
    "briar_king": (
        make_pal("#12140d", "#333d20", "#556932", "#839e4c", "#bed682", "#e03854", "#ff9ca8", "#781428"),
        make_pal("#1a0c0a", "#522414", "#8a421e", "#c96f2e", "#f7ae54", "#ff4747", "#ffffff", "#8f1414"),
    ),
    "drowned_regent": (
        make_pal("#07141a", "#143b4a", "#21647a", "#3f9ab0", "#89d9e8", "#45ffb8", "#ccffeb", "#147a5c"),
        make_pal("#06191f", "#124d5c", "#208499", "#4ec7d9", "#aef5ff", "#6effd6", "#ffffff", "#159978"),
    ),
    "convergence": (
        make_pal("#0e0a16", "#2e2245", "#57417d", "#8e71bd", "#d4c2f2", "#ffd447", "#fff8cc", "#9e6b14"),
        make_pal("#14081c", "#471c61", "#8538a8", "#cc6ee0", "#ffd1ff", "#52f7ff", "#ffffff", "#c93899"),
    ),
}

# Dedicated palettes for the 11 World Surge & Blood Moon event bars
SURGE_PALETTES = {
    "blood_moon":       make_pal("#18060a", "#540c18", "#96182c", "#d63648", "#ff8a94", "#ff2640", "#ffe0e4", "#6e0916"),
    "colony_festival":  make_pal("#1e1508", "#704c14", "#b88424", "#ebc24c", "#fff2ad", "#46d9ff", "#ecfcff", "#28769e"),
    "infernal_tide":    make_pal("#190b08", "#4d1e14", "#8a3620", "#c95b34", "#f59d6c", "#ff741a", "#ffeb70", "#9c240a"),
    "fae_hunt":         make_pal("#0e1710", "#24422a", "#3f7342", "#6ea858", "#b2db84", "#ffbd42", "#fff2b8", "#7a4c10"),
    "gale_front":       make_pal("#0d1520", "#2d435c", "#547699", "#8eb4d6", "#dcf0ff", "#52e0ff", "#f0fdff", "#226c91"),
    "rotfall":          make_pal("#10170c", "#324722", "#597d36", "#8eb554", "#cde38c", "#98ff38", "#ecffb8", "#3c7516"),
    "starfall":         make_pal("#0a0c1e", "#1e2759", "#394b99", "#6982d4", "#bfd0ff", "#ffd44d", "#fff8c7", "#996a14"),
    "twilight_eclipse": make_pal("#10081c", "#30164f", "#592b8c", "#8f52cc", "#cfa6ff", "#ff4794", "#ffd1e6", "#801549"),
    "echo_storm":       make_pal("#061116", "#0e2d3b", "#184f61", "#2c8294", "#66c7d4", "#2ef2e0", "#c7fffa", "#0c636b"),
    "void_rift":        make_pal("#0d0618", "#291247", "#4e2282", "#8344c4", "#c694fa", "#f048e8", "#ffc4fc", "#7a1478"),
    "solar_flare":      make_pal("#1c0e06", "#66340c", "#b05f18", "#eb9c34", "#ffe382", "#fff05c", "#ffffff", "#a84c0a"),
}
