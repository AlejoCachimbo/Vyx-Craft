// Vyx-Craft Realm-Exclusive Ambient Particle Emitter (NeoForge 1.21.1 · KubeJS 7)
// Emits lightweight, player-scoped ambient particle wisps in modded realms whose
// signature atmosphere (stardust, volcanic cinders, sulphur haze, snow flurries,
// eldritch glyphs) is not covered by Subtle Effects' biome lists.
// Strictly server-local state (never assigns global.* in a server script).

const VYX_AMBIENCE_INTERVAL = 30 // 1.5 seconds
const VYX_AMBIENCE_RADIUS = 12.0

var VyxDustParticleOptions = null
var VyxVector3f = null
try {
  VyxDustParticleOptions = Java.loadClass('net.minecraft.core.particles.DustParticleOptions')
  VyxVector3f = Java.loadClass('org.joml.Vector3f')
} catch (e) {}

const VYX_REALM_PARTICLES = {
  'eternal_starlight:starlight': {
    requireSky: true,
    particles: [
      { id: 'minecraft:end_rod', count: 3, spreadY: 5.0, speed: 0.01 },
      { id: 'minecraft:glow', count: 4, spreadY: 4.0, speed: 0.01 },
    ],
  },
  'ad_astra:mercury': {
    requireSky: true,
    particles: [
      { id: 'minecraft:ash', count: 5, spreadY: 4.0, speed: 0.02 },
      { id: 'minecraft:white_ash', count: 4, spreadY: 4.0, speed: 0.02 },
    ],
  },
  'stellaris:mercury': {
    requireSky: true,
    particles: [
      { id: 'minecraft:ash', count: 5, spreadY: 4.0, speed: 0.02 },
      { id: 'minecraft:white_ash', count: 4, spreadY: 4.0, speed: 0.02 },
    ],
  },
  'ad_astra:venus': {
    requireSky: true,
    dust: { r: 0.85, g: 0.78, b: 0.22, scale: 1.4, count: 6, spreadY: 3.5 },
    particles: [
      { id: 'minecraft:ash', count: 3, spreadY: 3.0, speed: 0.01 },
    ],
  },
  'stellaris:venus': {
    requireSky: true,
    dust: { r: 0.85, g: 0.78, b: 0.22, scale: 1.4, count: 6, spreadY: 3.5 },
    particles: [
      { id: 'minecraft:ash', count: 3, spreadY: 3.0, speed: 0.01 },
    ],
  },
  'ad_astra:mars': {
    requireSky: true,
    dust: { r: 0.82, g: 0.36, b: 0.20, scale: 1.2, count: 5, spreadY: 3.0 },
  },
  'stellaris:mars': {
    requireSky: true,
    dust: { r: 0.82, g: 0.36, b: 0.20, scale: 1.2, count: 5, spreadY: 3.0 },
  },
  'ad_astra:glacio': {
    requireSky: true,
    particles: [
      { id: 'minecraft:snowflake', count: 6, spreadY: 5.0, speed: 0.02 },
    ],
  },
  'divinerpg:iceika': {
    requireSky: true,
    particles: [
      { id: 'minecraft:snowflake', count: 7, spreadY: 5.0, speed: 0.02 },
    ],
  },
  'thaumaturge:outer_lands': {
    requireSky: false,
    particles: [
      { id: 'minecraft:enchant', count: 4, spreadY: 3.5, speed: 0.08 },
      { id: 'minecraft:witch', count: 3, spreadY: 3.0, speed: 0.02 },
    ],
  },
  'neovitae:dungeon': {
    requireSky: false,
    particles: [
      { id: 'minecraft:crimson_spore', count: 5, spreadY: 3.0, speed: 0.01 },
    ],
  },
  'divinerpg:arcana': {
    requireSky: false,
    particles: [
      { id: 'minecraft:enchant', count: 4, spreadY: 3.0, speed: 0.06 },
    ],
  },
  'divinerpg:mortum': {
    requireSky: false,
    particles: [
      { id: 'minecraft:ash', count: 5, spreadY: 4.0, speed: 0.01 },
      { id: 'minecraft:witch', count: 2, spreadY: 3.0, speed: 0.01 },
    ],
  },
  'divinerpg:vethea': {
    requireSky: false,
    particles: [
      { id: 'minecraft:spore_blossom_air', count: 4, spreadY: 4.0, speed: 0.01 },
      { id: 'minecraft:witch', count: 2, spreadY: 3.0, speed: 0.01 },
    ],
  },
  'create_abyss:abyss': {
    requireSky: false,
    particles: [
      { id: 'minecraft:glow', count: 4, spreadY: 4.0, speed: 0.01 },
      { id: 'minecraft:bubble_column_up', count: 3, spreadY: 3.0, speed: 0.02 },
    ],
  },
}

const VYX_DUST_CACHE = {}

function vyxGetDustOptions(d) {
  if (!VyxDustParticleOptions || !VyxVector3f) return null
  var key = d.r + ',' + d.g + ',' + d.b + ',' + d.scale
  if (!VYX_DUST_CACHE[key]) {
    try {
      VYX_DUST_CACHE[key] = new VyxDustParticleOptions(new VyxVector3f(d.r, d.g, d.b), d.scale)
    } catch (e) {
      VYX_DUST_CACHE[key] = false
    }
  }
  return VYX_DUST_CACHE[key] || null
}

function vyxCanSeeSkySafe(level, player) {
  try {
    var pos = player.blockPosition()
    if (pos && typeof level.canSeeSky === 'function') {
      return Boolean(level.canSeeSky(pos.above()))
    }
  } catch (e) {}
  return true
}

function vyxEmitRealmParticles(player, cfg) {
  var level = player.level
  if (!level) return
  if (cfg.requireSky && !vyxCanSeeSkySafe(level, player)) return

  var px = Number(player.x)
  var py = Number(player.y) + 2.0
  var pz = Number(player.z)

  if (cfg.particles) {
    for (var i = 0; i < cfg.particles.length; i++) {
      var p = cfg.particles[i]
      try {
        level.spawnParticles(
          p.id,
          false,
          px,
          py,
          pz,
          VYX_AMBIENCE_RADIUS,
          p.spreadY,
          VYX_AMBIENCE_RADIUS,
          p.count,
          p.speed
        )
      } catch (e) {}
    }
  }

  if (cfg.dust) {
    var opts = vyxGetDustOptions(cfg.dust)
    if (opts && typeof level.sendParticles === 'function') {
      try {
        level.sendParticles(
          player,
          opts,
          false,
          px,
          py,
          pz,
          cfg.dust.count,
          VYX_AMBIENCE_RADIUS,
          cfg.dust.spreadY,
          VYX_AMBIENCE_RADIUS,
          0.01
        )
      } catch (e) {}
    }
  }
}

ServerEvents.tick(event => {
  var server = event.server
  if (server.tickCount % VYX_AMBIENCE_INTERVAL !== 0) return
  try {
    var ps = server.players
    var n = typeof ps.size === 'function' ? Number(ps.size()) : ps.length
    for (var i = 0; i < n; i++) {
      var player = typeof ps.get === 'function' ? ps.get(i) : ps[i]
      if (!player || player.isRemoved() || !player.isAlive() || !player.level) continue
      var dimId = String(player.level.dimension)
      var cfg = VYX_REALM_PARTICLES[dimId]
      if (cfg) {
        vyxEmitRealmParticles(player, cfg)
      }
    }
  } catch (e) {}
})
