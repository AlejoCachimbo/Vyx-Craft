// Vyx-Craft Boss Echoes System (NeoForge 1.21.1 · KubeJS 7)
// Feeds the mod systems each participating player actually carries/wears when a boss or Ascendant dies.
// Complements server_scripts/vyx_loot_tables.js without duplicating its item drops.

var vyxEchoErrContexts = {}
function vyxEchoErr(ctx, err) {
  if (!vyxEchoErrContexts[ctx]) {
    vyxEchoErrContexts[ctx] = true
    console.error('[Vyx BossEchoes] ' + ctx + ': ' + err)
  }
}

var VyxEchoRL = Java.loadClass('net.minecraft.resources.ResourceLocation')
var VyxEchoBuiltInReg = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
var VyxEchoFakePlayer = null
var VyxEchoEnergyCap = null
var VyxEchoFluidCap = null
var VyxEchoFluidStack = null
var VyxEchoFluidExec = null
var VyxEchoAnimaHelper = null
var VyxEchoAnimaTicket = null
var VyxEchoMalumPouch = null
var VyxEchoArsCap = null
var VyxEchoIronsMagic = null
var VyxEchoSyncMana = null
var VyxEchoPacketDist = null
var VyxEchoThaumKnow = null
var VyxEchoThaumKnowType = null
var VyxEchoThaumCats = null
var VyxEchoTombstone = null
var VyxEchoIRelic = null
var VyxEchoGemReg = null
var VyxEchoGenCtx = null
var VyxEchoPurity = null
var VyxEchoColonyMgr = null
var VyxEchoAccessories = null

try { VyxEchoFakePlayer = Java.loadClass('net.neoforged.neoforge.common.util.FakePlayer') } catch (e) { vyxEchoErr('load_fakeplayer', e) }
try { VyxEchoEnergyCap = Java.loadClass('net.neoforged.neoforge.capabilities.Capabilities$EnergyStorage').ITEM } catch (e) { vyxEchoErr('load_energy_cap', e) }
try {
  VyxEchoFluidCap = Java.loadClass('net.neoforged.neoforge.capabilities.Capabilities$FluidHandler').ITEM
  VyxEchoFluidStack = Java.loadClass('net.neoforged.neoforge.fluids.FluidStack')
  VyxEchoFluidExec = Java.loadClass('net.neoforged.neoforge.fluids.capability.IFluidHandler$FluidAction').EXECUTE
} catch (e) { vyxEchoErr('load_fluid_cap', e) }
try {
  VyxEchoAnimaHelper = Java.loadClass('com.breakinblocks.neovitae.util.helper.AnimaHelper')
  VyxEchoAnimaTicket = Java.loadClass('com.breakinblocks.neovitae.api.soul.AnimaTicket')
} catch (e) { vyxEchoErr('load_anima', e) }
try { VyxEchoMalumPouch = Java.loadClass('com.sammy.malum.common.item.curiosities.pouch.SoulwovenPouchItem') } catch (e) { vyxEchoErr('load_malum_pouch', e) }
try { VyxEchoArsCap = Java.loadClass('com.hollingsworth.arsnouveau.setup.registry.CapabilityRegistry') } catch (e) { vyxEchoErr('load_ars_cap', e) }
try {
  VyxEchoIronsMagic = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
  VyxEchoSyncMana = Java.loadClass('io.redspace.ironsspellbooks.network.SyncManaPacket')
  VyxEchoPacketDist = Java.loadClass('net.neoforged.neoforge.network.PacketDistributor')
} catch (e) { vyxEchoErr('load_irons', e) }
try {
  VyxEchoThaumKnow = Java.loadClass('com.leclowndu93150.thaumaturge.api.capability.KnowledgeAccess')
  VyxEchoThaumKnowType = Java.loadClass('com.leclowndu93150.thaumaturge.api.capability.KnowledgeType')
  VyxEchoThaumCats = Java.loadClass('com.leclowndu93150.thaumaturge.api.research.TTResearchCategories')
} catch (e) { vyxEchoErr('load_thaum', e) }
try { VyxEchoTombstone = Java.loadClass('ovh.corail.tombstone.capability.TBPlayerCapabilityHandler') } catch (e) { vyxEchoErr('load_tombstone', e) }
try { VyxEchoIRelic = Java.loadClass('it.hurts.sskirillss.relics.api.relics.IRelicItem') } catch (e) { vyxEchoErr('load_relic', e) }
try {
  VyxEchoGemReg = Java.loadClass('dev.shadowsoffire.apotheosis.socket.gem.GemRegistry')
  VyxEchoGenCtx = Java.loadClass('dev.shadowsoffire.apotheosis.tiers.GenContext')
  VyxEchoPurity = Java.loadClass('dev.shadowsoffire.apotheosis.socket.gem.Purity')
} catch (e) { vyxEchoErr('load_gem', e) }
try { VyxEchoColonyMgr = Java.loadClass('com.minecolonies.api.colony.IColonyManager') } catch (e) { vyxEchoErr('load_colony_mgr', e) }
try { VyxEchoAccessories = Java.loadClass('io.wispforest.accessories.api.AccessoriesCapability') } catch (e) { vyxEchoErr('load_accessories', e) }

var VYX_ECHO_COOLDOWN_TICKS = 1200 // 60 s per boss type per player (stored as wall-clock ms so restarts keep it)
var VyxEchoGoetySouls = null
var VyxEchoGoetyTotem = null
var VyxEchoAirCap = null
var VyxEchoVampire = null
var VyxEchoDrinkCtx = null
var VyxEchoLogicalSide = null
var VyxEchoAstralMgr = null
var VyxEchoAstralHelper = null
var VyxEchoSkillsAPI = null
var VyxEchoWerewolf = null
var VyxEchoWerewolfForm = null
var VyxEchoBacktankUtil = null
var VyxEchoBacktankItem = null
var VyxEchoBacktankAirComp = null
var VyxEchoJavaInt = null
var VyxEchoSubDivingSuit = null
var VyxEchoArchFluidStack = null
var VyxEchoGearHelper = null
var VyxEchoGearData = null
var VyxEchoBroomBrush = null
var VyxEchoChalkItem = null
var VyxEchoMinerSpirit = null
try {
  VyxEchoGoetySouls = Java.loadClass('com.Polarice3.Goety.utils.SEHelper')
  VyxEchoGoetyTotem = Java.loadClass('com.Polarice3.Goety.utils.TotemFinder')
} catch (e) { vyxEchoErr('load_goety', e) }
try { VyxEchoAirCap = Java.loadClass('me.desht.pneumaticcraft.api.PNCCapabilities').AIR_HANDLER_ITEM } catch (e) { vyxEchoErr('load_air_cap', e) }
try {
  VyxEchoVampire = Java.loadClass('de.teamlapen.vampirism.entity.player.vampire.VampirePlayer')
  VyxEchoDrinkCtx = Java.loadClass('de.teamlapen.vampirism.entity.vampire.DrinkBloodContext')
} catch (e) { vyxEchoErr('load_vampire', e) }
try {
  VyxEchoLogicalSide = Java.loadClass('net.neoforged.fml.LogicalSide')
  VyxEchoAstralMgr = Java.loadClass('hellfirepvp.astralsorcery.common.research.ResearchManager')
  VyxEchoAstralHelper = Java.loadClass('hellfirepvp.astralsorcery.common.research.ResearchHelper')
} catch (e) { vyxEchoErr('load_astral', e) }
try { VyxEchoSkillsAPI = Java.loadClass('net.puffish.skillsmod.api.SkillsAPI') } catch (e) { vyxEchoErr('load_puffish', e) }
try {
  VyxEchoWerewolf = Java.loadClass('de.teamlapen.werewolves.entities.player.werewolf.WerewolfPlayer')
  VyxEchoWerewolfForm = Java.loadClass('de.teamlapen.werewolves.api.entities.werewolf.WerewolfForm')
} catch (e) { vyxEchoErr('load_werewolves', e) }
try {
  VyxEchoBacktankUtil = Java.loadClass('com.simibubi.create.content.equipment.armor.BacktankUtil')
  VyxEchoBacktankItem = Java.loadClass('com.simibubi.create.content.equipment.armor.BacktankItem')
  VyxEchoBacktankAirComp = Java.loadClass('com.simibubi.create.AllDataComponents').BACKTANK_AIR
  VyxEchoJavaInt = Java.loadClass('java.lang.Integer')
} catch (e) { vyxEchoErr('load_create_backtank', e) }
try { VyxEchoSubDivingSuit = Java.loadClass('com.maxenonyme.createsubmarine.submarine.item.DivingSuitItem') } catch (e) { vyxEchoErr('load_create_submarine', e) }
try { VyxEchoArchFluidStack = Java.loadClass('dev.architectury.fluid.FluidStack') } catch (e) { vyxEchoErr('load_arch_fluid', e) }
try {
  VyxEchoGearHelper = Java.loadClass('net.silentchaos512.gear.util.GearHelper')
  VyxEchoGearData = Java.loadClass('net.silentchaos512.gear.util.GearData')
} catch (e) { vyxEchoErr('load_silentgear', e) }
try { VyxEchoBroomBrush = Java.loadClass('net.joefoxe.hexerei.item.custom.BroomBrushItem') } catch (e) { vyxEchoErr('load_hexerei_brush', e) }
try {
  VyxEchoChalkItem = Java.loadClass('com.klikli_dev.occultism.common.item.tool.ChalkItem')
  VyxEchoMinerSpirit = Java.loadClass('com.klikli_dev.occultism.common.item.spirit.MinerSpiritItem')
} catch (e) { vyxEchoErr('load_occultism_tools', e) }

var VYX_ECHO_HEXEREI_BRUSH_IDS = {
  'hexerei:broom_brush': true,
  'hexerei:herb_enhanced_broom_brush': true,
  'hexerei:moon_dust_brush': true,
  'hexerei:broom_thruster_brush': true,
}

var vyxEchoBossDamagers = new Map() // bossUuid -> { tick, players: Set<playerUuid> }
var vyxEchoPaidBosses = new Map()   // bossUuid -> paidAtTick
var vyxEchoPlayerTypeCd = new Map() // playerUuid + '|' + bossKey -> readyAtEpochMs
var vyxEchoCdLoaded = false

function vyxEchoCdLoad(server) {
  if (vyxEchoCdLoaded || !server || !server.persistentData) return
  vyxEchoCdLoaded = true
  try {
    var pd = server.persistentData
    if (pd.contains('vyx_echo_cooldowns')) {
      var saved = JSON.parse(String(pd.getString('vyx_echo_cooldowns')))
      var nowMs = Date.now()
      Object.keys(saved).forEach(function (k) {
        if (Number(saved[k]) > nowMs) vyxEchoPlayerTypeCd.set(k, Number(saved[k]))
      })
    }
  } catch (e) {
    vyxEchoErr('cooldown_load', e)
  }
}

function vyxEchoCdSave(server) {
  if (!server || !server.persistentData) return
  try {
    var nowMs2 = Date.now()
    var out = {}
    vyxEchoPlayerTypeCd.forEach(function (readyAt, k) {
      if (readyAt > nowMs2) out[k] = readyAt
    })
    server.persistentData.putString('vyx_echo_cooldowns', JSON.stringify(out))
  } catch (e) {
    vyxEchoErr('cooldown_save', e)
  }
}

function vyxEchoGetBossMeta(entity) {
  if (!entity || !entity.isLiving()) return null
  if (entity.persistentData && entity.persistentData.getBoolean('vyx_ascendant')) {
    var ascId = String(entity.persistentData.getString('vyx_asc_id') || '')
    var asc = (global.VYX_ASCENDANTS || {})[ascId]
    var ascTier = asc ? Math.max(1, Math.min(5, Number(asc.tier || 3))) : 3
    var ascName = (asc && asc.name) ? String(asc.name) : String(entity.displayName.getString())
    return { key: 'asc:' + (ascId || String(entity.type)), name: ascName, tier: ascTier, mini: false, scale: 1.25 }
  }
  var typeId = String(entity.type)
  var boss = global.vyxGetBossDef(entity)
  if (!boss) return null
  var mini = !!boss.mini
  var name = String(entity.displayName.getString())
  return { key: typeId, name: name, tier: Math.max(1, Math.min(5, Number(boss.tier || 1))), mini: mini, scale: mini ? 0.5 : 1.0 }
}

// Creative and spectator players never earn echoes, whether they hit the boss, killed it, or just stood nearby. FakePlayers always count.
function vyxEchoEligible(pl) {
  if (!pl || pl.isSpectator()) return false
  if (pl.isCreative() && !(VyxEchoFakePlayer && pl instanceof VyxEchoFakePlayer)) return false
  return true
}

function vyxEchoIsExcluded(entity) {
  try {
    if (typeof entity.isTame === 'function' && entity.isTame()) return true
    if (typeof entity.getOwnerUUID === 'function' && entity.getOwnerUUID() != null) return true
    if (typeof entity.isModelDead === 'function' && entity.isModelDead()) return true
    if (typeof entity.getDeathStage === 'function' && Number(entity.getDeathStage()) > 0) return true
  } catch (e) { vyxEchoErr('excluded_check', e) }
  return false
}

// Collect all carried & worn ItemStacks for a player in one pass
function vyxEchoScanPlayerGear(player) {
  var gear = {
    allStacks: [],
    equippedStacks: [],
    mods: {},
    evilFluidStacks: [],
    feStacks: [],
    airStacks: [],
    backtankStacks: [],
    oxygenStacks: [],
    silentGearStacks: [],
    hexereiBrushStacks: [],
    occultRepairStacks: [],
    malumPouch: null,
    relicStacks: [],
    hasApothGear: false,
  }

  var inspect = function (stack, isEquipped, isHotbar) {
    if (!stack || stack.isEmpty()) return
    var id = String(stack.id)
    var colon = id.indexOf(':')
    var modId = colon > 0 ? id.substring(0, colon) : 'minecraft'
    gear.mods[modId] = true
    gear.allStacks.push(stack)
    if (isEquipped) gear.equippedStacks.push(stack)

    if (id === 'malum:soulwoven_pouch' && !gear.malumPouch) {
      gear.malumPouch = stack
    }
    if (modId === 'evilcraft' && VyxEchoFluidCap) {
      try {
        if (stack.getCapability(VyxEchoFluidCap)) gear.evilFluidStacks.push(stack)
      } catch (e) { vyxEchoErr('scan_evil_fluid_cap', e) }
    }
    if (VyxEchoEnergyCap) {
      try {
        var ecap = stack.getCapability(VyxEchoEnergyCap)
        if (ecap && ecap.canReceive()) gear.feStacks.push(stack)
      } catch (e) { vyxEchoErr('scan_fe_cap', e) }
    }
    if (modId === 'pneumaticcraft' && VyxEchoAirCap) {
      try {
        if (stack.getCapability(VyxEchoAirCap)) gear.airStacks.push(stack)
      } catch (e) { vyxEchoErr('scan_air_cap', e) }
    }
    if (VyxEchoBacktankAirComp && Number(stack.getCount()) === 1) {
      try {
        var isBt = (VyxEchoBacktankItem && stack.getItem() instanceof VyxEchoBacktankItem) ||
          id === 'create_submarine:diving_chestplate' ||
          Boolean(typeof stack.has === 'function' && stack.has(VyxEchoBacktankAirComp))
        if (isBt) gear.backtankStacks.push(stack)
      } catch (e) { vyxEchoErr('scan_backtank', e) }
    }
    if ((modId === 'ad_astra' || modId === 'stellaris') && Number(stack.getCount()) === 1) {
      try {
        var sItem = stack.getItem()
        var isO2 = id.indexOf('space_suit') >= 0 || id.indexOf('jet_suit') >= 0 || id.indexOf('oxygen_tank') >= 0 ||
          (sItem && typeof sItem.getFluidTank === 'function')
        if (isO2) gear.oxygenStacks.push(stack)
      } catch (e) { vyxEchoErr('scan_oxygen', e) }
    }
    if ((isEquipped || isHotbar) && VyxEchoGearHelper && gear.silentGearStacks.length < 12) {
      try {
        if (VyxEchoGearHelper.isGear(stack)) gear.silentGearStacks.push(stack)
      } catch (e) { vyxEchoErr('scan_silentgear', e) }
    }
    if (modId === 'hexerei' && Number(stack.getCount()) === 1) {
      try {
        if (VYX_ECHO_HEXEREI_BRUSH_IDS[id] || (VyxEchoBroomBrush && stack.getItem() instanceof VyxEchoBroomBrush)) {
          gear.hexereiBrushStacks.push(stack)
        }
      } catch (e) { vyxEchoErr('scan_hexerei_brush', e) }
    }
    if (modId === 'occultism' && Number(stack.getCount()) === 1) {
      try {
        var oItem = stack.getItem()
        if ((VyxEchoChalkItem && oItem instanceof VyxEchoChalkItem) || (VyxEchoMinerSpirit && oItem instanceof VyxEchoMinerSpirit)) {
          gear.occultRepairStacks.push(stack)
        }
      } catch (e) { vyxEchoErr('scan_occult_tools', e) }
    }
    if (isEquipped && VyxEchoIRelic && gear.relicStacks.length < 4) {
      try {
        if (stack.getItem() instanceof VyxEchoIRelic) gear.relicStacks.push(stack)
      } catch (e) { vyxEchoErr('scan_relic', e) }
    }
    if (!gear.hasApothGear) {
      if (modId === 'apotheosis') {
        gear.hasApothGear = true
      } else {
        try {
          var comps = stack.getComponents()
          if (comps) {
            var s = String(comps)
            if (s.indexOf('apotheosis:sockets') >= 0 || s.indexOf('apotheosis:rarity') >= 0) {
              gear.hasApothGear = true
            }
          }
        } catch (e) { vyxEchoErr('scan_apoth_components', e) }
      }
    }
  }

  // Main inventory (includes hotbar + main + armor + offhand via getContainerSize or separate)
  var inv = player.inventory
  if (inv) {
    for (var i = 0; i < 36; i++) {
      inspect(inv.getItem(i), i === inv.selected, i < 9)
    }
  }
  inspect(player.offHandItem, true, true)
  try {
    var armor = player.armorSlots
    if (armor) {
      var ait = armor.iterator()
      while (ait.hasNext()) inspect(ait.next(), true, false)
    }
  } catch (e) { vyxEchoErr('scan_armor', e) }

  if (VyxEchoAccessories) {
    try {
      var opt = VyxEchoAccessories.getOptionally(player)
      if (opt && opt.isPresent()) {
        var eq = opt.get().getAllEquipped()
        for (var j = 0; j < eq.size(); j++) {
          var ref = eq.get(j)
          if (ref) inspect(ref.stack(), true, false)
        }
      }
    } catch (e) { vyxEchoErr('scan_accessories', e) }
  }

  return gear
}

function vyxEchoPickMalumSpirits(bossKey, tier) {
  var k = bossKey.toLowerCase()
  if (k.indexOf('fire') >= 0 || k.indexOf('ignis') >= 0 || k.indexOf('lava') >= 0 || k.indexOf('cinder') >= 0 || k.indexOf('wildfire') >= 0 || k.indexOf('sun_spirit') >= 0) {
    return ['malum:infernal_spirit', 'malum:wicked_spirit']
  }
  if (k.indexOf('ice') >= 0 || k.indexOf('frost') >= 0 || k.indexOf('yeti') >= 0 || k.indexOf('snow') >= 0 || k.indexOf('kraken') >= 0 || k.indexOf('leviathan') >= 0 || k.indexOf('scylla') >= 0 || k.indexOf('drowned') >= 0 || k.indexOf('cornelia') >= 0) {
    return ['malum:aqueous_spirit', 'malum:arcane_spirit']
  }
  if (k.indexOf('ender') >= 0 || k.indexOf('void') >= 0 || k.indexOf('eldritch') >= 0 || k.indexOf('stalker') >= 0 || k.indexOf('warden') >= 0 || k.indexOf('draconic') >= 0) {
    return ['malum:eldritch_spirit', 'malum:arcane_spirit']
  }
  if (k.indexOf('lich') >= 0 || k.indexOf('wither') >= 0 || k.indexOf('dead_king') >= 0 || k.indexOf('skeleton') >= 0 || k.indexOf('maledictus') >= 0) {
    return ['malum:wicked_spirit', 'malum:eldritch_spirit']
  }
  if (k.indexOf('briar') >= 0 || k.indexOf('blossom') >= 0 || k.indexOf('overgrown') >= 0 || k.indexOf('naga') >= 0 || k.indexOf('hydra') >= 0) {
    return ['malum:earthen_spirit', 'malum:sacred_spirit']
  }
  if (k.indexOf('lightning') >= 0 || k.indexOf('tempest') >= 0 || k.indexOf('valkyrie') >= 0 || k.indexOf('cloud') >= 0) {
    return ['malum:aerial_spirit', 'malum:arcane_spirit']
  }
  return tier >= 4 ? ['malum:eldritch_spirit', 'malum:wicked_spirit'] : ['malum:arcane_spirit', 'malum:wicked_spirit']
}

function vyxEchoFormatCommas(n) {
  return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

function vyxEchoFormatNum(n) {
  if (n >= 1000000) return (n / 1000000).toFixed(1).replace(/\.0$/, '') + 'M'
  if (n >= 1000) return Math.round(n / 1000) + 'k'
  return String(Math.round(n))
}

function vyxEchoGrantToPlayer(player, meta) {
  var tier = meta.tier
  var scale = meta.scale
  var gear = vyxEchoScanPlayerGear(player)
  var parts = []
  var isFake = !!(VyxEchoFakePlayer && player instanceof VyxEchoFakePlayer)

  // Universal part: XP + brief Regeneration I so nobody gets zero
  var xp = Math.max(10, Math.round(tier * 35 * scale))
  player.giveExperiencePoints(xp)
  player.potionEffects.add('minecraft:regeneration', 100, 0, false, false)
  parts.push('+' + xp + ' XP')

  // 1. EvilCraft: fill carried blood containers
  if (gear.evilFluidStacks.length > 0 && VyxEchoFluidCap && VyxEchoFluidStack && VyxEchoFluidExec) {
    try {
      var bloodFluid = VyxEchoBuiltInReg.FLUID.get(VyxEchoRL.fromNamespaceAndPath('evilcraft', 'blood'))
      if (bloodFluid) {
        var bloodBudget = Math.max(250, Math.round(tier * 500 * scale))
        var bloodAdded = 0
        for (var bi = 0; bi < gear.evilFluidStacks.length && bloodBudget > 0; bi++) {
          try {
            var fcap = gear.evilFluidStacks[bi].getCapability(VyxEchoFluidCap)
            if (fcap) {
              var filled = Number(fcap.fill(new VyxEchoFluidStack(bloodFluid, bloodBudget), VyxEchoFluidExec))
              if (filled > 0) {
                bloodAdded += filled
                bloodBudget -= filled
              }
            }
          } catch (be) {
            vyxEchoErr('evilcraft_stack', be)
          }
        }
        if (bloodAdded > 0) parts.push('+' + bloodAdded + ' mB Blood')
      }
    } catch (e) {
      vyxEchoErr('evilcraft', e)
    }
  }

  // 2. Neo Vitae: add LP to owner's soul network (Anima)
  if (VyxEchoAnimaHelper && VyxEchoAnimaTicket) {
    try {
      var anima = VyxEchoAnimaHelper['getAnima(java.util.UUID)'](player.uuid)
      if (anima && (gear.mods['neovitae'] || Number(anima.getCurrentEV()) > 0)) {
        var lpAmt = Math.max(500, Math.round(tier * 1000 * scale))
        var lpAdded = Number(anima.add(VyxEchoAnimaTicket.create(lpAmt), 10000000))
        if (lpAdded > 0) parts.push('+' + vyxEchoFormatCommas(lpAdded) + ' LP')
      }
    } catch (e) {
      vyxEchoErr('neovitae', e)
    }
  }

  // 3. Malum: boss-appropriate spirits into spirit pouch or inventory
  if (gear.mods['malum']) {
    try {
      var spiritIds = vyxEchoPickMalumSpirits(meta.key, tier)
      var perType = Math.max(1, Math.round(tier * scale))
      var totalSpirits = 0
      for (var si = 0; si < spiritIds.length; si++) {
        var sStack = Item.of(spiritIds[si], perType)
        if (!sStack.isEmpty()) {
          totalSpirits += perType
          if (gear.malumPouch && VyxEchoMalumPouch) {
            try { VyxEchoMalumPouch.trySwallowItem(player, gear.malumPouch, sStack) } catch (pe) { vyxEchoErr('malum_pouch_swallow', pe) }
          }
          if (!sStack.isEmpty()) {
            player.give(sStack)
          }
        }
      }
      if (totalSpirits > 0) parts.push('Malum spirits x' + totalSpirits)
    } catch (e) {
      vyxEchoErr('malum', e)
    }
  }

  // 4. Ars Nouveau: refill mana + temporary Mana Regen effect
  if (gear.mods['ars_nouveau'] && VyxEchoArsCap) {
    try {
      var acap = VyxEchoArsCap.getMana(player)
      if (acap) {
        var amax = Number(acap.getMaxMana())
        var acur = Number(acap.getCurrentMana())
        var aAdd = Math.min(Math.max(0, amax - acur), Math.round(amax * (0.4 + 0.1 * tier) * scale))
        if (aAdd > 0) acap.addMana(aAdd)
        var rTicks = Math.round((200 + tier * 100) * scale)
        var rAmp = Math.min(2, Math.floor((tier - 1) / 2))
        player.potionEffects.add('ars_nouveau:mana_regen', rTicks, rAmp, false, false)
        parts.push('Ars Mana' + (aAdd > 0 ? ' +' + Math.round(aAdd) : ' Regen'))
      }
    } catch (e) {
      vyxEchoErr('ars_nouveau', e)
    }
  }

  // 5. Iron's Spellbooks: refill mana
  if (gear.mods['irons_spellbooks'] && VyxEchoIronsMagic) {
    try {
      var imd = VyxEchoIronsMagic.getPlayerMagicData(player)
      if (imd) {
        var imaxAttr = player.getAttribute('irons_spellbooks:max_mana')
        var imax = imaxAttr ? Number(imaxAttr.getValue()) : 100
        var icur = Number(imd.getMana())
        var iAdd = Math.min(Math.max(0, imax - icur), Math.round(imax * (0.4 + 0.1 * tier) * scale))
        if (iAdd > 0) {
          imd.setMana(icur + iAdd)
          if (!isFake && VyxEchoPacketDist && VyxEchoSyncMana) {
            try { VyxEchoPacketDist.sendToPlayer(player, new VyxEchoSyncMana(imd)) } catch (se) { vyxEchoErr('irons_sync_packet', se) }
          }
          parts.push('+' + Math.round(iAdd) + " Iron's Mana")
        }
      }
    } catch (e) {
      vyxEchoErr('irons_spellbooks', e)
    }
  }

  // 6. Thaumaturge: observation knowledge gain
  if (gear.mods['thaumaturge'] && VyxEchoThaumKnow && VyxEchoThaumKnowType && VyxEchoThaumCats) {
    try {
      var tk = VyxEchoThaumKnow.of(player)
      if (tk) {
        var tAmt = Math.max(4, Math.round(tier * 10 * scale))
        var tCat = (tier >= 4 || meta.key.indexOf('eldritch') >= 0) ? VyxEchoThaumCats.ELDRITCH : VyxEchoThaumCats.AUROMANCY
        if (tk.addKnowledge(VyxEchoThaumKnowType.OBSERVATION, tCat, tAmt)) {
          if (!isFake) {
            try { tk.sync(player) } catch (se) { vyxEchoErr('thaum_sync', se) }
          }
          parts.push('+' + tAmt + ' Thaumaturge Obs')
        }
      }
    } catch (e) {
      vyxEchoErr('thaumaturge', e)
    }
  }

  // 7. Corail Tombstone: Knowledge of Death points
  if (VyxEchoTombstone) {
    try {
      var curTk = Number(VyxEchoTombstone.getKnowledge(player))
      if (gear.mods['tombstone'] || curTk > 0) {
        var dkPts = Math.max(1, Math.round(tier * 2 * scale))
        if (isFake) {
          VyxEchoTombstone.setKnowledge(player, curTk + dkPts)
        } else {
          VyxEchoTombstone.rewardKnowledge(player, dkPts)
        }
        parts.push('+' + dkPts + ' Death Knowledge')
      }
    } catch (e) {
      vyxEchoErr('tombstone', e)
    }
  }

  // 8. Relics: XP on equipped relics
  if (gear.relicStacks.length > 0) {
    try {
      var rXp = Math.max(10, Math.round(tier * 25 * scale))
      var rCount = 0
      for (var ri = 0; ri < gear.relicStacks.length; ri++) {
        var rStack = gear.relicStacks[ri]
        var rItem = rStack.getItem()
        var rData = rItem.getRelicData(player, rStack)
        if (rData && rData.getLevelingData()) {
          if (rData.getLevelingData().addExperience(rXp)) rCount++
        }
      }
      if (rCount > 0) parts.push('+' + rXp + ' Relic XP (' + rCount + ')')
    } catch (e) {
      vyxEchoErr('relics', e)
    }
  }

  // 9. Apotheosis: gem of matching purity (tiers 4-5 non-mini only)
  if (tier >= 4 && !meta.mini && gear.hasApothGear && VyxEchoGemReg && VyxEchoGenCtx && VyxEchoPurity) {
    try {
      var ctx = VyxEchoGenCtx.forPlayer(player)
      var gem = VyxEchoGemReg.INSTANCE.getRandomItem(ctx)
      if (gem) {
        var purity = tier >= 5 ? VyxEchoPurity.PERFECT : VyxEchoPurity.FLAWLESS
        var gemStack = VyxEchoGemReg.createGemStack(gem, purity)
        if (gemStack && !gemStack.isEmpty()) {
          player.give(gemStack)
          parts.push((tier >= 5 ? 'Perfect' : 'Flawless') + ' Gem')
        }
      }
    } catch (e) {
      vyxEchoErr('apotheosis', e)
    }
  }

  // 10. FE Tech (Powah, Oritech, Mekanism, Draconic, Create Additions)
  if (gear.feStacks.length > 0 && VyxEchoEnergyCap) {
    try {
      var feBudget = Math.max(10000, Math.round(tier * 40000 * scale))
      var feAdded = 0
      for (var fi = 0; fi < gear.feStacks.length && feBudget > 0; fi++) {
        try {
          var ecap2 = gear.feStacks[fi].getCapability(VyxEchoEnergyCap)
          if (ecap2 && ecap2.canReceive()) {
            var got = Number(ecap2.receiveEnergy(feBudget, false))
            if (got > 0) {
              feAdded += got
              feBudget -= got
            }
          }
        } catch (fe2) {
          vyxEchoErr('fe_charge_stack', fe2)
        }
      }
      if (feAdded > 0) parts.push('+' + vyxEchoFormatNum(feAdded) + ' FE')
    } catch (e) {
      vyxEchoErr('fe_charge', e)
    }
  }

  // 11. Goety: soul energy for a carried soul totem or a bound Arca
  if (VyxEchoGoetySouls) {
    try {
      var totem = VyxEchoGoetyTotem.FindTotem(player)
      if (VyxEchoGoetySouls.getSEActive(player) || (totem && !totem.isEmpty())) {
        var souls = Math.max(25, Math.round(tier * 100 * scale))
        VyxEchoGoetySouls.increaseSouls(player, souls)
        parts.push('+' + souls + ' Soul Energy')
      }
    } catch (e) {
      vyxEchoErr('goety', e)
    }
  }

  // 12. PneumaticCraft: compressed air for carried tools, canisters and armor
  if (gear.airStacks.length > 0) {
    try {
      var airTotal = 0
      for (var ai = 0; ai < gear.airStacks.length; ai++) {
        try {
          if (Number(gear.airStacks[ai].getCount()) > 1) continue
          var air = gear.airStacks[ai].getCapability(VyxEchoAirCap)
          if (!air) continue
          var airRoom = Math.floor((Number(air.maxPressure()) - Number(air.getPressure())) * Number(air.getVolume()))
          var airAdd = Math.min(airRoom, Math.round(tier * 5000 * scale))
          if (airAdd > 0) {
            air.addAir(airAdd)
            airTotal += airAdd
          }
        } catch (ae) {
          vyxEchoErr('pneumatic_stack', ae)
        }
      }
      if (airTotal > 0) parts.push('+' + vyxEchoFormatNum(airTotal) + ' mL Air')
    } catch (e) {
      vyxEchoErr('pneumaticcraft', e)
    }
  }

  // 13. Vampirism: the kill feeds vampires
  if (VyxEchoVampire && !isFake) {
    try {
      var vamp = VyxEchoVampire.get(player)
      if (vamp && Number(vamp.getLevel()) > 0) {
        vamp.drinkBlood(Math.max(2, Math.round(tier * 3 * scale)), 1.0, false, VyxEchoDrinkCtx.none())
        parts.push('Blood thirst sated')
      }
    } catch (e) {
      vyxEchoErr('vampirism', e)
    }
  }

  // 14. MineColonies: invigorate citizens of the player's colony
  if (VyxEchoColonyMgr) {
    try {
      var mgr = VyxEchoColonyMgr.getInstance()
      if (mgr) {
        var cols = mgr.getAllColonies()
        var pUuid = player.uuid
        var pDimStr = String(player.level.dimension)
        var citCount = 0
        for (var ci = 0; ci < cols.size(); ci++) {
          var col = cols.get(ci)
          if (!col) continue
          var perms = col.getPermissions()
          var owns = perms && perms.getOwner() && perms.getOwner().equals(pUuid)
          var colDim = col.getDimension()
          var sameDim = !!(colDim && String(colDim.location()) === pDimStr)
          if (owns || (sameDim && perms && perms.isColonyMember(player))) {
            var cits = col.getCitizenManager().getCitizens()
            for (var k = 0; k < cits.size(); k++) {
              var cit = cits.get(k)
              if (cit) {
                cit.setSaturation(20.0)
                citCount++
              }
            }
          }
        }
        if (citCount > 0) parts.push('Colony invigorated (' + citCount + ')')
      }
    } catch (e) {
      // MineColonies permission check or empty colony list: non-fatal
      vyxEchoErr('minecolonies', e)
    }
  }

  // 15. Astral Sorcery: Perk XP for attuned players, or Stardust for pre-attunement stargazers
  if (!isFake && VyxEchoAstralMgr && VyxEchoAstralHelper && VyxEchoLogicalSide) {
    try {
      var aProg = VyxEchoAstralMgr.getProgress(player, VyxEchoLogicalSide.SERVER)
      if (aProg && aProg.isValid()) {
        if (aProg.isAttuned()) {
          var perkXp = Math.max(25, Math.round(tier * 75 * scale))
          if (VyxEchoAstralHelper.addPerkExp(player, perkXp)) {
            parts.push('+' + perkXp + ' Astral Perk XP')
          }
        } else if (gear.mods['astralsorcery']) {
          var dustCnt = Math.max(1, Math.round(tier * 0.5 * scale))
          var dustStack = Item.of('astralsorcery:stardust', dustCnt)
          if (!dustStack.isEmpty()) {
            player.give(dustStack)
            parts.push('Stardust x' + dustCnt)
          }
        }
      }
    } catch (e) {
      vyxEchoErr('astralsorcery', e)
    }
  }

  // 16. Pufferfish's Skills: Path Mastery XP via VYX_SKILLS_HOOKS (with direct SkillsAPI fallback)
  if (!isFake) {
    try {
      var skillHookAmt = Math.max(15, Math.round(tier * 45 * scale))
      var skillGranted = 0
      if (global.VYX_SKILLS_HOOKS && typeof global.VYX_SKILLS_HOOKS.grant === 'function') {
        skillGranted = Number(global.VYX_SKILLS_HOOKS.grant(player, 'warrior', skillHookAmt, 'boss_echo') || 0)
      } else if (typeof global.vyxGrantSkillXp === 'function') {
        skillGranted = Number(global.vyxGrantSkillXp(player, 'warrior', skillHookAmt, 'boss_echo') || 0)
      }
      if (skillGranted > 0) {
        parts.push('+' + skillGranted + ' Path Skill XP')
      } else if (VyxEchoSkillsAPI) {
        var catList = VyxEchoSkillsAPI.streamUnlockedCategories(player).toList()
        var expCats = []
        for (var sc = 0; sc < catList.size(); sc++) {
          var catObj = catList.get(sc)
          if (!catObj) continue
          var expOpt = catObj.getExperience()
          if (expOpt && expOpt.isPresent()) expCats.push(expOpt.get())
        }
        if (expCats.length > 0) {
          var totalSkillXp = Math.max(15, Math.round(tier * 30 * scale))
          var perCatXp = Math.max(5, Math.floor(totalSkillXp / expCats.length))
          var awardedTotal = 0
          for (var ec = 0; ec < expCats.length; ec++) {
            expCats[ec].addTotal(player, perCatXp)
            awardedTotal += perCatXp
          }
          if (awardedTotal > 0) parts.push('+' + awardedTotal + ' Skill XP')
        }
      }
    } catch (e) {
      vyxEchoErr('puffish_skills', e)
    }
  }

  // 17. Werewolves: pack progress, carnivore sustenance & shifted fury
  if (!isFake && VyxEchoWerewolf) {
    try {
      var ww = VyxEchoWerewolf.get(player)
      if (ww && Number(ww.getLevel()) > 0) {
        var wwNotes = []
        var lh = ww.getLevelHandler()
        if (lh && Number(ww.getLevel()) < Number(ww.getMaxLevel()) && Number(lh.getNeededProgress()) > 0) {
          var wwPts = Math.max(1, Math.round(tier * scale))
          lh.increaseProgress(wwPts)
          ww.syncLevelHandler()
          wwNotes.push('+' + wwPts + ' Pack Progress')
        }
        player.getFoodData().eat(Math.min(10, Math.round(tier * 2 * scale)), 0.8)
        if (VyxEchoWerewolfForm && ww.getForm() != VyxEchoWerewolfForm.NONE) {
          player.potionEffects.add('minecraft:strength', 100 + tier * 40, 0, false, false)
          wwNotes.push('Feral Fury')
        }
        parts.push(wwNotes.length > 0 ? ('Werewolf: ' + wwNotes.join(', ')) : 'Werewolf sated')
      }
    } catch (e) {
      vyxEchoErr('werewolves', e)
    }
  }

  // 18. Create Backtanks & Diving Suits: direct BACKTANK_AIR component top-off
  if (VyxEchoBacktankUtil && VyxEchoBacktankAirComp && VyxEchoJavaInt) {
    try {
      var btStacks = []
      var addUniqueBt = function (st) {
        if (!st || st.isEmpty()) return
        for (var u = 0; u < btStacks.length; u++) {
          if (btStacks[u] === st) return
        }
        btStacks.push(st)
      }
      try {
        var wornBt = VyxEchoBacktankUtil.getAllWithAir(player)
        if (wornBt) {
          for (var wb = 0; wb < wornBt.size(); wb++) addUniqueBt(wornBt.get(wb))
        }
      } catch (wbe) { vyxEchoErr('backtank_worn', wbe) }
      if (VyxEchoSubDivingSuit) {
        try {
          var subBt = VyxEchoSubDivingSuit.carriedBacktanks(player)
          if (subBt) {
            for (var sb = 0; sb < subBt.size(); sb++) addUniqueBt(subBt.get(sb))
          }
        } catch (sbe) { vyxEchoErr('backtank_submarine', sbe) }
      }
      for (var gb = 0; gb < gear.backtankStacks.length; gb++) addUniqueBt(gear.backtankStacks[gb])

      if (btStacks.length > 0) {
        var btBudget = Math.max(90, Math.round(tier * 180 * scale))
        var btAdded = 0
        for (var bti = 0; bti < btStacks.length && btBudget > 0; bti++) {
          var btStack = btStacks[bti]
          var maxAir = Number(VyxEchoBacktankUtil.maxAir(btStack))
          var curAir = Number(VyxEchoBacktankUtil.getAir(btStack))
          if (maxAir > curAir) {
            var addAir = Math.min(maxAir - curAir, btBudget)
            if (addAir > 0) {
              btStack.set(VyxEchoBacktankAirComp, VyxEchoJavaInt.valueOf(curAir + addAir))
              btAdded += addAir
              btBudget -= addAir
            }
          }
        }
        if (btAdded > 0) parts.push('+' + btAdded + 's Backtank Air')
      }
    } catch (e) {
      vyxEchoErr('create_backtank', e)
    }
  }

  // 19. Ad Astra & Stellaris Spacesuits / Oxygen Tanks
  if (gear.oxygenStacks.length > 0) {
    try {
      var o2Budget = Math.max(250, Math.round(tier * 500 * scale))
      var o2Added = 0
      var aaO2Fluid = VyxEchoBuiltInReg.FLUID.get(VyxEchoRL.fromNamespaceAndPath('ad_astra', 'oxygen'))
      var stO2Fluid = VyxEchoBuiltInReg.FLUID.get(VyxEchoRL.fromNamespaceAndPath('stellaris', 'oxygen'))
      for (var oi = 0; oi < gear.oxygenStacks.length && o2Budget > 0; oi++) {
        var oStack = gear.oxygenStacks[oi]
        if (!oStack || oStack.isEmpty() || Number(oStack.getCount()) !== 1) continue
        var oId = String(oStack.id)
        var isStellaris = oId.indexOf('stellaris:') === 0
        var targetFluid = isStellaris ? stO2Fluid : aaO2Fluid
        if (!targetFluid) continue
        var filledO2 = 0
        if (VyxEchoFluidCap && VyxEchoFluidStack && VyxEchoFluidExec) {
          try {
            var oCap = oStack.getCapability(VyxEchoFluidCap)
            if (oCap) {
              filledO2 = Number(oCap.fill(new VyxEchoFluidStack(targetFluid, o2Budget), VyxEchoFluidExec))
            }
          } catch (oce) { vyxEchoErr('oxygen_cap', oce) }
        }
        if (filledO2 <= 0 && isStellaris && VyxEchoArchFluidStack) {
          try {
            var oItem = oStack.getItem()
            if (oItem && typeof oItem.getFluidTank === 'function') {
              var sTank = oItem.getFluidTank(oStack)
              if (sTank) {
                filledO2 = Number(sTank.fill(VyxEchoArchFluidStack.create(targetFluid, o2Budget), false))
              }
            }
          } catch (ste) { vyxEchoErr('oxygen_stellaris_tank', ste) }
        }
        if (filledO2 > 0) {
          o2Added += filledO2
          o2Budget -= filledO2
        }
      }
      if (o2Added > 0) parts.push('+' + o2Added + ' mB Oxygen')
    } catch (e) {
      vyxEchoErr('oxygen_refill', e)
    }
  }

  // 20. Silent Gear: repair pulse on equipped/hotbar gear + tier-matched Starlight Charger catalyst dust
  if (gear.silentGearStacks.length > 0 && VyxEchoGearHelper) {
    try {
      var sgRepaired = 0
      var sgTotalDur = 0
      for (var sgi = 0; sgi < gear.silentGearStacks.length && sgRepaired < 4; sgi++) {
        var sgStack = gear.silentGearStacks[sgi]
        if (!sgStack || sgStack.isEmpty() || !sgStack.isDamageableItem() || !sgStack.isDamaged()) continue
        var maxD = Number(sgStack.getMaxDamage())
        var curD = Number(sgStack.getDamageValue())
        if (maxD <= 1 || curD <= 0) continue
        var wasBroken = Boolean(VyxEchoGearHelper.isBroken(sgStack))
        var rep = Math.min(curD, Math.max(15, Math.round(maxD * (0.08 + 0.04 * tier) * scale)))
        if (rep > 0) {
          sgStack.setDamageValue(curD - rep)
          if (wasBroken && VyxEchoGearData) {
            try { VyxEchoGearData.recalculateGearData(sgStack, player) } catch (rce) { vyxEchoErr('sg_recalc', rce) }
          }
          sgRepaired++
          sgTotalDur += rep
        }
      }
      var sgDustId = tier >= 4 ? 'silentgear:starmetal_dust' : (tier === 3 ? 'silentgear:azure_silver_dust' : 'silentgear:blaze_gold_dust')
      var sgDustCnt = Math.max(1, Math.round(tier * 0.5 * scale))
      var sgDust = Item.of(sgDustId, sgDustCnt)
      if (!sgDust.isEmpty()) player.give(sgDust)
      if (sgRepaired > 0) {
        parts.push('Silent Gear repaired (' + sgRepaired + ', +' + sgTotalDur + ' dur) + Catalyst x' + sgDustCnt)
      } else if (!sgDust.isEmpty()) {
        parts.push('Silent Gear Catalyst x' + sgDustCnt)
      }
    } catch (e) {
      vyxEchoErr('silentgear', e)
    }
  }

  // 21. Hexerei & Hexalia: broom brush repair + thematic botanical reagents
  if (gear.mods['hexerei'] || gear.mods['hexalia']) {
    try {
      var hxNotes = []
      var brushRep = 0
      for (var hbi = 0; hbi < gear.hexereiBrushStacks.length; hbi++) {
        var bStack = gear.hexereiBrushStacks[hbi]
        if (!bStack || bStack.isEmpty() || !bStack.isDamageableItem() || !bStack.isDamaged()) continue
        var bMax = Number(bStack.getMaxDamage())
        var bCur = Number(bStack.getDamageValue())
        var bAdd = Math.min(bCur, Math.max(10, Math.round(bMax * (0.15 + 0.05 * tier) * scale)))
        if (bAdd > 0) {
          bStack.setDamageValue(bCur - bAdd)
          brushRep++
        }
      }
      if (brushRep > 0) hxNotes.push('Brush repaired')

      var herbCnt = Math.max(1, Math.round(tier * 0.6 * scale))
      if (gear.mods['hexerei']) {
        var hxPool = tier >= 3
          ? ['hexerei:moon_dust', 'hexerei:moon_dust', 'hexerei:dried_sage', 'hexerei:dried_belladonna_flowers', 'hexerei:dried_mugwort_leaves']
          : ['hexerei:dried_sage', 'hexerei:dried_belladonna_flowers', 'hexerei:dried_mugwort_leaves', 'hexerei:moon_dust']
        var hxPick = hxPool[Math.floor(Math.random() * hxPool.length)]
        var hxStack = Item.of(hxPick, herbCnt)
        if (!hxStack.isEmpty()) {
          player.give(hxStack)
          hxNotes.push('Hexerei herbs x' + herbCnt)
        }
      }
      if (gear.mods['hexalia']) {
        var hlPool = tier >= 3
          ? ['hexalia:spirit_powder', 'hexalia:mutavis', 'hexalia:dream_paste']
          : ['hexalia:salt', 'hexalia:spirit_powder', 'hexalia:dream_paste']
        var hlPick = hlPool[Math.floor(Math.random() * hlPool.length)]
        var hlStack = Item.of(hlPick, herbCnt)
        if (!hlStack.isEmpty()) {
          player.give(hlStack)
          hxNotes.push('Hexalia reagents x' + herbCnt)
        }
      }
      if (hxNotes.length > 0) parts.push(hxNotes.join(', '))
    } catch (e) {
      vyxEchoErr('hexerei_hexalia', e)
    }
  }

  // 22. Occultism: repair carried Chalks & Miner Spirits (or grant spirit gem / Afrit essence fallback)
  if (gear.mods['occultism']) {
    try {
      var occRepaired = 0
      for (var oci = 0; oci < gear.occultRepairStacks.length && occRepaired < 4; oci++) {
        var ocStack = gear.occultRepairStacks[oci]
        if (!ocStack || ocStack.isEmpty() || !ocStack.isDamageableItem() || !ocStack.isDamaged()) continue
        var ocMax = Number(ocStack.getMaxDamage())
        var ocCur = Number(ocStack.getDamageValue())
        var ocAdd = Math.min(ocCur, Math.max(8, Math.round(ocMax * (0.12 + 0.05 * tier) * scale)))
        if (ocAdd > 0) {
          ocStack.setDamageValue(ocCur - ocAdd)
          occRepaired++
        }
      }
      if (occRepaired > 0) {
        parts.push('Occult tools mended (' + occRepaired + ')')
      } else if (tier >= 4 && !meta.mini) {
        var afritStack = Item.of('occultism:afrit_essence', 1)
        if (!afritStack.isEmpty()) {
          player.give(afritStack)
          parts.push('Afrit Essence x1')
        }
      } else {
        var gemCnt = Math.max(1, Math.min(2, Math.round(tier * 0.6 * scale)))
        var occGem = Item.of('occultism:spirit_attuned_gem', gemCnt)
        if (!occGem.isEmpty()) {
          player.give(occGem)
          parts.push('Spirit Gem x' + gemCnt)
        }
      }
    } catch (e) {
      vyxEchoErr('occultism', e)
    }
  }

  // One compact chat line per player
  try {
    var msg = Component.literal('Echo of ' + meta.name + ': ').color(0xFFD166)
      .append(Component.literal(parts.join(', ')).color(0xE0E1DD))
    player.tell(msg)
  } catch (e) { vyxEchoErr('echo_message', e) }

  return parts
}

// Track players who damaged a boss
EntityEvents.afterHurt(function (event) {
  try {
    var target = event.entity
    if (!target || !target.isLiving() || target.isPlayer()) return
    var source = event.source
    if (!source || !source.player) return
    if (!vyxEchoGetBossMeta(target)) return

    var bUuid = String(target.uuid)
    var set = vyxEchoBossDamagers.get(bUuid)
    var hitTick = Number(target.level.server.tickCount)
    if (!set) {
      set = { tick: hitTick, players: new Set() }
      vyxEchoBossDamagers.set(bUuid, set)
      // Bosses that leave without dying never clear their entry: drop old ones.
      if (vyxEchoBossDamagers.size > 256) {
        vyxEchoBossDamagers.forEach(function (rec, id) {
          if (hitTick - rec.tick > 12000) vyxEchoBossDamagers.delete(id)
        })
      }
    }
    set.tick = hitTick
    var hitterId = String(source.player.uuid)
    if (set.players.has(hitterId) || !vyxEchoEligible(source.player)) return
    set.players.add(hitterId)
    // Also on the boss itself, so a restart or a chunk unload in the middle of the fight forgets nobody.
    var hitterNbt = target.persistentData
    var hitterList = String(hitterNbt.getString('vyx_echo_hitters') || '')
    if (hitterList.indexOf(hitterId) < 0) hitterNbt.putString('vyx_echo_hitters', hitterList ? hitterList + ',' + hitterId : hitterId)
  } catch (e) {
    vyxEchoErr('trackDamager', e)
  }
})

// Echoes earned while on the death screen, paid on respawn (items and charge given to a dead player are lost).
// Kept in the save, so logging out or a restart never loses them.
function vyxEchoAddPending(server, pId, meta) {
  var key = 'vyx_echo_pending_' + pId
  var pd = server.persistentData
  var list = pd.contains(key) ? JSON.parse(String(pd.getString(key))) : []
  list.push({ key: String(meta.key), name: String(meta.name), tier: Number(meta.tier), mini: !!meta.mini, scale: Number(meta.scale) })
  pd.putString(key, JSON.stringify(list))
}

function vyxEchoPayPending(player) {
  try {
    if (!player.isAlive()) return
    var key = 'vyx_echo_pending_' + String(player.uuid)
    var pd = player.server.persistentData
    if (!pd.contains(key)) return
    var metas = JSON.parse(String(pd.getString(key)))
    pd.remove(key)
    for (var i = 0; i < metas.length; i++) vyxEchoGrantToPlayer(player, metas[i])
  } catch (e) {
    vyxEchoErr('payPending', e)
  }
}

PlayerEvents.respawned(function (event) { vyxEchoPayPending(event.player) })
PlayerEvents.loggedIn(function (event) { vyxEchoPayPending(event.player) })

EntityEvents.death(function (event) {
  try {
    var entity = event.entity
    var meta = vyxEchoGetBossMeta(entity)
    if (!meta) return
    if (vyxEchoIsExcluded(entity)) return

    var level = entity.level
    var server = level.server
    if (!server) return
    var nowTick = Number(server.tickCount)
    var bUuid = String(entity.uuid)

    // Exactly once per boss entity UUID
    if (vyxEchoPaidBosses.has(bUuid)) return
    vyxEchoPaidBosses.set(bUuid, nowTick)

    // Lazy prune old entries
    if (vyxEchoPaidBosses.size > 256) {
      vyxEchoPaidBosses.forEach(function (t, id) {
        if (nowTick - t > 12000) vyxEchoPaidBosses.delete(id)
      })
    }

    var damagerRec = vyxEchoBossDamagers.get(bUuid)
    var damagers = damagerRec ? damagerRec.players : new Set()
    vyxEchoBossDamagers.delete(bUuid)
    String(entity.persistentData.getString('vyx_echo_hitters') || '').split(',').forEach(function (savedId) {
      if (savedId) damagers.add(savedId)
    })

    // Collect participants: survival/adventure players within 64 blocks, or anyone online who damaged it.
    var participants = new Map()
    var onlineIds = new Set()
    var players = server.players
    for (var i = 0; i < players.size(); i++) {
      var p = players.get(i)
      if (!vyxEchoEligible(p)) continue
      var pId = String(p.uuid)
      onlineIds.add(pId)
      var inRange = String(p.level.dimension) === String(level.dimension) && p.distanceToSqr(entity) <= 4096
      var didHit = damagers.has(pId)
      if (inRange || didHit) {
        participants.set(pId, p)
      }
    }

    // Also include killer if it's a player (e.g. FakePlayer in tests not in level.players)
    if (event.source && event.source.player) {
      var kp = event.source.player
      if (vyxEchoEligible(kp)) {
        participants.set(String(kp.uuid), kp)
      }
    }

    vyxEchoCdLoad(server)
    var nowMs = Date.now()
    // Fought it, then lost the connection before the kill: the echo waits for the next login.
    damagers.forEach(function (offId) {
      if (!onlineIds.has(offId) && !participants.has(offId)) participants.set(offId, null)
    })
    participants.forEach(function (player, pId) {
      var cdKey = pId + '|' + meta.key
      var readyAt = vyxEchoPlayerTypeCd.get(cdKey) || 0
      if (nowMs < readyAt) return
      vyxEchoPlayerTypeCd.set(cdKey, nowMs + VYX_ECHO_COOLDOWN_TICKS * 50)
      vyxEchoCdSave(server)
      if (player && player.isAlive()) {
        vyxEchoGrantToPlayer(player, meta)
      } else {
        vyxEchoAddPending(server, pId, meta)
      }
    })
  } catch (e) {
    vyxEchoErr('death', e)
  }
})

// Test hooks on the startup-created hooks object (fields shared with vyx_surges.js).
if (global.VYX_SURGE_HOOKS) {
  global.VYX_SURGE_HOOKS.echoGrantToPlayer = vyxEchoGrantToPlayer
  global.VYX_SURGE_HOOKS.echoGetBossMeta = vyxEchoGetBossMeta
  global.VYX_SURGE_HOOKS.echoCooldownReadyAt = function (server, playerUuid, bossKey) {
    vyxEchoCdLoad(server)
    return vyxEchoPlayerTypeCd.get(String(playerUuid) + '|' + String(bossKey)) || 0
  }
}
