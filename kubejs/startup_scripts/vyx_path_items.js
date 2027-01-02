// Vyx-Craft path emblems, Paragon emblems, and keystones.
// Slugs match scripts/paths/registry.py.
// Emblems: quest icons and attunable Slot 1 / Slot 2 buffs.
// Paragon Emblems: ascended Slot 1 buffs unlocked after any 2 of the 6 Pure Path Masters of a Main Path.
// Keystones: made by joining mods.

StartupEvents.registry('item', event => {
  const mainEmblems = {
    engineer: 'The Engineer',
    archmage: 'The Archmage',
    occultist: 'The Occultist',
    warrior: 'The Warrior',
    primordial: 'The Primordial',
  }

  const specEmblems = {
    // Engineer
    contraption: 'Contraption Engineer',
    railbaron: 'Rail Baron',
    skycaptain: 'Sky & Sea Architect',
    industrialist: 'Heavy Industrialist',
    atomic: 'Atomic & Orbital Scientist',
    network: 'Cybernetic Architect',
    // Archmage
    battlemage: 'Battlemage',
    sourceweaver: 'Source Weaver',
    thaumic: 'Thaumic Scholar',
    stargazer: 'Stargazer',
    enchanter: 'Grand Enchanter',
    riftarcanist: 'Rift Arcanist',
    // Occultist
    vampire: 'Vampire Lord',
    necromancer: 'Necromancer',
    bloodmage: 'Blood Mage',
    reaper: 'Soul Reaper',
    demonologist: 'Demonologist',
    witch: 'Dark Covenist',
    // Warrior
    bladeforged: 'Blade-Forged Knight',
    ranger: 'Ranger',
    artillerist: 'Artillerist',
    relichunter: 'Relic Hunter',
    slayer: 'Boss Slayer',
    divine: 'Divine Champion',
    // Primordial
    werewolf: 'Alpha Werewolf',
    dragonlord: 'Dragonlord',
    mariner: 'Abyssal Mariner',
    beasttamer: 'Beast Tamer',
    realmwalker: 'Realm Stalker',
    druid: 'Verdant Druid',
  }

  const legacyEmblems = {
    voyager: 'The Voyager',
    pressure: 'Pressure Technician',
    starpath: 'Star Path Astronaut',
    governor: 'Colony Governor',
    chef: 'Grand Chef',
  }

  const mainBuffs = global.VYX_MAIN_BUFFS || {}
  const specBuffs = global.VYX_SPEC_BUFFS || {}

  // 5 Active Main Path Emblems (Slot 1)
  Object.keys(mainEmblems).forEach(slug => {
    const buff = mainBuffs[slug]
    const b = event.create('vyx:emblem_' + slug)
      .displayName('Emblem of ' + mainEmblems[slug])
      .rarity('epic')
      .maxStackSize(1)
      .fireResistant(true)
      .tooltip('§6[Slot 1 · Main Path Buff]')
    if (buff) {
      b.tooltip('§bAlways-On: ' + buff.bonusText)
      b.tooltip('§6Trait: ' + buff.traitText)
    }
    b.tooltip('§7Unlocked by mastering any 2 of 6 Pure Path Masters')
    b.tooltip('§8Right-click to attune • Shift+Right-click to clear')
  })

  // 5 Paragon Ascension Emblems (Slot 1)
  Object.keys(mainEmblems).forEach(slug => {
    const pKey = 'paragon_' + slug
    const buff = mainBuffs[pKey]
    const b = event.create('vyx:' + pKey)
      .displayName('Paragon Emblem of ' + mainEmblems[slug])
      .rarity('epic')
      .glow(true)
      .maxStackSize(1)
      .fireResistant(true)
      .tooltip('§d[Slot 1 · Paragon Ascension Buff]')
    if (buff) {
      b.tooltip('§bAlways-On: ' + buff.bonusText)
      b.tooltip('§6Trait: ' + buff.traitText)
    }
    b.tooltip('§7Unlocked by mastering any 2 of 6 Pure Path Masters')
    b.tooltip('§8Right-click to attune • Shift+Right-click to clear')
  })

  // 30 Active Specialization Emblems (Slot 2)
  Object.keys(specEmblems).forEach(slug => {
    const buff = specBuffs[slug]
    const b = event.create('vyx:emblem_' + slug)
      .displayName('Emblem of ' + specEmblems[slug])
      .rarity('rare')
      .maxStackSize(1)
      .fireResistant(true)
      .tooltip('§e[Slot 2 · Specialization Buff]')
    if (buff) {
      b.tooltip('§bAlways-On: ' + buff.bonusText)
      b.tooltip('§6Trait: ' + buff.traitText)
      const mainTitle = mainEmblems[buff.mainPath] || buff.mainPath
      b.tooltip('§7Path Harmony: ' + mainTitle)
    }
    b.tooltip('§8Right-click to attune • Shift+Right-click to clear')
  })

  // 5 Retired Legacy Emblems (load-safe, not attunable)
  Object.keys(legacyEmblems).forEach(slug => {
    event.create('vyx:emblem_' + slug)
      .displayName('Emblem of ' + legacyEmblems[slug] + ' (Legacy)')
      .rarity('uncommon')
      .maxStackSize(1)
      .fireResistant(true)
      .tooltip('§8[Legacy · Retired Emblem]')
      .tooltip('§7Kept for compatibility with older saves.')
  })

  const keystones = {
    keystone_starbound: ['Starbound Alloy', 'Astral Sorcery + Stellaris + Ad Astra'],
    keystone_celestial: ['Celestial Circuit', 'Astral Sorcery + Applied Energistics 2'],
    keystone_sanguine: ['Sanguine Silver', 'Vampirism + Werewolves + NeoVitae'],
    keystone_necrotic: ['Necrotic Core', 'Goety + Corail Tombstone + Malum'],
    keystone_coven: ["Coven's Concord", "Hexerei + Hexalia + Farmer's Delight"],
    keystone_thaumic: ['Thaumic Pact', 'Thaumaturge + Occultism'],
    keystone_skyforged: ['Skyforged Engine', 'Create Aeronautics + Immersive Engineering'],
    keystone_pressure: ['Pressure Lattice', 'PneumaticCraft + Mekanism + Ender IO'],
    keystone_ballistic: ['Ballistic Core', 'Create Big Cannons + Immersive Engineering'],
    keystone_divine: ['Divine Relic', 'DivineRPG + Draconic Evolution'],
    keystone_spellsteel: ['Spellsteel', "Iron's Spells + Ars Nouveau + Silent Gear"],
    keystone_beast: ['Beastheart', 'Werewolves + Ice and Fire'],
  }
  Object.keys(keystones).forEach(id => {
    event.create('vyx:' + id)
      .displayName(keystones[id][0])
      .rarity('rare')
      .fireResistant(true)
      .tooltip('§7Keystone: ' + keystones[id][1])
  })
})

// Emblems, Paragon Emblems and Crests are kept when crafting.
// Automatic crafters only look at the item's own remainder.
ItemEvents.modification(event => {
  event.modify(/^vyx:emblem_/, item => {
    item.setCraftingRemainder(item.item())
  })
  event.modify(/^vyx:paragon_/, item => {
    item.setCraftingRemainder(item.item())
  })
  event.modify(/^vyx:crest_/, item => {
    item.setCraftingRemainder(item.item())
  })
})
