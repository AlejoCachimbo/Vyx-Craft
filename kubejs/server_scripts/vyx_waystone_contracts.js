// Vyx-Craft Waystone Contracts (NeoForge 1.21.1 · KubeJS 7)
// Sneak + right-click any Waystone with waystones:warp_dust in the main hand to spend 1 dust
// and start a 12-minute team contract in the current dimension.
// Normal right-click (teleport) and sneak + right-click without warp dust (edit menu) stay intact.

var VyxContractRL = Java.loadClass('net.minecraft.resources.ResourceLocation')
var VyxContractSoundSource = Java.loadClass('net.minecraft.sounds.SoundSource')
var VyxContractBuiltInReg = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
var VyxContractEnemy = Java.loadClass('net.minecraft.world.entity.monster.Enemy')

var VyxContractFakePlayer = null
var VyxContractFTBTeams = null
var VyxContractLHMiscs = null
var VyxContractColonyMgr = null
var VyxContractEntityTypeTags = null
var VyxContractRegistries = null
var VyxContractBlockPos = null

try { VyxContractFakePlayer = Java.loadClass('net.neoforged.neoforge.common.util.FakePlayer') } catch (e) { console.error('[Vyx WaystoneContracts] FakePlayer unavailable: ' + e) }
try { VyxContractFTBTeams = Java.loadClass('dev.ftb.mods.ftbteams.api.FTBTeamsAPI') } catch (e) { console.error('[Vyx WaystoneContracts] FTBTeamsAPI unavailable: ' + e) }
try { VyxContractLHMiscs = Java.loadClass('dev.xkmc.l2hostility.init.registrate.LHMiscs') } catch (e) { console.error('[Vyx WaystoneContracts] L2Hostility unavailable: ' + e) }
try { VyxContractColonyMgr = Java.loadClass('com.minecolonies.api.colony.IColonyManager') } catch (e) { /* optional */ }
try { VyxContractEntityTypeTags = Java.loadClass('net.minecraft.tags.EntityTypeTags') } catch (e) { /* optional */ }
try { VyxContractRegistries = Java.loadClass('net.minecraft.core.registries.Registries') } catch (e) { /* optional */ }
try { VyxContractBlockPos = Java.loadClass('net.minecraft.core.BlockPos') } catch (e) { /* optional */ }

var VYX_CONTRACT_WAYSTONE_TAG_RL = VyxContractRL.parse('waystones:waystones')
var VYX_CONTRACT_ORE_TAG_RL = VyxContractRL.parse('c:ores')

var VYX_CONTRACT_DURATION_TICKS = 14400  // 12 minutes
var VYX_CONTRACT_COOLDOWN_TICKS = 14400  // 12 minutes after contract ends
var VYX_CONTRACT_MAX_PLACED_ORES = 2048
var VYX_CONTRACT_MAX_RECENT_DEATHS = 256
var VYX_CONTRACT_MAX_PENDING_QUEUE = 64

var VYX_CONTRACT_SP_ACTIVE = 'vyx_contracts_active'
var VYX_CONTRACT_SP_COOLDOWNS = 'vyx_contracts_cd'
var VYX_CONTRACT_SP_PLAYER_COOLDOWNS = 'vyx_contracts_player_cd'
var VYX_CONTRACT_SP_PLACED = 'vyx_contracts_placed_ores'
var VYX_CONTRACT_SP_PENDING_PREFIX = 'vyx_contract_pending_'

// Fallback Waystone block IDs matching data/waystones/tags/block/waystones.json
var VYX_CONTRACT_WAYSTONE_IDS = {
  'waystones:waystone': true,
  'waystones:sandy_waystone': true,
  'waystones:mossy_waystone': true,
  'waystones:deepslate_waystone': true,
  'waystones:blackstone_waystone': true,
  'waystones:end_stone_waystone': true,
  'waystones:red_nether_bricks_waystone': true,
  'waystones:purpur_waystone': true,
  'waystones:prismarine_waystone': true,
  'waystones:mud_bricks_waystone': true,
}

// Fallback max-HP thresholds for elites if L2Hostility attachment lookup is unavailable.
var VYX_CONTRACT_ELITE_HP_FALLBACK = {
  1: 45,
  2: 70,
  3: 100,
  4: 140,
  5: 200,
}

var VYX_CONTRACT_NO_ORE_DIMS = {
  'thaumaturge:outer_lands': true,
  'divinerpg:arcana': true,
  'divinerpg:vethea': true,
}

var VYX_CONTRACT_DIM_NAMES = {
  'minecraft:overworld': 'the Overworld',
  'minecraft:the_nether': 'the Nether',
  'minecraft:the_end': 'the End',
  'twilightforest:twilight_forest': 'the Twilight Forest',
  'aether:the_aether': 'the Aether',
  'undergarden:undergarden': 'the Undergarden',
  'eternal_starlight:starlight': 'Eternal Starlight',
  'deeperdarker:otherside': 'the Otherside',
  'thaumaturge:outer_lands': 'the Outer Lands',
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
  'divinerpg:iceika': 'Iceika',
  'divinerpg:eden': 'Eden',
  'divinerpg:wildwood': 'the Wildwood',
  'divinerpg:apalachia': 'Apalachia',
  'divinerpg:skythern': 'Skythern',
  'divinerpg:mortum': 'Mortum',
  'divinerpg:arcana': 'Arcana',
  'divinerpg:vethea': 'Vethea',
}

// Tier 1-5 utility reward kits: never contain #vyx:realm_t1..5, #vyx:boss_t1..4, catalysts, or boss trophies.
// Each completion pays the tier's base utility + 1 random path supply (13 mods represented per tier;
// Tier 3-5 Co-op completions pay 2 distinct supplies!) + 1 bonus relics:relic_experience_bottle on co-op.
var VYX_CONTRACT_REWARDS = {
  1: {
    base: [
      { id: 'waystones:warp_dust', count: 2 },
      { id: 'apotheosis:gem_dust', count: 2 },
      { id: 'relics:relic_experience_bottle', count: 1 },
    ],
    supplies: [
      { id: 'create:andesite_alloy', count: 4 },
      { id: 'ars_nouveau:experience_gem', count: 3 },
      { id: 'malum:raw_soulstone', count: 3 },
      { id: 'goety:dark_fabric', count: 2 },
      { id: 'irons_spellbooks:common_ink', count: 2 },
      { id: 'pneumaticcraft:ingot_iron_compressed', count: 3 },
      { id: 'immersiveengineering:coal_coke', count: 4 },
      { id: 'enderio:conductive_alloy_ingot', count: 3 },
      { id: 'mekanism:ingot_osmium', count: 4 },
      { id: 'astralsorcery:aquamarine', count: 3 },
      { id: 'hexerei:dried_sage', count: 4 },
      { id: 'occultism:spirit_attuned_gem', count: 2 },
      { id: 'silentgear:crimson_iron_ingot', count: 3 },
    ],
  },
  2: {
    base: [
      { id: 'waystones:warp_dust', count: 3 },
      { id: 'apotheosis:gem_dust', count: 3 },
      { id: 'relics:relic_experience_bottle', count: 1 },
    ],
    supplies: [
      { id: 'create:brass_sheet', count: 3 },
      { id: 'ars_nouveau:source_berry_pie', count: 2 },
      { id: 'malum:blazing_quartz', count: 3 },
      { id: 'goety:jade', count: 2 },
      { id: 'irons_spellbooks:uncommon_ink', count: 2 },
      { id: 'pneumaticcraft:plastic', count: 4 },
      { id: 'immersiveengineering:component_iron', count: 2 },
      { id: 'enderio:energetic_alloy_ingot', count: 3 },
      { id: 'mekanism:alloy_infused', count: 3 },
      { id: 'astralsorcery:stardust', count: 3 },
      { id: 'hexerei:infused_fabric', count: 3 },
      { id: 'occultism:burnt_otherstone', count: 4 },
      { id: 'silentgear:blaze_gold_ingot', count: 3 },
    ],
  },
  3: {
    base: [
      { id: 'waystones:warp_dust', count: 3 },
      { id: 'apotheosis:gem_dust', count: 4 },
      { id: 'relics:relic_experience_bottle', count: 2 },
    ],
    supplies: [
      { id: 'create:polished_rose_quartz', count: 3 },
      { id: 'ars_nouveau:greater_experience_gem', count: 2 },
      { id: 'malum:alchemical_calx', count: 4 },
      { id: 'goety:magic_emerald', count: 2 },
      { id: 'irons_spellbooks:rare_ink', count: 2 },
      { id: 'pneumaticcraft:printed_circuit_board', count: 1 },
      { id: 'immersiveengineering:component_electronic', count: 2 },
      { id: 'enderio:vibrant_alloy_ingot', count: 2 },
      { id: 'mekanism:alloy_reinforced', count: 3 },
      { id: 'astralsorcery:starmetal_ingot', count: 2 },
      { id: 'hexerei:moon_dust', count: 3 },
      { id: 'occultism:iesnium_ingot', count: 2 },
      { id: 'silentgear:crimson_steel_ingot', count: 2 },
    ],
  },
  4: {
    base: [
      { id: 'waystones:warp_dust', count: 4 },
      { id: 'apotheosis:gem_dust', count: 5 },
      { id: 'relics:relic_experience_bottle', count: 2 },
    ],
    supplies: [
      { id: 'create:blaze_cake', count: 2 },
      { id: 'ars_nouveau:conjuration_essence', count: 2 },
      { id: 'malum:cthonic_gold_fragment', count: 3 },
      { id: 'goety:soul_emerald', count: 2 },
      { id: 'irons_spellbooks:blank_rune', count: 2 },
      { id: 'pneumaticcraft:advanced_pressure_tube', count: 4 },
      { id: 'immersiveengineering:component_electronic_adv', count: 2 },
      { id: 'enderio:end_steel_ingot', count: 2 },
      { id: 'mekanism:alloy_atomic', count: 3 },
      { id: 'astralsorcery:resonating_gem', count: 2 },
      { id: 'hexerei:blood_sigil', count: 1 },
      { id: 'occultism:afrit_essence', count: 1 },
      { id: 'silentgear:azure_electrum_ingot', count: 2 },
    ],
  },
  5: {
    base: [
      { id: 'waystones:warp_dust', count: 4 },
      { id: 'apotheosis:gem_dust', count: 6 },
      { id: 'relics:relic_experience_bottle', count: 3 },
    ],
    supplies: [
      { id: 'create:experience_nugget', count: 12 },
      { id: 'ars_nouveau:manipulation_essence', count: 3 },
      { id: 'malum:mnemonic_fragment', count: 3 },
      { id: 'goety:soul_ruby', count: 1 },
      { id: 'irons_spellbooks:mithril_scrap', count: 2 },
      { id: 'pneumaticcraft:capacitor', count: 4 },
      { id: 'immersiveengineering:plate_duroplast', count: 4 },
      { id: 'enderio:octadic_capacitor', count: 1 },
      { id: 'mekanism:elite_control_circuit', count: 2 },
      { id: 'astralsorcery:celestial_crystal', count: 1 },
      { id: 'hexerei:crystal_ball', count: 1 },
      { id: 'occultism:marid_essence', count: 1 },
      { id: 'silentgear:tyrian_steel_ingot', count: 1 },
    ],
  },
}

var VYX_CONTRACT_SOUL_DIMS = {
  'minecraft:overworld': true,
  'minecraft:the_nether': true,
  'twilightforest:twilight_forest': true,
  'undergarden:undergarden': true,
  'deeperdarker:otherside': true,
  'divinerpg:mortum': true,
  'thaumaturge:outer_lands': true,
}

var VYX_CONTRACT_SOUL_MODS = {
  vampirism: true,
  werewolves: true,
  goety: true,
  evilcraft: true,
  malum: true,
  graveyard: true,
  born_in_chaos_v1: true,
  neovitae: true,
  occultism: true,
}

var VYX_CONTRACT_MARINE_DIMS = {
  'minecraft:overworld': true,
  'undergarden:undergarden': true,
  'eternal_starlight:starlight': true,
}

var VYX_CONTRACT_MARINE_PREDATORS = {
  'minecraft:drowned': true,
  'minecraft:guardian': true,
  'minecraft:elder_guardian': true,
  'cataclysm:coralssus': true,
  'cataclysm:the_leviathan': true,
  'iceandfire:sea_serpent': true,
  'iceandfire:siren': true,
  'undergarden:gwib': true,
  'hybrid_aquatic:anglerfish': true,
  'hybrid_aquatic:barracuda': true,
  'hybrid_aquatic:bull_shark': true,
  'hybrid_aquatic:frilled_shark': true,
  'hybrid_aquatic:goblin_shark': true,
  'hybrid_aquatic:great_white_shark': true,
  'hybrid_aquatic:hammerhead_shark': true,
  'hybrid_aquatic:hound_shark': true,
  'hybrid_aquatic:karkinos': true,
  'hybrid_aquatic:lantern_shark': true,
  'hybrid_aquatic:moray_eel': true,
  'hybrid_aquatic:needlefish': true,
  'hybrid_aquatic:piranha': true,
  'hybrid_aquatic:sand_tiger_shark': true,
  'hybrid_aquatic:sixgill_shark': true,
  'hybrid_aquatic:sleeper_shark': true,
  'hybrid_aquatic:stingray': true,
  'hybrid_aquatic:thresher_shark': true,
}

var VYX_CONTRACT_AERIAL_MOBS = {
  'minecraft:phantom': true,
  'minecraft:ghast': true,
  'minecraft:blaze': true,
  'minecraft:vex': true,
  'minecraft:breeze': true,
  'minecraft:ender_dragon': true,
  'aether:zephyr': true,
  'deep_aether:baby_zephyr': true,
  'aether:valkyrie': true,
  'aether:cockatrice': true,
  'iceandfire:fire_dragon': true,
  'iceandfire:ice_dragon': true,
  'iceandfire:lightning_dragon': true,
  'iceandfire:stymphalian_bird': true,
  'iceandfire:amphithere': true,
  'born_in_chaos_v1:bloody_gadfly': true,
  'twilightforest:wraith': true,
  'twilightforest:carminite_ghastguard': true,
  'twilightforest:carminite_ghastling': true,
  'twilightforest:ur_ghast': true,
}

var VYX_CONTRACT_AERIAL_MOUNT_MODS = {
  immersive_aircraft: true,
  man_of_many_planes: true,
  hexerei: true,
  iceandfire: true,
  aether: true,
}

var VYX_CONTRACT_COLONY_FRIENDLY_TYPES = {
  'minecolonies:citizen': true,
  'minecolonies:visitor': true,
  'minecolonies:mercenary': true,
  'minecolonies:sittingentity': true,
  'minecolonies:cavalry_horse': true,
}

var vyxContractReady = false
var vyxContractErrOnce = {}
var vyxContractActiveByTeam = new Map() // teamKey -> contract object
var vyxContractCooldowns = new Map()    // teamKey -> readyAtTick
var vyxContractPlayerCooldowns = new Map() // starter uuid -> readyAtTick (blocks team-hop cooldown bypass)
var vyxContractPlacedOres = new Map()   // recently player-placed ores, so re-placing one never counts
var vyxContractRecentDeaths = new Map() // mobUuid -> tick
var vyxContractTickCounter = 0

function vyxContractErr(ctx, err) {
  if (!vyxContractErrOnce[ctx]) {
    vyxContractErrOnce[ctx] = true
    console.error('[Vyx WaystoneContracts] ' + ctx + ': ' + err)
  }
}

function vyxContractNow(levelOrServer) {
  if (typeof vyxCrestNow === 'function') {
    return vyxCrestNow(levelOrServer)
  }
  try {
    var srv = levelOrServer && typeof levelOrServer.overworld === 'function'
      ? levelOrServer
      : (levelOrServer && levelOrServer.server ? levelOrServer.server : null)
    if (srv) return Number(srv.overworld().getLevelData().getGameTime())
  } catch (e) {
    vyxContractErr('now', e)
  }
  return 0
}

function vyxContractIsFake(player) {
  if (!player) return true
  try {
    if (VyxContractFakePlayer && player instanceof VyxContractFakePlayer) return true
    if (typeof player.isFakePlayer === 'function' && player.isFakePlayer()) return true
  } catch (e) {
    vyxContractErr('isFake', e)
  }
  return false
}

function vyxContractPlayerName(player) {
  if (!player) return 'Someone'
  try {
    if (player.username) return String(player.username)
    if (typeof player.getName === 'function') return String(player.getName().getString())
  } catch (e) {
    vyxContractErr('playerName', e)
  }
  return 'Someone'
}

function vyxContractToArray(collection) {
  var out = []
  if (!collection) return out
  try {
    if (typeof collection.size === 'function' && typeof collection.get === 'function') {
      var n = Number(collection.size())
      for (var i = 0; i < n; i++) out.push(collection.get(i))
      return out
    }
    if (typeof collection.iterator === 'function') {
      var it = collection.iterator()
      while (it.hasNext()) out.push(it.next())
      return out
    }
    if (typeof collection.length === 'number') {
      for (var j = 0; j < collection.length; j++) out.push(collection[j])
      return out
    }
  } catch (e) {
    vyxContractErr('toArray', e)
  }
  return out
}

function vyxContractFormatTime(ticks) {
  var totalSec = Math.max(0, Math.ceil(Number(ticks) / 20))
  var mins = Math.floor(totalSec / 60)
  var secs = totalSec % 60
  return mins + ':' + (secs < 10 ? '0' : '') + secs
}

function vyxContractDimName(dimId) {
  if (VYX_CONTRACT_DIM_NAMES[dimId]) return VYX_CONTRACT_DIM_NAMES[dimId]
  if (typeof VYX_SURGE_DIM_NAMES !== 'undefined' && VYX_SURGE_DIM_NAMES && VYX_SURGE_DIM_NAMES[dimId]) {
    return VYX_SURGE_DIM_NAMES[dimId]
  }
  var idx = String(dimId).indexOf(':')
  var raw = idx >= 0 ? String(dimId).substring(idx + 1) : String(dimId)
  return raw.replace(/_/g, ' ')
}

function vyxContractDimTier(dimId) {
  var t = 1
  if (typeof VYX_DIM_BASE_TIER !== 'undefined' && VYX_DIM_BASE_TIER && VYX_DIM_BASE_TIER[dimId]) {
    t = Number(VYX_DIM_BASE_TIER[dimId])
  }
  if (t < 1) t = 1
  if (t > 5) t = 5
  return t
}

function vyxContractPlaySound(level, x, y, z, soundId, source, volume, pitch) {
  try {
    var rl = VyxContractRL.tryParse(soundId)
    if (!rl || !level) return
    var snd = VyxContractBuiltInReg.SOUND_EVENT.get(rl)
    if (snd) {
      level.playSound(null, x, y, z, snd, source || VyxContractSoundSource.PLAYERS, volume, pitch)
    }
  } catch (e) {
    vyxContractErr('playSound_' + soundId, e)
  }
}

function vyxContractActionBar(player, msg, colorHex) {
  try {
    player.displayClientMessage(Component.literal(msg).color(colorHex), true)
  } catch (e) {
    vyxContractErr('actionBar', e)
  }
}

// =========================================================================
// FTB TEAMS & TEAM MEMBER LOOKUPS
// =========================================================================
function vyxContractGetTeamKey(player) {
  if (!player) return ''
  if (VyxContractFTBTeams) {
    try {
      var api = VyxContractFTBTeams.api()
      if (api && api.isManagerLoaded()) {
        var mgr = api.getManager()
        if (mgr) {
          var opt = mgr.getTeamForPlayerID(player.uuid)
          if (opt && opt.isPresent()) {
            return 'ftb:' + String(opt.get().getId())
          }
        }
      }
    } catch (e) {
      vyxContractErr('ftbTeamKey', e)
    }
  }
  return 'solo:' + String(player.uuid)
}

function vyxContractOnlineTeamMembers(server, teamKey) {
  var result = []
  if (!server || !teamKey) return result
  var players = vyxContractToArray(server.players)
  for (var i = 0; i < players.length; i++) {
    var p = players[i]
    if (!p || p.isRemoved() || vyxContractIsFake(p)) continue
    if (vyxContractGetTeamKey(p) === teamKey) {
      result.push(p)
    }
  }
  return result
}

function vyxContractFindOnlinePlayer(server, uuidStr) {
  if (!server || !uuidStr) return null
  var players = vyxContractToArray(server.players)
  for (var i = 0; i < players.length; i++) {
    var p = players[i]
    if (p && !p.isRemoved() && String(p.uuid) === uuidStr) return p
  }
  return null
}

function vyxContractBroadcastTeam(server, teamKey, component) {
  var members = vyxContractOnlineTeamMembers(server, teamKey)
  for (var i = 0; i < members.length; i++) {
    try { members[i].tell(component) } catch (e) { vyxContractErr('broadcastTeam', e) }
  }
}

function vyxContractBroadcastActionBar(server, teamKey, text, colorHex) {
  var members = vyxContractOnlineTeamMembers(server, teamKey)
  for (var i = 0; i < members.length; i++) {
    vyxContractActionBar(members[i], text, colorHex)
  }
}

// =========================================================================
// OBJECTIVE SELECTION & DESCRIPTIONS
// =========================================================================
function vyxContractNoOresDim(dimId) {
  var s = String(dimId || '')
  if (VYX_CONTRACT_NO_ORE_DIMS[s]) return true
  if (s.indexOf('_orbit') >= 0) return true
  return false
}

function vyxContractIsOrbitDim(dimId) {
  return String(dimId || '').indexOf('_orbit') >= 0
}

function vyxContractNearMarineContext(level, player) {
  if (!level || !player) return false
  try {
    if (typeof player.isInWaterOrBubble === 'function' && player.isInWaterOrBubble()) return true
    var inv = player.inventory
    if (inv) {
      for (var i = 0; i < 9; i++) {
        var st = inv.getItem(i)
        if (!st || st.isEmpty()) continue
        var sid = String(st.id)
        if (sid.indexOf('aquamirae:') === 0 || sid.indexOf('hybrid_aquatic:') === 0 ||
            sid.indexOf('create_submarine:') === 0 || sid === 'minecraft:trident' || sid === 'minecraft:turtle_helmet') {
          return true
        }
      }
    }
    if (VyxContractBlockPos && typeof level.getBiome === 'function') {
      var px = Math.floor(Number(player.x))
      var py = Math.floor(Number(player.y))
      var pz = Math.floor(Number(player.z))
      var offsets = [[0, 0], [48, 0], [-48, 0], [0, 48], [0, -48], [96, 0], [-96, 0], [0, 96], [0, -96]]
      for (var o = 0; o < offsets.length; o++) {
        var sx = px + offsets[o][0]
        var sz = pz + offsets[o][1]
        if (typeof level.hasChunk === 'function' && !level.hasChunk(sx >> 4, sz >> 4)) continue
        var bHolder = level.getBiome(new VyxContractBlockPos(sx, py, sz))
        if (bHolder && typeof bHolder.unwrapKey === 'function') {
          var bOpt = bHolder.unwrapKey()
          if (bOpt && bOpt.isPresent()) {
            var bName = String(bOpt.get().location()).toLowerCase()
            if (bName.indexOf('ocean') >= 0 || bName.indexOf('river') >= 0 || bName.indexOf('swamp') >= 0 ||
                bName.indexOf('beach') >= 0 || bName.indexOf('abyss') >= 0 || bName.indexOf('sea') >= 0 ||
                bName.indexOf('mangrove') >= 0 || bName.indexOf('lagoon') >= 0) {
              return true
            }
          }
        }
      }
    }
  } catch (e) {
    vyxContractErr('marineContext', e)
  }
  return false
}

function vyxContractNearColony(level, bx, by, bz, maxDist) {
  if (!VyxContractColonyMgr || !VyxContractBlockPos || !level) return false
  try {
    var mgr = VyxContractColonyMgr.getInstance()
    if (!mgr) return false
    var bp = new VyxContractBlockPos(Math.floor(bx), Math.floor(by), Math.floor(bz))
    var col = mgr.getClosestColony(level, bp)
    if (!col) return false
    if (typeof col.isCoordInColony === 'function' && col.isCoordInColony(level, bp)) return true
    var center = typeof col.getCenter === 'function' ? col.getCenter() : null
    if (!center) return false
    var dx = Number(center.getX()) - bx
    var dz = Number(center.getZ()) - bz
    return (dx * dx + dz * dz) <= (maxDist * maxDist)
  } catch (e) {
    vyxContractErr('nearColony', e)
    return false
  }
}

function vyxContractIsAerialDim(dimId) {
  var s = String(dimId || '')
  if (vyxContractIsOrbitDim(s)) return false
  if (s === 'aether:the_aether' || s === 'minecraft:the_end' || s === 'minecraft:the_nether' || s === 'minecraft:overworld') return true
  if (s.indexOf('stellaris:') === 0 || s.indexOf('ad_astra:') === 0) return true
  return false
}

function vyxContractEligibleObjectives(dimId, level, player, block) {
  var s = String(dimId || '')
  var list = [{ type: 'hostiles', goal: 12 }]
  // Vethea keeps its own difficulty, so its mobs never get the traits that make an elite.
  if (s !== 'divinerpg:vethea') list.push({ type: 'elites', goal: 2 })
  if (typeof global.VYX_RESONANCE !== 'undefined' && global.VYX_RESONANCE) {
    list.push({ type: 'resonance', goal: 4 })
  }
  if (!vyxContractNoOresDim(s)) {
    list.push({ type: 'ores', goal: 20 })
  }
  if (VYX_CONTRACT_MARINE_DIMS[s] && vyxContractNearMarineContext(level, player)) {
    list.push({ type: 'marine_hunt', goal: 8 })
  }
  if (block && vyxContractNearColony(level, Number(block.x), Number(block.y), Number(block.z), 192)) {
    list.push({ type: 'colony_defense', goal: 6 })
  }
  if (VYX_CONTRACT_SOUL_DIMS[s]) {
    list.push({ type: 'soul_blood_harvest', goal: 10 })
  }
  if (vyxContractIsAerialDim(s)) {
    list.push({ type: 'aerial_patrol', goal: 8 })
  }
  if (!vyxContractIsOrbitDim(s)) {
    list.push({ type: 'dungeon_clear', goal: 10 })
  }
  return list
}

function vyxContractObjectiveDesc(type, goal) {
  if (type === 'resonance') return 'Trigger ' + goal + ' Elemental Resonances'
  if (type === 'hostiles') return 'Defeat ' + goal + ' hostile mobs'
  if (type === 'elites') return 'Defeat ' + goal + ' elite mobs'
  if (type === 'ores') return 'Mine ' + goal + ' natural ore blocks'
  if (type === 'marine_hunt') return 'Defeat ' + goal + ' aquatic or abyssal threats'
  if (type === 'colony_defense') return 'Slay ' + goal + ' raiders or colony threats'
  if (type === 'soul_blood_harvest') return 'Reap ' + goal + ' undead, dark, or bloodbound foes'
  if (type === 'aerial_patrol') return 'Down ' + goal + ' flying or high-altitude hostiles'
  if (type === 'dungeon_clear') return 'Clear ' + goal + ' dungeon or structure defenders'
  return 'Complete objective (' + goal + ')'
}

function vyxContractObjectiveShort(type) {
  if (type === 'resonance') return 'Resonances'
  if (type === 'hostiles') return 'Hostiles'
  if (type === 'elites') return 'Elites'
  if (type === 'ores') return 'Ores'
  if (type === 'marine_hunt') return 'Marine Hunt'
  if (type === 'colony_defense') return 'Colony Defense'
  if (type === 'soul_blood_harvest') return 'Soul Harvest'
  if (type === 'aerial_patrol') return 'Aerial Patrol'
  if (type === 'dungeon_clear') return 'Dungeon Delve'
  return 'Contract'
}

function vyxContractNotifyWaypoints(server, teamKey) {
  try {
    var ws = global.VYX_WAYPOINT_SYNC
    if (!ws) return
    if (typeof ws.syncContractForTeam === 'function') {
      ws.syncContractForTeam(server, teamKey)
    } else if (typeof ws.broadcast === 'function') {
      ws.broadcast(server, 'contracts', teamKey)
    }
  } catch (e) {
    vyxContractErr('waypointSync', e)
  }
}

function vyxContractGrantSkillsXp(player, objType, tier, isCoop) {
  if (!player || vyxContractIsFake(player)) return
  try {
    var fallbackPath = 'primordial'
    if (objType === 'resonance') fallbackPath = 'archmage'
    else if (objType === 'soul_blood_harvest') fallbackPath = 'occultist'
    else if (objType === 'elites' || objType === 'colony_defense' || objType === 'dungeon_clear') fallbackPath = 'warrior'
    var xpAmt = 40 + Number(tier || 1) * 25 + (isCoop ? 15 : 0)
    if (global.VYX_SKILLS_HOOKS && typeof global.VYX_SKILLS_HOOKS.grant === 'function') {
      global.VYX_SKILLS_HOOKS.grant(player, fallbackPath, xpAmt, 'waystone_contract')
    } else if (typeof global.vyxGrantSkillXp === 'function') {
      global.vyxGrantSkillXp(player, fallbackPath, xpAmt, 'waystone_contract')
    }
  } catch (e) {
    vyxContractErr('skillsHook', e)
  }
}

function vyxContractIsWaystone(block) {
  if (!block) return false
  try {
    if (typeof block.hasTag === 'function' && block.hasTag(VYX_CONTRACT_WAYSTONE_TAG_RL)) {
      return true
    }
  } catch (e) {
    vyxContractErr('waystoneTag', e)
  }
  return Boolean(VYX_CONTRACT_WAYSTONE_IDS[String(block.id)])
}

function vyxContractIsOreBlock(block) {
  if (!block) return false
  try {
    if (typeof block.hasTag === 'function') {
      return Boolean(block.hasTag(VYX_CONTRACT_ORE_TAG_RL))
    }
  } catch (e) {
    vyxContractErr('oreTag', e)
  }
  return false
}

// =========================================================================
// PERSISTENT STATE & PENDING OFFLINE/DEAD REWARDS (LIKE vyxPayPendingCache)
// =========================================================================
function vyxContractSaveState(server) {
  if (!server || !server.persistentData) return
  try {
    var sp = server.persistentData
    var activeObj = {}
    vyxContractActiveByTeam.forEach(function (c, key) {
      activeObj[key] = c
    })
    sp.putString(VYX_CONTRACT_SP_ACTIVE, JSON.stringify(activeObj))

    var now = vyxContractNow(server)
    var cdObj = {}
    vyxContractCooldowns.forEach(function (readyAt, key) {
      if (readyAt > now && (readyAt - now) <= VYX_CONTRACT_COOLDOWN_TICKS) {
        cdObj[key] = readyAt
      }
    })
    sp.putString(VYX_CONTRACT_SP_COOLDOWNS, JSON.stringify(cdObj))

    var pcdObj = {}
    vyxContractPlayerCooldowns.forEach(function (pReadyAt, pKey) {
      if (pReadyAt > now && (pReadyAt - now) <= VYX_CONTRACT_COOLDOWN_TICKS) {
        pcdObj[pKey] = pReadyAt
      }
    })
    sp.putString(VYX_CONTRACT_SP_PLAYER_COOLDOWNS, JSON.stringify(pcdObj))
  } catch (e) {
    vyxContractErr('saveState', e)
  }
}

// Player-placed ores must survive restarts: otherwise quit-and-rejoin would let
// pre-placed Silk Touch ores count toward a later ore contract.
function vyxContractSavePlacedOres(server) {
  if (!server || !server.persistentData) return
  try {
    var placedArr = []
    vyxContractPlacedOres.forEach(function (placedVal, placedKey) { placedArr.push(placedKey) })
    server.persistentData.putString(VYX_CONTRACT_SP_PLACED, JSON.stringify(placedArr))
  } catch (e) {
    vyxContractErr('savePlacedOres', e)
  }
}

function vyxContractQueuePending(server, uuidStr, items, message) {
  if (!server || !server.persistentData || !uuidStr) return
  try {
    var sp = server.persistentData
    var key = VYX_CONTRACT_SP_PENDING_PREFIX + uuidStr
    var list = []
    if (sp.contains(key)) {
      var raw = String(sp.getString(key) || '')
      if (raw) {
        var parsed = JSON.parse(raw)
        if (Array.isArray(parsed)) list = parsed
      }
    }
    if (list.length >= VYX_CONTRACT_MAX_PENDING_QUEUE) {
      // Keep every package: dropping the oldest would silently delete a reward.
      vyxContractErr('pendingQueueCap', 'pending queue full for ' + uuidStr + ' (' + list.length + ' packages); keeping all packages')
    }
    list.push({ items: items, message: message })
    sp.putString(key, JSON.stringify(list))
  } catch (e) {
    vyxContractErr('queuePending', e)
  }
}

function vyxContractGiveItemsToPlayer(player, items, message) {
  if (!player || !player.isAlive()) return false
  try {
    for (var giveIdx = 0; giveIdx < items.length; giveIdx++) {
      var giveEntry = items[giveIdx]
      if (!giveEntry || !giveEntry.id || !giveEntry.count) continue
      try {
        var giveStack = Item.of(giveEntry.id, giveEntry.count)
        if (!giveStack.isEmpty()) {
          // inventory.add shrinks the stack by what fit; drop any remainder at the feet.
          player.inventory.add(giveStack)
          if (!giveStack.isEmpty() && player.block) {
            player.block.popItem(giveStack)
          }
        }
      } catch (giveErr) {
        vyxContractErr('giveItem_' + giveEntry.id, giveErr)
      }
    }
    if (message) {
      player.tell(
        Component.literal('[Waystone Contract] ').color(0x55FFFF)
          .append(Component.literal(message).color(0x55FF55))
      )
    }
    vyxContractPlaySound(
      player.level,
      Number(player.x),
      Number(player.y),
      Number(player.z),
      'minecraft:entity.player.levelup',
      VyxContractSoundSource.PLAYERS,
      0.75,
      1.2
    )
    return true
  } catch (e) {
    vyxContractErr('giveItems', e)
    return false
  }
}

function vyxContractPayPending(player) {
  if (!player || !player.isAlive() || !player.server || !player.server.persistentData) return
  if (vyxContractIsFake(player)) return
  try {
    var key = VYX_CONTRACT_SP_PENDING_PREFIX + String(player.uuid)
    var sp = player.server.persistentData
    if (!sp.contains(key)) return
    var raw = String(sp.getString(key) || '')
    sp.remove(key)
    if (!raw) return
    var list = JSON.parse(raw)
    if (!Array.isArray(list)) return
    for (var payIdx = 0; payIdx < list.length; payIdx++) {
      try {
        var payPkg = list[payIdx]
        if (payPkg && Array.isArray(payPkg.items)) {
          vyxContractGiveItemsToPlayer(player, payPkg.items, payPkg.message || 'Received pending contract reward.')
        }
      } catch (payErr) {
        vyxContractErr('payPendingPkg', payErr)
      }
    }
  } catch (e) {
    vyxContractErr('payPending', e)
  }
}

function vyxContractLoadState(server) {
  if (!server || !server.persistentData) return
  try {
    var sp = server.persistentData
    var now = vyxContractNow(server)

    vyxContractCooldowns.clear()
    if (sp.contains(VYX_CONTRACT_SP_COOLDOWNS)) {
      var cdRaw = String(sp.getString(VYX_CONTRACT_SP_COOLDOWNS) || '')
      if (cdRaw) {
        var cdObj = JSON.parse(cdRaw)
        var cdKeys = Object.keys(cdObj || {})
        for (var c = 0; c < cdKeys.length; c++) {
          var ck = cdKeys[c]
          var readyAt = Number(cdObj[ck] || 0)
          if (readyAt > now && (readyAt - now) <= VYX_CONTRACT_COOLDOWN_TICKS) {
            vyxContractCooldowns.set(ck, readyAt)
          }
        }
      }
    }

    vyxContractPlayerCooldowns.clear()
    if (sp.contains(VYX_CONTRACT_SP_PLAYER_COOLDOWNS)) {
      var pcdRaw = String(sp.getString(VYX_CONTRACT_SP_PLAYER_COOLDOWNS) || '')
      if (pcdRaw) {
        var pcdObj = JSON.parse(pcdRaw)
        var pcdKeys = Object.keys(pcdObj || {})
        for (var pc = 0; pc < pcdKeys.length; pc++) {
          var pck = pcdKeys[pc]
          var pReadyAt = Number(pcdObj[pck] || 0)
          if (pReadyAt > now && (pReadyAt - now) <= VYX_CONTRACT_COOLDOWN_TICKS) {
            vyxContractPlayerCooldowns.set(pck, pReadyAt)
          }
        }
      }
    }

    vyxContractPlacedOres.clear()
    if (sp.contains(VYX_CONTRACT_SP_PLACED)) {
      var placedRaw = String(sp.getString(VYX_CONTRACT_SP_PLACED) || '')
      if (placedRaw) {
        var placedArr = JSON.parse(placedRaw)
        if (Array.isArray(placedArr)) {
          for (var plIdx = 0; plIdx < placedArr.length && vyxContractPlacedOres.size < VYX_CONTRACT_MAX_PLACED_ORES; plIdx++) {
            vyxContractPlacedOres.set(String(placedArr[plIdx]), true)
          }
        }
      }
    }

    vyxContractActiveByTeam.clear()

    if (sp.contains(VYX_CONTRACT_SP_ACTIVE)) {
      var actRaw = String(sp.getString(VYX_CONTRACT_SP_ACTIVE) || '')
      if (actRaw) {
        var actObj = JSON.parse(actRaw)
        var keys = Object.keys(actObj || {})
        for (var i = 0; i < keys.length; i++) {
          var k = keys[i]
          var rec = actObj[k]
          if (!rec || !rec.teamKey) continue
          // Contracts run on game time, so one carries on where it was after a restart or /reload.
          if (now < Number(rec.expiresAt || 0)) {
            vyxContractActiveByTeam.set(k, rec)
          } else {
            // Expired while the server was down: the normal cooldown still applies from expiry time.
            var expiredReadyAt = Number(rec.expiresAt || 0) + VYX_CONTRACT_COOLDOWN_TICKS
            if (expiredReadyAt > now) {
              vyxContractCooldowns.set(k, expiredReadyAt)
              if (rec.starterUuid) vyxContractPlayerCooldowns.set(String(rec.starterUuid), expiredReadyAt)
            }
          }
        }
      }
    }

    vyxContractSaveState(server)
  } catch (e) {
    vyxContractErr('loadState', e)
  }
}

// =========================================================================
// CONTRACT COMPLETION, TIMEOUT & PROGRESS
// =========================================================================
function vyxContractBuildRewardKit(tier, isCoop, supplyIndex, supplyIndex2) {
  var cfg = VYX_CONTRACT_REWARDS[tier] || VYX_CONTRACT_REWARDS[1]
  var items = []
  var i
  for (i = 0; i < cfg.base.length; i++) {
    items.push({ id: cfg.base[i].id, count: cfg.base[i].count })
  }
  if (cfg.supplies && cfg.supplies.length > 0) {
    var idx = (typeof supplyIndex === 'number' && supplyIndex >= 0)
      ? (supplyIndex % cfg.supplies.length)
      : Math.floor(Math.random() * cfg.supplies.length)
    items.push({ id: cfg.supplies[idx].id, count: cfg.supplies[idx].count })
    if (isCoop && tier >= 3 && cfg.supplies.length > 1) {
      var idx2 = (typeof supplyIndex2 === 'number' && supplyIndex2 >= 0)
        ? (supplyIndex2 % cfg.supplies.length)
        : ((idx + 1 + Math.floor(Math.random() * (cfg.supplies.length - 1))) % cfg.supplies.length)
      if (idx2 !== idx) {
        items.push({ id: cfg.supplies[idx2].id, count: cfg.supplies[idx2].count })
      }
    }
  }
  if (isCoop) {
    var addedBottle = false
    for (i = 0; i < items.length; i++) {
      if (items[i].id === 'relics:relic_experience_bottle') {
        items[i].count += 1
        addedBottle = true
        break
      }
    }
    if (!addedBottle) {
      items.push({ id: 'relics:relic_experience_bottle', count: 1 })
    }
  }
  return items
}

function vyxContractSetCooldown(teamKey, now) {
  // Prune expired cooldowns if map grows.
  if (vyxContractCooldowns.size > 128) {
    vyxContractCooldowns.forEach(function (readyAt, k) {
      if (now >= readyAt) vyxContractCooldowns.delete(k)
    })
  }
  vyxContractCooldowns.set(teamKey, now + VYX_CONTRACT_COOLDOWN_TICKS)
}

function vyxContractReadCooldownRemaining(teamKey, now) {
  var readyAt = vyxContractCooldowns.get(teamKey) || 0
  if (readyAt <= 0) return 0
  if (readyAt - now > VYX_CONTRACT_COOLDOWN_TICKS) {
    vyxContractCooldowns.delete(teamKey)
    return 0
  }
  if (now >= readyAt) {
    vyxContractCooldowns.delete(teamKey)
    return 0
  }
  return readyAt - now
}

// The starter keeps a personal cooldown even after leaving the team, so
// leaving and rejoining a team cannot skip the wait between contracts.
function vyxContractSetPlayerCooldown(uuidStr, now) {
  if (!uuidStr) return
  if (vyxContractPlayerCooldowns.size > 256) {
    vyxContractPlayerCooldowns.forEach(function (pReadyAt2, pKey2) {
      if (now >= pReadyAt2) vyxContractPlayerCooldowns.delete(pKey2)
    })
  }
  vyxContractPlayerCooldowns.set(String(uuidStr), now + VYX_CONTRACT_COOLDOWN_TICKS)
}

function vyxContractReadPlayerCooldownRemaining(uuidStr, now) {
  if (!uuidStr) return 0
  var pReadyAt3 = vyxContractPlayerCooldowns.get(String(uuidStr)) || 0
  if (pReadyAt3 <= 0) return 0
  if (pReadyAt3 - now > VYX_CONTRACT_COOLDOWN_TICKS) {
    vyxContractPlayerCooldowns.delete(String(uuidStr))
    return 0
  }
  if (now >= pReadyAt3) {
    vyxContractPlayerCooldowns.delete(String(uuidStr))
    return 0
  }
  return pReadyAt3 - now
}

function vyxContractComplete(server, contract, now) {
  vyxContractActiveByTeam.delete(contract.teamKey)
  vyxContractSetCooldown(contract.teamKey, now)
  vyxContractSetPlayerCooldown(contract.starterUuid, now)

  var contributors = Object.keys(contract.contributors || {})
  if (contributors.length === 0 && contract.starterUuid) {
    contributors.push(contract.starterUuid)
  }
  var isCoop = contributors.length >= 2
  var cfg = VYX_CONTRACT_REWARDS[contract.tier] || VYX_CONTRACT_REWARDS[1]
  var supLen = (cfg.supplies && cfg.supplies.length > 0) ? cfg.supplies.length : 1
  var supplyIndex = Math.floor(Math.random() * supLen)
  var supplyIndex2 = supLen > 1 ? ((supplyIndex + 1 + Math.floor(Math.random() * (supLen - 1))) % supLen) : -1
  var desc = vyxContractObjectiveDesc(contract.type, contract.goal)

  vyxContractBroadcastTeam(
    server,
    contract.teamKey,
    Component.literal('[Waystone Contract] ').color(0x55FFFF)
      .append(Component.literal('Complete! ' + desc + ' finished. ' + (isCoop ? 'Co-op bonus (+1 Relic XP bottle' + (contract.tier >= 3 ? ' & bonus path supply' : '') + ') awarded!' : 'Rewards delivered.')).color(0x55FF55))
  )

  var rewardNote = 'Tier ' + contract.tier + ' contract reward delivered' + (isCoop ? ' (includes co-op bonus).' : '.')
  for (var i = 0; i < contributors.length; i++) {
    var uuidStr = contributors[i]
    var kit = vyxContractBuildRewardKit(contract.tier, isCoop, supplyIndex, supplyIndex2)
    var p = vyxContractFindOnlinePlayer(server, uuidStr)
    if (p && p.isAlive()) {
      vyxContractGiveItemsToPlayer(p, kit, rewardNote)
      vyxContractGrantSkillsXp(p, contract.type, contract.tier, isCoop)
    } else {
      vyxContractQueuePending(server, uuidStr, kit, rewardNote)
    }
  }

  vyxContractSaveState(server)
  vyxContractNotifyWaypoints(server, contract.teamKey)
}

function vyxContractExpire(server, contract, now) {
  vyxContractActiveByTeam.delete(contract.teamKey)
  vyxContractSetCooldown(contract.teamKey, now)
  vyxContractSetPlayerCooldown(contract.starterUuid, now)

  var desc = vyxContractObjectiveDesc(contract.type, contract.goal)
  vyxContractBroadcastTeam(
    server,
    contract.teamKey,
    Component.literal('[Waystone Contract] ').color(0x55FFFF)
      .append(Component.literal('Expired: ' + desc + ' (' + contract.progress + '/' + contract.goal + '). Next contract available in 12:00.').color(0xFF5555))
  )

  vyxContractSaveState(server)
  vyxContractNotifyWaypoints(server, contract.teamKey)
}

function vyxContractAdvance(server, player, expectedType, extraContributor) {
  if (!server || !player || vyxContractIsFake(player)) return false
  var teamKey = vyxContractGetTeamKey(player)
  var contract = vyxContractActiveByTeam.get(teamKey)
  if (!contract || contract.type !== expectedType) return false

  var now = vyxContractNow(server)
  if (now >= contract.expiresAt) {
    vyxContractExpire(server, contract, now)
    return false
  }

  // Progress must happen in the contract's dimension so low-tier realms cannot farm high-tier kits.
  if (player.level && String(player.level.dimension) !== contract.dim) return false

  contract.progress += 1
  if (!contract.contributors) contract.contributors = {}
  contract.contributors[String(player.uuid)] = true

  if (extraContributor && !vyxContractIsFake(extraContributor) && vyxContractGetTeamKey(extraContributor) === teamKey) {
    contract.contributors[String(extraContributor.uuid)] = true
  }

  if (contract.progress >= contract.goal) {
    vyxContractComplete(server, contract, now)
    return true
  }

  var remStr = vyxContractFormatTime(contract.expiresAt - now)
  var bar = 'Contract: ' + vyxContractObjectiveShort(contract.type) + ' ' + contract.progress + '/' + contract.goal + ' (' + remStr + ')'
  vyxContractBroadcastActionBar(server, teamKey, bar, 0x55FFFF)
  vyxContractSaveState(server)
  vyxContractNotifyWaypoints(server, teamKey)
  return true
}

// =========================================================================
// MOB CLASSIFICATION (HOSTILE & L2HOSTILITY ELITE CHECK)
// =========================================================================
function vyxContractIsExcludedMob(entity) {
  if (!entity || !entity.isLiving() || entity.isPlayer()) return true
  if (entity.persistentData) {
    if (entity.persistentData.getBoolean('vyx_surge_mob')) return true
    if (entity.persistentData.getBoolean('vyx_surge_miniboss')) return true
  }
  if (global.vyxIsPlayerServantOrPet && global.vyxIsPlayerServantOrPet(entity)) return true
  try {
    if (typeof entity.isTame === 'function' && entity.isTame()) return true
    if (typeof entity.getOwnerUUID === 'function' && entity.getOwnerUUID() != null) return true
  } catch (e) {
    vyxContractErr('tameCheck', e)
  }

  // Exclude L2Hostility-summoned/minion mobs.
  if (VyxContractLHMiscs) {
    try {
      var opt = VyxContractLHMiscs.MOB.type().getExisting(entity)
      if (opt && opt.isPresent()) {
        var cap = opt.get()
        if (cap.summoned || cap.minion || (typeof cap.isSummoned === 'function' && cap.isSummoned())) {
          return true
        }
      }
    } catch (le) {
      vyxContractErr('l2hExcludeCheck', le)
    }
  }
  return false
}

function vyxContractIsHostileMob(entity) {
  if (vyxContractIsExcludedMob(entity)) return false
  if (typeof entity.isMonster === 'function' && entity.isMonster()) return true
  if (VyxContractEnemy && entity instanceof VyxContractEnemy) return true
  if (global.vyxGetBossDef && global.vyxGetBossDef(entity)) return true
  return false
}

function vyxContractIsEliteMob(entity, tier) {
  if (!vyxContractIsHostileMob(entity)) return false

  // Bosses always count as elites, even when Hostility leaves them traitless.
  try {
    if (global.vyxGetBossDef && global.vyxGetBossDef(entity)) return true
  } catch (bossErr) {
    vyxContractErr('bossDefElite', bossErr)
  }

  // Primary: L2Hostility MobTraitCap attachment via LHMiscs.MOB.type().getExisting(entity).
  if (VyxContractLHMiscs) {
    try {
      var opt = VyxContractLHMiscs.MOB.type().getExisting(entity)
      if (opt && opt.isPresent()) {
        var cap = opt.get()
        // Hostility classified this mob: traits decide, no HP fallback.
        return !!(cap && cap.traits && Number(cap.traits.size()) > 0)
      }
      // No attachment (Hostility never processed this mob): fall through to the HP check.
    } catch (e) {
      vyxContractErr('l2hTraitCheck', e)
    }
  }

  // Fallback if L2Hostility attachment is absent: tier max-HP threshold.
  var threshold = VYX_CONTRACT_ELITE_HP_FALLBACK[tier] || 45
  return Number(entity.getMaxHealth()) >= threshold
}

function vyxContractSpawnTypeStr(entity) {
  try {
    if (typeof entity.getSpawnType === 'function') return String(entity.getSpawnType() || '')
  } catch (e) { /* non-mob */ }
  return ''
}

function vyxContractIsSpawnerBorn(entity) {
  var st = vyxContractSpawnTypeStr(entity)
  return st === 'SPAWNER' || st === 'TRIAL_SPAWNER'
}

function vyxContractMatchesMarineHunt(entity, killer) {
  if (vyxContractIsExcludedMob(entity) || vyxContractIsSpawnerBorn(entity)) return false
  var id = String(entity.type)
  if (id.indexOf('aquamirae:') === 0) return true
  if (VYX_CONTRACT_MARINE_PREDATORS[id]) return true
  if (id.indexOf('cataclysm:deepling') === 0) return true
  if (id.indexOf('eternal_starlight:tangled') === 0) return true
  if (vyxContractIsHostileMob(entity)) {
    try {
      var entWet = typeof entity.isInWaterOrBubble === 'function' && entity.isInWaterOrBubble()
      var killerWet = killer && typeof killer.isInWaterOrBubble === 'function' && killer.isInWaterOrBubble()
      if (entWet || killerWet) return true
    } catch (e) { vyxContractErr('marineWetCheck', e) }
  }
  return false
}

function vyxContractMatchesColonyDefense(entity) {
  if (vyxContractIsExcludedMob(entity) || vyxContractIsSpawnerBorn(entity)) return false
  var st = vyxContractSpawnTypeStr(entity)
  if (st === 'MOB_SUMMONED') return false
  var id = String(entity.type)
  if (VYX_CONTRACT_COLONY_FRIENDLY_TYPES[id]) return false
  if (id.indexOf('minecolonies:') === 0) {
    if (id.indexOf('pirate') >= 0 || id.indexOf('barbarian') >= 0 || id.indexOf('amazon') >= 0 ||
        id.indexOf('mummy') >= 0 || id.indexOf('norsemen') >= 0 || id.indexOf('pharao') >= 0 ||
        id.indexOf('shieldmaiden') >= 0) {
      return true
    }
    return false
  }
  if (!vyxContractIsHostileMob(entity)) return false
  try {
    if (VyxContractEntityTypeTags && VyxContractEntityTypeTags.RAIDERS && entity.getType().is(VyxContractEntityTypeTags.RAIDERS)) {
      return true
    }
  } catch (re) { vyxContractErr('raiderTagCheck', re) }
  return vyxContractNearColony(entity.level, Number(entity.x), Number(entity.y), Number(entity.z), 128)
}

function vyxContractMatchesSoulBloodHarvest(entity, killer) {
  if (vyxContractIsExcludedMob(entity) || vyxContractIsSpawnerBorn(entity)) return false
  var st = vyxContractSpawnTypeStr(entity)
  if (st === 'BREEDING' || st === 'MOB_SUMMONED') return false
  var id = String(entity.type)
  if (id.indexOf('neovitae:necromancy_summon') === 0) return false
  if (!vyxContractIsHostileMob(entity)) return false

  try {
    if (VyxContractEntityTypeTags && VyxContractEntityTypeTags.UNDEAD && entity.getType().is(VyxContractEntityTypeTags.UNDEAD)) return true
    if (typeof entity.isInvertedHealAndHarm === 'function' && entity.isInvertedHealAndHarm()) return true
  } catch (ue) { vyxContractErr('undeadCheck', ue) }

  var colon = id.indexOf(':')
  var modId = colon > 0 ? id.substring(0, colon) : 'minecraft'
  if (VYX_CONTRACT_SOUL_MODS[modId]) return true

  try {
    var main = killer ? killer.mainHandItem : null
    if (main && !main.isEmpty()) {
      var wid = String(main.id)
      if ((wid.indexOf('malum:') === 0 && wid.indexOf('scythe') >= 0) ||
          (wid.indexOf('neovitae:') === 0 && (wid.indexOf('dagger') >= 0 || wid.indexOf('sentient_') >= 0)) ||
          wid.indexOf('vampirism:') === 0 || wid.indexOf('evilcraft:') === 0) {
        return true
      }
    }
  } catch (we) { vyxContractErr('soulWeaponCheck', we) }
  return false
}

function vyxContractMatchesAerialPatrol(entity, killer) {
  if (vyxContractIsExcludedMob(entity) || vyxContractIsSpawnerBorn(entity)) return false
  if (!vyxContractIsHostileMob(entity)) return false
  var id = String(entity.type)
  if (VYX_CONTRACT_AERIAL_MOBS[id]) return true
  try {
    if (!entity.onGround() && Number(entity.y) >= 100) return true
    if (killer) {
      if (typeof killer.isFallFlying === 'function' && killer.isFallFlying()) return true
      var veh = typeof killer.getVehicle === 'function' ? killer.getVehicle() : null
      if (veh) {
        var vid = String(veh.type)
        var vColon = vid.indexOf(':')
        var vMod = vColon > 0 ? vid.substring(0, vColon) : ''
        if (VYX_CONTRACT_AERIAL_MOUNT_MODS[vMod]) return true
      }
    }
  } catch (ae) { vyxContractErr('aerialCheck', ae) }
  return false
}

function vyxContractIsInDungeonStructure(level, entity) {
  if (!level || !entity) return false
  try {
    if (entity.persistentData && entity.persistentData.getBoolean('vyx_dungeon_scaled')) return true
    if (typeof level.structureManager !== 'function') return false
    var sm = level.structureManager()
    if (!sm) return false
    var structs = sm.getAllStructuresAt(entity.blockPosition())
    if (!structs || Number(structs.size()) === 0) return false
    var structReg = null
    if (VyxContractRegistries && typeof level.registryAccess === 'function') {
      try { structReg = level.registryAccess().registryOrThrow(VyxContractRegistries.STRUCTURE) } catch (re) { /* fallback */ }
    }
    var it = structs.keySet().iterator()
    while (it.hasNext()) {
      var stObj = it.next()
      var keyStr = structReg ? String(structReg.getKey(stObj) || '') : ''
      if (keyStr.indexOf('minecraft:village') === 0 || keyStr.indexOf('towns_and_towers:') === 0) continue
      return true
    }
  } catch (e) {
    vyxContractErr('dungeonStructCheck', e)
  }
  return false
}

function vyxContractMatchesDungeonClear(server, entity, contract) {
  if (vyxContractIsExcludedMob(entity)) return false
  if (!vyxContractIsHostileMob(entity)) return false
  if (!vyxContractIsInDungeonStructure(entity.level, entity)) return false

  // Block spawner grinders inside FTB claims / colonies / near beds
  if (vyxContractIsSpawnerBorn(entity)) {
    if (typeof vyxIsProtectedPosition === 'function' &&
        vyxIsProtectedPosition(server, entity.level, Number(entity.x), Number(entity.y), Number(entity.z))) {
      return false
    }
  }

  // Per-chunk cap of 4 kills per contract so a single-room grinder cannot complete the delve
  if (!contract.chunkCounts) contract.chunkCounts = {}
  var ck = (Math.floor(Number(entity.x)) >> 4) + ',' + (Math.floor(Number(entity.z)) >> 4)
  var curCnt = Number(contract.chunkCounts[ck] || 0)
  if (curCnt >= 4) return false
  contract.chunkCounts[ck] = curCnt + 1
  return true
}

// =========================================================================
// STARTING A CONTRACT (SNEAK + RIGHT-CLICK WAYSTONE WITH WARP DUST)
// =========================================================================
function vyxContractHandleRightClick(event) {
  var level = event.level
  if (!level || level.isClientSide()) return false
  if (String(event.hand) !== 'MAIN_HAND') return false

  var player = event.player
  if (!player || vyxContractIsFake(player) || player.isSpectator()) return false
  // Normal right-click teleports; only sneak + right-click with warp_dust starts a contract.
  if (!player.isShiftKeyDown()) return false

  var item = event.item
  if (!item || item.isEmpty() || String(item.id) !== 'waystones:warp_dust') return false

  var block = event.block
  if (!vyxContractIsWaystone(block)) return false

  var server = level.server
  if (!server) return false
  var now = vyxContractNow(server)
  var teamKey = vyxContractGetTeamKey(player)

  // Check if an existing contract has already expired.
  var existing = vyxContractActiveByTeam.get(teamKey)
  if (existing) {
    if (now >= existing.expiresAt) {
      vyxContractExpire(server, existing, now)
      existing = null
    } else {
      var rem = vyxContractFormatTime(existing.expiresAt - now)
      var curDesc = vyxContractObjectiveDesc(existing.type, existing.goal)
      player.tell(
        Component.literal('[Waystone Contract] ').color(0x55FFFF)
          .append(Component.literal('Already active in ' + vyxContractDimName(existing.dim) + ': ' + curDesc + ' (' + existing.progress + '/' + existing.goal + ', ' + rem + ' left).').color(0xFFFF55))
      )
      return true
    }
  }

  var cdRem = vyxContractReadCooldownRemaining(teamKey, now)
  if (cdRem > 0) {
    vyxContractActionBar(player, 'Waystone Contract on cooldown (' + vyxContractFormatTime(cdRem) + ' remaining).', 0xFF5555)
    return true
  }

  var pCdRem = vyxContractReadPlayerCooldownRemaining(String(player.uuid), now)
  if (pCdRem > 0) {
    vyxContractActionBar(player, 'You must wait ' + vyxContractFormatTime(pCdRem) + ' before starting another contract.', 0xFF5555)
    return true
  }

  // Leaving the team must not allow a second contract while the first one still runs.
  var ownRunning = null
  vyxContractActiveByTeam.forEach(function (runContract) {
    if (runContract.starterUuid === String(player.uuid) && now < runContract.expiresAt) ownRunning = runContract
  })
  if (ownRunning) {
    vyxContractActionBar(player, 'The contract you started with your old team is still running (' + vyxContractFormatTime(ownRunning.expiresAt - now) + ' left).', 0xFF5555)
    return true
  }

  if (!player.isCreative()) {
    item.shrink(1)
  }

  var dimId = String(level.dimension)
  var tier = vyxContractDimTier(dimId)
  var choices = vyxContractEligibleObjectives(dimId, level, player, block)
  var pick = choices[Math.floor(Math.random() * choices.length)]

  var contract = {
    teamKey: teamKey,
    starterUuid: String(player.uuid),
    starterName: vyxContractPlayerName(player),
    dim: dimId,
    tier: tier,
    type: pick.type,
    goal: pick.goal,
    progress: 0,
    startedAt: now,
    expiresAt: now + VYX_CONTRACT_DURATION_TICKS,
    anchorX: Math.floor(Number(block.x)),
    anchorY: Math.floor(Number(block.y)),
    anchorZ: Math.floor(Number(block.z)),
    chunkCounts: {},
    contributors: {},
  }

  vyxContractActiveByTeam.set(teamKey, contract)
  vyxContractSaveState(server)
  vyxContractNotifyWaypoints(server, teamKey)

  var bx = Number(block.x) + 0.5
  var by = Number(block.y) + 1.0
  var bz = Number(block.z) + 0.5
  vyxContractPlaySound(level, bx, by, bz, 'minecraft:block.amethyst_block.chime', VyxContractSoundSource.BLOCKS, 1.0, 1.1)
  level.spawnParticles('minecraft:enchant', true, bx, by, bz, 0.5, 0.7, 0.5, 24, 0.25)

  var objDesc = vyxContractObjectiveDesc(contract.type, contract.goal)
  vyxContractBroadcastTeam(
    server,
    teamKey,
    Component.literal('[Waystone Contract] ').color(0x55FFFF)
      .append(Component.literal(contract.starterName + ' started a Tier ' + tier + ' contract in ' + vyxContractDimName(dimId) + ': ' + objDesc + ' (12:00).').color(0xFFFFFF))
  )

  return true
}

// event.cancel() throws EventExit in KubeJS 7, so keep it outside try/catch.
BlockEvents.rightClicked(function (event) {
  var shouldCancel = false
  try {
    shouldCancel = vyxContractHandleRightClick(event)
  } catch (e) {
    vyxContractErr('rightClicked', e)
  }
  if (shouldCancel) event.cancel()
})

// =========================================================================
// OBJECTIVE PROGRESS HOOKS: RESONANCE, KILLS, NATURAL ORES
// =========================================================================
// Called by vyx_resonance.js after every reaction (server scripts share one scope).
// Only hostile targets count: no farming on target dummies or cows.
function vyxContractOnResonance(player, partner, target) {
  try {
    if (!player || !player.level || player.level.isClientSide()) return
    if (vyxContractActiveByTeam.size === 0) return
    if (!vyxContractIsHostileMob(target)) return
    var server = player.server || player.level.server
    vyxContractAdvance(server, player, 'resonance', partner)
  } catch (e) {
    vyxContractErr('onResonance', e)
  }
}

EntityEvents.death(function (event) {
  if (vyxContractActiveByTeam.size === 0) return
  try {
    var entity = event.entity
    if (!entity || !entity.level || entity.level.isClientSide()) return
    var source = event.source
    if (!source || !source.player) return
    var killer = source.player
    if (vyxContractIsFake(killer) || killer.isSpectator()) return

    var server = entity.server || entity.level.server
    if (!server) return

    var teamKey = vyxContractGetTeamKey(killer)
    var contract = vyxContractActiveByTeam.get(teamKey)
    if (!contract) return
    var cType = contract.type
    if (cType !== 'hostiles' && cType !== 'elites' && cType !== 'marine_hunt' &&
        cType !== 'colony_defense' && cType !== 'soul_blood_harvest' &&
        cType !== 'aerial_patrol' && cType !== 'dungeon_clear') return

    // Dimension check before mutating chunkCounts or recentDeaths
    if (String(entity.level.dimension) !== contract.dim) return

    // Deduplicate by entity UUID in case death fires more than once.
    var mobUuid = String(entity.uuid)
    if (vyxContractRecentDeaths.has(mobUuid)) return
    if (vyxContractRecentDeaths.size >= VYX_CONTRACT_MAX_RECENT_DEATHS) {
      var oldest = vyxContractRecentDeaths.keys().next()
      if (!oldest.done) vyxContractRecentDeaths.delete(oldest.value)
    }
    vyxContractRecentDeaths.set(mobUuid, vyxContractNow(server))

    if (cType === 'hostiles') {
      if (vyxContractIsHostileMob(entity)) {
        vyxContractAdvance(server, killer, 'hostiles', null)
      }
    } else if (cType === 'elites') {
      if (vyxContractIsEliteMob(entity, contract.tier)) {
        vyxContractAdvance(server, killer, 'elites', null)
      }
    } else if (cType === 'marine_hunt') {
      if (vyxContractMatchesMarineHunt(entity, killer)) {
        vyxContractAdvance(server, killer, 'marine_hunt', null)
      }
    } else if (cType === 'colony_defense') {
      if (vyxContractMatchesColonyDefense(entity)) {
        vyxContractAdvance(server, killer, 'colony_defense', null)
      }
    } else if (cType === 'soul_blood_harvest') {
      if (vyxContractMatchesSoulBloodHarvest(entity, killer)) {
        vyxContractAdvance(server, killer, 'soul_blood_harvest', null)
      }
    } else if (cType === 'aerial_patrol') {
      if (vyxContractMatchesAerialPatrol(entity, killer)) {
        vyxContractAdvance(server, killer, 'aerial_patrol', null)
      }
    } else if (cType === 'dungeon_clear') {
      if (vyxContractMatchesDungeonClear(server, entity, contract)) {
        vyxContractAdvance(server, killer, 'dungeon_clear', null)
      }
    }
  } catch (e) {
    vyxContractErr('entityDeath', e)
  }
})

// Track placed ore positions in a bounded FIFO map so Silk Touch place-and-break cannot be exploited.
BlockEvents.placed(function (event) {
  try {
    var level = event.level
    if (!level || level.isClientSide()) return
    var block = event.block
    if (!vyxContractIsOreBlock(block)) return

    var posKey = String(level.dimension) + '|' + Number(block.x) + ',' + Number(block.y) + ',' + Number(block.z)
    if (vyxContractPlacedOres.has(posKey)) {
      vyxContractPlacedOres.delete(posKey)
    } else if (vyxContractPlacedOres.size >= VYX_CONTRACT_MAX_PLACED_ORES) {
      var oldest = vyxContractPlacedOres.keys().next()
      if (!oldest.done) vyxContractPlacedOres.delete(oldest.value)
    }
    vyxContractPlacedOres.set(posKey, true)
    vyxContractSavePlacedOres(level.server)
  } catch (e) {
    vyxContractErr('blockPlaced', e)
  }
})

BlockEvents.broken(function (event) {
  try {
    var block = event.block
    var player = event.player
    if (!block || !player || !player.level || player.level.isClientSide()) return

    var posKey = String(player.level.dimension) + '|' + Number(block.x) + ',' + Number(block.y) + ',' + Number(block.z)
    var wasPlayerPlaced = vyxContractPlacedOres.delete(posKey)
    if (wasPlayerPlaced) vyxContractSavePlacedOres(player.server)

    if (vyxContractActiveByTeam.size === 0) return
    if (wasPlayerPlaced) return
    if (vyxContractIsFake(player) || player.isCreative() || player.isSpectator()) return
    if (!vyxContractIsOreBlock(block)) return

    var server = player.server || player.level.server
    vyxContractAdvance(server, player, 'ores', null)
  } catch (e) {
    vyxContractErr('blockBroken', e)
  }
})

// Runs on the first tick after a start and after every /reload (ServerEvents.loaded only fires at a start).
function vyxContractInit(server) {
  vyxContractReady = true
  try {
    vyxContractLoadState(server)
    var players = vyxContractToArray(server.players)
    for (var i = 0; i < players.length; i++) vyxContractPayPending(players[i])
  } catch (e) {
    vyxContractErr('init', e)
  }
}

// =========================================================================
// TIMEOUT TICK (ZERO PER-TICK WORK WHEN NO CONTRACT IS ACTIVE)
// =========================================================================
ServerEvents.tick(function (event) {
  if (!vyxContractReady) vyxContractInit(event.server)
  if (vyxContractActiveByTeam.size === 0) return
  vyxContractTickCounter++
  if (vyxContractTickCounter % 20 !== 0) return

  try {
    var server = event.server
    var now = vyxContractNow(server)
    var toExpire = []
    vyxContractActiveByTeam.forEach(function (contract) {
      if (now >= contract.expiresAt) {
        toExpire.push(contract)
      }
    })
    for (var i = 0; i < toExpire.length; i++) {
      vyxContractExpire(server, toExpire[i], now)
    }
  } catch (e) {
    vyxContractErr('tick', e)
  }
})

// =========================================================================
// LIFECYCLE: LOGIN, RESPAWN, LOAD/RELOAD
// =========================================================================
PlayerEvents.loggedIn(function (event) {
  try {
    vyxContractPayPending(event.player)
  } catch (e) {
    vyxContractErr('loggedIn', e)
  }
})

PlayerEvents.respawned(function (event) {
  try {
    var player = event.player
    vyxContractPayPending(player)
    if (player && player.server) {
      player.server.scheduleInTicks(1, function () {
        try {
          if (player && !player.isRemoved() && player.isAlive()) {
            vyxContractPayPending(player)
          }
        } catch (se) {
          vyxContractErr('respawnDelayed', se)
        }
      })
    }
  } catch (e) {
    vyxContractErr('respawned', e)
  }
})
