// Vyx-Craft Advanced Specialization Crests — Attunement, Always-On Bonuses & Traits (NeoForge 1.21.1 · KubeJS 7)
// Reads global.VYX_CRESTS / global.VYX_CREST_MOD_IDS from startup_scripts/vyx_crests.js.
// All damage modifications run inside the single beforeHurt pipeline in vyx_damage_unification.js
// via global.vyxCombatHooks — never registers a second beforeHurt handler.

var VyxCrestRL = Java.loadClass('net.minecraft.resources.ResourceLocation')
var VyxCrestAttrMod = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier')
var VyxCrestAttrOp = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier$Operation')
var VyxCrestSoundSource = Java.loadClass('net.minecraft.sounds.SoundSource')
var VyxCrestBuiltInReg = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
var VyxCrestLiving = Java.loadClass('net.minecraft.world.entity.LivingEntity')
var VyxCrestProjectile = Java.loadClass('net.minecraft.world.entity.projectile.Projectile')
var VyxCrestItemEntity = Java.loadClass('net.minecraft.world.entity.item.ItemEntity')
var VyxCrestEffectCategory = Java.loadClass('net.minecraft.world.effect.MobEffectCategory')

var VyxCrestFakePlayer = null
var VyxCrestIronsMagic = null
var VyxCrestSyncMana = null
var VyxCrestPacketDist = null
var VyxCrestFTBTeams = null
var VyxCrestGoetyIOwned = null
var VyxCrestVampMinion = null

try { VyxCrestFakePlayer = Java.loadClass('net.neoforged.neoforge.common.util.FakePlayer') } catch (e) {}
try {
  VyxCrestIronsMagic = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
  VyxCrestSyncMana = Java.loadClass('io.redspace.ironsspellbooks.network.SyncManaPacket')
  VyxCrestPacketDist = Java.loadClass('net.neoforged.neoforge.network.PacketDistributor')
} catch (e) {
  console.error('[Vyx Crests] Iron\'s Spellbooks MagicData unavailable: ' + e)
}
try { VyxCrestFTBTeams = Java.loadClass('dev.ftb.mods.ftbteams.api.FTBTeamsAPI') } catch (e) {}
try { VyxCrestGoetyIOwned = Java.loadClass('com.Polarice3.Goety.api.entities.IOwned') } catch (e) {}
try { VyxCrestVampMinion = Java.loadClass('de.teamlapen.vampirism.api.entity.minion.IMinionEntity') } catch (e) {}

var VYX_CREST_SWITCH_COOLDOWN_TICKS = 1200 // 60 seconds
var VYX_CREST_SOULMACHINIST_CD = 1800      // 90 seconds
var VYX_CREST_HEARTHWITCH_CD = 600         // 30 seconds
var VYX_CREST_BLOODKNIGHT_CD = 200         // 10 seconds
var VYX_CREST_ARCANE_MARK_TICKS = 120      // 6 seconds

var VYX_CREST_OP_MAP = {
  ADD_VALUE: VyxCrestAttrOp.ADD_VALUE,
  ADD_MULTIPLIED_BASE: VyxCrestAttrOp.ADD_MULTIPLIED_BASE,
  ADD_MULTIPLIED_TOTAL: VyxCrestAttrOp.ADD_MULTIPLIED_TOTAL,
}

var VYX_CREST_ATTR_IDS = Object.keys(global.VYX_CREST_MOD_IDS || {})
var VYX_CREST_MOD_RL = {}
for (var _ci = 0; _ci < VYX_CREST_ATTR_IDS.length; _ci++) {
  var _ca = VYX_CREST_ATTR_IDS[_ci]
  VYX_CREST_MOD_RL[_ca] = VyxCrestRL.parse(global.VYX_CREST_MOD_IDS[_ca])
}

var vyxCrestArcaneMarks = new Map() // targetUuid:playerUuid -> { expiresAt }, one mark per archer
var vyxCrestTraitCooldowns = new Map() // playerUuid + ':' + trait -> readyAtTick
var vyxCrestErrOnce = {}
var vyxCrestActiveDamageGuard = false

var VyxCrestArsCap = null
var VyxCrestGoetySouls = null
try { VyxCrestArsCap = Java.loadClass('com.hollingsworth.arsnouveau.setup.registry.CapabilityRegistry') } catch (e) {}
try { VyxCrestGoetySouls = Java.loadClass('com.Polarice3.Goety.utils.SEHelper') } catch (e) {}

function vyxCrestErr(ctx, err) {
  if (!vyxCrestErrOnce[ctx]) {
    vyxCrestErrOnce[ctx] = true
    console.error('[Vyx Crests] ' + ctx + ': ' + err)
  }
}

function vyxCrestNow(levelOrServer) {
  try {
    var srv = levelOrServer && typeof levelOrServer.overworld === 'function'
      ? levelOrServer
      : (levelOrServer && levelOrServer.server ? levelOrServer.server : null)
    // ServerLevel.getGameTime() is not reachable from KubeJS; the level data has the same counter.
    if (srv) return Number(srv.overworld().getLevelData().getGameTime())
  } catch (e) {
    vyxCrestErr('now', e)
  }
  return 0
}

function vyxCrestIsFake(player) {
  return !!(VyxCrestFakePlayer && player instanceof VyxCrestFakePlayer)
}

function vyxCrestGetAttuned(player) {
  if (!player || !player.persistentData) return ''
  var slug = String(player.persistentData.getString('vyx_crest') || '')
  return (slug && global.VYX_CRESTS && global.VYX_CRESTS[slug]) ? slug : ''
}

function vyxCrestPlaySound(player, soundId, volume, pitch) {
  try {
    var rl = VyxCrestRL.tryParse(soundId)
    if (!rl) return
    var snd = VyxCrestBuiltInReg.SOUND_EVENT.get(rl)
    if (snd && player.level) {
      player.level.playSound(null, player.x, player.y, player.z, snd, VyxCrestSoundSource.PLAYERS, volume, pitch)
    }
  } catch (e) {
    vyxCrestErr('playSound', e)
  }
}

function vyxCrestActionBar(player, msg, colorHex) {
  try {
    player.displayClientMessage(Component.literal(msg).color(colorHex), true)
  } catch (e) {
    vyxCrestErr('actionBar', e)
  }
}

// =========================================================================
// ATTRIBUTE MODIFIER MANAGEMENT (FIXED ID PER ATTRIBUTE, NEVER STACKS)
// =========================================================================
function vyxCrestClearModifiers(player) {
  for (var i = 0; i < VYX_CREST_ATTR_IDS.length; i++) {
    var attrId = VYX_CREST_ATTR_IDS[i]
    var attr = player.getAttribute(attrId)
    if (attr) {
      attr['removeModifier(net.minecraft.resources.ResourceLocation)'](VYX_CREST_MOD_RL[attrId])
    }
  }
}

function vyxCrestSyncModifiers(player) {
  if (!player || !player.isAlive()) return
  try {
    vyxCrestClearModifiers(player)
    var slug = vyxCrestGetAttuned(player)
    if (slug) {
      var def = global.VYX_CRESTS[slug]
      var mods = def.modifiers
      for (var i = 0; i < mods.length; i++) {
        var m = mods[i]
        var attr = player.getAttribute(m.attr)
        if (!attr) {
          vyxCrestErr('missingAttr_' + m.attr, 'Attribute not present on player: ' + m.attr)
          continue
        }
        var rl = VYX_CREST_MOD_RL[m.attr]
        var op = VYX_CREST_OP_MAP[m.op]
        attr.addOrReplacePermanentModifier(new VyxCrestAttrMod(rl, Number(m.amount), op))
      }
    }
    var maxHp = Number(player.getMaxHealth())
    if (maxHp > 0 && Number(player.getHealth()) > maxHp) {
      player.setHealth(maxHp)
    }
    if (VyxCrestIronsMagic) {
      try {
        var md = VyxCrestIronsMagic.getPlayerMagicData(player)
        var maxManaAttr = player.getAttribute('irons_spellbooks:max_mana')
        if (md && maxManaAttr) {
          var maxM = Number(maxManaAttr.getValue())
          if (Number(md.getMana()) > maxM) {
            md.setMana(maxM)
            if (!vyxCrestIsFake(player) && VyxCrestPacketDist && VyxCrestSyncMana) {
              try { VyxCrestPacketDist.sendToPlayer(player, new VyxCrestSyncMana(md)) } catch (se) {}
            }
          }
        }
      } catch (me) {
        vyxCrestErr('clampMana', me)
      }
    }
  } catch (e) {
    vyxCrestErr('syncModifiers', e)
  }
}

function vyxCrestVerifyModifiers(player, slug) {
  var def = global.VYX_CRESTS[slug]
  if (!def) return
  var mods = def.modifiers
  for (var i = 0; i < mods.length; i++) {
    var attr = player.getAttribute(mods[i].attr)
    if (attr && !attr.hasModifier(VYX_CREST_MOD_RL[mods[i].attr])) {
      vyxCrestSyncModifiers(player)
      return
    }
  }
}

// =========================================================================
// CLASSIFICATION & DOMAIN HELPERS
// =========================================================================
function vyxCrestIsSpellDamage(source) {
  var tid = global.vyxGetDamageTypeId(source)
  if (!tid) return false

  if (tid.indexOf('ars_nouveau:') === 0) return tid !== 'ars_nouveau:sourceberry_bush'
  if (tid.indexOf('irons_spellbooks:') === 0) return tid !== 'irons_spellbooks:heartstop'
  if (tid.indexOf('cataclysm_spellbooks:') === 0) return true
  if (tid.indexOf('goety:') === 0) {
    return (
      tid !== 'goety:sword' &&
      tid !== 'goety:summon' &&
      tid !== 'goety:dismissed' &&
      tid !== 'goety:death' &&
      tid !== 'goety:loot_explode' &&
      tid !== 'goety:loot_explode_owned'
    )
  }
  if (tid.indexOf('astralsorcery:') === 0) return true
  if (tid.indexOf('hexerei:') === 0) return true
  if (tid === 'vampirism:holy_water' || tid === 'divinerpg:arcana') return true
  if (tid.indexOf('malum:') === 0) {
    return (
      tid !== 'malum:scythe_melee' &&
      tid !== 'malum:hidden_blade_physical_counter' &&
      tid !== 'malum:sundering_anchor_physical_combo'
    )
  }
  if (tid.indexOf('thaumaturge:') === 0) return true
  if (tid === 'evilcraft:vengeance_beam' || tid === 'evilcraft:distorted' || tid === 'evilcraft:paling') return true
  if (tid === 'neovitae:ritual' || tid === 'neovitae:sacrifice') return true
  if (
    tid === 'minecraft:magic' ||
    tid === 'minecraft:indirect_magic' ||
    tid === 'minecraft:sonic_boom' ||
    tid === 'magic' ||
    tid === 'indirectmagic' ||
    tid === 'sonic_boom'
  ) {
    return true
  }
  return false
}

var VYX_CREST_NON_MELEE_TYPES = {
  'minecraft:thorns': true,
  'minecraft:on_fire': true,
  'minecraft:in_fire': true,
  'minecraft:lava': true,
  'minecraft:hot_floor': true,
  'minecraft:fall': true,
  'minecraft:drown': true,
  'minecraft:starve': true,
  'minecraft:cramming': true,
  'minecraft:wither': true,
  'minecraft:freeze': true,
  'minecraft:lightning_bolt': true,
  'minecraft:explosion': true,
  'minecraft:player_explosion': true,
  'minecraft:fireball': true,
  'minecraft:arrow': true,
  'minecraft:trident': true,
  'minecraft:thrown': true,
  'minecraft:wind_charge': true,
}

function vyxCrestIsMeleeDamage(source, attacker) {
  if (!source || !attacker) return false
  if (global.vyxIsBypassDamage(source)) return false
  if (vyxCrestIsSpellDamage(source)) return false

  var tid = global.vyxGetDamageTypeId(source)
  if (
    tid === 'minecraft:player_attack' ||
    tid === 'minecraft:mace_smash' ||
    tid === 'minecraft:mob_attack' ||
    tid.indexOf('l2damagetracker:player_attack') === 0 ||
    tid.indexOf('l2weaponry:player_attack') === 0 ||
    tid === 'spartan_weaponry_unofficial:armor_piercing_melee' ||
    tid === 'malum:scythe_melee' ||
    tid === 'goety:sword' ||
    tid.indexOf('bettercombat:') === 0
  ) {
    return !source.immediate || source.immediate === attacker
  }
  if (VYX_CREST_NON_MELEE_TYPES[tid]) return false
  return source.immediate === attacker && source.actual === attacker
}

function vyxCrestIsProjectileDamage(source, attacker) {
  if (!source || !attacker) return false
  if (global.vyxIsBypassDamage(source)) return false
  if (vyxCrestIsSpellDamage(source)) return false

  var direct = source.immediate
  if (direct && direct !== attacker) {
    if (direct instanceof VyxCrestProjectile) return true
    var ptype = String(direct.type)
    if (
      ptype.indexOf('musketmod:') === 0 ||
      ptype.indexOf('createbigcannons:') === 0 ||
      ptype.indexOf('immersiveengineering:') === 0 ||
      ptype === 'create:potato_projectile' ||
      ptype.indexOf('spartan_weaponry') === 0 ||
      ptype.indexOf('neovitae:') === 0
    ) {
      return true
    }
  }

  var tid = global.vyxGetDamageTypeId(source)
  if (
    tid === 'minecraft:arrow' ||
    tid === 'minecraft:trident' ||
    tid === 'minecraft:thrown' ||
    tid === 'minecraft:mob_projectile' ||
    tid === 'minecraft:wind_charge' ||
    tid.indexOf('musketmod:') === 0 ||
    tid.indexOf('createbigcannons:') === 0
  ) {
    return true
  }

  try {
    var holder = source.typeHolder()
    if (holder) {
      var isProjTag = false
      holder.tags().forEach(tag => {
        if (String(tag).indexOf('minecraft:is_projectile]') >= 0) isProjTag = true
      })
      if (isProjTag) return true
    }
  } catch (e) {}

  return false
}

function vyxCrestIsBoss(entity) {
  if (!entity || !entity.isLiving() || entity.isPlayer()) return false
  if (global.vyxIsPlayerServantOrPet && global.vyxIsPlayerServantOrPet(entity)) return false
  if (entity.persistentData && entity.persistentData.getBoolean('vyx_ascendant')) return true
  return !!(global.vyxGetBossDef && global.vyxGetBossDef(entity))
}

function vyxCrestIsOtherPlanet(level) {
  if (!level) return false
  var dim = String(level.dimension)
  return dim.indexOf('stellaris:') === 0 || dim.indexOf('ad_astra:') === 0
}

function vyxCrestIsOutsideOverworld(level) {
  if (!level) return false
  return String(level.dimension) !== 'minecraft:overworld'
}

function vyxCrestGetManaInfo(player) {
  if (!VyxCrestIronsMagic || !player) return null
  try {
    var md = VyxCrestIronsMagic.getPlayerMagicData(player)
    if (!md) return null
    var maxAttr = player.getAttribute('irons_spellbooks:max_mana')
    var maxMana = maxAttr ? Number(maxAttr.getValue()) : 100.0
    return { md: md, cur: Number(md.getMana()), max: maxMana }
  } catch (e) {
    vyxCrestErr('getMana', e)
    return null
  }
}

// How full the player's mana is, 0 to 1. Iron's and Ars mana are separate, so the emptier one counts.
function vyxCrestManaRatio(player) {
  var info = vyxCrestGetManaInfo(player)
  var ratio = info && info.max > 0 ? info.cur / info.max : 1.0
  if (VyxCrestArsCap) {
    try {
      var ars = VyxCrestArsCap.getMana(player)
      if (ars && Number(ars.getMaxMana()) > 0) ratio = Math.min(ratio, Number(ars.getCurrentMana()) / Number(ars.getMaxMana()))
    } catch (e) {
      vyxCrestErr('manaRatio', e)
    }
  }
  return ratio
}

function vyxCrestRestoreMana(player, amount) {
  // Ars Nouveau keeps its own mana, so both pools get the refund.
  if (VyxCrestArsCap && player && amount > 0) {
    try {
      var ars = VyxCrestArsCap.getMana(player)
      if (ars) {
        var room = Number(ars.getMaxMana()) - Number(ars.getCurrentMana())
        if (room > 0) ars.addMana(Math.min(room, amount))
      }
    } catch (ae) {
      vyxCrestErr('restoreArsMana', ae)
    }
  }
  var info = vyxCrestGetManaInfo(player)
  if (!info || info.max <= 0 || amount <= 0) return 0
  try {
    var next = Math.min(info.max, info.cur + amount)
    var gained = next - info.cur
    if (gained > 0.0001) {
      info.md.setMana(next)
      if (!vyxCrestIsFake(player) && VyxCrestPacketDist && VyxCrestSyncMana) {
        try { VyxCrestPacketDist.sendToPlayer(player, new VyxCrestSyncMana(info.md)) } catch (se) {}
      }
    }
    return gained
  } catch (e) {
    vyxCrestErr('restoreMana', e)
    return 0
  }
}

function vyxCrestAreTeammates(p1, p2) {
  if (!p1 || !p2 || p1 === p2) return false
  if (VyxCrestFTBTeams) {
    try {
      var api = VyxCrestFTBTeams.api()
      if (api && api.isManagerLoaded()) {
        var mgr = api.getManager()
        if (mgr && mgr.arePlayersInSameTeam(p1.uuid, p2.uuid)) return true
      }
    } catch (e) {
      vyxCrestErr('ftbTeams', e)
    }
  }
  try {
    var t1 = p1.getTeam()
    var t2 = p2.getTeam()
    if (t1 && t2 && String(t1.getName()) === String(t2.getName())) return true
  } catch (e) {
    vyxCrestErr('vanillaTeam', e)
  }
  return false
}

function vyxCrestIsOwnedByPlayer(entity, player) {
  if (!entity || !player) return false
  var pUuidStr = String(player.uuid)
  var hasOwnerInfo = false
  try {
    if (typeof entity.getOwnerUUID === 'function') {
      var o = entity.getOwnerUUID()
      if (o != null) {
        hasOwnerInfo = true
        if (String(o) === pUuidStr) return true
      }
    }
  } catch (e) {}
  try {
    if (VyxCrestGoetyIOwned && entity instanceof VyxCrestGoetyIOwned) {
      hasOwnerInfo = true
      var oid = entity.getOwnerId()
      if (oid != null) {
        hasOwnerInfo = true
        if (String(oid) === pUuidStr) return true
      }
      var trueOwner = entity.getTrueOwner()
      if (trueOwner != null) {
        hasOwnerInfo = true
        if (String(trueOwner.uuid) === pUuidStr) return true
      }
    }
  } catch (e) {}
  try {
    if (VyxCrestVampMinion && entity instanceof VyxCrestVampMinion) {
      hasOwnerInfo = true // also when the lord is offline
      if (typeof entity.getLordOpt === 'function') {
        var opt = entity.getLordOpt()
        if (opt && opt.isPresent()) {
          hasOwnerInfo = true
          var lord = opt.get()
          if (lord && typeof lord.getPlayer === 'function') {
            var lp = lord.getPlayer()
            if (lp && String(lp.uuid) === pUuidStr) return true
          }
        }
      }
    }
  } catch (e) {}
  return !hasOwnerInfo
}

function vyxCrestCheckCooldown(player, key, cdTicks) {
  var now = vyxCrestNow(player.level)
  var fullKey = String(player.uuid) + ':' + key
  var ready = vyxCrestTraitCooldowns.get(fullKey) || 0
  if (now < ready && ready - now <= cdTicks) return false
  vyxCrestTraitCooldowns.set(fullKey, now + cdTicks)
  return true
}

// =========================================================================
// UNIFIED PIPELINE DAMAGE HOOKS (NO SECOND beforeHurt HANDLER)
// =========================================================================
function vyxCrestOutgoingDamage(target, source, attacker, dmg) {
  if (vyxCrestActiveDamageGuard) return dmg
  if (!target || !source || !attacker || dmg <= 0) return dmg
  if (global.vyxIsBypassDamage(source)) return dmg
  if (global.vyxCombatHooks && global.vyxCombatHooks.inResonance) return dmg

  var slug = vyxCrestGetAttuned(attacker)
  if (!slug) return dmg

  vyxCrestActiveDamageGuard = true
  try {
    var mult = 1.0

    if (slug === 'siegemaster') {
      if (vyxCrestIsProjectileDamage(source, attacker)) {
        var direct = source.immediate
        var dist = 0.0
        if (direct && direct.persistentData && direct.persistentData.getBoolean('vyx_crest_proj_tracked')) {
          var ox = Number(direct.persistentData.getDouble('vyx_crest_ox'))
          var oy = Number(direct.persistentData.getDouble('vyx_crest_oy'))
          var oz = Number(direct.persistentData.getDouble('vyx_crest_oz'))
          var dx = Number(target.x) - ox
          var dy = Number(target.y) - oy
          var dz = Number(target.z) - oz
          dist = Math.sqrt(dx * dx + dy * dy + dz * dz)
        } else {
          dist = Number(attacker.distanceTo(target))
        }
        if (dist > 20.0) mult = 1.15
      }
    } else if (slug === 'dragonsmith') {
      if (vyxCrestIsMeleeDamage(source, attacker) && target.isOnFire()) {
        mult = 1.10
      }
    } else if (slug === 'thaumicwarrior') {
      if (vyxCrestIsMeleeDamage(source, attacker)) {
        if (vyxCrestManaRatio(attacker) > 0.80) {
          mult = 1.10
        }
      }
    } else if (slug === 'arcanearcher') {
      if (vyxCrestIsSpellDamage(source)) {
        var tUuid = String(target.uuid) + ':' + String(attacker.uuid)
        var mark = vyxCrestArcaneMarks.get(tUuid)
        if (mark) {
          var now = vyxCrestNow(attacker.level)
          vyxCrestArcaneMarks.delete(tUuid)
          if (now <= mark.expiresAt) mult = 1.20
        }
      }
    } else if (slug === 'gravehunter') {
      if (vyxCrestIsBoss(target)) {
        var maxH = Number(target.getMaxHealth())
        if (maxH > 0 && Number(target.getHealth()) < maxH * 0.30) {
          mult = 1.10
        }
      }
    } else if (slug === 'skyraider') {
      if (vyxCrestIsProjectileDamage(source, attacker)) {
        var pDir = source.immediate
        var airborne = false
        if (pDir && pDir.persistentData && pDir.persistentData.getBoolean('vyx_crest_proj_tracked')) {
          airborne = pDir.persistentData.getBoolean('vyx_crest_airborne')
        } else {
          airborne = !attacker.onGround()
        }
        if (airborne) mult = 1.12
      }
    } else if (slug === 'godslayer') {
      if (vyxCrestIsBoss(target)) {
        mult = 1.08
      }
    }

    return mult !== 1.0 ? dmg * mult : dmg
  } catch (e) {
    vyxCrestErr('outgoingDamage', e)
    return dmg
  } finally {
    vyxCrestActiveDamageGuard = false
  }
}

function vyxCrestIncomingDamage(target, source, dmg) {
  if (vyxCrestActiveDamageGuard) return dmg
  if (!target || !target.isPlayer() || !source || dmg <= 0) return dmg
  if (global.vyxIsBypassDamage(source)) return dmg

  var slug = vyxCrestGetAttuned(target)
  if (slug !== 'voidpilgrim') return dmg

  vyxCrestActiveDamageGuard = true
  try {
    if (vyxCrestIsOutsideOverworld(target.level)) {
      return dmg * 0.92
    }
    return dmg
  } catch (e) {
    vyxCrestErr('incomingDamage', e)
    return dmg
  } finally {
    vyxCrestActiveDamageGuard = false
  }
}

// Attaches our damage hooks into global.vyxCombatHooks after vyx_damage_unification.js
// and vyx_ranged_scaling.js have loaded. Uses hook arrays if present, otherwise wraps cleanly
// once per reload so all damage changes stay inside the single beforeHurt pipeline and
// respect boss hit caps and bypass damage.
function vyxCrestAttachDamageHooks() {
  var hooks = global.vyxCombatHooks
  if (!hooks) return

  hooks.crestOutgoing = vyxCrestOutgoingDamage
  hooks.crestIncoming = vyxCrestIncomingDamage

  if (Array.isArray(hooks.outgoingHooks)) {
    if (hooks.outgoingHooks.indexOf(vyxCrestOutgoingDamage) === -1) {
      hooks.outgoingHooks.push(vyxCrestOutgoingDamage)
    }
  } else if (typeof hooks.rangedBonus === 'function' && !hooks.rangedBonus._vyxCrestWrapped) {
    var origRanged = hooks.rangedBonus
    var wrappedRanged = function (target, source, attacker, dmg) {
      var d = origRanged(target, source, attacker, dmg)
      return vyxCrestOutgoingDamage(target, source, attacker, d)
    }
    wrappedRanged._vyxCrestWrapped = true
    hooks.rangedBonus = wrappedRanged
  }

  if (Array.isArray(hooks.incomingHooks)) {
    if (hooks.incomingHooks.indexOf(vyxCrestIncomingDamage) === -1) {
      hooks.incomingHooks.push(vyxCrestIncomingDamage)
    }
  } else if (typeof hooks.pipeline === 'function' && !hooks.pipeline._vyxCrestWrapped) {
    var origPipeline = hooks.pipeline
    var wrappedPipeline = function (event) {
      origPipeline(event)
      try {
        var target = event.getEntity()
        if (!target || !target.isPlayer()) return
        var source = event.getSource()
        if (!source || global.vyxIsBypassDamage(source)) return
        var cur = Number(event.getNewDamage())
        if (!cur || cur <= 0) return
        var next = vyxCrestIncomingDamage(target, source, cur)
        if (next !== cur) event.setNewDamage(next)
      } catch (e) {
        vyxCrestErr('pipelineIncoming', e)
      }
    }
    wrappedPipeline._vyxCrestWrapped = true
    hooks.pipeline = wrappedPipeline
  }
}

ServerEvents.loaded(event => {
  vyxCrestAttachDamageHooks()
})

// =========================================================================
// ATTUNEMENT INTERACTION (RIGHT-CLICK CREST ITEM)
// =========================================================================
function vyxCrestHandleUse(player, slug) {
  var def = global.VYX_CRESTS[slug]
  if (!def) return false

  var pdata = player.persistentData
  var current = vyxCrestGetAttuned(player)
  var now = vyxCrestNow(player.level)
  var cdUntil = Number(pdata.getLong('vyx_crest_cd_until') || 0)

  // Guard against corrupted or far-future timestamps (e.g., world time set backwards)
  if (cdUntil - now > VYX_CREST_SWITCH_COOLDOWN_TICKS) {
    cdUntil = 0
    pdata.putLong('vyx_crest_cd_until', 0)
  }

  // Right-clicking the currently attuned Crest removes the attunement.
  if (current === slug) {
    pdata.putString('vyx_crest', '')
    pdata.putLong('vyx_crest_cd_until', Math.max(cdUntil, now + VYX_CREST_SWITCH_COOLDOWN_TICKS))
    vyxCrestSyncModifiers(player)
    vyxCrestActionBar(player, 'Unattuned from Crest of the ' + def.title, 0xAAAAAA)
    vyxCrestPlaySound(player, 'minecraft:block.beacon.deactivate', 0.7, 1.0)
    return true
  }

  // Changing Crests has a 60s cooldown; first attunement (no prior cooldown) is instant.
  if (cdUntil > 0 && now < cdUntil) {
    var remSec = Math.ceil((cdUntil - now) / 20.0)
    vyxCrestActionBar(player, 'Crest change on cooldown (' + remSec + 's remaining)', 0xFF5555)
    vyxCrestPlaySound(player, 'minecraft:entity.villager.no', 0.7, 1.0)
    return false
  }

  pdata.putString('vyx_crest', slug)
  pdata.putLong('vyx_crest_cd_until', now + VYX_CREST_SWITCH_COOLDOWN_TICKS)
  vyxCrestSyncModifiers(player)
  vyxCrestActionBar(player, 'Attuned to Crest of the ' + def.title + ' (' + def.bonusText + ')', 0xFFAA00)
  vyxCrestPlaySound(player, 'minecraft:block.beacon.activate', 0.75, 1.15)
  return true
}

ItemEvents.rightClicked(event => {
  var used = false
  try {
    if (event.level.isClientSide()) return
    var item = event.item
    if (!item || item.isEmpty()) return
    var id = String(item.id)
    if (id.indexOf('vyx:crest_') !== 0) return
    var slug = id.substring('vyx:crest_'.length)
    if (!global.VYX_CRESTS || !global.VYX_CRESTS[slug]) return

    vyxCrestHandleUse(event.player, slug)
    used = true
  } catch (e) {
    vyxCrestErr('rightClicked', e)
  }
  if (used) event.cancel() // throws to end the handler, so it stays outside try/catch
})

// =========================================================================
// PERSISTENCE ACROSS RELOG, DEATH & DIMENSION CHANGE
// =========================================================================
PlayerEvents.loggedIn(event => {
  try {
    vyxCrestAttachDamageHooks()
    vyxCrestSyncModifiers(event.player)
  } catch (e) {
    vyxCrestErr('loggedIn', e)
  }
})

PlayerEvents.cloned(event => {
  try {
    var oldData = event.oldPlayer ? event.oldPlayer.persistentData : null
    var newData = event.entity ? event.entity.persistentData : null
    if (oldData && newData) {
      var prevSlug = String(oldData.getString('vyx_crest') || '')
      if (prevSlug) newData.putString('vyx_crest', prevSlug)
      var prevCd = Number(oldData.getLong('vyx_crest_cd_until') || 0)
      if (prevCd > 0) newData.putLong('vyx_crest_cd_until', prevCd)
    }
    vyxCrestSyncModifiers(event.entity)
  } catch (e) {
    vyxCrestErr('cloned', e)
  }
})

PlayerEvents.respawned(event => {
  try {
    var player = event.player
    vyxCrestSyncModifiers(player)
    if (player.server) {
      player.server.scheduleInTicks(1, () => {
        try {
          if (player && player.isAlive()) vyxCrestSyncModifiers(player)
        } catch (se) {
          vyxCrestErr('respawnDelayed', se)
        }
      })
    }
  } catch (e) {
    vyxCrestErr('respawned', e)
  }
})

if (global.VYX_CREST_HOOKS) {
  global.VYX_CREST_HOOKS.onDimChange = function (event) {
    try {
      var player = event.getEntity()
      if (player) vyxCrestSyncModifiers(player)
    } catch (e) {
      vyxCrestErr('dimChange', e)
    }
  }
  global.VYX_CREST_HOOKS.tickPlayer = vyxCrestTickPlayer
  global.VYX_CREST_HOOKS.handleUse = vyxCrestHandleUse
  global.VYX_CREST_HOOKS.syncModifiers = vyxCrestSyncModifiers
}

// =========================================================================
// PROJECTILE SPAWN TRACKING (SIEGE MASTER & SKY RAIDER)
// =========================================================================
EntityEvents.spawned(event => {
  try {
    var entity = event.entity
    if (!entity || event.level.isClientSide()) return
    if (!(entity instanceof VyxCrestProjectile)) return
    var owner = entity.getOwner()
    if (!owner || !owner.isPlayer()) return

    var slug = vyxCrestGetAttuned(owner)
    if (slug !== 'siegemaster' && slug !== 'skyraider') return

    var pd = entity.persistentData
    if (pd.getBoolean('vyx_crest_proj_tracked')) return
    pd.putBoolean('vyx_crest_proj_tracked', true)
    pd.putDouble('vyx_crest_ox', Number(owner.x))
    pd.putDouble('vyx_crest_oy', Number(owner.y))
    pd.putDouble('vyx_crest_oz', Number(owner.z))
    pd.putBoolean('vyx_crest_airborne', !owner.onGround())
  } catch (e) {
    vyxCrestErr('projSpawned', e)
  }
})

// =========================================================================
// EVENT-DRIVEN TRAITS: AFTER HURT, DEATH, BLOCK BREAK, FOOD EATEN
// =========================================================================
EntityEvents.afterHurt(event => {
  try {
    var target = event.entity
    var source = event.source
    if (!target || !source || target.level.isClientSide()) return

    var dmg = Number(event.damage || 0)
    if (dmg <= 0) return

    // Defensive trigger: Soul Machinist (<40% HP -> Absorption II for 10s, 90s CD)
    if (target.isPlayer()) {
      var tSlug = vyxCrestGetAttuned(target)
      if (tSlug === 'soulmachinist' && target.isAlive()) {
        var maxH = Number(target.getMaxHealth())
        var curH = Number(target.getHealth())
        if (maxH > 0 && curH > 0 && curH < maxH * 0.40) {
          if (vyxCrestCheckCooldown(target, 'soulmachinist', VYX_CREST_SOULMACHINIST_CD)) {
            target.potionEffects.add('minecraft:absorption', 200, 1, false, true)
          }
        }
      }
      return
    }

    if (global.vyxIsBypassDamage(source)) return
    var attacker = source.player
    if (!attacker || !attacker.isAlive()) return

    var aSlug = vyxCrestGetAttuned(attacker)
    if (!aSlug) return

    if (aSlug === 'bloodengineer') {
      if (vyxCrestIsMeleeDamage(source, attacker) && Math.random() < 0.10) {
        attacker.heal(2.0)
      }
    } else if (aSlug === 'powertrooper') {
      if (target.isLiving() && vyxCrestIsMeleeDamage(source, attacker) && attacker.isSprinting()) {
        target.potionEffects.add('minecraft:weakness', 80, 0, false, true)
      }
    } else if (aSlug === 'plaguewitch') {
      if (target.isLiving() && global.vyxGetDamageTypeId(source) !== 'minecraft:wither') {
        if (Math.random() < 0.15) {
          target.potionEffects.add('minecraft:wither', 80, 0, false, true)
        }
      }
    } else if (aSlug === 'thaumicwarrior') {
      if (vyxCrestIsMeleeDamage(source, attacker)) {
        vyxCrestRestoreMana(attacker, 4)
      }
    } else if (aSlug === 'arcanearcher') {
      if (target.isLiving() && vyxCrestIsProjectileDamage(source, attacker)) {
        var now = vyxCrestNow(attacker.level)
        vyxCrestArcaneMarks.set(String(target.uuid) + ':' + String(attacker.uuid), {
          expiresAt: now + VYX_CREST_ARCANE_MARK_TICKS,
        })
      }
    }
  } catch (e) {
    vyxCrestErr('afterHurt', e)
  }
})

EntityEvents.death(event => {
  try {
    var entity = event.entity
    if (!entity || entity.level.isClientSide()) return

    if (entity.isPlayer()) return
    var source = event.source
    if (!source) return
    var attacker = source.player
    if (!attacker || !attacker.isAlive()) return

    var slug = vyxCrestGetAttuned(attacker)
    if (!slug) return

    if (slug === 'technomancer') {
      if (vyxCrestIsSpellDamage(source)) {
        attacker.potionEffects.add('minecraft:haste', 200, 1, false, true)
      }
    } else if (slug === 'warlock') {
      if (vyxCrestIsSpellDamage(source)) {
        vyxCrestRestoreMana(attacker, 30)
        if (VyxCrestGoetySouls) VyxCrestGoetySouls.increaseSouls(attacker, 10)
      }
    } else if (slug === 'bloodknight') {
      if (vyxCrestCheckCooldown(attacker, 'bloodknight', VYX_CREST_BLOODKNIGHT_CD)) {
        attacker.heal(Number(attacker.getMaxHealth()) * 0.10)
      }
    } else if (slug === 'treasurehunter') {
      if (Math.random() < 0.04) {
        var stack = Item.of('relics:relic_experience_bottle')
        var drop = new VyxCrestItemEntity(entity.level, entity.x, entity.y + 0.3, entity.z, stack)
        entity.level.addFreshEntity(drop)
      }
    }
  } catch (e) {
    vyxCrestErr('death', e)
  }
})

BlockEvents.broken(event => {
  try {
    var player = event.player
    if (!player || player.level.isClientSide() || player.isCreative()) return
    if (vyxCrestGetAttuned(player) !== 'spellwright') return

    if (Math.random() < 0.05) {
      player.giveExperiencePoints(5)
    }
  } catch (e) {
    vyxCrestErr('blockBroken', e)
  }
})

function vyxCrestCleanse(player) {
  player.heal(2.0)
  var active = player.getActiveEffects()
  if (!active) return
  var it = typeof active.values === 'function' ? active.values().iterator() : active.iterator()
  while (it.hasNext()) {
    var holder = it.next().getEffect()
    if (holder && holder.value().getCategory() === VyxCrestEffectCategory.HARMFUL) {
      player.removeEffect(holder)
      return
    }
  }
}

ItemEvents.foodEaten(event => {
  try {
    var entity = event.entity
    if (!entity || !entity.isPlayer() || entity.level.isClientSide()) return
    if (vyxCrestGetAttuned(entity) !== 'hearthwitch') return
    if (!vyxCrestCheckCooldown(entity, 'hearthwitch', VYX_CREST_HEARTHWITCH_CD)) return

    vyxCrestCleanse(entity)
    // Dinner is shared: teammates nearby get the same.
    var near = entity.level.players()
    for (var i = 0; i < near.size(); i++) {
      var mate = near.get(i)
      if (mate.isAlive() && Number(mate.distanceTo(entity)) <= 16.0 && vyxCrestAreTeammates(entity, mate)) vyxCrestCleanse(mate)
    }
  } catch (e) {
    vyxCrestErr('foodEaten', e)
  }
})

// =========================================================================
// SLOW 1-SECOND PLAYER TICK (PASSIVE AURA TRAITS & MODIFIER GUARD)
// =========================================================================
// Train carriages are Create contraption entities (create:carriage_contraption).
function vyxCrestOnTrain(player) {
  var v = player.getVehicle()
  return !!v && String(v.type) === 'create:carriage_contraption'
}

function vyxCrestTickPlayer(player) {
  var slug = vyxCrestGetAttuned(player)
  if (!slug) return

  vyxCrestVerifyModifiers(player, slug)

  if (slug === 'rocketeer') {
    if (vyxCrestIsOtherPlanet(player.level)) {
      player.potionEffects.add('minecraft:resistance', 45, 0, true, false)
    }
  } else if (slug === 'railmagnate') {
    var players = player.level.players
    if (players) {
      // A train ride or a colony counts as company, so the Crest also works alone.
      var len = typeof players.size === 'function' ? players.size() : players.length
      var hasMate = vyxCrestOnTrain(player) || vyxIsInColony(player.level, player.x, player.y, player.z)
      for (var i = 0; i < len && !hasMate; i++) {
        var other = typeof players.get === 'function' ? players.get(i) : players[i]
        if (!other || other === player || !other.isAlive() || other.isSpectator()) continue
        if (player.distanceToSqr(other) <= 1024.0 && vyxCrestAreTeammates(player, other)) {
          hasMate = true
          break
        }
      }
      if (hasMate) {
        player.potionEffects.add('minecraft:speed', 45, 0, true, false)
        player.potionEffects.add('minecraft:haste', 45, 0, true, false)
      }
    }
  } else if (slug === 'moonseer') {
    var level = player.level
    var tod = ((Number(level.getDayTime()) % 24000) + 24000) % 24000
    var isNight = level.isNight() || (tod >= 13000 && tod < 23000)
    if (level.dimensionType().hasSkyLight() && isNight && level.canSeeSky(player.blockPosition())) {
      player.potionEffects.add('minecraft:strength', 45, 0, true, false)
      player.potionEffects.add('minecraft:night_vision', 260, 0, true, false)
    }
  } else if (slug === 'astralnavigator') {
    var isGliding = player.isFallFlying()
    var isFlying = !!(player.abilities && player.abilities.flying)
    var highAlt = Number(player.y) > 200.0
    if (isGliding || isFlying || highAlt) {
      // Preserve Regeneration I's 50-tick heal cadence by extending duration by +50 when <= 25 ticks remain.
      var existing = player.potionEffects.getActive('minecraft:regeneration')
      if (!existing || Number(existing.duration) <= 25) {
        var nextDur = existing ? (Number(existing.duration) + 50) : 100
        player.potionEffects.add('minecraft:regeneration', nextDur, 0, true, false)
      }
    }
  } else if (slug === 'beastrider') {
    var mount = player.getVehicle()
    if (mount && mount.isLiving() && mount.isAlive()) {
      player.potionEffects.add('minecraft:resistance', 45, 0, true, false)
      mount.potionEffects.add('minecraft:resistance', 45, 0, true, false)
    }
  } else if (slug === 'lichregent') {
    var box = player.boundingBox.inflate(16.0)
    var nearby = player.level.getEntitiesOfClass(VyxCrestLiving, box)
    for (var j = 0; j < nearby.size(); j++) {
      var ent = nearby.get(j)
      if (!ent || ent === player || ent.isPlayer() || !ent.isAlive()) continue
      if (player.distanceToSqr(ent) > 256.0) continue
      if (global.vyxIsPlayerServantOrPet && global.vyxIsPlayerServantOrPet(ent) && vyxCrestIsOwnedByPlayer(ent, player)) {
        ent.potionEffects.add('minecraft:strength', 45, 0, true, false)
      }
    }
  }
}

ServerEvents.tick(event => {
  var hooks = global.vyxCombatHooks
  if (hooks && (!hooks.pipeline || !hooks.pipeline._vyxCrestWrapped) && !Array.isArray(hooks.incomingHooks)) {
    vyxCrestAttachDamageHooks()
  }

  var tick = Number(event.server.tickCount)
  if (tick % 20 !== 0) return

  // Prune expired Arcane Archer marks periodically
  if (tick % 200 === 0 && vyxCrestArcaneMarks.size > 0) {
    var now = vyxCrestNow(event.server)
    vyxCrestArcaneMarks.forEach(function (val, key) {
      if (now > val.expiresAt) vyxCrestArcaneMarks.delete(key)
    })
  }

  try {
    var players = event.server.players
    for (var i = 0; i < players.length; i++) {
      var p = players[i]
      if (p && p.isAlive() && !p.isSpectator()) {
        vyxCrestTickPlayer(p)
      }
    }
  } catch (e) {
    vyxCrestErr('serverTick', e)
  }
})
