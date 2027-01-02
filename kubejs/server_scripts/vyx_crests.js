// Vyx-Craft 2-Slot Active Buff System — Main/Paragon Emblems (Slot 1),
// 30 Specialization Emblems & 110 Triple Apex Crests (Slot 2), Path Harmony, & /vyx buffs
// (NeoForge 1.21.1 · KubeJS 7)
// Reads global.VYX_MAIN_BUFFS / VYX_MAIN_MOD_IDS / VYX_SPEC_BUFFS / VYX_CRESTS / VYX_CREST_MOD_IDS
// from startup_scripts/vyx_crests.js.
// All damage modifications run inside the single beforeHurt pipeline in vyx_damage_unification.js
// via global.vyxCombatHooks — NEVER registers a second beforeHurt handler.

var VyxCrestRL = Java.loadClass('net.minecraft.resources.ResourceLocation')
var VyxCrestAttrMod = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier')
var VyxCrestAttrOp = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier$Operation')
var VyxCrestSoundSource = Java.loadClass('net.minecraft.sounds.SoundSource')
var VyxCrestBuiltInReg = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
var VyxCrestLiving = Java.loadClass('net.minecraft.world.entity.LivingEntity')
var VyxCrestProjectile = Java.loadClass('net.minecraft.world.entity.projectile.Projectile')
var VyxCrestItemEntity = Java.loadClass('net.minecraft.world.entity.item.ItemEntity')
var VyxCrestEffectCategory = Java.loadClass('net.minecraft.world.effect.MobEffectCategory')

var VyxCrestFakePlayer = null
var VyxCrestIronsMagic = null
var VyxCrestSyncMana = null
var VyxCrestPacketDist = null
var VyxCrestFTBTeams = null
var VyxCrestGoetyIOwned = null
var VyxCrestGoetySouls = null
var VyxCrestVampMinion = null
var VyxCrestArsCap = null
var VyxCrestEnergyCap = null
var VyxCrestTamable = null

try { VyxCrestFakePlayer = Java.loadClass('net.neoforged.neoforge.common.util.FakePlayer') } catch (e) { console.error('[Vyx Buffs] FakePlayer unavailable: ' + e) }
try {
  VyxCrestIronsMagic = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
  VyxCrestSyncMana = Java.loadClass('io.redspace.ironsspellbooks.network.SyncManaPacket')
  VyxCrestPacketDist = Java.loadClass('net.neoforged.neoforge.network.PacketDistributor')
} catch (e) {
  console.error('[Vyx Buffs] Iron\'s Spellbooks MagicData unavailable: ' + e)
}
try { VyxCrestFTBTeams = Java.loadClass('dev.ftb.mods.ftbteams.api.FTBTeamsAPI') } catch (e) { console.error('[Vyx Buffs] Optional class unavailable (dev.ftb.mods.ftbteams.api.FTBTeamsAPI): ' + e) }
try { VyxCrestGoetyIOwned = Java.loadClass('com.Polarice3.Goety.api.entities.IOwned') } catch (e) { console.error('[Vyx Buffs] Optional class unavailable (com.Polarice3.Goety.api.entities.IOwned): ' + e) }
try { VyxCrestGoetySouls = Java.loadClass('com.Polarice3.Goety.utils.SEHelper') } catch (e) { console.error('[Vyx Buffs] Optional class unavailable (com.Polarice3.Goety.utils.SEHelper): ' + e) }
try { VyxCrestVampMinion = Java.loadClass('de.teamlapen.vampirism.api.entity.minion.IMinionEntity') } catch (e) { console.error('[Vyx Buffs] Optional class unavailable (de.teamlapen.vampirism.api.entity.minion.IMinionEntity): ' + e) }
try { VyxCrestArsCap = Java.loadClass('com.hollingsworth.arsnouveau.setup.registry.CapabilityRegistry') } catch (e) { console.error('[Vyx Buffs] Optional class unavailable (com.hollingsworth.arsnouveau.setup.registry.CapabilityRegistry): ' + e) }
try { VyxCrestEnergyCap = Java.loadClass('net.neoforged.neoforge.capabilities.Capabilities$EnergyStorage').ITEM } catch (e) { console.error('[Vyx Buffs] Energy capability unavailable: ' + e) }
try { VyxCrestTamable = Java.loadClass('net.minecraft.world.entity.TamableAnimal') } catch (e) { console.error('[Vyx Buffs] Optional class unavailable (net.minecraft.world.entity.TamableAnimal): ' + e) }

var VYX_BUFF_SWITCH_COOLDOWN_TICKS = 1200  // 60 seconds per slot
var VYX_ARCANE_MARK_TICKS = 120            // 6 seconds
var VYX_WARRIOR_EMPOWER_TICKS = 80         // 4 seconds
var VYX_MAX_TRACKED_MARKS = 256
var VYX_MAX_TRACKED_CDS = 512

var VYX_CREST_OP_MAP = {
  ADD_VALUE: VyxCrestAttrOp.ADD_VALUE,
  ADD_MULTIPLIED_BASE: VyxCrestAttrOp.ADD_MULTIPLIED_BASE,
  ADD_MULTIPLIED_TOTAL: VyxCrestAttrOp.ADD_MULTIPLIED_TOTAL,
}

var VYX_MAIN_ATTR_IDS = Object.keys(global.VYX_MAIN_MOD_IDS || {})
var VYX_MAIN_MOD_RL = {}
for (var _mi = 0; _mi < VYX_MAIN_ATTR_IDS.length; _mi++) {
  var _ma = VYX_MAIN_ATTR_IDS[_mi]
  VYX_MAIN_MOD_RL[_ma] = VyxCrestRL.parse(global.VYX_MAIN_MOD_IDS[_ma])
}

var VYX_CREST_ATTR_IDS = Object.keys(global.VYX_CREST_MOD_IDS || {})
var VYX_CREST_MOD_RL = {}
for (var _ci = 0; _ci < VYX_CREST_ATTR_IDS.length; _ci++) {
  var _ca = VYX_CREST_ATTR_IDS[_ci]
  VYX_CREST_MOD_RL[_ca] = VyxCrestRL.parse(global.VYX_CREST_MOD_IDS[_ca])
}

// Dynamic Stargazer / Astral Thaumaturge / Technomancer night-sky spell power bonus
var VYX_NIGHT_SP_RL = VyxCrestRL.parse('vyx:crest_night_spell_power')

var vyxCrestArcaneMarks = new Map()      // targetUuid:playerUuid -> { expiresAt }
var vyxCrestTraitCooldowns = new Map()   // playerUuid + ':' + trait -> readyAtTick
var vyxCrestWarriorEmpower = new Map()   // playerUuid -> expiresAtTick
var vyxCrestErrOnce = {}
var vyxCrestActiveDamageGuard = false

function vyxCrestErr(ctx, err) {
  if (typeof vyxCrestErrOnce === 'undefined' || !vyxCrestErrOnce) vyxCrestErrOnce = {}
  if (!vyxCrestErrOnce[ctx]) {
    vyxCrestErrOnce[ctx] = true
    console.error('[Vyx Buffs] ' + ctx + ': ' + err)
  }
}

function vyxCrestNow(levelOrServer) {
  try {
    var srv = levelOrServer && typeof levelOrServer.overworld === 'function'
      ? levelOrServer
      : (levelOrServer && levelOrServer.server ? levelOrServer.server : null)
    if (srv) return Number(srv.overworld().getLevelData().getGameTime())
  } catch (e) {
    vyxCrestErr('now', e)
  }
  return 0
}

function vyxCrestIsFake(player) {
  return !!(VyxCrestFakePlayer && player instanceof VyxCrestFakePlayer)
}

function vyxCrestIsShiftDown(player) {
  try {
    if (typeof player.isShiftKeyDown === 'function') return !!player.isShiftKeyDown()
    if (typeof player.isCrouching === 'function') return !!player.isCrouching()
  } catch (e) {
    vyxCrestErr('isShiftDown', e)
  }
  return false
}

// =========================================================================
// 2-SLOT STORAGE HELPERS
//   Slot 1: player.persistentData 'vyx_main_buff' -> "" | "<main>" | "paragon_<main>"
//   Slot 2: player.persistentData 'vyx_crest'     -> "" | "spec:<spec>" | "<apex_slug>"
// =========================================================================
function vyxMainGetAttuned(player) {
  if (!player || !player.persistentData) return ''
  var key = String(player.persistentData.getString('vyx_main_buff') || '')
  return (key && global.VYX_MAIN_BUFFS && global.VYX_MAIN_BUFFS[key]) ? key : ''
}

function vyxMainGetDef(player) {
  var key = vyxMainGetAttuned(player)
  return key ? global.VYX_MAIN_BUFFS[key] : null
}

function vyxCrestGetRawSlot2(player) {
  if (!player || !player.persistentData) return ''
  return String(player.persistentData.getString('vyx_crest') || '')
}

function vyxCrestGetAttuned(player) {
  var raw = vyxCrestGetRawSlot2(player)
  if (!raw) return ''
  if (raw.indexOf('spec:') === 0) {
    var specSlug = raw.substring(5)
    return (specSlug && global.VYX_SPEC_BUFFS && global.VYX_SPEC_BUFFS[specSlug]) ? raw : ''
  }
  return (global.VYX_CRESTS && global.VYX_CRESTS[raw]) ? raw : ''
}

function vyxSlot2GetDef(player) {
  var raw = vyxCrestGetAttuned(player)
  if (!raw) return null
  if (raw.indexOf('spec:') === 0) {
    var s = global.VYX_SPEC_BUFFS[raw.substring(5)]
    return s ? { isSpec: true, isApex: false, key: raw, def: s } : null
  }
  var c = global.VYX_CRESTS[raw]
  return c ? { isSpec: false, isApex: true, key: raw, def: c } : null
}

// =========================================================================
// PATH HARMONY HELPER (EXPORTED GLOBALLY FOR RESONANCE & COMMANDS)
//   Returns:
//     2 = Pure Mastery (Slot 1 matches ALL 3 parents of Pure Apex Crest in Slot 2)
//     1 = Path Harmony (Slot 1 matches 1-2 parents of Apex Crest, or Spec Emblem's Main Path)
//     0 = Wildcard     (no match or empty slot)
// =========================================================================
function vyxGetHarmonyLevel(player) {
  var mainDef = vyxMainGetDef(player)
  if (!mainDef) return 0
  var s2 = vyxSlot2GetDef(player)
  if (!s2) return 0

  var mainPath = mainDef.mainPath
  if (!mainPath) return 0

  if (s2.isSpec) {
    return s2.def.mainPath === mainPath ? 1 : 0
  }

  var parents = s2.def.parents
  if (!parents || !parents.length) return 0
  if (s2.def.isPure && s2.def.mainPath === mainPath) return 2

  var specBuffs = global.VYX_SPEC_BUFFS || {}
  var matches = 0
  for (var i = 0; i < parents.length; i++) {
    var pDef = specBuffs[parents[i]]
    if (pDef && pDef.mainPath === mainPath) matches++
  }
  if (matches >= 3) return 2
  if (matches >= 1) return 1
  return 0
}

// Tracks which Pure Path Masters (out of 6 per Main Path) a player has unlocked via attunement or inventory.
// Paragon Ascension unlocks cleanly once any 2 of the 6 Pure Path Masters on that Main Path are mastered.
function vyxRecordPureMaster(player, crestSlug) {
  if (!player || !player.persistentData || !global.VYX_CRESTS) return
  var c = global.VYX_CRESTS[crestSlug]
  if (!c || !c.isPure || !c.mainPath) return
  var pKey = 'vyx_pure_mastered_' + c.mainPath
  var raw = String(player.persistentData.getString(pKey) || '')
  var parts = raw ? raw.split(',') : []
  if (parts.indexOf(crestSlug) === -1) {
    parts.push(crestSlug)
    player.persistentData.putString(pKey, parts.join(','))
  }
}

function vyxGetParagonProgress(player, mainPath) {
  var mainDef = global.VYX_MAIN_BUFFS ? global.VYX_MAIN_BUFFS[mainPath] : null
  var pool = (mainDef && mainDef.purePair) ? mainDef.purePair : []
  var required = (mainDef && mainDef.paragonRequired) ? mainDef.paragonRequired : 2
  var seen = {}
  if (player && player.persistentData) {
    var raw = String(player.persistentData.getString('vyx_pure_mastered_' + mainPath) || '')
    if (raw) {
      var saved = raw.split(',')
      for (var i = 0; i < saved.length; i++) {
        if (pool.indexOf(saved[i]) !== -1) seen[saved[i]] = true
      }
    }
    var curS2 = vyxCrestGetAttuned(player)
    if (curS2 && pool.indexOf(curS2) !== -1) seen[curS2] = true
  }
  if (player && player.inventory) {
    try {
      var sz = player.inventory.getContainerSize()
      for (var s = 0; s < sz; s++) {
        var st = player.inventory.getItem(s)
        if (!st || st.isEmpty()) continue
        var id = String(st.id)
        if (id.indexOf('vyx:crest_') === 0) {
          var cSlug = id.substring('vyx:crest_'.length)
          if (pool.indexOf(cSlug) !== -1) seen[cSlug] = true
        }
      }
    } catch (e) {
      vyxCrestErr('paragonScanInv', e)
    }
  }
  var slugs = Object.keys(seen)
  return {
    count: slugs.length,
    required: required,
    total: pool.length,
    unlocked: slugs.length >= required,
    mastered: slugs,
  }
}

function vyxCrestPlaySound(player, soundId, volume, pitch) {
  try {
    var rl = VyxCrestRL.tryParse(soundId)
    if (!rl) return
    var snd = VyxCrestBuiltInReg.SOUND_EVENT.get(rl)
    if (snd && player.level) {
      player.level.playSound(null, player.x, player.y, player.z, snd, VyxCrestSoundSource.PLAYERS, volume, pitch)
    }
  } catch (e) {
    vyxCrestErr('playSound', e)
  }
}

function vyxCrestActionBar(player, msg, colorHex) {
  try {
    player.displayClientMessage(Component.literal(msg).color(colorHex), true)
  } catch (e) {
    vyxCrestErr('actionBar', e)
  }
}

// =========================================================================
// ATTRIBUTE MODIFIER MANAGEMENT (SEPARATE NAMESPACES FOR SLOT 1 & SLOT 2)
// =========================================================================
function vyxClearModSet(player, attrIds, modRLMap) {
  for (var i = 0; i < attrIds.length; i++) {
    var attrId = attrIds[i]
    var attr = player.getAttribute(attrId)
    if (attr) {
      attr['removeModifier(net.minecraft.resources.ResourceLocation)'](modRLMap[attrId])
    }
  }
}

function vyxApplyModSet(player, def, modRLMap) {
  if (!def || !def.modifiers) return
  var mods = def.modifiers
  for (var i = 0; i < mods.length; i++) {
    var m = mods[i]
    var attr = player.getAttribute(m.attr)
    if (!attr) {
      vyxCrestErr('missingAttr_' + m.attr, 'Attribute not present on player: ' + m.attr)
      continue
    }
    var rl = modRLMap[m.attr]
    var op = VYX_CREST_OP_MAP[m.op]
    if (!rl || !op) continue
    attr.addOrReplacePermanentModifier(new VyxCrestAttrMod(rl, Number(m.amount), op))
  }
}

function vyxClearNightSpellPower(player) {
  var spAttr = player.getAttribute('irons_spellbooks:spell_power')
  if (spAttr) {
    spAttr['removeModifier(net.minecraft.resources.ResourceLocation)'](VYX_NIGHT_SP_RL)
  }
}

function vyxClampVitals(player) {
  var maxHp = Number(player.getMaxHealth())
  if (maxHp > 0 && Number(player.getHealth()) > maxHp) {
    player.setHealth(maxHp)
  }
  if (VyxCrestIronsMagic) {
    try {
      var md = VyxCrestIronsMagic.getPlayerMagicData(player)
      var maxManaAttr = player.getAttribute('irons_spellbooks:max_mana')
      if (md && maxManaAttr) {
        var maxM = Number(maxManaAttr.getValue())
        if (Number(md.getMana()) > maxM) {
          md.setMana(maxM)
          if (!vyxCrestIsFake(player) && VyxCrestPacketDist && VyxCrestSyncMana) {
            try { VyxCrestPacketDist.sendToPlayer(player, new VyxCrestSyncMana(md)) } catch (se) { vyxCrestErr('syncManaClamp', se) }
          }
        }
      }
    } catch (me) {
      vyxCrestErr('clampMana', me)
    }
  }
}

function vyxCrestSyncModifiers(player) {
  if (!player || !player.isAlive()) return
  try {
    vyxClearModSet(player, VYX_MAIN_ATTR_IDS, VYX_MAIN_MOD_RL)
    vyxClearModSet(player, VYX_CREST_ATTR_IDS, VYX_CREST_MOD_RL)
    vyxClearNightSpellPower(player)

    var mainDef = vyxMainGetDef(player)
    if (mainDef) vyxApplyModSet(player, mainDef, VYX_MAIN_MOD_RL)

    var s2 = vyxSlot2GetDef(player)
    if (s2 && s2.def) vyxApplyModSet(player, s2.def, VYX_CREST_MOD_RL)

    vyxClampVitals(player)
  } catch (e) {
    vyxCrestErr('syncModifiers', e)
  }
}

function vyxVerifyModSet(player, def, modRLMap) {
  if (!def || !def.modifiers) return true
  var mods = def.modifiers
  for (var i = 0; i < mods.length; i++) {
    var attr = player.getAttribute(mods[i].attr)
    var rl = modRLMap[mods[i].attr]
    // A null attribute means this player type lacks it; resyncing every second cannot fix that.
    if (attr && rl && !attr.hasModifier(rl)) return false
  }
  return true
}

function vyxCrestVerifyModifiers(player, mainDef, s2) {
  var okMain = !mainDef || vyxVerifyModSet(player, mainDef, VYX_MAIN_MOD_RL)
  var okSlot2 = !s2 || vyxVerifyModSet(player, s2.def, VYX_CREST_MOD_RL)
  if (!okMain || !okSlot2) vyxCrestSyncModifiers(player)
}

// =========================================================================
// CLASSIFICATION & DOMAIN HELPERS
// =========================================================================
function vyxCrestIsSpellDamage(source) {
  var tid = global.vyxGetDamageTypeId(source)
  if (!tid) return false

  if (tid.indexOf('ars_nouveau:') === 0) return tid !== 'ars_nouveau:sourceberry_bush'
  if (tid.indexOf('irons_spellbooks:') === 0) return tid !== 'irons_spellbooks:heartstop'
  if (tid.indexOf('cataclysm_spellbooks:') === 0) return true
  if (tid.indexOf('goety:') === 0) {
    return (
      tid !== 'goety:sword' &&
      tid !== 'goety:summon' &&
      tid !== 'goety:dismissed' &&
      tid !== 'goety:death' &&
      tid !== 'goety:loot_explode' &&
      tid !== 'goety:loot_explode_owned'
    )
  }
  if (tid.indexOf('astralsorcery:') === 0) return true
  if (tid.indexOf('hexerei:') === 0) return true
  if (tid === 'vampirism:holy_water' || tid === 'divinerpg:arcana') return true
  if (tid.indexOf('malum:') === 0) {
    return (
      tid !== 'malum:scythe_melee' &&
      tid !== 'malum:hidden_blade_physical_counter' &&
      tid !== 'malum:sundering_anchor_physical_combo'
    )
  }
  if (tid.indexOf('thaumaturge:') === 0) return true
  if (tid === 'evilcraft:vengeance_beam' || tid === 'evilcraft:distorted' || tid === 'evilcraft:paling') return true
  if (tid === 'neovitae:ritual' || tid === 'neovitae:sacrifice') return true
  if (
    tid === 'minecraft:magic' ||
    tid === 'minecraft:indirect_magic' ||
    tid === 'minecraft:sonic_boom' ||
    tid === 'magic' ||
    tid === 'indirectmagic' ||
    tid === 'sonic_boom'
  ) {
    return true
  }
  return false
}

var VYX_CREST_NON_MELEE_TYPES = {
  'minecraft:thorns': true,
  'minecraft:on_fire': true,
  'minecraft:in_fire': true,
  'minecraft:lava': true,
  'minecraft:hot_floor': true,
  'minecraft:fall': true,
  'minecraft:drown': true,
  'minecraft:starve': true,
  'minecraft:cramming': true,
  'minecraft:wither': true,
  'minecraft:freeze': true,
  'minecraft:lightning_bolt': true,
  'minecraft:explosion': true,
  'minecraft:player_explosion': true,
  'minecraft:fireball': true,
  'minecraft:arrow': true,
  'minecraft:trident': true,
  'minecraft:thrown': true,
  'minecraft:wind_charge': true,
}

function vyxCrestIsMeleeDamage(source, attacker) {
  if (!source || !attacker) return false
  if (global.vyxIsBypassDamage(source)) return false
  if (vyxCrestIsSpellDamage(source)) return false

  var tid = global.vyxGetDamageTypeId(source)
  if (
    tid === 'minecraft:player_attack' ||
    tid === 'minecraft:mace_smash' ||
    tid === 'minecraft:mob_attack' ||
    tid.indexOf('l2damagetracker:player_attack') === 0 ||
    tid.indexOf('l2weaponry:player_attack') === 0 ||
    tid === 'spartan_weaponry_unofficial:armor_piercing_melee' ||
    tid === 'malum:scythe_melee' ||
    tid === 'goety:sword' ||
    tid.indexOf('bettercombat:') === 0
  ) {
    return !source.immediate || source.immediate === attacker
  }
  if (VYX_CREST_NON_MELEE_TYPES[tid]) return false
  return source.immediate === attacker && source.actual === attacker
}

function vyxCrestIsProjectileDamage(source, attacker) {
  if (!source || !attacker) return false
  if (global.vyxIsBypassDamage(source)) return false
  if (vyxCrestIsSpellDamage(source)) return false

  var direct = source.immediate
  if (direct && direct !== attacker) {
    if (direct instanceof VyxCrestProjectile) return true
    var ptype = String(direct.type)
    if (
      ptype.indexOf('musketmod:') === 0 ||
      ptype.indexOf('createbigcannons:') === 0 ||
      ptype.indexOf('immersiveengineering:') === 0 ||
      ptype === 'create:potato_projectile' ||
      ptype.indexOf('spartan_weaponry') === 0 ||
      ptype.indexOf('neovitae:') === 0
    ) {
      return true
    }
  }

  var tid = global.vyxGetDamageTypeId(source)
  if (
    tid === 'minecraft:arrow' ||
    tid === 'minecraft:trident' ||
    tid === 'minecraft:thrown' ||
    tid === 'minecraft:mob_projectile' ||
    tid === 'minecraft:wind_charge' ||
    tid.indexOf('musketmod:') === 0 ||
    tid.indexOf('createbigcannons:') === 0
  ) {
    return true
  }

  try {
    var holder = source.typeHolder()
    if (holder) {
      var isProjTag = false
      holder.tags().forEach(tag => {
        if (String(tag).indexOf('minecraft:is_projectile]') >= 0) isProjTag = true
      })
      if (isProjTag) return true
    }
  } catch (e) {
    vyxCrestErr('projTagCheck', e)
  }

  return false
}

function vyxCrestIsBoss(entity) {
  if (!entity || !entity.isLiving() || entity.isPlayer()) return false
  if (global.vyxIsPlayerServantOrPet && global.vyxIsPlayerServantOrPet(entity)) return false
  if (entity.persistentData && entity.persistentData.getBoolean('vyx_ascendant')) return true
  return !!(global.vyxGetBossDef && global.vyxGetBossDef(entity))
}

function vyxCrestIsUndead(entity) {
  if (!entity) return false
  try {
    if (typeof entity.isInvertedHealAndHarm === 'function' && entity.isInvertedHealAndHarm()) return true
    if (typeof entity.hasTag === 'function' && entity.hasTag('minecraft:undead')) return true
  } catch (e) {
    vyxCrestErr('isUndead', e)
  }
  return false
}

function vyxCrestIsOtherPlanet(level) {
  if (!level) return false
  var dim = String(level.dimension)
  return dim.indexOf('stellaris:') === 0 || dim.indexOf('ad_astra:') === 0
}

function vyxCrestIsOutsideOverworld(level) {
  if (!level) return false
  return String(level.dimension) !== 'minecraft:overworld'
}

function vyxCrestIsOuterRealm(level) {
  if (!level) return false
  var dim = String(level.dimension)
  return (
    dim.indexOf('twilightforest:') === 0 ||
    dim.indexOf('aether:') === 0 ||
    dim.indexOf('undergarden:') === 0 ||
    dim.indexOf('deeperdarker:') === 0
  )
}

function vyxCrestIsNightOpenSky(player) {
  var level = player.level
  if (!level) return false
  var tod = ((Number(level.getDayTime()) % 24000) + 24000) % 24000
  var isNight = level.isNight() || (tod >= 13000 && tod < 23000)
  return !!(level.dimensionType().hasSkyLight() && isNight && level.canSeeSky(player.blockPosition()))
}

function vyxCrestIsOutdoors(player) {
  var level = player.level
  if (!level) return false
  return !!(level.dimensionType().hasSkyLight() && level.canSeeSky(player.blockPosition()))
}

function vyxCrestIsSubmerged(player) {
  try {
    return !!(player.isUnderWater() || player.isInWater())
  } catch (e) {
    vyxCrestErr('isSubmerged', e)
  }
  return false
}

function vyxCrestIsWet(player) {
  try {
    return !!(player.isUnderWater() || player.isInWater() || player.isInWaterOrRain())
  } catch (e) {
    vyxCrestErr('isWet', e)
  }
  return false
}

function vyxCrestIsRidingLiving(player) {
  var m = player.getVehicle()
  return !!(m && m.isLiving() && m.isAlive())
}

function vyxCrestIsHoldingTool(player) {
  try {
    var held = player.mainHandItem
    if (!held || held.isEmpty()) return false
    var id = String(held.id)
    if (
      held.hasTag('minecraft:pickaxes') ||
      held.hasTag('minecraft:axes') ||
      held.hasTag('minecraft:shovels') ||
      held.hasTag('minecraft:hoes') ||
      held.hasTag('c:tools')
    ) {
      return true
    }
    return (
      id.indexOf('wrench') >= 0 ||
      id.indexOf('hammer') >= 0 ||
      id.indexOf('drill') >= 0 ||
      id.indexOf('screwdriver') >= 0 ||
      id.indexOf('paxel') >= 0 ||
      id.indexOf('shears') >= 0
    )
  } catch (e) {
    vyxCrestErr('isHoldingTool', e)
  }
  return false
}

function vyxCrestIsNaturalTerrain(player) {
  try {
    var level = player.level
    if (!level) return false
    var below = level.getBlock(player.blockPosition().below())
    if (!below) return false
    var bid = String(below.id)
    if (
      bid === 'minecraft:grass_block' ||
      bid === 'minecraft:dirt' ||
      bid === 'minecraft:coarse_dirt' ||
      bid === 'minecraft:podzol' ||
      bid === 'minecraft:mycelium' ||
      bid === 'minecraft:moss_block' ||
      bid === 'minecraft:rooted_dirt' ||
      bid === 'minecraft:mud' ||
      bid === 'minecraft:sand' ||
      bid === 'minecraft:red_sand' ||
      bid === 'minecraft:snow_block' ||
      bid === 'aether:aether_grass_block' ||
      bid === 'undergarden:deepturf_block'
    ) {
      return true
    }
    if (typeof below.hasTag === 'function') {
      return !!(below.hasTag('minecraft:dirt') || below.hasTag('minecraft:sand'))
    }
  } catch (e) {
    vyxCrestErr('isNaturalTerrain', e)
  }
  return false
}

function vyxCrestIsInDarkness(player) {
  try {
    var level = player.level
    if (!level) return false
    var pos = player.blockPosition()
    if (typeof level.getMaxLocalRawBrightness === 'function') {
      return Number(level.getMaxLocalRawBrightness(pos)) <= 7
    }
    return !level.canSeeSky(pos)
  } catch (e) {
    vyxCrestErr('isInDarkness', e)
  }
  return false
}

function vyxCrestGetManaInfo(player) {
  if (!VyxCrestIronsMagic || !player) return null
  try {
    var md = VyxCrestIronsMagic.getPlayerMagicData(player)
    if (!md) return null
    var maxAttr = player.getAttribute('irons_spellbooks:max_mana')
    var maxMana = maxAttr ? Number(maxAttr.getValue()) : 100.0
    return { md: md, cur: Number(md.getMana()), max: maxMana }
  } catch (e) {
    vyxCrestErr('getMana', e)
    return null
  }
}

function vyxCrestManaRatio(player) {
  var info = vyxCrestGetManaInfo(player)
  var ratio = info && info.max > 0 ? info.cur / info.max : 1.0
  if (VyxCrestArsCap) {
    try {
      var ars = VyxCrestArsCap.getMana(player)
      if (ars && Number(ars.getMaxMana()) > 0) {
        ratio = Math.min(ratio, Number(ars.getCurrentMana()) / Number(ars.getMaxMana()))
      }
    } catch (e) {
      vyxCrestErr('manaRatio', e)
    }
  }
  return ratio
}

function vyxCrestRestoreMana(player, amount) {
  if (amount <= 0 || !player) return 0
  if (VyxCrestArsCap) {
    try {
      var ars = VyxCrestArsCap.getMana(player)
      if (ars) {
        var room = Number(ars.getMaxMana()) - Number(ars.getCurrentMana())
        if (room > 0) ars.addMana(Math.min(room, amount))
      }
    } catch (ae) {
      vyxCrestErr('restoreArsMana', ae)
    }
  }
  var info = vyxCrestGetManaInfo(player)
  if (!info || info.max <= 0) return 0
  try {
    var next = Math.min(info.max, info.cur + amount)
    var gained = next - info.cur
    if (gained > 0.0001) {
      info.md.setMana(next)
      if (!vyxCrestIsFake(player) && VyxCrestPacketDist && VyxCrestSyncMana) {
        try { VyxCrestPacketDist.sendToPlayer(player, new VyxCrestSyncMana(info.md)) } catch (se) { vyxCrestErr('syncManaRestore', se) }
      }
    }
    return gained
  } catch (e) {
    vyxCrestErr('restoreMana', e)
    return 0
  }
}

function vyxCrestRestoreManaPct(player, pct) {
  var info = vyxCrestGetManaInfo(player)
  if (info && info.max > 0) {
    vyxCrestRestoreMana(player, info.max * pct)
    return
  }
  if (VyxCrestArsCap) {
    try {
      var ars = VyxCrestArsCap.getMana(player)
      if (ars && Number(ars.getMaxMana()) > 0) {
        ars.addMana(Number(ars.getMaxMana()) * pct)
      }
    } catch (e) {
      vyxCrestErr('restoreManaPctArs', e)
    }
  }
}

function vyxCrestChargeHeldFE(player, amount) {
  if (!player || !VyxCrestEnergyCap || amount <= 0) return
  var remaining = Math.floor(amount)
  var tryStack = function (stack) {
    if (remaining <= 0 || !stack || stack.isEmpty()) return
    try {
      var cap = stack.getCapability(VyxCrestEnergyCap)
      if (cap && cap.canReceive()) {
        var added = Number(cap.receiveEnergy(remaining, false))
        if (added > 0) remaining -= added
      }
    } catch (e) {
      vyxCrestErr('chargeFEStack', e)
    }
  }
  tryStack(player.mainHandItem)
  tryStack(player.offHandItem)
}

function vyxCrestAreTeammates(p1, p2) {
  if (!p1 || !p2 || p1 === p2) return false
  if (VyxCrestFTBTeams) {
    try {
      var api = VyxCrestFTBTeams.api()
      if (api && api.isManagerLoaded()) {
        var mgr = api.getManager()
        if (mgr && mgr.arePlayersInSameTeam(p1.uuid, p2.uuid)) return true
      }
    } catch (e) {
      vyxCrestErr('ftbTeams', e)
    }
  }
  try {
    var t1 = p1.getTeam()
    var t2 = p2.getTeam()
    if (t1 && t2 && String(t1.getName()) === String(t2.getName())) return true
  } catch (e) {
    vyxCrestErr('vanillaTeam', e)
  }
  return false
}

function vyxCrestIsOwnedByPlayer(entity, player) {
  if (!entity || !player) return false
  var pUuidStr = String(player.uuid)
  var hasOwnerInfo = false
  try {
    if (typeof entity.getOwnerUUID === 'function') {
      var o = entity.getOwnerUUID()
      if (o != null) {
        hasOwnerInfo = true
        if (String(o) === pUuidStr) return true
      }
    }
  } catch (e) {
    vyxCrestErr('ownedUUID', e)
  }
  try {
    if (VyxCrestGoetyIOwned && entity instanceof VyxCrestGoetyIOwned) {
      hasOwnerInfo = true
      var oid = entity.getOwnerId()
      if (oid != null && String(oid) === pUuidStr) return true
      var trueOwner = entity.getTrueOwner()
      if (trueOwner != null && String(trueOwner.uuid) === pUuidStr) return true
    }
  } catch (e) {
    vyxCrestErr('ownedGoety', e)
  }
  try {
    if (VyxCrestVampMinion && entity instanceof VyxCrestVampMinion) {
      hasOwnerInfo = true
      if (typeof entity.getLordOpt === 'function') {
        var opt = entity.getLordOpt()
        if (opt && opt.isPresent()) {
          var lord = opt.get()
          if (lord && typeof lord.getPlayer === 'function') {
            var lp = lord.getPlayer()
            if (lp && String(lp.uuid) === pUuidStr) return true
          }
        }
      }
    }
  } catch (e) {
    vyxCrestErr('ownedVamp', e)
  }
  // No owner information means we cannot prove this entity is yours. Buffing it
  // anyway would empower other players' pets and servants that wander past.
  return false
}

function vyxCrestCheckCooldown(player, key, cdTicks) {
  var now = vyxCrestNow(player.level)
  if (vyxCrestTraitCooldowns.size > VYX_MAX_TRACKED_CDS) {
    vyxCrestTraitCooldowns.forEach(function (readyAt, k) {
      if (now >= readyAt) vyxCrestTraitCooldowns.delete(k)
    })
  }
  var fullKey = String(player.uuid) + ':' + key
  var ready = vyxCrestTraitCooldowns.get(fullKey) || 0
  if (now < ready && ready - now <= cdTicks) return false
  vyxCrestTraitCooldowns.set(fullKey, now + cdTicks)
  return true
}

function vyxCrestDropRelicXP(entity, chance) {
  if (Math.random() < chance) {
    var stack = Item.of('relics:relic_experience_bottle')
    var drop = new VyxCrestItemEntity(entity.level, entity.x, entity.y + 0.3, entity.z, stack)
    entity.level.addFreshEntity(drop)
  }
}

// Removes one harmful effect. With a cooldown key, the cooldown starts only when there is something to remove.
function vyxCrestCleanse(player, healAmt, cdKey, cdTicks) {
  var active = player.getActiveEffects()
  if (!active) return
  var it = typeof active.values === 'function' ? active.values().iterator() : active.iterator()
  while (it.hasNext()) {
    var holder = it.next().getEffect()
    if (holder && holder.value().getCategory() === VyxCrestEffectCategory.HARMFUL) {
      if (cdKey && !vyxCrestCheckCooldown(player, cdKey, cdTicks)) return
      player.removeEffect(holder)
      player.heal(healAmt)
      return
    }
  }
}

function vyxCrestProjDistAndAirborne(source, attacker, target) {
  var pDir = source.immediate
  var dist = 0.0
  var airborne = false
  var inWater = false
  if (pDir && pDir.persistentData && pDir.persistentData.getBoolean('vyx_crest_proj_tracked')) {
    var ox = Number(pDir.persistentData.getDouble('vyx_crest_ox'))
    var oy = Number(pDir.persistentData.getDouble('vyx_crest_oy'))
    var oz = Number(pDir.persistentData.getDouble('vyx_crest_oz'))
    var dx = Number(target.x) - ox
    var dy = Number(target.y) - oy
    var dz = Number(target.z) - oz
    dist = Math.sqrt(dx * dx + dy * dy + dz * dz)
    airborne = pDir.persistentData.getBoolean('vyx_crest_airborne')
    inWater = pDir.persistentData.getBoolean('vyx_crest_in_water')
  } else {
    dist = Number(attacker.distanceTo(target))
    airborne = !attacker.onGround()
    inWater = vyxCrestIsSubmerged(attacker)
  }
  return { dist: dist, airborne: airborne, inWater: inWater }
}

function vyxCrestTriggerWarriorEmpower(player) {
  var mainKey = vyxMainGetAttuned(player)
  if (mainKey !== 'warrior' && mainKey !== 'paragon_warrior') return
  var now = vyxCrestNow(player.level)
  vyxCrestWarriorEmpower.set(String(player.uuid), now + VYX_WARRIOR_EMPOWER_TICKS)
  if (mainKey === 'paragon_warrior') {
    player.potionEffects.add('minecraft:resistance', VYX_WARRIOR_EMPOWER_TICKS, 0, true, false)
  }
}

// Combat Roll also triggers it. The listener lives in startup_scripts/vyx_crests.js, so /reload never adds a second one.
if (global.VYX_CREST_HOOKS) {
  global.VYX_CREST_HOOKS.onRoll = function (rollPlayer) {
    try { vyxCrestTriggerWarriorEmpower(rollPlayer) } catch (re) { vyxCrestErr('rollEmpower', re) }
  }
}

// =========================================================================
// UNIFIED PIPELINE DAMAGE HOOKS (NO SECOND beforeHurt HANDLER)
// =========================================================================
function vyxCrestOutgoingDamage(target, source, attacker, dmg) {
  if (vyxCrestActiveDamageGuard) return dmg
  if (!target || !source || !attacker || dmg <= 0) return dmg
  if (global.vyxIsBypassDamage(source)) return dmg
  if (global.vyxCombatHooks && global.vyxCombatHooks.inResonance) return dmg

  var mainKey = vyxMainGetAttuned(attacker)
  var slot2 = vyxCrestGetAttuned(attacker)
  if (!mainKey && !slot2) return dmg

  vyxCrestActiveDamageGuard = true
  try {
    var mult = 1.0
    var isMelee = vyxCrestIsMeleeDamage(source, attacker)
    var isProj = vyxCrestIsProjectileDamage(source, attacker)
    var isSpell = vyxCrestIsSpellDamage(source)
    var isBoss = vyxCrestIsBoss(target)
    var projInfo = isProj ? vyxCrestProjDistAndAirborne(source, attacker, target) : null
    var hpRatio = 1.0
    var maxH = Number(target.getMaxHealth())
    if (maxH > 0) hpRatio = Number(target.getHealth()) / maxH

    // ---- Slot 1: Main Path / Paragon damage bonuses ----
    if (mainKey === 'paragon_engineer' && isProj) {
      mult *= 1.10
    } else if (mainKey === 'warrior' || mainKey === 'paragon_warrior') {
      var empUntil = vyxCrestWarriorEmpower.get(String(attacker.uuid)) || 0
      if (empUntil > 0 && vyxCrestNow(attacker.level) <= empUntil) {
        mult *= mainKey === 'paragon_warrior' ? 1.15 : 1.10
      }
    } else if (mainKey === 'primordial' || mainKey === 'paragon_primordial') {
      if (vyxCrestIsOutdoors(attacker) || vyxCrestIsSubmerged(attacker) || vyxCrestIsRidingLiving(attacker)) {
        mult *= mainKey === 'paragon_primordial' ? 1.14 : 1.08
      }
    }

    // ---- Slot 2: Specialization Emblem damage bonuses ----
    if (slot2.indexOf('spec:') === 0) {
      var sp = slot2.substring(5)
      if (sp === 'industrialist') {
        if (isMelee && target.isOnFire()) mult *= 1.08
      } else if (sp === 'reaper') {
        if (hpRatio < 0.35) mult *= 1.08
      } else if (sp === 'ranger') {
        if (isProj && projInfo.dist > 18.0) mult *= 1.10
      } else if (sp === 'artillerist') {
        if (isProj && projInfo.airborne) mult *= 1.10
      } else if (sp === 'slayer') {
        if (isBoss) mult *= 1.08
      } else if (sp === 'dragonlord') {
        if (vyxCrestIsRidingLiving(attacker) || target.isOnFire()) mult *= 1.10
      } else if (sp === 'mariner') {
        if (vyxCrestIsWet(attacker)) mult *= 1.12
      }
    } else if (slot2) {
      // ---- Slot 2: Triple Apex Crest damage bonuses ----
      if (slot2 === 'warmaster') {
        if (isProj && projInfo.dist > 18.0) mult *= 1.18
      } else if (slot2 === 'godslayer') {
        if (isBoss) mult *= 1.14
      } else if (slot2 === 'skyraider') {
        if (isProj && (projInfo.airborne || projInfo.inWater)) mult *= 1.16
      } else if (slot2 === 'siegemaster') {
        if (isProj && projInfo.dist > 20.0) mult *= 1.15
        if (isBoss) mult *= 1.08
      } else if (slot2 === 'dragonsmith') {
        if (isMelee && target.isOnFire()) mult *= 1.14
      } else if (slot2 === 'thaumicwarrior') {
        if (isMelee && vyxCrestManaRatio(attacker) > 0.75) mult *= 1.12
      } else if (slot2 === 'arcanearcher') {
        if (isSpell) {
          var markKey = String(target.uuid) + ':' + String(attacker.uuid)
          var mark = vyxCrestArcaneMarks.get(markKey)
          if (mark) {
            var now = vyxCrestNow(attacker.level)
            vyxCrestArcaneMarks.delete(markKey)
            if (now <= mark.expiresAt) mult *= 1.24
          }
        }
      } else if (slot2 === 'sanguineoverlord' || slot2 === 'hexstalker') {
        if (isBoss) mult *= 1.10
      } else if (slot2 === 'warlock') {
        if (isBoss) mult *= 1.08
      } else if (slot2 === 'gravehunter') {
        if (isBoss || hpRatio < 0.35) mult *= 1.14
      } else if (slot2 === 'abyssalsovereign') {
        if (vyxCrestIsSubmerged(attacker)) mult *= 1.14
      } else if (slot2 === 'wyrmbinder') {
        if (vyxCrestIsRidingLiving(attacker) || vyxCrestIsSubmerged(attacker) || target.isOnFire()) mult *= 1.12
      } else if (slot2 === 'soulskinner') {
        if (hpRatio < 0.35) mult *= 1.12
      } else if (slot2 === 'starforged') {
        if (isMelee && target.isOnFire()) mult *= 1.12
      // ---- 60 New Apex Crests (20 Pure Masters + 40 Cross-Path Hybrids) ----
      } else if (slot2 === 'titanfoundry') {
        if (isMelee && target.isOnFire()) mult *= 1.14
      } else if (slot2 === 'arcaneinquisitor') {
        if ((isSpell || isMelee) && vyxCrestManaRatio(attacker) > 0.70) mult *= 1.12
      } else if (slot2 === 'crimsonsoulwitch' || slot2 === 'phantomcovenline' || slot2 === 'blightedreaver') {
        if (hpRatio < 0.35) mult *= 1.12
      } else if (slot2 === 'sanguinepactlord') {
        if (hpRatio < 0.35) mult *= 1.10
      } else if (slot2 === 'vanguardparagon' || slot2 === 'dreadnoughtknight' || slot2 === 'orbitalexterminator' || slot2 === 'mythiclycan') {
        if (isBoss) mult *= 1.12
      } else if (slot2 === 'siegestalker') {
        if (isProj && (projInfo.dist > 18.0 || projInfo.airborne)) mult *= 1.16
      } else if (slot2 === 'relicmarksman') {
        if (isProj && projInfo.dist > 18.0) mult *= 1.16
      } else if (slot2 === 'wyrmtidesovereign' || slot2 === 'primalleviathan') {
        if (vyxCrestIsRidingLiving(attacker) || vyxCrestIsWet(attacker) || target.isOnFire()) mult *= 1.14
      } else if (slot2 === 'blooddragon') {
        if (vyxCrestIsRidingLiving(attacker) || target.isOnFire()) mult *= 1.14
      } else if (slot2 === 'dragonsorcerer') {
        if (vyxCrestIsRidingLiving(attacker) || target.isOnFire()) mult *= 1.12
      } else if (slot2 === 'riftwyrmadmiral') {
        if (vyxCrestIsRidingLiving(attacker) || !attacker.onGround()) mult *= 1.12
      } else if (slot2 === 'abyssalautomaton') {
        if (vyxCrestIsWet(attacker)) mult *= 1.14
      } else if (slot2 === 'arcanefoundry') {
        if (target.isOnFire()) mult *= 1.12
      } else if (slot2 === 'leviathanhunter') {
        if (vyxCrestIsWet(attacker)) mult *= 1.14
        if (isBoss) mult *= 1.10
      } else if (slot2 === 'soulexecutioner') {
        if (isBoss || hpRatio < 0.35) mult *= 1.14
      } else if (slot2 === 'planarbombardier') {
        if (isProj && projInfo.airborne) mult *= 1.14
      } else if (slot2 === 'arcanerelicshot' || slot2 === 'radiantwildhunter') {
        if (isProj && projInfo.dist > 18.0) mult *= 1.14
      } else if (slot2 === 'dreadartillerist') {
        if (vyxCrestIsWet(attacker) || hpRatio < 0.35) mult *= 1.14
      } else if (slot2 === 'bloodmoonpredator') {
        if (isProj && projInfo.dist > 18.0) mult *= 1.12
      }
    }

    return mult !== 1.0 ? dmg * mult : dmg
  } catch (e) {
    vyxCrestErr('outgoingDamage', e)
    return dmg
  } finally {
    vyxCrestActiveDamageGuard = false
  }
}

function vyxCrestIncomingDamage(target, source, dmg) {
  if (vyxCrestActiveDamageGuard) return dmg
  if (!target || !target.isPlayer() || !source || dmg <= 0) return dmg
  if (global.vyxIsBypassDamage(source)) return dmg

  var slot2 = vyxCrestGetAttuned(target)
  if (!slot2) return dmg

  vyxCrestActiveDamageGuard = true
  try {
    var mult = 1.0
    var tidIn = global.vyxGetDamageTypeId(source)
    var outsideOW = vyxCrestIsOutsideOverworld(target.level)
    var attacker = source.actual
    var fromBoss = !!(attacker && vyxCrestIsBoss(attacker))

    var isExpl = (tidIn === 'minecraft:explosion' || tidIn === 'minecraft:player_explosion' || tidIn === 'minecraft:fireball' || tidIn.indexOf('explosion') >= 0)
    var isFire = (tidIn === 'minecraft:in_fire' || tidIn === 'minecraft:on_fire' || tidIn === 'minecraft:lava' || tidIn === 'minecraft:hot_floor' || tidIn === 'minecraft:fireball')

    if (slot2.indexOf('spec:') === 0) {
      var sp = slot2.substring(5)
      if (sp === 'artillerist' && isExpl) mult *= 0.90
      else if (sp === 'riftarcanist' && outsideOW) mult *= 0.94
      else if (sp === 'realmwalker' && vyxCrestIsOuterRealm(target.level)) mult *= 0.93
      else if (sp === 'divine' && fromBoss) mult *= 0.94
    } else {
      if ((slot2 === 'astralthaumaturge' || slot2 === 'worldshaper' || slot2 === 'treasurehunter' || slot2 === 'voidpilgrim' ||
           slot2 === 'nexusarchon' || slot2 === 'celestialartificer' || slot2 === 'wyrmtidesovereign' || slot2 === 'wildwoodpilgrim') && outsideOW) {
        mult *= 0.90
      } else if ((slot2 === 'riftrail' || slot2 === 'soulskinner' || slot2 === 'astralnavigator' || slot2 === 'dimensionalstalker' ||
                  slot2 === 'riftwyrmadmiral' || slot2 === 'orbitalexterminator' || slot2 === 'eclipseharbinger' ||
                  slot2 === 'riftbladetamer' || slot2 === 'safarifoundry' || slot2 === 'moonrailstalker') && outsideOW) {
        mult *= 0.92
      } else if (slot2 === 'planarbombardier') {
        if (outsideOW) mult *= 0.90
        if (isExpl) mult *= 0.88
      } else if (slot2 === 'ironfreightmaster' && (isFire || isExpl)) {
        mult *= 0.90
      } else if ((slot2 === 'dreadnoughtknight' || slot2 === 'arcanefoundry') && isExpl) {
        mult *= 0.85
      } else if (slot2 === 'hellfirewartrain' && isExpl) {
        mult *= 0.88
      } else if (slot2 === 'vanguardparagon' && fromBoss) {
        mult *= 0.90
      } else if ((slot2 === 'aegisvanguard' || slot2 === 'relicmarksman' || slot2 === 'dracolich' ||
                  slot2 === 'celestialoracle' || slot2 === 'radiantwildhunter' || slot2 === 'astralmonarch') && fromBoss) {
        mult *= 0.92
      }
    }

    return mult !== 1.0 ? dmg * mult : dmg
  } catch (e) {
    vyxCrestErr('incomingDamage', e)
    return dmg
  } finally {
    vyxCrestActiveDamageGuard = false
  }
}

function vyxCrestAttachDamageHooks() {
  var hooks = global.vyxCombatHooks
  if (!hooks) return

  hooks.crestOutgoing = vyxCrestOutgoingDamage
  hooks.crestIncoming = vyxCrestIncomingDamage

  if (Array.isArray(hooks.outgoingHooks)) {
    if (hooks.outgoingHooks.indexOf(vyxCrestOutgoingDamage) === -1) {
      hooks.outgoingHooks.push(vyxCrestOutgoingDamage)
    }
  } else if (typeof hooks.rangedBonus === 'function' && !hooks.rangedBonus._vyxCrestWrapped) {
    var origRanged = hooks.rangedBonus
    var wrappedRanged = function (target, source, attacker, dmg) {
      var d = origRanged(target, source, attacker, dmg)
      return vyxCrestOutgoingDamage(target, source, attacker, d)
    }
    wrappedRanged._vyxCrestWrapped = true
    hooks.rangedBonus = wrappedRanged
  }

  if (Array.isArray(hooks.incomingHooks)) {
    if (hooks.incomingHooks.indexOf(vyxCrestIncomingDamage) === -1) {
      hooks.incomingHooks.push(vyxCrestIncomingDamage)
    }
  } else if (typeof hooks.pipeline === 'function' && !hooks.pipeline._vyxCrestWrapped) {
    var origPipeline = hooks.pipeline
    var wrappedPipeline = function (event) {
      origPipeline(event)
      try {
        var target = event.getEntity()
        if (!target || !target.isPlayer()) return
        var source = event.getSource()
        if (!source || global.vyxIsBypassDamage(source)) return
        var cur = Number(event.getNewDamage())
        if (!cur || cur <= 0) return
        var next = vyxCrestIncomingDamage(target, source, cur)
        if (next !== cur) event.setNewDamage(next)
      } catch (e) {
        vyxCrestErr('pipelineIncoming', e)
      }
    }
    wrappedPipeline._vyxCrestWrapped = true
    hooks.pipeline = wrappedPipeline
  }
}

ServerEvents.loaded(event => {
  vyxCrestAttachDamageHooks()
})

// =========================================================================
// ATTUNEMENT INTERACTION (RIGHT-CLICK TO ATTUNE • SHIFT+RIGHT-CLICK TO CLEAR)
// =========================================================================
function vyxHarmonyLabel(level) {
  if (level === 2) return 'Pure Mastery (+20% Resonance dmg, -1s CD)'
  if (level === 1) return 'Path Harmony (+10% Resonance dmg)'
  return 'Wildcard'
}

function vyxHandleSlot1Use(player, key) {
  var def = global.VYX_MAIN_BUFFS ? global.VYX_MAIN_BUFFS[key] : null
  if (!def) return false

  var pdata = player.persistentData
  var current = vyxMainGetAttuned(player)
  var now = vyxCrestNow(player.level)
  var cdUntil = Number(pdata.getLong('vyx_main_buff_cd_until') || 0)

  if (cdUntil - now > VYX_BUFF_SWITCH_COOLDOWN_TICKS) {
    cdUntil = 0
    pdata.putLong('vyx_main_buff_cd_until', 0)
  }

  // Shift+Right-Click OR Right-Clicking the already-attuned item clears Slot 1 with ZERO cooldown.
  if (vyxCrestIsShiftDown(player) || current === key) {
    if (current) {
      pdata.putString('vyx_main_buff', '')
      vyxCrestSyncModifiers(player)
      vyxCrestActionBar(player, 'Cleared Slot 1: ' + def.title, 0xAAAAAA)
      vyxCrestPlaySound(player, 'minecraft:block.beacon.deactivate', 0.7, 1.0)
    } else {
      vyxCrestActionBar(player, 'Slot 1 is already empty.', 0xAAAAAA)
    }
    return true
  }

  if (cdUntil > 0 && now < cdUntil) {
    var remSec = Math.ceil((cdUntil - now) / 20.0)
    vyxCrestActionBar(player, 'Slot 1 swap on cooldown (' + remSec + 's remaining)', 0xFF5555)
    vyxCrestPlaySound(player, 'minecraft:entity.villager.no', 0.7, 1.0)
    return true
  }

  pdata.putString('vyx_main_buff', key)
  pdata.putLong('vyx_main_buff_cd_until', now + VYX_BUFF_SWITCH_COOLDOWN_TICKS)
  vyxCrestSyncModifiers(player)

  var harmony = vyxGetHarmonyLevel(player)
  var hMsg = harmony > 0 ? (' [' + vyxHarmonyLabel(harmony) + ']') : ''
  vyxCrestActionBar(player, '[Slot 1] Attuned: ' + def.title + hMsg, def.isParagon ? 0xD888FF : 0xFFAA00)
  vyxCrestPlaySound(player, 'minecraft:block.beacon.activate', 0.75, def.isParagon ? 1.3 : 1.15)
  return true
}

function vyxHandleSlot2Use(player, slot2Key, title) {
  var pdata = player.persistentData
  var current = vyxCrestGetAttuned(player)
  var now = vyxCrestNow(player.level)
  var cdUntil = Number(pdata.getLong('vyx_crest_cd_until') || 0)

  if (cdUntil - now > VYX_BUFF_SWITCH_COOLDOWN_TICKS) {
    cdUntil = 0
    pdata.putLong('vyx_crest_cd_until', 0)
  }

  // Shift+Right-Click OR Right-Clicking the already-attuned item clears Slot 2 with ZERO cooldown.
  if (vyxCrestIsShiftDown(player) || current === slot2Key) {
    if (current) {
      pdata.putString('vyx_crest', '')
      vyxCrestSyncModifiers(player)
      vyxCrestActionBar(player, 'Cleared Slot 2: ' + title, 0xAAAAAA)
      vyxCrestPlaySound(player, 'minecraft:block.beacon.deactivate', 0.7, 1.0)
    } else {
      vyxCrestActionBar(player, 'Slot 2 is already empty.', 0xAAAAAA)
    }
    return true
  }

  if (cdUntil > 0 && now < cdUntil) {
    var remSec = Math.ceil((cdUntil - now) / 20.0)
    vyxCrestActionBar(player, 'Slot 2 swap on cooldown (' + remSec + 's remaining)', 0xFF5555)
    vyxCrestPlaySound(player, 'minecraft:entity.villager.no', 0.7, 1.0)
    return true
  }

  pdata.putString('vyx_crest', slot2Key)
  pdata.putLong('vyx_crest_cd_until', now + VYX_BUFF_SWITCH_COOLDOWN_TICKS)
  if (slot2Key.indexOf('spec:') !== 0) vyxRecordPureMaster(player, slot2Key)
  vyxCrestSyncModifiers(player)

  var harmony = vyxGetHarmonyLevel(player)
  var hMsg = harmony > 0 ? (' [' + vyxHarmonyLabel(harmony) + ']') : ''
  vyxCrestActionBar(player, '[Slot 2] Attuned: ' + title + hMsg, slot2Key.indexOf('spec:') === 0 ? 0x55FFFF : 0xFFAA00)
  vyxCrestPlaySound(player, 'minecraft:block.beacon.activate', 0.75, slot2Key.indexOf('spec:') === 0 ? 1.05 : 1.2)
  return true
}

function vyxCrestHandleUse(player, slug) {
  var def = global.VYX_CRESTS ? global.VYX_CRESTS[slug] : null
  if (!def) return false
  return vyxHandleSlot2Use(player, slug, 'Crest of the ' + def.title)
}

ItemEvents.rightClicked(event => {
  var used = false
  try {
    if (event.level.isClientSide()) return
    var item = event.item
    if (!item || item.isEmpty()) return
    var id = String(item.id)

    if (id.indexOf('vyx:paragon_') === 0) {
      var pKey = id.substring('vyx:'.length) // e.g. 'paragon_engineer'
      if (global.VYX_MAIN_BUFFS && global.VYX_MAIN_BUFFS[pKey]) {
        used = vyxHandleSlot1Use(event.player, pKey)
      }
    } else if (id.indexOf('vyx:emblem_') === 0) {
      var eSlug = id.substring('vyx:emblem_'.length)
      if (global.VYX_MAIN_BUFFS && global.VYX_MAIN_BUFFS[eSlug]) {
        used = vyxHandleSlot1Use(event.player, eSlug)
      } else if (global.VYX_SPEC_BUFFS && global.VYX_SPEC_BUFFS[eSlug]) {
        used = vyxHandleSlot2Use(event.player, 'spec:' + eSlug, 'Emblem of ' + global.VYX_SPEC_BUFFS[eSlug].title)
      }
    } else if (id.indexOf('vyx:crest_') === 0) {
      var cSlug = id.substring('vyx:crest_'.length)
      if (global.VYX_CRESTS && global.VYX_CRESTS[cSlug]) {
        used = vyxCrestHandleUse(event.player, cSlug)
      }
    }
  } catch (e) {
    vyxCrestErr('rightClicked', e)
  }
  if (used) event.cancel()
})

// =========================================================================
// PERSISTENCE ACROSS RELOG, DEATH, LOGOUT & DIMENSION CHANGE
// =========================================================================
PlayerEvents.loggedIn(event => {
  try {
    vyxCrestAttachDamageHooks()
    vyxCrestSyncModifiers(event.player)
  } catch (e) {
    vyxCrestErr('loggedIn', e)
  }
})

PlayerEvents.loggedOut(event => {
  try {
    var uuid = String(event.player.uuid)
    vyxCrestWarriorEmpower.delete(uuid)
    // Running cooldowns stay: a relog must not reset them. Finished ones go.
    var prefix = uuid + ':'
    var logoutNow = vyxCrestNow(event.player.level)
    vyxCrestTraitCooldowns.forEach(function (cdReadyAt, k) {
      if (k.indexOf(prefix) === 0 && logoutNow >= cdReadyAt) vyxCrestTraitCooldowns.delete(k)
    })
    var suffix = ':' + uuid
    vyxCrestArcaneMarks.forEach(function (_v, k) {
      if (k.indexOf(suffix) >= 0) vyxCrestArcaneMarks.delete(k)
    })
  } catch (e) {
    vyxCrestErr('loggedOut', e)
  }
})

PlayerEvents.cloned(event => {
  try {
    var oldData = event.oldPlayer ? event.oldPlayer.persistentData : null
    var newData = event.entity ? event.entity.persistentData : null
    if (oldData && newData) {
      var keys = [
        'vyx_main_buff', 'vyx_crest',
        'vyx_pure_mastered_engineer', 'vyx_pure_mastered_archmage',
        'vyx_pure_mastered_occultist', 'vyx_pure_mastered_warrior', 'vyx_pure_mastered_primordial',
      ]
      for (var i = 0; i < keys.length; i++) {
        var v = String(oldData.getString(keys[i]) || '')
        if (v) newData.putString(keys[i], v)
      }
      var lkeys = ['vyx_main_buff_cd_until', 'vyx_crest_cd_until']
      for (var j = 0; j < lkeys.length; j++) {
        var lv = Number(oldData.getLong(lkeys[j]) || 0)
        if (lv > 0) newData.putLong(lkeys[j], lv)
      }
    }
    vyxCrestSyncModifiers(event.entity)
  } catch (e) {
    vyxCrestErr('cloned', e)
  }
})

PlayerEvents.respawned(event => {
  try {
    var player = event.player
    vyxCrestSyncModifiers(player)
    if (player.server) {
      player.server.scheduleInTicks(1, () => {
        try {
          if (player && player.isAlive()) vyxCrestSyncModifiers(player)
        } catch (se) {
          vyxCrestErr('respawnDelayed', se)
        }
      })
    }
  } catch (e) {
    vyxCrestErr('respawned', e)
  }
})

if (global.VYX_CREST_HOOKS) {
  global.VYX_CREST_HOOKS.onDimChange = function (event) {
    try {
      var player = event.getEntity()
      if (player) vyxCrestSyncModifiers(player)
    } catch (e) {
      vyxCrestErr('dimChange', e)
    }
  }
  global.VYX_CREST_HOOKS.tickPlayer = vyxCrestTickPlayer
  global.VYX_CREST_HOOKS.handleUse = vyxCrestHandleUse
  global.VYX_CREST_HOOKS.syncModifiers = vyxCrestSyncModifiers
  global.VYX_CREST_HOOKS.getHarmonyLevel = vyxGetHarmonyLevel
  global.VYX_CREST_HOOKS.getParagonProgress = vyxGetParagonProgress
}

// =========================================================================
// PROJECTILE SPAWN TRACKING (RANGE / AIRBORNE / WATER)
// =========================================================================
var VYX_PROJ_TRACK_SPECS = { 'spec:ranger': true, 'spec:artillerist': true }
var VYX_PROJ_TRACK_APEX = {
  siegemaster: true, skyraider: true, warmaster: true, ironcommando: true,
  siegestalker: true, relicmarksman: true, planarbombardier: true, arcanerelicshot: true,
  bloodmoonpredator: true, radiantwildhunter: true, riftwyrmadmiral: true, dreadartillerist: true,
}

EntityEvents.spawned(event => {
  try {
    var entity = event.entity
    if (!entity || event.level.isClientSide()) return
    if (!(entity instanceof VyxCrestProjectile)) return
    var owner = entity.getOwner()
    if (!owner || !owner.isPlayer()) return

    var slot2 = vyxCrestGetAttuned(owner)
    if (!VYX_PROJ_TRACK_SPECS[slot2] && !VYX_PROJ_TRACK_APEX[slot2]) return

    var pd = entity.persistentData
    if (pd.getBoolean('vyx_crest_proj_tracked')) return
    pd.putBoolean('vyx_crest_proj_tracked', true)
    pd.putDouble('vyx_crest_ox', Number(owner.x))
    pd.putDouble('vyx_crest_oy', Number(owner.y))
    pd.putDouble('vyx_crest_oz', Number(owner.z))
    pd.putBoolean('vyx_crest_airborne', !owner.onGround())
    pd.putBoolean('vyx_crest_in_water', vyxCrestIsSubmerged(owner))
  } catch (e) {
    vyxCrestErr('projSpawned', e)
  }
})

// =========================================================================
// EVENT-DRIVEN TRAITS: AFTER HURT, DEATH, BLOCK BREAK, FOOD EATEN
// =========================================================================
EntityEvents.afterHurt(event => {
  try {
    var target = event.entity
    var source = event.source
    if (!target || !source || target.level.isClientSide()) return

    var dmg = Number(event.damage || 0)
    if (dmg <= 0) return

    // ---- Defensive triggers when a PLAYER takes damage ----
    if (target.isPlayer() && target.isAlive()) {
      var tMain = vyxMainGetAttuned(target)
      var tSlot2 = vyxCrestGetAttuned(target)
      var maxH = Number(target.getMaxHealth())
      var curH = Number(target.getHealth())
      var hpFrac = maxH > 0 ? curH / maxH : 1.0

      if ((tMain === 'warrior' || tMain === 'paragon_warrior') && target.isBlocking()) {
        vyxCrestTriggerWarriorEmpower(target)
      }

      if (tSlot2 === 'spec:skycaptain' && !target.onGround() && hpFrac < 0.30) {
        if (vyxCrestCheckCooldown(target, 'spec_skycaptain_fall', 600)) {
          target.potionEffects.add('minecraft:slow_falling', 120, 0, false, true)
        }
      } else if (tSlot2 === 'singularityarch' && hpFrac < 0.40) {
        if (vyxCrestCheckCooldown(target, 'singularityarch', 1500)) {
          target.potionEffects.add('minecraft:absorption', 200, 2, false, true)
        }
      } else if (tSlot2 === 'soulmachinist' && hpFrac < 0.40) {
        if (vyxCrestCheckCooldown(target, 'soulmachinist', 1600)) {
          target.potionEffects.add('minecraft:absorption', 200, 1, false, true)
        }
      } else if (tSlot2 === 'chronoartificer' && hpFrac < 0.40) {
        if (vyxCrestCheckCooldown(target, 'chronoartificer', 1700)) {
          target.potionEffects.add('minecraft:absorption', 200, 1, false, true)
        }
      } else if (tSlot2 === 'radiantpaladin' && target.isBlocking()) {
        if (vyxCrestCheckCooldown(target, 'radiantpaladin', 600)) {
          target.potionEffects.add('minecraft:absorption', 160, 0, false, true)
        }
      } else if ((tSlot2 === 'stratospheresov' || tSlot2 === 'riftwyrmadmiral' || tSlot2 === 'crimsoncorsair') && !target.onGround() && hpFrac < 0.35) {
        if (vyxCrestCheckCooldown(target, tSlot2 + '_fall', 600)) {
          target.potionEffects.add('minecraft:slow_falling', 120, 0, false, true)
        }
      } else if (tSlot2 === 'crimsonreactor' && hpFrac < 0.40) {
        if (vyxCrestCheckCooldown(target, 'crimsonreactor', 1600)) {
          target.potionEffects.add('minecraft:absorption', 200, 1, false, true)
        }
      }
      return
    }

    if (global.vyxIsBypassDamage(source)) return
    var attacker = source.player
    if (!attacker || !attacker.isAlive()) return

    var aMain = vyxMainGetAttuned(attacker)
    var aSlot2 = vyxCrestGetAttuned(attacker)
    if (!aMain && !aSlot2) return

    var isMelee = vyxCrestIsMeleeDamage(source, attacker)
    var isSpell = vyxCrestIsSpellDamage(source)
    var isProj = vyxCrestIsProjectileDamage(source, attacker)
    var tid = global.vyxGetDamageTypeId(source)

    // ---- Slot 1 on-hit triggers ----
    if (aMain === 'occultist' && (isMelee || isSpell) && Math.random() < 0.10) {
      attacker.heal(2.0)
    } else if (aMain === 'paragon_occultist' && (isMelee || isSpell || isProj) && tid !== 'minecraft:wither' && tid !== 'minecraft:poison' && Math.random() < 0.15) {
      attacker.heal(3.0)
      if (VyxCrestGoetySouls) VyxCrestGoetySouls.increaseSouls(attacker, 15)
    }

    // ---- Slot 2 on-hit triggers ----
    if (aSlot2 === 'spec:battlemage') {
      if (isMelee) vyxCrestRestoreMana(attacker, 3)
    } else if (aSlot2 === 'spec:bloodmage') {
      if ((isMelee || isSpell) && Math.random() < 0.08) attacker.heal(2.0)
    } else if (aSlot2 === 'spec:witch') {
      if (target.isLiving() && tid !== 'minecraft:wither' && tid !== 'minecraft:poison' && Math.random() < 0.12) {
        var eff = Math.random() < 0.5 ? 'minecraft:poison' : 'minecraft:wither'
        target.potionEffects.add(eff, 80, 0, false, true)
      }
    } else if (aSlot2 === 'spec:bladeforged') {
      if (target.isLiving() && isMelee && attacker.isSprinting()) {
        target.potionEffects.add('minecraft:weakness', 60, 0, false, true)
      }
    } else if (aSlot2 === 'grandmagister') {
      if (isMelee) vyxCrestRestoreMana(attacker, 6)
    } else if (aSlot2 === 'bloodbinder') {
      if ((isMelee || isSpell) && Math.random() < 0.15) {
        attacker.heal(3.0)
        if (target.isLiving() && tid !== 'minecraft:wither') {
          target.potionEffects.add('minecraft:wither', 80, 0, false, true)
        }
        if (VyxCrestGoetySouls) VyxCrestGoetySouls.increaseSouls(attacker, 20)
      }
    } else if (aSlot2 === 'warmaster' || aSlot2 === 'powertrooper') {
      if (target.isLiving() && isMelee && attacker.isSprinting()) {
        target.potionEffects.add('minecraft:weakness', 80, 0, false, true)
      }
    } else if (aSlot2 === 'bloodengineer') {
      if (isMelee && Math.random() < 0.12) {
        attacker.heal(2.5)
        attacker.potionEffects.add('minecraft:haste', 60, 0, true, false)
      }
    } else if (aSlot2 === 'dragonsmith') {
      if (target.isLiving() && isMelee) {
        target.setRemainingFireTicks(Math.max(Number(target.remainingFireTicks || 0), 80))
      }
    } else if (aSlot2 === 'thaumicwarrior') {
      if (isMelee) vyxCrestRestoreMana(attacker, 5)
    } else if (aSlot2 === 'arcanearcher') {
      if (target.isLiving() && isProj) {
        if (vyxCrestArcaneMarks.size > VYX_MAX_TRACKED_MARKS) {
          var nowSweep = vyxCrestNow(attacker.level)
          vyxCrestArcaneMarks.forEach(function (val, key) {
            if (nowSweep > val.expiresAt) vyxCrestArcaneMarks.delete(key)
          })
        }
        vyxCrestArcaneMarks.set(String(target.uuid) + ':' + String(attacker.uuid), {
          expiresAt: vyxCrestNow(attacker.level) + VYX_ARCANE_MARK_TICKS,
        })
      }
    } else if (aSlot2 === 'ironcommando') {
      if (target.isLiving() && isProj) {
        var pi = vyxCrestProjDistAndAirborne(source, attacker, target)
        if (pi.dist > 18.0) {
          target.potionEffects.add('minecraft:slowness', 80, 1, false, true)
        }
      }
    } else if (aSlot2 === 'bloodknight' || aSlot2 === 'hexstalker') {
      if (target.isLiving() && tid !== 'minecraft:wither' && Math.random() < 0.15) {
        if (aSlot2 !== 'bloodknight' || isMelee) {
          target.potionEffects.add('minecraft:wither', 80, 0, false, true)
        }
      }
    } else if (aSlot2 === 'plaguewitch') {
      if (target.isLiving() && tid !== 'minecraft:wither' && Math.random() < 0.18) {
        target.potionEffects.add('minecraft:wither', 100, 0, false, true)
      }
    } else if (aSlot2 === 'soulreaver') {
      if (isMelee) {
        vyxCrestRestoreMana(attacker, 4)
        if (Math.random() < 0.12) attacker.heal(2.0)
      }
    } else if (aSlot2 === 'spellforgesavant' || aSlot2 === 'arcaneinquisitor') {
      if (isMelee) vyxCrestRestoreMana(attacker, 6)
    } else if (aSlot2 === 'crimsonsoulwitch') {
      if ((isMelee || isSpell) && tid !== 'minecraft:wither' && Math.random() < 0.16) {
        attacker.heal(3.0)
        if (target.isLiving()) target.potionEffects.add('minecraft:wither', 80, 0, false, true)
      }
    } else if (aSlot2 === 'nightshadevampire' || aSlot2 === 'phantomcovenline' || aSlot2 === 'covenskyfleet') {
      if (aSlot2 === 'covenskyfleet' && isMelee) vyxCrestRestoreMana(attacker, 4)
      var hexChance = aSlot2 === 'nightshadevampire' ? 0.15 : 0.14
      if (target.isLiving() && tid !== 'minecraft:wither' && tid !== 'minecraft:poison' && Math.random() < hexChance) {
        var hexEff = Math.random() < 0.5 ? 'minecraft:poison' : 'minecraft:wither'
        target.potionEffects.add(hexEff, 80, 0, false, true)
      }
    } else if (aSlot2 === 'vanguardparagon' || aSlot2 === 'dreadnoughtknight' || aSlot2 === 'cyberspellblade' || aSlot2 === 'demonberserker' || aSlot2 === 'riftbladetamer') {
      if (aSlot2 === 'cyberspellblade' && isMelee) vyxCrestRestoreMana(attacker, 5)
      if (target.isLiving() && isMelee && attacker.isSprinting()) {
        target.potionEffects.add('minecraft:weakness', 80, 0, false, true)
      }
    } else if (aSlot2 === 'blooddragon') {
      if ((isMelee || isSpell) && Math.random() < 0.16) {
        if (target.isLiving()) target.setRemainingFireTicks(Math.max(Number(target.remainingFireTicks || 0), 80))
        attacker.heal(vyxCrestIsRidingLiving(attacker) ? 5.0 : 3.0)
      }
    } else if (aSlot2 === 'sanguinemainframe' || aSlot2 === 'crimsonreactor') {
      if ((isMelee || isSpell) && Math.random() < 0.12) attacker.heal(2.5)
    } else if (aSlot2 === 'arcreactorsmith') {
      if (isMelee) vyxCrestRestoreMana(attacker, 5)
    } else if (aSlot2 === 'arcanerelicshot') {
      if (isProj) {
        var arsPi = vyxCrestProjDistAndAirborne(source, attacker, target)
        if (arsPi.dist > 18.0) vyxCrestRestoreMana(attacker, 6)
      }
    } else if (aSlot2 === 'sanguinebotanist') {
      if ((isProj || isSpell) && tid !== 'minecraft:poison' && Math.random() < 0.14) {
        attacker.heal(2.5)
        if (target.isLiving()) target.potionEffects.add('minecraft:poison', 80, 0, false, true)
      }
    } else if (aSlot2 === 'solarforgewarden') {
      if (target.isLiving() && tid !== 'minecraft:wither' && Math.random() < 0.14) {
        target.potionEffects.add('minecraft:wither', 80, 0, false, true)
      }
    }
  } catch (e) {
    vyxCrestErr('afterHurt', e)
  }
})

EntityEvents.death(event => {
  try {
    var entity = event.entity
    if (!entity || entity.level.isClientSide() || entity.isPlayer()) return
    var source = event.source
    if (!source) return
    var attacker = source.player
    if (!attacker || !attacker.isAlive()) return

    var aMain = vyxMainGetAttuned(attacker)
    var aSlot2 = vyxCrestGetAttuned(attacker)
    if (!aMain && !aSlot2) return

    var isSpell = vyxCrestIsSpellDamage(source)
    var isMeleeKill = vyxCrestIsMeleeDamage(source, attacker)
    var isBoss = vyxCrestIsBoss(entity)
    var isUndead = vyxCrestIsUndead(entity)
    var attHpFrac = Number(attacker.getMaxHealth()) > 0
      ? Number(attacker.getHealth()) / Number(attacker.getMaxHealth())
      : 1.0

    // ---- Slot 1 kill triggers ----
    if (aMain === 'archmage' && isSpell) {
      if (vyxCrestCheckCooldown(attacker, 'main_archmage', 100)) {
        vyxCrestRestoreManaPct(attacker, 0.05)
      }
    } else if (aMain === 'paragon_archmage' && isSpell) {
      if (vyxCrestCheckCooldown(attacker, 'paragon_archmage', 80)) {
        vyxCrestRestoreManaPct(attacker, 0.10)
        attacker.potionEffects.add('minecraft:speed', 120, 0, false, true)
      }
    }

    // ---- Slot 2 kill triggers ----
    if (aSlot2 === 'spec:network') {
      vyxCrestChargeHeldFE(attacker, 2000)
      attacker.potionEffects.add('minecraft:speed', 60, 0, true, false)
    } else if (aSlot2 === 'spec:sourceweaver') {
      if (isSpell) attacker.potionEffects.add('minecraft:haste', 120, 0, false, true)
    } else if (aSlot2 === 'spec:thaumic') {
      if (typeof entity.isMonster === 'function' && entity.isMonster()) vyxCrestRestoreMana(attacker, 10)
    } else if (aSlot2 === 'spec:enchanter') {
      if (Math.random() < 0.05) attacker.giveExperiencePoints(12)
    } else if (aSlot2 === 'spec:vampire') {
      if (vyxCrestCheckCooldown(attacker, 'spec_vampire', 200)) {
        attacker.heal(Number(attacker.getMaxHealth()) * 0.06)
      }
    } else if (aSlot2 === 'spec:demonologist') {
      if (isSpell) {
        vyxCrestRestoreMana(attacker, 15)
        if (VyxCrestGoetySouls) VyxCrestGoetySouls.increaseSouls(attacker, 8)
      }
    } else if (aSlot2 === 'spec:relichunter') {
      vyxCrestDropRelicXP(entity, 0.03)
    } else if (aSlot2 === 'grandmagister') {
      if (isSpell) {
        attacker.potionEffects.add('minecraft:haste', 200, 1, false, true)
        attacker.giveExperiencePoints(10)
      }
    } else if (aSlot2 === 'undyingsovereign') {
      if (vyxCrestCheckCooldown(attacker, 'undyingsovereign', 160)) {
        attacker.heal(Number(attacker.getMaxHealth()) * 0.12)
      }
    } else if (aSlot2 === 'godslayer' || aSlot2 === 'treasurehunter') {
      vyxCrestDropRelicXP(entity, 0.05)
    } else if (aSlot2 === 'technomancer') {
      if (isSpell) attacker.potionEffects.add('minecraft:haste', 200, 1, false, true)
    } else if (aSlot2 === 'soulmachinist') {
      if (attHpFrac < 0.30 && VyxCrestGoetySouls) {
        VyxCrestGoetySouls.increaseSouls(attacker, 20)
      }
    } else if (aSlot2 === 'powertrooper' || aSlot2 === 'cursebreaker') {
      vyxCrestDropRelicXP(entity, 0.04)
    } else if (aSlot2 === 'biomachinist') {
      if (isSpell) {
        vyxCrestRestoreMana(attacker, 20)
        attacker.potionEffects.add('minecraft:haste', 160, 0, false, true)
      }
    } else if (aSlot2 === 'radiantpaladin') {
      if ((isUndead || isBoss) && vyxCrestCheckCooldown(attacker, 'radiantpaladin', 600)) {
        attacker.potionEffects.add('minecraft:absorption', 160, 0, false, true)
      }
    } else if (aSlot2 === 'sanguineoverlord') {
      if (vyxCrestCheckCooldown(attacker, 'sanguineoverlord', 160)) {
        attacker.heal(Number(attacker.getMaxHealth()) * 0.10)
      }
    } else if (aSlot2 === 'bloodknight') {
      if (vyxCrestCheckCooldown(attacker, 'bloodknight', 200)) {
        attacker.heal(Number(attacker.getMaxHealth()) * 0.10)
      }
    } else if (aSlot2 === 'warlock') {
      if (isSpell) {
        vyxCrestRestoreMana(attacker, 35)
        if (VyxCrestGoetySouls) VyxCrestGoetySouls.increaseSouls(attacker, 15)
      }
    } else if (aSlot2 === 'dreadmechanist') {
      if ((isSpell || isMeleeKill) && VyxCrestGoetySouls) VyxCrestGoetySouls.increaseSouls(attacker, 12)
    } else if (aSlot2 === 'tidecaller') {
      if (isSpell) {
        attacker.potionEffects.add('minecraft:speed', 160, 0, false, true)
        attacker.potionEffects.add('minecraft:haste', 160, 0, false, true)
      }
    } else if (aSlot2 === 'voidpilgrim') {
      if (isSpell) {
        vyxCrestRestoreMana(attacker, 25)
        if (VyxCrestGoetySouls) VyxCrestGoetySouls.increaseSouls(attacker, 12)
      }
    } else if (aSlot2 === 'runicmainframe' || aSlot2 === 'dimensionalstalker') {
      if (vyxCrestCheckCooldown(attacker, aSlot2, 200)) {
        attacker.heal(Number(attacker.getMaxHealth()) * 0.08)
      }
      if (aSlot2 === 'runicmainframe') vyxCrestRestoreMana(attacker, 20)
    } else if (aSlot2 === 'omnigridadmiral') {
      vyxCrestChargeHeldFE(attacker, 3000)
    } else if (aSlot2 === 'stratospheresov' || aSlot2 === 'abyssalautomaton' || aSlot2 === 'sanguinemainframe') {
      vyxCrestChargeHeldFE(attacker, 2500)
    } else if (aSlot2 === 'nexusarchon') {
      if (isSpell) {
        attacker.potionEffects.add('minecraft:haste', 160, 1, false, true)
        attacker.giveExperiencePoints(12)
      }
    } else if (aSlot2 === 'celestialartificer') {
      if (Math.random() < 0.08) attacker.giveExperiencePoints(16)
    } else if (aSlot2 === 'nightmaredemon') {
      if (vyxCrestCheckCooldown(attacker, 'nightmaredemon', 160)) {
        attacker.heal(Number(attacker.getMaxHealth()) * 0.10)
      }
      if (VyxCrestGoetySouls) VyxCrestGoetySouls.increaseSouls(attacker, 20)
    } else if (aSlot2 === 'sanguinepactlord') {
      if (isSpell || isMeleeKill) {
        vyxCrestRestoreMana(attacker, 25)
        if (VyxCrestGoetySouls) VyxCrestGoetySouls.increaseSouls(attacker, 18)
        attacker.heal(2.5)
      }
    } else if (aSlot2 === 'nightshadevampire') {
      if (vyxCrestCheckCooldown(attacker, 'nightshadevampire', 180)) {
        attacker.heal(Number(attacker.getMaxHealth()) * 0.10)
      }
    } else if (aSlot2 === 'siegestalker' || aSlot2 === 'relicmarksman' || aSlot2 === 'astralmonarch') {
      vyxCrestDropRelicXP(entity, 0.05)
    } else if (aSlot2 === 'ironrelichunter') {
      vyxCrestDropRelicXP(entity, 0.05)
      if (Math.random() < 0.06) attacker.giveExperiencePoints(14)
    } else if (aSlot2 === 'blooddragon') {
      if (vyxCrestCheckCooldown(attacker, 'blooddragon', 160)) {
        attacker.heal(Number(attacker.getMaxHealth()) * 0.10)
      }
    } else if (aSlot2 === 'dragonsorcerer') {
      if (isSpell) {
        vyxCrestRestoreMana(attacker, 20)
        attacker.potionEffects.add('minecraft:resistance', 120, 0, false, true)
      }
    } else if (aSlot2 === 'dracolich' || aSlot2 === 'demonberserker') {
      if (VyxCrestGoetySouls) VyxCrestGoetySouls.increaseSouls(attacker, 15)
    } else if (aSlot2 === 'crimsonreactor') {
      vyxCrestRestoreMana(attacker, 18)
    } else if (aSlot2 === 'cyberspellblade') {
      vyxCrestChargeHeldFE(attacker, 2500)
      attacker.potionEffects.add('minecraft:speed', 80, 0, true, false)
    } else if (aSlot2 === 'clockworkenchanter') {
      vyxCrestChargeHeldFE(attacker, 2000)
      if (Math.random() < 0.08) attacker.giveExperiencePoints(14)
    } else if (aSlot2 === 'arcanefoundry' || aSlot2 === 'solarforgewarden') {
      vyxCrestRestoreMana(attacker, 15)
    } else if (aSlot2 === 'spiritlineexpress' || aSlot2 === 'familiararchon') {
      if (isSpell) {
        vyxCrestRestoreMana(attacker, aSlot2 === 'familiararchon' ? 20 : 18)
        if (VyxCrestGoetySouls) VyxCrestGoetySouls.increaseSouls(attacker, 10)
      }
    } else if (aSlot2 === 'crimsoncorsair') {
      if (vyxCrestCheckCooldown(attacker, 'crimsoncorsair', 180)) {
        attacker.heal(Number(attacker.getMaxHealth()) * 0.09)
      }
      if (isSpell) attacker.potionEffects.add('minecraft:haste', 160, 0, false, true)
    } else if (aSlot2 === 'hellfirewartrain') {
      if (VyxCrestGoetySouls) VyxCrestGoetySouls.increaseSouls(attacker, 12)
    } else if (aSlot2 === 'mythiclycan') {
      if (Math.random() < 0.06) attacker.giveExperiencePoints(14)
    } else if (aSlot2 === 'soulexecutioner') {
      if (Math.random() < 0.06) attacker.giveExperiencePoints(16)
    } else if (aSlot2 === 'arcanerelicshot' || aSlot2 === 'blightedreaver') {
      vyxCrestDropRelicXP(entity, 0.04)
    } else if (aSlot2 === 'bloodmoonpredator') {
      if (vyxCrestCheckCooldown(attacker, 'bloodmoonpredator', 180)) {
        attacker.heal(Number(attacker.getMaxHealth()) * 0.09)
      }
    } else if (aSlot2 === 'eclipseharbinger') {
      if (vyxCrestCheckCooldown(attacker, 'eclipseharbinger', 200)) {
        attacker.heal(Number(attacker.getMaxHealth()) * 0.08)
      }
    } else if (aSlot2 === 'voidspellsinger') {
      if (isSpell) {
        vyxCrestRestoreMana(attacker, 22)
        attacker.potionEffects.add('minecraft:haste', 160, 0, false, true)
      }
    }
  } catch (e) {
    vyxCrestErr('death', e)
  }
})

BlockEvents.broken(event => {
  try {
    var player = event.player
    if (!player || player.level.isClientSide() || player.isCreative()) return
    var slot2 = vyxCrestGetAttuned(player)
    if (slot2 === 'spec:contraption') {
      if (Math.random() < 0.04) player.giveExperiencePoints(4)
    } else if (slot2 === 'spellwright') {
      if (Math.random() < 0.06) {
        player.giveExperiencePoints(6)
        vyxCrestRestoreMana(player, 5)
      }
    } else if (slot2 === 'titanfoundry' || slot2 === 'clockworkenchanter') {
      if (Math.random() < 0.06) player.giveExperiencePoints(6)
    } else if (slot2 === 'tidalbotanist') {
      if (Math.random() < 0.05) player.giveExperiencePoints(5)
    }
  } catch (e) {
    vyxCrestErr('blockBroken', e)
  }
})

ItemEvents.foodEaten(event => {
  try {
    var entity = event.entity
    if (!entity || !entity.isPlayer() || entity.level.isClientSide()) return
    var slot2 = vyxCrestGetAttuned(entity)
    if (slot2 === 'cursebreaker') {
      vyxCrestCleanse(entity, 2.0, 'cursebreaker_eat', 400)
    } else if (slot2 === 'celestialoracle') {
      vyxCrestCleanse(entity, 2.0, 'celestialoracle_eat', 400)
    }
  } catch (e) {
    vyxCrestErr('foodEaten', e)
  }
})

// =========================================================================
// SLOW 1-SECOND PLAYER TICK (PASSIVE AURA TRAITS & MODIFIER GUARD)
// =========================================================================
function vyxCrestOnTrain(player) {
  var v = player.getVehicle()
  return !!v && String(v.type) === 'create:carriage_contraption'
}

function vyxCrestHasNearbyTeammate(player) {
  var players = player.level.players
  if (!players) return false
  var len = typeof players.size === 'function' ? players.size() : players.length
  for (var i = 0; i < len; i++) {
    var other = typeof players.get === 'function' ? players.get(i) : players[i]
    if (!other || other === player || !other.isAlive() || other.isSpectator()) continue
    if (player.distanceToSqr(other) <= 1024.0 && vyxCrestAreTeammates(player, other)) return true
  }
  return false
}

function vyxCrestExtendRegen(player, amp) {
  var existing = player.potionEffects.getActive('minecraft:regeneration')
  var exAmp = existing && existing.amplifier != null ? Number(existing.amplifier) : (existing && typeof existing.getAmplifier === 'function' ? Number(existing.getAmplifier()) : 0)
  if (existing && exAmp > amp) return
  if (!existing || Number(existing.duration) <= 25) {
    var nextDur = existing ? (Number(existing.duration) + 50) : 100
    player.potionEffects.add('minecraft:regeneration', nextDur, amp, true, false)
  }
}

function vyxCrestBuffCompanions(player, strengthAmp, resistAmp, petsOnly) {
  var box = player.boundingBox.inflate(16.0)
  var nearby = player.level.getEntitiesOfClass(VyxCrestLiving, box)
  for (var j = 0; j < nearby.size(); j++) {
    var ent = nearby.get(j)
    if (!ent || ent === player || ent.isPlayer() || !ent.isAlive()) continue
    if (player.distanceToSqr(ent) > 256.0) continue
    var isOwnedServant = global.vyxIsPlayerServantOrPet && global.vyxIsPlayerServantOrPet(ent) && vyxCrestIsOwnedByPlayer(ent, player)
    var isTamed = VyxCrestTamable && ent instanceof VyxCrestTamable && ent.isTame() && vyxCrestIsOwnedByPlayer(ent, player)
    if ((petsOnly && isTamed) || (!petsOnly && (isOwnedServant || isTamed))) {
      if (strengthAmp >= 0) ent.potionEffects.add('minecraft:strength', 45, strengthAmp, true, false)
      if (resistAmp >= 0) ent.potionEffects.add('minecraft:resistance', 45, resistAmp, true, false)
    }
  }
}

function vyxCrestUpdateNightSpellPower(player, bonus) {
  var spAttr = player.getAttribute('irons_spellbooks:spell_power')
  if (!spAttr) return
  if (bonus > 0) {
    var curNight = spAttr.getModifier(VYX_NIGHT_SP_RL)
    if (!curNight || Math.abs(Number(curNight.getAmount()) - bonus) > 0.0001) {
      spAttr.addOrReplacePermanentModifier(new VyxCrestAttrMod(VYX_NIGHT_SP_RL, bonus, VyxCrestAttrOp.ADD_MULTIPLIED_BASE))
    }
  } else if (spAttr.hasModifier(VYX_NIGHT_SP_RL)) {
    spAttr['removeModifier(net.minecraft.resources.ResourceLocation)'](VYX_NIGHT_SP_RL)
  }
}

function vyxCrestTickPlayer(player) {
  var mainDef = vyxMainGetDef(player)
  var s2 = vyxSlot2GetDef(player)
  if (!mainDef && !s2) return

  vyxCrestVerifyModifiers(player, mainDef, s2)

  var mainKey = mainDef ? mainDef.key : ''
  var slot2 = s2 ? s2.key : ''
  var nightSPBonus = 0

  // ---- Slot 1 Passive Traits ----
  if (mainKey === 'engineer' || mainKey === 'paragon_engineer') {
    if (vyxCrestIsHoldingTool(player)) {
      player.potionEffects.add('minecraft:haste', 45, mainKey === 'paragon_engineer' ? 1 : 0, true, false)
      try {
        var fd = player.getFoodData()
        if (fd && typeof fd.getExhaustionLevel === 'function' && typeof fd.setExhaustion === 'function') {
          var ex = Number(fd.getExhaustionLevel())
          if (ex > 0) fd.setExhaustion(Math.max(0, ex - 0.12))
        }
      } catch (e) {
        vyxCrestErr('engineerHunger', e)
      }
    }
  } else if (mainKey === 'occultist' || mainKey === 'paragon_occultist') {
    if (vyxCrestIsInDarkness(player)) {
      player.potionEffects.add('minecraft:night_vision', 260, 0, true, false)
    }
  } else if (mainKey === 'warrior' || mainKey === 'paragon_warrior') {
    if (player.isBlocking()) vyxCrestTriggerWarriorEmpower(player)
  } else if (mainKey === 'primordial' || mainKey === 'paragon_primordial') {
    var sub = vyxCrestIsSubmerged(player)
    if (vyxCrestIsOutdoors(player) || sub || vyxCrestIsRidingLiving(player)) {
      vyxCrestExtendRegen(player, 0)
    }
    if (mainKey === 'paragon_primordial' && sub) {
      player.potionEffects.add('minecraft:water_breathing', 45, 0, true, false)
    }
  }

  // ---- Slot 2 Passive Traits ----
  if (slot2 === 'spec:railbaron' || slot2 === 'riftrail') {
    if (vyxCrestOnTrain(player) || vyxCrestHasNearbyTeammate(player)) {
      player.potionEffects.add('minecraft:speed', 45, 0, true, false)
      player.potionEffects.add('minecraft:haste', 45, 0, true, false)
    }
  } else if (slot2 === 'spec:skycaptain') {
    var scHp = Number(player.getMaxHealth()) > 0 ? Number(player.getHealth()) / Number(player.getMaxHealth()) : 1.0
    if (!player.onGround() && scHp < 0.30 && vyxCrestCheckCooldown(player, 'spec_skycaptain_fall', 600)) {
      player.potionEffects.add('minecraft:slow_falling', 120, 0, false, true)
    }
  } else if (slot2 === 'spec:atomic') {
    if (vyxCrestIsOtherPlanet(player.level) || Number(player.y) > 160.0) {
      player.potionEffects.add('minecraft:resistance', 45, 0, true, false)
    }
  } else if (slot2 === 'spec:stargazer') {
    if (vyxCrestIsNightOpenSky(player)) {
      player.potionEffects.add('minecraft:night_vision', 260, 0, true, false)
      nightSPBonus = Math.max(nightSPBonus, 0.08)
    }
  } else if (slot2 === 'spec:necromancer') {
    vyxCrestBuffCompanions(player, 0, -1, false)
  } else if (slot2 === 'spec:werewolf') {
    if (vyxCrestIsNightOpenSky(player)) {
      player.potionEffects.add('minecraft:strength', 45, 0, true, false)
      player.potionEffects.add('minecraft:night_vision', 260, 0, true, false)
    }
  } else if (slot2 === 'spec:mariner') {
    if (vyxCrestIsWet(player)) {
      player.potionEffects.add('minecraft:water_breathing', 45, 0, true, false)
      player.potionEffects.add('minecraft:dolphins_grace', 45, 0, true, false)
    }
  } else if (slot2 === 'spec:beasttamer') {
    vyxCrestBuffCompanions(player, -1, 0, true)
  } else if (slot2 === 'spec:druid') {
    if (vyxCrestIsOutdoors(player) && vyxCrestIsNaturalTerrain(player)) {
      vyxCrestExtendRegen(player, 0)
    }
  } else if (slot2 === 'grandartificer') {
    if (vyxCrestIsHoldingTool(player)) {
      player.potionEffects.add('minecraft:haste', 45, 1, true, false)
    }
    if (!player.onGround() || vyxCrestOnTrain(player) || player.getVehicle()) {
      vyxCrestExtendRegen(player, 0)
    }
  } else if (slot2 === 'singularityarch') {
    if (vyxCrestIsOtherPlanet(player.level)) {
      player.potionEffects.add('minecraft:resistance', 45, 0, true, false)
    }
  } else if (slot2 === 'astralthaumaturge') {
    if (vyxCrestIsNightOpenSky(player)) {
      player.potionEffects.add('minecraft:night_vision', 260, 0, true, false)
      nightSPBonus = Math.max(nightSPBonus, 0.15)
    }
  } else if (slot2 === 'undyingsovereign') {
    vyxCrestBuffCompanions(player, 1, -1, false)
  } else if (slot2 === 'beastrider') {
    var bMount = player.getVehicle()
    if (bMount && bMount.isLiving() && bMount.isAlive()) {
      player.potionEffects.add('minecraft:resistance', 45, 0, true, false)
      player.potionEffects.add('minecraft:strength', 45, 0, true, false)
      bMount.potionEffects.add('minecraft:resistance', 45, 0, true, false)
      bMount.potionEffects.add('minecraft:strength', 45, 0, true, false)
    }
    vyxCrestBuffCompanions(player, 0, 0, true)
  } else if (slot2 === 'worldshaper') {
    if (vyxCrestIsSubmerged(player)) {
      player.potionEffects.add('minecraft:water_breathing', 45, 0, true, false)
      player.potionEffects.add('minecraft:dolphins_grace', 45, 0, true, false)
    }
    if (vyxCrestIsOutdoors(player)) vyxCrestExtendRegen(player, 0)
  } else if (slot2 === 'technomancer') {
    if (vyxCrestIsNightOpenSky(player)) nightSPBonus = Math.max(nightSPBonus, 0.10)
  } else if (slot2 === 'rocketeer') {
    if (vyxCrestIsOtherPlanet(player.level) || (!player.onGround() && Number(player.y) > 160.0)) {
      player.potionEffects.add('minecraft:resistance', 45, 0, true, false)
    }
  } else if (slot2 === 'biomachinist') {
    if (vyxCrestIsOutdoors(player)) vyxCrestExtendRegen(player, 0)
  } else if (slot2 === 'skyraider') {
    if (vyxCrestIsSubmerged(player)) {
      player.potionEffects.add('minecraft:water_breathing', 45, 0, true, false)
    }
  } else if (slot2 === 'ironcommando') {
    if (vyxCrestHasNearbyTeammate(player)) {
      player.potionEffects.add('minecraft:speed', 45, 0, true, false)
    }
  } else if (slot2 === 'aegisvanguard') {
    var aHp = Number(player.getMaxHealth()) > 0 ? Number(player.getHealth()) / Number(player.getMaxHealth()) : 1.0
    if (player.level.isNight() || aHp < 0.60) {
      player.potionEffects.add('minecraft:strength', 45, 0, true, false)
    }
  } else if (slot2 === 'plaguewitch' || slot2 === 'dreadmechanist' || slot2 === 'chronoartificer') {
    vyxCrestBuffCompanions(player, 0, -1, false)
  } else if (slot2 === 'abyssalsovereign') {
    if (vyxCrestIsSubmerged(player)) {
      player.potionEffects.add('minecraft:water_breathing', 45, 0, true, false)
    }
    vyxCrestBuffCompanions(player, 0, 0, false)
  } else if (slot2 === 'moonseer') {
    if (vyxCrestIsNightOpenSky(player)) {
      player.potionEffects.add('minecraft:strength', 45, 0, true, false)
      player.potionEffects.add('minecraft:night_vision', 260, 0, true, false)
      vyxCrestExtendRegen(player, 0)
    }
  } else if (slot2 === 'wildwarden') {
    if (vyxCrestIsOutdoors(player)) vyxCrestExtendRegen(player, 0)
    vyxCrestBuffCompanions(player, 0, 0, true)
  } else if (slot2 === 'tidecaller') {
    if (vyxCrestIsSubmerged(player)) {
      player.potionEffects.add('minecraft:water_breathing', 45, 0, true, false)
      player.potionEffects.add('minecraft:dolphins_grace', 45, 0, true, false)
    }
  } else if (slot2 === 'relictamer') {
    var rMount = player.getVehicle()
    if ((rMount && rMount.isLiving() && rMount.isAlive()) || player.isFallFlying()) {
      player.potionEffects.add('minecraft:resistance', 45, 0, true, false)
      vyxCrestExtendRegen(player, 0)
      if (rMount && rMount.isLiving() && rMount.isAlive()) {
        rMount.potionEffects.add('minecraft:resistance', 45, 0, true, false)
        rMount.potionEffects.add('minecraft:regeneration', 60, 0, true, false)
      }
    }
  } else if (slot2 === 'radiantpaladin') {
    if (player.isBlocking() && vyxCrestCheckCooldown(player, 'radiantpaladin', 600)) {
      player.potionEffects.add('minecraft:absorption', 160, 0, false, true)
    }
  } else if (slot2 === 'astralnavigator') {
    var isGliding = player.isFallFlying()
    var isFlying = !!(player.abilities && player.abilities.flying)
    if (isGliding || isFlying || Number(player.y) > 180.0) {
      vyxCrestExtendRegen(player, 0)
    }
  } else if (slot2 === 'starforged') {
    if (vyxCrestIsOtherPlanet(player.level) || vyxCrestIsNightOpenSky(player)) {
      player.potionEffects.add('minecraft:resistance', 45, 0, true, false)
    }
  } else if (slot2 === 'frontierfleet') {
    var fMount = player.getVehicle()
    if (fMount && fMount.isLiving() && fMount.isAlive()) {
      fMount.potionEffects.add('minecraft:resistance', 45, 0, true, false)
    }
    vyxCrestBuffCompanions(player, -1, 0, true)
    if (vyxCrestHasNearbyTeammate(player)) {
      player.potionEffects.add('minecraft:speed', 45, 0, true, false)
      player.potionEffects.add('minecraft:haste', 45, 0, true, false)
    }
  } else if (slot2 === 'dimensionalstalker') {
    vyxCrestBuffCompanions(player, -1, 0, true)
  } else if (slot2 === 'titanfoundry') {
    if (vyxCrestIsHoldingTool(player)) {
      player.potionEffects.add('minecraft:haste', 45, 1, true, false)
    }
  } else if (slot2 === 'omnigridadmiral' || slot2 === 'hellfirewartrain') {
    if (vyxCrestOnTrain(player) || vyxCrestHasNearbyTeammate(player)) {
      player.potionEffects.add('minecraft:speed', 45, 0, true, false)
      player.potionEffects.add('minecraft:haste', 45, 0, true, false)
    }
  } else if (slot2 === 'ironfreightmaster') {
    var onTr = vyxCrestOnTrain(player)
    if (onTr) player.potionEffects.add('minecraft:speed', 45, 0, true, false)
    if (onTr || vyxCrestIsHoldingTool(player)) {
      player.potionEffects.add('minecraft:haste', 45, 1, true, false)
    }
  } else if (slot2 === 'stratospheresov') {
    if (vyxCrestIsOtherPlanet(player.level) || Number(player.y) > 150.0) {
      player.potionEffects.add('minecraft:resistance', 45, 0, true, false)
    }
    var ssHp = Number(player.getMaxHealth()) > 0 ? Number(player.getHealth()) / Number(player.getMaxHealth()) : 1.0
    if (!player.onGround() && ssHp < 0.35 && vyxCrestCheckCooldown(player, 'stratospheresov_fall', 600)) {
      player.potionEffects.add('minecraft:slow_falling', 120, 0, false, true)
    }
  } else if (slot2 === 'spellforgesavant') {
    if (vyxCrestIsNightOpenSky(player)) {
      player.potionEffects.add('minecraft:night_vision', 260, 0, true, false)
      nightSPBonus = Math.max(nightSPBonus, 0.14)
    }
  } else if (slot2 === 'celestialartificer' || slot2 === 'dragonsorcerer') {
    if (vyxCrestIsNightOpenSky(player)) {
      nightSPBonus = Math.max(nightSPBonus, 0.12)
    }
  } else if (slot2 === 'nightmaredemon' || slot2 === 'nightshadevampire') {
    vyxCrestBuffCompanions(player, 1, -1, false)
  } else if (slot2 === 'wyrmtidesovereign' || slot2 === 'abyssalautomaton' || slot2 === 'leviathanhunter') {
    if (vyxCrestIsWet(player)) {
      player.potionEffects.add('minecraft:water_breathing', 45, 0, true, false)
      player.potionEffects.add('minecraft:dolphins_grace', 45, 0, true, false)
    }
  } else if (slot2 === 'moongrovealpha') {
    if (vyxCrestIsNightOpenSky(player)) {
      player.potionEffects.add('minecraft:strength', 45, 0, true, false)
      player.potionEffects.add('minecraft:night_vision', 260, 0, true, false)
    }
    if (vyxCrestIsOutdoors(player)) vyxCrestExtendRegen(player, 0)
    vyxCrestBuffCompanions(player, 0, 0, true)
  } else if (slot2 === 'primalleviathan') {
    if (vyxCrestIsWet(player)) {
      player.potionEffects.add('minecraft:water_breathing', 45, 0, true, false)
      player.potionEffects.add('minecraft:dolphins_grace', 45, 0, true, false)
    }
    if (vyxCrestIsNightOpenSky(player)) {
      player.potionEffects.add('minecraft:strength', 45, 0, true, false)
    }
  } else if (slot2 === 'wildwoodpilgrim') {
    if (vyxCrestIsOutdoors(player)) vyxCrestExtendRegen(player, 0)
    vyxCrestBuffCompanions(player, 0, 0, true)
  } else if (slot2 === 'dracolich') {
    vyxCrestBuffCompanions(player, 1, 0, false)
  } else if (slot2 === 'riftwyrmadmiral' || slot2 === 'crimsoncorsair') {
    var rfHp = Number(player.getMaxHealth()) > 0 ? Number(player.getHealth()) / Number(player.getMaxHealth()) : 1.0
    if (!player.onGround() && rfHp < 0.35 && vyxCrestCheckCooldown(player, slot2 + '_fall', 600)) {
      player.potionEffects.add('minecraft:slow_falling', 120, 0, false, true)
    }
  } else if (slot2 === 'sanguinemainframe' || slot2 === 'voidspellsinger') {
    vyxCrestBuffCompanions(player, 0, -1, false)
  } else if (slot2 === 'arcreactorsmith') {
    if (vyxCrestIsOtherPlanet(player.level) || Number(player.y) > 160.0) {
      player.potionEffects.add('minecraft:resistance', 45, 0, true, false)
    }
    if (vyxCrestIsHoldingTool(player)) {
      player.potionEffects.add('minecraft:haste', 45, 0, true, false)
    }
  } else if (slot2 === 'starlitironlich') {
    if (vyxCrestIsNightOpenSky(player)) {
      player.potionEffects.add('minecraft:night_vision', 260, 0, true, false)
      nightSPBonus = Math.max(nightSPBonus, 0.12)
    }
    vyxCrestBuffCompanions(player, 0, 0, false)
  } else if (slot2 === 'spiritlineexpress') {
    if (vyxCrestOnTrain(player) || vyxCrestHasNearbyTeammate(player)) {
      player.potionEffects.add('minecraft:speed', 45, 0, true, false)
      player.potionEffects.add('minecraft:haste', 45, 0, true, false)
    }
    if (vyxCrestIsOutdoors(player)) vyxCrestExtendRegen(player, 0)
  } else if (slot2 === 'phantomcovenline') {
    if (vyxCrestOnTrain(player)) {
      player.potionEffects.add('minecraft:speed', 45, 0, true, false)
    }
  } else if (slot2 === 'covenskyfleet') {
    if (!player.onGround()) vyxCrestExtendRegen(player, 0)
  } else if (slot2 === 'orbitalexterminator') {
    if (vyxCrestIsOtherPlanet(player.level)) {
      player.potionEffects.add('minecraft:resistance', 45, 0, true, false)
    }
  } else if (slot2 === 'mythiclycan' || slot2 === 'bloodmoonpredator') {
    if (vyxCrestIsNightOpenSky(player)) {
      player.potionEffects.add('minecraft:strength', 45, 0, true, false)
      player.potionEffects.add('minecraft:night_vision', 260, 0, true, false)
    }
  } else if (slot2 === 'dreadartillerist') {
    if (vyxCrestIsSubmerged(player)) {
      player.potionEffects.add('minecraft:water_breathing', 45, 0, true, false)
    }
  } else if (slot2 === 'eclipseharbinger' || slot2 === 'celestialoracle') {
    if (vyxCrestIsNightOpenSky(player)) {
      player.potionEffects.add('minecraft:night_vision', 260, 0, true, false)
      nightSPBonus = Math.max(nightSPBonus, 0.12)
    }
  } else if (slot2 === 'demonberserker') {
    var dbHp = Number(player.getMaxHealth()) > 0 ? Number(player.getHealth()) / Number(player.getMaxHealth()) : 1.0
    if (player.level.isNight() || dbHp < 0.55) {
      player.potionEffects.add('minecraft:strength', 45, 0, true, false)
    }
  } else if (slot2 === 'sanguinebotanist' || slot2 === 'blightedreaver') {
    if (vyxCrestIsOutdoors(player)) vyxCrestExtendRegen(player, 0)
  } else if (slot2 === 'familiararchon') {
    vyxCrestBuffCompanions(player, 0, 0, false)
  } else if (slot2 === 'riftbladetamer') {
    var rbMount = player.getVehicle()
    if (rbMount && rbMount.isLiving() && rbMount.isAlive()) {
      rbMount.potionEffects.add('minecraft:resistance', 45, 0, true, false)
      rbMount.potionEffects.add('minecraft:strength', 45, 0, true, false)
    }
    vyxCrestBuffCompanions(player, 0, 0, true)
  } else if (slot2 === 'radiantwildhunter' || slot2 === 'safarifoundry') {
    var rwMount = player.getVehicle()
    if (rwMount && rwMount.isLiving() && rwMount.isAlive()) {
      rwMount.potionEffects.add('minecraft:resistance', 45, 0, true, false)
    }
    vyxCrestBuffCompanions(player, -1, 0, true)
  } else if (slot2 === 'tidalbotanist') {
    if (vyxCrestIsWet(player)) {
      player.potionEffects.add('minecraft:water_breathing', 45, 0, true, false)
      player.potionEffects.add('minecraft:dolphins_grace', 45, 0, true, false)
    }
    if (vyxCrestIsOutdoors(player)) vyxCrestExtendRegen(player, 0)
  } else if (slot2 === 'astralmonarch') {
    var amFly = player.isFallFlying() || !!(player.abilities && player.abilities.flying)
    if (amFly) vyxCrestExtendRegen(player, 0)
  } else if (slot2 === 'solarforgewarden') {
    if (vyxCrestIsOtherPlanet(player.level) || Number(player.y) > 160.0) {
      player.potionEffects.add('minecraft:resistance', 45, 0, true, false)
    }
  } else if (slot2 === 'moonrailstalker') {
    if (vyxCrestIsNightOpenSky(player)) {
      player.potionEffects.add('minecraft:strength', 45, 0, true, false)
      player.potionEffects.add('minecraft:night_vision', 260, 0, true, false)
    }
    if (vyxCrestOnTrain(player) || vyxCrestHasNearbyTeammate(player)) {
      player.potionEffects.add('minecraft:speed', 45, 0, true, false)
      player.potionEffects.add('minecraft:haste', 45, 0, true, false)
    }
  }

  vyxCrestUpdateNightSpellPower(player, nightSPBonus)
}

ServerEvents.tick(event => {
  var hooks = global.vyxCombatHooks
  if (hooks && !Array.isArray(hooks.incomingHooks)) {
    var needPipelineWrap = !hooks.pipeline || !hooks.pipeline._vyxCrestWrapped
    var needRangedWrap = typeof hooks.rangedBonus === 'function' && !hooks.rangedBonus._vyxCrestWrapped
    if (needPipelineWrap || needRangedWrap) vyxCrestAttachDamageHooks()
  }

  var tick = Number(event.server.tickCount)
  if (tick % 20 !== 0) return

  if (tick % 200 === 0 && vyxCrestArcaneMarks.size > 0) {
    var now = vyxCrestNow(event.server)
    vyxCrestArcaneMarks.forEach(function (val, key) {
      if (now > val.expiresAt) vyxCrestArcaneMarks.delete(key)
    })
  }

  try {
    var players = event.server.players
    for (var i = 0; i < players.length; i++) {
      var p = players[i]
      if (p && p.isAlive() && !p.isSpectator()) {
        vyxCrestTickPlayer(p)
      }
    }
  } catch (e) {
    vyxCrestErr('serverTick', e)
  }
})

// =========================================================================
// COMMANDS: /vyx buffs  &  /vyxbuffs
// =========================================================================
function vyxFormatRemCd(player, cdKey) {
  var now = vyxCrestNow(player.level)
  var until = Number(player.persistentData.getLong(cdKey) || 0)
  if (until <= now || until - now > VYX_BUFF_SWITCH_COOLDOWN_TICKS) return 'Ready'
  return Math.ceil((until - now) / 20.0) + 's'
}

function vyxShowBuffs(ctx) {
  var player = ctx.source.player
  if (!player) {
    ctx.source.sendFailure(Text.red('This command can only be run by a player.'))
    return 0
  }

  var mainDef = vyxMainGetDef(player)
  var s2 = vyxSlot2GetDef(player)
  var harmony = vyxGetHarmonyLevel(player)

  player.tell(Text.gold('══════ Vyx Active Buffs ══════'))

  // Slot 1
  var s1Cd = vyxFormatRemCd(player, 'vyx_main_buff_cd_until')
  if (mainDef) {
    var tag1 = mainDef.isParagon ? 'Paragon Ascension' : 'Main Path'
    player.tell(Text.yellow('[Slot 1 · ' + tag1 + '] ').append(mainDef.isParagon ? Text.lightPurple(mainDef.title) : Text.gold(mainDef.title)))
    player.tell(Text.aqua('  Always-On: ' + mainDef.bonusText))
    player.tell(Text.gray('  Trait: ' + mainDef.traitText))
    if (!mainDef.isParagon && mainDef.mainPath) {
      var pProg = vyxGetParagonProgress(player, mainDef.mainPath)
      player.tell(Text.darkGray('  Paragon Ascension: ' + pProg.count + '/' + pProg.required + ' Pure Path Masters (any 2 of ' + pProg.total + ')'))
    }
    player.tell(Text.darkGray('  Swap Cooldown: ' + s1Cd))
  } else {
    player.tell(Text.yellow('[Slot 1 · Main Path] ').append(Text.darkGray('Empty (right-click a Main or Paragon Emblem)')))
  }

  // Slot 2
  var s2Cd = vyxFormatRemCd(player, 'vyx_crest_cd_until')
  if (s2 && s2.def) {
    var d2 = s2.def
    var tag2 = s2.isSpec ? 'Specialization Emblem' : (d2.isPure ? 'Pure Path Master Apex' : 'Apex Specialization')
    player.tell(Text.yellow('[Slot 2 · ' + tag2 + '] ').append(s2.isSpec ? Text.aqua(d2.title) : Text.gold(d2.title)))
    player.tell(Text.aqua('  Always-On: ' + d2.bonusText))
    player.tell(Text.gray('  Trait: ' + d2.traitText))
    if (d2.school) {
      var sName = d2.school.charAt(0).toUpperCase() + d2.school.slice(1)
      player.tell(Text.lightPurple('  Resonance School: ' + sName + ' (+15% dmg)'))
    }
    player.tell(Text.darkGray('  Swap Cooldown: ' + s2Cd))
  } else {
    player.tell(Text.yellow('[Slot 2 · Spec / Apex] ').append(Text.darkGray('Empty (right-click a Specialization Emblem or Apex Crest)')))
  }

  // Path Harmony
  var hText = harmony === 2
    ? Text.gold('★★ Pure Mastery (+20% Resonance dmg, -1s reaction CD)')
    : (harmony === 1
      ? Text.green('★ Path Harmony (+10% Resonance dmg)')
      : Text.gray('Wildcard (no Resonance synergy bonus)'))
  player.tell(Text.yellow('[Path Harmony] ').append(hText))
  player.tell(Text.darkGray('Right-click to attune • Shift+Right-click to clear (0s CD)'))
  return 1
}

ServerEvents.commandRegistry(event => {
  var C = event.commands

  event.register(
    C.literal('vyx')
      .executes(vyxShowBuffs)
      .then(C.literal('buffs').executes(vyxShowBuffs))
  )

  event.register(
    C.literal('vyxbuffs').executes(vyxShowBuffs)
  )
})
