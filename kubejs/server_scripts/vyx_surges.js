// Vyx-Craft Dimensional Surges Engine (NeoForge 1.21.1 · KubeJS 7)
// Data-driven from global.VYX_SURGES / global.VYX_SURGE_CONFIG (startup_scripts/vyx_surge_data.js).
// Zero block changes; respects FTB Chunks claims, MineColonies colonies, and player beds.

const VyxSurgeBossEvent = Java.loadClass('net.minecraft.server.level.ServerBossEvent')
const VyxSurgeBarColor = Java.loadClass('net.minecraft.world.BossEvent$BossBarColor')
const VyxSurgeBarOverlay = Java.loadClass('net.minecraft.world.BossEvent$BossBarOverlay')
const VyxSurgeBlockPos = Java.loadClass('net.minecraft.core.BlockPos')
const VyxSurgeAABB = Java.loadClass('net.minecraft.world.phys.AABB')
const VyxSurgeLivingEntity = Java.loadClass('net.minecraft.world.entity.LivingEntity')
const VyxSurgeMobSpawnType = Java.loadClass('net.minecraft.world.entity.MobSpawnType')
const VyxSurgeHoverEvent = Java.loadClass('net.minecraft.network.chat.HoverEvent')
const VyxSurgeUUID = Java.loadClass('java.util.UUID')
const VyxSurgeHoverAction = Java.loadClass('net.minecraft.network.chat.HoverEvent$Action')

var VyxSurgeFTBChunksAPI = null
var VyxSurgeChunkDimPos = null
var VyxSurgeColonyManager = null
var VyxSurgeEnergyCap = null
var VyxSurgeFluidCap = null
var VyxSurgeFluidStack = null
var VyxSurgeFluidExec = null
var VyxSurgeRL = null
var VyxSurgeBuiltInReg = null
var VyxSurgeAccessories = null
var VyxSurgeVampire = null
var VyxSurgeDrinkCtx = null
var VyxSurgeWerewolf = null
var VyxSurgeAnimaHelper = null
var VyxSurgeAnimaTicket = null
var VyxSurgeArsCap = null
var VyxSurgeIronsMagic = null
var VyxSurgeSyncMana = null
var VyxSurgePacketDist = null
var VyxSurgeLogicalSide = null
var VyxSurgeAstralMgr = null
var VyxSurgeAstralHelper = null
var VyxSurgeGearHelper = null
var VyxSurgeBacktankUtil = null
var VyxSurgeBacktankAirComp = null
var VyxSurgeJavaInt = null
var VyxSurgeSubDivingSuit = null
var VyxSurgeAirCap = null
var VyxSurgeArchFluidStack = null
var VyxSurgeGoetySouls = null
var VyxSurgeGoetyTotem = null
var VyxSurgeThaumKnow = null
var VyxSurgeThaumKnowType = null
var VyxSurgeThaumCats = null
var VyxSurgeIRelic = null
var VyxSurgeFakePlayer = null
var VyxSurgeLogged = {}
var vyxSurgeKillCds = new Map() // playerUuid + '|' + key -> readyAtMs

function vyxSurgeLogOnce(key, err) {
  if (VyxSurgeLogged[key]) return
  VyxSurgeLogged[key] = true
  console.error('[Vyx Surges] ' + key + ': ' + err)
}

try {
  VyxSurgeRL = Java.loadClass('net.minecraft.resources.ResourceLocation')
  VyxSurgeBuiltInReg = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
} catch (e) { vyxSurgeLogOnce('load_reg', e) }
try { VyxSurgeFakePlayer = Java.loadClass('net.neoforged.neoforge.common.util.FakePlayer') } catch (e) { /* optional */ }
try {
  VyxSurgeFTBChunksAPI = Java.loadClass('dev.ftb.mods.ftbchunks.api.FTBChunksAPI')
  VyxSurgeChunkDimPos = Java.loadClass('dev.ftb.mods.ftblibrary.math.ChunkDimPos')
} catch (e) {
  vyxSurgeLogOnce('load_ftbchunks', e)
}

try {
  VyxSurgeColonyManager = Java.loadClass('com.minecolonies.api.colony.IColonyManager')
} catch (e) {
  vyxSurgeLogOnce('load_minecolonies', e)
}

try {
  var capClass = Java.loadClass('net.neoforged.neoforge.capabilities.Capabilities$EnergyStorage')
  VyxSurgeEnergyCap = capClass.ITEM
} catch (e) {
  vyxSurgeLogOnce('load_fe_cap', e)
}

try {
  VyxSurgeFluidCap = Java.loadClass('net.neoforged.neoforge.capabilities.Capabilities$FluidHandler').ITEM
  VyxSurgeFluidStack = Java.loadClass('net.neoforged.neoforge.fluids.FluidStack')
  VyxSurgeFluidExec = Java.loadClass('net.neoforged.neoforge.fluids.capability.IFluidHandler$FluidAction').EXECUTE
} catch (e) { /* optional */ }
try { VyxSurgeAccessories = Java.loadClass('io.wispforest.accessories.api.AccessoriesCapability') } catch (e) { /* optional */ }
try {
  VyxSurgeVampire = Java.loadClass('de.teamlapen.vampirism.entity.player.vampire.VampirePlayer')
  VyxSurgeDrinkCtx = Java.loadClass('de.teamlapen.vampirism.entity.vampire.DrinkBloodContext')
} catch (e) { /* optional */ }
try { VyxSurgeWerewolf = Java.loadClass('de.teamlapen.werewolves.entities.player.werewolf.WerewolfPlayer') } catch (e) { /* optional */ }
try {
  VyxSurgeAnimaHelper = Java.loadClass('com.breakinblocks.neovitae.util.helper.AnimaHelper')
  VyxSurgeAnimaTicket = Java.loadClass('com.breakinblocks.neovitae.api.soul.AnimaTicket')
} catch (e) { /* optional */ }
try { VyxSurgeArsCap = Java.loadClass('com.hollingsworth.arsnouveau.setup.registry.CapabilityRegistry') } catch (e) { /* optional */ }
try {
  VyxSurgeIronsMagic = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
  VyxSurgeSyncMana = Java.loadClass('io.redspace.ironsspellbooks.network.SyncManaPacket')
  VyxSurgePacketDist = Java.loadClass('net.neoforged.neoforge.network.PacketDistributor')
} catch (e) { /* optional */ }
try {
  VyxSurgeLogicalSide = Java.loadClass('net.neoforged.fml.LogicalSide')
  VyxSurgeAstralMgr = Java.loadClass('hellfirepvp.astralsorcery.common.research.ResearchManager')
  VyxSurgeAstralHelper = Java.loadClass('hellfirepvp.astralsorcery.common.research.ResearchHelper')
} catch (e) { /* optional */ }
try { VyxSurgeGearHelper = Java.loadClass('net.silentchaos512.gear.util.GearHelper') } catch (e) { /* optional */ }
try {
  VyxSurgeBacktankUtil = Java.loadClass('com.simibubi.create.content.equipment.armor.BacktankUtil')
  VyxSurgeBacktankAirComp = Java.loadClass('com.simibubi.create.AllDataComponents').BACKTANK_AIR
  VyxSurgeJavaInt = Java.loadClass('java.lang.Integer')
} catch (e) { /* optional */ }
try { VyxSurgeSubDivingSuit = Java.loadClass('com.maxenonyme.createsubmarine.submarine.item.DivingSuitItem') } catch (e) { /* optional */ }
try { VyxSurgeAirCap = Java.loadClass('me.desht.pneumaticcraft.api.PNCCapabilities').AIR_HANDLER_ITEM } catch (e) { /* optional */ }
try { VyxSurgeArchFluidStack = Java.loadClass('dev.architectury.fluid.FluidStack') } catch (e) { /* optional */ }
try {
  VyxSurgeGoetySouls = Java.loadClass('com.Polarice3.Goety.utils.SEHelper')
  VyxSurgeGoetyTotem = Java.loadClass('com.Polarice3.Goety.utils.TotemFinder')
} catch (e) { /* optional */ }
try {
  VyxSurgeThaumKnow = Java.loadClass('com.leclowndu93150.thaumaturge.api.capability.KnowledgeAccess')
  VyxSurgeThaumKnowType = Java.loadClass('com.leclowndu93150.thaumaturge.api.capability.KnowledgeType')
  VyxSurgeThaumCats = Java.loadClass('com.leclowndu93150.thaumaturge.api.research.TTResearchCategories')
} catch (e) { /* optional */ }
try { VyxSurgeIRelic = Java.loadClass('it.hurts.sskirillss.relics.api.relics.IRelicItem') } catch (e) { /* optional */ }

var VYX_SURGE_TITLE_COLORS = {
  RED: '#EF4444',
  YELLOW: '#FACC15',
  GREEN: '#4ADE80',
  WHITE: '#E0F2FE',
  BLUE: '#60A5FA',
  PURPLE: '#C084FC',
  PINK: '#F472B6',
}

var VYX_SURGE_PARTICLES = {
  blood_moon: ['minecraft:crimson_spore', 'minecraft:ash'],
  colony_festival: ['minecraft:happy_villager', 'minecraft:wax_on'],
  infernal_tide: ['minecraft:flame', 'minecraft:white_ash'],
  fae_hunt: ['minecraft:glow', 'minecraft:spore_blossom_air'],
  gale_front: ['minecraft:cloud', 'minecraft:small_gust'],
  rotfall: ['minecraft:warped_spore', 'minecraft:spore_blossom_air'],
  starfall: ['minecraft:end_rod', 'minecraft:firework'],
  twilight_eclipse: ['minecraft:witch', 'minecraft:portal'],
  echo_storm: ['minecraft:sculk_soul', 'minecraft:sculk_charge_pop'],
  void_rift: ['minecraft:reverse_portal', 'minecraft:dragon_breath'],
  solar_flare: ['minecraft:electric_spark', 'minecraft:scrape'],
}

var VYX_SURGE_COLOR_MAP = {
  PINK: VyxSurgeBarColor.PINK,
  BLUE: VyxSurgeBarColor.BLUE,
  RED: VyxSurgeBarColor.RED,
  GREEN: VyxSurgeBarColor.GREEN,
  YELLOW: VyxSurgeBarColor.YELLOW,
  PURPLE: VyxSurgeBarColor.PURPLE,
  WHITE: VyxSurgeBarColor.WHITE,
}

var VYX_SURGE_DIM_NAMES = {
  'minecraft:overworld': 'the Overworld',
  'minecraft:the_nether': 'the Nether',
  'minecraft:the_end': 'the End',
  'twilightforest:twilight_forest': 'the Twilight Forest',
  'aether:the_aether': 'the Aether',
  'undergarden:undergarden': 'the Undergarden',
  'eternal_starlight:starlight': 'Eternal Starlight',
  'deeperdarker:otherside': 'the Otherside',
  'stellaris:moon': 'the Moon',
  'stellaris:mars': 'Mars',
  'stellaris:venus': 'Venus',
  'stellaris:mercury': 'Mercury',
  'stellaris:jupiter': 'Jupiter',
  'ad_astra:moon': 'the Moon',
  'ad_astra:mars': 'Mars',
  'ad_astra:venus': 'Venus',
  'ad_astra:mercury': 'Mercury',
  'ad_astra:glacio': 'Glacio',
  'divinerpg:eden': 'Eden',
  'divinerpg:wildwood': 'the Wildwood',
  'divinerpg:apalachia': 'Apalachia',
  'divinerpg:skythern': 'Skythern',
  'divinerpg:mortum': 'Mortum',
}

function vyxGetSurgeMobsForDim(surge, dimId) {
  if (surge.mobsByDim && surge.mobsByDim[dimId] && surge.mobsByDim[dimId].length > 0) {
    return surge.mobsByDim[dimId]
  }
  return surge.mobs || []
}

function vyxGetSurgeMiniBossForDim(surge, dimId, allowRare) {
  if (allowRare && surge.rareMiniBosses && surge.rareMiniBosses.length > 0) {
    var chance = surge.rareMiniBossChance || 0.25
    if (Math.random() < chance) {
      return surge.rareMiniBosses[Math.floor(Math.random() * surge.rareMiniBosses.length)]
    }
  }
  if (surge.miniBossByDim && surge.miniBossByDim[dimId]) {
    return surge.miniBossByDim[dimId]
  }
  return surge.miniBoss || null
}

function vyxGetSurgeBonusDropsForDim(surge, dimId) {
  if (surge.bonusDropsByDim && surge.bonusDropsByDim[dimId] && surge.bonusDropsByDim[dimId].length > 0) {
    return surge.bonusDropsByDim[dimId]
  }
  return surge.bonusDrops || []
}

// =========================================================================
// RELOAD-SAFE BOSS BAR CLEANUP
// =========================================================================
function vyxSurgeRuntime() {
  if (!global.VYX_SURGE_RUNTIME) return { bar: null, barPlayers: {}, surgeKey: '', waveAnchors: [], lastMiniBossPos: null }
  if (!global.VYX_SURGE_RUNTIME.barPlayers) global.VYX_SURGE_RUNTIME.barPlayers = {}
  if (!global.VYX_SURGE_RUNTIME.waveAnchors) global.VYX_SURGE_RUNTIME.waveAnchors = []
  return global.VYX_SURGE_RUNTIME
}

function vyxClearSurgeBar() {
  var rt = vyxSurgeRuntime()
  if (rt.bar) {
    try {
      rt.bar.removeAllPlayers()
      rt.bar.setVisible(false)
    } catch (e) {
      vyxSurgeLogOnce('clear_bar', e)
    }
    rt.bar = null
  }
  rt.barPlayers = {}
  rt.surgeKey = ''
  rt.waveAnchors = []
  rt.lastMiniBossPos = null
}

function vyxSurgeNotifyWaypoints(server) {
  try {
    var ws = global.VYX_WAYPOINT_SYNC
    if (!ws) return
    if (typeof ws.broadcastSurges === 'function') {
      ws.broadcastSurges(server)
    } else if (typeof ws.broadcast === 'function') {
      ws.broadcast(server, 'surges')
    }
  } catch (e) {
    vyxSurgeLogOnce('waypoint_sync', e)
  }
}

function vyxSurgeNotifyAtmosphere(server, st, surge, targetPlayer) {
  try {
    var ah = global.VYX_ATMOSPHERE_HOOKS
    if (!ah) return
    var active = Boolean(st && st.active && surge)
    var payload = {
      surgeId: active ? String(st.surgeId || '') : '',
      dim: active ? String(st.dim || '') : '',
      active: active,
      color: (active && surge.color) ? String(surge.color) : '',
      tintRgb: (active && typeof surge.tintRgb === 'number') ? surge.tintRgb : 0,
      fogDensity: (active && typeof surge.fogDensity === 'number') ? surge.fogDensity : 0.0,
      bloodMoon: (active && st.surgeId === 'blood_moon') ? 1.0 : 0.0,
    }
    if (targetPlayer && typeof ah.sendToPlayer === 'function') {
      ah.sendToPlayer(targetPlayer, payload)
    } else if (typeof ah.broadcast === 'function') {
      ah.broadcast(server, payload)
    } else if (typeof ah.sync === 'function') {
      ah.sync(server, payload)
    }
  } catch (e) {
    vyxSurgeLogOnce('atmosphere_sync', e)
  }
}

function vyxSurgeGrantSkillsXp(player, surge) {
  if (!player || !surge) return
  if (VyxSurgeFakePlayer && player instanceof VyxSurgeFakePlayer) return
  try {
    var fallbackPath = surge.peaceful ? 'primordial' : (surge.id === 'starfall' ? 'archmage' : 'warrior')
    var xpAmt = 60 + Number(surge.tier || 1) * 35
    if (global.VYX_SKILLS_HOOKS && typeof global.VYX_SKILLS_HOOKS.grant === 'function') {
      global.VYX_SKILLS_HOOKS.grant(player, fallbackPath, xpAmt, 'dimensional_surge')
    } else if (typeof global.vyxGrantSkillXp === 'function') {
      global.vyxGrantSkillXp(player, fallbackPath, xpAmt, 'dimensional_surge')
    }
  } catch (e) {
    vyxSurgeLogOnce('skills_hook', e)
  }
}

function vyxSendSurgeTitle(server, player, titleText, titleColorHex, subtitleText, subtitleColorHex) {
  if (!server || !player || vyxIsOptedOut(player)) return
  if (VyxSurgeFakePlayer && player instanceof VyxSurgeFakePlayer) return
  try {
    var uname = String(player.username)
    server.runCommandSilent('title ' + uname + ' times 15 60 20')
    if (subtitleText) {
      server.runCommandSilent('title ' + uname + ' subtitle ' + JSON.stringify({ text: String(subtitleText), color: subtitleColorHex || '#D1D5DB', italic: true }))
    }
    server.runCommandSilent('title ' + uname + ' title ' + JSON.stringify({ text: String(titleText), color: titleColorHex || '#FFD166', bold: true }))
  } catch (e) {
    vyxSurgeLogOnce('surge_title', e)
  }
}

// Always clean up any stale bar left behind from before /reload
vyxClearSurgeBar()

// =========================================================================
// PERSISTENT STATE HELPERS
// =========================================================================
function vyxSurgeCfg() {
  return global.VYX_SURGE_CONFIG || {
    minCooldownTicks: 72000,
    maxCooldownTicks: 120000,
    durationTicks: 24000,
    warningBeforeEndTicks: 6000,
    firstWaveDelayTicks: 1200,
    minWaveIntervalTicks: 3600,
    tickInterval: 40,
    maxWorldSurgeMobs: 24,
    despawnNoPlayerSec: 60,
    despawnRange: 96,
    baseSafeRadius: 48,
    groupRadius: 48,
    activeWaveCheckRadius: 64,
    bossBarHideRadius: 56,
    bloodMoonChance: 0.05,
    bloodMoonGraceDays: 3,
    nightStart: 12500,
    nightEnd: 23000,
  }
}

function vyxRandomCooldown() {
  var cfg = vyxSurgeCfg()
  var span = Math.max(1, cfg.maxCooldownTicks - cfg.minCooldownTicks)
  return cfg.minCooldownTicks + Math.floor(Math.random() * span)
}

function vyxLoadState(server) {
  var sp = server.persistentData
  if (!sp.contains('vyx_surges')) {
    var init = {
      active: false,
      surgeId: '',
      dim: '',
      ticksLeft: 0,
      nextSurgeTicks: vyxRandomCooldown(),
      warned5m: false,
      warnedFinal: false,
      waveNum: 0,
      nextWaveIn: 0,
      rewarded: {},
      participants: {},
      minibossUuid: '',
      runId: '',
      lastNight: -1,
      bloodMoonDue: false,
    }
    vyxSaveState(server, init)
    return init
  }
  var tag = sp.getCompound('vyx_surges')
  var rewMap = {}
  var rewRaw = String(tag.getString('rewarded') || '')
  if (rewRaw.length > 0) {
    var rParts = rewRaw.split(',')
    for (var i = 0; i < rParts.length; i++) {
      if (rParts[i]) rewMap[rParts[i]] = true
    }
  }
  var partMap = {}
  var partRaw = String(tag.getString('participants') || '')
  if (partRaw.length > 0) {
    var pParts = partRaw.split(',')
    for (var j = 0; j < pParts.length; j++) {
      if (pParts[j]) partMap[pParts[j]] = true
    }
  }
  return {
    active: Boolean(tag.getBoolean('active')),
    surgeId: String(tag.getString('surge_id') || ''),
    dim: String(tag.getString('dim') || ''),
    ticksLeft: Number(tag.getInt('ticks_left') || 0),
    nextSurgeTicks: Number(tag.getInt('next_surge_ticks') || vyxRandomCooldown()),
    warned5m: Boolean(tag.getBoolean('warned_5m')),
    warnedFinal: Boolean(tag.getBoolean('warned_final')),
    waveNum: Number(tag.getInt('wave_num') || 0),
    nextWaveIn: Number(tag.getInt('next_wave_in') || 0),
    rewarded: rewMap,
    participants: partMap,
    minibossUuid: String(tag.getString('miniboss_uuid') || ''),
    runId: String(tag.getString('run_id') || ''),
    lastNight: tag.contains('last_night') ? Number(tag.getInt('last_night')) : -1,
    bloodMoonDue: Boolean(tag.getBoolean('blood_moon_due')),
  }
}

function vyxSaveState(server, st) {
  try {
    var sp = server.persistentData
    if (!sp.contains('vyx_surges')) {
      sp.put('vyx_surges', {})
    }
    var tag = sp.getCompound('vyx_surges')
    tag.putBoolean('active', Boolean(st.active))
    tag.putString('surge_id', String(st.surgeId || ''))
    tag.putString('surgeId', String(st.surgeId || ''))
    tag.putString('dim', String(st.dim || ''))
    tag.putInt('ticks_left', Math.max(0, Math.floor(st.ticksLeft || 0)))
    tag.putInt('ticksLeft', Math.max(0, Math.floor(st.ticksLeft || 0)))
    tag.putInt('next_surge_ticks', Math.max(0, Math.floor(st.nextSurgeTicks || 0)))
    tag.putBoolean('warned_5m', Boolean(st.warned5m))
    tag.putBoolean('warned_final', Boolean(st.warnedFinal))
    tag.putInt('wave_num', Math.max(0, Math.floor(st.waveNum || 0)))
    tag.putInt('waveNum', Math.max(0, Math.floor(st.waveNum || 0)))
    tag.putInt('next_wave_in', Math.max(0, Math.floor(st.nextWaveIn || 0)))
    tag.putString('rewarded', Object.keys(st.rewarded || {}).join(','))
    tag.putString('participants', Object.keys(st.participants || {}).join(','))
    tag.putString('miniboss_uuid', String(st.minibossUuid || ''))
    tag.putString('minibossUuid', String(st.minibossUuid || ''))
    tag.putString('run_id', String(st.runId || ''))
    tag.putInt('last_night', Math.floor(st.lastNight))
    tag.putBoolean('blood_moon_due', Boolean(st.bloodMoonDue))
    sp.put('vyx_surges', tag)
  } catch (e) {
    vyxSurgeLogOnce('save_state', e)
  }
}

// =========================================================================
// PLAYER HELPERS (OPT-OUT, VISITED DIMENSIONS, TIME FORMATTING)
// =========================================================================
function vyxGetOnlinePlayers(server) {
  var list = []
  try {
    var ps = server.players
    var n = typeof ps.size === 'function' ? Number(ps.size()) : ps.length
    for (var i = 0; i < n; i++) {
      var p = typeof ps.get === 'function' ? ps.get(i) : ps[i]
      if (p && !p.isRemoved()) list.push(p)
    }
  } catch (e) {
    vyxSurgeLogOnce('get_online_players', e)
  }
  return list
}

function vyxIsOptedOut(player) {
  try {
    return Boolean(player && player.persistentData && player.persistentData.getBoolean('vyx_surge_optout'))
  } catch (e) {
    vyxSurgeLogOnce('optout_check', e)
    return false
  }
}

function vyxSetOptOut(player, val) {
  if (!player || !player.persistentData) return
  player.persistentData.putBoolean('vyx_surge_optout', Boolean(val))
}

function vyxRecordVisitedDim(player) {
  if (!player || !player.level || !player.persistentData) return
  try {
    var dimId = String(player.level.dimension)
    if (!dimId) return
    var cur = String(player.persistentData.getString('vyx_visited_dims') || '')
    var arr = cur ? cur.split(',') : []
    if (arr.indexOf(dimId) < 0) {
      arr.push(dimId)
      player.persistentData.putString('vyx_visited_dims', arr.join(','))
    }
  } catch (e) {
    vyxSurgeLogOnce('record_visited_dim', e)
  }
}

function vyxGetVisitedDimsSet(players) {
  var set = {}
  for (var i = 0; i < players.length; i++) {
    var p = players[i]
    vyxRecordVisitedDim(p)
    try {
      var cur = String(p.persistentData.getString('vyx_visited_dims') || '')
      if (!cur) continue
      var parts = cur.split(',')
      for (var j = 0; j < parts.length; j++) {
        if (parts[j]) set[parts[j]] = true
      }
    } catch (e) { vyxSurgeLogOnce('visited_dims_read', e) }
  }
  return set
}

function vyxDimDisplayName(dimId) {
  return VYX_SURGE_DIM_NAMES[dimId] || dimId
}

function vyxFormatTime(ticks) {
  var totalSec = Math.max(0, Math.ceil(Number(ticks) / 20))
  var mins = Math.floor(totalSec / 60)
  var secs = totalSec % 60
  return mins + ':' + (secs < 10 ? '0' : '') + secs
}

function vyxGetLevelByDim(server, dimId) {
  try {
    var levels = server.getAllLevels()
    var it = levels.iterator()
    while (it.hasNext()) {
      var lvl = it.next()
      if (String(lvl.dimension) === String(dimId)) return lvl
    }
  } catch (e) {
    vyxSurgeLogOnce('get_level_' + dimId, e)
  }
  return null
}

// =========================================================================
// CHAT ANNOUNCEMENTS (WITH HOVER TEXT) & SOUND
// =========================================================================
function vyxBuildSurgeHover(surge, dimId) {
  var buffs = []
  for (var i = 0; i < surge.ambientEffects.length; i++) {
    buffs.push(surge.ambientEffects[i].label)
  }
  if (surge.feChargePerSec) {
    buffs.push('+' + surge.feChargePerSec + ' FE/s gear charging')
  }
  var lines = [
    surge.name + ' (Tier ' + surge.tier + ')',
    surge.description,
    'Dimension: ' + vyxDimDisplayName(dimId),
    'Ambient: ' + (buffs.length > 0 ? buffs.join(', ') : 'None'),
  ]
  if (surge.crossModLabel) {
    lines.push('Cross-Mod: ' + surge.crossModLabel)
  }
  if (surge.peaceful) {
    lines.push('Type: Peaceful Festival (no hostile waves)')
  } else {
    var mbHover = vyxGetSurgeMiniBossForDim(surge, dimId, false)
    lines.push('Waves: ' + surge.waves + ' | Final Boss: ' + (mbHover ? mbHover.name : 'Elite'))
  }
  lines.push('Use /vyxsurge off to opt out.')
  return Component.literal(lines.join('\n'))
}

function vyxAnnounceSurgeStart(server, surge, dimId) {
  var players = vyxGetOnlinePlayers(server)
  var hoverComp = vyxBuildSurgeHover(surge, dimId)
  var msg = Component.literal('[Dimensional Surge] ')
    .gold()
    .append(Component.literal(surge.name).yellow())
    .append(Component.literal(' has begun in ' + vyxDimDisplayName(dimId) + '! ').white())
    .append(Component.literal('[Details]').aqua())

  try {
    var hoverEvt = new VyxSurgeHoverEvent(VyxSurgeHoverAction.SHOW_TEXT, hoverComp)
    msg.setStyle(msg.getStyle().withHoverEvent(hoverEvt))
  } catch (he) {
    vyxSurgeLogOnce('hover_event', he)
  }

  var titleHex = VYX_SURGE_TITLE_COLORS[String(surge.color || 'RED').toUpperCase()] || '#FFD166'
  var subText = surge.subtitle || ('Active in ' + vyxDimDisplayName(dimId))
  for (var i = 0; i < players.length; i++) {
    var p = players[i]
    try {
      p.tell(msg)
      if (!vyxIsOptedOut(p)) {
        if (surge.sound) {
          server.runCommandSilent(
            'execute as ' + String(p.username) + ' at @s run playsound ' + surge.sound + ' master @s ~ ~ ~ 0.8 1.0'
          )
        }
        if (String(p.level.dimension) === String(dimId)) {
          vyxSendSurgeTitle(server, p, surge.name, titleHex, subText, '#E5E7EB')
        }
      }
    } catch (e) {
      vyxSurgeLogOnce('announce_start', e)
    }
  }
}

function vyxAnnounceSurgeWarning(server, surge, dimId) {
  var players = vyxGetOnlinePlayers(server)
  var msg = Component.literal('[Dimensional Surge] ')
    .gold()
    .append(Component.literal(surge.name).yellow())
    .append(Component.literal(' in ' + vyxDimDisplayName(dimId) + ' ends in 5 minutes!').white())
  for (var i = 0; i < players.length; i++) {
    try {
      players[i].tell(msg)
      if (!vyxIsOptedOut(players[i])) {
        server.runCommandSilent(
          'execute as ' + String(players[i].username) + ' at @s run playsound minecraft:block.bell.use master @s ~ ~ ~ 0.6 1.1'
        )
      }
    } catch (e) { vyxSurgeLogOnce('announce_warning', e) }
  }
}

function vyxAnnounceSurgeEnd(server, surge, dimId, stoppedByOp) {
  var players = vyxGetOnlinePlayers(server)
  var tail = stoppedByOp ? ' was ended by an operator.' : ' has subsided.'
  var msg = Component.literal('[Dimensional Surge] ')
    .gold()
    .append(Component.literal(surge.name).yellow())
    .append(Component.literal(' in ' + vyxDimDisplayName(dimId) + tail).gray())
  for (var i = 0; i < players.length; i++) {
    try {
      players[i].tell(msg)
      if (!vyxIsOptedOut(players[i])) {
        server.runCommandSilent(
          'execute as ' + String(players[i].username) + ' at @s run playsound minecraft:block.beacon.deactivate master @s ~ ~ ~ 0.6 1.0'
        )
      }
    } catch (e) { vyxSurgeLogOnce('announce_end', e) }
  }
}

// =========================================================================
// BASE SAFETY CHECKS (FTB CHUNKS, MINECOLONIES, PLAYER BEDS)
// =========================================================================
function vyxIsInClaimedChunk(level, x, y, z) {
  if (!VyxSurgeFTBChunksAPI || !VyxSurgeChunkDimPos) return false
  try {
    var api = VyxSurgeFTBChunksAPI.api()
    if (!api || !api.isManagerLoaded()) return false
    var mgr = api.getManager()
    if (!mgr) return false
    var bp = new VyxSurgeBlockPos(Math.floor(x), Math.floor(y), Math.floor(z))
    var cdp = new VyxSurgeChunkDimPos(level, bp)
    return mgr.getChunk(cdp) != null
  } catch (e) {
    vyxSurgeLogOnce('ftb_claim_check', e)
    return false
  }
}

function vyxIsInColony(level, x, y, z) {
  if (!VyxSurgeColonyManager) return false
  try {
    var mgr = VyxSurgeColonyManager.getInstance()
    if (!mgr) return false
    var bp = new VyxSurgeBlockPos(Math.floor(x), Math.floor(y), Math.floor(z))
    return Boolean(mgr.isCoordinateInAnyColony(level, bp))
  } catch (e) {
    vyxSurgeLogOnce('colony_check', e)
    return false
  }
}

function vyxIsNearPlayerBed(server, level, x, y, z) {
  var dimId = String(level.dimension)
  var r = vyxSurgeCfg().baseSafeRadius
  var rSq = r * r
  var players = vyxGetOnlinePlayers(server)
  for (var i = 0; i < players.length; i++) {
    var p = players[i]
    try {
      var rPos = p.getRespawnPosition()
      if (!rPos) continue
      var rDim = p.getRespawnDimension()
      if (!rDim || String(rDim.location()) !== dimId) continue
      var dx = x - Number(rPos.getX())
      var dy = y - Number(rPos.getY())
      var dz = z - Number(rPos.getZ())
      if (dx * dx + dy * dy + dz * dz <= rSq) return true
    } catch (e) {
      vyxSurgeLogOnce('bed_check', e)
    }
  }
  return false
}

function vyxIsProtectedPosition(server, level, x, y, z) {
  if (vyxIsInClaimedChunk(level, x, y, z)) return 'claimed_chunk'
  if (vyxIsInColony(level, x, y, z)) return 'minecolonies'
  if (vyxIsNearPlayerBed(server, level, x, y, z)) return 'near_bed'
  return null
}

// =========================================================================
// BOSS BAR MANAGEMENT (HIDDEN WHEN NEARBY BOSS BAR IS ACTIVE)
// =========================================================================
function vyxPlayerHasNearbyBossBar(player) {
  var pUuid = String(player.uuid)
  // 1. Check Vyx custom/non-native boss bars from vyx_boss_bars.js
  try {
    var host = global.VYX_BOSS_TIER_STATS
    if (host && host._vyxBossBarStore && host._vyxBossBarStore.entries) {
      var entries = host._vyxBossBarStore.entries
      var keys = Object.keys(entries)
      for (var i = 0; i < keys.length; i++) {
        var rec = entries[keys[i]]
        if (rec && rec.players && rec.players[pUuid]) return true
      }
    }
  } catch (e) { vyxSurgeLogOnce('custom_bossbar_check', e) }

  // 2. Check nearby native bosses or Ascendants within bossBarHideRadius
  try {
    var r = vyxSurgeCfg().bossBarHideRadius
    var px = Number(player.x), py = Number(player.y), pz = Number(player.z)
    var box = new VyxSurgeAABB(px - r, py - r, pz - r, px + r, py + r, pz + r)
    var nearby = player.level.getEntitiesOfClass(VyxSurgeLivingEntity, box)
    var n = Number(nearby.size())
    for (var j = 0; j < n; j++) {
      var ent = nearby.get(j)
      if (!ent || !ent.isAlive() || ent === player) continue
      if (ent.persistentData && ent.persistentData.getBoolean('vyx_ascendant')) return true
      if (global.VYX_BOSSES && global.VYX_BOSSES[String(ent.type)]) {
        var bDef = global.VYX_BOSSES[String(ent.type)]
        if (bDef.native || !bDef.mini) return true
        // For mini-bosses, hide only if actively targeting someone
        try {
          if (vyxTargetOf(ent)) return true
        } catch (te) { vyxSurgeLogOnce('mini_boss_target_check', te) }
      }
    }
  } catch (e) {
    vyxSurgeLogOnce('nearby_boss_check', e)
  }
  return false
}

function vyxUpdateSurgeBar(server, st, surge) {
  var rt = vyxSurgeRuntime()
  if (!st.active || !surge) {
    vyxClearSurgeBar()
    return
  }

  var titleStr = surge.name + ' — ' + vyxFormatTime(st.ticksLeft)
  var color = VYX_SURGE_COLOR_MAP[String(surge.color || 'RED').toUpperCase()] || VyxSurgeBarColor.RED
  var key = surge.id + '@' + st.dim

  if (!rt.bar || rt.surgeKey !== key) {
    vyxClearSurgeBar()
    try {
      rt.bar = new VyxSurgeBossEvent(Component.literal(titleStr), color, VyxSurgeBarOverlay.PROGRESS)
      rt.bar.setVisible(true)
      rt.surgeKey = key
    } catch (e) {
      vyxSurgeLogOnce('create_bar', e)
      return
    }
  } else {
    try {
      rt.bar.setName(Component.literal(titleStr))
    } catch (e) { vyxSurgeLogOnce('bar_set_name', e) }
  }

  var cfg = vyxSurgeCfg()
  var dur = Math.max(1, surge.nightOnly ? (cfg.nightEnd - cfg.nightStart) : cfg.durationTicks)
  var prog = Math.max(0.0, Math.min(1.0, Number(st.ticksLeft) / dur))
  try {
    rt.bar.setProgress(prog)
  } catch (e) { vyxSurgeLogOnce('bar_set_progress', e) }

  var desired = {}
  var players = vyxGetOnlinePlayers(server)
  for (var i = 0; i < players.length; i++) {
    var p = players[i]
    if (!p.isAlive() || vyxIsOptedOut(p)) continue
    if (String(p.level.dimension) !== st.dim) continue
    if (vyxPlayerHasNearbyBossBar(p)) continue
    desired[String(p.uuid)] = p
  }

  var curIds = Object.keys(rt.barPlayers)
  for (var c = 0; c < curIds.length; c++) {
    var cid = curIds[c]
    if (!desired[cid]) {
      try { rt.bar.removePlayer(rt.barPlayers[cid]) } catch (e) { vyxSurgeLogOnce('bar_remove_player', e) }
      delete rt.barPlayers[cid]
    }
  }

  var desIds = Object.keys(desired)
  for (var d = 0; d < desIds.length; d++) {
    var did = desIds[d]
    // A respawned player is a new object with the same UUID and needs the bar sent again.
    if (rt.barPlayers[did] !== desired[did]) {
      try {
        if (rt.barPlayers[did]) rt.bar.removePlayer(rt.barPlayers[did])
        rt.bar.addPlayer(desired[did])
        rt.barPlayers[did] = desired[did]
      } catch (e) { vyxSurgeLogOnce('bar_add_player', e) }
    }
  }
}

// =========================================================================
// SURGE MOB TRACKING, SPAWNING (FINALIZESPAWN), CAPS & CLEANUP
// =========================================================================
function vyxGetWorldSurgeMobs(server, onlyDim) {
  var list = []
  try {
    var levels = server.getAllLevels()
    var it = levels.iterator()
    while (it.hasNext()) {
      var lvl = it.next()
      if (onlyDim && String(lvl.dimension) !== onlyDim) continue
      var entIt = lvl.getAllEntities().iterator()
      while (entIt.hasNext()) {
        var e = entIt.next()
        if (!e || !e.isAlive() || e.isRemoved()) continue
        if (e.persistentData && e.persistentData.getBoolean('vyx_surge_mob')) {
          list.push(e)
        }
      }
    }
  } catch (e) {
    vyxSurgeLogOnce('list_surge_mobs', e)
  }
  return list
}

function vyxCleanupAllSurgeMobs(server) {
  var mobs = vyxGetWorldSurgeMobs(server)
  var removed = 0
  for (var i = 0; i < mobs.length; i++) {
    try {
      mobs[i].discard()
      removed++
    } catch (e) { vyxSurgeLogOnce('cleanup_discard', e) }
  }
  return removed
}

function vyxFindSafeSpawnPos(server, level, cx, cy, cz, minDist, maxDist) {
  var minY = level.getMinBuildHeight ? Number(level.getMinBuildHeight()) + 1 : -63
  var maxY = level.getMaxBuildHeight ? Number(level.getMaxBuildHeight()) - 4 : 310

  for (var attempt = 0; attempt < 14; attempt++) {
    var ang = Math.random() * Math.PI * 2
    var dist = minDist + Math.random() * Math.max(1, maxDist - minDist)
    var tx = Math.floor(cx + Math.cos(ang) * dist)
    var tz = Math.floor(cz + Math.sin(ang) * dist)

    // Search vertically near cy for a 2-block-high open spot on solid ground
    var baseY = Math.max(minY, Math.min(maxY, Math.floor(cy)))
    for (var dy = 0; dy <= 10; dy++) {
      var candYs = dy === 0 ? [baseY] : [baseY + dy, baseY - dy]
      for (var k = 0; k < candYs.length; k++) {
        var ty = candYs[k]
        if (ty < minY || ty > maxY) continue
        try {
          var bBelow = level.getBlock(tx, ty - 1, tz)
          var bFeet = level.getBlock(tx, ty, tz)
          var bHead = level.getBlock(tx, ty + 1, tz)
          var solidBelow = bBelow.blockState && bBelow.blockState.blocksMotion()
          var feetOpen = !bFeet.blockState || !bFeet.blockState.blocksMotion()
          var headOpen = !bHead.blockState || !bHead.blockState.blocksMotion()
          var feetId = String(bFeet.id)
          if (solidBelow && feetOpen && headOpen && feetId !== 'minecraft:lava' && feetId !== 'minecraft:fire') {
            if (!vyxIsProtectedPosition(server, level, tx + 0.5, ty, tz + 0.5)) {
              return { x: tx + 0.5, y: ty, z: tz + 0.5 }
            }
          }
        } catch (e) { vyxSurgeLogOnce('spawn_pos_block', e) }
      }
    }
  }
  return null
}

function vyxSpawnSurgeMob(server, level, mobId, pos, surge, waveNum, isMiniBoss, runId) {
  try {
    var entity = level.createEntity(mobId)
    if (!entity) {
      vyxSurgeLogOnce('create_mob_' + mobId, 'createEntity returned null')
      return null
    }
    entity.setPosition(pos.x, pos.y, pos.z)

    // Run /summon-equivalent finalizeSpawn so mod stats/equipment initialize properly
    try {
      if (typeof entity.finalizeSpawn === 'function') {
        var bp = new VyxSurgeBlockPos(Math.floor(pos.x), Math.floor(pos.y), Math.floor(pos.z))
        entity.finalizeSpawn(level, level.getCurrentDifficultyAt(bp), VyxSurgeMobSpawnType.EVENT, null)
      }
    } catch (fe) {
      vyxSurgeLogOnce('finalize_spawn_' + mobId, fe)
    }

    var pd = entity.persistentData
    pd.putBoolean('vyx_surge_mob', true)
    pd.putString('vyx_surge_id', surge.id)
    pd.putString('vyx_surge_run', runId || vyxLoadState(server).runId)
    pd.putInt('vyx_surge_wave', waveNum)
    pd.putInt('vyx_surge_no_player', 0)

    var mbDef = (isMiniBoss && typeof isMiniBoss === 'object')
      ? isMiniBoss
      : (isMiniBoss ? surge.miniBoss : null)
    if (mbDef) {
      pd.putBoolean('vyx_surge_miniboss', true)
      if (mbDef.name) {
        entity.setCustomName(Component.literal(mbDef.name))
        entity.setCustomNameVisible(true)
      }
      if (mbDef.elite && entity.isLiving()) {
        // Scaled elite (not in global.VYX_BOSSES): boost stats to fit dimension tier
        pd.putBoolean('vyx_dungeon_scaled', true) // vyx_dungeon_difficulty.js must not scale it again
        var hpAttr = entity.getAttribute('minecraft:generic.max_health')
        if (hpAttr && mbDef.hpMult) {
          var newHp = Math.min(1024.0, Number(hpAttr.getBaseValue()) * mbDef.hpMult)
          hpAttr.setBaseValue(newHp)
          entity.setHealth(newHp)
        }
        var dmgAttr = entity.getAttribute('minecraft:generic.attack_damage')
        if (dmgAttr && mbDef.dmgMult) {
          dmgAttr.setBaseValue(Number(dmgAttr.getBaseValue()) * mbDef.dmgMult)
        }
        var armAttr = entity.getAttribute('minecraft:generic.armor')
        if (armAttr && mbDef.armorAdd) {
          armAttr.setBaseValue(Number(armAttr.getBaseValue()) + mbDef.armorAdd)
        }
        var scAttr = entity.getAttribute('minecraft:generic.scale')
        if (scAttr && mbDef.scale) {
          scAttr.setBaseValue(mbDef.scale)
        }
        entity.potionEffects.add('minecraft:glowing', 24000, 0, false, false)
      }
    }

    entity.spawn()
    return entity
  } catch (e) {
    vyxSurgeLogOnce('spawn_mob_' + mobId, e)
    return null
  }
}

function vyxGroupPlayers(players, radius) {
  var groups = []
  var rSq = radius * radius
  var used = {}
  for (var i = 0; i < players.length; i++) {
    if (used[i]) continue
    used[i] = true
    var grp = [players[i]]
    for (var j = i + 1; j < players.length; j++) {
      if (used[j]) continue
      var dx = Number(players[i].x) - Number(players[j].x)
      var dy = Number(players[i].y) - Number(players[j].y)
      var dz = Number(players[i].z) - Number(players[j].z)
      if (dx * dx + dy * dy + dz * dz <= rSq) {
        used[j] = true
        grp.push(players[j])
      }
    }
    groups.push(grp)
  }
  return groups
}

function vyxHasActiveWaveNear(mobs, levelDim, x, y, z, radius) {
  var rSq = radius * radius
  for (var i = 0; i < mobs.length; i++) {
    var m = mobs[i]
    if (String(m.level.dimension) !== levelDim) continue
    var dx = Number(m.x) - x
    var dy = Number(m.y) - y
    var dz = Number(m.z) - z
    if (dx * dx + dy * dy + dz * dz <= rSq) return true
  }
  return false
}

function vyxSpawnWaveForAnchor(server, level, anchorX, anchorY, anchorZ, extraPlayers, st, surge, waveNum) {
  var cfg = vyxSurgeCfg()
  // Only this surge's dimension can hold its mobs, so count there instead of scanning every loaded level.
  var existingMobs = vyxGetWorldSurgeMobs(server, String(level.dimension))
  if (existingMobs.length >= cfg.maxWorldSurgeMobs) {
    return { spawned: 0, reason: 'world_cap' }
  }
  var prot = vyxIsProtectedPosition(server, level, anchorX, anchorY, anchorZ)
  if (prot) {
    return { spawned: 0, reason: prot }
  }
  if (vyxHasActiveWaveNear(existingMobs, String(level.dimension), anchorX, anchorY, anchorZ, cfg.activeWaveCheckRadius)) {
    return { spawned: 0, reason: 'active_wave_present' }
  }

  var dimId = String(level.dimension)
  var mobPool = vyxGetSurgeMobsForDim(surge, dimId)
  if (mobPool.length === 0) {
    return { spawned: 0, reason: 'no_mobs' }
  }

  var isFinal = waveNum >= surge.waves
  var miniBossDef = isFinal ? vyxGetSurgeMiniBossForDim(surge, dimId, true) : null
  var baseCount = 5 + Math.floor(Math.random() * 4) // 5-8 mobs
  var desiredCount = baseCount + Math.max(0, extraPlayers)
  var room = cfg.maxWorldSurgeMobs - existingMobs.length
  var miniReserve = miniBossDef ? 1 : 0
  var mobCount = Math.max(0, Math.min(desiredCount, room - miniReserve))

  var spawnedIds = []
  var miniBossEnt = null

  for (var i = 0; i < mobCount; i++) {
    var mobId = mobPool[Math.floor(Math.random() * mobPool.length)]
    var pos = vyxFindSafeSpawnPos(server, level, anchorX, anchorY, anchorZ, 12, 26)
    if (!pos) continue
    var ent = vyxSpawnSurgeMob(server, level, mobId, pos, surge, waveNum, false, st.runId)
    if (ent) spawnedIds.push(mobId)
  }

  if (isFinal && miniBossDef && (existingMobs.length + spawnedIds.length) < cfg.maxWorldSurgeMobs) {
    var bossPos = vyxFindSafeSpawnPos(server, level, anchorX, anchorY, anchorZ, 14, 24)
    if (bossPos) {
      miniBossEnt = vyxSpawnSurgeMob(server, level, miniBossDef.id, bossPos, surge, waveNum, miniBossDef, st.runId)
      if (miniBossEnt) {
        st.minibossUuid = String(miniBossEnt.uuid)
        spawnedIds.push(miniBossDef.id)
      }
    }
  }

  if (spawnedIds.length > 0) {
    var rt = vyxSurgeRuntime()
    if (!rt.waveAnchors) rt.waveAnchors = []
    var anchorId = 'wave_' + waveNum + '_' + Math.floor(anchorX) + '_' + Math.floor(anchorZ)
    var nowMs = Date.now()
    var replaced = false
    for (var wa = 0; wa < rt.waveAnchors.length; wa++) {
      if (rt.waveAnchors[wa].id === anchorId) {
        rt.waveAnchors[wa].wave = waveNum
        rt.waveAnchors[wa].expiresAt = nowMs + 180000
        replaced = true
        break
      }
    }
    if (!replaced) {
      if (rt.waveAnchors.length >= 16) rt.waveAnchors.shift()
      rt.waveAnchors.push({
        id: anchorId,
        dim: dimId,
        x: Math.floor(anchorX),
        y: Math.floor(anchorY),
        z: Math.floor(anchorZ),
        wave: waveNum,
        totalWaves: surge.waves,
        expiresAt: nowMs + 180000,
      })
    }
  }

  return {
    spawned: spawnedIds.length,
    mobs: spawnedIds,
    miniBoss: miniBossEnt ? String(miniBossEnt.uuid) : null,
    miniBossName: (miniBossEnt && miniBossDef && miniBossDef.name) ? miniBossDef.name : null,
    reason: spawnedIds.length > 0 ? 'ok' : 'no_spawn_pos',
  }
}

function vyxTrySpawnWaves(server, st, surge) {
  if (surge.peaceful || !surge.mobs || surge.mobs.length === 0) return false
  if (st.waveNum >= surge.waves) return false

  var level = vyxGetLevelByDim(server, st.dim)
  if (!level) return false

  var online = vyxGetOnlinePlayers(server)
  var eligible = []
  for (var i = 0; i < online.length; i++) {
    var p = online[i]
    if (!p.isAlive() || p.isSpectator() || p.isCreative() || vyxIsOptedOut(p)) continue
    if (String(p.level.dimension) !== st.dim) continue
    if (vyxIsProtectedPosition(server, level, Number(p.x), Number(p.y), Number(p.z))) continue
    eligible.push(p)
  }
  if (eligible.length === 0) return false

  var groups = vyxGroupPlayers(eligible, vyxSurgeCfg().groupRadius)
  var nextWave = st.waveNum + 1
  var anySpawned = false

  for (var g = 0; g < groups.length; g++) {
    var grp = groups[g]
    var lead = grp[0]
    var res = vyxSpawnWaveForAnchor(
      server, level,
      Number(lead.x), Number(lead.y), Number(lead.z),
      grp.length - 1,
      st, surge, nextWave
    )
    if (res.spawned > 0) {
      anySpawned = true
      var fallbackMb = vyxGetSurgeMiniBossForDim(surge, st.dim, false)
      var bossLabel = res.miniBossName || (fallbackMb ? fallbackMb.name : 'Elite')
      var label = nextWave >= surge.waves
        ? ('Final Wave (' + nextWave + '/' + surge.waves + ') — ' + bossLabel + ' has arrived!')
        : ('Wave ' + nextWave + '/' + surge.waves + ' approaches!')
      var titleHex = VYX_SURGE_TITLE_COLORS[String(surge.color || 'RED').toUpperCase()] || '#EF4444'
      for (var k = 0; k < grp.length; k++) {
        try {
          grp[k].tell(Component.literal('[' + surge.name + '] ').gold().append(Component.literal(label).red()))
          if (nextWave >= surge.waves) {
            vyxSendSurgeTitle(server, grp[k], 'Final Wave!', titleHex, bossLabel + ' has arrived!', '#FCA5A5')
          }
          if (surge.id === 'blood_moon') {
            server.runCommandSilent('execute as ' + String(grp[k].username) + ' at @s run playsound minecraft:entity.wolf.howl master @s ~ ~ ~ 0.65 0.85')
          }
        } catch (e) { vyxSurgeLogOnce('wave_message', e) }
      }
    }
  }

  if (anySpawned) {
    st.waveNum = nextWave
    st.nextWaveIn = vyxSurgeCfg().minWaveIntervalTicks
    vyxSaveState(server, st)
    vyxSurgeNotifyWaypoints(server)
  }
  return anySpawned
}

// =========================================================================
// AMBIENT EFFECTS, PARTICLES, FE CHARGING & LIVE CROSS-MOD SURGE HOOKS
// =========================================================================
var vyxSurgeCrossModSeq = 0

function vyxSurgeCheckKillCd(player, key, cdMs) {
  var k = String(player.uuid) + '|' + key
  var now = Date.now()
  var ready = vyxSurgeKillCds.get(k) || 0
  if (now < ready) return false
  if (vyxSurgeKillCds.size > 512) {
    vyxSurgeKillCds.forEach(function (t, id) {
      if (now >= t) vyxSurgeKillCds.delete(id)
    })
  }
  vyxSurgeKillCds.set(k, now + cdMs)
  return true
}

function vyxSurgePlayerHasMod(player, modSet) {
  try {
    var inv = player.inventory
    if (inv) {
      var sz = Number(inv.getContainerSize())
      for (var i = 0; i < sz; i++) {
        var st = inv.getItem(i)
        if (!st || st.isEmpty()) continue
        var sid = String(st.id)
        var c = sid.indexOf(':')
        if (c > 0 && modSet[sid.substring(0, c)]) return true
      }
    }
  } catch (e) { vyxSurgeLogOnce('player_has_mod', e) }
  return false
}

function vyxSurgeRemoveEffects(player, effectIds) {
  if (!player || !VyxSurgeRL || !VyxSurgeBuiltInReg) return
  for (var i = 0; i < effectIds.length; i++) {
    try {
      var rl = VyxSurgeRL.tryParse(effectIds[i])
      if (!rl) continue
      var holder = VyxSurgeBuiltInReg.MOB_EFFECT.getHolder(rl)
      if (holder && holder.isPresent()) player.removeEffect(holder.get())
    } catch (e) { vyxSurgeLogOnce('remove_eff_' + effectIds[i], e) }
  }
}

function vyxEmitSurgeParticles(level, player, surge) {
  var pIds = VYX_SURGE_PARTICLES[surge.id]
  if (!pIds || pIds.length === 0 || !level || !player) return
  try {
    var px = Number(player.x)
    var py = Number(player.y) + 2.5
    var pz = Number(player.z)
    var primary = pIds[0]
    var secondary = pIds.length > 1 ? pIds[1] : null
    level.spawnParticles(primary, true, px, py, pz, 8.0, 3.5, 8.0, 8, 0.02)
    if (secondary) {
      level.spawnParticles(secondary, true, px, py + 1.0, pz, 8.0, 3.0, 8.0, 4, 0.03)
    }
  } catch (e) {
    vyxSurgeLogOnce('surge_particles_' + surge.id, e)
  }
}

function vyxSurgeRefillOxygen(player, amountMb) {
  if (!player || amountMb <= 0 || !VyxSurgeRL || !VyxSurgeBuiltInReg) return
  try {
    var aaO2 = VyxSurgeBuiltInReg.FLUID.get(VyxSurgeRL.fromNamespaceAndPath('ad_astra', 'oxygen'))
    var stO2 = VyxSurgeBuiltInReg.FLUID.get(VyxSurgeRL.fromNamespaceAndPath('stellaris', 'oxygen'))
    var remaining = amountMb
    var fillOne = function (stack) {
      if (remaining <= 0 || !stack || stack.isEmpty() || Number(stack.getCount()) !== 1) return
      var sid = String(stack.id)
      var isAA = sid.indexOf('ad_astra:') === 0
      var isST = sid.indexOf('stellaris:') === 0
      if (!isAA && !isST) return
      if (sid.indexOf('space_suit') < 0 && sid.indexOf('jet_suit') < 0 && sid.indexOf('oxygen_tank') < 0) return
      var fluid = isST ? stO2 : aaO2
      if (!fluid) return
      var filled = 0
      if (VyxSurgeFluidCap && VyxSurgeFluidStack && VyxSurgeFluidExec) {
        try {
          var fcap = stack.getCapability(VyxSurgeFluidCap)
          if (fcap) filled = Number(fcap.fill(new VyxSurgeFluidStack(fluid, remaining), VyxSurgeFluidExec))
        } catch (ce) { vyxSurgeLogOnce('surge_o2_cap', ce) }
      }
      if (filled <= 0 && isST && VyxSurgeArchFluidStack) {
        try {
          var item = stack.getItem()
          if (item && typeof item.getFluidTank === 'function') {
            var tank = item.getFluidTank(stack)
            if (tank) filled = Number(tank.fill(VyxSurgeArchFluidStack.create(fluid, remaining), false))
          }
        } catch (te) { vyxSurgeLogOnce('surge_o2_stellaris', te) }
      }
      if (filled > 0) remaining -= filled
    }
    var armor = player.armorSlots
    if (armor) {
      var ait = armor.iterator()
      while (ait.hasNext() && remaining > 0) fillOne(ait.next())
    }
    var inv = player.inventory
    if (inv) {
      var sz = Number(inv.getContainerSize())
      for (var i = 0; i < sz && remaining > 0; i++) fillOne(inv.getItem(i))
    }
  } catch (e) {
    vyxSurgeLogOnce('surge_refill_o2', e)
  }
}

function vyxSurgeRefillPncArmor(player, amountMl) {
  if (!player || amountMl <= 0 || !VyxSurgeAirCap) return
  try {
    var armor = player.armorSlots
    if (!armor) return
    var ait = armor.iterator()
    while (ait.hasNext()) {
      var st = ait.next()
      if (!st || st.isEmpty() || Number(st.getCount()) !== 1) continue
      if (String(st.id).indexOf('pneumaticcraft:') !== 0) continue
      var air = st.getCapability(VyxSurgeAirCap)
      if (!air) continue
      var room = Math.floor((Number(air.maxPressure()) - Number(air.getPressure())) * Number(air.getVolume()))
      var add = Math.min(room, amountMl)
      if (add > 0) air.addAir(add)
    }
  } catch (e) {
    vyxSurgeLogOnce('surge_pnc_air', e)
  }
}

function vyxSurgeRefillBacktanks(player, addSec) {
  if (!player || addSec <= 0 || !VyxSurgeBacktankUtil || !VyxSurgeBacktankAirComp || !VyxSurgeJavaInt) return
  try {
    var stacks = []
    var addU = function (st) {
      if (!st || st.isEmpty()) return
      for (var u = 0; u < stacks.length; u++) { if (stacks[u] === st) return }
      stacks.push(st)
    }
    var worn = VyxSurgeBacktankUtil.getAllWithAir(player)
    if (worn) {
      for (var w = 0; w < worn.size(); w++) addU(worn.get(w))
    }
    if (VyxSurgeSubDivingSuit) {
      var sub = VyxSurgeSubDivingSuit.carriedBacktanks(player)
      if (sub) {
        for (var s = 0; s < sub.size(); s++) addU(sub.get(s))
      }
    }
    var budget = addSec
    for (var i = 0; i < stacks.length && budget > 0; i++) {
      var bt = stacks[i]
      var maxA = Number(VyxSurgeBacktankUtil.maxAir(bt))
      var curA = Number(VyxSurgeBacktankUtil.getAir(bt))
      if (maxA > curA) {
        var inc = Math.min(maxA - curA, budget)
        bt.set(VyxSurgeBacktankAirComp, VyxSurgeJavaInt.valueOf(curA + inc))
        budget -= inc
      }
    }
  } catch (e) {
    vyxSurgeLogOnce('surge_backtank_air', e)
  }
}

function vyxApplyCrossModSurgeTick(server, st, surge, intervalTicks, tickSeq) {
  var players = vyxGetOnlinePlayers(server)
  var level = vyxGetLevelByDim(server, st.dim)
  var isEvery10s = (tickSeq % 5 === 0)
  var isEvery20s = (tickSeq % 10 === 0)
  var isEvery4s = (tickSeq % 2 === 0)
  var stepSec = Math.max(1, intervalTicks / 20)

  // Colony Festival living colony buffs (every 10s, capped particles, zero griefing)
  if (surge.colonyFestivalBuffs && isEvery10s && VyxSurgeColonyManager && level) {
    try {
      var mgr = VyxSurgeColonyManager.getInstance()
      if (mgr) {
        var optedOwners = {}
        var hasOptedIn = false
        for (var op = 0; op < players.length; op++) {
          var pl = players[op]
          if (!pl.isAlive() || pl.isSpectator() || vyxIsOptedOut(pl)) continue
          if (String(pl.level.dimension) !== st.dim) continue
          optedOwners[String(pl.uuid)] = pl
          hasOptedIn = true
        }
        if (hasOptedIn) {
          var cols = mgr.getAllColonies()
          var particleBudget = 12
          for (var ci = 0; ci < cols.size(); ci++) {
            var col = cols.get(ci)
            if (!col) continue
            var colDim = col.getDimension()
            if (!colDim || String(colDim.location()) !== st.dim) continue
            var perms = col.getPermissions()
            var ownerStr = (perms && perms.getOwner()) ? String(perms.getOwner()) : ''
            var eligibleCol = Boolean(ownerStr && optedOwners[ownerStr])
            if (!eligibleCol && perms) {
              var oKeys = Object.keys(optedOwners)
              for (var ok = 0; ok < oKeys.length; ok++) {
                if (perms.isColonyMember(optedOwners[oKeys[ok]])) {
                  eligibleCol = true
                  break
                }
              }
            }
            if (!eligibleCol) continue
            var cits = col.getCitizenManager().getCitizens()
            for (var cj = 0; cj < cits.size(); cj++) {
              var cit = cits.get(cj)
              if (!cit) continue
              cit.setSaturation(20.0)
              var entOpt = cit.getEntity()
              if (entOpt && entOpt.isPresent()) {
                var ent = entOpt.get()
                if (ent && ent.isAlive()) {
                  ent.heal(2.0)
                  ent.potionEffects.add('minecraft:speed', 240, 0, true, false)
                  ent.potionEffects.add('minecraft:regeneration', 240, 0, true, false)
                  var job = cit.getJob()
                  if (job) {
                    var jName = String(job.getClass().getSimpleName())
                    if (jName.indexOf('Guard') >= 0 || jName.indexOf('Knight') >= 0 || jName.indexOf('Ranger') >= 0 || jName.indexOf('Druid') >= 0) {
                      ent.potionEffects.add('minecraft:resistance', 240, 0, true, false)
                      ent.potionEffects.add('minecraft:strength', 240, 0, true, false)
                    }
                  }
                  if (particleBudget > 0 && Math.random() < 0.25) {
                    level.spawnParticles('minecraft:happy_villager', true, Number(ent.x), Number(ent.y) + 1.4, Number(ent.z), 0.3, 0.3, 0.3, 2, 0.02)
                    particleBudget--
                  }
                }
              }
            }
          }
        }
      }
    } catch (ce) {
      vyxSurgeLogOnce('colony_festival_tick', ce)
    }
  }

  for (var i = 0; i < players.length; i++) {
    var p = players[i]
    if (!p.isAlive() || p.isSpectator() || vyxIsOptedOut(p)) continue
    if (String(p.level.dimension) !== st.dim) continue
    var isFake = Boolean(VyxSurgeFakePlayer && p instanceof VyxSurgeFakePlayer)

    // Ambient environmental particles around opted-in players
    if (level && !isFake) {
      vyxEmitSurgeParticles(level, p, surge)
    }

    // Blood Moon: Vampire & Werewolf empowerment
    if (surge.bloodMoonCrossMod && !isFake) {
      if (VyxSurgeVampire && VyxSurgeDrinkCtx) {
        try {
          var vamp = VyxSurgeVampire.get(p)
          if (vamp && Number(vamp.getLevel()) > 0) {
            p.potionEffects.add('minecraft:strength', 100, 0, true, false)
            if (isEvery10s) vamp.drinkBlood(1, 0.5, false, VyxSurgeDrinkCtx.none())
          }
        } catch (ve) { vyxSurgeLogOnce('bm_vamp_tick', ve) }
      }
      if (VyxSurgeWerewolf) {
        try {
          var ww = VyxSurgeWerewolf.get(p)
          if (ww && Number(ww.getLevel()) > 0) {
            p.potionEffects.add('minecraft:strength', 100, 0, true, false)
            p.potionEffects.add('minecraft:jump_boost', 100, 0, true, false)
          }
        } catch (we) { vyxSurgeLogOnce('bm_ww_tick', we) }
      }
    }

    // Starfall: Iron's Spellbooks passive mana + Astral open-sky Perk XP + Silent Gear open-sky repair
    if (surge.starfallCrossMod && !isFake) {
      if (surge.ironsManaPctPerSec && VyxSurgeIronsMagic) {
        try {
          var imd = VyxSurgeIronsMagic.getPlayerMagicData(p)
          if (imd) {
            var imaxAttr = p.getAttribute('irons_spellbooks:max_mana')
            var imax = imaxAttr ? Number(imaxAttr.getValue()) : 100
            var icur = Number(imd.getMana())
            if (icur < imax) {
              var iAdd = Math.min(imax - icur, Math.max(1, Math.round(imax * (surge.ironsManaPctPerSec / 100.0) * stepSec)))
              imd.setMana(icur + iAdd)
              if (VyxSurgePacketDist && VyxSurgeSyncMana) {
                try { VyxSurgePacketDist.sendToPlayer(p, new VyxSurgeSyncMana(imd)) } catch (se) { vyxSurgeLogOnce('sf_irons_sync', se) }
              }
            }
          }
        } catch (ie) { vyxSurgeLogOnce('sf_irons_tick', ie) }
      }
      var seesSky = false
      try { seesSky = Boolean(p.level && p.level.canSeeSky(p.blockPosition())) } catch (ske) { /* ignore */ }
      if (seesSky && isEvery20s && VyxSurgeAstralMgr && VyxSurgeAstralHelper && VyxSurgeLogicalSide) {
        try {
          var aProg = VyxSurgeAstralMgr.getProgress(p, VyxSurgeLogicalSide.SERVER)
          if (aProg && aProg.isValid() && aProg.isAttuned()) {
            VyxSurgeAstralHelper.addPerkExp(p, 10.0)
          }
        } catch (ae) { vyxSurgeLogOnce('sf_astral_tick', ae) }
      }
      if (seesSky && isEvery10s && VyxSurgeGearHelper) {
        try {
          var repairSg = function (stck) {
            if (!stck || stck.isEmpty() || !stck.isDamageableItem() || !stck.isDamaged()) return
            if (!VyxSurgeGearHelper.isGear(stck)) return
            var d = Number(stck.getDamageValue())
            if (d > 0 && d < Number(stck.getMaxDamage()) - 1) stck.setDamageValue(d - 1)
          }
          repairSg(p.mainHandItem)
          repairSg(p.offHandItem)
          var sArmor = p.armorSlots
          if (sArmor) {
            var sait = sArmor.iterator()
            while (sait.hasNext()) repairSg(sait.next())
          }
        } catch (sge) { vyxSurgeLogOnce('sf_sg_tick', sge) }
      }
    }

    // Solar Flare: Spacesuit O2 photolysis & PneumaticCraft armor air trickle
    if (surge.oxygenChargePerSec) {
      vyxSurgeRefillOxygen(p, Math.round(surge.oxygenChargePerSec * stepSec))
    }
    if (surge.pncAirPerSec) {
      vyxSurgeRefillPncArmor(p, Math.round(surge.pncAirPerSec * stepSec))
    }

    // Gale Front: Tailwind updraft refills Create Backtanks & Diving Suits
    if (surge.backtankAirPerSec && isEvery4s) {
      vyxSurgeRefillBacktanks(p, Math.max(15, Math.round(surge.backtankAirPerSec * stepSec * 2)))
    }

    // Rotfall: Hexerei/Hexalia carriers periodically cleanse Poison & Wither
    if (surge.rotfallCrossMod && isEvery10s) {
      if (vyxSurgePlayerHasMod(p, { hexerei: true, hexalia: true })) {
        vyxSurgeRemoveEffects(p, ['minecraft:poison', 'minecraft:wither'])
      }
    }

    // Fae Hunt: Hexerei/Hexalia herbalists recover saturation rapidly
    if (surge.faeCrossMod && isEvery10s && !isFake) {
      if (vyxSurgePlayerHasMod(p, { hexerei: true, hexalia: true })) {
        try { p.getFoodData().eat(1, 0.5) } catch (fe) { vyxSurgeLogOnce('fae_food', fe) }
      }
    }
  }
}

function vyxApplyCrossModSurgeKill(server, st, surge, entity, killer, isMiniBoss) {
  if (!killer || vyxIsOptedOut(killer)) return
  var isFake = Boolean(VyxSurgeFakePlayer && killer instanceof VyxSurgeFakePlayer)

  // Blood Moon: Vampire blood, Werewolf progress (15s CD), EvilCraft blood, Neo Vitae LP
  if (surge.bloodMoonCrossMod) {
    if (!isFake && VyxSurgeVampire && VyxSurgeDrinkCtx) {
      try {
        var vamp = VyxSurgeVampire.get(killer)
        if (vamp && Number(vamp.getLevel()) > 0) {
          vamp.drinkBlood(isMiniBoss ? 5 : 2, 0.8, false, VyxSurgeDrinkCtx.none())
        }
      } catch (ve) { vyxSurgeLogOnce('bm_vamp_kill', ve) }
    }
    if (!isFake && VyxSurgeWerewolf && vyxSurgeCheckKillCd(killer, 'bm_ww', 15000)) {
      try {
        var ww = VyxSurgeWerewolf.get(killer)
        if (ww && Number(ww.getLevel()) > 0 && Number(ww.getLevel()) < Number(ww.getMaxLevel())) {
          var lh = ww.getLevelHandler()
          if (lh && Number(lh.getNeededProgress()) > 0) {
            lh.increaseProgress(isMiniBoss ? 2 : 1)
            ww.syncLevelHandler()
          }
        }
      } catch (we) { vyxSurgeLogOnce('bm_ww_kill', we) }
    }
    if (VyxSurgeFluidCap && VyxSurgeFluidStack && VyxSurgeFluidExec && VyxSurgeRL && VyxSurgeBuiltInReg) {
      try {
        var evilBlood = VyxSurgeBuiltInReg.FLUID.get(VyxSurgeRL.fromNamespaceAndPath('evilcraft', 'blood'))
        if (evilBlood) {
          var bBudget = isMiniBoss ? 400 : 150
          var inv = killer.inventory
          if (inv) {
            var sz = Number(inv.getContainerSize())
            for (var i = 0; i < sz && bBudget > 0; i++) {
              var stck = inv.getItem(i)
              if (!stck || stck.isEmpty() || String(stck.id).indexOf('evilcraft:') !== 0) continue
              var fcap = stck.getCapability(VyxSurgeFluidCap)
              if (fcap) {
                var got = Number(fcap.fill(new VyxSurgeFluidStack(evilBlood, bBudget), VyxSurgeFluidExec))
                if (got > 0) bBudget -= got
              }
            }
          }
        }
      } catch (ee) { vyxSurgeLogOnce('bm_evil_kill', ee) }
    }
    if (VyxSurgeAnimaHelper && VyxSurgeAnimaTicket) {
      try {
        var anima = VyxSurgeAnimaHelper['getAnima(java.util.UUID)'](killer.uuid)
        if (anima && (Number(anima.getCurrentEV()) > 0 || vyxSurgePlayerHasMod(killer, { neovitae: true }))) {
          anima.add(VyxSurgeAnimaTicket.create(isMiniBoss ? 1500 : 200), 10000000)
        }
      } catch (ne) { vyxSurgeLogOnce('bm_nv_kill', ne) }
    }
  }

  // Starfall: Astral Perk XP on kill (10s CD)
  if (surge.astralPerkXpOnKill && !isFake && VyxSurgeAstralMgr && VyxSurgeAstralHelper && VyxSurgeLogicalSide) {
    if (vyxSurgeCheckKillCd(killer, 'sf_astral', 10000)) {
      try {
        var aProg = VyxSurgeAstralMgr.getProgress(killer, VyxSurgeLogicalSide.SERVER)
        if (aProg && aProg.isValid() && aProg.isAttuned()) {
          VyxSurgeAstralHelper.addPerkExp(killer, isMiniBoss ? surge.astralPerkXpOnKill * 3 : surge.astralPerkXpOnKill)
        }
      } catch (ae) { vyxSurgeLogOnce('sf_astral_kill', ae) }
    }
  }

  // Echo Storm: Goety Soul Energy + Thaumaturge Eldritch Obs (10s CD)
  if (surge.echoStormCrossMod) {
    if (VyxSurgeGoetySouls) {
      try {
        var tot = VyxSurgeGoetyTotem ? VyxSurgeGoetyTotem.FindTotem(killer) : null
        if (VyxSurgeGoetySouls.getSEActive(killer) || (tot && !tot.isEmpty())) {
          VyxSurgeGoetySouls.increaseSouls(killer, isMiniBoss ? 80 : 20)
        }
      } catch (ge) { vyxSurgeLogOnce('echo_goety_kill', ge) }
    }
    if (!isFake && VyxSurgeThaumKnow && VyxSurgeThaumKnowType && VyxSurgeThaumCats && vyxSurgeCheckKillCd(killer, 'echo_thaum', 10000)) {
      if (vyxSurgePlayerHasMod(killer, { thaumaturge: true })) {
        try {
          var tk = VyxSurgeThaumKnow.of(killer)
          if (tk && tk.addKnowledge(VyxSurgeThaumKnowType.OBSERVATION, VyxSurgeThaumCats.ELDRITCH, isMiniBoss ? 10 : 3)) {
            try { tk.sync(killer) } catch (tse) { /* ignore */ }
          }
        } catch (te) { vyxSurgeLogOnce('echo_thaum_kill', te) }
      }
    }
  }

  // Void Rift: Equipped Relic XP (10s CD) + +15% Ars/Iron's Mana surge (10s CD)
  if (surge.voidRiftCrossMod && vyxSurgeCheckKillCd(killer, 'void_rift', 10000)) {
    if (VyxSurgeIRelic && VyxSurgeAccessories) {
      try {
        var opt = VyxSurgeAccessories.getOptionally(killer)
        if (opt && opt.isPresent()) {
          var eq = opt.get().getAllEquipped()
          var rHits = 0
          for (var rj = 0; rj < eq.size() && rHits < 4; rj++) {
            var ref = eq.get(rj)
            var rSt = ref ? ref.stack() : null
            if (!rSt || rSt.isEmpty() || !(rSt.getItem() instanceof VyxSurgeIRelic)) continue
            var rData = rSt.getItem().getRelicData(killer, rSt)
            if (rData && rData.getLevelingData()) {
              rData.getLevelingData().addExperience(isMiniBoss ? 30 : 10)
              rHits++
            }
          }
        }
      } catch (re) { vyxSurgeLogOnce('void_relic_kill', re) }
    }
    if (VyxSurgeArsCap) {
      try {
        var ac = VyxSurgeArsCap.getMana(killer)
        if (ac) {
          var am = Number(ac.getMaxMana())
          var addA = Math.min(Math.max(0, am - Number(ac.getCurrentMana())), Math.round(am * 0.15))
          if (addA > 0) ac.addMana(addA)
        }
      } catch (ace) { vyxSurgeLogOnce('void_ars_kill', ace) }
    }
    if (!isFake && VyxSurgeIronsMagic) {
      try {
        var md = VyxSurgeIronsMagic.getPlayerMagicData(killer)
        if (md) {
          var maAttr = killer.getAttribute('irons_spellbooks:max_mana')
          var im = maAttr ? Number(maAttr.getValue()) : 100
          var addI = Math.min(Math.max(0, im - Number(md.getMana())), Math.round(im * 0.15))
          if (addI > 0) {
            md.setMana(Number(md.getMana()) + addI)
            if (VyxSurgePacketDist && VyxSurgeSyncMana) {
              try { VyxSurgePacketDist.sendToPlayer(killer, new VyxSurgeSyncMana(md)) } catch (ise) { /* ignore */ }
            }
          }
        }
      } catch (ice) { vyxSurgeLogOnce('void_irons_kill', ice) }
    }
  }

  // Infernal Tide: Goety Soul Energy + Silent Gear repair on kill (10s CD)
  if (surge.infernalCrossMod) {
    if (VyxSurgeGoetySouls) {
      try {
        var itot = VyxSurgeGoetyTotem ? VyxSurgeGoetyTotem.FindTotem(killer) : null
        if (VyxSurgeGoetySouls.getSEActive(killer) || (itot && !itot.isEmpty())) {
          VyxSurgeGoetySouls.increaseSouls(killer, isMiniBoss ? 60 : 15)
        }
      } catch (ige) { vyxSurgeLogOnce('inf_goety_kill', ige) }
    }
    if (VyxSurgeGearHelper && vyxSurgeCheckKillCd(killer, 'inf_sg', 10000)) {
      try {
        var repInf = function (stck) {
          if (!stck || stck.isEmpty() || !stck.isDamageableItem() || !stck.isDamaged()) return
          if (!VyxSurgeGearHelper.isGear(stck)) return
          var d = Number(stck.getDamageValue())
          if (d > 0 && d < Number(stck.getMaxDamage()) - 1) stck.setDamageValue(Math.max(0, d - 5))
        }
        repInf(killer.mainHandItem)
        var ia = killer.armorSlots
        if (ia) {
          var iait = ia.iterator()
          while (iait.hasNext()) repInf(iait.next())
        }
      } catch (isge) { vyxSurgeLogOnce('inf_sg_kill', isge) }
    }
  }

  // Twilight Eclipse: Astral Perk XP + Relic XP (10s CD)
  if (surge.eclipseCrossMod && !isFake && vyxSurgeCheckKillCd(killer, 'tw_eclipse', 10000)) {
    if (VyxSurgeAstralMgr && VyxSurgeAstralHelper && VyxSurgeLogicalSide) {
      try {
        var eProg = VyxSurgeAstralMgr.getProgress(killer, VyxSurgeLogicalSide.SERVER)
        if (eProg && eProg.isValid() && eProg.isAttuned()) {
          VyxSurgeAstralHelper.addPerkExp(killer, isMiniBoss ? 36 : 12)
        }
      } catch (eae) { vyxSurgeLogOnce('eclipse_astral_kill', eae) }
    }
    if (VyxSurgeIRelic && VyxSurgeAccessories) {
      try {
        var eOpt = VyxSurgeAccessories.getOptionally(killer)
        if (eOpt && eOpt.isPresent()) {
          var eEq = eOpt.get().getAllEquipped()
          var eHits = 0
          for (var ej = 0; ej < eEq.size() && eHits < 4; ej++) {
            var eRef = eEq.get(ej)
            var eSt = eRef ? eRef.stack() : null
            if (!eSt || eSt.isEmpty() || !(eSt.getItem() instanceof VyxSurgeIRelic)) continue
            var eData = eSt.getItem().getRelicData(killer, eSt)
            if (eData && eData.getLevelingData()) {
              eData.getLevelingData().addExperience(isMiniBoss ? 25 : 8)
              eHits++
            }
          }
        }
      } catch (ere) { vyxSurgeLogOnce('eclipse_relic_kill', ere) }
    }
  }
}

function vyxApplyAmbientToPlayers(server, st, surge) {
  var players = vyxGetOnlinePlayers(server)
  var intervalTicks = vyxSurgeCfg().tickInterval
  var chargeAmt = surge.feChargePerSec ? Math.floor(surge.feChargePerSec * (intervalTicks / 20)) : 0
  vyxSurgeCrossModSeq++

  for (var i = 0; i < players.length; i++) {
    var p = players[i]
    if (!p.isAlive() || p.isSpectator() || vyxIsOptedOut(p)) continue
    if (String(p.level.dimension) !== st.dim) continue

    for (var e = 0; e < surge.ambientEffects.length; e++) {
      var eff = surge.ambientEffects[e]
      try {
        // Night Vision flashes the screen in its last 10 seconds, so it is renewed well before that.
        p.potionEffects.add(eff.id, eff.id === 'minecraft:night_vision' ? 300 : 100, eff.amplifier || 0, true, false)
      } catch (err) {
        vyxSurgeLogOnce('ambient_eff_' + eff.id, err)
      }
    }

    if (chargeAmt > 0 && VyxSurgeEnergyCap) {
      vyxChargePlayerInventoryFE(p, chargeAmt)
    }
  }

  vyxApplyCrossModSurgeTick(server, st, surge, intervalTicks, vyxSurgeCrossModSeq)
}

function vyxChargePlayerInventoryFE(player, amount) {
  try {
    var remaining = amount
    var tryCharge = function (stack) {
      if (remaining <= 0 || !stack || stack.isEmpty()) return
      var cap = stack.getCapability(VyxSurgeEnergyCap)
      if (cap && cap.canReceive && cap.canReceive()) {
        var accepted = Number(cap.receiveEnergy(remaining, false))
        if (accepted > 0) remaining -= accepted
      }
    }
    var armor = player.armorSlots
    if (armor) {
      var ait = armor.iterator()
      while (ait.hasNext() && remaining > 0) tryCharge(ait.next())
    }
    if (VyxSurgeAccessories && remaining > 0) {
      try {
        var opt = VyxSurgeAccessories.getOptionally(player)
        if (opt && opt.isPresent()) {
          var eq = opt.get().getAllEquipped()
          for (var a = 0; a < eq.size() && remaining > 0; a++) {
            var ref = eq.get(a)
            if (ref) tryCharge(ref.stack())
          }
        }
      } catch (ae) { vyxSurgeLogOnce('fe_charge_accessories', ae) }
    }
    var inv = player.inventory
    var size = Number(inv.getContainerSize())
    for (var i = 0; i < size && remaining > 0; i++) {
      tryCharge(inv.getItem(i))
    }
  } catch (e) {
    vyxSurgeLogOnce('fe_charge', e)
  }
}

// =========================================================================
// REWARD CACHE & BONUS DROPS
// =========================================================================
// Caches owed to players who were dead when the event ended. Kept in the save, so a restart never loses one.
function vyxPayPendingCache(player) {
  if (!player.isAlive()) return
  var key = 'vyx_surge_pending_' + String(player.uuid)
  var pd = player.server.persistentData
  if (!pd.contains(key)) return
  var pendingRaw = String(pd.getString(key))
  var pendingParts = pendingRaw.split('|')
  var surge = global.VYX_SURGES[pendingParts[0]]
  pd.remove(key)
  if (surge) vyxDeliverCacheToPlayer(player, surge, { rewarded: {}, dim: pendingParts[1] || '' })
}

function vyxGetSurgeCacheForDim(surge, dimId) {
  if (surge.cacheByDim && dimId && surge.cacheByDim[dimId] && surge.cacheByDim[dimId].length > 0) {
    return surge.cacheByDim[dimId]
  }
  return surge.cache || []
}

function vyxDeliverCacheToPlayer(player, surge, st) {
  var uuidStr = String(player.uuid)
  if (st.rewarded[uuidStr]) return false
  // Marked first: a delivery that fails halfway must never be retried, or the items already given would be duplicated.
  st.rewarded[uuidStr] = true
  if (!player.isAlive()) {
    // Items given to a dead player are lost: pay on respawn.
    var pendingDim = (st && st.dim) || String(player.level.dimension)
    player.server.persistentData.putString('vyx_surge_pending_' + uuidStr, surge.id + '|' + pendingDim)
    return true
  }
  try {
    var cacheEntries = vyxGetSurgeCacheForDim(surge, (st && st.dim) || String(player.level.dimension))
    for (var i = 0; i < cacheEntries.length; i++) {
      var entry = cacheEntries[i]
      try {
        var stack = Item.of(entry.item, entry.count)
        if (!stack.isEmpty() && !player.inventory.add(stack)) player.block.popItem(stack)
      } catch (ce) {
        vyxSurgeLogOnce('cache_item_' + entry.item, ce)
      }
    }
    var title = surge.peaceful ? 'Festival Gift' : 'Surge Cache'
    player.tell(
      Component.literal('[' + surge.name + '] ')
        .gold()
        .append(Component.literal('Received your ' + title + '!').green())
    )
    player.server.runCommandSilent(
      'execute as ' + String(player.username) + ' at @s run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2'
    )
    vyxSurgeGrantSkillsXp(player, surge)
    return true
  } catch (e) {
    vyxSurgeLogOnce('deliver_cache_' + surge.id, e)
    return false
  }
}

function vyxPickWeightedDrop(drops) {
  var total = 0
  for (var i = 0; i < drops.length; i++) total += (drops[i].weight || 10)
  var roll = Math.random() * total
  for (var j = 0; j < drops.length; j++) {
    roll -= (drops[j].weight || 10)
    if (roll <= 0) return drops[j]
  }
  return drops[0]
}

// =========================================================================
// SURGE LIFECYCLE (START / STOP / PICK RANDOM)
// =========================================================================
function vyxStartSurge(server, surgeId, forcedDim) {
  var surge = global.VYX_SURGES && global.VYX_SURGES[surgeId]
  if (!surge) return { ok: false, err: 'unknown_surge' }

  var st = vyxLoadState(server)
  if (st.active) {
    vyxStopSurge(server, true)
    st = vyxLoadState(server)
  }

  var dim = forcedDim
  if (!dim || surge.dims.indexOf(dim) < 0) {
    dim = surge.dims[0]
  }

  var cfg = vyxSurgeCfg()
  st.active = true
  st.surgeId = surge.id
  st.dim = dim
  st.ticksLeft = cfg.durationTicks
  if (surge.nightOnly) {
    // Runs until dawn. An operator can start it by day: it then gets a full night's length.
    var clock = vyxNightClock(server)
    st.ticksLeft = clock && clock.isNight ? cfg.nightEnd - clock.time : cfg.nightEnd - cfg.nightStart
    st.lastNight = clock ? clock.day : st.lastNight
    st.bloodMoonDue = false
  }
  st.warned5m = false
  st.warnedFinal = false
  st.waveNum = 0
  st.nextWaveIn = cfg.firstWaveDelayTicks
  st.rewarded = {}
  st.participants = {}
  st.minibossUuid = ''
  st.runId = String(Date.now())

  vyxSaveState(server, st)
  if (surge.id === 'blood_moon') {
    try {
      var bmLvl = vyxGetLevelByDim(server, dim)
      if (bmLvl && typeof bmLvl.setWeatherParameters === 'function') {
        bmLvl.setWeatherParameters(6000, 0, false, false)
      }
    } catch (we) { vyxSurgeLogOnce('bm_clear_weather', we) }
  }
  if (surge.blocksSleep) vyxWakeSleepers(server, dim)
  vyxAnnounceSurgeStart(server, surge, dim)
  vyxUpdateSurgeBar(server, st, surge)
  vyxSurgeNotifyWaypoints(server)
  vyxSurgeNotifyAtmosphere(server, st, surge, null)
  return { ok: true, id: surge.id, dim: dim }
}

function vyxStopSurge(server, stoppedByOp) {
  var st = vyxLoadState(server)
  if (!st.active) return { ok: false, err: 'not_active' }
  var surge = global.VYX_SURGES && global.VYX_SURGES[st.surgeId]
  var dim = st.dim

  var removed = vyxCleanupAllSurgeMobs(server)
  vyxClearSurgeBar()

  st.active = false
  st.surgeId = ''
  st.dim = ''
  st.ticksLeft = 0
  // Always re-roll: a night-only surge kept the old countdown, which could already be at zero and fire a new surge at once.
  st.nextSurgeTicks = vyxRandomCooldown()
  st.warned5m = false
  st.warnedFinal = false
  st.waveNum = 0
  st.nextWaveIn = 0
  st.rewarded = {}
  st.participants = {}
  st.minibossUuid = ''
  st.runId = ''
  vyxSaveState(server, st)

  vyxSurgeNotifyWaypoints(server)
  vyxSurgeNotifyAtmosphere(server, st, null, null)

  if (surge) {
    vyxAnnounceSurgeEnd(server, surge, dim, Boolean(stoppedByOp))
  }
  return { ok: true, removedMobs: removed }
}

// =========================================================================
// BLOOD MOON: ONE ROLL PER NIGHT, INDEPENDENT OF THE SURGE ROTATION
// =========================================================================
function vyxNightClock(server) {
  var level = vyxGetLevelByDim(server, 'minecraft:overworld')
  if (!level) return null
  var total = Number(level.getDayTime())
  var time = total % 24000
  var cfg = vyxSurgeCfg()
  return {
    day: Math.floor(total / 24000),
    time: time,
    isNight: time >= cfg.nightStart && time < cfg.nightEnd,
  }
}

// Asked by the sleep hook in startup_scripts/vyx_surge_data.js. Tells the player why when it says no.
function vyxSurgeBlocksSleep(player) {
  try {
    var st = vyxLoadState(player.server)
    var surge = st.active && global.VYX_SURGES ? global.VYX_SURGES[st.surgeId] : null
    if (!surge || !surge.blocksSleep || String(player.level.dimension) !== st.dim) return false
    player.displayClientMessage(Component.literal('You cannot sleep during a ' + surge.name).red(), true)
    return true
  } catch (e) {
    vyxSurgeLogOnce('blocks_sleep', e)
    return false
  }
}

function vyxWakeSleepers(server, dimId) {
  var players = vyxGetOnlinePlayers(server)
  for (var i = 0; i < players.length; i++) {
    try {
      if (players[i].isSleeping() && String(players[i].level.dimension) === dimId) players[i].stopSleepInBed(true, true)
    } catch (e) {
      vyxSurgeLogOnce('wake_sleepers', e)
    }
  }
}

// Returns true when a Blood Moon was started this tick.
function vyxTickBloodMoon(server, st, online) {
  var clock = vyxNightClock(server)
  if (!clock || !clock.isNight || online.length === 0) return false
  var cfg = vyxSurgeCfg()
  if (st.lastNight !== clock.day) {
    st.lastNight = clock.day
    if (clock.day >= cfg.bloodMoonGraceDays && Math.random() < cfg.bloodMoonChance) st.bloodMoonDue = true
    vyxSaveState(server, st)
  }
  if (!st.bloodMoonDue || st.active) return false // waits for a running surge, or for the next night
  var anyOptedIn = false
  for (var i = 0; i < online.length; i++) {
    if (!vyxIsOptedOut(online[i])) anyOptedIn = true
  }
  if (!anyOptedIn) {
    st.bloodMoonDue = false
    vyxSaveState(server, st)
    return false
  }
  // Too little night left for its waves: keep it for the next night.
  if (cfg.nightEnd - clock.time < cfg.firstWaveDelayTicks + 2 * cfg.minWaveIntervalTicks) return false
  return vyxStartSurge(server, 'blood_moon', 'minecraft:overworld').ok
}

function vyxPickRandomEligibleSurge(server, onlinePlayers) {
  var optedIn = []
  for (var i = 0; i < onlinePlayers.length; i++) {
    if (!vyxIsOptedOut(onlinePlayers[i])) optedIn.push(onlinePlayers[i])
  }
  if (optedIn.length === 0) return null

  var visited = vyxGetVisitedDimsSet(onlinePlayers)
  var candidates = []
  var keys = Object.keys(global.VYX_SURGES || {})
  for (var k = 0; k < keys.length; k++) {
    var s = global.VYX_SURGES[keys[k]]
    var availDims = []
    for (var d = 0; d < s.dims.length; d++) {
      if (visited[s.dims[d]]) availDims.push(s.dims[d])
    }
    if (availDims.length > 0) {
      candidates.push({ surge: s, dims: availDims })
    }
  }
  if (candidates.length === 0) return null
  var pick = candidates[Math.floor(Math.random() * candidates.length)]
  var dim = pick.dims[Math.floor(Math.random() * pick.dims.length)]
  return { id: pick.surge.id, dim: dim }
}

// =========================================================================
// MAIN SERVER TICK (CHEAP COUNTER; WORK ONLY EVERY 40 TICKS)
// =========================================================================
var VYX_SURGE_TICK_COUNTER = 0

ServerEvents.tick(event => {
  VYX_SURGE_TICK_COUNTER++
  var interval = vyxSurgeCfg().tickInterval
  if (VYX_SURGE_TICK_COUNTER % interval !== 0) return

  var server = event.server
  try {
    var online = vyxGetOnlinePlayers(server)
    var st = vyxLoadState(server)

    // Track visited dimensions for all online players
    for (var i = 0; i < online.length; i++) {
      vyxRecordVisitedDim(online[i])
    }

    if (vyxTickBloodMoon(server, st, online)) return

    if (!st.active) {
      vyxClearSurgeBar()
      if (online.length === 0) return
      st.nextSurgeTicks -= interval
      if (st.nextSurgeTicks <= 0) {
        var chosen = vyxPickRandomEligibleSurge(server, online)
        if (chosen) {
          if (global.VYX_SURGES[chosen.id].nightOnly) {
            // Its old share of the rotation stays quiet, so the other surges keep their rate.
            st.nextSurgeTicks = vyxRandomCooldown()
            vyxSaveState(server, st)
            return
          }
          vyxStartSurge(server, chosen.id, chosen.dim)
          return
        } else {
          // Retry in 5 minutes if nobody has opted in or visited any eligible dimension
          st.nextSurgeTicks = 6000
        }
      }
      vyxSaveState(server, st)
      return
    }

    var surge = global.VYX_SURGES && global.VYX_SURGES[st.surgeId]
    if (!surge) {
      vyxStopSurge(server, false)
      return
    }

    // Update bar even if ticking down
    vyxUpdateSurgeBar(server, st, surge)

    // Only advance surge timers while someone is online
    if (online.length === 0) return

    st.ticksLeft -= interval
    if (surge.nightOnly) {
      var now = vyxNightClock(server)
      if (now && now.day !== st.lastNight && !now.isNight) st.ticksLeft = 0 // a ritual or command skipped the night
    }
    if (!st.warned5m && st.ticksLeft <= vyxSurgeCfg().warningBeforeEndTicks && st.ticksLeft > 0) {
      st.warned5m = true
      vyxAnnounceSurgeWarning(server, surge, st.dim)
    }

    if (st.ticksLeft <= 0) {
      vyxStopSurge(server, false)
      return
    }

    // Ambient effects, particles, FE charging & cross-mod surge hooks
    vyxApplyAmbientToPlayers(server, st, surge)

    // Prune expired wave anchors and track mini-boss movement (> 4 blocks) for Waypoint Sync
    var rtTick = vyxSurgeRuntime()
    var wpDirty = false
    if (rtTick.waveAnchors && rtTick.waveAnchors.length > 0) {
      var nowAnchorMs = Date.now()
      var keptAnchors = []
      for (var ak = 0; ak < rtTick.waveAnchors.length; ak++) {
        if (nowAnchorMs < rtTick.waveAnchors[ak].expiresAt) keptAnchors.push(rtTick.waveAnchors[ak])
        else wpDirty = true
      }
      if (wpDirty) rtTick.waveAnchors = keptAnchors
    }
    if (st.minibossUuid) {
      try {
        var mbLvl = vyxGetLevelByDim(server, st.dim)
        var mbEnt = mbLvl ? mbLvl.getEntity(VyxSurgeUUID.fromString(st.minibossUuid)) : null
        if (mbEnt && mbEnt.isAlive()) {
          var mx = Math.floor(Number(mbEnt.x))
          var my = Math.floor(Number(mbEnt.y))
          var mz = Math.floor(Number(mbEnt.z))
          var lastP = rtTick.lastMiniBossPos
          if (!lastP || ((mx - lastP.x) * (mx - lastP.x) + (my - lastP.y) * (my - lastP.y) + (mz - lastP.z) * (mz - lastP.z)) > 16) {
            rtTick.lastMiniBossPos = { x: mx, y: my, z: mz }
            wpDirty = true
          }
        }
      } catch (mbe) { vyxSurgeLogOnce('miniboss_pos_sync', mbe) }
    }
    if (wpDirty) vyxSurgeNotifyWaypoints(server)

    // Peaceful festival gift delivery after 2 minutes
    if (surge.peaceful && st.ticksLeft <= (vyxSurgeCfg().durationTicks - 2400)) {
      for (var fp = 0; fp < online.length; fp++) {
        var pl = online[fp]
        if (vyxIsOptedOut(pl)) continue
        if (String(pl.level.dimension) !== st.dim) continue
        // Dead players are included: vyxDeliverCacheToPlayer defers their gift to respawn instead of losing it.
        vyxDeliverCacheToPlayer(pl, surge, st) // once per player, latecomers included
      }
    }

    // Final-wave telegraph, once, 30 seconds before the last wave timer runs out.
    if (!surge.peaceful && !st.warnedFinal && st.waveNum + 1 >= surge.waves && st.waveNum < surge.waves && st.nextWaveIn <= 600 && st.nextWaveIn > 0) {
      st.warnedFinal = true
      var finalBoss = vyxGetSurgeMiniBossForDim(surge, st.dim, false)
      var finalMsg = Component.literal('[Dimensional Surge] ').gold()
        .append(Component.literal('Final wave in 30 seconds! ' + (finalBoss ? finalBoss.name : 'An elite') + ' is coming. Be ready.').red())
      for (var fw = 0; fw < online.length; fw++) {
        var fwp = online[fw]
        if (!vyxIsOptedOut(fwp) && String(fwp.level.dimension) === st.dim) {
          try { fwp.tell(finalMsg) } catch (fe2) { vyxSurgeLogOnce('final_wave_tell', fe2) }
        }
      }
      vyxSaveState(server, st)
    }

    // Wave spawning
    if (!surge.peaceful && st.waveNum < surge.waves) {
      st.nextWaveIn -= interval
      if (st.nextWaveIn <= 0) {
        if (!vyxTrySpawnWaves(server, st, surge)) {
          // Retry in 30s if no eligible outdoor/unprotected player was ready
          st.nextWaveIn = 600
        }
      }
    }

    // Despawn surge wave mobs if nobody is within 96 blocks for 60s
    var mobs = st.waveNum > 0 ? vyxGetWorldSurgeMobs(server, st.dim) : []
    var despawnSq = vyxSurgeCfg().despawnRange * vyxSurgeCfg().despawnRange
    var maxNoPlayer = vyxSurgeCfg().despawnNoPlayerSec
    var stepSec = Math.max(1, Math.floor(interval / 20))
    for (var m = 0; m < mobs.length; m++) {
      var mob = mobs[m]
      var mDim = String(mob.level.dimension)
      var nearAny = false
      for (var pIdx = 0; pIdx < online.length; pIdx++) {
        var op = online[pIdx]
        if (!op.isAlive() || String(op.level.dimension) !== mDim) continue
        var dx = Number(op.x) - Number(mob.x)
        var dy = Number(op.y) - Number(mob.y)
        var dz = Number(op.z) - Number(mob.z)
        if (dx * dx + dy * dy + dz * dz <= despawnSq) {
          nearAny = true
          break
        }
      }
      if (nearAny) {
        mob.persistentData.putInt('vyx_surge_no_player', 0)
      } else {
        var idle = Number(mob.persistentData.getInt('vyx_surge_no_player') || 0) + stepSec
        if (idle >= maxNoPlayer) {
          try { mob.discard() } catch (de) { vyxSurgeLogOnce('despawn_discard', de) }
        } else {
          mob.persistentData.putInt('vyx_surge_no_player', idle)
        }
      }
    }

    vyxSaveState(server, st)
  } catch (e) {
    vyxSurgeLogOnce('server_tick', e)
  }
})

// Wave mobs left in unloaded chunks belong to an old surge: remove them when their chunk loads again.
EntityEvents.spawned(event => {
  var pd = event.entity ? event.entity.persistentData : null
  if (!pd || !pd.getBoolean('vyx_surge_mob')) return
  var st = vyxLoadState(event.server)
  if (!st.active || String(pd.getString('vyx_surge_run')) !== st.runId) event.cancel()
})

// =========================================================================
// COMBAT & PLAYER LIFECYCLE EVENTS (uses afterHurt, never beforeHurt)
// =========================================================================
EntityEvents.afterHurt(event => {
  try {
    var entity = event.entity
    if (!entity || !entity.isLiving()) return
    if (!entity.persistentData || !entity.persistentData.getBoolean('vyx_surge_mob')) return
    var src = event.source
    if (!src || !src.player) return
    var player = src.player
    if (vyxIsOptedOut(player)) return
    var st = vyxLoadState(entity.server)
    if (!st.active) return
    var pUuid = String(player.uuid)
    if (!st.participants[pUuid]) {
      st.participants[pUuid] = true
      vyxSaveState(entity.server, st)
    }
  } catch (e) {
    vyxSurgeLogOnce('after_hurt', e)
  }
})

EntityEvents.death(event => {
  try {
    var entity = event.entity
    if (!entity || !entity.isLiving() || !entity.server) return
    var server = entity.server
    var st = vyxLoadState(server)
    if (!st.active) return
    var surge = global.VYX_SURGES && global.VYX_SURGES[st.surgeId]
    if (!surge) return
    if (String(entity.level.dimension) !== st.dim) return

    var pd = entity.persistentData
    // 1. Final-wave mini-boss killed -> deliver Surge Cache to all participants!
    if (pd && pd.getBoolean('vyx_surge_miniboss') && String(pd.getString('vyx_surge_run')) === st.runId) {
      var killer = event.source && event.source.player ? event.source.player : null
      if (killer && !vyxIsOptedOut(killer)) {
        st.participants[String(killer.uuid)] = true
        vyxApplyCrossModSurgeKill(server, st, surge, entity, killer, true)
      }
      var online = vyxGetOnlinePlayers(server)
      for (var i = 0; i < online.length; i++) {
        var p = online[i]
        if (p.isSpectator() || vyxIsOptedOut(p)) continue
        // Participants are paid wherever they are now, even on the death screen or back at their bed.
        if (!st.participants[String(p.uuid)]) {
          if (!p.isAlive() || String(p.level.dimension) !== st.dim) continue
          var dx = Number(p.x) - Number(entity.x)
          var dy = Number(p.y) - Number(entity.y)
          var dz = Number(p.z) - Number(entity.z)
          if (dx * dx + dy * dy + dz * dz > 64 * 64) continue
        }
        vyxDeliverCacheToPlayer(p, surge, st)
      }
      // Anyone who helped and is offline right now is paid at the next login.
      var helped = Object.keys(st.participants)
      for (var h = 0; h < helped.length; h++) {
        if (st.rewarded[helped[h]] || server.getPlayerList().getPlayer(VyxSurgeUUID.fromString(helped[h]))) continue
        server.persistentData.putString('vyx_surge_pending_' + helped[h], surge.id + '|' + st.dim)
        st.rewarded[helped[h]] = true
      }
      st.minibossUuid = ''
      vyxSurgeRuntime().lastMiniBossPos = null
      vyxSaveState(server, st)
      vyxSurgeNotifyWaypoints(server)
      return
    }

    // 2. Hostile mob killed by player in surge dimension -> surge bonus drop + cross-mod surge kill hooks.
    // Spawner mobs pay nothing, so grinders cannot farm it.
    if (!(pd && pd.getBoolean('vyx_surge_mob'))) {
      if (!entity.isMonster()) return
      if (typeof entity.getSpawnType === 'function' && /SPAWNER/.test(String(entity.getSpawnType()))) return
    }
    var kp = event.source && event.source.player ? event.source.player : null
    if (!kp || vyxIsOptedOut(kp)) return

    vyxApplyCrossModSurgeKill(server, st, surge, entity, kp, false)

    var bonusDrops = vyxGetSurgeBonusDropsForDim(surge, st.dim)
    if (!bonusDrops || bonusDrops.length === 0) return

    if (Math.random() < (surge.bonusDropChance || 0.20)) {
      var dropDef = vyxPickWeightedDrop(bonusDrops)
      if (dropDef) {
        var cnt = dropDef.min + Math.floor(Math.random() * (Math.max(0, dropDef.max - dropDef.min) + 1))
        var stack = Item.of(dropDef.item, cnt)
        if (!stack.isEmpty()) {
          entity.block.popItem(stack)
        }
      }
    }
  } catch (e) {
    vyxSurgeLogOnce('entity_death', e)
  }
})

PlayerEvents.loggedIn(event => {
  try {
    vyxRecordVisitedDim(event.player)
    vyxPayPendingCache(event.player)
    var server = event.server || (event.player ? event.player.server : null)
    if (server && event.player) {
      var st = vyxLoadState(server)
      var surge = st.active && global.VYX_SURGES ? global.VYX_SURGES[st.surgeId] : null
      if (st.active && surge && !vyxIsOptedOut(event.player)) {
        vyxSurgeNotifyAtmosphere(server, st, surge, event.player)
      } else {
        vyxSurgeNotifyAtmosphere(server, { active: false }, null, event.player)
      }
    }
  } catch (e) {
    vyxSurgeLogOnce('login', e)
  }
})

PlayerEvents.respawned(event => {
  try {
    vyxRecordVisitedDim(event.player)
    vyxPayPendingCache(event.player)
  } catch (e) {
    vyxSurgeLogOnce('pending_cache', e)
  }
})

PlayerEvents.loggedOut(event => {
  try {
    var rt = vyxSurgeRuntime()
    var pUuid = String(event.player.uuid)
    if (rt.bar && rt.barPlayers[pUuid]) {
      rt.bar.removePlayer(rt.barPlayers[pUuid])
      delete rt.barPlayers[pUuid]
    }
  } catch (e) { vyxSurgeLogOnce('logout_bar', e) }
})

ServerEvents.unloaded(event => {
  vyxClearSurgeBar()
})

// =========================================================================
// COMMANDS: /vyxsurge [on|off|start <id>|stop]
// =========================================================================
ServerEvents.commandRegistry(event => {
  var C = event.commands
  var A = event.arguments

  event.register(
    C.literal('vyxsurge')
      .executes(function (ctx) {
        var server = ctx.source.server
        var st = vyxLoadState(server)
        var p = ctx.source.player
        var optStr = p ? (vyxIsOptedOut(p) ? ' (opted out)' : ' (opted in)') : ''
        if (st.active && global.VYX_SURGES[st.surgeId]) {
          var s = global.VYX_SURGES[st.surgeId]
          ctx.source.sendSystemMessage(
            Text.gold(
              '[Dimensional Surge] Active: ' + s.name + ' in ' + vyxDimDisplayName(st.dim) +
              ' | Time left: ' + vyxFormatTime(st.ticksLeft) +
              (s.peaceful ? ' | Peaceful' : (' | Waves: ' + st.waveNum + '/' + s.waves)) +
              optStr
            )
          )
        } else {
          ctx.source.sendSystemMessage(
            Text.gray(
              '[Dimensional Surge] None active. Next surge in ~' + vyxFormatTime(st.nextSurgeTicks) + optStr
            )
          )
        }
        return 1
      })
      .then(
        C.literal('off').executes(function (ctx) {
          var p = ctx.source.player
          if (!p) return 0
          vyxSetOptOut(p, true)
          var rt = vyxSurgeRuntime()
          var pUuid = String(p.uuid)
          if (rt.bar && rt.barPlayers[pUuid]) {
            try { rt.bar.removePlayer(rt.barPlayers[pUuid]) } catch (e) { vyxSurgeLogOnce('optout_bar_remove', e) }
            delete rt.barPlayers[pUuid]
          }
          vyxSurgeNotifyWaypoints(ctx.source.server)
          vyxSurgeNotifyAtmosphere(ctx.source.server, { active: false }, null, p)
          p.tell(Text.gold('[Dimensional Surge] ').append(Text.gray('Opted out. Use /vyxsurge on to re-enable.')))
          return 1
        })
      )
      .then(
        C.literal('on').executes(function (ctx) {
          var p = ctx.source.player
          if (!p) return 0
          vyxSetOptOut(p, false)
          var stOn = vyxLoadState(ctx.source.server)
          var surgeOn = stOn.active && global.VYX_SURGES ? global.VYX_SURGES[stOn.surgeId] : null
          vyxSurgeNotifyWaypoints(ctx.source.server)
          if (stOn.active && surgeOn) vyxSurgeNotifyAtmosphere(ctx.source.server, stOn, surgeOn, p)
          p.tell(Text.gold('[Dimensional Surge] ').append(Text.green('Opted in!')))
          return 1
        })
      )
      .then(
        C.literal('start')
          .requires(function (src) { return src.hasPermission(2) })
          .then(
            C.argument('id', A.WORD.create(event)).executes(function (ctx) {
              var id = String(A.WORD.getResult(ctx, 'id'))
              var server = ctx.source.server
              var surge = global.VYX_SURGES && global.VYX_SURGES[id]
              if (!surge) {
                var valid = Object.keys(global.VYX_SURGES || {}).join(', ')
                ctx.source.sendFailure(Component.literal('Unknown surge "' + id + '". Valid: ' + valid))
                return 0
              }
              var pDim = ctx.source.level ? String(ctx.source.level.dimension) : null
              var useDim = (pDim && surge.dims.indexOf(pDim) >= 0) ? pDim : surge.dims[0]
              var res = vyxStartSurge(server, id, useDim)
              if (res.ok) {
                ctx.source.sendSystemMessage(
                  Text.green('[Dimensional Surge] Started ' + surge.name + ' in ' + useDim)
                )
                return 1
              }
              ctx.source.sendFailure(Component.literal('Failed to start surge: ' + res.err))
              return 0
            })
          )
      )
      .then(
        C.literal('stop')
          .requires(function (src) { return src.hasPermission(2) })
          .executes(function (ctx) {
            var res = vyxStopSurge(ctx.source.server, true)
            if (res.ok) {
              ctx.source.sendSystemMessage(
                Text.yellow('[Dimensional Surge] Stopped active surge (cleaned up ' + res.removedMobs + ' wave mobs).')
              )
              return 1
            }
            ctx.source.sendFailure(Component.literal('No Dimensional Surge is currently active.'))
            return 0
          })
      )
  )
})

// =========================================================================
// TEST & INSPECTION HOOKS (on startup-created global.VYX_SURGE_HOOKS)
// =========================================================================
if (global.VYX_SURGE_HOOKS) {
  global.VYX_SURGE_HOOKS.startSurge = vyxStartSurge
  global.VYX_SURGE_HOOKS.blocksSleep = vyxSurgeBlocksSleep
  global.VYX_SURGE_HOOKS.stopSurge = vyxStopSurge
  global.VYX_SURGE_HOOKS.loadState = vyxLoadState
  global.VYX_SURGE_HOOKS.saveState = vyxSaveState
  global.VYX_SURGE_HOOKS.spawnWaveForAnchor = vyxSpawnWaveForAnchor
  global.VYX_SURGE_HOOKS.getWorldSurgeMobs = vyxGetWorldSurgeMobs
  global.VYX_SURGE_HOOKS.cleanupAllSurgeMobs = vyxCleanupAllSurgeMobs
  global.VYX_SURGE_HOOKS.isProtectedPosition = vyxIsProtectedPosition
  global.VYX_SURGE_HOOKS.isInClaimedChunk = vyxIsInClaimedChunk
  global.VYX_SURGE_HOOKS.isInColony = vyxIsInColony
  global.VYX_SURGE_HOOKS.deliverCacheToPlayer = vyxDeliverCacheToPlayer
  global.VYX_SURGE_HOOKS.applyAmbientToPlayers = vyxApplyAmbientToPlayers
  global.VYX_SURGE_HOOKS.updateSurgeBar = vyxUpdateSurgeBar
  global.VYX_SURGE_HOOKS.getRuntime = vyxSurgeRuntime
}
