// Vyx-Craft path emblems and keystones. Slugs match scripts/paths/registry.py.
// Emblems: quest icons and the reward for finishing a path. Keystones: made by joining mods.

StartupEvents.registry('item', event => {
  const emblems = {
    engineer: 'The Engineer',
    contraption: 'Contraption Engineer',
    railbaron: 'Rail Baron',
    industrialist: 'Heavy Industrialist',
    atomic: 'Atomic Scientist',
    network: 'Network Architect',
    pressure: 'Pressure Technician',
    archmage: 'The Archmage',
    battlemage: 'Battlemage',
    sourceweaver: 'Source Weaver',
    thaumic: 'Thaumic Scholar',
    stargazer: 'Stargazer',
    witch: 'Hedge Witch',
    enchanter: 'Grand Enchanter',
    occultist: 'The Occultist',
    vampire: 'Vampire Lord',
    werewolf: 'Alpha Werewolf',
    necromancer: 'Necromancer',
    bloodmage: 'Blood Mage',
    reaper: 'Soul Reaper',
    demonologist: 'Demonologist',
    warrior: 'The Warrior',
    bladeforged: 'Blade-Forged Knight',
    ranger: 'Ranger',
    artillerist: 'Artillerist',
    dragonlord: 'Dragonlord',
    relichunter: 'Relic Hunter',
    slayer: 'Boss Slayer',
    voyager: 'The Voyager',
    starpath: 'Star Path Astronaut',
    skycaptain: 'Sky Captain',
    realmwalker: 'Realm Walker',
    divine: 'Divine Champion',
    governor: 'Colony Governor',
    chef: 'Grand Chef',
  }
  const mains = ['engineer', 'archmage', 'occultist', 'warrior', 'voyager']
  Object.keys(emblems).forEach(slug => {
    const main = mains.includes(slug)
    event.create('vyx:emblem_' + slug)
      .displayName('Emblem of ' + emblems[slug])
      .rarity(main ? 'epic' : 'rare')
      .maxStackSize(1)
      .fireResistant(true)
      .tooltip(main ? '§6Proof of a mastered main path' : '§7Proof of a finished specialised path')
  })

  const keystones = {
    keystone_starbound: ["Starbound Alloy", "Astral Sorcery + Stellaris + Ad Astra"],
    keystone_celestial: ["Celestial Circuit", "Astral Sorcery + Applied Energistics 2"],
    keystone_sanguine: ["Sanguine Silver", "Vampirism + Werewolves + NeoVitae"],
    keystone_necrotic: ["Necrotic Core", "Goety + Corail Tombstone + Malum"],
    keystone_coven: ["Coven's Concord", "Hexerei + Hexalia + Farmer's Delight"],
    keystone_thaumic: ["Thaumic Pact", "Thaumaturge + Occultism"],
    keystone_skyforged: ["Skyforged Engine", "Create Aeronautics + Immersive Engineering"],
    keystone_pressure: ["Pressure Lattice", "PneumaticCraft + Mekanism + Ender IO"],
    keystone_ballistic: ["Ballistic Core", "Create Big Cannons + Immersive Engineering"],
    keystone_divine: ["Divine Relic", "DivineRPG + Draconic Evolution"],
    keystone_spellsteel: ["Spellsteel", "Iron's Spells + Ars Nouveau + Silent Gear"],
    keystone_beast: ["Beastheart", "Werewolves + Ice and Fire"],
  }
  Object.keys(keystones).forEach(id => {
    event.create('vyx:' + id)
      .displayName(keystones[id][0])
      .rarity('rare')
      .fireResistant(true)
      .tooltip('§7Keystone: ' + keystones[id][1])
  })
})

// Emblems are kept when crafting. Automatic crafters only look at the item's own remainder.
ItemEvents.modification(event => {
  event.modify(/^vyx:emblem_/, item => {
    item.setCraftingRemainder(item.item())
  })
})
