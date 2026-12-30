// Vyx-Craft Advanced Specialization Crests (NeoForge 1.21.1 · KubeJS 7)
// Registers the 24 Advanced Specialization Crests from scripts/paths/registry.py (HYBRIDS).
// Textures live at kubejs/assets/vyx/textures/item/crest_<slug>.png (default KubeJS model path).

global.VYX_CREST_MOD_IDS = {
  'irons_spellbooks:spell_power': 'vyx:crest_spell_power',
  'irons_spellbooks:max_mana': 'vyx:crest_max_mana',
  'ars_nouveau:ars_nouveau.perk.max_mana': 'vyx:crest_ars_max_mana',
  'apothic_attributes:projectile_damage': 'vyx:crest_projectile_damage',
  'apothic_attributes:crit_chance': 'vyx:crest_crit_chance',
  'minecraft:generic.armor': 'vyx:crest_armor',
  'minecraft:generic.armor_toughness': 'vyx:crest_armor_toughness',
  'minecraft:generic.max_health': 'vyx:crest_max_health',
  'minecraft:generic.movement_speed': 'vyx:crest_movement_speed',
  'minecraft:generic.attack_damage': 'vyx:crest_attack_damage',
  'minecraft:generic.luck': 'vyx:crest_luck',
  'minecraft:player.block_interaction_range': 'vyx:crest_block_reach',
  'minecraft:generic.safe_fall_distance': 'vyx:crest_safe_fall',
  'minecraft:generic.burning_time': 'vyx:crest_burning_time',
  'minecraft:generic.knockback_resistance': 'vyx:crest_knockback_resistance',
}

global.VYX_CRESTS = {
  technomancer: {
    slug: 'technomancer',
    school: 'tech',
    title: 'Technomancer',
    parents: ['network', 'sourceweaver'],
    playStyle: 'Run Source and spells through a digital network',
    bonusText: '+10% spell power, +50 max mana',
    traitText: 'Killing with a spell gives Haste II for 10 seconds.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.10, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 50, op: 'ADD_VALUE' },
    ],
  },
  spellwright: {
    slug: 'spellwright',
    school: 'arcane',
    title: 'Spellwright',
    parents: ['contraption', 'enchanter'],
    playStyle: 'Automate enchanting, affixes and gems on kinetic lines',
    bonusText: '+1 luck, +0.5 block reach',
    traitText: 'Each block you mine has a 5% chance to give 5 experience.',
    modifiers: [
      { attr: 'minecraft:generic.luck', amount: 1, op: 'ADD_VALUE' },
      { attr: 'minecraft:player.block_interaction_range', amount: 0.5, op: 'ADD_VALUE' },
    ],
  },
  soulmachinist: {
    slug: 'soulmachinist',
    school: 'soul',
    title: 'Soul Machinist',
    parents: ['atomic', 'demonologist'],
    playStyle: 'Bound spirits working beside reactors',
    bonusText: '+4 armor, +2 armor toughness',
    traitText: 'Falling below 40% health gives Absorption II for 10 seconds, once every 90 seconds.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  bloodengineer: {
    slug: 'bloodengineer',
    school: 'blood',
    title: 'Blood Engineer',
    parents: ['industrialist', 'bloodmage'],
    playStyle: 'Industrial blood: pumps, tanks and altars',
    bonusText: '+4 max health, +5% attack damage',
    traitText: 'Melee hits have a 10% chance to heal 2 health.',
    modifiers: [
      { attr: 'minecraft:generic.max_health', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.attack_damage', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  siegemaster: {
    slug: 'siegemaster',
    school: 'steel',
    title: 'Siege Master',
    parents: ['contraption', 'artillerist'],
    playStyle: 'Moving forts with real guns',
    bonusText: '+10% projectile damage, +20% knockback resistance',
    traitText: 'Projectiles that hit from more than 20 blocks away deal 15% more damage.',
    modifiers: [
      { attr: 'apothic_attributes:projectile_damage', amount: 0.10, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.knockback_resistance', amount: 0.20, op: 'ADD_VALUE' },
    ],
  },
  powertrooper: {
    slug: 'powertrooper',
    school: 'steel',
    title: 'Power Trooper',
    parents: ['pressure', 'bladeforged'],
    playStyle: 'Pressurized armor and a forged blade',
    bonusText: '+3 armor, +5% movement speed',
    traitText: 'Melee hits while sprinting apply Weakness for 4 seconds.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 3, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  dragonsmith: {
    slug: 'dragonsmith',
    school: 'fire',
    title: 'Dragonsmith',
    parents: ['industrialist', 'dragonlord'],
    playStyle: 'Dragon bone and dragonsteel in heavy furnaces',
    bonusText: '+3 armor toughness, burn time halved',
    traitText: 'Melee hits on burning targets deal 10% more damage.',
    modifiers: [
      { attr: 'minecraft:generic.armor_toughness', amount: 3, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.burning_time', amount: -0.5, op: 'ADD_MULTIPLIED_TOTAL' },
    ],
  },
  rocketeer: {
    slug: 'rocketeer',
    school: 'tech',
    title: 'Rocketeer',
    parents: ['atomic', 'starpath'],
    playStyle: 'Nuclear industry on other planets',
    bonusText: '+6 safe fall distance, +3 armor',
    traitText: 'Resistance I while you are on another planet or in orbit.',
    modifiers: [
      { attr: 'minecraft:generic.safe_fall_distance', amount: 6, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor', amount: 3, op: 'ADD_VALUE' },
    ],
  },
  railmagnate: {
    slug: 'railmagnate',
    school: 'tech',
    title: 'Rail Magnate',
    parents: ['railbaron', 'governor'],
    playStyle: 'Colonies joined by trains',
    bonusText: '+1 luck, +2 max health',
    traitText: 'Speed I and Haste I in a colony, on a train, or within 32 blocks of a teammate.',
    modifiers: [
      { attr: 'minecraft:generic.luck', amount: 1, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.max_health', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  moonseer: {
    slug: 'moonseer',
    school: 'holy',
    title: 'Moonseer',
    parents: ['stargazer', 'werewolf'],
    playStyle: 'Starlight by night, claws by moonlight',
    bonusText: '+5% attack damage, +5% spell power',
    traitText: 'Strength I and Night Vision at night under the open sky.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  warlock: {
    slug: 'warlock',
    school: 'soul',
    title: 'Warlock',
    parents: ['battlemage', 'demonologist'],
    playStyle: 'Pacts, familiars and destructive spells',
    bonusText: '+12% spell power, -2 max health',
    traitText: 'Killing with a spell restores 30 mana and gives 10 Goety soul energy.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.12, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.max_health', amount: -2, op: 'ADD_VALUE' },
    ],
  },
  plaguewitch: {
    slug: 'plaguewitch',
    school: 'nature',
    title: 'Plague Witch',
    parents: ['witch', 'necromancer'],
    playStyle: 'Brews and curses carried by the dead',
    bonusText: '+5% spell power, +2 max health',
    traitText: 'Your hits have a 15% chance to apply Wither for 4 seconds.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.max_health', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  thaumicwarrior: {
    slug: 'thaumicwarrior',
    school: 'arcane',
    title: 'Thaumic Warrior',
    parents: ['thaumic', 'bladeforged'],
    playStyle: 'Void metal, runes and aspect-charged steel',
    bonusText: '+8% attack damage, +40 max mana',
    traitText: 'Melee hits restore 4 mana. Above 80% mana they also deal 10% more damage.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 40, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 40, op: 'ADD_VALUE' },
    ],
  },
  arcanearcher: {
    slug: 'arcanearcher',
    school: 'arcane',
    title: 'Arcane Archer',
    parents: ['sourceweaver', 'ranger'],
    playStyle: 'Enchanted arrows and glyph-tipped bows',
    bonusText: '+10% projectile damage, +40 max mana',
    traitText: 'Projectile hits mark a target for 6 seconds. Your next spell on it deals 20% more damage.',
    modifiers: [
      { attr: 'apothic_attributes:projectile_damage', amount: 0.10, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:max_mana', amount: 40, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 40, op: 'ADD_VALUE' },
    ],
  },
  astralnavigator: {
    slug: 'astralnavigator',
    school: 'frost',
    title: 'Astral Navigator',
    parents: ['stargazer', 'skycaptain'],
    playStyle: 'Fly by the constellations',
    bonusText: '+6 safe fall distance, +5% movement speed',
    traitText: 'Regeneration I while gliding, flying or above height 200.',
    modifiers: [
      { attr: 'minecraft:generic.safe_fall_distance', amount: 6, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  hearthwitch: {
    slug: 'hearthwitch',
    school: 'nature',
    title: 'Hearth Witch',
    parents: ['witch', 'chef'],
    playStyle: 'A kitchen that heals and protects',
    bonusText: '+2 max health, +1 luck',
    traitText: 'Eating heals you and teammates within 16 blocks for 2 health and removes one harmful effect, once every 30 seconds.',
    modifiers: [
      { attr: 'minecraft:generic.max_health', amount: 2, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.luck', amount: 1, op: 'ADD_VALUE' },
    ],
  },
  bloodknight: {
    slug: 'bloodknight',
    school: 'blood',
    title: 'Blood Knight',
    parents: ['vampire', 'bladeforged'],
    playStyle: 'A vampire in plate armor',
    bonusText: '+6% attack damage, +2 armor',
    traitText: 'Kills heal 10% of your max health, once every 10 seconds.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  beastrider: {
    slug: 'beastrider',
    school: 'nature',
    title: 'Beast Rider',
    parents: ['werewolf', 'dragonlord'],
    playStyle: 'Fight from the back of something larger',
    bonusText: '+5% attack damage, +2 max health',
    traitText: 'You and your mount have Resistance I while you ride a living creature.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.max_health', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  gravehunter: {
    slug: 'gravehunter',
    school: 'holy',
    title: 'Grave Hunter',
    parents: ['reaper', 'slayer'],
    playStyle: 'Collect the souls of bosses',
    bonusText: '+5% critical hit chance, +5% attack damage',
    traitText: 'You deal 10% more damage to bosses below 30% health.',
    modifiers: [
      { attr: 'apothic_attributes:crit_chance', amount: 0.05, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.attack_damage', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  lichregent: {
    slug: 'lichregent',
    school: 'soul',
    title: 'Lich Regent',
    parents: ['necromancer', 'governor'],
    playStyle: 'A living town with an undead garrison',
    bonusText: '+3 armor, +30 max mana',
    traitText: 'Your summons and pets within 16 blocks have Strength I.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 3, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:max_mana', amount: 30, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 30, op: 'ADD_VALUE' },
    ],
  },
  voidpilgrim: {
    slug: 'voidpilgrim',
    school: 'soul',
    title: 'Void Pilgrim',
    parents: ['demonologist', 'realmwalker'],
    playStyle: 'Third Eye open in every realm',
    bonusText: '+5% movement speed, +5% spell power',
    traitText: 'You take 8% less damage outside the Overworld.',
    modifiers: [
      { attr: 'minecraft:generic.movement_speed', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  skyraider: {
    slug: 'skyraider',
    school: 'lightning',
    title: 'Sky Raider',
    parents: ['artillerist', 'skycaptain'],
    playStyle: 'Air support with cannons and bombs',
    bonusText: '+8% projectile damage, +4 safe fall distance',
    traitText: 'Projectiles you fire while off the ground deal 12% more damage.',
    modifiers: [
      { attr: 'apothic_attributes:projectile_damage', amount: 0.08, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.safe_fall_distance', amount: 4, op: 'ADD_VALUE' },
    ],
  },
  godslayer: {
    slug: 'godslayer',
    school: 'holy',
    title: 'Godslayer',
    parents: ['slayer', 'divine'],
    playStyle: 'The hardest bosses of every realm',
    bonusText: '+5% attack damage, +2 armor toughness',
    traitText: 'You deal 8% more damage to bosses.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  treasurehunter: {
    slug: 'treasurehunter',
    school: 'steel',
    title: 'Treasure Hunter',
    parents: ['relichunter', 'realmwalker'],
    playStyle: 'Loot every realm and wear the best of it',
    bonusText: '+2 luck, +5% movement speed',
    traitText: 'Kills have a 4% chance to drop a Relic Experience Bottle.',
    modifiers: [
      { attr: 'minecraft:generic.luck', amount: 2, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
}

global.VYX_CREST_HOOKS = {
  onDimChange: null,
  tickPlayer: null,
  handleUse: null,
  syncModifiers: null,
}

StartupEvents.registry('item', event => {
  // Specialization titles from scripts/paths/registry.py, keyed by parent slug.
  var titles = {
    contraption: 'Contraption Engineer',
    railbaron: 'Rail Baron',
    industrialist: 'Heavy Industrialist',
    atomic: 'Atomic Scientist',
    network: 'Network Architect',
    pressure: 'Pressure Technician',
    battlemage: 'Battlemage',
    sourceweaver: 'Source Weaver',
    thaumic: 'Thaumic Scholar',
    stargazer: 'Stargazer',
    witch: 'Hedge Witch',
    enchanter: 'Grand Enchanter',
    vampire: 'Vampire Lord',
    werewolf: 'Alpha Werewolf',
    necromancer: 'Necromancer',
    bloodmage: 'Blood Mage',
    reaper: 'Soul Reaper',
    demonologist: 'Demonologist',
    bladeforged: 'Blade-Forged Knight',
    ranger: 'Ranger',
    artillerist: 'Artillerist',
    dragonlord: 'Dragonlord',
    relichunter: 'Relic Hunter',
    slayer: 'Boss Slayer',
    starpath: 'Star Path Astronaut',
    skycaptain: 'Sky Captain',
    realmwalker: 'Realm Walker',
    divine: 'Divine Champion',
    governor: 'Colony Governor',
    chef: 'Grand Chef',
  }
  var slugs = Object.keys(global.VYX_CRESTS)
  for (var i = 0; i < slugs.length; i++) {
    var slug = slugs[i]
    var c = global.VYX_CRESTS[slug]
    event.create('vyx:crest_' + slug)
      .displayName('Crest of the ' + c.title)
      .rarity('epic')
      .maxStackSize(1)
      .fireResistant(true)
      .tooltip('§7' + c.playStyle)
      .tooltip('§b' + c.bonusText)
      .tooltip('§6' + c.traitText)
      .tooltip('§d+15% Resonance damage with ' + c.school.charAt(0).toUpperCase() + c.school.slice(1))
      .tooltip('§7Advanced Specialization: ' + titles[c.parents[0]] + ' + ' + titles[c.parents[1]])
      .tooltip('§8Right-click to attune. One Crest at a time.')
  }
})

try {
  var VyxCrestDimChangeEvent = Java.loadClass('net.neoforged.neoforge.event.entity.player.PlayerEvent$PlayerChangedDimensionEvent')
  NativeEvents.onEvent(VyxCrestDimChangeEvent, event => {
    if (global.VYX_CREST_HOOKS && global.VYX_CREST_HOOKS.onDimChange) {
      global.VYX_CREST_HOOKS.onDimChange(event)
    }
  })
} catch (e) {
  console.error('[Vyx Crests] PlayerChangedDimensionEvent hook unavailable: ' + e)
}
