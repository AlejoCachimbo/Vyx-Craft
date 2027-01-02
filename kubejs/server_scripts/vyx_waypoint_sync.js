// Vyx-Craft Live Event Waypoint Sync & Atmosphere Bridge (NeoForge 1.21.1 · KubeJS 7)
// Populates startup-allocated global.VYX_WAYPOINT_SYNC and global.VYX_ATMOSPHERE_HOOKS
// (never reassigns top-level globals inside server_scripts).
// Supports 4 event origins (surges, contracts, ascendants, hunts) + colonies (MineColonies),
// isolated from vyx:waystones, with /vyxwaypoints opt-out controls and graceful fallback
// when vyx-client-bridge JAR is not installed.

(function () {
  var FakePlayerClass = null
  var FTBTeamsAPI = null
  var ColonyManagerClass = null
  var AtmosphereBridgeClass = null
  var CompoundTagClass = Java.loadClass('net.minecraft.nbt.CompoundTag')
  var ListTagClass = Java.loadClass('net.minecraft.nbt.ListTag')
  var ClickEventClass = Java.loadClass('net.minecraft.network.chat.ClickEvent')
  var ClickActionClass = Java.loadClass('net.minecraft.network.chat.ClickEvent$Action')

  try { FakePlayerClass = Java.loadClass('net.neoforged.neoforge.common.util.FakePlayer') } catch (e) {}
  try { FTBTeamsAPI = Java.loadClass('dev.ftb.mods.ftbteams.api.FTBTeamsAPI') } catch (e) {}
  try { ColonyManagerClass = Java.loadClass('com.minecolonies.api.colony.IColonyManager') } catch (e) {}
  try { AtmosphereBridgeClass = Java.loadClass('dev.vyxcraft.clientbridge.VyxAtmosphereBridge') } catch (e) {}

  var ORIGINS = ['surges', 'contracts', 'ascendants', 'hunts', 'colonies']
  var PD_PREFS_KEY = 'vyx_wp_prefs'

  // Atmosphere visual tint profiles for all Dimensional Surges (matches visual_audio.md Section 1.3)
  var SURGE_ATMOSPHERE = {
    blood_moon: { tintRgb: 0xB8141C, fogDensity: 0.55, bloodMoon: 1.0 },
    starfall: { tintRgb: 0x2A4BA8, fogDensity: 0.25, bloodMoon: 0.0 },
    solar_flare: { tintRgb: 0xE89B28, fogDensity: 0.40, bloodMoon: 0.0 },
    void_rift: { tintRgb: 0x6B21A8, fogDensity: 0.48, bloodMoon: 0.0 },
    twilight_eclipse: { tintRgb: 0x3B1D6E, fogDensity: 0.52, bloodMoon: 0.35 },
    infernal_tide: { tintRgb: 0xCC3B10, fogDensity: 0.42, bloodMoon: 0.0 },
    fae_hunt: { tintRgb: 0x1E6B4F, fogDensity: 0.32, bloodMoon: 0.0 },
    gale_front: { tintRgb: 0xA8C8E8, fogDensity: 0.28, bloodMoon: 0.0 },
    rotfall: { tintRgb: 0x4E7D22, fogDensity: 0.45, bloodMoon: 0.0 },
    echo_storm: { tintRgb: 0x0E5B6E, fogDensity: 0.50, bloodMoon: 0.0 },
    colony_festival: { tintRgb: 0xF5D061, fogDensity: 0.12, bloodMoon: 0.0 },
  }

  var SURGE_COLORS = {
    RED: 'RED', YELLOW: 'YELLOW', GREEN: 'GREEN', WHITE: 'WHITE',
    BLUE: 'BLUE', PURPLE: 'PURPLE', PINK: 'PINK',
  }

  var revCounters = {
    surges: Math.floor(Date.now() / 1000) & 0x3FFFFFFF,
    contracts: Math.floor(Date.now() / 1000) & 0x3FFFFFFF,
    ascendants: Math.floor(Date.now() / 1000) & 0x3FFFFFFF,
    hunts: Math.floor(Date.now() / 1000) & 0x3FFFFFFF,
    colonies: Math.floor(Date.now() / 1000) & 0x3FFFFFFF,
  }

  // Custom pins pushed externally via global.VYX_WAYPOINT_SYNC.broadcast(origin, pins, ...)
  var customPins = {
    surges: {},
    contracts: {},
    ascendants: {},
    hunts: {},
    colonies: {},
  }

  // Caches to avoid redundant network pushes
  var lastSurgeDigest = ''
  var lastAscDigest = ''
  var lastContractDigestByTeam = {}
  var lastColonyDigestByPlayer = {}
  var lastStatusDigestByPlayer = {}
  var lastAtmoKeyByPlayer = {}
  var lastTrackedContractAnchors = {} // teamKey -> { x, y, z, dim }
  var loggedErrs = {}
  var tickCounter = 0

  function logOnce(key, err) {
    if (loggedErrs[key]) return
    loggedErrs[key] = true
    console.warn('[Vyx WaypointSync] ' + key + ': ' + err)
  }

  function isRealPlayer(p) {
    if (!p || !p.isPlayer()) return false
    if (FakePlayerClass && p instanceof FakePlayerClass) return false
    if (typeof p.isFakePlayer === 'function' && p.isFakePlayer()) return false
    return true
  }

  function getOnlinePlayers(server) {
    var out = []
    if (!server) return out
    try {
      var list = server.players
      var len = typeof list.size === 'function' ? Number(list.size()) : list.length
      for (var i = 0; i < len; i++) {
        var p = typeof list.get === 'function' ? list.get(i) : list[i]
        if (isRealPlayer(p)) out.push(p)
      }
    } catch (e) {
      logOnce('online_players', e)
    }
    return out
  }

  function getPlayerPrefs(player) {
    var prefs = { surges: true, contracts: true, ascendants: true, hunts: true, colonies: true }
    try {
      var pd = player.persistentData
      if (pd && pd.contains(PD_PREFS_KEY)) {
        var tag = pd.getCompound(PD_PREFS_KEY)
        for (var i = 0; i < ORIGINS.length; i++) {
          var o = ORIGINS[i]
          if (tag.contains(o)) prefs[o] = Boolean(tag.getBoolean(o))
        }
      }
      // Turning off /vyxsurge off also suppresses surge waypoints.
      if (pd && pd.getBoolean('vyx_surge_optout')) {
        prefs.surges = false
      }
    } catch (e) {
      logOnce('get_prefs', e)
    }
    return prefs
  }

  function savePlayerPrefs(player, prefs) {
    try {
      var tag = new CompoundTagClass()
      for (var i = 0; i < ORIGINS.length; i++) {
        var o = ORIGINS[i]
        tag.putBoolean(o, prefs[o] !== false)
      }
      player.persistentData.put(PD_PREFS_KEY, tag)
    } catch (e) {
      logOnce('save_prefs', e)
    }
  }

  function sendPacket(player, tag) {
    if (!isRealPlayer(player)) return
    try {
      player.sendData('vyx:waypoints', tag)
    } catch (e) {
      logOnce('send_data', e)
    }
  }

  function buildPinsTag(origin, pins, rev) {
    var root = new CompoundTagClass()
    root.putString('op', 'sync')
    root.putString('origin', origin)
    root.putInt('rev', rev)
    var list = new ListTagClass()
    for (var i = 0; i < pins.length; i++) {
      var p = pins[i]
      if (!p || !p.id || !p.dim) continue
      var pt = new CompoundTagClass()
      pt.putString('id', String(p.id))
      pt.putString('dim', String(p.dim))
      pt.putInt('x', Math.floor(Number(p.x || 0)))
      pt.putInt('y', Math.floor(Number(p.y || 64)))
      pt.putInt('z', Math.floor(Number(p.z || 0)))
      pt.putString('name', String(p.name || 'Event'))
      pt.putString('initials', String(p.initials || 'E').substring(0, 2))
      pt.putString('color', String(p.color || 'YELLOW').toUpperCase())
      pt.putInt('ttl', Math.max(0, Math.floor(Number(p.ttl || 0))))
      list.add(pt)
    }
    root.put('pins', list)
    return root
  }

  function sendPrefsToPlayer(player) {
    if (!isRealPlayer(player)) return
    var prefs = getPlayerPrefs(player)
    var tag = new CompoundTagClass()
    tag.putString('op', 'prefs')
    for (var i = 0; i < ORIGINS.length; i++) {
      tag.putBoolean(ORIGINS[i], prefs[ORIGINS[i]] !== false)
    }
    sendPacket(player, tag)
  }

  function sendStatusToPlayer(player, force) {
    if (!isRealPlayer(player)) return
    try {
      var pd = player.persistentData
      var slot1 = pd ? String(pd.getString('vyx_main_buff') || '') : ''
      var slot2 = pd ? String(pd.getString('vyx_crest') || '') : ''
      var harmony = 0
      if (global.VYX_CREST_HOOKS && typeof global.VYX_CREST_HOOKS.getHarmonyLevel === 'function') {
        harmony = Number(global.VYX_CREST_HOOKS.getHarmonyLevel(player) || 0)
      }
      var digest = slot1 + '|' + slot2 + '|' + harmony
      var pid = String(player.uuid)
      if (!force && lastStatusDigestByPlayer[pid] === digest) return
      lastStatusDigestByPlayer[pid] = digest

      var tag = new CompoundTagClass()
      tag.putString('op', 'status')
      tag.putString('slot1', slot1)
      tag.putString('slot2', slot2)
      tag.putInt('harmony', harmony)
      sendPacket(player, tag)
    } catch (e) {
      logOnce('send_status', e)
    }
  }

  function getTeamKeyForPlayer(player) {
    if (typeof vyxContractGetTeamKey === 'function') {
      try { return String(vyxContractGetTeamKey(player)) } catch (e) {}
    }
    if (FTBTeamsAPI) {
      try {
        var api = FTBTeamsAPI.api()
        if (api && api.isManagerLoaded()) {
          var opt = api.getManager().getTeamForPlayer(player)
          if (opt && opt.isPresent()) return String(opt.get().getTeamId())
        }
      } catch (e) {}
    }
    return 'solo:' + String(player.uuid)
  }

  function getTeamMemberUuidSet(server, playerUuidStr) {
    var set = {}
    set[playerUuidStr] = true
    if (!FTBTeamsAPI) return set
    try {
      var api = FTBTeamsAPI.api()
      if (!api || !api.isManagerLoaded()) return set
      var mgr = api.getManager()
      var p = null
      var players = getOnlinePlayers(server)
      for (var i = 0; i < players.length; i++) {
        if (String(players[i].uuid) === playerUuidStr) { p = players[i]; break }
      }
      if (!p) return set
      var opt = mgr.getTeamForPlayer(p)
      if (opt && opt.isPresent()) {
        var team = opt.get()
        var members = team.getMembers()
        if (members) {
          var it = members.iterator()
          while (it.hasNext()) set[String(it.next())] = true
        }
      }
    } catch (e) {
      logOnce('ftb_members', e)
    }
    return set
  }

  function formatMmSs(ticks) {
    var sec = Math.max(0, Math.floor(Number(ticks || 0) / 20))
    var m = Math.floor(sec / 60)
    var s = sec % 60
    return (m < 10 ? '0' + m : '' + m) + ':' + (s < 10 ? '0' + s : '' + s)
  }

  function mergeCustomPins(origin, list) {
    var bag = customPins[origin]
    if (!bag) return list
    var now = Date.now()
    var keys = Object.keys(bag)
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i]
      var entry = bag[k]
      if (entry.expiresAt && now > entry.expiresAt) {
        delete bag[k]
        continue
      }
      list.push(entry.pin)
    }
    return list
  }

  // =========================================================================
  // ORIGIN 1: WORLD SURGES (vyx:surges)
  // =========================================================================
  function readActiveSurgeState(server) {
    try {
      var sp = server.persistentData
      if (!sp || !sp.contains('vyx_surges')) return null
      var tag = sp.getCompound('vyx_surges')
      if (!tag.getBoolean('active')) return null
      var surgeId = String(tag.getString('surgeId') || '')
      var dim = String(tag.getString('dim') || '')
      if (!surgeId || !dim) return null
      return {
        surgeId: surgeId,
        dim: dim,
        ticksLeft: Number(tag.getInt('ticksLeft') || 0),
        waveNum: Number(tag.getInt('waveNum') || 0),
        minibossUuid: String(tag.getString('minibossUuid') || ''),
      }
    } catch (e) {
      logOnce('read_surge', e)
      return null
    }
  }

  function collectSurgePins(server) {
    var pins = []
    var st = readActiveSurgeState(server)
    if (st) {
      var surge = (global.VYX_SURGES || {})[st.surgeId]
      var surgeName = surge ? surge.name : st.surgeId
      var col = surge && SURGE_COLORS[String(surge.color || '').toUpperCase()] ? String(surge.color).toUpperCase() : 'RED'
      var totalWaves = surge ? Number(surge.waves || 3) : 3
      var rt = global.VYX_SURGE_RUNTIME || {}

      // 1. Explicit wave anchors recorded by vyx_surges.js if present
      if (Array.isArray(rt.waveAnchors) && rt.waveAnchors.length > 0) {
        for (var i = 0; i < rt.waveAnchors.length; i++) {
          var wa = rt.waveAnchors[i]
          if (!wa) continue
          pins.push({
            id: 'surge_wave_' + i,
            dim: String(wa.dim || st.dim),
            x: wa.x, y: wa.y, z: wa.z,
            name: surgeName + ': Wave ' + Math.max(1, st.waveNum) + '/' + Math.max(1, totalWaves),
            initials: 'S',
            color: col,
            ttl: 90,
          })
        }
      }

      // 2. Live Surge Mini-Boss & fallback wave cluster from live surge mobs
      try {
        var levels = server.getAllLevels().iterator()
        var mobCount = 0
        var sumX = 0, sumY = 0, sumZ = 0
        var foundMiniBoss = false
        while (levels.hasNext()) {
          var lvl = levels.next()
          if (String(lvl.dimension) !== st.dim) continue
          var ents = lvl.getAllEntities().iterator()
          while (ents.hasNext()) {
            var e = ents.next()
            if (!e || !e.isAlive() || e.isRemoved()) continue
            var pd = e.persistentData
            if (!pd || !pd.getBoolean('vyx_surge_mob')) continue
            if (pd.getBoolean('vyx_surge_miniboss') || (st.minibossUuid && String(e.uuid) === st.minibossUuid)) {
              foundMiniBoss = true
              var mbName = e.hasCustomName() ? String(e.getCustomName().getString()) : (surgeName + ' Boss')
              pins.push({
                id: 'surge_boss_' + String(e.uuid).substring(0, 8),
                dim: st.dim,
                x: Math.floor(Number(e.x)),
                y: Math.floor(Number(e.y)),
                z: Math.floor(Number(e.z)),
                name: 'Surge Boss: ' + mbName,
                initials: '!',
                color: col,
                ttl: 90,
              })
            } else {
              mobCount++
              sumX += Number(e.x)
              sumY += Number(e.y)
              sumZ += Number(e.z)
            }
          }
        }
        if (pins.length === 0 && mobCount > 0 && !foundMiniBoss) {
          pins.push({
            id: 'surge_cluster',
            dim: st.dim,
            x: Math.floor(sumX / mobCount),
            y: Math.floor(sumY / mobCount),
            z: Math.floor(sumZ / mobCount),
            name: surgeName + ': Wave ' + Math.max(1, st.waveNum) + '/' + Math.max(1, totalWaves),
            initials: 'S',
            color: col,
            ttl: 90,
          })
        }
      } catch (se) {
        logOnce('scan_surge_mobs', se)
      }
    }
    return mergeCustomPins('surges', pins)
  }

  function digestPins(pins) {
    var parts = []
    for (var i = 0; i < pins.length; i++) {
      var p = pins[i]
      // Quantize coords to 4-block buckets so micro-jitter doesn't spam packets
      parts.push(p.id + '|' + p.dim + '|' + (Math.floor(p.x / 4)) + '|' + (Math.floor(p.z / 4)) + '|' + p.name)
    }
    return parts.join(';')
  }

  function broadcastSurges(server, force) {
    if (!server) return
    var pins = collectSurgePins(server)
    var dig = digestPins(pins)
    if (!force && dig === lastSurgeDigest) return
    lastSurgeDigest = dig

    var rev = ++revCounters.surges
    var tag = buildPinsTag('surges', pins, rev)
    var emptyTag = buildPinsTag('surges', [], rev)
    var players = getOnlinePlayers(server)
    for (var i = 0; i < players.length; i++) {
      var p = players[i]
      var optOut = p.persistentData && p.persistentData.getBoolean('vyx_surge_optout')
      sendPacket(p, optOut ? emptyTag : tag)
    }
  }

  // =========================================================================
  // ORIGIN 2: ASCENDANT SUMMONS (vyx:ascendants)
  // =========================================================================
  function collectAscendantEntries() {
    var entries = [] // { pin, dim, summonerUuid }
    try {
      var hooks = global.VYX_ASC_HOOKS
      if (hooks && typeof hooks.getActiveRituals === 'function') {
        var rituals = hooks.getActiveRituals() || []
        for (var r = 0; r < rituals.length; r++) {
          var rit = rituals[r]
          if (!rit || !rit.cfg) continue
          var sec = Math.max(1, Math.ceil(Number(rit.ticksLeft || 0) / 20))
          entries.push({
            dim: String(rit.dim),
            summonerUuid: String(rit.summonerUuid || ''),
            pin: {
              id: 'rit_' + rit.cfg.id + '_' + Math.floor(rit.x) + '_' + Math.floor(rit.z),
              dim: String(rit.dim),
              x: Math.floor(rit.x), y: Math.floor(rit.y), z: Math.floor(rit.z),
              name: 'Ritual: ' + rit.cfg.name + ' (' + sec + 's)',
              initials: '!',
              color: 'DARK_PURPLE',
              ttl: 30,
            },
          })
        }
      }
      if (hooks && typeof hooks.getActiveBosses === 'function') {
        var bosses = hooks.getActiveBosses() || {}
        var uuids = Object.keys(bosses)
        for (var b = 0; b < uuids.length; b++) {
          var ctrl = bosses[uuids[b]]
          if (!ctrl || !ctrl.cfg) continue
          var ent = ctrl.entity
          var alive = ent && ent.isAlive()
          var bx = alive ? Math.floor(Number(ent.x)) : Math.floor(Number(ctrl.altarX || 0))
          var by = alive ? Math.floor(Number(ent.y)) : Math.floor(Number(ctrl.altarY || 64))
          var bz = alive ? Math.floor(Number(ent.z)) : Math.floor(Number(ctrl.altarZ || 0))
          var pct = alive ? Math.round((Number(ent.getHealth()) / Math.max(1, Number(ent.getMaxHealth()))) * 100) : 100
          var sumUuid = (ent && ent.persistentData) ? String(ent.persistentData.getString('vyx_asc_summoner') || '') : ''
          var col = SURGE_COLORS[String(ctrl.cfg.color || '').toUpperCase()] || 'MAGENTA'
          entries.push({
            dim: String(ctrl.dim),
            summonerUuid: sumUuid,
            pin: {
              id: 'asc_' + String(ctrl.uuid).substring(0, 8),
              dim: String(ctrl.dim),
              x: bx, y: by, z: bz,
              name: 'Ascendant: ' + ctrl.cfg.name + ' (P' + (ctrl.phase || 1) + ' · ' + pct + '%)',
              initials: 'A',
              color: col,
              ttl: 90,
            },
          })
        }
      }
    } catch (e) {
      logOnce('collect_ascendants', e)
    }
    return entries
  }

  function broadcastAscendants(server, force) {
    if (!server) return
    var entries = collectAscendantEntries()
    var allPins = []
    for (var i = 0; i < entries.length; i++) allPins.push(entries[i].pin)
    mergeCustomPins('ascendants', allPins)

    var dig = digestPins(allPins)
    if (!force && dig === lastAscDigest) return
    lastAscDigest = dig

    var rev = ++revCounters.ascendants
    var players = getOnlinePlayers(server)
    var teamSets = {}
    for (var e = 0; e < entries.length; e++) {
      var su = entries[e].summonerUuid
      if (su && !teamSets[su]) teamSets[su] = getTeamMemberUuidSet(server, su)
    }

    for (var pIdx = 0; pIdx < players.length; pIdx++) {
      var player = players[pIdx]
      var pDim = String(player.level.dimension)
      var pUuid = String(player.uuid)
      var visible = []
      for (var j = 0; j < entries.length; j++) {
        var ent = entries[j]
        if (ent.dim === pDim || (ent.summonerUuid && teamSets[ent.summonerUuid] && teamSets[ent.summonerUuid][pUuid])) {
          visible.push(ent.pin)
        }
      }
      mergeCustomPins('ascendants', visible)
      sendPacket(player, buildPinsTag('ascendants', visible, rev))
    }
  }

  // =========================================================================
  // ORIGIN 3: WAYSTONE CONTRACTS (vyx:contracts, strictly team-private)
  // =========================================================================
  function getActiveContractsMap(server) {
    // Prefer live map in same server_scripts scope, else parse persisted JSON.
    try {
      if (typeof vyxContractActiveByTeam !== 'undefined' && vyxContractActiveByTeam && typeof vyxContractActiveByTeam.forEach === 'function') {
        var map = {}
        vyxContractActiveByTeam.forEach(function (val, key) { map[String(key)] = val })
        return map
      }
    } catch (e) {}
    try {
      var sp = server.persistentData
      if (sp && sp.contains('vyx_contracts_active')) {
        var raw = String(sp.getString('vyx_contracts_active') || '')
        if (raw) return JSON.parse(raw) || {}
      }
    } catch (e) {
      logOnce('read_contracts', e)
    }
    return {}
  }

  function contractPinsForTeam(server, teamKey, contracts) {
    var pins = []
    var c = contracts[teamKey]
    if (c) {
      var now = 0
      try { now = Number(server.overworld().getLevelData().getGameTime()) } catch (e) {}
      var rem = Math.max(0, Number(c.expiresAt || 0) - now)
      if (rem > 0) {
        var ax = c.anchorX, ay = c.anchorY, az = c.anchorZ
        if (typeof ax !== 'number' || !isFinite(ax)) {
          // Fallback: capture starter's position when contract is first spotted
          var cached = lastTrackedContractAnchors[teamKey]
          if (cached && cached.dim === c.dim) {
            ax = cached.x; ay = cached.y; az = cached.z
          } else {
            var players = getOnlinePlayers(server)
            for (var i = 0; i < players.length; i++) {
              if (String(players[i].uuid) === String(c.starterUuid) && String(players[i].level.dimension) === String(c.dim)) {
                ax = Math.floor(Number(players[i].x))
                ay = Math.floor(Number(players[i].y))
                az = Math.floor(Number(players[i].z))
                lastTrackedContractAnchors[teamKey] = { x: ax, y: ay, z: az, dim: String(c.dim) }
                break
              }
            }
          }
        }
        if (typeof ax === 'number' && isFinite(ax)) {
          var tLabel = (typeof vyxContractObjectiveTitle === 'function')
            ? String(vyxContractObjectiveTitle(c.type))
            : String(c.type || 'Task').replace(/_/g, ' ').replace(/\b\w/g, function (ch) { return ch.toUpperCase() })
          pins.push({
            id: 'contract_' + teamKey.substring(0, 12),
            dim: String(c.dim),
            x: Math.floor(ax), y: Math.floor(ay || 64), z: Math.floor(az),
            name: 'Contract: ' + tLabel + ' ' + (c.progress || 0) + '/' + (c.goal || 1) + ' (' + formatMmSs(rem) + ')',
            initials: 'C',
            color: 'AQUA',
            ttl: 90,
          })
        }
      } else {
        delete lastTrackedContractAnchors[teamKey]
      }
    } else {
      delete lastTrackedContractAnchors[teamKey]
    }
    return mergeCustomPins('contracts', pins)
  }

  function syncContractForTeam(server, teamKey, force) {
    if (!server || !teamKey) return
    var contracts = getActiveContractsMap(server)
    var pins = contractPinsForTeam(server, teamKey, contracts)
    var dig = digestPins(pins)
    if (!force && lastContractDigestByTeam[teamKey] === dig) return
    lastContractDigestByTeam[teamKey] = dig

    var rev = ++revCounters.contracts
    var tag = buildPinsTag('contracts', pins, rev)
    var players = getOnlinePlayers(server)
    for (var i = 0; i < players.length; i++) {
      if (getTeamKeyForPlayer(players[i]) === teamKey) {
        sendPacket(players[i], tag)
      }
    }
  }

  function syncAllContracts(server, force) {
    var contracts = getActiveContractsMap(server)
    var players = getOnlinePlayers(server)
    var seenTeams = {}
    for (var i = 0; i < players.length; i++) {
      var tk = getTeamKeyForPlayer(players[i])
      if (seenTeams[tk]) continue
      seenTeams[tk] = true
      var pins = contractPinsForTeam(server, tk, contracts)
      var dig = digestPins(pins)
      if (!force && lastContractDigestByTeam[tk] === dig) continue
      lastContractDigestByTeam[tk] = dig
      var rev = ++revCounters.contracts
      var tag = buildPinsTag('contracts', pins, rev)
      for (var j = 0; j < players.length; j++) {
        if (getTeamKeyForPlayer(players[j]) === tk) sendPacket(players[j], tag)
      }
    }
  }

  // =========================================================================
  // ORIGIN 4: BOSS / HUNT ENCOUNTERS (vyx:hunts)
  // =========================================================================
  function syncHuntsForPlayer(player) {
    if (!isRealPlayer(player)) return
    var pins = mergeCustomPins('hunts', [])
    var rev = ++revCounters.hunts
    sendPacket(player, buildPinsTag('hunts', pins, rev))
  }

  // =========================================================================
  // ORIGIN 5: MINECOLONIES TOWN HALLS & GUARD TOWERS (vyx:colonies)
  // =========================================================================
  var COLONY_BUILDING_KINDS = {
    townhall: { initials: 'TH', color: 'GOLD', isTownHall: true },
    guardtower: { initials: 'G', color: 'BLUE', label: 'Guard' },
    barracks: { initials: 'G', color: 'BLUE', label: 'Barracks' },
    barrackstower: { initials: 'G', color: 'BLUE', label: 'Tower' },
  }

  function collectColonyPinsForPlayer(player) {
    var pins = []
    if (!ColonyManagerClass || !isRealPlayer(player)) return mergeCustomPins('colonies', pins)
    try {
      var mgr = ColonyManagerClass.getInstance()
      if (!mgr) return mergeCustomPins('colonies', pins)
      var colonies = mgr.getAllColonies()
      if (!colonies) return mergeCustomPins('colonies', pins)
      var it = colonies.iterator()
      while (it.hasNext()) {
        var colony = it.next()
        if (!colony) continue
        var perms = colony.getPermissions()
        if (!perms) continue
        var rank = perms.getRank(player.uuid)
        if (!rank || rank.isHostile()) continue
        var isMember = Boolean(perms.isColonyMember(player))
        var isFriend = rank.equals(perms.getRankFriend()) || rank.equals(perms.getRankOwner()) || rank.equals(perms.getRankOfficer())
        if (!isMember && !isFriend) continue

        var dimKey = colony.getDimension()
        var dimId = dimKey ? String(dimKey.location()) : 'minecraft:overworld'
        var cName = String(colony.getName() || 'Colony')
        var bMgr = colony.getServerBuildingManager ? colony.getServerBuildingManager() : colony.getCommonBuildingManager()
        if (!bMgr) continue
        var bMap = bMgr.getBuildings()
        if (!bMap) continue
        var bIt = bMap.values().iterator()
        while (bIt.hasNext()) {
          var b = bIt.next()
          if (!b) continue
          var bType = b.getBuildingType ? b.getBuildingType() : null
          var typeName = bType && bType.getRegistryName ? String(bType.getRegistryName().getPath()).toLowerCase() : ''
          var meta = COLONY_BUILDING_KINDS[typeName]
          if (!meta) continue
          var pos = b.getPosition()
          if (!pos) continue
          var lvl = Number(b.getBuildingLevel ? b.getBuildingLevel() : 0)
          var label = meta.isTownHall ? ('Colony: ' + cName) : (meta.label + ' Lv.' + lvl)
          pins.push({
            id: 'col_' + typeName + '_' + pos.getX() + '_' + pos.getZ(),
            dim: dimId,
            x: pos.getX(), y: pos.getY(), z: pos.getZ(),
            name: label,
            initials: meta.initials,
            color: meta.color,
            ttl: 0,
          })
        }
      }
    } catch (e) {
      logOnce('scan_colonies', e)
    }
    return mergeCustomPins('colonies', pins)
  }

  function syncColoniesForPlayer(player, force) {
    if (!isRealPlayer(player)) return
    var pins = collectColonyPinsForPlayer(player)
    var dig = digestPins(pins)
    var pid = String(player.uuid)
    if (!force && lastColonyDigestByPlayer[pid] === dig) return
    lastColonyDigestByPlayer[pid] = dig
    var rev = ++revCounters.colonies
    sendPacket(player, buildPinsTag('colonies', pins, rev))
  }

  // =========================================================================
  // GENERIC BROADCAST / CLEAR API (global.VYX_WAYPOINT_SYNC)
  // =========================================================================
  function resolveTargets(targetPlayersOrServer, serverFallback) {
    if (!targetPlayersOrServer) return serverFallback ? getOnlinePlayers(serverFallback) : []
    if (Array.isArray(targetPlayersOrServer)) return targetPlayersOrServer.filter(isRealPlayer)
    if (typeof targetPlayersOrServer.isPlayer === 'function' && isRealPlayer(targetPlayersOrServer)) {
      return [targetPlayersOrServer]
    }
    if (targetPlayersOrServer.players) return getOnlinePlayers(targetPlayersOrServer)
    return []
  }

  function apiBroadcast(origin, pinsOrPin, targetPlayersOrServer) {
    var orig = String(origin || 'hunts')
    if (ORIGINS.indexOf(orig) < 0) orig = 'hunts'
    var arr = Array.isArray(pinsOrPin) ? pinsOrPin : (pinsOrPin ? [pinsOrPin] : [])
    var now = Date.now()
    for (var i = 0; i < arr.length; i++) {
      var p = arr[i]
      if (!p || !p.id) continue
      var ttlSec = Number(p.ttl || 0)
      customPins[orig][String(p.id)] = {
        pin: p,
        expiresAt: ttlSec > 0 ? (now + ttlSec * 1000) : 0,
      }
    }
    var targets = resolveTargets(targetPlayersOrServer, null)
    if (targets.length > 0) {
      var rev = ++revCounters[orig]
      var all = mergeCustomPins(orig, [])
      var tag = buildPinsTag(orig, all, rev)
      for (var t = 0; t < targets.length; t++) sendPacket(targets[t], tag)
    }
  }

  function apiClear(origin, pinIdOrNull, targetPlayersOrServer) {
    var orig = String(origin || 'hunts')
    if (ORIGINS.indexOf(orig) < 0) orig = 'hunts'
    if (pinIdOrNull) {
      delete customPins[orig][String(pinIdOrNull)]
    } else {
      customPins[orig] = {}
    }
    var targets = resolveTargets(targetPlayersOrServer, null)
    if (targets.length > 0) {
      var rev = ++revCounters[orig]
      var all = mergeCustomPins(orig, [])
      var tag = buildPinsTag(orig, all, rev)
      for (var t = 0; t < targets.length; t++) sendPacket(targets[t], tag)
    }
  }

  function syncOriginForPlayer(player, origin) {
    if (!isRealPlayer(player) || !player.server) return
    var srv = player.server
    if (origin === 'surges') {
      var sPins = collectSurgePins(srv)
      var optOut = player.persistentData && player.persistentData.getBoolean('vyx_surge_optout')
      sendPacket(player, buildPinsTag('surges', optOut ? [] : sPins, ++revCounters.surges))
    } else if (origin === 'ascendants') {
      broadcastAscendants(srv, true)
    } else if (origin === 'contracts') {
      syncContractForTeam(srv, getTeamKeyForPlayer(player), true)
    } else if (origin === 'hunts') {
      syncHuntsForPlayer(player)
    } else if (origin === 'colonies') {
      syncColoniesForPlayer(player, true)
    }
  }

  function syncAllForPlayer(player) {
    if (!isRealPlayer(player) || !player.server) return
    sendPrefsToPlayer(player)
    sendStatusToPlayer(player, true)
    for (var i = 0; i < ORIGINS.length; i++) {
      syncOriginForPlayer(player, ORIGINS[i])
    }
  }

  // =========================================================================
  // ATMOSPHERE BRIDGE (vyx:atmosphere_state via vyx-client-bridge micro-mod)
  // Gracefully no-ops if vyx-client-bridge JAR is not installed yet!
  // =========================================================================
  function atmoSendToPlayer(player, state) {
    if (!AtmosphereBridgeClass || !isRealPlayer(player)) return false
    try {
      var active = Boolean(state && state.active)
      var surgeId = (active && state.surgeId) ? String(state.surgeId) : ''
      // Respect dimension scoping and player surge opt-out when payload targets a specific dim
      if (active && state.dim && String(player.level.dimension) !== String(state.dim)) {
        active = false
        surgeId = ''
      }
      if (active && player.persistentData && player.persistentData.getBoolean('vyx_surge_optout')) {
        active = false
        surgeId = ''
      }
      var prof = (active && surgeId) ? (SURGE_ATMOSPHERE[surgeId] || null) : null
      var tintRgb = (active && state && typeof state.tintRgb === 'number' && state.tintRgb > 0)
        ? Math.floor(state.tintRgb)
        : (prof ? prof.tintRgb : 0xFFFFFF)
      var fogDensity = (active && state && typeof state.fogDensity === 'number' && state.fogDensity > 0)
        ? Number(state.fogDensity)
        : (prof ? prof.fogDensity : 0.0)
      var bloodMoon = (active && state && typeof state.bloodMoon === 'number' && state.bloodMoon > 0)
        ? Number(state.bloodMoon)
        : (prof ? prof.bloodMoon : 0.0)
      AtmosphereBridgeClass.sendToPlayer(player, surgeId, active, tintRgb, fogDensity, bloodMoon)
      return true
    } catch (e) {
      logOnce('atmo_send', e)
      return false
    }
  }

  function atmoClearForPlayer(player) {
    return atmoSendToPlayer(player, { surgeId: '', active: false, tintRgb: 0xFFFFFF, fogDensity: 0.0, bloodMoon: 0.0 })
  }

  function atmoBroadcastPayload(server, payload) {
    if (!server) return
    var players = getOnlinePlayers(server)
    for (var i = 0; i < players.length; i++) {
      var p = players[i]
      var active = Boolean(payload && payload.active)
      var pDim = String(p.level.dimension)
      var optOut = p.persistentData && p.persistentData.getBoolean('vyx_surge_optout')
      var match = active && !optOut && (!payload.dim || String(payload.dim) === pDim)
      lastAtmoKeyByPlayer[String(p.uuid)] = match ? (String(payload.surgeId || '') + '@' + pDim) : 'none'
      atmoSendToPlayer(p, match ? payload : { surgeId: '', active: false })
    }
  }

  function syncAtmosphereForPlayer(player, activeSurge, force) {
    if (!isRealPlayer(player)) return
    var pid = String(player.uuid)
    var pDim = String(player.level.dimension)
    var optOut = player.persistentData && player.persistentData.getBoolean('vyx_surge_optout')
    var match = (!optOut && activeSurge && activeSurge.dim === pDim) ? activeSurge : null
    var key = match ? (match.surgeId + '@' + pDim) : 'none'
    if (!force && lastAtmoKeyByPlayer[pid] === key) return
    lastAtmoKeyByPlayer[pid] = key

    if (!match) {
      atmoClearForPlayer(player)
      return
    }
    var prof = SURGE_ATMOSPHERE[match.surgeId] || { tintRgb: 0x993366, fogDensity: 0.30, bloodMoon: 0.0 }
    atmoSendToPlayer(player, {
      surgeId: match.surgeId,
      active: true,
      tintRgb: prof.tintRgb,
      fogDensity: prof.fogDensity,
      bloodMoon: prof.bloodMoon,
    })
  }

  function atmoBroadcastForSurge(server, surgeId, dimId, active) {
    if (!server) return
    var st = active ? { surgeId: String(surgeId || ''), dim: String(dimId || '') } : null
    var players = getOnlinePlayers(server)
    for (var i = 0; i < players.length; i++) {
      syncAtmosphereForPlayer(players[i], st, true)
    }
  }

  // Populate startup-allocated hook tables (never reassign top-level globals)
  if (global.VYX_WAYPOINT_SYNC) {
    global.VYX_WAYPOINT_SYNC.broadcast = apiBroadcast
    global.VYX_WAYPOINT_SYNC.clear = apiClear
    global.VYX_WAYPOINT_SYNC.broadcastSurges = function (server) { broadcastSurges(server, true) }
    global.VYX_WAYPOINT_SYNC.broadcastAscendants = function (server) { broadcastAscendants(server, true) }
    global.VYX_WAYPOINT_SYNC.syncContractForTeam = function (server, teamKey) { syncContractForTeam(server, teamKey, true) }
    global.VYX_WAYPOINT_SYNC.syncColoniesForPlayer = function (player) { syncColoniesForPlayer(player, true) }
    global.VYX_WAYPOINT_SYNC.syncOriginForPlayer = syncOriginForPlayer
    global.VYX_WAYPOINT_SYNC.syncAllForPlayer = syncAllForPlayer
    global.VYX_WAYPOINT_SYNC.onDimChange = function (event) {
      try {
        var player = event && event.getEntity ? event.getEntity() : null
        if (!isRealPlayer(player) || !player.server) return
        player.server.scheduleInTicks(10, function () {
          syncAllForPlayer(player)
        })
      } catch (e) {
        logOnce('wp_dim_change', e)
      }
    }
  }

  if (global.VYX_ATMOSPHERE_HOOKS) {
    global.VYX_ATMOSPHERE_HOOKS.sendToPlayer = atmoSendToPlayer
    global.VYX_ATMOSPHERE_HOOKS.clearForPlayer = atmoClearForPlayer
    global.VYX_ATMOSPHERE_HOOKS.broadcast = atmoBroadcastPayload
    global.VYX_ATMOSPHERE_HOOKS.sync = atmoBroadcastPayload
    global.VYX_ATMOSPHERE_HOOKS.broadcastForSurge = atmoBroadcastForSurge
    global.VYX_ATMOSPHERE_HOOKS.profiles = SURGE_ATMOSPHERE
    global.VYX_ATMOSPHERE_HOOKS.onDimChange = function (event) {
      try {
        var player = event && event.getEntity ? event.getEntity() : null
        if (!isRealPlayer(player) || !player.server) return
        player.server.scheduleInTicks(10, function () {
          syncAtmosphereForPlayer(player, readActiveSurgeState(player.server), true)
        })
      } catch (e) {
        logOnce('atmo_dim_change', e)
      }
    }
  }

  // =========================================================================
  // SERVER LIFECYCLE & PERIODIC SYNC (40t live events, 200t colonies)
  // =========================================================================
  PlayerEvents.loggedIn(function (event) {
    var player = event.player
    if (!isRealPlayer(player) || !player.server) return
    var srv = player.server
    // 20-tick delay ensures client Xaero MinimapSession is initialized.
    srv.scheduleInTicks(20, function () {
      if (!player || player.isRemoved()) return
      syncAllForPlayer(player)
      syncAtmosphereForPlayer(player, readActiveSurgeState(srv), true)
    })
  })

  PlayerEvents.loggedOut(function (event) {
    if (!event.player) return
    var pid = String(event.player.uuid)
    delete lastColonyDigestByPlayer[pid]
    delete lastStatusDigestByPlayer[pid]
    delete lastAtmoKeyByPlayer[pid]
  })

  ServerEvents.tick(function (event) {
    tickCounter++
    var server = event.server
    if (!server) return

    // Every 40 ticks (2s): sync active Surges, Ascendants, Contracts, Player Status & Atmosphere
    if (tickCounter % 40 === 0) {
      var players = getOnlinePlayers(server)
      if (players.length === 0) return

      broadcastSurges(server, false)
      broadcastAscendants(server, false)
      syncAllContracts(server, false)

      var activeSurge = readActiveSurgeState(server)
      for (var i = 0; i < players.length; i++) {
        sendStatusToPlayer(players[i], false)
        syncAtmosphereForPlayer(players[i], activeSurge, false)
      }
    }

    // Every 200 ticks (10s): digest-checked MineColonies sync
    if (tickCounter % 200 === 0) {
      var cPlayers = getOnlinePlayers(server)
      for (var c = 0; c < cPlayers.length; c++) {
        syncColoniesForPlayer(cPlayers[c], false)
      }
    }
  })

  // =========================================================================
  // PLAYER OPT-OUT COMMAND: /vyxwaypoints
  // =========================================================================
  function showWaypointPrefs(player) {
    var prefs = getPlayerPrefs(player)
    player.tell(Text.gold('══════ Vyx Event Waypoints ══════'))
    for (var i = 0; i < ORIGINS.length; i++) {
      var o = ORIGINS[i]
      var on = prefs[o] !== false
      var nextState = on ? 'off' : 'on'
      var btn = Component.literal(on ? '[ON]' : '[OFF]')
        .color(on ? 0x55FF55 : 0xFF5555)
      try {
        btn = btn.withStyle(function (st) {
          return st.withClickEvent(new ClickEventClass(ClickActionClass.RUN_COMMAND, '/vyxwaypoints ' + o + ' ' + nextState))
        })
      } catch (ce) {}
      player.tell(
        Component.literal('  ' + o + ': ').color(0xE0E1DD)
          .append(btn)
          .append(Component.literal('  (/vyxwaypoints ' + o + ' ' + nextState + ')').color(0x777777))
      )
    }
    player.tell(Text.darkGray('Tip: /vyxwaypoints all on|off toggles every event pin.'))
  }

  function applyToggle(player, target, stateStr) {
    var enable = String(stateStr).toLowerCase() === 'on'
    var prefs = getPlayerPrefs(player)
    if (target === 'all') {
      for (var i = 0; i < ORIGINS.length; i++) prefs[ORIGINS[i]] = enable
    } else if (ORIGINS.indexOf(target) >= 0) {
      prefs[target] = enable
    } else {
      player.tell(Text.red('Unknown waypoint group: ' + target))
      return 0
    }
    savePlayerPrefs(player, prefs)
    sendPrefsToPlayer(player)
    player.tell(
      Text.gold('[Vyx Waypoints] ')
        .append(Text.white(target + ' set to '))
        .append(enable ? Text.green('ON') : Text.red('OFF'))
    )
    return 1
  }

  ServerEvents.commandRegistry(function (event) {
    var C = event.commands
    var root = C.literal('vyxwaypoints').executes(function (ctx) {
      var p = ctx.source.player
      if (!p) return 0
      showWaypointPrefs(p)
      return 1
    })

    var targets = ['all'].concat(ORIGINS)
    for (var i = 0; i < targets.length; i++) {
      (function (tgt) {
        root.then(
          C.literal(tgt)
            .then(C.literal('on').executes(function (ctx) {
              return ctx.source.player ? applyToggle(ctx.source.player, tgt, 'on') : 0
            }))
            .then(C.literal('off').executes(function (ctx) {
              return ctx.source.player ? applyToggle(ctx.source.player, tgt, 'off') : 0
            }))
        )
      })(targets[i])
    }

    event.register(root)
  })
})()
