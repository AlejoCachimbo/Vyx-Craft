// Vyx-Craft Live World-Event Xaero Waypoints (NeoForge 1.21.1 · KubeJS 7, client only)
// Manages 5 isolated ThirdPartyWaypointManager origins (NEVER touches vyx:waystones):
//   vyx:surges, vyx:contracts, vyx:ascendants, vyx:hunts, vyx:colonies
// ALWAYS uses WaypointPurpose.NORMAL (NEVER DESTINATION, which auto-deletes on proximity!).
// Gracefully no-ops if Xaero's Minimap is not installed.

(function () {
  var ORIGINS = ['surges', 'contracts', 'ascendants', 'hunts', 'colonies']
  var XJava = null
  var failed = false
  var tickCount = 0

  try {
    XJava = {
      modules: Java.loadClass('xaero.hud.minimap.BuiltInHudModules'),
      waypoint: Java.loadClass('xaero.common.minimap.waypoints.Waypoint'),
      color: Java.loadClass('xaero.hud.minimap.waypoint.WaypointColor'),
      purpose: Java.loadClass('xaero.hud.minimap.waypoint.WaypointPurpose'),
      rl: Java.loadClass('net.minecraft.resources.ResourceLocation'),
      rk: Java.loadClass('net.minecraft.resources.ResourceKey'),
      registries: Java.loadClass('net.minecraft.core.registries.Registries'),
    }
  } catch (e) {
    console.warn('[Vyx EventWaypoints] Xaero Minimap unavailable, event waypoints disabled: ' + e)
  }

  var statePins = { surges: [], contracts: [], ascendants: [], hunts: [], colonies: [] }
  var stateReceivedAt = { surges: 0, contracts: 0, ascendants: 0, hunts: 0, colonies: 0 }
  var lastRev = { surges: -1, contracts: -1, ascendants: -1, hunts: -1, colonies: -1 }
  var prefs = { surges: true, contracts: true, ascendants: true, hunts: true, colonies: true }
  var dirtyOrigins = {}

  function resolveColor(name) {
    if (!XJava) return null
    var key = String(name || 'YELLOW').toUpperCase()
    try {
      if (XJava.color[key]) return XJava.color[key]
      return XJava.color.valueOf(key)
    } catch (e) {
      return XJava.color.YELLOW
    }
  }

  function getSessionRoot() {
    if (!XJava) return null
    var session = XJava.modules.MINIMAP.getCurrentSession()
    if (!session) return null
    var root = session.getWorldManager().getAutoRootContainer()
    if (!root) return null
    return { session: session, root: root }
  }

  function getOriginWaypoints(container, origin) {
    var rl = XJava.rl.parse('vyx:' + origin)
    var points = container.getThirdPartyWaypointManager().get(rl)
    if (!points.hasEnabledStateGetter()) {
      points.setEnabledStateGetter(function () { return Boolean(prefs[origin]) })
    }
    return points
  }

  function getSavedWaypointsSet(container) {
    var saved = {}
    try {
      container.getWorlds().forEach(function (world) {
        world.getIterableWaypointSets().forEach(function (set) {
          set.getWaypoints().forEach(function (pt) {
            saved[String(pt.getName()) + '|' + pt.getX() + '|' + pt.getZ()] = true
          })
        })
      })
    } catch (e) {}
    return saved
  }

  function applyOrigin(origin) {
    if (!XJava || failed) return false
    var ctx = getSessionRoot()
    if (!ctx) {
      dirtyOrigins[origin] = true
      return false
    }
    delete dirtyOrigins[origin]

    var session = ctx.session
    var root = ctx.root
    var pins = statePins[origin] || []
    var now = Date.now()
    var receivedAt = stateReceivedAt[origin] || now
    var wanted = {}
    var savedByFolder = {}

    for (var i = 0; i < pins.length; i++) {
      var p = pins[i]
      if (!p || !p.id || !p.dim) continue
      if (p.ttl > 0 && (now - receivedAt) > p.ttl * 1000) continue

      var dimRl = XJava.rl.tryParse(String(p.dim))
      if (!dimRl) continue
      var dimKey = XJava.rk.create(XJava.registries.DIMENSION, dimRl)
      var folder = session.getDimensionHelper().getDimensionDirectoryName(dimKey)
      if (!folder) continue

      var container = root.addSubContainer(root.getPath().resolve(folder))
      var points = getOriginWaypoints(container, origin)

      // Deduplicate MineColonies pins against player-saved bookmarks
      if (origin === 'colonies') {
        if (!savedByFolder[folder]) savedByFolder[folder] = getSavedWaypointsSet(container)
        if (savedByFolder[folder][p.name + '|' + p.x + '|' + p.z]) continue
      }

      var pid = String(p.id)
      wanted[folder + '|' + pid] = true
      var old = points.get(pid)
      if (old && String(old.getName()) === p.name && old.getX() === p.x && old.getY() === p.y && old.getZ() === p.z) {
        continue
      }

      var wpColor = resolveColor(p.color)
      // CRITICAL: Always WaypointPurpose.NORMAL (DESTINATION auto-deletes on proximity!)
      var wp = new XJava.waypoint(
        p.x, p.y, p.z,
        p.name,
        p.initials,
        wpColor,
        XJava.purpose.NORMAL
      )
      points.add(pid, wp)
    }

    // Remove stale pins across all dimension sub-containers for this origin
    root.getSubContainers().forEach(function (container) {
      var points = getOriginWaypoints(container, origin)
      if (points.isEmpty()) return
      var folder = String(container.getPath().getLastNode())
      var gone = []
      points.getIds().forEach(function (id) {
        if (!wanted[folder + '|' + id]) gone.push(String(id))
      })
      for (var g = 0; g < gone.length; g++) {
        points.remove(gone[g])
      }
    })

    return true
  }

  function clearAllOrigins() {
    for (var i = 0; i < ORIGINS.length; i++) {
      var o = ORIGINS[i]
      statePins[o] = []
      stateReceivedAt[o] = 0
      lastRev[o] = -1
      delete dirtyOrigins[o]
    }
    if (!XJava) return
    try {
      var ctx = getSessionRoot()
      if (!ctx) return
      ctx.root.getSubContainers().forEach(function (container) {
        var mgr = container.getThirdPartyWaypointManager()
        for (var j = 0; j < ORIGINS.length; j++) {
          mgr.clearOrigin(XJava.rl.parse('vyx:' + ORIGINS[j]))
        }
      })
    } catch (e) {}
  }

  NetworkEvents.dataReceived('vyx:waypoints', function (event) {
    try {
      var data = event.data
      if (!data) return
      var op = String(data.getString('op') || '')

      if (op === 'clear_all') {
        clearAllOrigins()
        return
      }

      if (op === 'prefs') {
        for (var i = 0; i < ORIGINS.length; i++) {
          var o = ORIGINS[i]
          if (data.contains(o)) prefs[o] = Boolean(data.getBoolean(o))
        }
        return
      }

      if (op === 'status') {
        // Mutate startup-allocated global.VYX_CLIENT_STATUS (never reassign top-level globals)
        if (global.VYX_CLIENT_STATUS) {
          global.VYX_CLIENT_STATUS.slot1 = String(data.getString('slot1') || '')
          global.VYX_CLIENT_STATUS.slot2 = String(data.getString('slot2') || '')
          global.VYX_CLIENT_STATUS.harmony = Number(data.getInt('harmony') || 0)
        }
        return
      }

      if (op === 'sync') {
        var origin = String(data.getString('origin') || '')
        if (ORIGINS.indexOf(origin) < 0) return
        var rev = Number(data.getInt('rev') || 0)
        if (rev > 0 && lastRev[origin] > 0 && rev < lastRev[origin]) return
        lastRev[origin] = rev

        var pins = []
        if (data.contains('pins')) {
          var list = data.getList('pins', 10) // 10 = TAG_COMPOUND
          for (var k = 0; k < list.size(); k++) {
            var pt = list.getCompound(k)
            pins.push({
              id: String(pt.getString('id') || ''),
              dim: String(pt.getString('dim') || ''),
              x: Number(pt.getInt('x') || 0),
              y: Number(pt.getInt('y') || 64),
              z: Number(pt.getInt('z') || 0),
              name: String(pt.getString('name') || 'Event'),
              initials: String(pt.getString('initials') || 'E'),
              color: String(pt.getString('color') || 'YELLOW'),
              ttl: Number(pt.getInt('ttl') || 0),
            })
          }
        }
        statePins[origin] = pins
        stateReceivedAt[origin] = Date.now()
        applyOrigin(origin)
      }
    } catch (e) {
      console.error('[Vyx EventWaypoints] dataReceived error: ' + e)
    }
  })

  ClientEvents.tick(function () {
    if (!XJava || failed || ++tickCount % 40 !== 0) return
    try {
      var now = Date.now()
      for (var i = 0; i < ORIGINS.length; i++) {
        var o = ORIGINS[i]
        var pins = statePins[o]
        var expired = false
        if (pins && pins.length > 0 && stateReceivedAt[o] > 0) {
          for (var j = 0; j < pins.length; j++) {
            if (pins[j].ttl > 0 && (now - stateReceivedAt[o]) > pins[j].ttl * 1000) {
              expired = true
              break
            }
          }
        }
        if (dirtyOrigins[o] || expired) {
          applyOrigin(o)
        }
      }
    } catch (e) {
      failed = true
      console.error('[Vyx EventWaypoints] stopped after error: ' + e)
    }
  })

  ClientEvents.loggedIn(function () {
    for (var i = 0; i < ORIGINS.length; i++) lastRev[ORIGINS[i]] = -1
  })

  ClientEvents.loggedOut(function () {
    clearAllOrigins()
    if (global.VYX_CLIENT_STATUS) {
      global.VYX_CLIENT_STATUS.slot1 = ''
      global.VYX_CLIENT_STATUS.slot2 = ''
      global.VYX_CLIENT_STATUS.harmony = 0
    }
  })
})()
