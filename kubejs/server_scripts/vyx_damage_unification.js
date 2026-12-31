// Vyx-Craft Cross-Mod Magic Unification & Unified Incoming-Damage Pipeline (NeoForge 1.21.1 · KubeJS 7)
// Owns the single incoming-damage pipeline, called at LOWEST priority from startup vyx_combat_lib.js,
// so other mods can no longer overwrite the result. Order:
//   1. Magic unification bonus (this file)
//   2. Ranged weapon scaling bonus (vyx_ranged_scaling.js via global.vyxCombatHooks.rangedBonus)
//   3. Boss party-scaling lock on fight start (vyx_boss_scaling.js via global.vyxCombatHooks.partyLock)
//   4. Boss single-hit cap as fraction of EFFECTIVE max HP (global.vyxCapBossHit)
//   5. Boss overflow divisor (`vyx_overflow`) applied exactly once (kill/void exempt)

let VyxAccessoriesCap = null
try {
  VyxAccessoriesCap = Java.loadClass('io.wispforest.accessories.api.AccessoriesCapability')
} catch (e) {
  console.error('[Vyx DamageUnification] AccessoriesCapability unavailable: ' + e)
}

let vyxDmgLogOnce = false
function vyxDmgErr(msg, e) {
  if (!vyxDmgLogOnce) {
    vyxDmgLogOnce = true
    console.error('[Vyx DamageUnification] ' + msg + ': ' + e)
  }
}

// Classifies magic/spell damage sources into { system, school } or null if non-magic.
function vyxClassifyMagicDamage(typeId, source) {
  if (!typeId) return null

  if (typeId.indexOf('ars_nouveau:') === 0) {
    if (typeId === 'ars_nouveau:sourceberry_bush') return null
    let school = 'arcane'
    if (typeId === 'ars_nouveau:flare') school = 'fire'
    else if (typeId === 'ars_nouveau:frost') school = 'frost'
    return { system: 'ars_nouveau', school: school }
  }

  if (typeId.indexOf('irons_spellbooks:') === 0) {
    if (typeId === 'irons_spellbooks:heartstop') return null
    let school = 'arcane'
    if (typeId.indexOf('fire') >= 0) school = 'fire'
    else if (typeId.indexOf('ice') >= 0) school = 'frost'
    else if (typeId.indexOf('lightning') >= 0) school = 'lightning'
    else if (typeId.indexOf('blood') >= 0) school = 'blood'
    else if (typeId.indexOf('eldritch') >= 0) school = 'soul'
    else if (typeId.indexOf('holy') >= 0) school = 'holy'
    else if (typeId.indexOf('nature') >= 0 || typeId.indexOf('poison') >= 0) school = 'nature'
    return { system: 'irons', school: school }
  }

  if (typeId.indexOf('cataclysm_spellbooks:') === 0) {
    return { system: 'irons', school: 'soul' }
  }

  if (typeId.indexOf('goety:') === 0) {
    if (
      typeId === 'goety:sword' ||
      typeId === 'goety:summon' ||
      typeId === 'goety:dismissed' ||
      typeId === 'goety:death' ||
      typeId === 'goety:loot_explode' ||
      typeId === 'goety:loot_explode_owned'
    ) {
      return null
    }
    let school = 'arcane'
    if (
      typeId === 'goety:fire_breath' ||
      typeId === 'goety:hellfire' ||
      typeId === 'goety:indirect_hellfire' ||
      typeId === 'goety:magic_fire' ||
      typeId === 'goety:magic_fireball' ||
      typeId === 'goety:no_owner_magic_fireball' ||
      typeId === 'goety:boiling'
    ) {
      school = 'fire'
    } else if (
      typeId === 'goety:frost_breath' ||
      typeId === 'goety:ice_bouquet' ||
      typeId === 'goety:ice_spike' ||
      typeId === 'goety:direct_freeze' ||
      typeId === 'goety:indirect_freeze' ||
      typeId === 'goety:direct_drench' ||
      typeId === 'goety:indirect_drench' ||
      typeId === 'goety:drench' ||
      typeId === 'goety:bubble_stream'
    ) {
      school = 'frost'
    } else if (
      typeId === 'goety:shock' ||
      typeId === 'goety:direct_shock' ||
      typeId === 'goety:indirect_shock' ||
      typeId === 'goety:lightning'
    ) {
      school = 'lightning'
    } else if (
      typeId === 'goety:soul' ||
      typeId === 'goety:indirect_soul' ||
      typeId === 'goety:soul_burn' ||
      typeId === 'goety:soul_leech' ||
      typeId === 'goety:phobia' ||
      typeId === 'goety:doom' ||
      typeId === 'goety:voided' ||
      typeId === 'goety:choke' ||
      typeId === 'goety:rage'
    ) {
      school = 'soul'
    } else if (typeId === 'goety:life_leech') {
      school = 'blood'
    } else if (
      typeId === 'goety:rot' ||
      typeId === 'goety:venom' ||
      typeId === 'goety:acid' ||
      typeId === 'goety:swarm'
    ) {
      school = 'nature'
    }
    return { system: 'goety', school: school }
  }

  if (typeId.indexOf('astralsorcery:') === 0) {
    return { system: 'astralsorcery', school: 'arcane' }
  }

  if (typeId.indexOf('hexerei:') === 0) {
    return { system: 'hexerei', school: 'arcane' }
  }

  if (typeId.indexOf('vampirism:') === 0) {
    if (typeId === 'vampirism:holy_water') {
      return { system: 'vampirism', school: 'holy' }
    }
    return null
  }

  if (typeId === 'divinerpg:arcana') {
    return { system: 'divinerpg', school: 'arcane' }
  }

  if (typeId.indexOf('malum:') === 0) {
    if (
      typeId === 'malum:scythe_melee' ||
      typeId === 'malum:hidden_blade_physical_counter' ||
      typeId === 'malum:sundering_anchor_physical_combo'
    ) {
      return null
    }
    return { system: 'malum', school: 'soul' }
  }

  if (typeId.indexOf('thaumaturge:') === 0) {
    let school = 'arcane'
    if (typeId === 'thaumaturge:focus_fire') school = 'fire'
    else if (typeId === 'thaumaturge:focus_frost') school = 'frost'
    else if (typeId === 'thaumaturge:eldritch_spell' || typeId === 'thaumaturge:taint' || typeId === 'thaumaturge:tentacle') school = 'soul'
    return { system: 'thaumaturge', school: school }
  }

  if (typeId.indexOf('evilcraft:') === 0) {
    if (typeId === 'evilcraft:vengeance_beam' || typeId === 'evilcraft:distorted' || typeId === 'evilcraft:paling') {
      return { system: 'evilcraft', school: 'soul' }
    }
    if (typeId === 'evilcraft:spiked') {
      return { system: 'evilcraft', school: 'blood' }
    }
    return null
  }

  if (typeId.indexOf('neovitae:') === 0) {
    if (typeId === 'neovitae:self_sacrifice') return null
    if (typeId === 'neovitae:ritual' || typeId === 'neovitae:sacrifice' || typeId === 'neovitae:spikes') {
      return { system: 'neovitae', school: 'blood' }
    }
    return null
  }

  // Player-dealt types the hand list used to miss entirely (ids verified in the live damage_type registry).
  // Mob-caused hits never reach the bridge: the pipeline only calls these hooks for player attackers.
  if (typeId.indexOf('spell_power:') === 0) {
    let spSchool = 'arcane'
    if (typeId === 'spell_power:fire') spSchool = 'fire'
    else if (typeId === 'spell_power:frost') spSchool = 'frost'
    else if (typeId === 'spell_power:lightning') spSchool = 'lightning'
    else if (typeId === 'spell_power:soul') spSchool = 'soul'
    else if (typeId === 'spell_power:healing') spSchool = 'holy'
    return { system: 'spell_power', school: spSchool }
  }

  if (typeId.indexOf('apothic_attributes:') === 0) {
    if (typeId === 'apothic_attributes:fire_damage' || typeId === 'apothic_attributes:detonation') {
      return { system: 'apotheosis', school: 'fire' }
    }
    if (typeId === 'apothic_attributes:cold_damage') {
      return { system: 'apotheosis', school: 'frost' }
    }
    if (typeId === 'apothic_attributes:bleeding') {
      return { system: 'apotheosis', school: 'blood' }
    }
    return null
  }

  if (typeId === 'apotheosis:psychic') return { system: 'apotheosis', school: 'arcane' }
  if (typeId === 'apothic_enchanting:corrupted') return { system: 'apotheosis', school: 'soul' }

  if (typeId.indexOf('iceandfire:') === 0) {
    if (typeId === 'iceandfire:dragon_fire') return { system: 'iceandfire', school: 'fire' }
    if (typeId === 'iceandfire:dragon_ice') return { system: 'iceandfire', school: 'frost' }
    if (typeId === 'iceandfire:dragon_lightning') return { system: 'iceandfire', school: 'lightning' }
    return null
  }

  if (typeId.indexOf('cataclysm:') === 0) {
    if (typeId === 'cataclysm:flame_strike') return { system: 'cataclysm', school: 'fire' }
    if (typeId === 'cataclysm:lightning' || typeId === 'cataclysm:storm_bringer') {
      return { system: 'cataclysm', school: 'lightning' }
    }
    if (
      typeId === 'cataclysm:abyssal_burn' ||
      typeId === 'cataclysm:maledictio' ||
      typeId === 'cataclysm:maledictio_anima' ||
      typeId === 'cataclysm:maledictio_magicae' ||
      typeId === 'cataclysm:maledictio_sagitta'
    ) {
      return { system: 'cataclysm', school: 'soul' }
    }
    // Lasers, EMP and shredder are machines, not spells: spell power must not raise them.
    return null
  }

  if (typeId === 'minecraft:fireball' || typeId === 'minecraft:unattributed_fireball') {
    return { system: 'generic_magic', school: 'fire' }
  }
  if (typeId === 'minecraft:wither_skull') {
    return { system: 'generic_magic', school: 'soul' }
  }

  if (
    typeId === 'minecraft:magic' ||
    typeId === 'minecraft:indirect_magic' ||
    typeId === 'minecraft:sonic_boom' ||
    typeId === 'magic' ||
    typeId === 'indirectmagic' ||
    typeId === 'sonic_boom'
  ) {
    // Vampirism Dark Blood Projectile action deals minecraft:indirect_magic from vampirism:dark_blood_projectile
    if (source && source.immediate && String(source.immediate.type) === 'vampirism:dark_blood_projectile') {
      return { system: 'vampirism', school: 'soul' }
    }
    return { system: 'generic_magic', school: 'arcane' }
  }

  return null
}

function vyxAttrValue(player, attrId, fallback) {
  let attr = player.getAttribute(attrId)
  if (attr) {
    let v = Number(attr.getValue())
    return isFinite(v) ? v : fallback
  }
  return fallback
}

// Servant and minion spells often carry the owner as the causing player while the projectile
// belongs to the servant. Those hits already scale with the owner inside their own mod, so the
// player bridge must not pay out a second time. A projectile with no owner (cannons, traps) passes.
function vyxIsPlayerOwnedSource(source, attacker) {
  let direct = source.immediate
  if (!direct || direct === attacker) return true
  try {
    let owner = typeof direct.getOwner === 'function' ? direct.getOwner() : null
    if (owner && owner !== attacker) return false
  } catch (e) {
    vyxDmgErr('ownerCheck', e)
  }
  return true
}

function vyxAttrExcessRatio(player, attrId) {
  let attr = player.getAttribute(attrId)
  if (!attr) return 0.0
  let base = Number(attr.getBaseValue())
  let val = Number(attr.getValue())
  if (val <= base) return 0.0
  return (val - base) / Math.max(1.0, base)
}

function vyxSpellBookTierMult(player) {
  let best = 1.0
  let checkItem = function (stack) {
    if (!stack || stack.isEmpty()) return
    let id = String(stack.id)
    if (id === 'ars_nouveau:archmage_spell_book' || id === 'ars_nouveau:creative_spell_book') {
      if (best < 1.55) best = 1.55
    } else if (id === 'ars_nouveau:apprentice_spell_book') {
      if (best < 1.25) best = 1.25
    }
  }

  checkItem(player.mainHandItem)
  checkItem(player.offHandItem)
  if (best >= 1.55) return best

  if (VyxAccessoriesCap) {
    try {
      let opt = VyxAccessoriesCap.getOptionally(player)
      if (opt && opt.isPresent()) {
        let equipped = opt.get().getAllEquipped()
        for (let i = 0; i < equipped.size(); i++) {
          let ref = equipped.get(i)
          if (ref) checkItem(ref.stack())
          if (best >= 1.55) return best
        }
      }
    } catch (e) {
      vyxDmgErr('accessoriesCheck', e)
    }
  }

  let inv = player.inventory
  if (inv) {
    for (let slot = 0; slot < 9; slot++) {
      checkItem(inv.getItem(slot))
      if (best >= 1.55) return best
    }
  }

  return best
}

function vyxComputeJewelryBonus(player, school) {
  let generic = vyxAttrExcessRatio(player, 'spell_power:generic')
  let arcane = vyxAttrExcessRatio(player, 'spell_power:arcane')
  let fire = vyxAttrExcessRatio(player, 'spell_power:fire')
  let frost = vyxAttrExcessRatio(player, 'spell_power:frost')
  let lightning = vyxAttrExcessRatio(player, 'spell_power:lightning')
  let soul = vyxAttrExcessRatio(player, 'spell_power:soul')

  let bonus = generic
  if (school === 'fire') {
    bonus += fire + arcane * 0.50
  } else if (school === 'frost') {
    bonus += frost + arcane * 0.50
  } else if (school === 'lightning') {
    bonus += lightning + arcane * 0.50
  } else if (school === 'soul') {
    bonus += soul + arcane * 0.50
  } else {
    let bestElem = Math.max(fire, frost, lightning, soul)
    bonus += arcane + bestElem * 0.70
  }

  return Math.min(Math.max(0.0, bonus), 0.45)
}

global.vyxCombatHooks.magicBonus = function (target, source, attacker, dmg) {
  let typeId = global.vyxGetDamageTypeId(source)
  let magic = vyxClassifyMagicDamage(typeId, source)
  if (!magic) return dmg

  let mult = 1.0
  let flatBonus = 0.0

  // a) Jewelry (spell_power:*) bridge -> all magic mods (soft-capped at +45%)
  mult += vyxComputeJewelryBonus(attacker, magic.school)

  // b) Iron's Spellbooks spell_power attribute
  let isbPower = vyxAttrValue(attacker, 'irons_spellbooks:spell_power', 1.0)
  let isbExcess = Math.max(0.0, isbPower - 1.0)

  // c) Ars Nouveau Spell Book tier scaling + 50% Iron's spell_power bridge
  if (magic.system === 'ars_nouveau') {
    let bookMult = vyxSpellBookTierMult(attacker)
    mult = mult * bookMult
    mult += Math.min(isbExcess * 0.50, 0.50)
  } else if (magic.system !== 'irons') {
    mult += Math.min(isbExcess * 0.35, 0.40)
  }

  // d) Sibling Magic Cross-Bridging (35% cross-pollination)
  let tickScale = Math.min(1.0, dmg / 4.0)

  if (magic.system !== 'ars_nouveau') {
    let arsPerkDmg = vyxAttrValue(attacker, 'ars_nouveau:ars_nouveau.perk.spell_damage', 0.0)
    if (arsPerkDmg > 0) {
      flatBonus += Math.min(arsPerkDmg * 0.35, 8.0) * tickScale
    }
  }

  if (magic.system !== 'malum') {
    let lodestoneMagicDmg = vyxAttrValue(attacker, 'lodestone:magic_damage', 0.0)
    if (lodestoneMagicDmg > 0) {
      flatBonus += Math.min(lodestoneMagicDmg * 0.35, 8.0) * tickScale
    }
    let lodestoneProf = vyxAttrValue(attacker, 'lodestone:magic_proficiency', 1.0)
    if (lodestoneProf > 1.0) {
      mult += Math.min((lodestoneProf - 1.0) * 0.35, 0.35)
    }
  }

  if (mult > 2.35) mult = 2.35
  let bridged = dmg * mult + flatBonus
  return isFinite(bridged) ? bridged : dmg
}

// Single unified pipeline for magic, ranged, party scaling, hit caps, and HP overflow.
global.vyxCombatHooks.magicTypes = {}
global.vyxCombatHooks.pipeline = function (event) {
  try {
    let target = event.getEntity()
    let source = event.getSource()
    if (!target || !source) return

    let origDmg = Number(event.getNewDamage())
    if (!origDmg || origDmg <= 0) return

    // Kill commands & void damage bypass caps and overflow completely.
    if (global.vyxIsBypassDamage(source)) return

    let attacker = source.player
    let hooks = global.vyxCombatHooks
    let dmg = origDmg

    // Resonance reactions are built from a hit that already has these bonuses.
    // Player targets (PvP) never get the bridge, and neither do servants casting through their owner.
    if (attacker && !target.isPlayer() && !hooks.inResonance && vyxIsPlayerOwnedSource(source, attacker)) {
      if (hooks.magicBonus) {
        dmg = hooks.magicBonus(target, source, attacker, dmg)
      }
      if (hooks.rangedBonus) {
        dmg = hooks.rangedBonus(target, source, attacker, dmg)
      }
    }

    // Ascendants inherit weak native projectiles (arrows, spit) from their base mob: lift them to 60% of the boss's own attack.
    if (target.isPlayer() && source.immediate && source.actual && source.immediate !== source.actual &&
        source.actual.persistentData.getBoolean('vyx_ascendant')) {
      let raw = Number(event.getOriginalDamage())
      let floor = 0.6 * vyxAttrValue(source.actual, 'minecraft:generic.attack_damage', 0.0)
      if (isFinite(raw) && raw > 0 && raw < floor) dmg = dmg * (floor / raw)
    }

    // Ascendants reuse ordinary mob types, so they are recognised by their flag, not the registry.
    let isAscendant = target.persistentData.getBoolean('vyx_ascendant')
    if (isAscendant || (global.vyxGetBossDef(target) && !vyxIsPetOrCorpse(target))) {
      if (hooks.partyLock && !isAscendant) {
        hooks.partyLock(target, source, attacker)
      }
      if (hooks.ascendantShield) dmg = hooks.ascendantShield(target, dmg)
      dmg = global.vyxCapBossHit(target, dmg, attacker, source)
      // Legacy fallback: old saved mobs with vyx_overflow > 1.0 keep their effective HP.
      // Creative hits skip it, matching the hit cap exemption above.
      let attackerCreative = attacker && typeof attacker.isCreative === 'function' && attacker.isCreative()
      let overflow = global.vyxGetEffectiveOverflow(target)
      if (overflow > 1.0 && !attackerCreative) {
        dmg = dmg / overflow
      }
    }

    if (dmg !== origDmg) {
      if (!isFinite(dmg) || dmg < 0) dmg = origDmg
      event.setNewDamage(dmg)
    }
  } catch (e) {
    vyxDmgErr('pipeline', e)
  }
}
