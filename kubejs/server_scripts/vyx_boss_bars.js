// Vyx-Craft server-side boss bars for non-native bosses and custom Ascendant bosses.
// Creates net.minecraft.server.level.ServerBossEvent instances keyed by translation
// component so Enhanced Boss Bars (client) can match themed frames to each boss.

const ServerBossEvent = Java.loadClass('net.minecraft.server.level.ServerBossEvent')
const BossBarColor = Java.loadClass('net.minecraft.world.BossEvent$BossBarColor')
const BossBarOverlay = Java.loadClass('net.minecraft.world.BossEvent$BossBarOverlay')
const ServerLifecycleHooks = Java.loadClass('net.neoforged.neoforge.server.ServerLifecycleHooks')

const VYX_BAR_RANGE = 56
const VYX_BAR_RANGE_SQ = VYX_BAR_RANGE * VYX_BAR_RANGE
const VYX_MINI_COMBAT_TICKS = 200 // 10 seconds
const VYX_UPDATE_INTERVAL = 5

const VYX_COLOR_MAP = {
  PINK: BossBarColor.PINK,
  BLUE: BossBarColor.BLUE,
  RED: BossBarColor.RED,
  GREEN: BossBarColor.GREEN,
  YELLOW: BossBarColor.YELLOW,
  PURPLE: BossBarColor.PURPLE,
  WHITE: BossBarColor.WHITE,
}

const VYX_IAF_DRAGONS = {
  'iceandfire:fire_dragon': true,
  'iceandfire:ice_dragon': true,
  'iceandfire:lightning_dragon': true,
}

let vyxLoggedError = false
function vyxBarLogError(err) {
  if (!vyxLoggedError) {
    vyxLoggedError = true
    console.error('[Vyx boss_bars] ' + err)
  }
}

// Persist active bar map across /reload on a non-enumerable property of a
// startup-owned object so /reload can always remove stale ServerBossEvents.
function getVyxBarStore() {
  var host = global.VYX_BOSS_TIER_STATS
  if (!host) return { entries: {}, hurtTick: {} }
  if (!host._vyxBossBarStore) {
    Object.defineProperty(host, '_vyxBossBarStore', {
      value: { entries: {}, hurtTick: {} },
      enumerable: false,
      writable: true,
      configurable: true,
    })
  }
  return host._vyxBossBarStore
}

function clearAllVyxBars(store) {
  var entries = store.entries
  var keys = Object.keys(entries)
  for (var i = 0; i < keys.length; i++) {
    var rec = entries[keys[i]]
    if (rec && rec.bar) {
      try {
        rec.bar.removeAllPlayers()
        rec.bar.setVisible(false)
      } catch (e) {
        vyxBarLogError(e)
      }
    }
    delete entries[keys[i]]
  }
  store.hurtTick = {}
}

const VYX_BAR_STORE = getVyxBarStore()
clearAllVyxBars(VYX_BAR_STORE)

function parseBarColor(name) {
  if (!name) return BossBarColor.RED
  var upper = String(name).toUpperCase()
  return VYX_COLOR_MAP[upper] || BossBarColor.RED
}

function isDragonEligible(entity, typeId) {
  if (!VYX_IAF_DRAGONS[typeId]) return true
  try {
    if (typeof entity.isTame === 'function' && entity.isTame()) return false
    if (typeof entity.isModelDead === 'function' && entity.isModelDead()) return false
    if (typeof entity.isMobDead === 'function' && entity.isMobDead()) return false
    if (typeof entity.getDeathStage === 'function' && Number(entity.getDeathStage()) > 0) return false
    if (typeof entity.getDragonStage === 'function' && Number(entity.getDragonStage()) < 3) return false
    return true
  } catch (e) {
    vyxBarLogError(e)
    return false
  }
}

function getBossBarSpec(entity) {
  if (!entity || !entity.isLiving || !entity.isLiving()) return null
  var pdata = entity.persistentData
  if (pdata && pdata.contains('vyx_bar_key') && pdata.contains('vyx_bar_color')) {
    var customKey = String(pdata.getString('vyx_bar_key'))
    var customColor = String(pdata.getString('vyx_bar_color'))
    if (customKey.length > 0) {
      var hasPhase = pdata.contains('vyx_bar_phase')
      return {
        external: true,
        mini: false,
        titleKey: customKey,
        color: parseBarColor(customColor),
        overlay: hasPhase ? BossBarOverlay.NOTCHED_6 : BossBarOverlay.PROGRESS,
      }
    }
  }
  var typeId = String(entity.type)
  if (global.vyxIsPlayerServantOrPet(entity)) return null
  var def = global.vyxGetBossDef(entity)
  if (!def || def.native) return null
  if (!isDragonEligible(entity, typeId)) return null
  var dotKey = def.id ? ('entity.' + def.id.replace(':', '.')) : ('entity.' + typeId.replace(':', '.'))
  return {
    external: false,
    mini: Boolean(def.mini),
    titleKey: dotKey,
    // Named structure bosses (ad_astra_more_structures) have no lang entry for that key;
    // their display name is the title Enhanced Boss Bars matches on.
    name: def.name ? String(def.name) : null,
    color: parseBarColor(def.color),
    overlay: BossBarOverlay.PROGRESS,
  }
}

function buildBarTitle(entity, spec) {
  if (spec.external) {
    return Component.translatable(spec.titleKey)
  }
  if (entity.hasCustomName()) {
    return entity.getCustomName()
  }
  if (spec.name) {
    return Component.literal(spec.name)
  }
  return Component.translatable(spec.titleKey)
}

function removeTrackedBar(uuidStr) {
  var rec = VYX_BAR_STORE.entries[uuidStr]
  if (!rec) return
  try {
    rec.bar.removeAllPlayers()
    rec.bar.setVisible(false)
  } catch (e) {
    vyxBarLogError(e)
  }
  delete VYX_BAR_STORE.entries[uuidStr]
  delete VYX_BAR_STORE.hurtTick[uuidStr]
}

function trackEntity(entity) {
  if (!entity || !entity.isLiving || !entity.isLiving()) return
  if (!entity.isAlive() || entity.isRemoved()) return
  var spec = getBossBarSpec(entity)
  if (!spec) return
  var uuidStr = String(entity.uuid)
  var existing = VYX_BAR_STORE.entries[uuidStr]
  if (existing) {
    existing.entity = entity
    existing.spec = spec
    return
  }
  try {
    var title = buildBarTitle(entity, spec)
    var bar = new ServerBossEvent(title, spec.color, spec.overlay)
    var maxHp = Math.max(1, Number(entity.getMaxHealth()))
    var hp = Math.max(0, Math.min(maxHp, Number(entity.getHealth())))
    bar.setProgress(hp / maxHp)
    bar.setVisible(true)
    VYX_BAR_STORE.entries[uuidStr] = {
      entity: entity,
      bar: bar,
      spec: spec,
      typeId: String(entity.type),
      lastTitleKey: spec.titleKey,
      hadCustomName: entity.hasCustomName(),
      players: {},
    }
  } catch (e) {
    vyxBarLogError(e)
  }
}

function isEntityTargetingPlayer(entity) {
  try {
    var tgt = vyxTargetOf(entity)
    if (tgt && tgt.isPlayer && tgt.isPlayer()) return true
  } catch (e) {}
  return false
}

function entityHasTarget(entity) {
  try {
    if (vyxTargetOf(entity)) return true
  } catch (e) {}
  return false
}

function canSee(player, entity) {
  try {
    if (typeof player.hasLineOfSight === 'function' && player.hasLineOfSight(entity)) return true
    if (typeof entity.hasLineOfSight === 'function' && entity.hasLineOfSight(player)) return true
  } catch (e) {}
  return false
}

function updateTrackedBars(server) {
  var entries = VYX_BAR_STORE.entries
  var keys = Object.keys(entries)
  if (keys.length === 0) return

  var nowTick = Number(server.tickCount)
  for (var i = 0; i < keys.length; i++) {
    var uuidStr = keys[i]
    var rec = entries[uuidStr]
    if (!rec) continue
    var entity = rec.entity

    if (!entity || entity.isRemoved() || !entity.isAlive() || Number(entity.getHealth()) <= 0) {
      removeTrackedBar(uuidStr)
      continue
    }

    if (!isDragonEligible(entity, rec.typeId)) {
      removeTrackedBar(uuidStr)
      continue
    }

    // Re-check external persistentData in case an Ascendant boss updated phase/key.
    var freshSpec = getBossBarSpec(entity)
    if (!freshSpec) {
      removeTrackedBar(uuidStr)
      continue
    }
    if (freshSpec.titleKey !== rec.lastTitleKey || entity.hasCustomName() !== rec.hadCustomName) {
      rec.spec = freshSpec
      rec.lastTitleKey = freshSpec.titleKey
      rec.hadCustomName = entity.hasCustomName()
      rec.bar.setName(buildBarTitle(entity, freshSpec))
      rec.bar.setColor(freshSpec.color)
      rec.bar.setOverlay(freshSpec.overlay)
    }

    var maxHp = Math.max(1, Number(entity.getMaxHealth()))
    var hp = Math.max(0, Math.min(maxHp, Number(entity.getHealth())))
    rec.bar.setProgress(hp / maxHp)

    var level = entity.level
    if (!level) {
      removeTrackedBar(uuidStr)
      continue
    }

    var dimId = String(level.dimension)
    var ex = Number(entity.x)
    var ey = Number(entity.y)
    var ez = Number(entity.z)

    var mini = rec.spec.mini
    var lastHurt = VYX_BAR_STORE.hurtTick[uuidStr] || -999999
    var hurtRecently = (nowTick - lastHurt) <= VYX_MINI_COMBAT_TICKS
    var miniActive = !mini || hurtRecently || isEntityTargetingPlayer(entity)
    var bossHasTarget = entityHasTarget(entity)

    var desired = {}
    if (miniActive) {
      var levelPlayers = typeof level.players === 'function' ? level.players() : level.players
      var playerCount = typeof levelPlayers.size === 'function' ? Number(levelPlayers.size()) : levelPlayers.length
      for (var p = 0; p < playerCount; p++) {
        var player = typeof levelPlayers.get === 'function' ? levelPlayers.get(p) : levelPlayers[p]
        if (!player || player.isRemoved() || !player.isAlive()) continue
        if (String(player.level.dimension) !== dimId) continue
        var dx = Number(player.x) - ex
        var dy = Number(player.y) - ey
        var dz = Number(player.z) - ez
        if (dx * dx + dy * dy + dz * dz > VYX_BAR_RANGE_SQ) continue

        if (!mini && !bossHasTarget && !hurtRecently && !canSee(player, entity)) {
          continue
        }
        var pId = String(player.uuid)
        desired[pId] = player
      }
    }

    // Remove players who left range, changed dimension, died, or lost visibility.
    var currentIds = Object.keys(rec.players)
    for (var c = 0; c < currentIds.length; c++) {
      var cid = currentIds[c]
      if (!desired[cid]) {
        try {
          rec.bar.removePlayer(rec.players[cid])
        } catch (e) {
          vyxBarLogError(e)
        }
        delete rec.players[cid]
      }
    }

    // Add newly eligible players.
    var desiredIds = Object.keys(desired)
    for (var d = 0; d < desiredIds.length; d++) {
      var did = desiredIds[d]
      // A respawned player is a new object with the same UUID and needs the bar sent again.
      if (rec.players[did] !== desired[did]) {
        try {
          if (rec.players[did]) rec.bar.removePlayer(rec.players[did])
          rec.bar.addPlayer(desired[did])
          rec.players[did] = desired[did]
        } catch (e) {
          vyxBarLogError(e)
        }
      }
    }
  }
}

// Rebuild tracked bosses on /reload for entities already loaded in the world.
try {
  var runningServer = ServerLifecycleHooks.getCurrentServer()
  if (runningServer) {
    var levels = runningServer.getAllLevels()
    var it = levels.iterator()
    while (it.hasNext()) {
      var lvl = it.next()
      var entIt = lvl.getAllEntities().iterator()
      while (entIt.hasNext()) {
        var ent = entIt.next()
        if (ent && ent.isLiving && ent.isLiving()) {
          trackEntity(ent)
        }
      }
    }
  }
} catch (e) {
  vyxBarLogError(e)
}

EntityEvents.spawned(event => {
  try {
    var entity = event.entity
    if (!entity || !entity.isLiving || !entity.isLiving()) return
    trackEntity(entity)
  } catch (e) {
    vyxBarLogError(e)
  }
})

EntityEvents.afterHurt(event => {
  try {
    var entity = event.entity
    if (!entity || !entity.isLiving || !entity.isLiving()) return
    var uuidStr = String(entity.uuid)
    if (!VYX_BAR_STORE.entries[uuidStr]) {
      trackEntity(entity)
    }
    if (VYX_BAR_STORE.entries[uuidStr] && entity.server) {
      VYX_BAR_STORE.hurtTick[uuidStr] = Number(entity.server.tickCount)
    }
  } catch (e) {
    vyxBarLogError(e)
  }
})

EntityEvents.death(event => {
  try {
    var entity = event.entity
    if (!entity) return
    removeTrackedBar(String(entity.uuid))
  } catch (e) {
    vyxBarLogError(e)
  }
})

PlayerEvents.loggedOut(event => {
  try {
    var player = event.player
    if (!player) return
    var pId = String(player.uuid)
    var entries = VYX_BAR_STORE.entries
    var keys = Object.keys(entries)
    for (var i = 0; i < keys.length; i++) {
      var rec = entries[keys[i]]
      if (rec && rec.players[pId]) {
        rec.bar.removePlayer(rec.players[pId])
        delete rec.players[pId]
      }
    }
  } catch (e) {
    vyxBarLogError(e)
  }
})

ServerEvents.tick(event => {
  if (Object.keys(VYX_BAR_STORE.entries).length === 0) return
  if (event.server.tickCount % VYX_UPDATE_INTERVAL !== 0) return
  try {
    updateTrackedBars(event.server)
  } catch (e) {
    vyxBarLogError(e)
  }
})

ServerEvents.unloaded(event => {
  clearAllVyxBars(VYX_BAR_STORE)
})
