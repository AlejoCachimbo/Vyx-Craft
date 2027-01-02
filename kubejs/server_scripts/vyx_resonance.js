// Vyx-Craft Elemental Resonance System (NeoForge 1.21.1 · KubeJS 7)
// Reads global.VYX_RESONANCE from startup_scripts/vyx_resonance_data.js.
// Hooks EntityEvents.afterHurt (never adds a second beforeHurt handler).
// Zero per-tick work: marks and cooldowns expire lazily via server tick timestamps.

var VyxResAABB = Java.loadClass('net.minecraft.world.phys.AABB')
var VyxResRL = Java.loadClass('net.minecraft.resources.ResourceLocation')
var VyxResAttrMod = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier')
var VyxResAttrOp = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier$Operation')
var VyxResSoundSource = Java.loadClass('net.minecraft.sounds.SoundSource')
var VyxResBuiltInReg = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
var VyxResEnemy = Java.loadClass('net.minecraft.world.entity.monster.Enemy')
var VyxResFakePlayer = null
var VyxResEnergyCap = null
var VyxResIronsMagic = null
var VyxResSyncMana = null
var VyxResPacketDist = null
var VyxResArsCap = null
var VyxResThaumAura = null
var VyxResAccessories = null

try { VyxResFakePlayer = Java.loadClass('net.neoforged.neoforge.common.util.FakePlayer') } catch (e) { console.error('[Vyx Resonance] load FakePlayer: ' + e) }
try { VyxResEnergyCap = Java.loadClass('net.neoforged.neoforge.capabilities.Capabilities$EnergyStorage').ITEM } catch (e) { console.error('[Vyx Resonance] load EnergyStorage: ' + e) }
try {
  VyxResIronsMagic = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
  VyxResSyncMana = Java.loadClass('io.redspace.ironsspellbooks.network.SyncManaPacket')
  VyxResPacketDist = Java.loadClass('net.neoforged.neoforge.network.PacketDistributor')
} catch (e) { console.error('[Vyx Resonance] load IronsMagic classes: ' + e) }
try { VyxResArsCap = Java.loadClass('com.hollingsworth.arsnouveau.setup.registry.CapabilityRegistry') } catch (e) { console.error('[Vyx Resonance] load ArsCap: ' + e) }
try { VyxResThaumAura = Java.loadClass('com.leclowndu93150.thaumaturge.api.aura.AuraHelper') } catch (e) { console.error('[Vyx Resonance] load ThaumAura: ' + e) }
try { VyxResAccessories = Java.loadClass('io.wispforest.accessories.api.AccessoriesCapability') } catch (e) { console.error('[Vyx Resonance] load Accessories: ' + e) }

var VYX_RES_ARMOR_MOD_ID = VyxResRL.fromNamespaceAndPath('vyx', 'thermal_shock')
var vyxResMarks = new Map()      // entityUuid -> { school, family, playerUuid, expiresAt }
var vyxResCooldowns = new Map()  // entityUuid -> readyAtTick
var vyxResArmorExpiry = new Map() // entityUuid -> expiresAtTick
var vyxResInReaction = false
var vyxResErrContexts = {}

function vyxResErr(ctx, err) {
  if (!vyxResErrContexts[ctx]) {
    vyxResErrContexts[ctx] = true
    console.error('[Vyx Resonance] ' + ctx + ': ' + err)
  }
}

function vyxResIsFake(player) {
  return !!(VyxResFakePlayer && player instanceof VyxResFakePlayer)
}

// Area effects only touch things that are actually hostile: never villagers, colonists, pets, servants, minions or livestock.
function vyxResIsHostile(mob) {
  if (!mob || !mob.isLiving() || mob.isPlayer() || !mob.isAlive()) return false
  if (global.vyxIsPlayerServantOrPet(mob)) return false
  if (mob instanceof VyxResEnemy || vyxResIsBoss(mob)) return true
  let tgt = vyxTargetOf(mob)
  return !!(tgt && tgt.isPlayer())
}

function vyxResIsBoss(entity) {
  if (!entity) return false
  if (entity.persistentData && entity.persistentData.getBoolean('vyx_ascendant')) return true
  return !!global.vyxGetBossDef(entity)
}

function vyxResTargetTier(entity) {
  if (!entity) return 1
  if (entity.persistentData && entity.persistentData.getBoolean('vyx_ascendant')) {
    var asc = (global.VYX_ASCENDANTS || {})[String(entity.persistentData.getString('vyx_asc_id'))]
    return asc ? Math.max(1, Math.min(5, Number(asc.tier || 3))) : 3
  }
  var boss = global.vyxGetBossDef(entity)
  if (boss) return Math.max(1, Math.min(5, Number(boss.tier || 1)))
  return 1
}

function vyxResClassifyHit(source, attacker) {
  var cfg = global.VYX_RESONANCE
  if (!cfg) return null
  var tid = global.vyxGetDamageTypeId(source)
  if (!tid) return null

  var direct = cfg.DAMAGE_TYPES[tid]
  if (direct) return direct

  // Plain melee hits (vanilla, L2DamageTracker, L2Weaponry, Spartan Weaponry)
  var isMelee =
    tid === 'minecraft:player_attack' ||
    tid.indexOf('l2damagetracker:player_attack') === 0 ||
    tid.indexOf('l2weaponry:player_attack') === 0 ||
    tid === 'spartan_weaponry_unofficial:armor_piercing_melee'

  if (isMelee && attacker) {
    var held = attacker.mainHandItem
    if (held && !held.isEmpty()) {
      var itemId = String(held.id)
      var wep = cfg.WEAPON_ELEMENTS[itemId]
      if (wep) return wep

      // Heavy physical hit -> steel (detonates marks, never leaves one)
      var charge = 1.0
      try {
        if (typeof attacker.getAttackStrengthScale === 'function') {
          charge = Number(attacker.getAttackStrengthScale(0.5))
        }
      } catch (e) { vyxResErr('chargeScale', e) }
      var isFake = vyxResIsFake(attacker)
      if (isFake || charge >= 0.85) {
        var colon = itemId.indexOf(':')
        var fam = colon > 0 ? itemId.substring(0, colon) : 'vanilla'
        return { school: 'steel', family: fam }
      }
    }
  }

  return null
}

function vyxResMatchReaction(markSchool, hitSchool) {
  if (markSchool === hitSchool) return null
  var a = markSchool
  var b = hitSchool

  if ((a === 'fire' && b === 'frost') || (a === 'frost' && b === 'fire')) return 'thermal_shock'
  if ((a === 'lightning' && b === 'frost') || (a === 'frost' && b === 'lightning')) return 'superconduct'
  if ((a === 'fire' && b === 'nature') || (a === 'nature' && b === 'fire')) return 'wildfire'
  if ((a === 'soul' && b === 'holy') || (a === 'holy' && b === 'soul')) return 'judgement'
  if ((a === 'blood' && b === 'soul') || (a === 'soul' && b === 'blood')) return 'exsanguinate'
  if (b === 'steel') return 'shatter'
  if (a === 'tech' || b === 'tech') return 'overload'
  if (a === 'arcane' || b === 'arcane') return 'overcharge'
  return null
}

function vyxResPlaySound(level, x, y, z, soundId) {
  try {
    var rl = VyxResRL.tryParse(soundId)
    if (!rl) return
    var snd = VyxResBuiltInReg.SOUND_EVENT.get(rl)
    if (snd) {
      level.playSound(null, x, y, z, snd, VyxResSoundSource.PLAYERS, 0.85, 1.05)
    }
  } catch (e) {
    vyxResErr('playSound', e)
  }
}

function vyxResSendActionbar(player, text, colorHex, isDuo) {
  if (!player) return
  try {
    var label = isDuo ? ('✦ Duo ' + text + ' ✦') : text
    var comp = Component.literal(label).color(colorHex)
    player.displayClientMessage(comp, true)
  } catch (e) {
    vyxResErr('actionbar', e)
  }
}

function vyxResRefundMana(player, mult, rx) {
  if (!player) return
  var isFake = vyxResIsFake(player)

  // Iron's Spellbooks
  if (VyxResIronsMagic) {
    try {
      var md = VyxResIronsMagic.getPlayerMagicData(player)
      if (md) {
        var maxAttr = player.getAttribute('irons_spellbooks:max_mana')
        var maxMana = maxAttr ? Number(maxAttr.getValue()) : 100
        var cur = Number(md.getMana())
        if (cur < maxMana) {
          var add = Math.min(maxMana - cur, rx.ironsMana * mult)
          if (add > 0) {
            md.setMana(cur + add)
            if (!isFake && VyxResPacketDist && VyxResSyncMana) {
              try { VyxResPacketDist.sendToPlayer(player, new VyxResSyncMana(md)) } catch (se) { vyxResErr('syncMana', se) }
            }
          }
        }
      }
    } catch (e) {
      vyxResErr('ironsMana', e)
    }
  }

  // Ars Nouveau
  if (VyxResArsCap) {
    try {
      var cap = VyxResArsCap.getMana(player)
      if (cap) {
        var curArs = Number(cap.getCurrentMana())
        var maxArs = Number(cap.getMaxMana())
        if (curArs < maxArs) {
          cap.addMana(Math.min(maxArs - curArs, rx.arsMana * mult))
        }
      }
    } catch (e) {
      vyxResErr('arsMana', e)
    }
  }

  // Thaumaturge chunk vis refund (only if player carries a Thaumaturge item)
  if (VyxResThaumAura && player.level) {
    try {
      var hasThaum = false
      var mh = player.mainHandItem
      var oh = player.offHandItem
      if (mh && !mh.isEmpty() && String(mh.id).indexOf('thaumaturge:') === 0) hasThaum = true
      if (!hasThaum && oh && !oh.isEmpty() && String(oh.id).indexOf('thaumaturge:') === 0) hasThaum = true
      if (hasThaum) {
        VyxResThaumAura.addVis(player.level, player.blockPosition(), rx.thaumVis * mult)
      }
    } catch (e) {
      vyxResErr('thaumVis', e)
    }
  }
}

function vyxResChargeFE(player, budget) {
  if (!player || !VyxResEnergyCap || budget <= 0) return 0
  var remaining = Math.floor(budget)
  var totalAdded = 0

  var chargeStack = function (stack) {
    if (remaining <= 0 || !stack || stack.isEmpty()) return
    try {
      var cap = stack.getCapability(VyxResEnergyCap)
      if (cap && cap.canReceive()) {
        var added = Number(cap.receiveEnergy(remaining, false))
        if (added > 0) {
          remaining -= added
          totalAdded += added
        }
      }
    } catch (e) { vyxResErr('chargeStack', e) }
  }

  chargeStack(player.mainHandItem)
  chargeStack(player.offHandItem)
  try {
    var armor = player.armorSlots
    if (armor) {
      var it = armor.iterator()
      while (it.hasNext() && remaining > 0) chargeStack(it.next())
    }
  } catch (e) { vyxResErr('chargeArmorSlots', e) }

  if (remaining > 0 && VyxResAccessories) {
    try {
      var opt = VyxResAccessories.getOptionally(player)
      if (opt && opt.isPresent()) {
        var eq = opt.get().getAllEquipped()
        for (var i = 0; i < eq.size() && remaining > 0; i++) {
          var ref = eq.get(i)
          if (ref) chargeStack(ref.stack())
        }
      }
    } catch (e) { vyxResErr('chargeAccessories', e) }
  }

  return totalAdded
}

function vyxResDealMagicDamage(target, attacker, amount) {
  if (!target || !target.isAlive() || !(amount > 0) || !isFinite(amount)) return false
  var magicSrc = target.damageSources().indirectMagic(attacker, attacker)
  target.invulnerableTime = 0
  // Counter, not a flag: nested reaction damage (thorns chains) must not clear the outer guard early.
  global.vyxCombatHooks.inResonance = (Number(global.vyxCombatHooks.inResonance) || 0) + 1
  try {
    return target.attack(magicSrc, amount)
  } finally {
    global.vyxCombatHooks.inResonance = Math.max(0, (Number(global.vyxCombatHooks.inResonance) || 1) - 1)
  }
}

// The attuned Slot 2 buff (Apex Crest or Specialization Emblem) makes reactions with its favored school stronger.
function vyxResCrestMult(player, schoolA, schoolB) {
  try {
    var raw = player.persistentData ? String(player.persistentData.getString('vyx_crest') || '') : ''
    if (!raw) return 1.0
    var def = raw.indexOf('spec:') === 0
      ? (global.VYX_SPEC_BUFFS || {})[raw.substring(5)]
      : (global.VYX_CRESTS || {})[raw]
    if (def && (def.school === schoolA || def.school === schoolB)) return global.VYX_RESONANCE.CREST_BONUS_MULT
  } catch (e) {
    vyxResErr('crestMult', e)
  }
  return 1.0
}

function vyxResHarmonyLevel(player) {
  try {
    var hooks = global.VYX_CREST_HOOKS
    if (hooks && typeof hooks.getHarmonyLevel === 'function') {
      return Number(hooks.getHarmonyLevel(player) || 0)
    }
  } catch (e) {
    vyxResErr('harmonyLevel', e)
  }
  return 0
}

function vyxResHarmonyMult(harmonyLevel) {
  if (harmonyLevel === 2) return 1.20
  if (harmonyLevel === 1) return 1.10
  return 1.0
}

function vyxResTriggerReaction(reactionId, target, attacker, partner, triggerDmg, isDuo, nowTick, crestMult) {
  var cfg = global.VYX_RESONANCE
  var rx = cfg.REACTIONS[reactionId]
  if (!rx) return

  var level = target.level
  var server = level.server
  var tier = vyxResTargetTier(target)
  var isBoss = vyxResIsBoss(target)
  var duoMult = isDuo ? cfg.DUO_BONUS_MULT : 1.0
  var flat = rx.flat[tier - 1] || rx.flat[0]
  // Legacy compatibility: old saved mobs with vyx_overflow > 1.0 still divide incoming damage.
  var legacyOv = global.vyxGetEffectiveOverflow(target)
  var realHit = legacyOv > 1.0 ? triggerDmg * legacyOv : triggerDmg
  var baseDmg = (realHit * rx.pct + flat) * duoMult * (crestMult || 1.0)

  // Judgement bonus on undead
  if (reactionId === 'judgement') {
    var isUndead = false
    try {
      isUndead = (typeof target.isInvertedHealAndHarm === 'function' && target.isInvertedHealAndHarm()) ||
        target.hasTag('minecraft:undead')
    } catch (e) { vyxResErr('isUndead', e) }
    if (isUndead) baseDmg = baseDmg * rx.undeadMult
  }

  vyxResInReaction = true
  try {
    vyxResDealMagicDamage(target, attacker, baseDmg)

    var tx = Number(target.x)
    var ty = Number(target.y) + Number(target.bbHeight || 1.5) * 0.5
    var tz = Number(target.z)

    // Distinct particles + one sound
    level.spawnParticles(rx.particle, true, tx, ty, tz, 0.45, 0.45, 0.45, isDuo ? 22 : 14, 0.12)
    if (rx.particle2) {
      level.spawnParticles(rx.particle2, true, tx, ty, tz, 0.4, 0.4, 0.4, isDuo ? 14 : 8, 0.08)
    }
    vyxResPlaySound(level, tx, ty, tz, rx.sound)

    // Reaction secondary effects
    if (reactionId === 'thermal_shock') {
      var armorAttr = target.getAttribute('minecraft:generic.armor')
      if (armorAttr && target.isAlive()) {
        var red = rx.armorReduction * duoMult
        if (isBoss) red = Math.min(red, rx.armorReduction * 0.5)
        try {
          armorAttr['removeModifier(net.minecraft.resources.ResourceLocation)'](VYX_RES_ARMOR_MOD_ID)
          armorAttr.addTransientModifier(new VyxResAttrMod(VYX_RES_ARMOR_MOD_ID, -red, VyxResAttrOp.ADD_VALUE))
          var mobUuid = String(target.uuid)
          var expAt = nowTick + rx.armorTicks
          vyxResArmorExpiry.set(mobUuid, expAt)
          if (target.persistentData) {
            target.persistentData.putInt('vyx_res_shred_exp', expAt)
            target.persistentData.putFloat('vyx_res_shred_amt', red)
          }
          if (server) {
            server.scheduleInTicks(rx.armorTicks, function () {
              if (vyxResArmorExpiry.get(mobUuid) !== expAt) return
              vyxResArmorExpiry.delete(mobUuid)
              if (target && target.isAlive()) {
                var a = target.getAttribute('minecraft:generic.armor')
                if (a) a['removeModifier(net.minecraft.resources.ResourceLocation)'](VYX_RES_ARMOR_MOD_ID)
                if (target.persistentData) {
                  target.persistentData.remove('vyx_res_shred_exp')
                  target.persistentData.remove('vyx_res_shred_amt')
                }
              }
            })
          }
        } catch (ae) {
          vyxResErr('thermalArmor', ae)
        }
      }
    } else if (reactionId === 'superconduct') {
      var r = rx.chainRadius
      var box = new VyxResAABB(tx - r, ty - r, tz - r, tx + r, ty + r, tz + r)
      var nearby = level.getEntities(target, box)
      var hits = 0
      var chainDmg = baseDmg * rx.chainMult
      for (var ci = 0; ci < nearby.size() && hits < rx.chainMax; ci++) {
        var other = nearby.get(ci)
        if (!vyxResIsHostile(other)) continue
        vyxResDealMagicDamage(other, attacker, chainDmg)
        level.spawnParticles('minecraft:electric_spark', true, other.x, other.y + 1.0, other.z, 0.3, 0.3, 0.3, 8, 0.1)
        hits++
      }
    } else if (reactionId === 'wildfire') {
      if (target.isAlive()) target.setRemainingFireTicks(Math.max(Number(target.remainingFireTicks || 0), rx.burnTicks))
      var wr = rx.aoeRadius
      var wbox = new VyxResAABB(tx - wr, ty - wr, tz - wr, tx + wr, ty + wr, tz + wr)
      var wnear = level.getEntities(target, wbox)
      var aoeDmg = baseDmg * rx.aoeMult
      for (var wi = 0; wi < wnear.size(); wi++) {
        var wmob = wnear.get(wi)
        if (!vyxResIsHostile(wmob)) continue
        vyxResDealMagicDamage(wmob, attacker, aoeDmg)
        wmob.setRemainingFireTicks(Math.max(Number(wmob.remainingFireTicks || 0), rx.burnTicks))
      }
    } else if (reactionId === 'exsanguinate') {
      var heal = Math.min(rx.healCap * duoMult, baseDmg * rx.healPct)
      if (heal > 0) {
        attacker.heal(heal)
        if (isDuo && partner && partner.isAlive()) partner.heal(heal)
      }
    } else if (reactionId === 'overcharge') {
      vyxResRefundMana(attacker, duoMult, rx)
      if (isDuo && partner && partner.isAlive()) vyxResRefundMana(partner, duoMult, rx)
    } else if (reactionId === 'overload') {
      if (target.isAlive()) {
        var sTicks = isBoss ? Math.floor(rx.stunTicks * 0.5) : rx.stunTicks
        var sAmp = isBoss ? 2 : 6
        target.potionEffects.add('minecraft:slowness', sTicks, sAmp, false, false)
        if (!isBoss) target.potionEffects.add('minecraft:weakness', sTicks, 2, false, false)
      }
      var feAmt = rx.feCharge * duoMult
      vyxResChargeFE(attacker, feAmt)
      if (isDuo && partner && partner.isAlive()) vyxResChargeFE(partner, feAmt)
    }

    // Actionbar feedback
    vyxResSendActionbar(attacker, rx.name, rx.color, isDuo)
    if (isDuo && partner && partner.isAlive()) {
      vyxResSendActionbar(partner, rx.name, rx.color, true)
    }
  } finally {
    vyxResInReaction = false
  }
  if (typeof vyxContractOnResonance === 'function') vyxContractOnResonance(attacker, isDuo ? partner : null, target)
}

EntityEvents.afterHurt(function (event) {
  if (vyxResInReaction) return
  try {
    var target = event.entity
    if (!target || !target.isLiving() || target.isPlayer()) return
    // Reactions are for hostile targets. Pets and owned servants never carry marks.
    if (global.vyxIsPlayerServantOrPet && global.vyxIsPlayerServantOrPet(target)) return
    var source = event.source
    if (!source) return
    var attacker = source.player
    if (!attacker) return
    // A servant's projectile naming the owner as causing player must not mark mobs for the owner.
    var directEnt = source.immediate
    if (directEnt && directEnt !== attacker) {
      try {
        var ownerEnt = typeof directEnt.getOwner === 'function' ? directEnt.getOwner() : null
        if (ownerEnt && ownerEnt !== attacker) return
      } catch (oe) { vyxResErr('ownerCheck', oe) }
    }
    var dmg = Number(event.damage)
    if (!dmg || dmg <= 0) return

    var cfg = global.VYX_RESONANCE
    if (!cfg) return

    var hit = vyxResClassifyHit(source, attacker)
    if (!hit) return

    var nowTick = Number(target.level.server.tickCount)
    var mobUuid = String(target.uuid)
    var attackerUuid = String(attacker.uuid)

    // Lazy sweep if maps grow large. Mobs removed without a death event (chunk unload) only leave here.
    if (vyxResMarks.size > 256) {
      vyxResMarks.forEach(function (val, key) {
        if (nowTick > val.expiresAt) vyxResMarks.delete(key)
      })
      vyxResCooldowns.forEach(function (val, key) {
        if (nowTick > val) vyxResCooldowns.delete(key)
      })
      vyxResArmorExpiry.forEach(function (val, key) {
        if (nowTick > val) vyxResArmorExpiry.delete(key)
      })
    }

    var existing = vyxResMarks.get(mobUuid)
    if (existing && nowTick > existing.expiresAt) {
      vyxResMarks.delete(mobUuid)
      if (target.persistentData) {
        target.persistentData.remove('vyx_res_school')
        target.persistentData.remove('vyx_res_exp')
        target.persistentData.remove('vyx_res_pct')
      }
      existing = null
    }

    if (existing && existing.school !== hit.school) {
      var diffPlayer = existing.playerUuid !== attackerUuid
      var diffFamily = existing.family !== hit.family
      // Steel is plain physical force: a charged melee hit shatters a mark even from the mark's own mod line.
      if (diffPlayer || diffFamily || hit.school === 'steel') {
        var reactionId = vyxResMatchReaction(existing.school, hit.school)
        if (reactionId) {
          var cdUntil = vyxResCooldowns.get(mobUuid) || 0
          if (nowTick >= cdUntil) {
            vyxResMarks.delete(mobUuid)
            var harmonyLevel = vyxResHarmonyLevel(attacker)
            var rxCooldown = harmonyLevel === 2
              ? Math.max(1, cfg.COOLDOWN_TICKS - 20)
              : cfg.COOLDOWN_TICKS
            vyxResCooldowns.set(mobUuid, nowTick + rxCooldown)
            if (target.persistentData) {
              target.persistentData.remove('vyx_res_school')
              target.persistentData.remove('vyx_res_exp')
              target.persistentData.remove('vyx_res_pct')
              target.persistentData.putInt('vyx_res_cd', nowTick + rxCooldown)
            }
            var partner = null
            if (diffPlayer && target.level.server && typeof vyxFindPlayerByUuid === 'function') {
              partner = vyxFindPlayerByUuid(target.level.server, existing.playerUuid)
              // The partner's share (heal, mana, energy) needs them in the fight, not across the world.
              if (partner && (String(partner.level.dimension) !== String(target.level.dimension) || partner.distanceToSqr(target) > 4096)) partner = null
            }
            var crestMult = vyxResCrestMult(attacker, existing.school, hit.school)
            if (partner && crestMult === 1.0) crestMult = vyxResCrestMult(partner, existing.school, hit.school)
            var totalBonusMult = crestMult * vyxResHarmonyMult(harmonyLevel)
            vyxResTriggerReaction(reactionId, target, attacker, partner, dmg, diffPlayer, nowTick, totalBonusMult)
            return
          }
        }
      }
    }

    // Steel never leaves a mark; elemental schools set/refresh the mark.
    // No player object is stored: it pinned logged-out players in memory until the mob died.
    if (hit.school !== 'steel' && target.isAlive()) {
      var markExp = nowTick + cfg.MARK_TTL_TICKS
      vyxResMarks.set(mobUuid, {
        school: hit.school,
        family: hit.family,
        playerUuid: attackerUuid,
        expiresAt: markExp,
      })
      if (target.persistentData) {
        var markHarmony = vyxResHarmonyLevel(attacker)
        var markCrest = vyxResCrestMult(attacker, hit.school, '')
        var resBonusPct = Math.round(((markCrest * vyxResHarmonyMult(markHarmony)) - 1.0) * 100)
        target.persistentData.putString('vyx_res_school', hit.school)
        target.persistentData.putInt('vyx_res_exp', markExp)
        target.persistentData.putInt('vyx_res_pct', resBonusPct)
      }
    }
  } catch (e) {
    vyxResErr('afterHurt', e)
  }
})

EntityEvents.death(function (event) {
  var entity = event.entity
  if (!entity || entity.isPlayer()) return
  var id = String(entity.uuid)
  vyxResMarks.delete(id)
  vyxResCooldowns.delete(id)
  vyxResArmorExpiry.delete(id)
  if (entity.persistentData) {
    entity.persistentData.remove('vyx_res_school')
    entity.persistentData.remove('vyx_res_exp')
    entity.persistentData.remove('vyx_res_pct')
    entity.persistentData.remove('vyx_res_cd')
    entity.persistentData.remove('vyx_res_shred_exp')
    entity.persistentData.remove('vyx_res_shred_amt')
  }
})
