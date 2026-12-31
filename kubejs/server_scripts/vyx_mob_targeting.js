// Vyx-Craft Dynamic Mob Retargeting & Chase Leash (NeoForge 1.21.1 · KubeJS 7)
// Fixes two multiplayer/exploration frustrations across vanilla AND modded mobs:
//   1. Mobs can smoothly switch aggro to a different player who attacks them or
//      moves significantly closer (with a short cooldown to prevent thrashing).
//   2. Mobs cleanly drop aggro and stop chasing once their targeted player gets
//      too far away (38 blocks for regular mobs, 56 blocks for bosses).
// Never turns passive/neutral mobs hostile — only manages mobs already targeting a player.

var VyxMobClass = Java.loadClass('net.minecraft.world.entity.Mob')

// Current target of any mob, or null. Use this instead of `mob.target`: some mods (Legendary Monsters)
// add their own target() method that hides the property, and brain-driven mobs answer null to getTarget().
function vyxTargetOf(mob) {
  if (!mob) return null
  var t = typeof mob.getTarget === 'function' ? mob.getTarget() : null
  if (t) return t
  t = mob.target
  return t && typeof t !== 'function' ? t : null
}

// ServerLevel.getGameTime() is not reachable from KubeJS; the level data has the same counter.
function vyxGameTime(level) {
  return Number(level.getLevelData().getGameTime())
}

var vyxTargetingErrors = {}
function vyxTargetingErr(where, e) {
  if (vyxTargetingErrors[where]) return
  vyxTargetingErrors[where] = true
  console.error('[Vyx Mob Targeting] ' + where + ': ' + e)
}

function vyxIsValidPlayerTarget(player) {
  if (!player || !player.isPlayer()) return false
  if (!player.isAlive()) return false
  if (player.isSpectator() || player.isCreative()) return false
  return true
}

function vyxIsBossMob(mob) {
  return mob.getMaxHealth() >= 150.0
}

function vyxIsTamedMob(mob) {
  try {
    return typeof mob.isTame === 'function' && mob.isTame()
  } catch (e) {
    return false
  }
}

// 1. Threat switch on hit: when a different player damages a mob that is already
//    targeting a player, let the mob switch to the new attacker.
EntityEvents.afterHurt(function (event) {
  try {
    var entity = event.entity
    if (!entity || !(entity instanceof VyxMobClass)) return
    if (!entity.isAlive() || vyxIsTamedMob(entity)) return

    var current = vyxTargetOf(entity)
    if (!current || !current.isPlayer()) return

    var source = event.source
    if (!source) return
    var attacker = source.player
    if (!vyxIsValidPlayerTarget(attacker)) return
    if (attacker === current) return

    var level = entity.level
    if (!level || level.isClientSide()) return

    var isBoss = vyxIsBossMob(entity)
    var maxSwitchDist = isBoss ? 52.0 : 34.0
    var attackerDistSq = entity.distanceToSqr(attacker)
    if (attackerDistSq > maxSwitchDist * maxSwitchDist) return

    var now = vyxGameTime(level)
    var pdata = entity.getPersistentData()
    var lastSwitch = pdata.getLong('vyx_retarget_tick')
    var currentInvalid = !vyxIsValidPlayerTarget(current) || String(current.level.dimension) !== String(level.dimension)
    var currentDistSq = currentInvalid ? 1e12 : entity.distanceToSqr(current)
    var maxChase = isBoss ? 56.0 : 38.0

    // Prevent rapid back-and-forth thrashing unless current target is gone/too far
    if (!currentInvalid && currentDistSq <= maxChase * maxChase && (now - lastSwitch) < 25) {
      return
    }

    // Switch to a closer attacker. A ranged attacker takes over only when the current target keeps out of
    // reach (over 10 blocks): otherwise archers and mages would pull every mob off the tank in front of it.
    if (
      currentInvalid ||
      attackerDistSq < currentDistSq ||
      (currentDistSq > 100.0 && (now - lastSwitch) >= 40)
    ) {
      entity.setTarget(attacker)
      pdata.putLong('vyx_retarget_tick', now)
    }
  } catch (e) {
    vyxTargetingErr('afterHurt', e)
  }
})

// 2. Periodic leash & proximity retarget (once per second per active dimension)
LevelEvents.tick(function (event) {
  try {
    var level = event.level
    if (!level || level.isClientSide()) return

    var now = vyxGameTime(level)
    if (now % 20 !== 7) return // off the shared 20-tick beat of the other scripts

    var players = level.players
    if (!players || players.isEmpty()) return

    var validPlayers = []
    for (var pi = 0; pi < players.size(); pi++) {
      var p = players.get(pi)
      if (vyxIsValidPlayerTarget(p)) {
        validPlayers.push(p)
      }
    }

    var it = level.getAllEntities().iterator()
    while (it.hasNext()) {
      var entity = it.next()
      if (!(entity instanceof VyxMobClass)) continue
      if (!entity.isAlive() || vyxIsTamedMob(entity)) continue

      var target = vyxTargetOf(entity)
      if (!target || !target.isPlayer()) continue

      var isBoss = vyxIsBossMob(entity)
      var maxChase = isBoss ? 56.0 : 38.0
      var maxChaseSq = maxChase * maxChase
      var retargetMax = isBoss ? 28.0 : 22.0
      var retargetMaxSq = retargetMax * retargetMax
      var proximityAdvantage = isBoss ? 6.0 : 4.5

      var targetInvalid = !vyxIsValidPlayerTarget(target) || String(target.level.dimension) !== String(level.dimension)
      var currentDistSq = targetInvalid ? 1e12 : entity.distanceToSqr(target)

      // Find the closest other valid player with line of sight
      var bestPlayer = null
      var bestDistSq = retargetMaxSq
      for (var j = 0; j < validPlayers.length; j++) {
        var candidate = validPlayers[j]
        if (candidate === target) continue
        var dSq = entity.distanceToSqr(candidate)
        if (dSq < bestDistSq && entity.hasLineOfSight(candidate)) {
          bestDistSq = dSq
          bestPlayer = candidate
        }
      }

      var pdata = entity.getPersistentData()

      // Case A: Targeted player is gone or too far away -> hand off or drop aggro completely
      if (targetInvalid || currentDistSq > maxChaseSq) {
        if (bestPlayer !== null) {
          entity.setTarget(bestPlayer)
          pdata.putLong('vyx_retarget_tick', now)
        } else {
          entity.setTarget(null)
          entity.setLastHurtByMob(null)
          var nav = entity.getNavigation()
          if (nav) nav.stop()
        }
        continue
      }

      // Case B: Another player is noticeably closer & visible -> switch aggro smoothly
      if (bestPlayer !== null && (now - pdata.getLong('vyx_retarget_tick')) >= 50) {
        var currentDist = Math.sqrt(currentDistSq)
        var bestDist = Math.sqrt(bestDistSq)
        if (bestDist + proximityAdvantage < currentDist) {
          entity.setTarget(bestPlayer)
          pdata.putLong('vyx_retarget_tick', now)
        }
      }
    }
  } catch (e) {
    vyxTargetingErr('leash', e)
  }
})
