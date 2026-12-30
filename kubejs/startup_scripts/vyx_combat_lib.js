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

// Party scaling multiplier for N living survival players within 64 blocks:
// +30% per extra player beyond the first, capped at +120% (2.20x at 5+ players).
global.vyxPartyFactor = function (count) {
  var n = Math.floor(Number(count) || 0)
  if (n <= 1) return 1.0
  return 1.0 + Math.min((n - 1) * 0.30, 1.20)
}

// Resolves a boss's effective scaling targets solely from global.VYX_BOSSES & global.VYX_BOSS_TIER_STATS.
global.vyxGetBossTarget = function (entityId) {
  var bosses = global.VYX_BOSSES
  var tiers = global.VYX_BOSS_TIER_STATS
  if (!bosses || !tiers) return null
  var boss = bosses[entityId]
  if (!boss) return null
  var t = tiers[boss.tier]
  if (!t) return null

  var mini = !!boss.mini
  var hp = boss.hp != null
    ? Number(boss.hp)
    : (mini ? 1.0 + (Number(t.hp) - 1.0) * 0.5 : Number(t.hp))
  var dmg = boss.dmg != null
    ? Number(boss.dmg)
    : (mini ? 1.0 + (Number(t.dmg) - 1.0) * 0.5 : Number(t.dmg))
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
  }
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
  } catch (e) {}
  try {
    if (source.type != null) return String(source.type).toLowerCase()
  } catch (e) {}
  try {
    if (typeof source.getType === 'function') return String(source.getType()).toLowerCase()
  } catch (e) {}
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
  } catch (e) {}
  return false
}

global.vyxGetEffectiveOverflow = function (entity) {
  if (!entity) return 1.0
  try {
    var ov = Number(entity.persistentData.getDouble('vyx_overflow'))
    return ov > 1.0 ? ov : 1.0
  } catch (e) {
    return 1.0
  }
}

// Single-hit boss damage cap as a fraction of EFFECTIVE max HP (maxHealth * vyx_overflow).
global.vyxCapBossHit = function (target, damage, attacker, source) {
  if (!target || !target.isLiving()) return damage
  if (attacker && attacker.isCreative()) return damage
  if (global.vyxIsBypassDamage(source)) return damage
  var hitCap = 0
  if (target.persistentData.getBoolean('vyx_ascendant')) {
    var asc = (global.VYX_ASCENDANTS || {})[String(target.persistentData.getString('vyx_asc_id'))]
    var stats = asc && global.VYX_BOSS_TIER_STATS[Math.min(5, Number(asc.tier))]
    hitCap = stats ? Number(stats.hitCap || 0) : 0
  } else {
    var info = global.vyxGetBossTarget(String(target.type))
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
  let cache = global.vyxCombatHooks.magicTypes
  if (cache[id] === undefined) {
    let tagged = false
    source.typeHolder().tags().forEach(tag => {
      if (String(tag).indexOf('c:is_magic]') >= 0) tagged = true
    })
    cache[id] = tagged
  }
  return cache[id]
}

let vyxPipelineLogged = false
function vyxPipelineErr(e) {
  if (vyxPipelineLogged) return
  vyxPipelineLogged = true
  console.error('[Vyx CombatLib] damage pipeline: ' + e)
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
    if (before !== null && original > 0 && Math.abs(before - original) > 0.001 && vyxIsRebuiltByLodestone(event.getSource())) {
      event.setNewDamage(Number(event.getNewDamage()) * (before / original))
    }
  } catch (e) {
    vyxPipelineErr(e)
  }
  if (global.vyxCombatHooks.pipeline) global.vyxCombatHooks.pipeline(event)
})
