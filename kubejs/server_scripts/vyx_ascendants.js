// Vyx-Craft Ascendant Bosses Engine (NeoForge 1.21.1 · KubeJS 7)
// Data-driven from global.VYX_ASCENDANTS (startup_scripts/vyx_ascendant_data.js).
// Does NOT draw boss bars (handled externally from persistentData vyx_bar_*).
// Does NOT modify damage in beforeHurt (shared pipeline in vyx_damage_unification.js + global.vyxCombatHooks.ascendantShield).

var VyxFTBChunksAPI = null
var VyxChunkDimPos = null
var VyxLHMiscs = null
var VyxPlayerReviveServer = null
var VyxMemoryModuleType = null
var VyxItemEntity = null
var VyxVec3 = null
var VyxBlockPos = null
var VyxLoggedErrors = {}

function vyxAscLogOnce(key, err) {
  if (VyxLoggedErrors[key]) return
  VyxLoggedErrors[key] = true
  console.error('[Vyx Ascendants] ' + key + ': ' + err)
}

try {
  VyxFTBChunksAPI = Java.loadClass('dev.ftb.mods.ftbchunks.api.FTBChunksAPI')
  VyxChunkDimPos = Java.loadClass('dev.ftb.mods.ftblibrary.math.ChunkDimPos')
} catch (e) {
  vyxAscLogOnce('load_ftbchunks', e)
}

try {
  VyxLHMiscs = Java.loadClass('dev.xkmc.l2hostility.init.registrate.LHMiscs')
} catch (e) {
  vyxAscLogOnce('load_l2hostility', e)
}

try {
  VyxPlayerReviveServer = Java.loadClass('team.creative.playerrevive.server.PlayerReviveServer')
} catch (e) {
  vyxAscLogOnce('load_playerrevive', e)
}

try {
  VyxMemoryModuleType = Java.loadClass('net.minecraft.world.entity.ai.memory.MemoryModuleType')
} catch (e) {
  vyxAscLogOnce('load_memory_module', e)
}

try {
  VyxItemEntity = Java.loadClass('net.minecraft.world.entity.item.ItemEntity')
  VyxVec3 = Java.loadClass('net.minecraft.world.phys.Vec3')
  VyxBlockPos = Java.loadClass('net.minecraft.core.BlockPos')
} catch (e) {
  vyxAscLogOnce('load_mc_classes', e)
}

// Runtime state (zero cost when empty)
var VYX_ACTIVE_BOSSES = {}   // uuidStr -> controller
var VYX_ACTIVE_RITUALS = []  // array of pending 5s summon rituals
var VYX_DELAYED_EFFECTS = [] // array of scheduled ability telegraphs/ticks
var VYX_SHIELD_ADDS = {}     // boss uuidStr -> living shield adds (kept by EntityEvents.spawned)
var VYX_SCANNED_RELOAD = false
var VYX_TICK_COUNTER = 0

function vyxActiveBossCount() {
  var c = 0
  for (var k in VYX_ACTIVE_BOSSES) {
    if (Object.prototype.hasOwnProperty.call(VYX_ACTIVE_BOSSES, k)) c++
  }
  return c
}

function vyxDistSq(x1, y1, z1, x2, y2, z2) {
  var dx = x1 - x2
  var dy = y1 - y2
  var dz = z1 - z2
  return dx * dx + dy * dy + dz * dz
}

function vyxDist2DSq(x1, z1, x2, z2) {
  var dx = x1 - x2
  var dz = z1 - z2
  return dx * dx + dz * dz
}

function vyxSetVel(entity, x, y, z) {
  try {
    if (VyxVec3) {
      entity.setDeltaMovement(new VyxVec3(x, y, z))
    } else if (entity.setMotion) {
      entity.setMotion(x, y, z)
    }
    entity.hurtMarked = true
  } catch (e) {
    vyxAscLogOnce('set_vel', e)
  }
}

function vyxPlaySound(level, x, y, z, soundId, vol, pitch) {
  try {
    level.server.runCommandSilent(
      'execute in ' + String(level.dimension) +
      ' positioned ' + x.toFixed(1) + ' ' + y.toFixed(1) + ' ' + z.toFixed(1) +
      ' run playsound ' + soundId + ' hostile @a[distance=..48] ~ ~ ~ ' +
      (vol || 1.2) + ' ' + (pitch || 1.0)
    )
  } catch (e) {
    vyxAscLogOnce('playsound_' + soundId, e)
  }
}

function vyxParticles(level, id, x, y, z, dx, dy, dz, count, speed) {
  try {
    level.spawnParticles(id, true, x, y, z, dx, dy, dz, count, speed)
  } catch (e) {
    vyxAscLogOnce('particle_' + id, e)
  }
}

// Ground telegraphs follow slopes and steps, otherwise they are buried or float on real terrain
function vyxTelegraphY(level, x, y, z) {
  try {
    var bx = Math.floor(x), bz = Math.floor(z), base = Math.floor(y + 0.01)
    if (!level.getBlock(bx, base, bz).blockState.blocksMotion()) {
      for (var dn = 1; dn <= 5; dn++) {
        if (level.getBlock(bx, base - dn, bz).blockState.blocksMotion()) return y - (dn - 1)
      }
      return y
    }
    for (var up = 1; up <= 5; up++) {
      if (!level.getBlock(bx, base + up, bz).blockState.blocksMotion()) return y + up
    }
  } catch (e) {
    vyxAscLogOnce('telegraph_y', e)
  }
  return y
}

function vyxRingParticles(level, particleId, cx, cy, cz, radius, points) {
  var n = points || Math.max(16, Math.floor(radius * 6))
  for (var i = 0; i < n; i++) {
    var ang = (Math.PI * 2 * i) / n
    var px = cx + Math.cos(ang) * radius
    var pz = cz + Math.sin(ang) * radius
    vyxParticles(level, particleId, px, vyxTelegraphY(level, px, cy, pz) + 0.18, pz, 0.04, 0.04, 0.04, 1, 0.01)
  }
}

function vyxLineParticles(level, particleId, x1, y1, z1, x2, y2, z2, steps) {
  var n = steps || 14
  var flat = y1 === y2
  for (var i = 0; i <= n; i++) {
    var t = i / n
    var px = x1 + (x2 - x1) * t, pz = z1 + (z2 - z1) * t
    vyxParticles(
      level, particleId,
      px,
      flat ? vyxTelegraphY(level, px, y1, pz) : y1 + (y2 - y1) * t,
      pz,
      0.04, 0.04, 0.04, 1, 0.01
    )
  }
}

// Draws a corridor of exact half-width `halfW` from (x1,z1) to (x2,z2) so telegraph matches damage 1:1
function vyxCorridorParticles(level, particleId, x1, y, z1, x2, z2, halfW, steps) {
  var dx = x2 - x1, dz = z2 - z1
  var len = Math.sqrt(dx * dx + dz * dz) || 1
  var px = (-dz / len) * halfW
  var pz = (dx / len) * halfW
  vyxLineParticles(level, particleId, x1 + px, y + 0.25, z1 + pz, x2 + px, y + 0.25, z2 + pz, steps || 12)
  vyxLineParticles(level, particleId, x1 - px, y + 0.25, z1 - pz, x2 - px, y + 0.25, z2 - pz, steps || 12)
}

function vyxIsDowned(player) {
  if (!VyxPlayerReviveServer || !player || !player.isPlayer()) return false
  try {
    return Boolean(VyxPlayerReviveServer.isBleeding(player))
  } catch (e) {
    vyxAscLogOnce('playerrevive_check', e)
    return false
  }
}

function vyxIsValidCombatPlayer(p) {
  if (!p || !p.isPlayer() || !p.isAlive()) return false
  if (p.isCreative() || p.isSpectator()) return false
  if (vyxIsDowned(p)) return false
  return true
}

function vyxGetNearbyPlayers(level, x, y, z, radius, includeCreative) {
  var res = []
  var r2 = radius * radius
  try {
    var players = level.players
    for (var i = 0; i < players.size(); i++) {
      var p = players.get(i)
      if (!p || !p.isAlive()) continue
      if (!includeCreative && !vyxIsValidCombatPlayer(p)) continue
      if (vyxDistSq(p.x, p.y, p.z, x, y, z) <= r2) {
        res.push(p)
      }
    }
  } catch (e) {
    vyxAscLogOnce('get_nearby_players', e)
  }
  return res
}

function vyxGetCombatTargets(boss, radius, testTarget) {
  var targets = vyxGetNearbyPlayers(boss.level, boss.x, boss.y, boss.z, radius, false)
  if (testTarget && testTarget.isAlive() && targets.indexOf(testTarget) < 0) {
    targets.push(testTarget)
  }
  return targets
}

// Pick best survival target within radius, favoring recent damage dealers and nearest players
function vyxPickBestTarget(ctrl, radius) {
  var boss = ctrl.entity
  var players = vyxGetNearbyPlayers(boss.level, boss.x, boss.y, boss.z, radius, false)
  if (players.length === 0) return null
  var best = null
  var bestScore = 999999
  for (var i = 0; i < players.length; i++) {
    var p = players[i]
    var dist = Math.sqrt(vyxDistSq(p.x, p.y, p.z, boss.x, boss.y, boss.z))
    var lastHit = ctrl.recentDamagers[String(p.uuid)] || -9999
    var recentBonus = (VYX_TICK_COUNTER - lastHit <= 200) ? 10.0 : 0.0
    var score = dist - recentBonus
    if (score < bestScore) {
      bestScore = score
      best = p
    }
  }
  return best
}

function vyxAssignTarget(boss, target) {
  try {
    if (boss.setTarget) boss.setTarget(target)
  } catch (e) {
    vyxAscLogOnce('set_target', e)
  }
  // Also set Brain ATTACK_TARGET memory for brain-based mobs (pygro_brute, shattered, etc.)
  if (VyxMemoryModuleType && boss.getBrain) {
    try {
      var brain = boss.getBrain()
      if (brain) {
        if (target) {
          brain.setMemory(VyxMemoryModuleType.ATTACK_TARGET, target)
        } else {
          brain.eraseMemory(VyxMemoryModuleType.ATTACK_TARGET)
        }
      }
    } catch (be) {
      vyxAscLogOnce('brain_target', be)
    }
  }
}

function vyxFindLocalGroundY(level, x, y, z, fallbackY) {
  try {
    var bx = Math.floor(x)
    var bz = Math.floor(z)
    var startY = Math.floor(y)
    for (var dy = 0; dy <= 24; dy++) {
      var cy = startY - dy
      var b = level.getBlock(bx, cy, bz)
      if (b && b.blockState && b.blockState.blocksMotion()) {
        return cy + 1.0
      }
    }
  } catch (e) {
    vyxAscLogOnce('local_ground_y', e)
  }
  return fallbackY
}

function vyxDealBossDamage(boss, target, amount, isMagic) {
  try {
    if (!boss || !target || !target.isAlive()) return false
    if (target.isPlayer() && !vyxIsValidCombatPlayer(target)) return false
    if (target.invulnerableTime > 10) return false
    var ds = boss.level.damageSources()
    var src = isMagic ? ds.indirectMagic(boss, boss) : ds.mobAttack(boss)
    return Boolean(target.attack(src, amount))
  } catch (e) {
    vyxAscLogOnce('deal_boss_damage', e)
    return false
  }
}

function vyxPointToSegmentDistSq(px, pz, ax, az, bx, bz) {
  var vx = bx - ax, vz = bz - az
  var l2 = vx * vx + vz * vz
  if (l2 < 0.0001) return vyxDist2DSq(px, pz, ax, az)
  var t = Math.max(0, Math.min(1, ((px - ax) * vx + (pz - az) * vz) / l2))
  return vyxDist2DSq(px, pz, ax + t * vx, az + t * vz)
}

function vyxIsClaimedByOther(level, pos, player) {
  if (!VyxFTBChunksAPI || !VyxChunkDimPos) return false
  try {
    var api = VyxFTBChunksAPI.api()
    if (!api || !api.isManagerLoaded()) return false
    var mgr = api.getManager()
    if (!mgr) return false
    var cdp = new VyxChunkDimPos(level, pos)
    var claim = mgr.getChunk(cdp)
    if (!claim) return false
    try {
      var teamData = claim.getTeamData()
      if (teamData && player) {
        if (teamData.isTeamMember(player.uuid) || teamData.isAlly(player.uuid)) {
          return false
        }
      }
    } catch (te) {
      vyxAscLogOnce('ftb_team_check', te)
      return true
    }
    return true
  } catch (e) {
    vyxAscLogOnce('ftb_claim_check', e)
    return false
  }
}

function vyxHasOpenSpace(level, pos, allowWater) {
  try {
    for (var dy = 1; dy <= 3; dy++) {
      for (var dx = -1; dx <= 1; dx++) {
        for (var dz = -1; dz <= 1; dz++) {
          var b = level.getBlock(pos.x + dx, pos.y + dy, pos.z + dz)
          var bid = String(b.id)
          if (bid === 'minecraft:air' || bid === 'minecraft:cave_air' || bid === 'minecraft:void_air') continue
          if (allowWater && (bid === 'minecraft:water' || bid === 'minecraft:seagrass' || bid === 'minecraft:tall_seagrass' || bid === 'minecraft:kelp' || bid === 'minecraft:kelp_plant')) continue
          if (b.blockState && !b.blockState.blocksMotion()) continue
          return false
        }
      }
    }
    return true
  } catch (e) {
    vyxAscLogOnce('open_space_check', e)
    return true
  }
}

function vyxIsNearWater(level, pos) {
  try {
    var offsets = [
      [0, 0, 0], [0, 1, 0], [0, -1, 0],
      [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1],
      [1, 1, 0], [-1, 1, 0], [0, 1, 1], [0, 1, -1],
    ]
    for (var i = 0; i < offsets.length; i++) {
      var o = offsets[i]
      var b = level.getBlock(pos.x + o[0], pos.y + o[1], pos.z + o[2])
      if (String(b.id) === 'minecraft:water') return true
      if (b.blockState && b.blockState.fluidState && !b.blockState.fluidState.isEmpty()) return true
    }
    return false
  } catch (e) {
    vyxAscLogOnce('near_water_check', e)
    return false
  }
}

function vyxGetBiomeId(level, pos) {
  try {
    var holder = level.getBiome(new VyxBlockPos(pos.x, pos.y, pos.z))
    if (holder && holder.unwrapKey && holder.unwrapKey().isPresent()) {
      return String(holder.unwrapKey().get().location()).toLowerCase()
    }
  } catch (e) {
    vyxAscLogOnce('get_biome', e)
  }
  return ''
}

function vyxStripL2Hostility(entity) {
  if (!VyxLHMiscs) return
  try {
    var opt = VyxLHMiscs.MOB.type().getExisting(entity)
    if (opt && opt.isPresent()) {
      var cap = opt.get()
      if (cap.traits) cap.traits.clear()
      if (cap.setLevel) cap.setLevel(entity, 0)
      else cap.lv = 0
    }
  } catch (e) {
    vyxAscLogOnce('strip_l2h', e)
  }
}

function vyxRecordParticipant(boss, player) {
  if (!boss || !player || !player.isPlayer()) return
  if (player.isCreative() || player.isSpectator()) return
  var uuidStr = String(player.uuid)
  var nameStr = String(player.username || player.name.string || uuidStr)
  var ctrl = VYX_ACTIVE_BOSSES[String(boss.uuid)]
  if (ctrl) {
    ctrl.participants[uuidStr] = nameStr
  }
  var pdata = boss.persistentData
  var existing = String(pdata.getString('vyx_participants') || '')
  if (existing.indexOf(uuidStr) < 0) {
    pdata.putString('vyx_participants', existing ? (existing + ',' + uuidStr) : uuidStr)
    var names = String(pdata.getString('vyx_participant_names') || '')
    pdata.putString('vyx_participant_names', names ? (names + ',' + nameStr) : nameStr)
  }
}

// Teammates who arrive after the summon still count: the party bonus only ever goes up during a fight.
// Scales real max_health while preserving HP ratio so the boss bar percentage does not jump.
// Legacy Ascendants saved with vyx_overflow > 1.0 keep using their overflow divisor seamlessly.
function vyxAscPartyMult(playerCount) {
  return 1.0 + Math.min(1.20, Math.max(0, playerCount - 1) * 0.30)
}

function vyxRaiseAscParty(boss, playerCount) {
  var pd = boss.persistentData
  var oldParty = Math.max(1.0, Number(pd.getDouble('vyx_asc_party')) || 1.0)
  var mult = vyxAscPartyMult(playerCount)
  if (mult <= oldParty + 0.001) return
  pd.putDouble('vyx_asc_party', mult)

  var legacyOv = Number(pd.getDouble('vyx_overflow')) || 1.0
  var legacyBaseOv = Number(pd.getDouble('vyx_asc_base_overflow')) || 1.0
  if (legacyOv > 1.001 || legacyBaseOv > 1.001) {
    pd.putDouble('vyx_overflow', Math.max(1.0, legacyBaseOv) * mult)
    return
  }

  var hpAttr = boss.getAttribute('minecraft:generic.max_health')
  if (hpAttr) {
    var prevMax = Number(boss.getMaxHealth())
    var prevHp = Number(boss.getHealth())
    var hpRatio = prevMax > 0 ? Math.min(1.0, Math.max(0.0, prevHp / prevMax)) : 1.0
    var ascCfg = (global.VYX_ASCENDANTS || {})[String(pd.getString('vyx_asc_id'))]
    var baseHp = ascCfg ? Number(ascCfg.hp) : (Number(hpAttr.getBaseValue()) / oldParty)
    var newMax = Math.round(baseHp * mult * 10.0) / 10.0
    hpAttr.setBaseValue(newMax)
    var actualMax = Number(boss.getMaxHealth())
    if (actualMax > 0) {
      boss.setHealth(Math.min(actualMax, Math.max(1.0, actualMax * hpRatio)))
      pd.putDouble('vyx_scaled_hp', actualMax)
    }
  }
}

function vyxLoadParticipantsFromPdata(boss) {
  var map = {}
  var pdata = boss.persistentData
  var uuids = String(pdata.getString('vyx_participants') || '').split(',')
  var names = String(pdata.getString('vyx_participant_names') || '').split(',')
  for (var i = 0; i < uuids.length; i++) {
    if (uuids[i]) {
      map[uuids[i]] = names[i] || uuids[i]
    }
  }
  return map
}

function vyxCleanupAdds(bossUuidStr, level) {
  try {
    var toRemove = []
    level.allEntities.forEach(function (e) {
      if (!e || !e.isAlive()) return
      var pd = e.persistentData
      if (pd && pd.getBoolean('vyx_asc_add') && String(pd.getString('vyx_asc_owner')) === bossUuidStr) {
        toRemove.push(e)
      }
    })
    for (var i = 0; i < toRemove.length; i++) {
      toRemove[i].discard()
    }
  } catch (e) {
    vyxAscLogOnce('cleanup_adds', e)
  }
}

function vyxCountBossAdds(bossUuidStr, level) {
  var count = 0
  try {
    level.allEntities.forEach(function (e) {
      if (!e || !e.isAlive()) return
      var pd = e.persistentData
      if (pd && pd.getBoolean('vyx_asc_add') && String(pd.getString('vyx_asc_owner')) === bossUuidStr) {
        count++
      }
    })
  } catch (e) {
    vyxAscLogOnce('count_adds', e)
  }
  return count
}

// Runs on every hit against an Ascendant, so it only looks at the short tracked list.
function vyxHasShieldAdds(bossUuidStr) {
  var list = VYX_SHIELD_ADDS[bossUuidStr]
  if (!list) return false
  while (list.length > 0) {
    if (list[list.length - 1].isAlive()) return true
    list.pop()
  }
  delete VYX_SHIELD_ADDS[bossUuidStr]
  var ctrl = VYX_ACTIVE_BOSSES[bossUuidStr]
  if (ctrl && ctrl.entity && ctrl.entity.persistentData) {
    ctrl.entity.persistentData.putBoolean('vyx_asc_shielded', false)
  }
  return false
}

function vyxTrackShieldAdd(entity, pd) {
  if (!pd.getBoolean('vyx_asc_shield')) return
  var owner = String(pd.getString('vyx_asc_owner'))
  if (!VYX_SHIELD_ADDS[owner]) VYX_SHIELD_ADDS[owner] = []
  var list = VYX_SHIELD_ADDS[owner]
  var uuidStr = String(entity.uuid)
  for (var i = 0; i < list.length; i++) {
    if (String(list[i].uuid) === uuidStr) return // spawned fires again on every chunk load
  }
  list.push(entity)
  var ctrl = VYX_ACTIVE_BOSSES[owner]
  if (ctrl && ctrl.entity && ctrl.entity.persistentData) {
    ctrl.entity.persistentData.putBoolean('vyx_asc_shielded', true)
  }
}

// Ascendants that departed while their chunk was unloaded are still saved on disk.
// Remember them so they (and their adds) are removed when that chunk loads again.
function vyxMarkDeparted(server, uuidStr) {
  var sp = server.persistentData
  var list = String(sp.getString('vyx_asc_departed') || '').split(',').filter(function (s) { return s.length > 0 })
  list.push(uuidStr)
  sp.putString('vyx_asc_departed', list.slice(-500).join(','))
}

function vyxIsDeparted(server, uuidStr) {
  return uuidStr.length > 0 && String(server.persistentData.getString('vyx_asc_departed') || '').indexOf(uuidStr) >= 0
}

function vyxSpawnAdd(boss, entityId, x, y, z, hp, isShield, isDecoy, customLabel) {
  var bossUuidStr = String(boss.uuid)
  var level = boss.level
  if (vyxCountBossAdds(bossUuidStr, level) >= 6) return null
  try {
    var add = level.createEntity(entityId)
    if (!add) return null
    add.setPosition(x, y, z)
    var pd = add.persistentData
    pd.putBoolean('vyx_scaled', true)
    pd.putBoolean('vyx_dungeon_scaled', true)
    pd.putBoolean('vyx_asc_add', true)
    pd.putString('vyx_asc_owner', bossUuidStr)
    if (isShield) pd.putBoolean('vyx_asc_shield', true)
    if (isDecoy) pd.putBoolean('vyx_asc_decoy', true)
    if (add.isLiving()) {
      var hpAttr = add.getAttribute('minecraft:generic.max_health')
      if (hpAttr && hp > 0) {
        hpAttr.setBaseValue(hp)
        add.setHealth(hp)
      }
      if (isShield) {
        try { add.setNoAi(true) } catch (ae) { vyxAscLogOnce('shield_no_ai', ae) }
        add.potionEffects.add('minecraft:glowing', 6000, 0, false, false)
      }
      if (isDecoy) {
        var scAttr = add.getAttribute('minecraft:generic.scale')
        var bossSc = boss.getAttribute('minecraft:generic.scale')
        if (scAttr && bossSc) scAttr.setBaseValue(bossSc.baseValue)
        add.potionEffects.add('minecraft:invisibility', 240, 0, false, true)
      }
      if (customLabel) {
        add.setCustomName(Component.literal(customLabel))
        add.setCustomNameVisible(true)
      }
    }
    add.spawn()
    vyxStripL2Hostility(add)
    if (isShield && boss && boss.persistentData) {
      boss.persistentData.putBoolean('vyx_asc_shielded', true)
    }
    return add
  } catch (e) {
    vyxAscLogOnce('spawn_add_' + entityId, e)
    return null
  }
}

function vyxDeliverRewardToPlayer(player, cfg) {
  try {
    var remStack = Item.of('vyx:remembrance_' + cfg.id, 1)
    if (!player.inventory.add(remStack)) {
      player.block.popItem(remStack)
    }
    for (var i = 0; i < cfg.loot.length; i++) {
      var entry = cfg.loot[i]
      var stack = Item.of(entry.item, entry.count)
      if (!stack.isEmpty()) {
        if (!player.inventory.add(stack)) {
          player.block.popItem(stack)
        }
      }
    }
    player.giveExperiencePoints(cfg.xp || 500)
    player.tell(Text.gold('[Ascendant] ').append(Text.white('Received Remembrance and spoils of ' + cfg.name + '!')))
  } catch (e) {
    vyxAscLogOnce('deliver_reward_' + cfg.id, e)
  }
}

function vyxQueuePendingReward(server, uuidStr, bossId) {
  try {
    var sp = server.persistentData
    if (!sp.contains('vyx_asc_pending_loot')) {
      sp.put('vyx_asc_pending_loot', {})
    }
    var bag = sp.getCompound('vyx_asc_pending_loot')
    var cur = String(bag.getString(uuidStr) || '')
    bag.putString(uuidStr, cur ? (cur + ',' + bossId) : bossId)
    sp.put('vyx_asc_pending_loot', bag)
  } catch (e) {
    vyxAscLogOnce('queue_pending_reward', e)
  }
}

function vyxFlushPendingRewards(player) {
  try {
    var server = player.server
    var sp = server.persistentData
    if (!sp.contains('vyx_asc_pending_loot')) return
    var bag = sp.getCompound('vyx_asc_pending_loot')
    var uuidStr = String(player.uuid)
    var raw = String(bag.getString(uuidStr) || '')
    if (!raw) return
    bag.remove(uuidStr)
    sp.put('vyx_asc_pending_loot', bag)
    var ids = raw.split(',')
    for (var i = 0; i < ids.length; i++) {
      if (ids[i].indexOf('sigil:') === 0) {
        vyxGiveSigilBack(player, ids[i].substring(6))
        continue
      }
      var cfg = global.VYX_ASCENDANTS[ids[i]]
      if (cfg) vyxDeliverRewardToPlayer(player, cfg)
    }
  } catch (e) {
    vyxAscLogOnce('flush_pending_rewards', e)
  }
}

function vyxGiveSigilBack(player, ascId) {
  var stack = Item.of('vyx:sigil_' + ascId, 1)
  if (!player.inventory.add(stack)) player.block.popItem(stack)
  var cfg = global.VYX_ASCENDANTS[ascId]
  player.tell(Text.gold('[Ascendant] ').append(Text.white((cfg ? cfg.name : ascId) + ' departed. Its sigil was returned to you.')))
}

function vyxFindPlayerByUuid(server, uuidStr) {
  try {
    var allP = server.players
    for (var i = 0; i < allP.size(); i++) {
      if (String(allP.get(i).uuid) === uuidStr) return allP.get(i)
    }
  } catch (e) {
    vyxAscLogOnce('find_player_by_uuid', e)
  }
  return null
}

function vyxConsumeOneItem(player, itemId) {
  if (!player) return false
  if (player.isCreative()) return true
  try {
    var inv = player.inventory
    for (var slot = 0; slot < inv.containerSize; slot++) {
      var st = inv.getItem(slot)
      if (!st.isEmpty() && String(st.id) === itemId) {
        st.shrink(1)
        return true
      }
    }
  } catch (e) {
    vyxAscLogOnce('consume_sigil', e)
  }
  return false
}

// Lore taglines & themed title colors for cinematic Ascendant summon banners.
var VYX_ASC_BANNERS = {
  briar_king: { color: '#4FD17B', subtitle: 'A gnarled monarch whose roots drank the forest dry.' },
  tempest_wyrm: { color: '#DCEEFF', subtitle: 'Born where the highest sky-currents tear clouds apart.' },
  cinderlord: { color: '#FF6B35', subtitle: 'An unquenched warlord forged in a basalt caldera.' },
  drowned_regent: { color: '#38BDF8', subtitle: 'Crowned in sunken coral, he claims every lost vessel.' },
  rotking: { color: '#84CC16', subtitle: 'A festering sovereign whose spores outlive steel.' },
  fallen_constellation: { color: '#60A5FA', subtitle: 'A severed star-chart that still remembers how to burn.' },
  sanguine_sovereign: { color: '#E11D48', subtitle: 'Every drop spilled in ancient rituals answered his call.' },
  outer_warden: { color: '#C084FC', subtitle: 'It watches the seams between worlds.' },
  hollow_choir: { color: '#2DD4BF', subtitle: 'A thousand sculked voices harmonizing in silence.' },
  void_herald: { color: '#A855F7', subtitle: 'Where Vesper steps, distance folds and light fades.' },
  mars_broodmother: { color: '#F97316', subtitle: 'Apex matron of the rust canyons, hardened by vacuum.' },
  venus_matriarch: { color: '#FACC15', subtitle: 'She bathes in acid rain and smelts intruders in fumes.' },
  mercury_courier: { color: '#F1F5F9', subtitle: 'Faster than the solar terminator, leaving only ash.' },
  jupiter_storm: { color: '#F472B6', subtitle: 'A centuries-old cyclone given hunger and a throne.' },
  convergence: { color: '#FFD447', subtitle: 'All fourteen echoes braided into one impossible horizon.' },
}

function vyxShowAscendantIntroBanner(level, cfg, x, y, z) {
  try {
    var banner = VYX_ASC_BANNERS[cfg.id] || { color: '#FFD447', subtitle: 'An Ascendant awakens.' }
    var server = level.server
    if (!server) return
    var dimId = String(level.dimension)
    var sel = '@a[x=' + x.toFixed(1) + ',y=' + y.toFixed(1) + ',z=' + z.toFixed(1) + ',distance=..64]'
    var titleJson = JSON.stringify({ text: cfg.name, color: banner.color, bold: true })
    var subJson = JSON.stringify({ text: banner.subtitle, color: 'gray', italic: true })
    server.runCommandSilent('execute in ' + dimId + ' run title ' + sel + ' times 15 65 20')
    server.runCommandSilent('execute in ' + dimId + ' run title ' + sel + ' subtitle ' + subJson)
    server.runCommandSilent('execute in ' + dimId + ' run title ' + sel + ' title ' + titleJson)
  } catch (e) {
    vyxAscLogOnce('intro_banner', e)
  }
}

function vyxNotifyAscWaypoints(server) {
  try {
    if (server && global.VYX_WAYPOINT_SYNC && typeof global.VYX_WAYPOINT_SYNC.broadcastAscendants === 'function') {
      global.VYX_WAYPOINT_SYNC.broadcastAscendants(server)
    }
  } catch (e) {
    vyxAscLogOnce('waypoint_sync', e)
  }
}

// =========================================================================
// BOSS CREATION & CONTROLLER REGISTRATION
// =========================================================================
function vyxConfigureAndSpawnAscendant(level, cfg, x, y, z, summoner) {
  var entity = level.createEntity(cfg.base)
  if (!entity) {
    vyxAscLogOnce('create_boss_' + cfg.id, 'createEntity returned null for ' + cfg.base)
    return null
  }
  entity.setPosition(x, y, z)

  // Party scaling: +30% per extra nearby player within 64 blocks, max +120% (applied to real max_health via AttributeFix)
  var nearby = vyxGetNearbyPlayers(level, x, y, z, 64, false)
  var partyMult = vyxAscPartyMult(nearby.length)
  var realMaxHp = Math.round(Number(cfg.hp) * partyMult * 10.0) / 10.0

  var pdata = entity.persistentData
  var tierStat = (global.VYX_BOSS_TIER_STATS || {})[Math.min(5, Number(cfg.tier || 2))]
  pdata.putBoolean('vyx_scaled', true)
  pdata.putBoolean('vyx_dungeon_scaled', true)
  pdata.putBoolean('vyx_ascendant', true)
  pdata.putString('vyx_asc_id', cfg.id)
  pdata.putInt('vyx_tier', Number(cfg.tier || 2))
  pdata.putFloat('vyx_hit_cap', tierStat ? Number(tierStat.hitCap || 0) : 0.0)
  pdata.putInt('vyx_asc_max_phase', cfg.phases ? cfg.phases.length : 3)
  pdata.putBoolean('vyx_asc_shielded', false)
  pdata.putDouble('vyx_scaled_hp', realMaxHp)
  pdata.putString('vyx_bar_key', 'bossbar.vyx.' + cfg.id)
  pdata.putString('vyx_bar_color', cfg.color)
  pdata.putDouble('vyx_bar_phase', 1.0)
  pdata.putDouble('vyx_altar_x', x)
  pdata.putDouble('vyx_altar_y', y)
  pdata.putDouble('vyx_altar_z', z)
  pdata.putDouble('vyx_asc_party', partyMult)
  if (summoner) pdata.putString('vyx_asc_summoner', String(summoner.uuid))

  entity.setCustomName(Component.translatable('bossbar.vyx.' + cfg.id))
  entity.setCustomNameVisible(true)
  try { entity.setPersistenceRequired() } catch (pe) {}

  if (entity.isLiving()) {
    var hpAttr = entity.getAttribute('minecraft:generic.max_health')
    if (hpAttr) hpAttr.setBaseValue(realMaxHp)

    var dmgAttr = entity.getAttribute('minecraft:generic.attack_damage')
    if (dmgAttr) dmgAttr.setBaseValue(cfg.damage)

    var armAttr = entity.getAttribute('minecraft:generic.armor')
    if (armAttr) armAttr.setBaseValue(cfg.armor)

    var spdAttr = entity.getAttribute('minecraft:generic.movement_speed')
    if (spdAttr && cfg.speed) spdAttr.setBaseValue(cfg.speed)

    var scAttr = entity.getAttribute('minecraft:generic.scale')
    if (scAttr && cfg.scale) scAttr.setBaseValue(cfg.scale)

    var kbAttr = entity.getAttribute('minecraft:generic.knockback_resistance')
    if (kbAttr) kbAttr.setBaseValue(0.75)

    var followAttr = entity.getAttribute('minecraft:generic.follow_range')
    if (followAttr && followAttr.baseValue < 48) followAttr.setBaseValue(48)

    if (cfg.equipment) {
      try {
        if (cfg.equipment.head) entity.setHeadArmorItem(Item.of(cfg.equipment.head))
        if (cfg.equipment.chest) entity.setChestArmorItem(Item.of(cfg.equipment.chest))
        if (cfg.equipment.legs) entity.setLegsArmorItem(Item.of(cfg.equipment.legs))
        if (cfg.equipment.feet) entity.setFeetArmorItem(Item.of(cfg.equipment.feet))
        if (cfg.equipment.mainhand) entity.setMainHandItem(Item.of(cfg.equipment.mainhand))
        if (cfg.equipment.offhand) entity.setOffHandItem(Item.of(cfg.equipment.offhand))
      } catch (eqe) {
        vyxAscLogOnce('equip_' + cfg.id, eqe)
      }
    }

    entity.setHealth(realMaxHp)
    // Prevent sun burning and drowning cleanly
    entity.potionEffects.add('minecraft:fire_resistance', 72000, 0, false, false)
    entity.potionEffects.add('minecraft:water_breathing', 72000, 0, false, false)
  }

  entity.spawn()
  vyxStripL2Hostility(entity)
  level.server.scheduleInTicks(5, function () {
    if (entity.isAlive()) vyxStripL2Hostility(entity)
  })

  var ctrl = vyxRegisterController(entity, cfg)
  if (summoner) vyxRecordParticipant(entity, summoner)
  for (var i = 0; i < nearby.length; i++) {
    vyxRecordParticipant(entity, nearby[i])
  }

  // Immediately acquire target on spawn so no boss sits idle
  var initTarget = vyxPickBestTarget(ctrl, 48)
  if (initTarget) vyxAssignTarget(entity, initTarget)

  vyxPlaySound(level, x, y, z, 'minecraft:entity.wither.spawn', 1.4, 0.85)
  vyxRingParticles(level, 'minecraft:end_rod', x, y + 0.5, z, 3.5, 32)
  vyxShowAscendantIntroBanner(level, cfg, x, y, z)
  vyxNotifyAscWaypoints(level.server)
  return entity
}

function vyxRegisterController(entity, cfg) {
  var uuidStr = String(entity.uuid)
  if (VYX_ACTIVE_BOSSES[uuidStr]) {
    VYX_ACTIVE_BOSSES[uuidStr].entity = entity
    return VYX_ACTIVE_BOSSES[uuidStr]
  }
  var pd = entity.persistentData
  var tierStat = (global.VYX_BOSS_TIER_STATS || {})[Math.min(5, Number(cfg.tier || 2))]
  if (!pd.contains('vyx_tier')) pd.putInt('vyx_tier', Number(cfg.tier || 2))
  if (!pd.contains('vyx_hit_cap')) pd.putFloat('vyx_hit_cap', tierStat ? Number(tierStat.hitCap || 0) : 0.0)
  if (!pd.contains('vyx_asc_max_phase')) pd.putInt('vyx_asc_max_phase', cfg.phases ? cfg.phases.length : 3)
  if (!pd.contains('vyx_scaled_hp')) pd.putDouble('vyx_scaled_hp', Number(entity.getMaxHealth()))
  var phase = Math.max(1, Math.round(Number(pd.getDouble('vyx_bar_phase') || 1)))
  var ctrl = {
    uuid: uuidStr,
    id: cfg.id,
    cfg: cfg,
    entity: entity,
    level: entity.level,
    dim: String(entity.level.dimension),
    altarX: pd.contains('vyx_altar_x') ? Number(pd.getDouble('vyx_altar_x')) : entity.x,
    altarY: pd.contains('vyx_altar_y') ? Number(pd.getDouble('vyx_altar_y')) : entity.y,
    altarZ: pd.contains('vyx_altar_z') ? Number(pd.getDouble('vyx_altar_z')) : entity.z,
    phase: phase,
    cooldown: 35,
    meleeCooldown: 15,
    abilityIndex: 0,
    abilityCount: 0,
    diveTicks: 0,
    noPlayerTicks: 0,
    pools: [],
    recentDamagers: {},
    participants: vyxLoadParticipantsFromPdata(entity),
  }
  VYX_ACTIVE_BOSSES[uuidStr] = ctrl
  return ctrl
}

// True when the boss was not killed or removed, only saved away with its chunk.
function vyxIsUnloaded(boss) {
  if (!boss || !boss.isRemoved() || Number(boss.getHealth()) <= 0) return false
  var reason = boss.getRemovalReason()
  return reason ? Boolean(reason.shouldSave()) : false
}

function vyxDepartBoss(ctrl) {
  var boss = ctrl.entity
  var level = ctrl.level
  var cfg = ctrl.cfg
  vyxCleanupAdds(ctrl.uuid, level)
  delete VYX_ACTIVE_BOSSES[ctrl.uuid]
  delete VYX_SHIELD_ADDS[ctrl.uuid]
  vyxNotifyAscWaypoints(level ? level.server : null)

  // Everyone left and the arena unloaded: hand the sigil straight to the summoner.
  if (vyxIsUnloaded(boss)) {
    vyxMarkDeparted(level.server, ctrl.uuid)
    var owner = String(boss.persistentData.getString('vyx_asc_summoner') || '')
    if (owner) {
      var summoner = vyxFindPlayerByUuid(level.server, owner)
      if (summoner && summoner.isAlive()) vyxGiveSigilBack(summoner, cfg.id)
      else vyxQueuePendingReward(level.server, owner, 'sigil:' + cfg.id)
      return
    }
  }

  try {
    var sigilStack = Item.of('vyx:sigil_' + cfg.id, 1)
    if (VyxItemEntity) {
      var drop = new VyxItemEntity(level, ctrl.altarX, ctrl.altarY + 0.8, ctrl.altarZ, sigilStack)
      try { drop.setUnlimitedLifetime() } catch (ue) {}
      try { if (drop.setGlowing) drop.setGlowing(true) } catch (ge) {}
      vyxSetVel(drop, 0, 0.25, 0)
      level.addFreshEntity(drop)
    } else {
      level.getBlock(Math.floor(ctrl.altarX), Math.floor(ctrl.altarY), Math.floor(ctrl.altarZ)).popItem(sigilStack)
    }
  } catch (e) {
    vyxAscLogOnce('depart_drop_sigil', e)
  }

  vyxPlaySound(level, ctrl.altarX, ctrl.altarY, ctrl.altarZ, 'minecraft:entity.enderman.teleport', 1.3, 0.7)
  vyxRingParticles(level, 'minecraft:portal', ctrl.altarX, ctrl.altarY + 1, ctrl.altarZ, 2.5, 24)

  try {
    level.server.tell(
      Text.gray('[Ascendant] ').append(Text.yellow(cfg.name + ' has departed. The sigil was returned to the altar.'))
    )
  } catch (e) {
    vyxAscLogOnce('depart_tell', e)
  }

  try {
    if (boss && boss.isAlive()) boss.discard()
  } catch (e) {
    vyxAscLogOnce('depart_discard', e)
  }
}

// =========================================================================
// ABILITY & SET-PIECE IMPLEMENTATIONS
// All telegraphs are >= 24 ticks (1.2s) and match exact damage geometry 1:1.
// =========================================================================
function vyxScheduleEffect(delayTicks, fn) {
  VYX_DELAYED_EFFECTS.push({
    runAt: VYX_TICK_COUNTER + delayTicks,
    fn: fn,
  })
}

function vyxTellTargets(targets, prefixColor, prefix, msg) {
  for (var i = 0; i < targets.length; i++) {
    if (targets[i].isPlayer()) {
      targets[i].tell(Text.of(prefix).color(prefixColor).append(Text.white(msg)))
    }
  }
}

function vyxExecuteAbility(ctrl, abilityName, testTarget) {
  var boss = ctrl.entity
  if (!boss || !boss.isAlive()) return false
  var level = boss.level
  var cfg = ctrl.cfg
  var dmg = cfg.damage
  var targets = vyxGetCombatTargets(boss, 48, testTarget)
  var primary = targets.length > 0 ? targets[0] : null
  var bx = boss.x, bz = boss.z
  var by = vyxFindLocalGroundY(level, bx, boss.y + 0.1, bz, boss.y)

  // Tempest Wyrm dives to ground level for 4.5s after every 2nd ability
  ctrl.abilityCount = (ctrl.abilityCount || 0) + 1
  if (cfg.isFlyingWyrm && ctrl.abilityCount % 2 === 0) {
    ctrl.diveTicks = 90
    vyxTellTargets(targets, 'aqua', '[Zephyrion] ', 'Swoops low to the ground — strike now!')
  }

  switch (abilityName) {
    // --- CORE SHARED ABILITIES (honest 1:1 geometry) ---
    case 'shockwave_ring': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.ravager.roar', 1.1, 0.8)
      vyxRingParticles(level, 'minecraft:flame', bx, by, bz, 3.0, 24)
      for (var step = 1; step <= 4; step++) {
        (function (r, delay) {
          vyxScheduleEffect(delay, function () {
            if (!boss.isAlive()) return
            vyxRingParticles(level, 'minecraft:crit', bx, by, bz, r, Math.floor(r * 7))
            var ts = vyxGetCombatTargets(boss, r + 2, testTarget)
            for (var i = 0; i < ts.length; i++) {
              var t = ts[i]
              var d = Math.sqrt(vyxDist2DSq(t.x, t.z, bx, bz))
              if (Math.abs(d - r) <= 1.25 && (t.y - by) < 1.15) {
                vyxDealBossDamage(boss, t, dmg * 0.9, false)
              }
            }
          })
        })(step * 3.0, 24 + step * 6)
      }
      return true
    }

    case 'marked_eruptions': {
      var rErupt = 2.2
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.evoker.prepare_attack', 1.2, 0.9)
      var spots = []
      for (var i = 0; i < targets.length && i < 6; i++) {
        spots.push({ x: targets[i].x, y: targets[i].y, z: targets[i].z })
      }
      if (spots.length === 0) spots.push({ x: bx + 4, y: by, z: bz })
      for (var s = 0; s < spots.length; s++) {
        vyxRingParticles(level, 'minecraft:dust_plume', spots[s].x, spots[s].y, spots[s].z, rErupt, 18)
      }
      vyxScheduleEffect(28, function () {
        if (!boss.isAlive()) return
        for (var k = 0; k < spots.length; k++) {
          var sp = spots[k]
          vyxRingParticles(level, 'minecraft:flame', sp.x, sp.y, sp.z, rErupt, 18)
          vyxParticles(level, 'minecraft:explosion', sp.x, sp.y + 0.5, sp.z, 0.5, 0.8, 0.5, 6, 0.1)
          vyxPlaySound(level, sp.x, sp.y, sp.z, 'minecraft:entity.generic.explode', 0.9, 1.2)
          var ts = vyxGetCombatTargets(boss, 48, testTarget)
          for (var j = 0; j < ts.length; j++) {
            if (vyxDist2DSq(ts[j].x, ts[j].z, sp.x, sp.z) <= rErupt * rErupt && Math.abs(ts[j].y - sp.y) <= 2.5) {
              vyxDealBossDamage(boss, ts[j], dmg * 1.0, true)
            }
          }
        }
      })
      return true
    }

    case 'lightning_columns': {
      var rCol = 2.0
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.lightning_bolt.thunder', 1.0, 1.5)
      var cols = []
      for (var i = 0; i < 4; i++) {
        var ang = (Math.PI * 2 * i) / 4 + Math.random() * 0.5
        var tx = primary ? primary.x + Math.cos(ang) * 3.5 : bx + Math.cos(ang) * 5.0
        var tz = primary ? primary.z + Math.sin(ang) * 3.5 : bz + Math.sin(ang) * 5.0
        var ty = primary ? primary.y : by
        cols.push({ x: tx, y: ty, z: tz })
        vyxRingParticles(level, 'minecraft:electric_spark', tx, ty, tz, rCol, 18)
      }
      vyxScheduleEffect(28, function () {
        if (!boss.isAlive()) return
        for (var k = 0; k < cols.length; k++) {
          var c = cols[k]
          vyxRingParticles(level, 'minecraft:electric_spark', c.x, c.y, c.z, rCol, 18)
          vyxLineParticles(level, 'minecraft:electric_spark', c.x, c.y, c.z, c.x, c.y + 12, c.z, 14)
          vyxPlaySound(level, c.x, c.y, c.z, 'minecraft:entity.lightning_bolt.impact', 0.9, 1.2)
          var ts = vyxGetCombatTargets(boss, 48, testTarget)
          for (var j = 0; j < ts.length; j++) {
            if (vyxDist2DSq(ts[j].x, ts[j].z, c.x, c.z) <= rCol * rCol) {
              vyxDealBossDamage(boss, ts[j], dmg * 1.0, true)
            }
          }
        }
      })
      return true
    }

    case 'dash_cleave': {
      if (!primary) return true
      var rDash = 3.0
      var tx = primary.x, ty = primary.y, tz = primary.z
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.ravager.attack', 1.2, 1.1)
      vyxLineParticles(level, 'minecraft:crit', bx, by + 1, bz, tx, ty + 1, tz, 14)
      vyxRingParticles(level, 'minecraft:crit', tx, ty, tz, rDash, 20)
      vyxScheduleEffect(24, function () {
        if (!boss.isAlive()) return
        var dx = tx - boss.x, dz = tz - boss.z
        var len = Math.sqrt(dx * dx + dz * dz) || 1
        vyxSetVel(boss, (dx / len) * 1.35, 0.25, (dz / len) * 1.35)
        vyxRingParticles(level, 'minecraft:sweep_attack', tx, ty + 0.8, tz, rDash, 14)
        var ts = vyxGetCombatTargets(boss, 48, testTarget)
        for (var j = 0; j < ts.length; j++) {
          if (vyxDist2DSq(ts[j].x, ts[j].z, tx, tz) <= rDash * rDash && Math.abs(ts[j].y - ty) <= 2.5) {
            vyxDealBossDamage(boss, ts[j], dmg * 1.0, false)
          }
        }
      })
      return true
    }

    case 'gravity_well': {
      var rWell = 5.0
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.beacon.deactivate', 1.2, 0.6)
      vyxRingParticles(level, 'minecraft:reverse_portal', bx, by + 0.4, bz, rWell, 30)
      vyxScheduleEffect(12, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:witch', bx, by + 0.4, bz, rWell, 30)
        var ts = vyxGetCombatTargets(boss, 14, testTarget)
        for (var i = 0; i < ts.length; i++) {
          var t = ts[i]
          var dx = bx - t.x, dz = bz - t.z
          var len = Math.sqrt(dx * dx + dz * dz) || 1
          vyxSetVel(t, (dx / len) * 0.75, 0.2, (dz / len) * 0.75)
        }
      })
      vyxScheduleEffect(32, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:witch', bx, by + 0.5, bz, rWell, 32)
        vyxPlaySound(level, boss.x, boss.y, boss.z, 'minecraft:entity.warden.sonic_boom', 0.9, 1.3)
        var ts = vyxGetCombatTargets(boss, rWell + 8, testTarget)
        for (var i = 0; i < ts.length; i++) {
          if (vyxDist2DSq(ts[i].x, ts[i].z, bx, bz) <= rWell * rWell) {
            vyxDealBossDamage(boss, ts[i], dmg * 1.05, true)
          }
        }
      })
      return true
    }

    case 'summon_adds': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.evoker.cast_spell', 1.2, 0.8)
      vyxRingParticles(level, 'minecraft:soul_fire_flame', bx, by + 0.5, bz, 4.0, 20)
      vyxScheduleEffect(24, function () {
        if (!boss.isAlive()) return
        var addType = cfg.addType || 'minecraft:skeleton'
        var addHp = Math.max(20, cfg.tier * 16)
        for (var i = 0; i < 2; i++) {
          var ang = Math.random() * Math.PI * 2
          vyxSpawnAdd(boss, addType, boss.x + Math.cos(ang) * 3.5, boss.y + 0.2, boss.z + Math.sin(ang) * 3.5, addHp, false, false, null)
        }
      })
      return true
    }

    // --- SIGNATURE ABILITIES (honest 1:1 geometry) ---
    case 'briar_snare': {
      var rSnare = 2.5
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.azalea_leaves.break', 1.3, 0.6)
      var snareSpots = []
      for (var i = 0; i < targets.length && i < 4; i++) {
        snareSpots.push({ x: targets[i].x, y: targets[i].y, z: targets[i].z })
        vyxRingParticles(level, 'minecraft:happy_villager', targets[i].x, targets[i].y, targets[i].z, rSnare, 18)
      }
      vyxScheduleEffect(26, function () {
        if (!boss.isAlive()) return
        for (var k = 0; k < snareSpots.length; k++) {
          var sp = snareSpots[k]
          vyxRingParticles(level, 'minecraft:spore_blossom_air', sp.x, sp.y + 0.4, sp.z, rSnare, 20)
          var ts = vyxGetCombatTargets(boss, 48, testTarget)
          for (var j = 0; j < ts.length; j++) {
            if (vyxDist2DSq(ts[j].x, ts[j].z, sp.x, sp.z) <= rSnare * rSnare) {
              ts[j].potionEffects.add('minecraft:slowness', 60, 2, false, true)
              vyxDealBossDamage(boss, ts[j], dmg * 0.85, false)
            }
          }
        }
      })
      return true
    }

    case 'pollen_bloom': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.amethyst_block.chime', 1.2, 0.7)
      vyxRingParticles(level, 'minecraft:spore_blossom_air', bx, by + 0.3, bz, 3.5, 24)
      vyxScheduleEffect(24, function () {
        if (!boss.isAlive()) return
        if (ctrl.pools.length < 2) {
          ctrl.pools.push({ x: boss.x, y: boss.y, z: boss.z, expireAt: VYX_TICK_COUNTER + 180, kind: 'pollen' })
        }
      })
      return true
    }

    case 'gale_gust': {
      var rGale = 10.0
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.breeze.wind_burst', 1.3, 0.8)
      vyxRingParticles(level, 'minecraft:cloud', bx, by + 1, bz, rGale, 32)
      vyxScheduleEffect(24, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:gust', bx, by + 1, bz, rGale, 16)
        var ts = vyxGetCombatTargets(boss, rGale + 8, testTarget)
        for (var i = 0; i < ts.length; i++) {
          var t = ts[i]
          if (vyxDist2DSq(t.x, t.z, bx, bz) <= rGale * rGale) {
            var dx = t.x - bx, dz = t.z - bz
            var len = Math.sqrt(dx * dx + dz * dz) || 1
            vyxSetVel(t, (dx / len) * 1.2, 0.5, (dz / len) * 1.2)
            vyxDealBossDamage(boss, t, dmg * 0.85, true)
          }
        }
      })
      return true
    }

    case 'cyclone_pull': {
      var rCyc = 10.0
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.breeze.inhale', 1.3, 0.7)
      vyxRingParticles(level, 'minecraft:gust', bx, by + 1.5, bz, rCyc, 24)
      vyxScheduleEffect(26, function () {
        if (!boss.isAlive()) return
        var ts = vyxGetCombatTargets(boss, rCyc + 8, testTarget)
        for (var i = 0; i < ts.length; i++) {
          var t = ts[i]
          if (!t.isCrouching() && vyxDist2DSq(t.x, t.z, bx, bz) <= rCyc * rCyc) {
            t.potionEffects.add('minecraft:levitation', 30, 1, false, true)
            vyxDealBossDamage(boss, t, dmg * 0.85, true)
          }
        }
      })
      return true
    }

    case 'magma_cross': {
      var halfW = 1.5
      var armLen = 12.0
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.blaze.shoot', 1.3, 0.7)
      vyxCorridorParticles(level, 'minecraft:flame', bx - armLen, by, bz, bx + armLen, bz, halfW, 18)
      vyxCorridorParticles(level, 'minecraft:flame', bx, by, bz - armLen, bx, bz + armLen, halfW, 18)
      vyxScheduleEffect(28, function () {
        if (!boss.isAlive()) return
        vyxCorridorParticles(level, 'minecraft:lava', bx - armLen, by + 0.3, bz, bx + armLen, bz, halfW, 18)
        vyxCorridorParticles(level, 'minecraft:lava', bx, by + 0.3, bz - armLen, bx, bz + armLen, halfW, 18)
        vyxPlaySound(level, bx, by, bz, 'minecraft:entity.generic.explode', 1.0, 0.9)
        var ts = vyxGetCombatTargets(boss, armLen + 2, testTarget)
        for (var i = 0; i < ts.length; i++) {
          var t = ts[i]
          var ax = Math.abs(t.x - bx), az = Math.abs(t.z - bz)
          if ((ax <= halfW && az <= armLen) || (az <= halfW && ax <= armLen)) {
            vyxDealBossDamage(boss, t, dmg * 1.0, true)
            t.setRemainingFireTicks(60)
          }
        }
      })
      return true
    }

    case 'ember_totems': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.respawn_anchor.charge', 1.2, 0.8)
      vyxRingParticles(level, 'minecraft:flame', bx, by + 1, bz, 5.0, 20)
      vyxScheduleEffect(24, function () {
        if (!boss.isAlive()) return
        for (var i = 0; i < 2; i++) {
          var ang = (Math.PI * i) + Math.random()
          vyxSpawnAdd(boss, 'minecraft:blaze', boss.x + Math.cos(ang) * 5.0, boss.y + 0.5, boss.z + Math.sin(ang) * 5.0, 35, true, false, 'Ember Totem')
        }
      })
      return true
    }

    case 'undertow_well': {
      var rUnd = 10.0
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.elder_guardian.curse', 1.1, 0.9)
      vyxRingParticles(level, 'minecraft:bubble_pop', bx, by + 0.5, bz, rUnd, 32)
      vyxScheduleEffect(28, function () {
        if (!boss.isAlive()) return
        var ts = vyxGetCombatTargets(boss, rUnd + 8, testTarget)
        for (var i = 0; i < ts.length; i++) {
          var t = ts[i]
          if (vyxDist2DSq(t.x, t.z, bx, bz) <= rUnd * rUnd) {
            var dx = bx - t.x, dz = bz - t.z
            var len = Math.sqrt(dx * dx + dz * dz) || 1
            vyxSetVel(t, (dx / len) * 0.85, -0.35, (dz / len) * 0.85)
            vyxDealBossDamage(boss, t, dmg * 0.9, true)
          }
        }
      })
      return true
    }

    case 'abyssal_tridents': {
      var tLen = 11.0
      var tHalfW = 1.0
      vyxPlaySound(level, bx, by, bz, 'minecraft:item.trident.riptide_3', 1.2, 0.9)
      var lanes = []
      for (var i = 0; i < 6; i++) {
        var ang = (Math.PI * 2 * i) / 6
        var ex = bx + Math.cos(ang) * tLen
        var ez = bz + Math.sin(ang) * tLen
        lanes.push({ ex: ex, ez: ez })
        vyxCorridorParticles(level, 'minecraft:splash', bx, by + 0.5, bz, ex, ez, tHalfW, 10)
      }
      vyxScheduleEffect(26, function () {
        if (!boss.isAlive()) return
        vyxPlaySound(level, bx, by, bz, 'minecraft:item.trident.throw', 1.2, 0.8)
        var ts = vyxGetCombatTargets(boss, tLen + 2, testTarget)
        for (var j = 0; j < ts.length; j++) {
          for (var l = 0; l < lanes.length; l++) {
            if (vyxPointToSegmentDistSq(ts[j].x, ts[j].z, bx, bz, lanes[l].ex, lanes[l].ez) <= tHalfW * tHalfW) {
              vyxDealBossDamage(boss, ts[j], dmg * 0.95, false)
              break
            }
          }
        }
      })
      return true
    }

    case 'rot_spore_pools': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.slime.squish', 1.3, 0.5)
      vyxRingParticles(level, 'minecraft:item_slime', bx, by + 0.3, bz, 3.5, 24)
      vyxScheduleEffect(24, function () {
        if (!boss.isAlive()) return
        if (ctrl.pools.length < 3) {
          ctrl.pools.push({ x: boss.x, y: boss.y, z: boss.z, expireAt: VYX_TICK_COUNTER + 200, kind: 'rot' })
        }
      })
      return true
    }

    case 'blight_nova': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.witch.ambient', 1.2, 0.6)
      vyxRingParticles(level, 'minecraft:item_slime', bx, by + 0.3, bz, 4.0, 22)
      vyxRingParticles(level, 'minecraft:item_slime', bx, by + 0.3, bz, 7.5, 32)
      vyxRingParticles(level, 'minecraft:item_slime', bx, by + 0.3, bz, 10.5, 36)
      vyxScheduleEffect(30, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:dragon_breath', bx, by + 0.5, bz, 4.0, 22)
        vyxRingParticles(level, 'minecraft:dragon_breath', bx, by + 0.5, bz, 9.0, 32)
        var ts = vyxGetCombatTargets(boss, 11, testTarget)
        for (var i = 0; i < ts.length; i++) {
          var d = Math.sqrt(vyxDist2DSq(ts[i].x, ts[i].z, bx, bz))
          if (d <= 4.0 || (d >= 7.5 && d <= 10.5)) {
            ts[i].potionEffects.add('minecraft:poison', 80, 1, false, true)
            vyxDealBossDamage(boss, ts[i], dmg * 0.95, true)
          }
        }
      })
      return true
    }

    case 'starfall_constellation': {
      var rStar = 2.2
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.amethyst_cluster.break', 1.3, 1.4)
      var pts = []
      var cx = primary ? primary.x : bx
      var cy = primary ? primary.y : by
      var cz = primary ? primary.z : bz
      for (var i = 0; i < 5; i++) {
        var ang = (Math.PI * 2 * i) / 5
        var sx = cx + Math.cos(ang) * 5.0
        var sz = cz + Math.sin(ang) * 5.0
        pts.push({ x: sx, y: cy, z: sz })
        vyxRingParticles(level, 'minecraft:end_rod', sx, cy, sz, rStar, 16)
      }
      vyxScheduleEffect(30, function () {
        if (!boss.isAlive()) return
        for (var k = 0; k < pts.length; k++) {
          var p = pts[k]
          vyxRingParticles(level, 'minecraft:end_rod', p.x, p.y, p.z, rStar, 16)
          vyxLineParticles(level, 'minecraft:end_rod', p.x, p.y, p.z, p.x, p.y + 14, p.z, 14)
          var ts = vyxGetCombatTargets(boss, 48, testTarget)
          for (var j = 0; j < ts.length; j++) {
            if (vyxDist2DSq(ts[j].x, ts[j].z, p.x, p.z) <= rStar * rStar) {
              vyxDealBossDamage(boss, ts[j], dmg * 1.0, true)
            }
          }
        }
      })
      return true
    }

    case 'astral_prism': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.beacon.power_select', 1.2, 1.5)
      vyxRingParticles(level, 'minecraft:end_rod', bx, by + 1, bz, 5.5, 24)
      vyxScheduleEffect(24, function () {
        if (!boss.isAlive()) return
        for (var i = 0; i < 2; i++) {
          var ang = Math.PI * i + 0.5
          vyxSpawnAdd(boss, 'minecraft:shulker', boss.x + Math.cos(ang) * 5.5, boss.y + 0.5, boss.z + Math.sin(ang) * 5.5, 45, true, false, 'Astral Prism')
        }
      })
      return true
    }

    case 'blood_tether': {
      if (!primary) return true
      var target = primary
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.wither.ambient', 1.2, 0.7)
      vyxLineParticles(level, 'minecraft:crimson_spore', bx, by + 1.5, bz, target.x, target.y + 1, target.z, 16)
      for (var pulse = 1; pulse <= 4; pulse++) {
        (function (delay) {
          vyxScheduleEffect(delay, function () {
            if (!boss.isAlive() || !target.isAlive() || String(target.level.dimension) !== ctrl.dim) return
            if (vyxDistSq(boss.x, boss.y, boss.z, target.x, target.y, target.z) > 324) return
            if (boss.hasLineOfSight && !boss.hasLineOfSight(target)) return
            vyxLineParticles(level, 'minecraft:damage_indicator', boss.x, boss.y + 1.5, boss.z, target.x, target.y + 1, target.z, 12)
            if (vyxDealBossDamage(boss, target, dmg * 0.45, true)) {
              boss.heal(Math.min(25, boss.getMaxHealth() * 0.02))
            }
          })
        })(24 + pulse * 20)
      }
      return true
    }

    case 'hemorrhage_ring': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.warden.heartbeat', 1.4, 0.8)
      vyxRingParticles(level, 'minecraft:crimson_spore', bx, by + 0.3, bz, 10.0, 32)
      for (var step = 0; step < 3; step++) {
        (function (r, delay) {
          vyxScheduleEffect(delay, function () {
            if (!boss.isAlive()) return
            vyxRingParticles(level, 'minecraft:damage_indicator', bx, by + 0.3, bz, r, Math.max(14, Math.floor(r * 5)))
            var ts = vyxGetCombatTargets(boss, 13, testTarget)
            for (var i = 0; i < ts.length; i++) {
              var d = Math.sqrt(vyxDist2DSq(ts[i].x, ts[i].z, bx, bz))
              if (Math.abs(d - r) <= 1.25) {
                vyxDealBossDamage(boss, ts[i], dmg * 0.9, true)
              }
            }
          })
        })(10.0 - step * 3.0, 24 + step * 10)
      }
      return true
    }

    case 'mirrored_decoys': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.illusioner.mirror_move', 1.3, 0.8)
      vyxRingParticles(level, 'minecraft:witch', bx, by + 1, bz, 4.0, 24)
      vyxScheduleEffect(24, function () {
        if (!boss.isAlive()) return
        for (var i = 0; i < 2; i++) {
          var ang = Math.PI * i + Math.random()
          vyxSpawnAdd(boss, cfg.base, boss.x + Math.cos(ang) * 5.0, boss.y + 0.2, boss.z + Math.sin(ang) * 5.0, 10, false, true, cfg.name)
        }
      })
      return true
    }

    case 'eldritch_gaze': {
      if (!primary) return true
      var gLen = 14.0
      var gHalfW = 1.8
      var dirX = primary.x - bx, dirZ = primary.z - bz
      var len = Math.sqrt(dirX * dirX + dirZ * dirZ) || 1
      dirX /= len; dirZ /= len
      var ex = bx + dirX * gLen, ez = bz + dirZ * gLen
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.elder_guardian.ambient', 1.2, 0.5)
      vyxCorridorParticles(level, 'minecraft:witch', bx, by + 0.8, bz, ex, ez, gHalfW, 16)
      vyxScheduleEffect(30, function () {
        if (!boss.isAlive()) return
        vyxCorridorParticles(level, 'minecraft:dragon_breath', bx, by + 0.8, bz, ex, ez, gHalfW, 18)
        var ts = vyxGetCombatTargets(boss, gLen + 2, testTarget)
        for (var i = 0; i < ts.length; i++) {
          if (vyxPointToSegmentDistSq(ts[i].x, ts[i].z, bx, bz, ex, ez) <= gHalfW * gHalfW) {
            ts[i].potionEffects.add('minecraft:darkness', 60, 0, false, true)
            vyxDealBossDamage(boss, ts[i], dmg * 1.05, true)
          }
        }
      })
      return true
    }

    case 'choir_hush': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.sculk_shrieker.shriek', 1.3, 1.5)
      vyxRingParticles(level, 'minecraft:sculk_soul', bx, by + 1, bz, 6.0, 28)
      vyxTellTargets(targets, 'aqua', '[The Hollow Choir] ', 'Verse of Hush — SNEAK or STAND STILL!')
      var snap = {}
      vyxScheduleEffect(28, function () {
        var ts = vyxGetCombatTargets(boss, 32, testTarget)
        for (var k = 0; k < ts.length; k++) snap[String(ts[k].uuid)] = { x: ts[k].x, z: ts[k].z }
      })
      vyxScheduleEffect(36, function () {
        if (!boss.isAlive()) return
        vyxPlaySound(level, bx, by, bz, 'minecraft:block.bell.resonate', 1.3, 0.7)
        var ts = vyxGetCombatTargets(boss, 32, testTarget)
        for (var k = 0; k < ts.length; k++) {
          var t = ts[k]
          var prev = snap[String(t.uuid)]
          var moved = prev ? Math.sqrt((t.x - prev.x) * (t.x - prev.x) + (t.z - prev.z) * (t.z - prev.z)) : 0
          if (t.isSprinting() || (!t.isCrouching() && moved > 0.35)) {
            vyxDealBossDamage(boss, t, dmg * 1.0, true)
          }
        }
      })
      return true
    }

    case 'choir_crescendo': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.warden.roar', 1.2, 1.2)
      vyxRingParticles(level, 'minecraft:sonic_boom', bx, by + 1, bz, 4.0, 8)
      vyxTellTargets(targets, 'aqua', '[The Hollow Choir] ', 'Verse of Crescendo — KEEP MOVING!')
      var snap2 = {}
      vyxScheduleEffect(28, function () {
        var ts = vyxGetCombatTargets(boss, 32, testTarget)
        for (var k = 0; k < ts.length; k++) snap2[String(ts[k].uuid)] = { x: ts[k].x, z: ts[k].z }
      })
      vyxScheduleEffect(36, function () {
        if (!boss.isAlive()) return
        vyxPlaySound(level, bx, by, bz, 'minecraft:entity.warden.sonic_boom', 1.1, 1.0)
        var ts = vyxGetCombatTargets(boss, 32, testTarget)
        for (var k = 0; k < ts.length; k++) {
          var t = ts[k]
          var prev = snap2[String(t.uuid)]
          var moved = prev ? Math.sqrt((t.x - prev.x) * (t.x - prev.x) + (t.z - prev.z) * (t.z - prev.z)) : 0
          if (t.isCrouching() || moved < 0.15) {
            vyxDealBossDamage(boss, t, dmg * 1.0, true)
          }
        }
      })
      return true
    }

    case 'void_blink_strike': {
      if (!primary) return true
      var rBlink = 3.5
      var dstX = primary.x + (Math.random() - 0.5) * 3.0
      var dstY = primary.y
      var dstZ = primary.z + (Math.random() - 0.5) * 3.0
      vyxPlaySound(level, dstX, dstY, dstZ, 'minecraft:entity.enderman.teleport', 1.2, 0.7)
      vyxRingParticles(level, 'minecraft:portal', dstX, dstY + 0.4, dstZ, rBlink, 24)
      vyxScheduleEffect(24, function () {
        if (!boss.isAlive()) return
        boss.setPosition(dstX, dstY, dstZ)
        vyxRingParticles(level, 'minecraft:dragon_breath', dstX, dstY + 0.8, dstZ, rBlink, 24)
        var ts = vyxGetCombatTargets(boss, rBlink + 2, testTarget)
        for (var i = 0; i < ts.length; i++) {
          if (vyxDist2DSq(ts[i].x, ts[i].z, dstX, dstZ) <= rBlink * rBlink) {
            vyxDealBossDamage(boss, ts[i], dmg * 1.05, false)
          }
        }
      })
      return true
    }

    case 'rift_anchors': {
      var rHalf = 1.8
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.end_portal.spawn', 0.9, 1.5)
      var ax1 = bx - 7, az1 = bz - 5
      var ax2 = bx + 7, az2 = bz + 5
      vyxRingParticles(level, 'minecraft:reverse_portal', ax1, by + 1, az1, 1.5, 14)
      vyxRingParticles(level, 'minecraft:reverse_portal', ax2, by + 1, az2, 1.5, 14)
      vyxCorridorParticles(level, 'minecraft:portal', ax1, by + 0.8, az1, ax2, az2, rHalf, 16)
      vyxScheduleEffect(32, function () {
        if (!boss.isAlive()) return
        vyxCorridorParticles(level, 'minecraft:dragon_breath', ax1, by + 0.8, az1, ax2, az2, rHalf, 20)
        var ts = vyxGetCombatTargets(boss, 24, testTarget)
        for (var i = 0; i < ts.length; i++) {
          if (vyxPointToSegmentDistSq(ts[i].x, ts[i].z, ax1, az1, ax2, az2) <= rHalf * rHalf) {
            vyxDealBossDamage(boss, ts[i], dmg * 1.0, true)
          }
        }
      })
      return true
    }

    case 'brood_pounce': {
      if (!primary) return true
      var rPounce = 4.0
      var lx = primary.x, ly = primary.y, lz = primary.z
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.ravager.roar', 1.2, 1.2)
      vyxRingParticles(level, 'minecraft:flame', lx, ly + 0.2, lz, rPounce, 26)
      vyxSetVel(boss, 0, 0.85, 0)
      vyxScheduleEffect(26, function () {
        if (!boss.isAlive()) return
        boss.setPosition(lx, ly, lz)
        vyxRingParticles(level, 'minecraft:explosion', lx, ly + 0.4, lz, rPounce, 14)
        vyxPlaySound(level, lx, ly, lz, 'minecraft:entity.generic.explode', 1.1, 0.8)
        var ts = vyxGetCombatTargets(boss, rPounce + 2, testTarget)
        for (var i = 0; i < ts.length; i++) {
          if (vyxDist2DSq(ts[i].x, ts[i].z, lx, lz) <= rPounce * rPounce) {
            vyxDealBossDamage(boss, ts[i], dmg * 1.05, false)
          }
        }
      })
      return true
    }

    case 'meteor_barrage': {
      var rMet = 2.5
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.ghast.shoot', 1.3, 0.6)
      var impacts = []
      for (var i = 0; i < 5; i++) {
        var ang = Math.random() * Math.PI * 2
        var r = 2 + Math.random() * 8
        var mx = (primary ? primary.x : bx) + Math.cos(ang) * r
        var mz = (primary ? primary.z : bz) + Math.sin(ang) * r
        var my = primary ? primary.y : by
        impacts.push({ x: mx, y: my, z: mz })
        vyxRingParticles(level, 'minecraft:flame', mx, my + 0.2, mz, rMet, 18)
      }
      vyxScheduleEffect(32, function () {
        if (!boss.isAlive()) return
        for (var k = 0; k < impacts.length; k++) {
          var im = impacts[k]
          vyxRingParticles(level, 'minecraft:flame', im.x, im.y + 0.2, im.z, rMet, 16)
          vyxLineParticles(level, 'minecraft:lava', im.x, im.y + 14, im.z, im.x, im.y, im.z, 12)
          vyxParticles(level, 'minecraft:explosion', im.x, im.y + 0.5, im.z, 0.5, 0.5, 0.5, 5, 0.1)
          var ts = vyxGetCombatTargets(boss, 48, testTarget)
          for (var j = 0; j < ts.length; j++) {
            if (vyxDist2DSq(ts[j].x, ts[j].z, im.x, im.z) <= rMet * rMet) {
              vyxSetVel(ts[j], 0, 0.85, 0)
              vyxDealBossDamage(boss, ts[j], dmg * 1.0, true)
            }
          }
        }
      })
      return true
    }

    case 'sulphur_geyser': {
      var rGey = 2.2
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.lava.pop', 1.4, 0.6)
      var geysers = []
      var dirX = primary ? (primary.x - bx) : 1
      var dirZ = primary ? (primary.z - bz) : 0
      var len = Math.sqrt(dirX * dirX + dirZ * dirZ) || 1
      dirX /= len; dirZ /= len
      for (var i = 1; i <= 4; i++) {
        var gx = bx + dirX * (i * 3.0)
        var gz = bz + dirZ * (i * 3.0)
        geysers.push({ x: gx, y: by, z: gz })
        vyxRingParticles(level, 'minecraft:happy_villager', gx, by + 0.2, gz, rGey, 16)
      }
      vyxScheduleEffect(26, function () {
        if (!boss.isAlive()) return
        for (var k = 0; k < geysers.length; k++) {
          var g = geysers[k]
          vyxRingParticles(level, 'minecraft:happy_villager', g.x, g.y + 0.2, g.z, rGey, 16)
          vyxLineParticles(level, 'minecraft:campfire_cosy_smoke', g.x, g.y, g.z, g.x, g.y + 6, g.z, 10)
          var ts = vyxGetCombatTargets(boss, 48, testTarget)
          for (var j = 0; j < ts.length; j++) {
            if (vyxDist2DSq(ts[j].x, ts[j].z, g.x, g.z) <= rGey * rGey) {
              ts[j].potionEffects.add('minecraft:weakness', 80, 1, false, true)
              vyxDealBossDamage(boss, ts[j], dmg * 1.0, true)
            }
          }
        }
      })
      return true
    }

    case 'acid_rain_cloud': {
      var rSafe = 4.0
      vyxPlaySound(level, bx, by, bz, 'minecraft:weather.rain.above', 1.3, 0.7)
      var safeX = bx + (Math.random() - 0.5) * 6
      var safeZ = bz + (Math.random() - 0.5) * 6
      vyxRingParticles(level, 'minecraft:end_rod', safeX, by + 0.3, safeZ, rSafe, 28)
      vyxLineParticles(level, 'minecraft:end_rod', safeX, by, safeZ, safeX, by + 8, safeZ, 10)
      vyxScheduleEffect(36, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:item_slime', bx, by + 4, bz, 14.0, 36)
        var ts = vyxGetCombatTargets(boss, 24, testTarget)
        for (var i = 0; i < ts.length; i++) {
          if (vyxDist2DSq(ts[i].x, ts[i].z, safeX, safeZ) > rSafe * rSafe) {
            ts[i].potionEffects.add('minecraft:poison', 60, 1, false, true)
            vyxDealBossDamage(boss, ts[i], dmg * 0.95, true)
          }
        }
      })
      return true
    }

    case 'solar_flare_sweep': {
      var rFlare = 9.0
      vyxPlaySound(level, bx, by, bz, 'minecraft:item.firecharge.use', 1.3, 1.4)
      vyxRingParticles(level, 'minecraft:flame', bx, by + 0.6, bz, rFlare, 36)
      vyxScheduleEffect(26, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:soul_fire_flame', bx, by + 0.6, bz, rFlare, 36)
        var ts = vyxGetCombatTargets(boss, rFlare, testTarget)
        for (var i = 0; i < ts.length; i++) {
          if (vyxDist2DSq(ts[i].x, ts[i].z, bx, bz) <= rFlare * rFlare && (ts[i].y - by) < 1.1) {
            vyxDealBossDamage(boss, ts[i], dmg * 1.0, true)
            ts[i].setRemainingFireTicks(50)
          }
        }
      })
      return true
    }

    case 'quicksilver_afterimage': {
      var rQuick = 2.5
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.breeze.slide', 1.3, 1.4)
      var pts = []
      for (var i = 0; i < 3; i++) {
        var ang = (Math.PI * 2 * i) / 3
        var qx = bx + Math.cos(ang) * 6.0
        var qz = bz + Math.sin(ang) * 6.0
        pts.push({ x: qx, y: by, z: qz })
        vyxRingParticles(level, 'minecraft:electric_spark', qx, by + 0.4, qz, rQuick, 18)
      }
      vyxScheduleEffect(28, function () {
        if (!boss.isAlive()) return
        for (var k = 0; k < pts.length; k++) {
          var p = pts[k]
          vyxRingParticles(level, 'minecraft:electric_spark', p.x, p.y + 0.4, p.z, rQuick, 16)
          vyxParticles(level, 'minecraft:explosion', p.x, p.y + 0.5, p.z, 0.4, 0.4, 0.4, 4, 0.1)
          var ts = vyxGetCombatTargets(boss, 24, testTarget)
          for (var j = 0; j < ts.length; j++) {
            if (vyxDist2DSq(ts[j].x, ts[j].z, p.x, p.z) <= rQuick * rQuick) {
              vyxDealBossDamage(boss, ts[j], dmg * 0.95, true)
            }
          }
        }
      })
      return true
    }

    case 'storm_eye_safezone': {
      var rEye = 5.0
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.lightning_bolt.thunder', 1.4, 0.7)
      var eyeX = bx + (Math.random() - 0.5) * 6
      var eyeZ = bz + (Math.random() - 0.5) * 6
      vyxRingParticles(level, 'minecraft:end_rod', eyeX, by + 0.4, eyeZ, rEye, 32)
      vyxLineParticles(level, 'minecraft:end_rod', eyeX, by, eyeZ, eyeX, by + 10, eyeZ, 12)
      vyxTellTargets(targets, 'light_purple', '[Storm Eye] ', 'Step inside the glowing eye before the storm breaks!')
      vyxScheduleEffect(40, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:electric_spark', bx, by + 1, bz, 16.0, 40)
        vyxPlaySound(level, bx, by, bz, 'minecraft:entity.lightning_bolt.impact', 1.4, 0.8)
        var ts = vyxGetCombatTargets(boss, 32, testTarget)
        for (var j = 0; j < ts.length; j++) {
          if (vyxDist2DSq(ts[j].x, ts[j].z, eyeX, eyeZ) > rEye * rEye) {
            vyxDealBossDamage(boss, ts[j], dmg * 1.1, true)
          }
        }
      })
      return true
    }

    case 'orbital_vortex': {
      var rOrb = 12.0
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.breeze.wind_burst', 1.3, 0.6)
      vyxRingParticles(level, 'minecraft:cloud', bx, by + 1, bz, rOrb, 32)
      vyxScheduleEffect(26, function () {
        if (!boss.isAlive()) return
        var ts = vyxGetCombatTargets(boss, rOrb, testTarget)
        for (var i = 0; i < ts.length; i++) {
          if (vyxDist2DSq(ts[i].x, ts[i].z, bx, bz) <= rOrb * rOrb) {
            vyxSetVel(ts[i], 0, 0.8, 0)
            vyxDealBossDamage(boss, ts[i], dmg * 0.95, true)
          }
        }
      })
      return true
    }

    case 'convergence_collapse': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.ender_dragon.growl', 1.4, 0.7)
      vyxRingParticles(level, 'minecraft:end_rod', bx, by + 0.5, bz, 4.0, 24)
      vyxRingParticles(level, 'minecraft:dragon_breath', bx, by + 0.5, bz, 12.0, 36)
      var rings = [4.0, 8.0, 12.0]
      for (var rIdx = 0; rIdx < rings.length; rIdx++) {
        (function (rad, delay) {
          vyxScheduleEffect(delay, function () {
            if (!boss.isAlive()) return
            vyxRingParticles(level, 'minecraft:dragon_breath', bx, by + 0.4, bz, rad, Math.floor(rad * 5))
            var ts = vyxGetCombatTargets(boss, 16, testTarget)
            for (var i = 0; i < ts.length; i++) {
              var d = Math.sqrt(vyxDist2DSq(ts[i].x, ts[i].z, bx, bz))
              if (Math.abs(d - rad) <= 1.25 && (ts[i].y - by) < 1.2) {
                vyxDealBossDamage(boss, ts[i], dmg * 1.0, true)
              }
            }
          })
        })(rings[rIdx], 24 + rIdx * 10)
      }
      return true
    }

    case 'singularity_finale': {
      var rFinSafe = 4.5
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.wither.spawn', 1.5, 1.3)
      var safeX = bx + (Math.random() - 0.5) * 4
      var safeZ = bz + (Math.random() - 0.5) * 4
      vyxRingParticles(level, 'minecraft:end_rod', safeX, by + 0.4, safeZ, rFinSafe, 32)
      vyxLineParticles(level, 'minecraft:end_rod', safeX, by, safeZ, safeX, by + 10, safeZ, 12)
      vyxRingParticles(level, 'minecraft:dragon_breath', bx, by + 0.6, bz, 24.0, 48)
      vyxTellTargets(targets, 'light_purple', '[VYX, the Convergence] ', 'Singularity collapsing — enter the white starlight ring!')
      vyxScheduleEffect(36, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:dragon_breath', bx, by + 1, bz, 18.0, 48)
        vyxPlaySound(level, bx, by, bz, 'minecraft:entity.warden.sonic_boom', 1.3, 0.8)
        var ts = vyxGetCombatTargets(boss, 24, testTarget)
        for (var i = 0; i < ts.length; i++) {
          if (vyxDist2DSq(ts[i].x, ts[i].z, safeX, safeZ) > rFinSafe * rFinSafe) {
            vyxDealBossDamage(boss, ts[i], dmg * 1.12, true)
          }
        }
      })
      return true
    }

    // =========================================================================
    // 15 PHASE-3 SIGNATURE SET-PIECES (Arena + Teamwork + >=1.2s Telegraph)
    // =========================================================================

    // 1. Briar King: Overgrowth Maze — 2 concentric green briar rings with a glowing white corridor gap
    case 'setpiece_overgrowth_maze': {
      var safeAng = Math.random() * Math.PI * 2
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.ravager.roar', 1.3, 0.6)
      vyxTellTargets(targets, 'green', '[Oberyx] ', 'Overgrowth Maze — stand in the glowing white gap!')
      // Draw safe corridor marker
      vyxLineParticles(level, 'minecraft:end_rod', bx, by + 0.6, bz, bx + Math.cos(safeAng) * 12, by + 0.6, bz + Math.sin(safeAng) * 12, 16)
      vyxRingParticles(level, 'minecraft:happy_villager', bx, by + 0.4, bz, 5.5, 32)
      vyxRingParticles(level, 'minecraft:happy_villager', bx, by + 0.4, bz, 10.0, 44)
      vyxScheduleEffect(32, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:spore_blossom_air', bx, by + 0.6, bz, 5.5, 32)
        vyxRingParticles(level, 'minecraft:spore_blossom_air', bx, by + 0.6, bz, 10.0, 44)
        var ts = vyxGetCombatTargets(boss, 13, testTarget)
        for (var i = 0; i < ts.length; i++) {
          var t = ts[i]
          var d = Math.sqrt(vyxDist2DSq(t.x, t.z, bx, bz))
          var ang = Math.atan2(t.z - bz, t.x - bx)
          var diff = Math.abs(Math.atan2(Math.sin(ang - safeAng), Math.cos(ang - safeAng)))
          if (diff > 0.45 && (Math.abs(d - 5.5) <= 1.5 || Math.abs(d - 10.0) <= 1.5)) {
            t.potionEffects.add('minecraft:slowness', 60, 2, false, true)
            vyxDealBossDamage(boss, t, dmg * 1.0, false)
          }
        }
      })
      return true
    }

    // 2. Tempest Wyrm: Skyfall Corridor — 3 wind-shear lanes, then dives low for 4.5s melee punish
    case 'setpiece_skyfall_corridor': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.breeze.wind_burst', 1.4, 0.7)
      vyxTellTargets(targets, 'aqua', '[Zephyrion] ', 'Skyfall Corridor — weave between the gale lanes, then strike!')
      var laneOffsets = [-6.0, 0.0, 6.0]
      for (var l = 0; l < laneOffsets.length; l++) {
        vyxCorridorParticles(level, 'minecraft:cloud', bx - 12, by + 0.4, bz + laneOffsets[l], bx + 12, bz + laneOffsets[l], 1.5, 16)
      }
      vyxScheduleEffect(30, function () {
        if (!boss.isAlive()) return
        for (var l2 = 0; l2 < laneOffsets.length; l2++) {
          vyxCorridorParticles(level, 'minecraft:gust', bx - 12, by + 0.8, bz + laneOffsets[l2], bx + 12, bz + laneOffsets[l2], 1.5, 12)
        }
        var ts = vyxGetCombatTargets(boss, 16, testTarget)
        for (var i = 0; i < ts.length; i++) {
          for (var l3 = 0; l3 < laneOffsets.length; l3++) {
            if (Math.abs(ts[i].x - bx) <= 12.0 && Math.abs(ts[i].z - (bz + laneOffsets[l3])) <= 1.5) {
              vyxSetVel(ts[i], 0, 0.65, 0)
              vyxDealBossDamage(boss, ts[i], dmg * 1.0, true)
              break
            }
          }
        }
        ctrl.diveTicks = 90
      })
      return true
    }

    // 3. Cinderlord: Rotating Fire Wall with a 3-block safe gap
    case 'setpiece_rotating_firewall': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.blaze.shoot', 1.4, 0.6)
      vyxTellTargets(targets, 'red', '[Cinderlord Azhgar] ', 'Rotating Fire Wall — step through the glowing gap at radius 5-8!')
      for (var step = 0; step < 6; step++) {
        (function (sIdx, delay) {
          var ang = (Math.PI * 2 * sIdx) / 6
          var dx = Math.cos(ang), dz = Math.sin(ang)
          // Telegraph 24 ticks before each sweep step
          vyxScheduleEffect(delay, function () {
            if (!boss.isAlive()) return
            // Inner arm 0..4.5 and outer arm 8.5..13 (gap at 4.5..8.5!)
            vyxLineParticles(level, 'minecraft:flame', bx, by + 0.5, bz, bx + dx * 4.5, by + 0.5, bz + dz * 4.5, 8)
            vyxLineParticles(level, 'minecraft:flame', bx + dx * 8.5, by + 0.5, bz + dz * 8.5, bx + dx * 13.0, by + 0.5, bz + dz * 13.0, 8)
            vyxParticles(level, 'minecraft:end_rod', bx + dx * 6.5, by + 0.6, bz + dz * 6.5, 0.4, 0.3, 0.4, 6, 0.01)
          })
          vyxScheduleEffect(delay + 24, function () {
            if (!boss.isAlive()) return
            vyxLineParticles(level, 'minecraft:lava', bx, by + 0.8, bz, bx + dx * 4.5, by + 0.8, bz + dz * 4.5, 8)
            vyxLineParticles(level, 'minecraft:lava', bx + dx * 8.5, by + 0.8, bz + dz * 8.5, bx + dx * 13.0, by + 0.8, bz + dz * 13.0, 8)
            var ts = vyxGetCombatTargets(boss, 14, testTarget)
            for (var i = 0; i < ts.length; i++) {
              var d1 = vyxPointToSegmentDistSq(ts[i].x, ts[i].z, bx, bz, bx + dx * 4.5, bz + dz * 4.5)
              var d2 = vyxPointToSegmentDistSq(ts[i].x, ts[i].z, bx + dx * 8.5, bz + dz * 8.5, bx + dx * 13.0, bz + dz * 13.0)
              if (d1 <= 1.69 || d2 <= 1.69) {
                vyxDealBossDamage(boss, ts[i], dmg * 0.95, true)
                ts[i].setRemainingFireTicks(40)
              }
            }
          })
        })(step, step * 14)
      }
      return true
    }

    // 4. Drowned Regent: Rising Tide — only marked bubble geyser rings are safe
    case 'setpiece_rising_tide': {
      var rBub = 3.2
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.elder_guardian.curse', 1.3, 0.7)
      vyxTellTargets(targets, 'aqua', '[Thalassor] ', 'Rising Tide — stand inside a glowing bubble ring to survive!')
      var bubbles = []
      var count = Math.min(3, Math.max(2, targets.length))
      for (var i = 0; i < count; i++) {
        var ang = (Math.PI * 2 * i) / count + 0.4
        var ux = bx + Math.cos(ang) * 6.5
        var uz = bz + Math.sin(ang) * 6.5
        bubbles.push({ x: ux, z: uz })
        vyxRingParticles(level, 'minecraft:bubble_pop', ux, by + 0.3, uz, rBub, 24)
        vyxLineParticles(level, 'minecraft:end_rod', ux, by, uz, ux, by + 6, uz, 8)
      }
      vyxScheduleEffect(36, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:splash', bx, by + 1.2, bz, 15.0, 48)
        vyxPlaySound(level, bx, by, bz, 'minecraft:entity.player.splash.high_speed', 1.3, 0.7)
        var ts = vyxGetCombatTargets(boss, 24, testTarget)
        for (var j = 0; j < ts.length; j++) {
          var safe = false
          for (var b = 0; b < bubbles.length; b++) {
            if (vyxDist2DSq(ts[j].x, ts[j].z, bubbles[b].x, bubbles[b].z) <= rBub * rBub) {
              safe = true; break
            }
          }
          if (!safe) {
            vyxDealBossDamage(boss, ts[j], dmg * 1.05, true)
          }
        }
      })
      return true
    }

    // 5. Rotking: Miasma Collapse — outer rot contracts toward a clean-air sanctuary ring
    case 'setpiece_miasma_collapse': {
      var rSanct = 4.2
      var sx = bx + (Math.random() - 0.5) * 6
      var sz = bz + (Math.random() - 0.5) * 6
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.slime.squish', 1.4, 0.4)
      vyxTellTargets(targets, 'green', '[Morgrath] ', 'Miasma Collapse — gather inside the clean-air sanctuary ring!')
      vyxRingParticles(level, 'minecraft:end_rod', sx, by + 0.3, sz, rSanct, 28)
      vyxRingParticles(level, 'minecraft:item_slime', bx, by + 0.5, bz, 12.0, 36)
      vyxScheduleEffect(34, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:dragon_breath', bx, by + 0.8, bz, 10.0, 40)
        var ts = vyxGetCombatTargets(boss, 22, testTarget)
        for (var i = 0; i < ts.length; i++) {
          if (vyxDist2DSq(ts[i].x, ts[i].z, sx, sz) > rSanct * rSanct) {
            ts[i].potionEffects.add('minecraft:poison', 80, 1, false, true)
            vyxDealBossDamage(boss, ts[i], dmg * 1.0, true)
          }
        }
      })
      return true
    }

    // 6. Fallen Constellation: Zodiac Beams — 2 staggered waves of star-chords across the arena
    case 'setpiece_zodiac_beams': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.amethyst_cluster.break', 1.4, 1.3)
      vyxTellTargets(targets, 'blue', '[Astraea] ', 'Zodiac Beams — step between the starlight chords!')
      for (var w = 0; w < 2; w++) {
        (function (wave, delay) {
          var chords = []
          for (var c = 0; c < 3; c++) {
            var a1 = (Math.PI * 2 * c) / 3 + wave * 0.55
            var a2 = a1 + 2.3
            chords.push({
              x1: bx + Math.cos(a1) * 11, z1: bz + Math.sin(a1) * 11,
              x2: bx + Math.cos(a2) * 11, z2: bz + Math.sin(a2) * 11,
            })
          }
          vyxScheduleEffect(delay, function () {
            if (!boss.isAlive()) return
            for (var k = 0; k < chords.length; k++) {
              vyxCorridorParticles(level, 'minecraft:end_rod', chords[k].x1, by + 0.6, chords[k].z1, chords[k].x2, chords[k].z2, 1.2, 14)
            }
          })
          vyxScheduleEffect(delay + 28, function () {
            if (!boss.isAlive()) return
            vyxPlaySound(level, bx, by, bz, 'minecraft:entity.lightning_bolt.impact', 0.9, 1.5)
            var ts = vyxGetCombatTargets(boss, 16, testTarget)
            for (var i = 0; i < ts.length; i++) {
              for (var k2 = 0; k2 < chords.length; k2++) {
                if (vyxPointToSegmentDistSq(ts[i].x, ts[i].z, chords[k2].x1, chords[k2].z1, chords[k2].x2, chords[k2].z2) <= 1.44) {
                  vyxDealBossDamage(boss, ts[i], dmg * 1.0, true)
                  break
                }
              }
            }
          })
        })(w, w * 32)
      }
      return true
    }

    // 7. Sanguine Sovereign: Crimson Ritual — tether all players; step into sanctum ring to snap chain
    case 'setpiece_crimson_ritual': {
      var rSanc = 3.5
      var sx = bx + (Math.random() - 0.5) * 8
      var sz = bz + (Math.random() - 0.5) * 8
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.warden.heartbeat', 1.4, 0.7)
      vyxTellTargets(targets, 'red', '[Haemarch] ', 'Crimson Ritual — step into the white sanctum ring to cleanse the blood mark!')
      vyxRingParticles(level, 'minecraft:end_rod', sx, by + 0.3, sz, rSanc, 24)
      for (var i = 0; i < targets.length; i++) {
        vyxLineParticles(level, 'minecraft:crimson_spore', bx, by + 1.4, bz, targets[i].x, targets[i].y + 1, targets[i].z, 12)
      }
      vyxScheduleEffect(36, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:damage_indicator', bx, by + 0.8, bz, 12.0, 36)
        var ts = vyxGetCombatTargets(boss, 24, testTarget)
        for (var j = 0; j < ts.length; j++) {
          if (vyxDist2DSq(ts[j].x, ts[j].z, sx, sz) > rSanc * rSanc) {
            if (vyxDealBossDamage(boss, ts[j], dmg * 1.05, true)) {
              boss.heal(Math.min(30, boss.getMaxHealth() * 0.02))
            }
          }
        }
      })
      return true
    }

    // 8. Outer Warden: Reality Split — West half detonates, then East half (cross the white line!)
    case 'setpiece_reality_split': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.end_portal.spawn', 1.1, 1.3)
      vyxTellTargets(targets, 'light_purple', "[Yth'agul] ", 'Reality Split — cross the white line! West burns first, then East!')
      vyxLineParticles(level, 'minecraft:end_rod', bx, by + 0.5, bz - 14, bx, by + 0.5, bz + 14, 24)
      // Telegraph West half
      for (var row = -10; row <= 10; row += 5) {
        vyxLineParticles(level, 'minecraft:witch', bx - 12, by + 0.4, bz + row, bx - 0.5, by + 0.4, bz + row, 10)
      }
      vyxScheduleEffect(30, function () {
        if (!boss.isAlive()) return
        vyxPlaySound(level, bx - 5, by, bz, 'minecraft:entity.warden.sonic_boom', 1.0, 1.2)
        var ts = vyxGetCombatTargets(boss, 18, testTarget)
        for (var i = 0; i < ts.length; i++) {
          if (ts[i].x < bx - 0.3) vyxDealBossDamage(boss, ts[i], dmg * 1.05, true)
        }
        // Telegraph East half
        vyxLineParticles(level, 'minecraft:end_rod', bx, by + 0.5, bz - 14, bx, by + 0.5, bz + 14, 24)
        for (var r2 = -10; r2 <= 10; r2 += 5) {
          vyxLineParticles(level, 'minecraft:witch', bx + 0.5, by + 0.4, bz + r2, bx + 12, by + 0.4, bz + r2, 10)
        }
      })
      vyxScheduleEffect(62, function () {
        if (!boss.isAlive()) return
        vyxPlaySound(level, bx + 5, by, bz, 'minecraft:entity.warden.sonic_boom', 1.0, 1.2)
        var ts = vyxGetCombatTargets(boss, 18, testTarget)
        for (var i = 0; i < ts.length; i++) {
          if (ts[i].x > bx + 0.3) vyxDealBossDamage(boss, ts[i], dmg * 1.05, true)
        }
      })
      return true
    }

    // 9. Hollow Choir: Silent Requiem — 3 staggered sonic pulses; sprinting players get marked and struck
    case 'setpiece_silent_requiem': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.sculk_shrieker.shriek', 1.4, 0.8)
      vyxTellTargets(targets, 'aqua', '[The Hollow Choir] ', 'Silent Requiem — walk, do NOT sprint, for 3 pulses!')
      for (var p = 0; p < 3; p++) {
        (function (delay) {
          var snapR = {}
          vyxScheduleEffect(delay, function () {
            if (!boss.isAlive()) return
            vyxRingParticles(level, 'minecraft:sculk_soul', bx, by + 1, bz, 8.0, 28)
            var ts = vyxGetCombatTargets(boss, 32, testTarget)
            for (var k = 0; k < ts.length; k++) snapR[String(ts[k].uuid)] = { x: ts[k].x, z: ts[k].z }
          })
          vyxScheduleEffect(delay + 24, function () {
            if (!boss.isAlive()) return
            vyxPlaySound(level, bx, by, bz, 'minecraft:block.bell.resonate', 1.2, 0.8)
            var ts = vyxGetCombatTargets(boss, 32, testTarget)
            for (var k = 0; k < ts.length; k++) {
              var t = ts[k]
              var prev = snapR[String(t.uuid)]
              var moved = prev ? Math.sqrt((t.x - prev.x) * (t.x - prev.x) + (t.z - prev.z) * (t.z - prev.z)) : 0
              if (t.isSprinting() || moved > 6.0) {
                vyxParticles(level, 'minecraft:sonic_boom', t.x, t.y + 1, t.z, 0.2, 0.2, 0.2, 1, 0)
                vyxDealBossDamage(boss, t, dmg * 0.9, true)
              }
            }
          })
        })(p * 28)
      }
      return true
    }

    // 10. Void Herald: Void Checkerboard — NW+SE quadrants detonate, then NE+SW
    case 'setpiece_void_checkerboard': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.enderman.teleport', 1.3, 0.6)
      vyxTellTargets(targets, 'light_purple', '[Vesper] ', 'Void Checkerboard — dodge the glowing quadrants!')
      vyxLineParticles(level, 'minecraft:end_rod', bx - 12, by + 0.4, bz, bx + 12, by + 0.4, bz, 20)
      vyxLineParticles(level, 'minecraft:end_rod', bx, by + 0.4, bz - 12, bx, by + 0.4, bz + 12, 20)
      vyxRingParticles(level, 'minecraft:portal', bx - 5, by + 0.4, bz - 5, 3.5, 20)
      vyxRingParticles(level, 'minecraft:portal', bx + 5, by + 0.4, bz + 5, 3.5, 20)
      vyxScheduleEffect(30, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:dragon_breath', bx - 5, by + 0.6, bz - 5, 4.0, 20)
        vyxRingParticles(level, 'minecraft:dragon_breath', bx + 5, by + 0.6, bz + 5, 4.0, 20)
        var ts = vyxGetCombatTargets(boss, 16, testTarget)
        for (var i = 0; i < ts.length; i++) {
          var dx = ts[i].x - bx, dz = ts[i].z - bz
          if ((dx < 0 && dz < 0) || (dx > 0 && dz > 0)) vyxDealBossDamage(boss, ts[i], dmg * 1.0, true)
        }
        vyxRingParticles(level, 'minecraft:portal', bx - 5, by + 0.4, bz + 5, 3.5, 20)
        vyxRingParticles(level, 'minecraft:portal', bx + 5, by + 0.4, bz - 5, 3.5, 20)
      })
      vyxScheduleEffect(62, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:dragon_breath', bx - 5, by + 0.6, bz + 5, 4.0, 20)
        vyxRingParticles(level, 'minecraft:dragon_breath', bx + 5, by + 0.6, bz - 5, 4.0, 20)
        var ts = vyxGetCombatTargets(boss, 16, testTarget)
        for (var i = 0; i < ts.length; i++) {
          var dx = ts[i].x - bx, dz = ts[i].z - bz
          if ((dx < 0 && dz > 0) || (dx > 0 && dz < 0)) vyxDealBossDamage(boss, ts[i], dmg * 1.0, true)
        }
      })
      return true
    }

    // 11. Mars Broodmother: Red Stampede — 3 parallel crimson corridors + low-gravity knock-up
    case 'setpiece_red_stampede': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.ravager.roar', 1.4, 0.9)
      vyxTellTargets(targets, 'red', '[Ares Prime] ', 'Red Stampede — sidestep the 3 crimson charge lanes!')
      var xs = [-6.0, 0.0, 6.0]
      for (var i = 0; i < xs.length; i++) {
        vyxCorridorParticles(level, 'minecraft:flame', bx + xs[i], by + 0.3, bz - 12, bx + xs[i], bz + 12, 1.5, 16)
      }
      vyxScheduleEffect(30, function () {
        if (!boss.isAlive()) return
        vyxPlaySound(level, bx, by, bz, 'minecraft:entity.generic.explode', 1.2, 0.7)
        for (var k = 0; k < xs.length; k++) {
          vyxCorridorParticles(level, 'minecraft:lava', bx + xs[k], by + 0.6, bz - 12, bx + xs[k], bz + 12, 1.5, 16)
        }
        var ts = vyxGetCombatTargets(boss, 16, testTarget)
        for (var j = 0; j < ts.length; j++) {
          for (var k2 = 0; k2 < xs.length; k2++) {
            if (Math.abs(ts[j].z - bz) <= 12.0 && Math.abs(ts[j].x - (bx + xs[k2])) <= 1.5) {
              vyxSetVel(ts[j], 0, 0.85, 0)
              vyxDealBossDamage(boss, ts[j], dmg * 1.05, false)
              break
            }
          }
        }
      })
      return true
    }

    // 12. Venus Matriarch: Sulphur Caldera — safe donut ring between radius 6.5 and 11.5
    case 'setpiece_sulphur_caldera': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:block.lava.pop', 1.5, 0.5)
      vyxTellTargets(targets, 'yellow', '[Ishtar] ', 'Sulphur Caldera — stand in the glowing outer ring (radius 6.5 to 11.5)!')
      vyxRingParticles(level, 'minecraft:end_rod', bx, by + 0.4, bz, 6.5, 32)
      vyxRingParticles(level, 'minecraft:end_rod', bx, by + 0.4, bz, 11.5, 44)
      vyxScheduleEffect(36, function () {
        if (!boss.isAlive()) return
        vyxRingParticles(level, 'minecraft:flame', bx, by + 0.6, bz, 4.0, 24)
        vyxRingParticles(level, 'minecraft:flame', bx, by + 0.6, bz, 14.0, 44)
        var ts = vyxGetCombatTargets(boss, 24, testTarget)
        for (var i = 0; i < ts.length; i++) {
          var d = Math.sqrt(vyxDist2DSq(ts[i].x, ts[i].z, bx, bz))
          if (d < 6.5 || d > 11.5) {
            ts[i].potionEffects.add('minecraft:weakness', 60, 1, false, true)
            vyxDealBossDamage(boss, ts[i], dmg * 1.05, true)
          }
        }
      })
      return true
    }

    // 13. Mercury Courier: Solar Terminator — sweeping solar line marches across arena with a 3-block shadow pocket
    case 'setpiece_solar_terminator': {
      var gapZ = bz + (Math.random() - 0.5) * 6
      vyxPlaySound(level, bx, by, bz, 'minecraft:item.firecharge.use', 1.4, 1.2)
      vyxTellTargets(targets, 'white', '[Hermaion] ', 'Solar Terminator — slip through the glowing shadow pocket!')
      for (var w = 0; w < 3; w++) {
        (function (waveX, delay) {
          vyxScheduleEffect(delay, function () {
            if (!boss.isAlive()) return
            vyxLineParticles(level, 'minecraft:flame', waveX, by + 0.5, bz - 12, waveX, by + 0.5, gapZ - 2.2, 10)
            vyxLineParticles(level, 'minecraft:flame', waveX, by + 0.5, gapZ + 2.2, waveX, by + 0.5, bz + 12, 10)
            vyxParticles(level, 'minecraft:end_rod', waveX, by + 0.6, gapZ, 0.4, 0.4, 0.4, 6, 0.01)
          })
          vyxScheduleEffect(delay + 24, function () {
            if (!boss.isAlive()) return
            vyxLineParticles(level, 'minecraft:soul_fire_flame', waveX, by + 0.8, bz - 12, waveX, by + 0.8, gapZ - 2.2, 10)
            vyxLineParticles(level, 'minecraft:soul_fire_flame', waveX, by + 0.8, gapZ + 2.2, waveX, by + 0.8, bz + 12, 10)
            var ts = vyxGetCombatTargets(boss, 18, testTarget)
            for (var i = 0; i < ts.length; i++) {
              if (Math.abs(ts[i].x - waveX) <= 1.4 && Math.abs(ts[i].z - gapZ) > 2.2) {
                vyxDealBossDamage(boss, ts[i], dmg * 1.0, true)
                ts[i].setRemainingFireTicks(40)
              }
            }
          })
        })(bx - 8 + w * 8, w * 18)
      }
      return true
    }

    // 14. Jupiter Storm: Storm Tether — links 2 players (or player + storm pillar solo); run >10 blocks apart to snap!
    case 'setpiece_storm_tether': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.lightning_bolt.thunder', 1.4, 1.0)
      var p1 = targets.length >= 1 ? targets[0] : null
      var p2 = targets.length >= 2 ? targets[1] : null
      var anchorX = bx, anchorZ = bz
      if (p1 && p2) {
        vyxTellTargets(targets, 'light_purple', '[Jove] ', 'Storm Tether — RUN >10 BLOCKS APART from your teammate to snap the arc!')
      } else {
        vyxTellTargets(targets, 'light_purple', '[Jove] ', 'Storm Tether — RUN >10 BLOCKS AWAY from Jove to snap the lightning arc!')
      }
      for (var tTick = 0; tTick <= 24; tTick += 8) {
        vyxScheduleEffect(tTick, function () {
          if (!boss.isAlive() || !p1 || !p1.isAlive()) return
          var ox = (p2 && p2.isAlive()) ? p2.x : anchorX
          var oz = (p2 && p2.isAlive()) ? p2.z : anchorZ
          vyxLineParticles(level, 'minecraft:electric_spark', p1.x, p1.y + 1, p1.z, ox, by + 1, oz, 14)
        })
      }
      vyxScheduleEffect(36, function () {
        if (!boss.isAlive() || !p1 || !p1.isAlive() || String(p1.level.dimension) !== ctrl.dim) return
        if (p2 && String(p2.level.dimension) !== ctrl.dim) p2 = null
        var ox = (p2 && p2.isAlive()) ? p2.x : anchorX
        var oz = (p2 && p2.isAlive()) ? p2.z : anchorZ
        if (vyxDist2DSq(p1.x, p1.z, ox, oz) < 100.0) {
          vyxPlaySound(level, p1.x, p1.y, p1.z, 'minecraft:entity.lightning_bolt.impact', 1.3, 0.9)
          vyxDealBossDamage(boss, p1, dmg * 1.1, true)
          if (p2 && p2.isAlive()) vyxDealBossDamage(boss, p2, dmg * 1.1, true)
        } else {
          vyxPlaySound(level, p1.x, p1.y, p1.z, 'minecraft:block.amethyst_block.chime', 1.1, 1.5)
        }
      })
      return true
    }

    // 15. Convergence: Convergence Echoes — short sequence of 4 earlier bosses' set-pieces!
    case 'setpiece_convergence_echoes': {
      vyxPlaySound(level, bx, by, bz, 'minecraft:entity.ender_dragon.growl', 1.5, 0.8)
      vyxTellTargets(targets, 'light_purple', '[VYX, the Convergence] ', 'Echoes of the Ascendants — four trials in sequence!')
      ctrl.cooldown = 210 // no other ability may overlap the four trials
      vyxExecuteAbility(ctrl, 'setpiece_rising_tide', testTarget)
      vyxScheduleEffect(42, function () {
        if (boss.isAlive()) vyxExecuteAbility(ctrl, 'setpiece_reality_split', testTarget)
      })
      vyxScheduleEffect(110, function () {
        if (boss.isAlive()) vyxExecuteAbility(ctrl, 'choir_hush', testTarget)
      })
      vyxScheduleEffect(154, function () {
        if (boss.isAlive()) vyxExecuteAbility(ctrl, 'setpiece_storm_tether', testTarget)
      })
      return true
    }

    default:
      vyxAscLogOnce('unknown_ability_' + abilityName, 'No handler for ability')
      return false
  }
}

// =========================================================================
// SUMMONING HANDLER (Right-click block with vyx:sigil_<id>)
// Sigil is consumed AT BOSS SPAWN (never lost if server restarts mid-ritual!)
// =========================================================================
// event.cancel() stops the KubeJS handler at once, so it has to come after the ritual logic
BlockEvents.rightClicked(event => {
  if (event.hand != 'MAIN_HAND') return
  var item = event.item
  if (!item || item.isEmpty()) return
  var itemId = String(item.id)
  if (itemId.indexOf('vyx:sigil_') !== 0) return

  var ascId = itemId.substring('vyx:sigil_'.length)
  var cfg = global.VYX_ASCENDANTS[ascId]
  if (!cfg) return
  vyxTryStartRitual(event, item, itemId, cfg)
  event.cancel()
})

function vyxTryStartRitual(event, item, itemId, cfg) {
  var player = event.player
  var level = event.level
  if (!level || level.isClientSide()) return

  var dimId = String(level.dimension)
  var pos = event.block.pos

  if (cfg.dims.indexOf(dimId) < 0) {
    player.tell(Text.red('[Ascendant] ').append(Text.white(cfg.name + ' can only be summoned in: ' + cfg.dims.join(' or ') + '.')))
    return
  }

  if (cfg.overworldNightOnly && dimId === 'minecraft:overworld') {
    var timeOfDay = Number(level.dayTime()) % 24000
    if (timeOfDay < 13000 || timeOfDay > 23000) {
      player.tell(Text.red('[Ascendant] ').append(Text.white(cfg.name + ' can only be summoned in the Overworld at night (or anytime in the Demon Realm dungeon).')))
      return
    }
  }

  if (cfg.requireWater) {
    if (!vyxIsNearWater(level, pos)) {
      player.tell(Text.red('[Ascendant] ').append(Text.white(cfg.name + ' must be summoned in or beside water.')))
      return
    }
    var biomeId = vyxGetBiomeId(level, pos)
    var biomeOk = false
    for (var b = 0; b < cfg.requireBiomes.length; b++) {
      if (biomeId.indexOf(cfg.requireBiomes[b]) >= 0) { biomeOk = true; break }
    }
    if (!biomeOk) {
      player.tell(Text.red('[Ascendant] ').append(Text.white(cfg.name + ' must be summoned in an ocean, beach, or river biome (current: ' + biomeId + ').')))
      return
    }
  }

  var sx = pos.x + 0.5, sy = pos.y + 1.0, sz = pos.z + 0.5
  for (var k in VYX_ACTIVE_BOSSES) {
    var other = VYX_ACTIVE_BOSSES[k]
    if (other.dim === dimId && other.entity && other.entity.isAlive()) {
      if (vyxDistSq(other.entity.x, other.entity.y, other.entity.z, sx, sy, sz) <= 96 * 96) {
        player.tell(Text.red('[Ascendant] ').append(Text.white('Another Ascendant is already active within 96 blocks.')))
        return
      }
    }
  }
  for (var r = 0; r < VYX_ACTIVE_RITUALS.length; r++) {
    var rit = VYX_ACTIVE_RITUALS[r]
    if (rit.dim === dimId && vyxDistSq(rit.x, rit.y, rit.z, sx, sy, sz) <= 96 * 96) {
      player.tell(Text.red('[Ascendant] ').append(Text.white('An Ascendant ritual is already underway nearby.')))
      return
    }
  }

  if (!vyxHasOpenSpace(level, pos, Boolean(cfg.requireWater))) {
    player.tell(Text.red('[Ascendant] ').append(Text.white('Not enough open space above the altar (need a 3x3x3 clear area).')))
    return
  }

  if (vyxIsClaimedByOther(level, pos, player)) {
    player.tell(Text.red('[Ascendant] ').append(Text.white("Cannot summon an Ascendant inside another team's claimed chunk.")))
    return
  }

  // Do NOT shrink item yet — consume at boss spawn so a server restart mid-ritual never loses the sigil!
  vyxPlaySound(level, sx, sy, sz, 'minecraft:block.beacon.activate', 1.3, 0.8)
  player.tell(Text.gold('[Ascendant] ').append(Text.white('The ritual begins... keep your sigil until ' + cfg.name + ' manifests (5s)!')))
  try {
    level.server.runCommandSilent(
      'title @a[x=' + sx.toFixed(1) + ',y=' + sy.toFixed(1) + ',z=' + sz.toFixed(1) + ',distance=..48] actionbar {"text":"Summoning ' + cfg.name + '...","color":"gold"}'
    )
  } catch (te) {
    vyxAscLogOnce('ritual_actionbar', te)
  }

  VYX_ACTIVE_RITUALS.push({
    cfg: cfg,
    level: level,
    dim: dimId,
    x: sx,
    y: sy,
    z: sz,
    summonerUuid: String(player.uuid),
    sigilId: itemId,
    ticksLeft: 100,
  })
  vyxNotifyAscWaypoints(level.server)
}

ServerEvents.unloaded(event => {
  VYX_ACTIVE_RITUALS = []
  VYX_DELAYED_EFFECTS = []
})

// =========================================================================
// LIFECYCLE, PERSISTENCE & COMBAT HOOKS
// =========================================================================
EntityEvents.spawned(event => {
  var entity = event.entity
  if (!entity || !entity.isLiving()) return
  var pd = entity.persistentData
  if (!pd) return
  var isBoss = pd.getBoolean('vyx_ascendant')
  if (!isBoss && !pd.getBoolean('vyx_asc_add')) return
  if (vyxIsDeparted(entity.server, isBoss ? String(entity.uuid) : String(pd.getString('vyx_asc_owner')))) {
    event.cancel()
    return // cancel() does not stop this handler; a departed boss must never register a controller
  }
  if (!isBoss) {
    vyxTrackShieldAdd(entity, pd)
    return
  }
  var ascId = String(pd.getString('vyx_asc_id') || '')
  var cfg = global.VYX_ASCENDANTS[ascId]
  if (!cfg) return
  vyxRegisterController(entity, cfg)
})

EntityEvents.beforeHurt(event => {
  var target = event.entity
  if (!target || !target.isLiving()) return
  var pd = target.persistentData
  if (!pd) return

  // Mirrored decoy: vanishes cleanly on first hit
  if (pd.getBoolean('vyx_asc_decoy')) {
    vyxParticles(target.level, 'minecraft:witch', target.x, target.y + 1, target.z, 0.6, 0.8, 0.6, 18, 0.1)
    vyxPlaySound(target.level, target.x, target.y, target.z, 'minecraft:entity.illusioner.mirror_move', 1.0, 1.4)
    target.discard()
    event.cancel()
    return
  }

  if (!pd.getBoolean('vyx_ascendant')) return

  // Track attacking player as participant & recent damager (for aggro weighting)
  var src = event.source
  if (src && src.player) {
    vyxRecordParticipant(target, src.player)
    var ctrl = VYX_ACTIVE_BOSSES[String(target.uuid)]
    if (ctrl) ctrl.recentDamagers[String(src.player.uuid)] = VYX_TICK_COUNTER
  }
})

// Shield adds halve incoming damage until destroyed (runs inside the shared damage pipeline).
global.vyxCombatHooks.ascendantShield = function (target, dmg) {
  if (!target.persistentData.getBoolean('vyx_ascendant')) return dmg
  if (!vyxHasShieldAdds(String(target.uuid))) return dmg
  vyxParticles(target.level, 'minecraft:enchant', target.x, target.y + 1.5, target.z, 0.5, 0.5, 0.5, 8, 0.1)
  return dmg * 0.5
}

EntityEvents.death(event => {
  var entity = event.entity
  if (!entity || !entity.isLiving()) return
  var pd = entity.persistentData
  if (!pd || !pd.getBoolean('vyx_ascendant')) return

  var uuidStr = String(entity.uuid)
  var ascId = String(pd.getString('vyx_asc_id') || '')
  var cfg = global.VYX_ASCENDANTS[ascId]
  var ctrl = VYX_ACTIVE_BOSSES[uuidStr]
  delete VYX_ACTIVE_BOSSES[uuidStr]
  delete VYX_SHIELD_ADDS[uuidStr]

  if (!cfg) return
  var level = entity.level
  vyxCleanupAdds(uuidStr, level)

  var participants = ctrl ? ctrl.participants : vyxLoadParticipantsFromPdata(entity)
  var nearby = vyxGetNearbyPlayers(level, entity.x, entity.y, entity.z, 64, false)
  for (var i = 0; i < nearby.length; i++) {
    var p = nearby[i]
    participants[String(p.uuid)] = String(p.username || p.name.string || p.uuid)
  }
  if (event.source && event.source.player) {
    var kp = event.source.player
    if (!kp.isCreative() && !kp.isSpectator()) {
      participants[String(kp.uuid)] = String(kp.username || kp.name.string || kp.uuid)
    }
  }

  var server = level.server
  var namesList = []
  for (var pUuid in participants) {
    if (!Object.prototype.hasOwnProperty.call(participants, pUuid)) continue
    var onlinePlayer = vyxFindPlayerByUuid(server, pUuid)
    if (onlinePlayer && (onlinePlayer.isCreative() || onlinePlayer.isSpectator())) continue
    namesList.push(participants[pUuid])
    if (onlinePlayer && onlinePlayer.isAlive()) {
      vyxDeliverRewardToPlayer(onlinePlayer, cfg)
      try {
        if (global.VYX_SKILLS_HOOKS) {
          var ascXp = 150 + Number(cfg.tier || 2) * 80
          if (typeof global.VYX_SKILLS_HOOKS.grant === 'function') {
            global.VYX_SKILLS_HOOKS.grant(onlinePlayer, 'warrior', ascXp, 'ascendant_kill')
          } else if (typeof global.VYX_SKILLS_HOOKS.onAscendantKill === 'function') {
            global.VYX_SKILLS_HOOKS.onAscendantKill(onlinePlayer, cfg, entity)
          } else if (typeof global.VYX_SKILLS_HOOKS.onBossKill === 'function') {
            global.VYX_SKILLS_HOOKS.onBossKill(onlinePlayer, entity, Number(cfg.tier || 3))
          }
        }
      } catch (ske) {
        vyxAscLogOnce('skills_hook_asc_kill', ske)
      }
    } else {
      vyxQueuePendingReward(server, pUuid, cfg.id)
    }
  }

  vyxNotifyAscWaypoints(server)

  var who = namesList.length > 0 ? namesList.join(', ') : 'the realm'
  server.tell(
    Text.gold('[Ascendant Slain] ')
      .append(Text.lightPurple(cfg.name))
      .append(Text.white(' was defeated by '))
      .append(Text.yellow(who))
      .append(Text.white('!'))
  )
  vyxPlaySound(level, entity.x, entity.y, entity.z, 'minecraft:ui.toast.challenge_complete', 1.4, 1.0)
})

PlayerEvents.loggedIn(event => {
  vyxFlushPendingRewards(event.player)
})

PlayerEvents.respawned(event => {
  vyxFlushPendingRewards(event.player)
})

// =========================================================================
// MAIN SERVER TICK LOOP (Zero cost when no Ascendant or ritual is active)
// =========================================================================
ServerEvents.tick(event => {
  VYX_TICK_COUNTER++

  if (!VYX_SCANNED_RELOAD) {
    VYX_SCANNED_RELOAD = true
    try {
      event.server.allLevels.forEach(function (lvl) {
        lvl.allEntities.forEach(function (e) {
          if (!e || !e.isLiving() || !e.isAlive()) return
          var pd = e.persistentData
          if (pd && pd.getBoolean('vyx_ascendant')) {
            var id = String(pd.getString('vyx_asc_id') || '')
            if (global.VYX_ASCENDANTS[id]) {
              vyxRegisterController(e, global.VYX_ASCENDANTS[id])
            }
          } else if (pd) {
            vyxTrackShieldAdd(e, pd)
          }
        })
      })
    } catch (se) {
      vyxAscLogOnce('reload_scan', se)
    }
  }

  if (
    VYX_ACTIVE_RITUALS.length === 0 &&
    VYX_DELAYED_EFFECTS.length === 0 &&
    vyxActiveBossCount() === 0
  ) {
    return
  }

  // 1. Tick pending rituals (consume sigil right as boss spawns)
  for (var r = VYX_ACTIVE_RITUALS.length - 1; r >= 0; r--) {
    var rit = VYX_ACTIVE_RITUALS[r]
    rit.ticksLeft--
    if (rit.ticksLeft % 10 === 0 && rit.ticksLeft > 0) {
      var prog = (100 - rit.ticksLeft) / 100.0
      vyxRingParticles(rit.level, 'minecraft:end_rod', rit.x, rit.y + prog * 2.5, rit.z, 3.0 * (1.0 - prog * 0.5), 18)
      vyxPlaySound(rit.level, rit.x, rit.y, rit.z, 'minecraft:block.note_block.chime', 0.9, 0.7 + prog * 0.8)
    }
    if (rit.ticksLeft <= 0) {
      VYX_ACTIVE_RITUALS.splice(r, 1)
      var summoner = vyxFindPlayerByUuid(rit.level.server, rit.summonerUuid)
      if (!summoner || !vyxConsumeOneItem(summoner, rit.sigilId)) {
        if (summoner) summoner.tell(Text.red('[Ascendant] ').append(Text.white('Ritual fizzled: sigil no longer in inventory.')))
        vyxNotifyAscWaypoints(rit.level.server)
        continue
      }
      vyxConfigureAndSpawnAscendant(rit.level, rit.cfg, rit.x, rit.y, rit.z, summoner)
    }
  }

  // 2. Tick delayed ability effects
  for (var d = VYX_DELAYED_EFFECTS.length - 1; d >= 0; d--) {
    if (VYX_TICK_COUNTER >= VYX_DELAYED_EFFECTS[d].runAt) {
      var fn = VYX_DELAYED_EFFECTS[d].fn
      VYX_DELAYED_EFFECTS.splice(d, 1)
      try {
        fn()
      } catch (de) {
        vyxAscLogOnce('delayed_effect', de)
      }
    }
  }

  // 3. Tick active Ascendant bosses
  for (var uuidStr in VYX_ACTIVE_BOSSES) {
    if (!Object.prototype.hasOwnProperty.call(VYX_ACTIVE_BOSSES, uuidStr)) continue
    var ctrl = VYX_ACTIVE_BOSSES[uuidStr]
    var boss = ctrl.entity
    if (!boss || !boss.isAlive()) {
      // Chunk unloaded: keep the 45s departure timer running. Coming back in time resumes the fight.
      if (vyxIsUnloaded(boss)) {
        if (++ctrl.noPlayerTicks >= 900) vyxDepartBoss(ctrl)
        continue
      }
      vyxCleanupAdds(uuidStr, ctrl.level)
      delete VYX_ACTIVE_BOSSES[uuidStr]
      delete VYX_SHIELD_ADDS[uuidStr]
      continue
    }

    var cfg = ctrl.cfg
    var level = ctrl.level

    // Tempest Wyrm flight ceiling (3-7 blocks above local ground) + 4.5s dive window
    if (cfg.isFlyingWyrm && VYX_TICK_COUNTER % 5 === 0) {
      var groundY = vyxFindLocalGroundY(level, boss.x, boss.y, boss.z, ctrl.altarY)
      if (ctrl.diveTicks > 0) {
        ctrl.diveTicks -= 5
        var targetY = groundY + 1.2
        if (boss.y > targetY + 0.5) {
          var mv = boss.deltaMovement
          vyxSetVel(boss, mv ? mv.x() * 0.6 : 0, -0.45, mv ? mv.z() * 0.6 : 0)
        }
        vyxRingParticles(level, 'minecraft:cloud', boss.x, groundY + 0.3, boss.z, 2.5, 10)
      } else {
        var maxY = groundY + 6.5
        if (boss.y > maxY) {
          var mv2 = boss.deltaMovement
          var pullDown = boss.y > groundY + 10.0 ? -0.6 : -0.3
          vyxSetVel(boss, mv2 ? mv2.x() : 0, pullDown, mv2 ? mv2.z() : 0)
        }
      }
    }

    // Active targeting, chasing & guaranteed melee hit
    if (ctrl.meleeCooldown > 0) ctrl.meleeCooldown--
    if (VYX_TICK_COUNTER % 20 === 0) {
      var curTgt = vyxTargetOf(boss)
      if (!vyxIsValidCombatPlayer(curTgt)) {
        var best = vyxPickBestTarget(ctrl, 48)
        vyxAssignTarget(boss, best)
      }
    }
    if (VYX_TICK_COUNTER % 10 === 0) {
      var chaseTgt = vyxIsValidCombatPlayer(vyxTargetOf(boss)) ? vyxTargetOf(boss) : vyxPickBestTarget(ctrl, 48)
      if (chaseTgt) {
        if (!vyxTargetOf(boss)) vyxAssignTarget(boss, chaseTgt)
        var dSq = vyxDistSq(boss.x, boss.y, boss.z, chaseTgt.x, chaseTgt.y, chaseTgt.z)
        var reach = Math.max(3.2, (cfg.scale || 1.8) * 1.65)
        if (dSq > reach * reach) {
          try {
            var nav = boss.getNavigation ? boss.getNavigation() : null
            if (nav) nav.moveTo(chaseTgt, 1.25)
          } catch (ne) {}
          // Flying mobs (zephyr) steer gently toward target horizontally
          if (cfg.isFlyingWyrm) {
            var dx = chaseTgt.x - boss.x, dz = chaseTgt.z - boss.z
            var len = Math.sqrt(dx * dx + dz * dz) || 1
            var mv3 = boss.deltaMovement
            vyxSetVel(boss, (dx / len) * 0.35, mv3 ? mv3.y() : 0, (dz / len) * 0.35)
          }
        } else if (ctrl.meleeCooldown <= 0) {
          vyxDealBossDamage(boss, chaseTgt, cfg.damage, false)
          ctrl.meleeCooldown = 25
        }
      }
    }

    // Anti-cheese & spore pool tick every 10 ticks
    if (VYX_TICK_COUNTER % 10 === 0) {
      try {
        if (boss.isPassenger()) boss.stopRiding()
        if (boss.isLeashed && boss.isLeashed()) boss.dropLeash(true, false)
        if (boss.isOnFire() && !boss.isInLava()) boss.setRemainingFireTicks(0)
        if (
          boss.y < ctrl.altarY - 20 ||
          vyxDistSq(boss.x, boss.y, boss.z, ctrl.altarX, ctrl.altarY, ctrl.altarZ) > 56 * 56
        ) {
          boss.setPosition(ctrl.altarX, ctrl.altarY + 0.5, ctrl.altarZ)
          vyxSetVel(boss, 0, 0, 0)
          vyxRingParticles(level, 'minecraft:portal', ctrl.altarX, ctrl.altarY + 1, ctrl.altarZ, 2.5, 20)
        }
      } catch (ae) {
        vyxAscLogOnce('anti_cheese', ae)
      }

      for (var pIdx = ctrl.pools.length - 1; pIdx >= 0; pIdx--) {
        var pool = ctrl.pools[pIdx]
        if (VYX_TICK_COUNTER >= pool.expireAt) {
          ctrl.pools.splice(pIdx, 1)
          continue
        }
        var part = pool.kind === 'pollen' ? 'minecraft:spore_blossom_air' : 'minecraft:item_slime'
        vyxRingParticles(level, part, pool.x, pool.y + 0.2, pool.z, 3.5, 16)
        if (vyxDist2DSq(boss.x, boss.z, pool.x, pool.z) <= 12.25) {
          boss.heal(Math.max(4, boss.getMaxHealth() * 0.01))
        }
        var poolPlayers = vyxGetNearbyPlayers(level, pool.x, pool.y, pool.z, 3.5, false)
        for (var pp = 0; pp < poolPlayers.length; pp++) {
          if (poolPlayers[pp].isOnFire()) {
            vyxParticles(level, 'minecraft:flame', pool.x, pool.y + 0.5, pool.z, 1.5, 0.5, 1.5, 18, 0.05)
            ctrl.pools.splice(pIdx, 1)
            break
          }
          if (pool.kind === 'rot') {
            poolPlayers[pp].potionEffects.add('minecraft:poison', 40, 0, false, true)
          }
        }
      }
    }

    // Track nearby participants & departure timer (every 20 ticks = 1s)
    if (VYX_TICK_COUNTER % 20 === 0) {
      var near = vyxGetNearbyPlayers(level, boss.x, boss.y, boss.z, 64, false)
      if (near.length > 0) {
        ctrl.noPlayerTicks = 0
        for (var n = 0; n < near.length; n++) {
          vyxRecordParticipant(boss, near[n])
        }
        vyxRaiseAscParty(boss, near.length)
      } else {
        ctrl.noPlayerTicks += 20
        if (ctrl.noPlayerTicks >= 900) {
          vyxDepartBoss(ctrl)
          continue
        }
      }
    }

    // Phase transitions (100-66 = 1, 66-33 = 2, 33-0 = 3, Convergence <=10% = 4)
    var hpRatio = Number(boss.getHealth()) / Math.max(1, Number(boss.getMaxHealth()))
    var nextPhase = 1
    for (var ph = 0; ph < cfg.phases.length; ph++) {
      if (hpRatio <= cfg.phases[ph].threshold) {
        nextPhase = ph + 1
      }
    }
    if (nextPhase > ctrl.phase) {
      ctrl.phase = nextPhase
      boss.persistentData.putDouble('vyx_bar_phase', Number(nextPhase))
      vyxNotifyAscWaypoints(level.server)
      vyxPlaySound(level, boss.x, boss.y, boss.z, 'minecraft:entity.wither.break_block', 1.3, 0.8 + nextPhase * 0.15)
      vyxRingParticles(level, 'minecraft:end_rod', boss.x, boss.y + 1.0, boss.z, 5.0, 32)
      var nearP = vyxGetNearbyPlayers(level, boss.x, boss.y, boss.z, 48, true)
      for (var np = 0; np < nearP.length; np++) {
        nearP[np].tell(
          Text.gold('[' + cfg.name + '] ').append(
            Text.lightPurple(nextPhase === 4 ? 'DESPERATION PHASE — Reality fractures!' : ('Enters Phase ' + nextPhase + '!'))
          )
        )
      }
      // Immediately trigger the boss's Phase-3 signature set-piece on entering Phase 3!
      if (nextPhase === 3 && cfg.setPiece) {
        ctrl.cooldown = 85 // set first: a long set-piece may raise it
        vyxExecuteAbility(ctrl, cfg.setPiece, null)
      }
    }

    // Ability cooldown & casting
    ctrl.cooldown--
    if (ctrl.cooldown <= 0) {
      var phaseDef = cfg.phases[Math.min(ctrl.phase - 1, cfg.phases.length - 1)]
      var nearbyTargets = vyxGetNearbyPlayers(level, boss.x, boss.y, boss.z, 48, false)
      if (nearbyTargets.length > 0 && phaseDef && phaseDef.abilities.length > 0) {
        var abName = phaseDef.abilities[ctrl.abilityIndex % phaseDef.abilities.length]
        ctrl.abilityIndex++
        ctrl.cooldown = phaseDef.cooldown || 75
        vyxExecuteAbility(ctrl, abName, null)
      } else {
        ctrl.cooldown = 30
      }
    }
  }
})

// Expose clean hooks on startup-allocated global.VYX_ASC_HOOKS for testing/inspection
if (global.VYX_ASC_HOOKS) {
  global.VYX_ASC_HOOKS.spawnAscendant = vyxConfigureAndSpawnAscendant
  global.VYX_ASC_HOOKS.executeAbility = vyxExecuteAbility
  global.VYX_ASC_HOOKS.departBoss = vyxDepartBoss
  global.VYX_ASC_HOOKS.getController = function (uuidStr) { return VYX_ACTIVE_BOSSES[String(uuidStr)] || null }
  global.VYX_ASC_HOOKS.getActiveCount = vyxActiveBossCount
  global.VYX_ASC_HOOKS.getActiveRituals = function () { return VYX_ACTIVE_RITUALS }
  global.VYX_ASC_HOOKS.getActiveBosses = function () { return VYX_ACTIVE_BOSSES }
  global.VYX_ASC_HOOKS.flushPending = vyxFlushPendingRewards
}
