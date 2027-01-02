// Vyx-Craft CC: Tweaked & Create Display Link Telemetry Broadcaster
// (NeoForge 1.21.1 · KubeJS 7.2 · CC: Tweaked 1.123.0)
//
// Broadcasts live Vyx runtime telemetry over CC: Tweaked's interdimensional WirelessNetwork
// (Ender Modems listening on channels 65001-65003) and refreshes registered [VYX:*]
// Create Display Link relay signs every 5 seconds.
//
// Channels:
//   65001 -> Dimensional Surge & Blood Moon status
//   65002 -> Active Waystone Contracts & MineColonies status/alerts
//   65003 -> Active Ascendant / Boss threats & Colony Raid alerts
//
// IMPORTANT: Never reassign `global.X = ...` in a server script!

var VyxTelVec3 = Java.loadClass('net.minecraft.world.phys.Vec3')
var VyxTelBlockPos = Java.loadClass('net.minecraft.core.BlockPos')
var VyxTelCCContext = null
var VyxTelCCPacket = null
var VyxTelCCSenderIface = null
var VyxTelColonyMgr = null
var vyxTelErrLogged = {}
var vyxTelCachedSender = null
var vyxTelCachedWorld = null

function vyxTelLogOnce(key, err) {
  if (vyxTelErrLogged[key]) return
  vyxTelErrLogged[key] = true
  console.error('[Vyx Telemetry:' + key + '] ' + err)
}

try {
  VyxTelCCContext = Java.loadClass('dan200.computercraft.shared.computer.core.ServerContext')
  VyxTelCCPacket = Java.loadClass('dan200.computercraft.api.network.Packet')
  VyxTelCCSenderIface = Java.loadClass('dan200.computercraft.api.network.PacketSender')
} catch (e) {
  vyxTelLogOnce('load_cc', e)
}

try {
  VyxTelColonyMgr = Java.loadClass('com.minecolonies.api.colony.IColonyManager')
} catch (e) {
  vyxTelLogOnce('load_minecolonies', e)
}

var VYX_TEL_CHANNELS = {
  SURGE: 65001,
  OPS: 65002,
  THREATS: 65003,
}

var VYX_TEL_SP_SIGNS = 'vyx_tel_relay_signs'
var VYX_TEL_MAX_SIGNS = 32

function vyxTelGetSender(server) {
  var ow = server.overworld()
  if (!ow) return null
  if (vyxTelCachedSender && vyxTelCachedWorld === ow) {
    return vyxTelCachedSender
  }
  var origin = new VyxTelVec3(0, 64, 0)
  var impl = {
    getLevel: function () { return ow },
    getPosition: function () { return origin },
    getSenderID: function () { return 'vyx:command_uplink' },
  }
  var sender = null
  try {
    sender = new VyxTelCCSenderIface(impl)
  } catch (e1) {
    try {
      if (typeof JavaAdapter !== 'undefined') {
        sender = new JavaAdapter(VyxTelCCSenderIface, impl)
      }
    } catch (e2) {
      vyxTelLogOnce('sender_proxy', e1 + ' / ' + e2)
      return null
    }
  }
  vyxTelCachedSender = sender
  vyxTelCachedWorld = ow
  return sender
}

function vyxTelBroadcastCC(server, channel, payloadObj) {
  if (!VyxTelCCContext || !VyxTelCCPacket || !VyxTelCCSenderIface || !server) return
  try {
    var ctx = VyxTelCCContext.get(server)
    if (!ctx) return
    var net = ctx.wirelessNetwork()
    if (!net) return
    var sender = vyxTelGetSender(server)
    if (!sender) return
    var jsonStr = JSON.stringify(payloadObj)
    var pkt = new VyxTelCCPacket(channel, channel, jsonStr, sender)
    net.transmitInterdimensional(pkt)
  } catch (e) {
    vyxTelLogOnce('broadcast_' + channel, e)
  }
}

// =========================================================================
// TELEMETRY SNAPSHOT BUILDERS
// =========================================================================

function vyxTelBuildSurgeSnapshot(server) {
  var out = {
    type: 'surge',
    tick: Number(server.tickCount || 0),
    active: false,
    surgeId: '',
    name: 'Clear Skies',
    dim: '',
    tier: 0,
    ticksLeft: 0,
    waveNum: 0,
    nextSurgeTicks: 0,
    bloodMoonDue: false,
    warned5m: false,
    warnedFinal: false,
    onlinePlayers: 0,
  }
  try {
    if (server.players) {
      out.onlinePlayers = typeof server.players.size === 'function'
        ? Number(server.players.size())
        : Number(server.players.length || 0)
    }
    var sp = server.persistentData
    if (sp && sp.contains('vyx_surges')) {
      var tag = sp.getCompound('vyx_surges')
      out.active = Boolean(tag.getBoolean('active'))
      out.surgeId = String(tag.getString('surge_id') || '')
      out.dim = String(tag.getString('dim') || '')
      out.ticksLeft = Number(tag.getInt('ticks_left') || 0)
      out.waveNum = Number(tag.getInt('wave_num') || 0)
      out.nextSurgeTicks = Number(tag.getInt('next_surge_ticks') || 0)
      out.bloodMoonDue = Boolean(tag.getBoolean('blood_moon_due'))
      out.warned5m = Boolean(tag.getBoolean('warned_5m'))
      out.warnedFinal = Boolean(tag.getBoolean('warned_final'))
      if (out.active && out.surgeId) {
        var def = (global.VYX_SURGES && global.VYX_SURGES[out.surgeId]) ? global.VYX_SURGES[out.surgeId] : null
        out.name = def && def.name ? String(def.name) : out.surgeId
        out.tier = def && def.tier ? Number(def.tier) : 1
      }
    }
  } catch (e) {
    vyxTelLogOnce('snap_surge', e)
  }
  return out
}

function vyxTelBuildContractsList(server) {
  var list = []
  try {
    var sp = server.persistentData
    if (!sp || !sp.contains('vyx_contracts_active')) return list
    var raw = String(sp.getString('vyx_contracts_active') || '')
    if (!raw) return list
    var obj = JSON.parse(raw)
    if (!obj) return list
    var now = 0
    try {
      var ow = server.overworld()
      now = ow ? Number(ow.getGameTime()) : Number(server.tickCount || 0)
    } catch (eNow) {
      now = Number(server.tickCount || 0)
    }
    var keys = Object.keys(obj)
    for (var i = 0; i < keys.length; i++) {
      var rec = obj[keys[i]]
      if (!rec) continue
      var left = Math.max(0, Number(rec.expiresAt || 0) - now)
      if (left <= 0) continue
      list.push({
        team: String(rec.teamName || rec.teamKey || keys[i]),
        dim: String(rec.dim || ''),
        objective: String(rec.objective || rec.type || 'contract'),
        tier: Number(rec.tier || 1),
        progress: Number(rec.progress || 0),
        goal: Number(rec.goal || 1),
        ticksLeft: left,
      })
    }
  } catch (e) {
    vyxTelLogOnce('snap_contracts', e)
  }
  return list
}

function vyxTelBuildColoniesList() {
  var colonies = []
  var alerts = []
  if (!VyxTelColonyMgr) return { colonies: colonies, alerts: alerts }
  try {
    var mgr = VyxTelColonyMgr.getInstance()
    if (!mgr) return { colonies: colonies, alerts: alerts }
    var all = mgr.getAllColonies()
    if (!all) return { colonies: colonies, alerts: alerts }
    var n = Number(all.size())
    for (var i = 0; i < n; i++) {
      var col = all.get(i)
      if (!col) continue
      var name = String(col.getName() || 'Colony')
      var dimKey = col.getDimension()
      var dim = dimKey ? String(dimKey.location()) : 'minecraft:overworld'
      var underAttack = Boolean(col.isColonyUnderAttack())
      var rm = col.getRaiderManager()
      var raided = rm ? Boolean(rm.isRaided()) : false
      var raidTonight = rm ? Boolean(rm.willRaidTonight()) : false
      var cm = col.getCitizenManager()
      var citNow = cm ? Number(cm.getCurrentCitizenCount()) : 0
      var citMax = cm ? Number(cm.getMaxCitizens()) : 0
      var pos = col.getCenter()
      var entry = {
        name: name,
        dim: dim,
        x: pos ? Number(pos.getX()) : 0,
        y: pos ? Number(pos.getY()) : 64,
        z: pos ? Number(pos.getZ()) : 0,
        citizens: citNow,
        maxCitizens: citMax,
        underAttack: underAttack,
        raided: raided,
        raidTonight: raidTonight,
      }
      colonies.push(entry)
      if (underAttack || raided || raidTonight) {
        alerts.push({
          colony: name,
          dim: dim,
          status: (underAttack || raided) ? 'UNDER_ATTACK' : 'RAID_TONIGHT',
          x: entry.x,
          z: entry.z,
        })
      }
    }
  } catch (e) {
    vyxTelLogOnce('snap_colonies', e)
  }
  return { colonies: colonies, alerts: alerts }
}

function vyxTelBuildThreatsSnapshot(server, colonyAlerts) {
  var bosses = []
  try {
    var levels = server.getAllLevels()
    if (levels) {
      var it = levels.iterator()
      while (it.hasNext()) {
        var lvl = it.next()
        if (!lvl) continue
        var dim = String(lvl.dimension)
        var ents = lvl.getAllEntities()
        if (!ents) continue
        var eit = ents.iterator()
        while (eit.hasNext()) {
          var ent = eit.next()
          if (!ent || !ent.isAlive || !ent.isAlive()) continue
          var pd = ent.persistentData
          if (!pd) continue
          var isAsc = Boolean(pd.getBoolean('vyx_ascendant'))
          var isMini = Boolean(pd.getBoolean('vyx_surge_miniboss'))
          if (!isAsc && !isMini) continue
          var maxHp = Math.max(1, Number(ent.maxHealth || 1))
          var curHp = Math.max(0, Number(ent.health || 0))
          var bName = String(pd.getString('vyx_bar_title') || pd.getString('vyx_asc_name') || ent.displayName.getString() || ent.type)
          bosses.push({
            name: bName,
            kind: isAsc ? 'ASCENDANT' : 'SURGE_MINIBOSS',
            tier: Number(pd.getInt('vyx_asc_tier') || pd.getInt('vyx_boss_tier') || 1),
            dim: dim,
            x: Math.round(Number(ent.x || 0)),
            y: Math.round(Number(ent.y || 0)),
            z: Math.round(Number(ent.z || 0)),
            hp: Math.round(curHp),
            maxHp: Math.round(maxHp),
            hpPct: Math.round((curHp / maxHp) * 100),
          })
          if (bosses.length >= 16) break
        }
        if (bosses.length >= 16) break
      }
    }
  } catch (e) {
    vyxTelLogOnce('snap_threats', e)
  }
  return {
    type: 'threats',
    tick: Number(server.tickCount || 0),
    bosses: bosses,
    raidAlerts: colonyAlerts || [],
  }
}

// =========================================================================
// CREATE DISPLAY LINK RELAY SIGNS ([VYX:SURGE], [VYX:CONTRACT], [VYX:COLONY], [VYX:ASCENDANT])
// =========================================================================
function vyxTelLoadSigns(server) {
  try {
    var sp = server.persistentData
    if (!sp || !sp.contains(VYX_TEL_SP_SIGNS)) return []
    var raw = String(sp.getString(VYX_TEL_SP_SIGNS) || '')
    if (!raw) return []
    var parsed = JSON.parse(raw)
    return Array.isArray(parsed) ? parsed : []
  } catch (e) {
    vyxTelLogOnce('load_signs', e)
    return []
  }
}

function vyxTelSaveSigns(server, arr) {
  try {
    if (!server || !server.persistentData) return
    server.persistentData.putString(VYX_TEL_SP_SIGNS, JSON.stringify(arr.slice(0, VYX_TEL_MAX_SIGNS)))
  } catch (e) {
    vyxTelLogOnce('save_signs', e)
  }
}

function vyxTelFormatSecs(ticks) {
  var s = Math.max(0, Math.floor(Number(ticks || 0) / 20))
  var m = Math.floor(s / 60)
  var rem = s % 60
  return m + 'm' + (rem < 10 ? '0' : '') + rem + 's'
}

function vyxTelGetSignMode(blockEntity) {
  try {
    var front = blockEntity.getFrontText()
    if (!front) return ''
    var l0 = String(front.getMessage(0, false).getString() || '').trim().toUpperCase()
    if (l0 === '[VYX:SURGE]' || l0 === '[VYX:CONTRACT]' || l0 === '[VYX:COLONY]' || l0 === '[VYX:ASCENDANT]') {
      return l0
    }
  } catch (e) {
    vyxTelLogOnce('read_sign', e)
  }
  return ''
}

function vyxTelWriteSignLines(blockEntity, l0, l1, l2, l3) {
  try {
    var front = blockEntity.getFrontText()
    if (!front) return
    front = front.setMessage(0, Text.of(String(l0 || '').substring(0, 24)))
    front = front.setMessage(1, Text.of(String(l1 || '').substring(0, 24)))
    front = front.setMessage(2, Text.of(String(l2 || '').substring(0, 24)))
    front = front.setMessage(3, Text.of(String(l3 || '').substring(0, 24)))
    blockEntity.setText(front, true)
    blockEntity.setChanged()
  } catch (e) {
    vyxTelLogOnce('write_sign', e)
  }
}

// Right-click a [VYX:*] Sign with a Create Wrench to bind it as a live Display Link relay sign
BlockEvents.rightClicked(event => {
  try {
    var player = event.player
    if (!player || player.fake) return
    if (String(event.item.id || '') !== 'create:wrench') return
    var be = event.block.entity
    if (!be || typeof be.getFrontText !== 'function') return
    var mode = vyxTelGetSignMode(be)
    if (!mode) return

    var server = event.server
    if (!server) return
    var dim = String(event.level.dimension)
    var x = Number(event.block.x)
    var y = Number(event.block.y)
    var z = Number(event.block.z)
    var signs = vyxTelLoadSigns(server)
    var updated = false
    for (var i = 0; i < signs.length; i++) {
      if (signs[i].dim === dim && signs[i].x === x && signs[i].y === y && signs[i].z === z) {
        signs[i].mode = mode
        updated = true
        break
      }
    }
    if (!updated) {
      if (signs.length >= VYX_TEL_MAX_SIGNS) signs.shift()
      signs.push({ dim: dim, x: x, y: y, z: z, mode: mode })
    }
    vyxTelSaveSigns(server, signs)
    player.setStatusMessage(Text.gold('Vyx Telemetry Relay bound: ' + mode))
    event.cancel()
  } catch (e) {
    vyxTelLogOnce('bind_sign', e)
  }
})

function vyxTelUpdateRelaySigns(server, surgeSnap, contracts, colonies, threatsSnap) {
  var signs = vyxTelLoadSigns(server)
  if (!signs.length) return
  var kept = []
  var dirty = false
  try {
    var levelsByDim = {}
    var it = server.getAllLevels().iterator()
    while (it.hasNext()) {
      var lvl = it.next()
      if (lvl) levelsByDim[String(lvl.dimension)] = lvl
    }
    for (var i = 0; i < signs.length; i++) {
      var s = signs[i]
      var lvl = levelsByDim[s.dim]
      if (!lvl) {
        kept.push(s)
        continue
      }
      if (!lvl.isLoaded(new VyxTelBlockPos(s.x, s.y, s.z))) {
        kept.push(s)
        continue
      }
      var blk = lvl.getBlock(s.x, s.y, s.z)
      var be = blk ? blk.entity : null
      if (!be || typeof be.getFrontText !== 'function') {
        dirty = true
        continue
      }
      var mode = vyxTelGetSignMode(be)
      if (!mode) {
        dirty = true
        continue
      }
      kept.push(s)
      if (mode === '[VYX:SURGE]') {
        if (surgeSnap.active) {
          vyxTelWriteSignLines(be, mode, surgeSnap.name, 'Wave ' + surgeSnap.waveNum, vyxTelFormatSecs(surgeSnap.ticksLeft) + ' left')
        } else if (surgeSnap.bloodMoonDue) {
          vyxTelWriteSignLines(be, mode, 'BLOOD MOON', 'Rising Tonight', 'Arm Defenses')
        } else {
          vyxTelWriteSignLines(be, mode, 'Clear Skies', 'Next Surge:', vyxTelFormatSecs(surgeSnap.nextSurgeTicks))
        }
      } else if (mode === '[VYX:CONTRACT]') {
        if (contracts.length > 0) {
          var c0 = contracts[0]
          vyxTelWriteSignLines(be, mode, c0.objective, c0.progress + '/' + c0.goal, vyxTelFormatSecs(c0.ticksLeft))
        } else {
          vyxTelWriteSignLines(be, mode, 'No Active', 'Contracts', 'Visit Waystone')
        }
      } else if (mode === '[VYX:COLONY]') {
        if (threatsSnap.raidAlerts.length > 0) {
          var a0 = threatsSnap.raidAlerts[0]
          vyxTelWriteSignLines(be, mode, a0.colony, a0.status, 'X:' + a0.x + ' Z:' + a0.z)
        } else {
          vyxTelWriteSignLines(be, mode, 'Colonies: ' + colonies.length, 'Status: Quiet', 'No Raids')
        }
      } else if (mode === '[VYX:ASCENDANT]') {
        if (threatsSnap.bosses.length > 0) {
          var b0 = threatsSnap.bosses[0]
          vyxTelWriteSignLines(be, mode, b0.name, 'HP: ' + b0.hpPct + '%', 'X:' + b0.x + ' Z:' + b0.z)
        } else {
          vyxTelWriteSignLines(be, mode, 'No Active', 'Ascendants', 'All Clear')
        }
      }
    }
    if (dirty) vyxTelSaveSigns(server, kept)
  } catch (e) {
    vyxTelLogOnce('update_signs', e)
  }
}

// =========================================================================
// MAIN 5-SECOND TELEMETRY TICK LOOP
// =========================================================================
ServerEvents.tick(event => {
  try {
    var server = event.server
    if (!server) return
    if ((Number(server.tickCount) % 100) !== 43) return

    var surgeSnap = vyxTelBuildSurgeSnapshot(server)
    var contracts = vyxTelBuildContractsList(server)
    var colData = vyxTelBuildColoniesList()
    var opsSnap = {
      type: 'ops',
      tick: surgeSnap.tick,
      contracts: contracts,
      colonies: colData.colonies,
      colonyAlerts: colData.alerts.length,
    }
    var threatsSnap = vyxTelBuildThreatsSnapshot(server, colData.alerts)

    vyxTelBroadcastCC(server, VYX_TEL_CHANNELS.SURGE, surgeSnap)
    vyxTelBroadcastCC(server, VYX_TEL_CHANNELS.OPS, opsSnap)
    vyxTelBroadcastCC(server, VYX_TEL_CHANNELS.THREATS, threatsSnap)

    vyxTelUpdateRelaySigns(server, surgeSnap, contracts, colData.colonies, threatsSnap)
  } catch (e) {
    vyxTelLogOnce('tick', e)
  }
})
