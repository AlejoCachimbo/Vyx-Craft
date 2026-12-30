// Vyx-Craft Ascendant Boss Sigils, Remembrances & Convergence Seals
// Textures live in kubejs/assets/vyx/textures/item/<id>.png

StartupEvents.registry('item', event => {
  var ASC_ITEMS = [
    {
      id: 'briar_king',
      name: 'Oberyx, the Briar King',
      tierLabel: 'Tier 2 Ascendant (Solo or 2+ players)',
      rarity: 'uncommon',
      where: 'Right-click a block in the Twilight Forest (3x3x3 open space).',
      lore: 'A gnarled monarch whose roots drank the forest dry.',
    },
    {
      id: 'tempest_wyrm',
      name: 'Zephyrion, the Tempest Wyrm',
      tierLabel: 'Tier 2 Ascendant (Solo or 2+ players)',
      rarity: 'uncommon',
      where: 'Right-click a block in the Aether (open sky recommended).',
      lore: 'Born where the highest sky-currents tear clouds apart.',
    },
    {
      id: 'cinderlord',
      name: 'Cinderlord Azhgar',
      tierLabel: 'Tier 2 Ascendant (Solo or 2+ players)',
      rarity: 'uncommon',
      where: 'Right-click a block in the Nether (3x3x3 open space).',
      lore: 'An unquenched warlord forged in the heart of a basalt caldera.',
    },
    {
      id: 'drowned_regent',
      name: 'Thalassor, the Drowned Regent',
      tierLabel: 'Tier 2 Ascendant (Solo or 2+ players)',
      rarity: 'uncommon',
      where: 'Right-click in or beside water in an Overworld ocean, beach, or river.',
      lore: 'Crowned in sunken coral, he claims every vessel lost to the tide.',
    },
    {
      id: 'rotking',
      name: 'Morgrath, the Rotking',
      tierLabel: 'Tier 3 Ascendant (1-2 players)',
      rarity: 'rare',
      where: 'Right-click a block in the Undergarden (3x3x3 open space).',
      lore: 'A festering sovereign whose spores outlive stone and steel.',
    },
    {
      id: 'fallen_constellation',
      name: 'Astraea, the Fallen Constellation',
      tierLabel: 'Tier 3 Ascendant (1-2 players)',
      rarity: 'rare',
      where: 'Right-click a block in Eternal Starlight (3x3x3 open space).',
      lore: 'A severed star-chart that still remembers how to burn.',
    },
    {
      id: 'sanguine_sovereign',
      name: 'Haemarch, the Sanguine Sovereign',
      tierLabel: 'Tier 3 Ascendant (1-2 players)',
      rarity: 'rare',
      where: 'Right-click in the Demon Realm dungeon, or the Overworld at night.',
      lore: 'Every drop spilled in ancient rituals eventually answered his call.',
    },
    {
      id: 'outer_warden',
      name: "Yth'agul, Warden Between",
      tierLabel: 'Tier 4 Ascendant (1-3 players)',
      rarity: 'epic',
      where: 'Right-click a block in the Outer Lands (3x3x3 open space).',
      lore: 'It watches the seams between worlds and punishes those who pry.',
    },
    {
      id: 'hollow_choir',
      name: 'The Hollow Choir',
      tierLabel: 'Tier 4 Ascendant (1-3 players)',
      rarity: 'epic',
      where: 'Right-click a block in the Otherside (3x3x3 open space).',
      lore: 'A thousand sculked voices harmonizing in pitch-black silence.',
    },
    {
      id: 'void_herald',
      name: 'Vesper, Herald of the Void',
      tierLabel: 'Tier 4 Ascendant (1-3 players)',
      rarity: 'epic',
      where: 'Right-click a block in the End (3x3x3 open space).',
      lore: 'Where Vesper steps, distance folds and light refuses to return.',
    },
    {
      id: 'mars_broodmother',
      name: 'Ares Prime, the Red Brood',
      tierLabel: 'Tier 5 Ascendant (2-3 players)',
      rarity: 'epic',
      where: 'Right-click a block on Mars (3x3x3 open space).',
      lore: 'Apex matron of the rust canyons, hardened by dust and vacuum.',
    },
    {
      id: 'venus_matriarch',
      name: 'Ishtar, Matriarch of Sulphur',
      tierLabel: 'Tier 5 Ascendant (2-3 players)',
      rarity: 'epic',
      where: 'Right-click a block on Venus (3x3x3 open space).',
      lore: 'She bathes in acid rain and smelts intruders in golden fumes.',
    },
    {
      id: 'mercury_courier',
      name: 'Hermaion, the Ashen Courier',
      tierLabel: 'Tier 5 Ascendant (2-3 players)',
      rarity: 'epic',
      where: 'Right-click a block on Mercury (3x3x3 open space).',
      lore: 'Faster than the solar terminator, leaving only scorched ash behind.',
    },
    {
      id: 'jupiter_storm',
      name: 'Jove, the Unending Storm',
      tierLabel: 'Tier 5 Ascendant (2-3 players)',
      rarity: 'epic',
      where: 'Right-click a block of your Space Station at Jupiter.',
      lore: 'A centuries-old cyclone given hunger, lightning, and a throne.',
    },
    {
      id: 'convergence',
      name: 'VYX, the Convergence',
      tierLabel: 'Tier 5+ Finale (2-4 players recommended)',
      rarity: 'epic',
      where: 'Right-click a block in the End. The final Ascendant trial.',
      lore: 'All fourteen echoes braided into one impossible horizon.',
    },
  ]

  for (var i = 0; i < ASC_ITEMS.length; i++) {
    var entry = ASC_ITEMS[i]
    event.create('vyx:sigil_' + entry.id)
      .displayName('Ascendant Sigil: ' + entry.name)
      .rarity(entry.rarity)
      .maxStackSize(16)
      .glow(true)
      .tooltip('§6' + entry.tierLabel)
      .tooltip('§e' + entry.where)
      .tooltip('§7Consumed when the boss spawns. Returned if the party wipes.')
      .tooltip('§8§o' + entry.lore)

    event.create('vyx:remembrance_' + entry.id)
      .displayName('Remembrance of ' + entry.name)
      .rarity(entry.rarity)
      .maxStackSize(16)
      .glow(true)
      .tooltip(entry.id === 'convergence'
        ? '§bUsed in endgame cross-mod recipes. Look it up in EMI.'
        : '§bUsed in cross-mod material recipes & the Convergence seals.')
      .tooltip('§7Dropped to every participant who fights ' + entry.name + '.')
      .tooltip('§8§o' + entry.lore)
  }

  event.create('vyx:seal_of_realms')
    .displayName('Seal of the Seven Realms')
    .rarity('epic')
    .maxStackSize(16)
    .glow(true)
    .tooltip('§eCombine with the Seal of the Seven Cosmos to forge the Convergence Sigil.')
    .tooltip('§8§oSeven earthly and netherworld echoes bound in gilded resonance.')

  event.create('vyx:seal_of_cosmos')
    .displayName('Seal of the Seven Cosmos')
    .rarity('epic')
    .maxStackSize(16)
    .glow(true)
    .tooltip('§eCombine with the Seal of the Seven Realms to forge the Convergence Sigil.')
    .tooltip('§8§oSeven abyssal and orbital echoes bound in starlit gravity.')
})
