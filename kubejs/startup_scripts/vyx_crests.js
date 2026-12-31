// Vyx-Craft 2-Slot Active Buff System, 30 Specialization Buffs & 50 Triple Apex Crests
// (NeoForge 1.21.1 · KubeJS 7)
// Exact source of truth: scripts/paths/registry.py
// Slot 1 uses vyx:main_buff_* modifier IDs.
// Slot 2 uses vyx:crest_* modifier IDs.
// The two namespaces are completely separate so Slot 1 and Slot 2 never overwrite each other.

global.VYX_MAIN_MOD_IDS = {
  'irons_spellbooks:spell_power': 'vyx:main_buff_spell_power',
  'irons_spellbooks:max_mana': 'vyx:main_buff_max_mana',
  'ars_nouveau:ars_nouveau.perk.max_mana': 'vyx:main_buff_ars_max_mana',
  'apothic_attributes:projectile_damage': 'vyx:main_buff_projectile_damage',
  'apothic_attributes:crit_chance': 'vyx:main_buff_crit_chance',
  'minecraft:generic.armor': 'vyx:main_buff_armor',
  'minecraft:generic.armor_toughness': 'vyx:main_buff_armor_toughness',
  'minecraft:generic.max_health': 'vyx:main_buff_max_health',
  'minecraft:generic.movement_speed': 'vyx:main_buff_movement_speed',
  'minecraft:generic.attack_damage': 'vyx:main_buff_attack_damage',
  'minecraft:generic.luck': 'vyx:main_buff_luck',
  'minecraft:player.block_interaction_range': 'vyx:main_buff_block_reach',
  'minecraft:player.block_break_speed': 'vyx:main_buff_block_break_speed',
  'minecraft:generic.safe_fall_distance': 'vyx:main_buff_safe_fall',
  'minecraft:generic.burning_time': 'vyx:main_buff_burning_time',
  'minecraft:generic.knockback_resistance': 'vyx:main_buff_knockback_resistance',
}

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
  'minecraft:player.block_break_speed': 'vyx:crest_block_break_speed',
  'minecraft:generic.safe_fall_distance': 'vyx:crest_safe_fall',
  'minecraft:generic.burning_time': 'vyx:crest_burning_time',
  'minecraft:generic.knockback_resistance': 'vyx:crest_knockback_resistance',
}

global.VYX_MAIN_TITLES = {
  engineer: 'The Engineer',
  archmage: 'The Archmage',
  occultist: 'The Occultist',
  warrior: 'The Warrior',
  primordial: 'The Primordial',
}

// =========================================================================
// SLOT 1: 5 STANDARD MAIN PATH BUFFS + 5 PARAGON ASCENSION BUFFS
// =========================================================================
global.VYX_MAIN_BUFFS = {
  engineer: {
    key: 'engineer',
    mainPath: 'engineer',
    isParagon: false,
    title: 'The Engineer',
    school: 'tech',
    purePair: ['grandartificer', 'singularityarch'],
    bonusText: '+0.75 block reach, +15% mining speed',
    traitText: 'Haste I and slower hunger drain while holding a tool.',
    modifiers: [
      { attr: 'minecraft:player.block_interaction_range', amount: 0.75, op: 'ADD_VALUE' },
      { attr: 'minecraft:player.block_break_speed', amount: 0.15, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  paragon_engineer: {
    key: 'paragon_engineer',
    mainPath: 'engineer',
    isParagon: true,
    title: 'Paragon Engineer',
    school: 'tech',
    purePair: ['grandartificer', 'singularityarch'],
    bonusText: '+1.5 block reach, +25% mining speed, +3 armor',
    traitText: 'Haste II and slower hunger drain while holding a tool, and +10% projectile damage.',
    modifiers: [
      { attr: 'minecraft:player.block_interaction_range', amount: 1.5, op: 'ADD_VALUE' },
      { attr: 'minecraft:player.block_break_speed', amount: 0.25, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor', amount: 3, op: 'ADD_VALUE' },
    ],
  },
  archmage: {
    key: 'archmage',
    mainPath: 'archmage',
    isParagon: false,
    title: 'The Archmage',
    school: 'arcane',
    purePair: ['grandmagister', 'astralthaumaturge'],
    bonusText: '+60 max mana, +6% spell power',
    traitText: 'Spell kills restore 5% of max mana (5s cooldown).',
    modifiers: [
      { attr: 'irons_spellbooks:max_mana', amount: 60, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 60, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  paragon_archmage: {
    key: 'paragon_archmage',
    mainPath: 'archmage',
    isParagon: true,
    title: 'Paragon Archmage',
    school: 'arcane',
    purePair: ['grandmagister', 'astralthaumaturge'],
    bonusText: '+120 max mana, +12% spell power',
    traitText: 'Spell kills restore 10% of max mana and grant Speed I for 6s (4s cooldown).',
    modifiers: [
      { attr: 'irons_spellbooks:max_mana', amount: 120, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 120, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.12, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  occultist: {
    key: 'occultist',
    mainPath: 'occultist',
    isParagon: false,
    title: 'The Occultist',
    school: 'blood',
    purePair: ['bloodbinder', 'undyingsovereign'],
    bonusText: '+2 max health, +4% spell power',
    traitText: 'Night Vision in darkness; melee and spell hits have a 10% chance to heal 2 health.',
    modifiers: [
      { attr: 'minecraft:generic.max_health', amount: 2, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.04, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  paragon_occultist: {
    key: 'paragon_occultist',
    mainPath: 'occultist',
    isParagon: true,
    title: 'Paragon Occultist',
    school: 'blood',
    purePair: ['bloodbinder', 'undyingsovereign'],
    bonusText: '+6 max health, +8% spell power',
    traitText: 'Night Vision in darkness; hits have a 15% chance to heal 3 health and restore 15 Goety soul energy.',
    modifiers: [
      { attr: 'minecraft:generic.max_health', amount: 6, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  warrior: {
    key: 'warrior',
    mainPath: 'warrior',
    isParagon: false,
    title: 'The Warrior',
    school: 'steel',
    purePair: ['warmaster', 'godslayer'],
    bonusText: '+6% attack damage, +2 armor toughness',
    traitText: 'Blocking or rolling empowers your next attacks for +10% damage for 4 seconds.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  paragon_warrior: {
    key: 'paragon_warrior',
    mainPath: 'warrior',
    isParagon: true,
    title: 'Paragon Warrior',
    school: 'steel',
    purePair: ['warmaster', 'godslayer'],
    bonusText: '+12% attack damage, +4 armor toughness, +2 armor',
    traitText: 'Blocking or rolling empowers your attacks for +15% damage and grants Resistance I for 4 seconds.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.12, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  primordial: {
    key: 'primordial',
    mainPath: 'primordial',
    isParagon: false,
    title: 'The Primordial',
    school: 'wild',
    purePair: ['beastrider', 'worldshaper'],
    bonusText: '+8% movement speed, +4 safe fall distance',
    traitText: '+8% damage and Regeneration I while outdoors, underwater, or mounted.',
    modifiers: [
      { attr: 'minecraft:generic.movement_speed', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.safe_fall_distance', amount: 4, op: 'ADD_VALUE' },
    ],
  },
  paragon_primordial: {
    key: 'paragon_primordial',
    mainPath: 'primordial',
    isParagon: true,
    title: 'Paragon Primordial',
    school: 'wild',
    purePair: ['beastrider', 'worldshaper'],
    bonusText: '+12% movement speed, +8 safe fall distance, +4 max health',
    traitText: '+14% damage and Regeneration I while outdoors, underwater, or mounted; Water Breathing when submerged.',
    modifiers: [
      { attr: 'minecraft:generic.movement_speed', amount: 0.12, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.safe_fall_distance', amount: 8, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.max_health', amount: 4, op: 'ADD_VALUE' },
    ],
  },
}

// =========================================================================
// SLOT 2 (TIER 2-3): 30 SPECIALIZATION EMBLEM BUFFS
// =========================================================================
global.VYX_SPEC_BUFFS = {
  // Engineer
  contraption: {
    slug: 'contraption', mainPath: 'engineer', title: 'Contraption Engineer', school: 'tech',
    bonusText: '+0.5 block reach, +10% mining speed',
    traitText: 'Mining blocks has a 4% chance to grant 4 bonus experience.',
    modifiers: [
      { attr: 'minecraft:player.block_interaction_range', amount: 0.5, op: 'ADD_VALUE' },
      { attr: 'minecraft:player.block_break_speed', amount: 0.10, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  railbaron: {
    slug: 'railbaron', mainPath: 'engineer', title: 'Rail Baron', school: 'tech',
    bonusText: '+6% movement speed, +1 luck',
    traitText: 'Speed I and Haste I while riding a train or near teammates.',
    modifiers: [
      { attr: 'minecraft:generic.movement_speed', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.luck', amount: 1, op: 'ADD_VALUE' },
    ],
  },
  skycaptain: {
    slug: 'skycaptain', mainPath: 'engineer', title: 'Sky & Sea Architect', school: 'sky',
    bonusText: '+6 safe fall distance, +5% movement speed',
    traitText: 'Slow Falling safeguard when dropping below 30% health mid-air.',
    modifiers: [
      { attr: 'minecraft:generic.safe_fall_distance', amount: 6, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  industrialist: {
    slug: 'industrialist', mainPath: 'engineer', title: 'Heavy Industrialist', school: 'fire',
    bonusText: '+3 armor, +1 armor toughness',
    traitText: 'Burn time reduced by 35% and +8% melee damage vs burning mobs.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 3, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 1, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.burning_time', amount: -0.35, op: 'ADD_MULTIPLIED_TOTAL' },
    ],
  },
  atomic: {
    slug: 'atomic', mainPath: 'engineer', title: 'Atomic & Orbital Scientist', school: 'tech',
    bonusText: '+3 armor, +2 armor toughness',
    traitText: 'Resistance I on other planets, in orbit, or above Y=160.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 3, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  network: {
    slug: 'network', mainPath: 'engineer', title: 'Cybernetic Architect', school: 'tech',
    bonusText: '+2 armor, +0.5 block reach',
    traitText: 'Kills recharge held FE gear slightly and grant brief Speed I.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 2, op: 'ADD_VALUE' },
      { attr: 'minecraft:player.block_interaction_range', amount: 0.5, op: 'ADD_VALUE' },
    ],
  },

  // Archmage
  battlemage: {
    slug: 'battlemage', mainPath: 'archmage', title: 'Battlemage', school: 'arcane',
    bonusText: '+6% spell power, +4% attack damage',
    traitText: 'Melee hits restore 3 mana.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.attack_damage', amount: 0.04, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  sourceweaver: {
    slug: 'sourceweaver', mainPath: 'archmage', title: 'Source Weaver', school: 'arcane',
    bonusText: '+50 max mana, +5% spell power',
    traitText: 'Spell kills grant Haste I for 6 seconds.',
    modifiers: [
      { attr: 'irons_spellbooks:max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  thaumic: {
    slug: 'thaumic', mainPath: 'archmage', title: 'Thaumic Scholar', school: 'void',
    bonusText: '+40 max mana, +6% spell power',
    traitText: 'Killing a hostile mob restores 10 mana.',
    modifiers: [
      { attr: 'irons_spellbooks:max_mana', amount: 40, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 40, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  stargazer: {
    slug: 'stargazer', mainPath: 'archmage', title: 'Stargazer', school: 'star',
    bonusText: '+5% spell power, +4 safe fall distance',
    traitText: 'Night Vision and +8% spell power under the open night sky.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.safe_fall_distance', amount: 4, op: 'ADD_VALUE' },
    ],
  },
  enchanter: {
    slug: 'enchanter', mainPath: 'archmage', title: 'Grand Enchanter', school: 'arcane',
    bonusText: '+1.5 luck, +0.5 block reach',
    traitText: '5% chance on kill to gain 12 bonus experience.',
    modifiers: [
      { attr: 'minecraft:generic.luck', amount: 1.5, op: 'ADD_VALUE' },
      { attr: 'minecraft:player.block_interaction_range', amount: 0.5, op: 'ADD_VALUE' },
    ],
  },
  riftarcanist: {
    slug: 'riftarcanist', mainPath: 'archmage', title: 'Rift Arcanist', school: 'void',
    bonusText: '+6% movement speed, +40 max mana',
    traitText: 'Take 6% less damage outside the Overworld.',
    modifiers: [
      { attr: 'minecraft:generic.movement_speed', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 40, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 40, op: 'ADD_VALUE' },
    ],
  },

  // Occultist
  vampire: {
    slug: 'vampire', mainPath: 'occultist', title: 'Vampire Lord', school: 'blood',
    bonusText: '+4% attack damage, +2 max health',
    traitText: 'Kills heal 6% of your max health (10s cooldown).',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.04, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.max_health', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  necromancer: {
    slug: 'necromancer', mainPath: 'occultist', title: 'Necromancer', school: 'soul',
    bonusText: '+2 armor, +30 max mana',
    traitText: 'Your nearby summons and undead servants gain Strength I.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 2, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:max_mana', amount: 30, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 30, op: 'ADD_VALUE' },
    ],
  },
  bloodmage: {
    slug: 'bloodmage', mainPath: 'occultist', title: 'Blood Mage', school: 'blood',
    bonusText: '+4 max health, +4% spell power',
    traitText: 'Melee and spell hits have an 8% chance to heal 2 health.',
    modifiers: [
      { attr: 'minecraft:generic.max_health', amount: 4, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.04, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  reaper: {
    slug: 'reaper', mainPath: 'occultist', title: 'Soul Reaper', school: 'soul',
    bonusText: '+4% crit chance, +4% attack damage',
    traitText: 'Deal 8% more damage to enemies below 35% health.',
    modifiers: [
      { attr: 'apothic_attributes:crit_chance', amount: 0.04, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.attack_damage', amount: 0.04, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  demonologist: {
    slug: 'demonologist', mainPath: 'occultist', title: 'Demonologist', school: 'soul',
    bonusText: '+6% spell power, +2 armor',
    traitText: 'Spell kills restore 15 mana and 8 Goety soul energy.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  witch: {
    slug: 'witch', mainPath: 'occultist', title: 'Dark Covenist', school: 'wild',
    bonusText: '+2 max health, +5% spell power',
    traitText: 'Your hits have a 12% chance to inflict Poison or Wither for 4s.',
    modifiers: [
      { attr: 'minecraft:generic.max_health', amount: 2, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },

  // Warrior
  bladeforged: {
    slug: 'bladeforged', mainPath: 'warrior', title: 'Blade-Forged Knight', school: 'steel',
    bonusText: '+6% attack damage, +2 armor',
    traitText: 'Sprinting melee strikes apply Weakness for 3 seconds.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  ranger: {
    slug: 'ranger', mainPath: 'warrior', title: 'Ranger', school: 'steel',
    bonusText: '+8% projectile damage, +5% movement speed',
    traitText: 'Arrows hitting beyond 18 blocks deal 10% extra damage.',
    modifiers: [
      { attr: 'apothic_attributes:projectile_damage', amount: 0.08, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  artillerist: {
    slug: 'artillerist', mainPath: 'warrior', title: 'Artillerist', school: 'steel',
    bonusText: '+8% projectile damage, +15% knockback resistance',
    traitText: 'Take 10% less explosion damage. Projectiles fired while airborne deal 10% more damage.',
    modifiers: [
      { attr: 'apothic_attributes:projectile_damage', amount: 0.08, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.knockback_resistance', amount: 0.15, op: 'ADD_VALUE' },
    ],
  },
  relichunter: {
    slug: 'relichunter', mainPath: 'warrior', title: 'Relic Hunter', school: 'arcane',
    bonusText: '+1.5 luck, +4% movement speed',
    traitText: 'Kills have a 3% chance to drop a Relic Experience Bottle.',
    modifiers: [
      { attr: 'minecraft:generic.luck', amount: 1.5, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.04, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  slayer: {
    slug: 'slayer', mainPath: 'warrior', title: 'Boss Slayer', school: 'steel',
    bonusText: '+5% attack damage, +2 armor toughness',
    traitText: 'Deal 8% more damage to bosses.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  divine: {
    slug: 'divine', mainPath: 'warrior', title: 'Divine Champion', school: 'star',
    bonusText: '+4% attack damage, +3 armor toughness',
    traitText: 'Take 6% less damage from bosses and Ascendants.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.04, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 3, op: 'ADD_VALUE' },
    ],
  },

  // Primordial
  werewolf: {
    slug: 'werewolf', mainPath: 'primordial', title: 'Alpha Werewolf', school: 'wild',
    bonusText: '+6% attack damage, +6% movement speed',
    traitText: 'Strength I and Night Vision under the night sky.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  dragonlord: {
    slug: 'dragonlord', mainPath: 'primordial', title: 'Dragonlord', school: 'fire',
    bonusText: '+3 armor toughness, burn time halved',
    traitText: 'Deal 10% more damage while mounted or against burning targets.',
    modifiers: [
      { attr: 'minecraft:generic.armor_toughness', amount: 3, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.burning_time', amount: -0.5, op: 'ADD_MULTIPLIED_TOTAL' },
    ],
  },
  mariner: {
    slug: 'mariner', mainPath: 'primordial', title: 'Abyssal Mariner', school: 'frost',
    bonusText: '+2 armor, +6% movement speed',
    traitText: 'Water Breathing, Dolphin\'s Grace and +12% damage while wet or underwater.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 2, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  beasttamer: {
    slug: 'beasttamer', mainPath: 'primordial', title: 'Beast Tamer', school: 'wild',
    bonusText: '+2 max health, +5% movement speed',
    traitText: 'Your tamed animals, mounts and companions within 16 blocks gain Resistance I.',
    modifiers: [
      { attr: 'minecraft:generic.max_health', amount: 2, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  realmwalker: {
    slug: 'realmwalker', mainPath: 'primordial', title: 'Realm Stalker', school: 'void',
    bonusText: '+1 luck, +5% movement speed',
    traitText: 'Take 7% less damage in Twilight, Aether, Undergarden and Otherside.',
    modifiers: [
      { attr: 'minecraft:generic.luck', amount: 1, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  druid: {
    slug: 'druid', mainPath: 'primordial', title: 'Verdant Druid', school: 'wild',
    bonusText: '+3 max health, +4% spell power',
    traitText: 'Regeneration I while standing outdoors on natural terrain.',
    modifiers: [
      { attr: 'minecraft:generic.max_health', amount: 3, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.04, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
}

// =========================================================================
// SLOT 2 (TIER 4-5): 50 TRIPLE APEX CRESTS (10 PURE + 40 CROSS-PATH HYBRIDS)
// =========================================================================
global.VYX_CRESTS = {
  // ---- FOLDER 0: Apex • Pure Path Masters (10) ----
  grandartificer: {
    slug: 'grandartificer', group: 'apex_pure', isPure: true, mainPath: 'engineer', school: 'tech',
    title: 'Grand Artificer',
    parents: ['contraption', 'railbaron', 'skycaptain'],
    playStyle: 'Pure Engineer mastery: kinetic factories, railways, airships and submarines united',
    bonusText: '+1.25 block reach, +10% movement speed, +8 safe fall distance',
    traitText: 'Haste II while holding a tool. Regeneration I while airborne or riding.',
    modifiers: [
      { attr: 'minecraft:player.block_interaction_range', amount: 1.25, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.10, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.safe_fall_distance', amount: 8, op: 'ADD_VALUE' },
    ],
  },
  singularityarch: {
    slug: 'singularityarch', group: 'apex_pure', isPure: true, mainPath: 'engineer', school: 'tech',
    title: 'Singularity Architect',
    parents: ['industrialist', 'atomic', 'network'],
    playStyle: 'Pure Engineer mastery: heavy steel, antimatter reactors, orbital rockets and AE2/Pneumatic exo-grids',
    bonusText: '+5 armor, +3 armor toughness, +1.0 block reach',
    traitText: 'Resistance I in orbit or on other planets; falling below 40% health grants Absorption III for 10s (75s CD).',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 5, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 3, op: 'ADD_VALUE' },
      { attr: 'minecraft:player.block_interaction_range', amount: 1.0, op: 'ADD_VALUE' },
    ],
  },
  grandmagister: {
    slug: 'grandmagister', group: 'apex_pure', isPure: true, mainPath: 'archmage', school: 'arcane',
    title: 'Grand Magister',
    parents: ['battlemage', 'sourceweaver', 'enchanter'],
    playStyle: 'Pure Archmage mastery: spellblades, Ars glyphs and Apotheosis god-enchanting',
    bonusText: '+14% spell power, +90 max mana, +1.5 luck',
    traitText: 'Melee hits restore 6 mana; spell kills grant Haste II for 10s and drop bonus experience.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.14, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 90, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 90, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.luck', amount: 1.5, op: 'ADD_VALUE' },
    ],
  },
  astralthaumaturge: {
    slug: 'astralthaumaturge', group: 'apex_pure', isPure: true, mainPath: 'archmage', school: 'star',
    title: 'Astral Thaumaturge',
    parents: ['thaumic', 'stargazer', 'riftarcanist'],
    playStyle: 'Pure Archmage mastery: forbidden aspects, starlight constellations and planar rifts',
    bonusText: '+12% spell power, +80 max mana, +6 safe fall distance',
    traitText: 'Take 10% less damage outside the Overworld; +15% spell power and Night Vision under the night sky.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.12, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 80, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 80, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.safe_fall_distance', amount: 6, op: 'ADD_VALUE' },
    ],
  },
  bloodbinder: {
    slug: 'bloodbinder', group: 'apex_pure', isPure: true, mainPath: 'occultist', school: 'blood',
    title: 'Blood Binder',
    parents: ['bloodmage', 'demonologist', 'witch'],
    playStyle: 'Pure Occultist mastery: sacrificial blood altars powering demon chalk circles, Goety rituals and coven hexes',
    bonusText: '+12% spell power, +6 max health',
    traitText: 'Spell and melee hits have a 15% chance to heal 3 health, inflict Wither for 4s, and restore 20 Goety soul energy.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.12, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.max_health', amount: 6, op: 'ADD_VALUE' },
    ],
  },
  undyingsovereign: {
    slug: 'undyingsovereign', group: 'apex_pure', isPure: true, mainPath: 'occultist', school: 'soul',
    title: 'Undying Sovereign',
    parents: ['vampire', 'necromancer', 'reaper'],
    playStyle: 'Pure Occultist mastery: immortal Vampire lord commanding undead legions and harvested Malum souls',
    bonusText: '+8% attack damage, +5% crit chance, +4 armor',
    traitText: 'Kills heal 12% of max health (8s CD); your nearby summons and servants gain Strength II.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'apothic_attributes:crit_chance', amount: 0.05, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor', amount: 4, op: 'ADD_VALUE' },
    ],
  },
  warmaster: {
    slug: 'warmaster', group: 'apex_pure', isPure: true, mainPath: 'warrior', school: 'steel',
    title: 'Warmaster',
    parents: ['bladeforged', 'ranger', 'artillerist'],
    playStyle: 'Pure Warrior mastery: forged Silent Gear blades, precision archery and heavy cannon ordnance',
    bonusText: '+10% attack damage, +12% projectile damage, +25% knockback resistance',
    traitText: 'Sprinting melee hits weaken foes; projectiles beyond 18 blocks deal +18% damage.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.10, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'apothic_attributes:projectile_damage', amount: 0.12, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.knockback_resistance', amount: 0.25, op: 'ADD_VALUE' },
    ],
  },
  godslayer: {
    slug: 'godslayer', group: 'apex_pure', isPure: true, mainPath: 'warrior', school: 'star',
    title: 'Godslayer',
    parents: ['relichunter', 'slayer', 'divine'],
    playStyle: 'Pure Warrior mastery: relic-decked Ascendant hunter wielding Draconic and Divine endgame arms',
    bonusText: '+10% attack damage, +4 armor toughness, +2 luck',
    traitText: 'Deal 14% more damage to bosses and Ascendants; kills have a 5% chance to drop a Relic Experience Bottle.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.10, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.luck', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  beastrider: {
    slug: 'beastrider', group: 'apex_pure', isPure: true, mainPath: 'primordial', school: 'wild',
    title: 'Apex Beastlord',
    parents: ['werewolf', 'dragonlord', 'beasttamer'],
    playStyle: 'Pure Primordial mastery: lunar alpha riding dragons and commanding mythical wild packs',
    bonusText: '+9% attack damage, +4 max health, +3 armor toughness',
    traitText: 'Your mount gains Resistance I and Strength I while you ride it. Nearby tamed companions gain both.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.09, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.max_health', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 3, op: 'ADD_VALUE' },
    ],
  },
  worldshaper: {
    slug: 'worldshaper', group: 'apex_pure', isPure: true, mainPath: 'primordial', school: 'wild',
    title: 'Worldshaper',
    parents: ['mariner', 'realmwalker', 'druid'],
    playStyle: 'Pure Primordial mastery: abyssal oceans, primal botany and every outer dimension',
    bonusText: '+6 max health, +8% movement speed, +1.5 luck',
    traitText: 'Water Breathing, Dolphin\'s Grace in water, Regeneration I outdoors, and 10% damage reduction outside the Overworld.',
    modifiers: [
      { attr: 'minecraft:generic.max_health', amount: 6, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.luck', amount: 1.5, op: 'ADD_VALUE' },
    ],
  },

  // ---- FOLDER 1: Apex • Magitech & Industry (8) ----
  technomancer: {
    slug: 'technomancer', group: 'apex_magitech', isPure: false, mainPath: null, school: 'tech',
    title: 'Technomancer',
    parents: ['network', 'sourceweaver', 'stargazer'],
    playStyle: 'Starlight-powered AE2 Source networks and automated glyph casting',
    bonusText: '+12% spell power, +75 max mana',
    traitText: 'Killing with a spell grants Haste II for 10s; +10% bonus spell power under the night sky.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.12, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 75, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 75, op: 'ADD_VALUE' },
    ],
  },
  spellwright: {
    slug: 'spellwright', group: 'apex_magitech', isPure: false, mainPath: null, school: 'arcane',
    title: 'Spellwright',
    parents: ['contraption', 'enchanter', 'thaumic'],
    playStyle: 'Kinetic enchanting lines, Apotheosis gems and Create Thaumaturgy factories',
    bonusText: '+1.5 luck, +0.75 block reach, +40 max mana',
    traitText: 'Every mined block has a 6% chance to grant 6 XP and restore 5 mana.',
    modifiers: [
      { attr: 'minecraft:generic.luck', amount: 1.5, op: 'ADD_VALUE' },
      { attr: 'minecraft:player.block_interaction_range', amount: 0.75, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:max_mana', amount: 40, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 40, op: 'ADD_VALUE' },
    ],
  },
  soulmachinist: {
    slug: 'soulmachinist', group: 'apex_magitech', isPure: false, mainPath: null, school: 'soul',
    title: 'Soul Machinist',
    parents: ['atomic', 'demonologist', 'reaper'],
    playStyle: 'Fission and antimatter reactors fueled by bound demons and harvested spirits',
    bonusText: '+5 armor, +2 armor toughness, +4% crit chance',
    traitText: 'Falling below 40% health grants Absorption II for 10s (80s CD); kills below 30% HP restore 20 soul energy.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 5, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 2, op: 'ADD_VALUE' },
      { attr: 'apothic_attributes:crit_chance', amount: 0.04, op: 'ADD_VALUE' },
    ],
  },
  bloodengineer: {
    slug: 'bloodengineer', group: 'apex_magitech', isPure: false, mainPath: null, school: 'blood',
    title: 'Blood Engineer',
    parents: ['industrialist', 'bloodmage', 'contraption'],
    playStyle: 'Industrial blood refineries: pumps, mechanical mixers, tanks and sacrificial altars',
    bonusText: '+6 max health, +6% attack damage, +0.5 block reach',
    traitText: 'Melee hits have a 12% chance to heal 2.5 health and apply brief Haste I.',
    modifiers: [
      { attr: 'minecraft:generic.max_health', amount: 6, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.attack_damage', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:player.block_interaction_range', amount: 0.5, op: 'ADD_VALUE' },
    ],
  },
  powertrooper: {
    slug: 'powertrooper', group: 'apex_magitech', isPure: false, mainPath: null, school: 'steel',
    title: 'Power Trooper',
    parents: ['network', 'relichunter', 'artillerist'],
    playStyle: 'Pneumatic exo-armor, wireless AE2 logistics, relics and heavy ordnance',
    bonusText: '+4 armor, +10% projectile damage, +1.5 luck',
    traitText: 'Sprinting hits apply Weakness for 4s; kills have a 4% chance to drop a Relic Experience Bottle.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 4, op: 'ADD_VALUE' },
      { attr: 'apothic_attributes:projectile_damage', amount: 0.10, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.luck', amount: 1.5, op: 'ADD_VALUE' },
    ],
  },
  rocketeer: {
    slug: 'rocketeer', group: 'apex_magitech', isPure: false, mainPath: null, school: 'tech',
    title: 'Orbital Vanguard',
    parents: ['atomic', 'skycaptain', 'divine'],
    playStyle: 'Atmosphere-to-orbit rockets, winged craft and Draconic space supremacy',
    bonusText: '+8 safe fall distance, +4 armor, +2 armor toughness',
    traitText: 'Resistance I on other planets, in orbit, or while flying above Y=160.',
    modifiers: [
      { attr: 'minecraft:generic.safe_fall_distance', amount: 8, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  biomachinist: {
    slug: 'biomachinist', group: 'apex_magitech', isPure: false, mainPath: null, school: 'wild',
    title: 'Bio-Machinist',
    parents: ['industrialist', 'sourceweaver', 'druid'],
    playStyle: 'Source-fueled biodiesel refineries, botanical automation and living factories',
    bonusText: '+4 max health, +8% spell power, +40 max mana',
    traitText: 'Regeneration I outdoors; spell kills restore 20 mana and grant Haste I for 8s.',
    modifiers: [
      { attr: 'minecraft:generic.max_health', amount: 4, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 40, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 40, op: 'ADD_VALUE' },
    ],
  },
  riftrail: {
    slug: 'riftrail', group: 'apex_magitech', isPure: false, mainPath: null, school: 'arcane',
    title: 'Rift Express',
    parents: ['railbaron', 'riftarcanist', 'enchanter'],
    playStyle: 'Portal-jumping Waystone railways and enchanted inter-realm logistics',
    bonusText: '+1.5 luck, +8% movement speed, +40 max mana',
    traitText: 'Speed I and Haste I near teammates or trains; take 8% less damage outside the Overworld.',
    modifiers: [
      { attr: 'minecraft:generic.luck', amount: 1.5, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 40, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 40, op: 'ADD_VALUE' },
    ],
  },

  // ---- FOLDER 2: Apex • War, Steel & Ordnance (8) ----
  skyraider: {
    slug: 'skyraider', group: 'apex_war', isPure: false, mainPath: null, school: 'steel',
    title: 'Dreadnought Raider',
    parents: ['artillerist', 'skycaptain', 'mariner'],
    playStyle: 'Cannon-armed airships, ocean warships and abyssal siege gunboats',
    bonusText: '+12% projectile damage, +6 safe fall distance',
    traitText: 'Projectiles fired while airborne or in water deal 16% more damage; Water Breathing when submerged.',
    modifiers: [
      { attr: 'apothic_attributes:projectile_damage', amount: 0.12, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.safe_fall_distance', amount: 6, op: 'ADD_VALUE' },
    ],
  },
  siegemaster: {
    slug: 'siegemaster', group: 'apex_war', isPure: false, mainPath: null, school: 'steel',
    title: 'Siege Master',
    parents: ['contraption', 'artillerist', 'slayer'],
    playStyle: 'Kinetic fortresses, heavy cannons and boss-breaking siege lines',
    bonusText: '+12% projectile damage, +25% knockback resistance, +2 armor toughness',
    traitText: 'Projectiles beyond 20 blocks deal +15% damage, and all hits deal +8% bonus damage to bosses.',
    modifiers: [
      { attr: 'apothic_attributes:projectile_damage', amount: 0.12, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.knockback_resistance', amount: 0.25, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  dragonsmith: {
    slug: 'dragonsmith', group: 'apex_war', isPure: false, mainPath: null, school: 'fire',
    title: 'Dragonsmith',
    parents: ['industrialist', 'dragonlord', 'bladeforged'],
    playStyle: 'Dragonsteel forged in heavy blast furnaces into Silent Gear and Spartan masterpieces',
    bonusText: '+8% attack damage, +3 armor toughness, burn time halved',
    traitText: 'Melee hits on burning targets deal 14% more damage and ignite foes briefly.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 3, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.burning_time', amount: -0.5, op: 'ADD_MULTIPLIED_TOTAL' },
    ],
  },
  thaumicwarrior: {
    slug: 'thaumicwarrior', group: 'apex_war', isPure: false, mainPath: null, school: 'arcane',
    title: 'Thaumic Warrior',
    parents: ['thaumic', 'bladeforged', 'battlemage'],
    playStyle: 'Void-metal runeblades, Iron\'s Spellbooks melee casting and aspect plate',
    bonusText: '+10% attack damage, +6% spell power, +50 max mana',
    traitText: 'Melee hits restore 5 mana; above 75% mana melee hits deal 12% more damage.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.10, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 50, op: 'ADD_VALUE' },
    ],
  },
  arcanearcher: {
    slug: 'arcanearcher', group: 'apex_war', isPure: false, mainPath: null, school: 'arcane',
    title: 'Arcane Archer',
    parents: ['sourceweaver', 'ranger', 'riftarcanist'],
    playStyle: 'Glyph-tipped bows, warp-shot arrows and Forbidden & Arcanus precision',
    bonusText: '+12% projectile damage, +60 max mana, +5% movement speed',
    traitText: 'Projectile hits mark targets for 6s; your next spell on a marked target deals 24% more damage.',
    modifiers: [
      { attr: 'apothic_attributes:projectile_damage', amount: 0.12, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:max_mana', amount: 60, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 60, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  radiantpaladin: {
    slug: 'radiantpaladin', group: 'apex_war', isPure: false, mainPath: null, school: 'star',
    title: 'Radiant Paladin',
    parents: ['divine', 'enchanter', 'bladeforged'],
    playStyle: 'Apotheosis-socketed holy plate, DivineRPG relics and radiant blades',
    bonusText: '+8% attack damage, +4 armor, +3 armor toughness',
    traitText: 'Blocking or killing undead/bosses grants Absorption I for 8s (30s CD).',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 3, op: 'ADD_VALUE' },
    ],
  },
  ironcommando: {
    slug: 'ironcommando', group: 'apex_war', isPure: false, mainPath: null, school: 'steel',
    title: 'Armored Conductor',
    parents: ['railbaron', 'industrialist', 'ranger'],
    playStyle: 'Armored supply trains, diesel skirmishers and mobile sniper patrols',
    bonusText: '+10% projectile damage, +3 armor, +6% movement speed',
    traitText: 'Speed I near teammates; long-range shots beyond 18 blocks apply Slowness II for 4s.',
    modifiers: [
      { attr: 'apothic_attributes:projectile_damage', amount: 0.10, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor', amount: 3, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  aegisvanguard: {
    slug: 'aegisvanguard', group: 'apex_war', isPure: false, mainPath: null, school: 'tech',
    title: 'Aegis Vanguard',
    parents: ['network', 'divine', 'werewolf'],
    playStyle: 'Pneumatic combat telemetry fused with Draconic shields and feral speed',
    bonusText: '+4 armor, +3 armor toughness, +8% movement speed',
    traitText: 'Strength I at night or while below 60% health; take 8% less damage from bosses.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 3, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },

  // ---- FOLDER 3: Apex • Blood, Soul & Dark Arts (8) ----
  sanguineoverlord: {
    slug: 'sanguineoverlord', group: 'apex_occult', isPure: false, mainPath: null, school: 'blood',
    title: 'Sanguine Overlord',
    parents: ['vampire', 'bloodmage', 'slayer'],
    playStyle: 'Immortal crimson sovereign hunting Ascendants to feed Tier-5 Blood Altars',
    bonusText: '+8% attack damage, +6 max health',
    traitText: 'Deal 10% more damage to bosses; kills heal 10% of max health (8s CD).',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.max_health', amount: 6, op: 'ADD_VALUE' },
    ],
  },
  bloodknight: {
    slug: 'bloodknight', group: 'apex_occult', isPure: false, mainPath: null, school: 'blood',
    title: 'Blood Knight',
    parents: ['vampire', 'bladeforged', 'witch'],
    playStyle: 'Armored vampire duelist weaving hexed blades and crimson sustain',
    bonusText: '+8% attack damage, +3 armor, +2 max health',
    traitText: 'Kills heal 10% max health (10s CD) and melee strikes have a 15% chance to inflict Wither for 4s.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor', amount: 3, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.max_health', amount: 2, op: 'ADD_VALUE' },
    ],
  },
  warlock: {
    slug: 'warlock', group: 'apex_occult', isPure: false, mainPath: null, school: 'soul',
    title: 'Warlock',
    parents: ['battlemage', 'demonologist', 'divine'],
    playStyle: 'Forbidden pacts, destructive Iron\'s spells and Divine/Draconic dark ascension',
    bonusText: '+15% spell power, +50 max mana, -4 max health',
    traitText: 'Spell kills restore 35 mana, grant 15 Goety soul energy, and deal +8% bonus damage to bosses.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.15, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.max_health', amount: -4, op: 'ADD_VALUE' },
    ],
  },
  plaguewitch: {
    slug: 'plaguewitch', group: 'apex_occult', isPure: false, mainPath: null, school: 'wild',
    title: 'Plague Witch',
    parents: ['witch', 'necromancer', 'druid'],
    playStyle: 'Blighted botany, cauldron curses and rot-borne undead swarms',
    bonusText: '+8% spell power, +4 max health',
    traitText: 'Hits have an 18% chance to apply Wither for 5s; your nearby undead summons gain Strength I.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.max_health', amount: 4, op: 'ADD_VALUE' },
    ],
  },
  gravehunter: {
    slug: 'gravehunter', group: 'apex_occult', isPure: false, mainPath: null, school: 'soul',
    title: 'Grave Hunter',
    parents: ['reaper', 'slayer', 'ranger'],
    playStyle: 'Long-range soul-harvesting tracker claiming every boss trophy',
    bonusText: '+6% crit chance, +8% projectile damage, +5% attack damage',
    traitText: 'Deal 14% more damage to bosses and enemies below 35% health.',
    modifiers: [
      { attr: 'apothic_attributes:crit_chance', amount: 0.06, op: 'ADD_VALUE' },
      { attr: 'apothic_attributes:projectile_damage', amount: 0.08, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.attack_damage', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  soulreaver: {
    slug: 'soulreaver', group: 'apex_occult', isPure: false, mainPath: null, school: 'soul',
    title: 'Soul Reaver',
    parents: ['reaper', 'battlemage', 'bloodmage'],
    playStyle: 'Crimson scythe-caster weaving Malum spirits, Blood Magic and Iron\'s spells',
    bonusText: '+8% spell power, +6% crit chance, +4 max health',
    traitText: 'Melee hits restore 4 mana and have a 12% chance to heal 2 health.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'apothic_attributes:crit_chance', amount: 0.06, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.max_health', amount: 4, op: 'ADD_VALUE' },
    ],
  },
  abyssalsovereign: {
    slug: 'abyssalsovereign', group: 'apex_occult', isPure: false, mainPath: null, school: 'frost',
    title: 'Abyssal Sovereign',
    parents: ['necromancer', 'mariner', 'bloodmage'],
    playStyle: 'Undead deep-sea fleet commanding drowned legions and crimson tides',
    bonusText: '+4 max health, +3 armor, +40 max mana',
    traitText: 'Water Breathing and +14% damage in water; nearby summons gain Strength I and Resistance I.',
    modifiers: [
      { attr: 'minecraft:generic.max_health', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor', amount: 3, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:max_mana', amount: 40, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 40, op: 'ADD_VALUE' },
    ],
  },
  dreadmechanist: {
    slug: 'dreadmechanist', group: 'apex_occult', isPure: false, mainPath: null, school: 'soul',
    title: 'Dread Mechanist',
    parents: ['necromancer', 'contraption', 'demonologist'],
    playStyle: 'Soul-powered Create factories staffed by bound demons and undead thralls',
    bonusText: '+3 armor, +0.75 block reach, +40 max mana',
    traitText: 'Nearby summons gain Strength I; spell and melee kills grant 12 Goety soul energy.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 3, op: 'ADD_VALUE' },
      { attr: 'minecraft:player.block_interaction_range', amount: 0.75, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:max_mana', amount: 40, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 40, op: 'ADD_VALUE' },
    ],
  },

  // ---- FOLDER 4: Apex • Beasts, Wilds & Primal (8) ----
  moonseer: {
    slug: 'moonseer', group: 'apex_primal', isPure: false, mainPath: null, school: 'star',
    title: 'Moonseer',
    parents: ['stargazer', 'werewolf', 'druid'],
    playStyle: 'Constellation-attuned lunar lycanthrope channeling starlight and wild flora',
    bonusText: '+7% attack damage, +7% spell power, +4% movement speed',
    traitText: 'Strength I, Regeneration I, and Night Vision at night under the open sky.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.07, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:spell_power', amount: 0.07, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.04, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  wildwarden: {
    slug: 'wildwarden', group: 'apex_primal', isPure: false, mainPath: null, school: 'wild',
    title: 'Wild Warden',
    parents: ['beasttamer', 'ranger', 'druid'],
    playStyle: 'Primal bowman hunting alongside mythical companions and Hexalia nature magic',
    bonusText: '+10% projectile damage, +4 max health, +6% movement speed',
    traitText: 'Regeneration I outdoors; your tamed companions and mounts gain Resistance I and Strength I.',
    modifiers: [
      { attr: 'apothic_attributes:projectile_damage', amount: 0.10, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.max_health', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  wyrmbinder: {
    slug: 'wyrmbinder', group: 'apex_primal', isPure: false, mainPath: null, school: 'fire',
    title: 'Wyrmbinder',
    parents: ['dragonlord', 'battlemage', 'mariner'],
    playStyle: 'Elemental dragon-mage weaving fire, frost and sea-serpent tempest spells',
    bonusText: '+9% spell power, +3 armor toughness, burn time halved',
    traitText: 'Deal 12% more damage while mounted, underwater, or against burning targets.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.09, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 3, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.burning_time', amount: -0.5, op: 'ADD_MULTIPLIED_TOTAL' },
    ],
  },
  cursebreaker: {
    slug: 'cursebreaker', group: 'apex_primal', isPure: false, mainPath: null, school: 'wild',
    title: 'Cursebreaker',
    parents: ['witch', 'relichunter', 'werewolf'],
    playStyle: 'Hex-warded relic hunter fighting in lunar beast form with coven brews',
    bonusText: '+2 luck, +6% attack damage, +6% movement speed',
    traitText: 'Eating cleanses a negative effect and heals 2 HP (20s CD); 4% chance for kills to drop Relic XP Bottles.',
    modifiers: [
      { attr: 'minecraft:generic.luck', amount: 2, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.attack_damage', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  tidecaller: {
    slug: 'tidecaller', group: 'apex_primal', isPure: false, mainPath: null, school: 'frost',
    title: 'Tidecaller',
    parents: ['mariner', 'sourceweaver', 'railbaron'],
    playStyle: 'Storm-weaving sea mage linking coastal ports by rail and glyph tides',
    bonusText: '+8% spell power, +50 max mana, +6% movement speed',
    traitText: 'Dolphin\'s Grace & Water Breathing in water; spell kills grant Speed I and Haste I for 8s.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  soulskinner: {
    slug: 'soulskinner', group: 'apex_primal', isPure: false, mainPath: null, school: 'soul',
    title: 'Soul Skinner',
    parents: ['reaper', 'werewolf', 'riftarcanist'],
    playStyle: 'Planar spirit-harvesting predator stalking outer dimensions in beast form',
    bonusText: '+6% crit chance, +7% attack damage, +6% movement speed',
    traitText: 'Take 8% less damage outside the Overworld; deal 12% more damage to enemies below 35% health.',
    modifiers: [
      { attr: 'apothic_attributes:crit_chance', amount: 0.06, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.attack_damage', amount: 0.07, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  relictamer: {
    slug: 'relictamer', group: 'apex_primal', isPure: false, mainPath: null, school: 'sky',
    title: 'Relic Tamer',
    parents: ['relichunter', 'beasttamer', 'skycaptain'],
    playStyle: 'Sky-faring safari hunter collecting artifacts and airborne mounts',
    bonusText: '+2 luck, +6 safe fall distance, +5% movement speed',
    traitText: 'You and your mount gain Resistance I and Regeneration I while riding or gliding.',
    modifiers: [
      { attr: 'minecraft:generic.luck', amount: 2, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.safe_fall_distance', amount: 6, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  hexstalker: {
    slug: 'hexstalker', group: 'apex_primal', isPure: false, mainPath: null, school: 'fire',
    title: 'Hex Stalker',
    parents: ['witch', 'slayer', 'dragonlord'],
    playStyle: 'Brew-fortified monster hunter slaying dragons and Ascendants with cursed steel',
    bonusText: '+8% attack damage, +2 armor toughness, burn time halved',
    traitText: 'Deal 10% more damage to bosses; hits have a 15% chance to inflict Wither for 4s.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 2, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.burning_time', amount: -0.5, op: 'ADD_MULTIPLIED_TOTAL' },
    ],
  },

  // ---- FOLDER 5: Apex • Arcana, Realms & Relics (8) ----
  treasurehunter: {
    slug: 'treasurehunter', group: 'apex_horizons', isPure: false, mainPath: null, school: 'arcane',
    title: 'Treasure Hunter',
    parents: ['relichunter', 'realmwalker', 'riftarcanist'],
    playStyle: 'Rift-hopping planar delver raiding every dimension\'s relics and artifacts',
    bonusText: '+2.5 luck, +8% movement speed',
    traitText: 'Take 10% less damage outside the Overworld; kills have a 5% chance to drop a Relic Experience Bottle.',
    modifiers: [
      { attr: 'minecraft:generic.luck', amount: 2.5, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  astralnavigator: {
    slug: 'astralnavigator', group: 'apex_horizons', isPure: false, mainPath: null, school: 'star',
    title: 'Astral Navigator',
    parents: ['stargazer', 'skycaptain', 'realmwalker'],
    playStyle: 'Navigating sky, starlight and outer dimensions by constellations and airships',
    bonusText: '+8 safe fall distance, +8% movement speed',
    traitText: 'Regeneration I while gliding, flying, or above Y=180; take 8% less damage outside the Overworld.',
    modifiers: [
      { attr: 'minecraft:generic.safe_fall_distance', amount: 8, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  voidpilgrim: {
    slug: 'voidpilgrim', group: 'apex_horizons', isPure: false, mainPath: null, school: 'void',
    title: 'Void Pilgrim',
    parents: ['thaumic', 'realmwalker', 'demonologist'],
    playStyle: 'Eldritch void-scholar binding outer-realm horrors across every dimension',
    bonusText: '+9% spell power, +50 max mana, +5% movement speed',
    traitText: 'Take 10% less damage outside the Overworld; spell kills restore 25 mana and 12 soul energy.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.09, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.05, op: 'ADD_MULTIPLIED_BASE' },
    ],
  },
  starforged: {
    slug: 'starforged', group: 'apex_horizons', isPure: false, mainPath: null, school: 'star',
    title: 'Starforged',
    parents: ['atomic', 'stargazer', 'dragonlord'],
    playStyle: 'Antimatter starlight forges powering awakened draconic and orbital cores',
    bonusText: '+4 armor, +4 armor toughness, burn time halved',
    traitText: 'Resistance I in space or under the night sky; melee hits on burning foes deal 12% more damage.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor_toughness', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.burning_time', amount: -0.5, op: 'ADD_MULTIPLIED_TOTAL' },
    ],
  },
  frontierfleet: {
    slug: 'frontierfleet', group: 'apex_horizons', isPure: false, mainPath: null, school: 'steel',
    title: 'Frontier Fleet',
    parents: ['railbaron', 'artillerist', 'beasttamer'],
    playStyle: 'Armored expedition trains escorting artillery and mythical pack mounts',
    bonusText: '+10% projectile damage, +15% knockback resistance, +4 max health',
    traitText: 'Mounts and nearby companions gain Resistance I; Speed I and Haste I near teammates.',
    modifiers: [
      { attr: 'apothic_attributes:projectile_damage', amount: 0.10, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.knockback_resistance', amount: 0.15, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.max_health', amount: 4, op: 'ADD_VALUE' },
    ],
  },
  runicmainframe: {
    slug: 'runicmainframe', group: 'apex_horizons', isPure: false, mainPath: null, school: 'void',
    title: 'Runic Mainframe',
    parents: ['network', 'thaumic', 'vampire'],
    playStyle: 'Nocturnal digital aura networks automating Thaumic research and crimson logistics',
    bonusText: '+8% spell power, +50 max mana, +3 armor',
    traitText: 'Kills heal 8% max health (10s CD) and restore 20 mana.',
    modifiers: [
      { attr: 'irons_spellbooks:spell_power', amount: 0.08, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'irons_spellbooks:max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.armor', amount: 3, op: 'ADD_VALUE' },
    ],
  },
  dimensionalstalker: {
    slug: 'dimensionalstalker', group: 'apex_horizons', isPure: false, mainPath: null, school: 'blood',
    title: 'Dimensional Stalker',
    parents: ['realmwalker', 'vampire', 'beasttamer'],
    playStyle: 'Planar night-stalker taming eldritch beasts across every shadow dimension',
    bonusText: '+6% attack damage, +6% movement speed, +4 max health',
    traitText: 'Take 8% less damage outside the Overworld; kills heal 8% max health (10s CD) and buff nearby pets.',
    modifiers: [
      { attr: 'minecraft:generic.attack_damage', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.movement_speed', amount: 0.06, op: 'ADD_MULTIPLIED_BASE' },
      { attr: 'minecraft:generic.max_health', amount: 4, op: 'ADD_VALUE' },
    ],
  },
  chronoartificer: {
    slug: 'chronoartificer', group: 'apex_horizons', isPure: false, mainPath: null, school: 'soul',
    title: 'Chrono-Artificer',
    parents: ['atomic', 'enchanter', 'necromancer'],
    playStyle: 'Nuclear enchanting engines bending time, death and immortal legions',
    bonusText: '+4 armor, +1.5 luck, +50 max mana',
    traitText: 'Falling below 40% health grants Absorption II for 10s (85s CD); nearby undead summons gain Strength I.',
    modifiers: [
      { attr: 'minecraft:generic.armor', amount: 4, op: 'ADD_VALUE' },
      { attr: 'minecraft:generic.luck', amount: 1.5, op: 'ADD_VALUE' },
      { attr: 'irons_spellbooks:max_mana', amount: 50, op: 'ADD_VALUE' },
      { attr: 'ars_nouveau:ars_nouveau.perk.max_mana', amount: 50, op: 'ADD_VALUE' },
    ],
  },
}

// Retired Crests kept registered so existing worlds load cleanly without missing-item errors.
global.VYX_LEGACY_CRESTS = {
  hearthwitch: 'Hearth Witch',
  lichregent: 'Lich Regent',
  railmagnate: 'Rail Magnate',
}

global.VYX_CREST_HOOKS = {
  onDimChange: null,
  onRoll: null,
  tickPlayer: null,
  handleUse: null,
  syncModifiers: null,
  getHarmonyLevel: null,
}

StartupEvents.registry('item', event => {
  var specBuffs = global.VYX_SPEC_BUFFS
  var slugs = Object.keys(global.VYX_CRESTS)
  for (var i = 0; i < slugs.length; i++) {
    var slug = slugs[i]
    var c = global.VYX_CRESTS[slug]
    var p1 = specBuffs[c.parents[0]] ? specBuffs[c.parents[0]].title : c.parents[0]
    var p2 = specBuffs[c.parents[1]] ? specBuffs[c.parents[1]].title : c.parents[1]
    var p3 = specBuffs[c.parents[2]] ? specBuffs[c.parents[2]].title : c.parents[2]
    var schoolName = c.school.charAt(0).toUpperCase() + c.school.slice(1)
    var slotHeader = c.isPure
      ? '§6[Slot 2 · Pure Path Master Apex]'
      : '§e[Slot 2 · Apex Specialization]'

    var builder = event.create('vyx:crest_' + slug)
      .displayName('Crest of the ' + c.title)
      .rarity('epic')
      .maxStackSize(1)
      .fireResistant(true)
      .tooltip(slotHeader)
      .tooltip('§7Joins: ' + p1 + ' + ' + p2 + ' + ' + p3)
      .tooltip('§7' + c.playStyle)
      .tooltip('§bAlways-On: ' + c.bonusText)
      .tooltip('§6Trait: ' + c.traitText)
      .tooltip('§d+15% Resonance damage with ' + schoolName)
      .tooltip('§8Right-click to attune • Shift+Right-click to clear')

    if (c.isPure) builder.glow(true)
  }

  // Retired legacy crests — load-safe, not attunable.
  var legacySlugs = Object.keys(global.VYX_LEGACY_CRESTS)
  for (var li = 0; li < legacySlugs.length; li++) {
    var lSlug = legacySlugs[li]
    event.create('vyx:crest_' + lSlug)
      .displayName('Crest of the ' + global.VYX_LEGACY_CRESTS[lSlug] + ' (Legacy)')
      .rarity('rare')
      .maxStackSize(1)
      .fireResistant(true)
      .tooltip('§8[Legacy · Retired Crest]')
      .tooltip('§7Kept for compatibility with older saves.')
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
  console.warn('[Vyx Crests] PlayerChangedDimensionEvent hook unavailable: ' + e)
}

// Combat Roll's register() takes a generic type, so a bare function would be stored as-is and crash on the first roll.
// Java.cast wraps it in the real interface. A warning only: an error here would stop the game from loading.
try {
  var VyxCrestRollListener = Java.loadClass('net.combat_roll.api.event.ServerSideRollEvents$PlayerStartRolling')
  Java.loadClass('net.combat_roll.api.event.ServerSideRollEvents').PLAYER_START_ROLLING.register(
    Java.cast(VyxCrestRollListener, function (rollPlayer, velocity) {
      if (global.VYX_CREST_HOOKS && global.VYX_CREST_HOOKS.onRoll) global.VYX_CREST_HOOKS.onRoll(rollPlayer)
    }))
} catch (e) {
  console.warn('[Vyx Crests] Combat Roll hook unavailable: ' + e)
}
