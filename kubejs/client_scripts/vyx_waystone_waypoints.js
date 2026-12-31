// Vyx-Craft Waystone Waypoints (NeoForge 1.21.1 · KubeJS 7, client only)
// Shows every waystone you can warp to as a Xaero waypoint, on the minimap, the world map and in the world.
// Xaero only does this for waystones with the "Activation" or "Global" visibility. This pack shares waystones
// with your FTB team by default ("Team"), and Xaero skips those, so this script adds the ones it leaves out.
// They follow the waystone: renamed or removed waystones update by themselves, and nothing is saved to disk.
// A waypoint the player already saved at the same waystone under the same name is kept, and no second one is added.
// Players turn them off with Xaero's own "Discovered Waystone Waypoints" option.

var VyxWaypointOrigin = 'vyx:waystones'
var VyxWaypointXaeroShows = { ACTIVATION: true, GLOBAL: true }
var VyxWaypointJava = null
var VyxWaypointTicks = 0
var VyxWaypointFailed = false

try {
  VyxWaypointJava = {
    modules: Java.loadClass('xaero.hud.minimap.BuiltInHudModules'),
    config: Java.loadClass('xaero.hud.minimap.config.util.MinimapConfigClientUtils'),
    waypoint: Java.loadClass('xaero.common.minimap.waypoints.Waypoint'),
    color: Java.loadClass('xaero.hud.minimap.waypoint.WaypointColor'),
    purpose: Java.loadClass('xaero.hud.minimap.waypoint.WaypointPurpose'),
    waystones: Java.loadClass('net.blay09.mods.waystones.core.PlayerWaystoneManager'),
    rl: Java.loadClass('net.minecraft.resources.ResourceLocation'),
  }
} catch (e) {
  console.warn('[Vyx WaystoneWaypoints] Xaero or Waystones is missing, no waystone waypoints: ' + e)
}

function vyxWaypointsOf(container) {
  let points = container.getThirdPartyWaypointManager().get(VyxWaypointJava.rl.parse(VyxWaypointOrigin))
  if (!points.hasEnabledStateGetter()) points.setEnabledStateGetter(() => VyxWaypointJava.config.areDiscoveredWaystonesEnabled())
  return points
}

// 'name|x|z' of every waypoint the player saved in this dimension
function vyxSavedWaypoints(container) {
  let saved = {}
  container.getWorlds().forEach(world => world.getIterableWaypointSets().forEach(set => set.getWaypoints().forEach(point => {
    saved[point.getName() + '|' + point.getX() + '|' + point.getZ()] = true
  })))
  return saved
}

function vyxSyncWaystoneWaypoints(player) {
  let session = VyxWaypointJava.modules.MINIMAP.getCurrentSession()
  if (!session) return
  let root = session.getWorldManager().getAutoRootContainer()
  if (!root) return
  let wanted = {}
  let saved = {}

  VyxWaypointJava.waystones.getActivatedWaystones(player).forEach(stone => {
    if (!stone.isValid() || VyxWaypointXaeroShows[String(stone.getVisibility())]) return
    let id = String(stone.getWaystoneUid())
    let folder = session.getDimensionHelper().getDimensionDirectoryName(stone.getDimension())
    let container = root.addSubContainer(root.getPath().resolve(folder))
    let points = vyxWaypointsOf(container)
    let name = stone.hasName() ? String(stone.getName().getString()).trim() : ''
    if (!name) name = 'Waystone'
    let pos = stone.getPos()
    if (!saved[folder]) saved[folder] = vyxSavedWaypoints(container)
    if (saved[folder][name + '|' + pos.getX() + '|' + pos.getZ()]) return
    let old = points.get(id)
    wanted[folder + '|' + id] = true
    if (old && String(old.getName()) == name && old.getX() == pos.getX() && old.getY() == pos.getY() && old.getZ() == pos.getZ()) return
    // The same waystone always gets the same color. Index 0 is black, which is unreadable on the map.
    let colors = VyxWaypointJava.color.values()
    let color = colors[1 + (parseInt(id.substring(0, 6), 16) % (colors.length - 1))]
    points.add(id, new VyxWaypointJava.waypoint(pos.getX(), pos.getY(), pos.getZ(), name, name.charAt(0).toUpperCase(), color, VyxWaypointJava.purpose.NORMAL))
  })

  root.getSubContainers().forEach(container => {
    let points = vyxWaypointsOf(container)
    if (points.isEmpty()) return
    let folder = String(container.getPath().getLastNode())
    let gone = []
    points.getIds().forEach(id => { if (!wanted[folder + '|' + id]) gone.push(String(id)) })
    gone.forEach(id => points.remove(id))
  })
}

ClientEvents.tick(event => {
  if (!VyxWaypointJava || VyxWaypointFailed || ++VyxWaypointTicks % 40 != 0 || !event.player) return
  try {
    vyxSyncWaystoneWaypoints(event.player)
  } catch (e) {
    VyxWaypointFailed = true
    console.error('[Vyx WaystoneWaypoints] stopped after an error: ' + e)
  }
})
