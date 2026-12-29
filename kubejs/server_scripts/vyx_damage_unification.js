// Vyx-Craft Cross-Mod Magic Unification & Boss Single-Hit Cap (NeoForge 1.21.1 · KubeJS 7)
// All attribute IDs & damage types verified directly against installed mod JARs:
//   - irons_spellbooks:spell_power (default 1.0)
//   - ars_nouveau:ars_nouveau.perk.spell_damage (default 0.0, flat perk damage)
//   - lodestone:magic_damage (default 0.0, Malum/Lodestone flat magic damage)
//   - lodestone:magic_proficiency (default 1.0, Malum/Lodestone magic multiplier)
//   - spell_power:generic (default 100.0), spell_power:fire/frost/arcane/lightning/soul (default 1.0)
//
// Features:
//   1. Bridges Jewelry (spell_power:*) attributes onto Iron's Spellbooks, Ars Nouveau,
//      Malum, Thaumaturge, EvilCraft, and Neo Vitae spells (soft-capped at +45%).
//   2. Scales Ars Nouveau spells by held/hotbar/Accessories Spell Book tier
//      (Novice 1.0x, Apprentice 1.25x, Archmage 1.55x) + bridges 50% of excess
//      irons_spellbooks:spell_power above 1.0 so Ars Nouveau stays competitive at T3-T5.
//   3. Bridges 35% of ars_nouveau.perk.spell_damage and lodestone:magic_damage /
//      lodestone:magic_proficiency across sibling magic systems.
//   4. Applies a gentle per-hit damage cap ONLY on Tier 3-5 bosses (T3 20%, T4 15%,
//      T5 12% of max HP; Chaos Guardian excluded) to prevent 1-shot exploits.

let VyxAccessoriesCap = null
try {
  VyxAccessoriesCap = Java.loadClass('io.wispforest.accessories.api.AccessoriesCapability')
} catch (e) {}

// Boss single-hit caps (fraction of boss max HP per single hit).
// Chaos Guardian (draconicevolution:draconic_guardian) is intentionally excluded due to
// its own crystal/shield mechanics.
const VYX_BOSS_HIT_CAP = {
  // Tier 3 Bosses: max 20% max HP per single hit
  'undergarden:forgotten_guardian': 0.20,
  'eternal_starlight:starlight_golem': 0.20,
  'eternal_starlight:lunar_monstrosity': 0.20,
  'eternal_starlight:permafrost': 0.20,
  'bosses_of_mass_destruction:gauntlet': 0.20,
  'block_factorys_bosses:underworld_knight': 0.20,
  'block_factorys_bosses:infernal_dragon': 0.20,
  'darkdoppelganger:dark_doppelganger': 0.20,
  'legendary_monsters:withered_abomination': 0.20,
  'legendary_monsters:lava_eater': 0.20,
  'legendary_monsters:shulker_mimic': 0.20,
  'cataclysm:ancient_remnant': 0.20,
  'cataclysm:maledictus': 0.20,
  'cataclysm:the_leviathan': 0.20,
  'cataclysm:scylla': 0.20,
  'minecraft:wither': 0.20,
  'iceandfire:fire_dragon': 0.20,
  'iceandfire:ice_dragon': 0.20,
  'iceandfire:lightning_dragon': 0.20,

  // Tier 4 Bosses: max 15% max HP per single hit
  'minecraft:warden': 0.15,
  'minecraft:ender_dragon': 0.15,
  'bosses_of_mass_destruction:obsidilith': 0.15,
  'cataclysm:the_harbinger': 0.15,
  'legendary_monsters:the_obliterator': 0.15,
  'legendary_monsters:endersent': 0.15,

  // Tier 5 Bosses: max 12% max HP per single hit
  'cataclysm:ignis': 0.12,
  'cataclysm:ender_guardian': 0.12,
  'stellaris:cheese_boss': 0.12,
}

// Shared helper also called by vyx_ranged_scaling.js so ranged scaling cannot bypass boss caps.
global.vyxCapBossHit = function (target, damage, attacker, source) {
  try {
    if (!target || !target.isLiving()) return damage
    if (attacker && attacker.isCreative()) return damage
    if (source) {
      let msg = String(source.getMsgId() || '')
      if (msg === 'outOfWorld' || msg === 'genericKill') return damage
    }
    let ratio = VYX_BOSS_HIT_CAP[String(target.type)]
    if (!ratio) return damage
    let maxHp = Number(target.getMaxHealth())
    if (!maxHp || maxHp <= 0) return damage
    let cap = Math.max(15.0, maxHp * ratio)
    return damage > cap ? cap : damage
  } catch (e) {
    return damage
  }
}

function vyxGetDamageTypeId(source) {
  try {
    let holder = source.typeHolder()
    if (holder) {
      let keyOpt = holder.unwrapKey()
      if (keyOpt && keyOpt.isPresent()) {
        return String(keyOpt.get().location()).toLowerCase()
      }
    }
  } catch (e) {}
  try {
    return String(source.getMsgId() || '').toLowerCase()
  } catch (e) {
    return ''
  }
}

// Classifies magic/spell damage sources into { system, school } or null if non-magic.
function vyxClassifyMagicDamage(typeId) {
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
    else if (typeId.indexOf('blood') >= 0 || typeId.indexOf('eldritch') >= 0) school = 'soul'
    return { system: 'irons', school: school }
  }

  if (typeId.indexOf('cataclysm_spellbooks:') === 0) {
    return { system: 'irons', school: 'soul' }
  }

  if (typeId.indexOf('malum:') === 0) {
    // Skip purely physical Malum melee hits; unify all spirit/voodoo/magic/scythe-art damage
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
    else if (typeId === 'thaumaturge:eldritch_spell' || typeId === 'thaumaturge:taint') school = 'soul'
    return { system: 'thaumaturge', school: school }
  }

  if (typeId.indexOf('evilcraft:') === 0) {
    if (typeId === 'evilcraft:vengeance_beam' || typeId === 'evilcraft:distorted' || typeId === 'evilcraft:paling') {
      return { system: 'evilcraft', school: 'soul' }
    }
    return null
  }

  if (typeId.indexOf('neovitae:') === 0) {
    // Never scale self_sacrifice (Blood Altar self-damage)
    if (typeId === 'neovitae:self_sacrifice') return null
    if (typeId === 'neovitae:ritual' || typeId === 'neovitae:sacrifice') {
      return { system: 'neovitae', school: 'soul' }
    }
    return null
  }

  if (
    typeId === 'minecraft:magic' ||
    typeId === 'minecraft:indirect_magic' ||
    typeId === 'minecraft:sonic_boom' ||
    typeId === 'magic' ||
    typeId === 'indirectmagic' ||
    typeId === 'sonic_boom'
  ) {
    return { system: 'generic_magic', school: 'arcane' }
  }

  return null
}

function vyxAttrValue(player, attrId, fallback) {
  try {
    let attr = player.getAttribute(attrId)
    if (attr) return Number(attr.getValue())
  } catch (e) {}
  return fallback
}

// Returns fractional bonus above base value (works identically for base 1.0 or base 100.0).
function vyxAttrExcessRatio(player, attrId) {
  try {
    let attr = player.getAttribute(attrId)
    if (!attr) return 0.0
    let base = Number(attr.getBaseValue())
    let val = Number(attr.getValue())
    if (val <= base) return 0.0
    return (val - base) / Math.max(1.0, base)
  } catch (e) {
    return 0.0
  }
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

  // Check Accessories/Curios slots (via Accessories API)
  try {
    if (VyxAccessoriesCap) {
      let opt = VyxAccessoriesCap.getOptionally(player)
      if (opt && opt.isPresent()) {
        let equipped = opt.get().getAllEquipped()
        for (let i = 0; i < equipped.size(); i++) {
          let ref = equipped.get(i)
          if (ref) checkItem(ref.stack())
          if (best >= 1.55) return best
        }
      }
    }
  } catch (e) {}

  // Check hotbar slots (0-8) in case player cast via spell-casting tool/wand with book on bar
  try {
    let inv = player.inventory
    if (inv) {
      for (let slot = 0; slot < 9; slot++) {
        checkItem(inv.getStackInSlot(slot))
        if (best >= 1.55) return best
      }
    }
  } catch (e) {}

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

  // Balanced soft cap at +45% cross-mod bonus from Jewelry spell_power attributes
  return Math.min(Math.max(0.0, bonus), 0.45)
}

EntityEvents.beforeHurt(event => {
  try {
    let target = event.entity
    if (!target || !target.isLiving()) return
    let source = event.source
    if (!source) return

    let attacker = source.player
    let dmg = Number(event.damage)
    if (!dmg || dmg <= 0) return

    // 1. Cross-Mod Magic & Spell Power Unification (player attacking non-player only)
    if (attacker && !target.isPlayer()) {
      let typeId = vyxGetDamageTypeId(source)
      let magic = vyxClassifyMagicDamage(typeId)

      if (magic) {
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
          // Bridge 35% of Iron's spell_power onto Malum, Thaumaturge, EvilCraft, NeoVitae, generic magic
          mult += Math.min(isbExcess * 0.35, 0.40)
        }

        // d) Sibling Magic Cross-Bridging (35% cross-pollination)
        // Scale flat bonus smoothly down on rapid sub-4.0 DoT ticks so beams/fields don't explode.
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

        // Overall cross-mod magic multiplier sanity cap
        if (mult > 2.35) mult = 2.35
        dmg = dmg * mult + flatBonus
      }
    }

    // 2. Gentle Tier 3-5 Boss Single-Hit Cap (prevents 1-shot exploits from any source)
    dmg = global.vyxCapBossHit(target, dmg, attacker, source)

    if (dmg !== event.damage) {
      event.setDamage(dmg)
    }
  } catch (e) {
    // Never interrupt entity damage ticking
  }
})
