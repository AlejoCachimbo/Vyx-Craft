// Vyx-Craft Shared Combat Helpers & Pipeline Hooks (NeoForge 1.21.1 · KubeJS 7)
// Startup script: owns `global` helpers and hook registry read/populated by server scripts.

global.vyxCombatHooks = {
  magicBonus: null,
  rangedBonus: null,
  partyLock: null,
  ascendantShield: null,
  pipeline: null,
  magicTypes: {},
}

// Warn, never error: KubeJS refuses to start the game when a startup script logs an error.
// First occurrence per context only: several of these catches run on every damage event.
var vyxLibErrContexts = {}
function vyxLibErr(ctx, e) {
  if (vyxLibErrContexts[ctx]) return
  vyxLibErrContexts[ctx] = true
  console.warn('[Vyx CombatLib] ' + ctx + ': ' + e)
}

// Party scaling multiplier for N living survival players within 64 blocks:
// +30% per extra player beyond the first, capped at +120% (2.20x at 5+ players).
global.vyxPartyFactor = function (count) {
  var n = Math.floor(Number(count) || 0)
  if (n <= 1) return 1.0
  return 1.0 + Math.min((n - 1) * 0.30, 1.20)
}

// Resolves a boss definition into effective scaling targets from VYX_BOSS_TIER_STATS.
function vyxBuildBossTarget(boss) {
  var tiers = global.VYX_BOSS_TIER_STATS
  if (!boss || !tiers) return null
  var t = tiers[boss.tier]
  if (!t) return null

  var mini = !!boss.mini
  var hp = boss.hp != null
    ? Number(boss.hp)
    : (mini ? 1.0 + (Number(t.hp) - 1.0) * 0.5 : Number(t.hp))
  if (!isFinite(hp) || hp <= 0) hp = mini ? 1.0 + (Number(t.hp) - 1.0) * 0.5 : Number(t.hp)
  if (!isFinite(hp) || hp <= 0) hp = 1.0
  var dmg = boss.dmg != null
    ? Number(boss.dmg)
    : (mini ? 1.0 + (Number(t.dmg) - 1.0) * 0.5 : Number(t.dmg))
  if (!isFinite(dmg) || dmg <= 0) dmg = mini ? 1.0 + (Number(t.dmg) - 1.0) * 0.5 : Number(t.dmg)
  if (!isFinite(dmg) || dmg <= 0) dmg = 1.0
  var armorAdd = mini
    ? Math.max(1, Math.floor(Number(t.armorAdd) * 0.5))
    : Number(t.armorAdd)
  var hitCap = boss.noCap ? 0 : Number(t.hitCap || 0)

  return {
    tier: boss.tier,
    hp: hp,
    dmg: dmg,
    armorAdd: armorAdd,
    hitCap: hitCap,
    noCap: !!boss.noCap,
    mini: mini,
    native: !!boss.native,
    hpMin: boss.free ? 0 : Number(t.hpMin) * (mini ? 0.5 : 1.0),
    hpMax: boss.free ? Infinity : Number(t.hpMax) * (mini ? 0.5 : 1.0),
    dmgMax: boss.free ? Infinity : Number(t.dmgMax),
    armorMax: boss.free ? Infinity : Number(t.armorMax),
  }
}

global.vyxGetBossTarget = function (entityId) {
  var bosses = global.VYX_BOSSES
  if (!bosses) return null
  return vyxBuildBossTarget(bosses[entityId])
}

var vyxNamedBossTypes = null
// Matches either a standard entity-type boss (VYX_BOSSES) or a named structure boss (VYX_NAMED_BOSSES).
global.vyxGetBossDef = function (entity) {
  if (!entity) return null
  var typeId = String(entity.type)
  var bosses = global.VYX_BOSSES
  if (bosses && bosses[typeId]) return bosses[typeId]

  var named = global.VYX_NAMED_BOSSES
  if (!named) return null
  // Runs on every hit in the world: only a handful of mob types can be a named boss, so skip the rest early.
  if (!vyxNamedBossTypes) {
    vyxNamedBossTypes = {}
    Object.keys(named).forEach(function (k) { vyxNamedBossTypes[named[k].entityType] = true })
  }
  if (!vyxNamedBossTypes[typeId]) return null
  try {
    if (typeof entity.getLootTable === 'function') {
      var ltKey = entity.getLootTable()
      if (ltKey && typeof ltKey.location === 'function') {
        var ltId = String(ltKey.location())
        if (named[ltId]) return named[ltId]
      }
    }
  } catch (e) { vyxLibErr('bossLootTable', e) }

  try {
    if (entity.hasCustomName && entity.hasCustomName()) {
      var dimId = entity.level ? String(entity.level.dimension) : ''
      if (dimId.indexOf('ad_astra:') === 0) {
        var cname = String(entity.getCustomName().getString())
        var keys = Object.keys(named)
        for (var i = 0; i < keys.length; i++) {
          var def = named[keys[i]]
          if (def.name === cname && (!def.entityType || def.entityType === typeId)) {
            return def
          }
        }
      }
    }
  } catch (e) { vyxLibErr('bossCustomName', e) }
  return null
}

global.vyxGetBossTargetForEntity = function (entity) {
  return vyxBuildBossTarget(global.vyxGetBossDef(entity))
}

let VyxGoetyIOwned = null
let VyxVampMinion = null
let VyxMcEnemy = null
try { VyxGoetyIOwned = Java.loadClass('com.Polarice3.Goety.api.entities.IOwned') } catch (e) { vyxLibErr('loadGoetyIOwned', e) }
try { VyxVampMinion = Java.loadClass('de.teamlapen.vampirism.api.entity.minion.IMinionEntity') } catch (e) { vyxLibErr('loadVampMinion', e) }
try { VyxMcEnemy = Java.loadClass('net.minecraft.world.entity.monster.Enemy') } catch (e) { vyxLibErr('loadMcEnemy', e) }

// True for tamed pets, Goety servants (player-owned or ally types), and Vampirism/Werewolves minions.
// Never scales player-owned servants or minions.
global.vyxIsPlayerServantOrPet = function (entity) {
  if (!entity) return false
  try {
    if (typeof entity.isTame === 'function' && entity.isTame()) return true
    if (typeof entity.getOwnerUUID === 'function' && entity.getOwnerUUID() != null) return true
  } catch (e) { vyxLibErr('servantTameOwner', e) }
  try {
    if (VyxVampMinion && entity instanceof VyxVampMinion) return true
  } catch (e) { vyxLibErr('servantVampMinion', e) }
  try {
    if (VyxGoetyIOwned && entity instanceof VyxGoetyIOwned) {
      if (entity.getOwnerId() != null || entity.getTrueOwner() != null) return true
      if (!entity.isHostile() && !(VyxMcEnemy && entity instanceof VyxMcEnemy)) return true
    }
  } catch (e) { vyxLibErr('servantGoetyOwned', e) }
  try {
    var tid = String(entity.type)
    if (tid.indexOf('goetyiron:') === 0) return true
    if (tid.indexOf('goety_cataclysm:') === 0 && tid !== 'goety_cataclysm:draugr_necromancer') return true
    if (tid.indexOf('goety:') === 0 && tid.indexOf('_servant') > 0) return true
    if (tid === 'vampirism:vampire_minion' || tid === 'vampirism:hunter_minion' || tid === 'werewolves:werewolf_minion') return true
  } catch (e) { vyxLibErr('servantTypeId', e) }
  return false
}

global.vyxGetDamageTypeId = function (source) {
  if (!source) return ''
  try {
    var holder = source.typeHolder()
    if (holder) {
      var keyOpt = holder.unwrapKey()
      if (keyOpt && keyOpt.isPresent()) {
        return String(keyOpt.get().location()).toLowerCase()
      }
    }
  } catch (e) { vyxLibErr('dmgTypeHolder', e) }
  try {
    if (source.type != null) return String(source.type).toLowerCase()
  } catch (e) { vyxLibErr('dmgTypeRaw', e) }
  try {
    if (typeof source.getType === 'function') return String(source.getType()).toLowerCase()
  } catch (e) { vyxLibErr('dmgTypeGetType', e) }
  return ''
}

global.vyxIsBypassDamage = function (source) {
  if (!source) return false
  var tid = global.vyxGetDamageTypeId(source)
  if (
    tid === 'minecraft:out_of_world' ||
    tid === 'minecraft:generic_kill' ||
    tid === 'outofworld' ||
    tid === 'generickill' ||
    tid === 'fell_out_of_world'
  ) {
    return true
  }
  try {
    var raw = String(source.type || '').toLowerCase()
    if (raw === 'outofworld' || raw === 'generickill') return true
  } catch (e) { vyxLibErr('bypassRaw', e) }
  return false
}

global.vyxGetEffectiveOverflow = function (entity) {
  if (!entity) return 1.0
  try {
    var ov = Number(entity.persistentData.getDouble('vyx_overflow'))
    return isFinite(ov) && ov > 1.0 ? ov : 1.0
  } catch (e) {
    return 1.0
  }
}

// Single-hit boss damage cap as a fraction of effective max HP (real maxHealth; legacy vyx_overflow supported).
global.vyxCapBossHit = function (target, damage, attacker, source) {
  if (!target || !target.isLiving()) return damage
  if (!isFinite(damage)) return damage
  if (attacker && typeof attacker.isCreative === 'function' && attacker.isCreative()) return damage
  if (global.vyxIsBypassDamage(source)) return damage
  var hitCap = 0
  if (target.persistentData.getBoolean('vyx_ascendant')) {
    var asc = (global.VYX_ASCENDANTS || {})[String(target.persistentData.getString('vyx_asc_id'))]
    var stats = asc && global.VYX_BOSS_TIER_STATS[Math.min(5, Number(asc.tier))]
    hitCap = stats ? Number(stats.hitCap || 0) : 0
  } else {
    var info = global.vyxGetBossTargetForEntity(target)
    hitCap = info ? Number(info.hitCap || 0) : 0
  }
  if (hitCap <= 0) return damage
  var maxHp = Number(target.getMaxHealth()) * global.vyxGetEffectiveOverflow(target)
  if (!maxHp || maxHp <= 0) return damage
  var cap = Math.max(15.0, maxHp * hitCap)
  return damage > cap ? cap : damage
}

// Lodestone (Malum) rebuilds every #c:is_magic hit from the ORIGINAL damage inside LivingDamageEvent.Pre,
// which discards armour, Protection, L2Hostility and anything KubeJS set in beforeHurt. We remember the
// reduced value at HIGHEST, restore the lost ratio at LOWEST, and only then run the Vyx pipeline.
const VyxDamagePre = Java.loadClass('net.neoforged.neoforge.event.entity.living.LivingDamageEvent$Pre')
const vyxDamageStack = [] // damage events nest (thorns, chained procs), so this is a stack

// Cached per damage type; the server script clears the cache on every /reload.
function vyxIsRebuiltByLodestone(source) {
  let id = global.vyxGetDamageTypeId(source)
  if (!id) return false
  let cache = global.vyxCombatHooks.magicTypes
  if (cache[id] === undefined) {
    let tagged = false
    source.typeHolder().tags().forEach(tag => {
      var tagId = String(tag)
      try { if (tag.location) tagId = String(tag.location()) } catch (te) { vyxLibErr('lodestoneTagLoc', te) }
      if (tagId === 'c:is_magic' || tagId.indexOf('c:is_magic]') >= 0) tagged = true
    })
    cache[id] = tagged
  }
  return cache[id]
}

let vyxPipelineLogged = false
function vyxPipelineErr(e) {
  if (vyxPipelineLogged) return
  vyxPipelineLogged = true
  console.warn('[Vyx CombatLib] damage pipeline: ' + e)
}

NativeEvents.onEvent('highest', VyxDamagePre, event => {
  if (vyxDamageStack.length > 64) vyxDamageStack.length = 0
  vyxDamageStack.push({ container: event.getContainer(), dmg: Number(event.getNewDamage()) })
})

NativeEvents.onEvent('lowest', VyxDamagePre, event => {
  try {
    let container = event.getContainer()
    let before = null
    while (vyxDamageStack.length > 0) {
      let top = vyxDamageStack.pop()
      if (top.container === container) {
        before = top.dmg
        break
      }
    }
    let original = Number(event.getOriginalDamage())
    if (before !== null && isFinite(before) && original > 0 && Math.abs(before - original) > 0.001 && vyxIsRebuiltByLodestone(event.getSource())) {
      event.setNewDamage(Number(event.getNewDamage()) * (before / original))
    }
  } catch (e) {
    vyxPipelineErr(e)
  }
  if (global.vyxCombatHooks.pipeline) global.vyxCombatHooks.pipeline(event)
})
