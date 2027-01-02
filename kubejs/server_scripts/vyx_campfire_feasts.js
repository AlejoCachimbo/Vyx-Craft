// Vyx-Craft Campfire Feasts v2 (NeoForge 1.21.1 · KubeJS 7)
// Right-click (main hand, not sneaking) any lit campfire, modded stove, Hexalia rustic oven,
// or Vampirism fireplace with a cooked meal (#vyx:feast_meals) to host a 30-second Campfire Feast.
// Nearby players who sneak within 10 blocks join once for a 10-minute Raid Meal + Domain Flavor buff.

var VyxFeastRL = Java.loadClass('net.minecraft.resources.ResourceLocation')
var VyxFeastAttrMod = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier')
var VyxFeastAttrOp = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier$Operation')
var VyxFeastSoundSource = Java.loadClass('net.minecraft.sounds.SoundSource')
var VyxFeastBuiltInReg = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')

var VyxFeastFakePlayer = null
var VyxFeastVampire = null
var VyxFeastDrinkCtx = null
var VyxFeastWerewolf = null
var VyxFeastArsCap = null
var VyxFeastIronsMagic = null
var VyxFeastSyncMana = null
var VyxFeastPacketDist = null
var VyxFeastGoetySouls = null
var VyxFeastGoetyTotem = null

try { VyxFeastFakePlayer = Java.loadClass('net.neoforged.neoforge.common.util.FakePlayer') } catch (e) { console.error('[Vyx CampfireFeasts] FakePlayer unavailable: ' + e) }
try {
  VyxFeastVampire = Java.loadClass('de.teamlapen.vampirism.entity.player.vampire.VampirePlayer')
  VyxFeastDrinkCtx = Java.loadClass('de.teamlapen.vampirism.entity.vampire.DrinkBloodContext')
} catch (e) { /* optional */ }
try { VyxFeastWerewolf = Java.loadClass('de.teamlapen.werewolves.entities.player.werewolf.WerewolfPlayer') } catch (e) { /* optional */ }
try { VyxFeastArsCap = Java.loadClass('com.hollingsworth.arsnouveau.setup.registry.CapabilityRegistry') } catch (e) { /* optional */ }
try {
  VyxFeastIronsMagic = Java.loadClass('io.redspace.ironsspellbooks.api.magic.MagicData')
  VyxFeastSyncMana = Java.loadClass('io.redspace.ironsspellbooks.network.SyncManaPacket')
  VyxFeastPacketDist = Java.loadClass('net.neoforged.neoforge.network.PacketDistributor')
} catch (e) { /* optional */ }
try {
  VyxFeastGoetySouls = Java.loadClass('com.Polarice3.Goety.utils.SEHelper')
  VyxFeastGoetyTotem = Java.loadClass('com.Polarice3.Goety.utils.TotemFinder')
} catch (e) { /* optional */ }

var VYX_FEAST_MOD_ID = VyxFeastRL.fromNamespaceAndPath('vyx', 'raid_feast')
var VYX_FEAST_TAG_RL = VyxFeastRL.parse('vyx:feast_meals')
var VYX_FEAST_MEAL_TAG_RL = VyxFeastRL.parse('farmersdelight:meals')
var VYX_FEAST_ARS_MAGIC_TAG_RL = VyxFeastRL.parse('ars_nouveau:magic_food')
var VYX_FEAST_VAMP_FOOD_TAG_RL = VyxFeastRL.parse('vampiresdelight:vampire_food')
var VYX_FEAST_HUNTER_FOOD_TAG_RL = VyxFeastRL.parse('vampiresdelight:hunter_food')

var VYX_FEAST_WINDOW_TICKS = 600        // 30 seconds to join
var VYX_FEAST_DURATION_TICKS = 12000    // 10 minutes Raid Meal max health
var VYX_FEAST_EFFECT_TICKS = 3600       // 3 minutes Haste I / Speed I / Absorption I
var VYX_FEAST_COOLDOWN_TICKS = 18000    // 15 minutes per-player cooldown
var VYX_FEAST_JOIN_RADIUS_SQ = 100.0    // 10 blocks squared
var VYX_FEAST_ANNOUNCE_RADIUS_SQ = 576.0 // 24 blocks squared
var VYX_FEAST_MAX_SESSIONS = 32
var VYX_FEAST_MAX_PENDING_UPGRADES = 128

var VYX_FEAST_PD_EXP = 'vyx_feast_exp'
var VYX_FEAST_PD_HP = 'vyx_feast_hp'
var VYX_FEAST_PD_CD = 'vyx_feast_cd'
var VYX_FEAST_SP_PENDING = 'vyx_feast_pending_upgrades'

// 'lit' requires blockstate lit=true; 'always' works unconditionally unless lit=false.
var VYX_FEAST_BLOCKS = {
  'minecraft:campfire': 'lit',
  'minecraft:soul_campfire': 'lit',
  'farmersdelight:stove': 'lit',
  'twilightdelight:maze_stove': 'lit',
  'aethersdelight:holystone_stove': 'lit',
  'vampiresdelight:dark_stone_stove': 'lit',
  'goetydelight:shade_stove': 'lit',
  'goetydelight:night_stove': 'lit',
  'eternal_starlight_delight:starlight_stove': 'lit',
  'hexalia:rustic_oven': 'always',
  'vampirism:fire_place': 'always',
}

// Fallback meal list matching data/farmersdelight/tags/item/meals.json (used only if tag lookup is unavailable).
var VYX_FEAST_FALLBACK_MEALS = {
  'minecraft:mushroom_stew': true,
  'minecraft:beetroot_soup': true,
  'minecraft:rabbit_stew': true,
  'farmersdelight:mixed_salad': true,
  'farmersdelight:cooked_rice': true,
  'farmersdelight:bone_broth': true,
  'farmersdelight:beef_stew': true,
  'farmersdelight:vegetable_soup': true,
  'farmersdelight:fish_stew': true,
  'farmersdelight:chicken_soup': true,
  'farmersdelight:fried_rice': true,
  'farmersdelight:pumpkin_soup': true,
  'farmersdelight:baked_cod_stew': true,
  'farmersdelight:noodle_soup': true,
  'farmersdelight:onion_soup': true,
  'farmersdelight:bacon_and_eggs': true,
  'farmersdelight:ratatouille': true,
  'farmersdelight:steak_and_potatoes': true,
  'farmersdelight:pasta_with_meatballs': true,
  'farmersdelight:pasta_with_mutton_chop': true,
  'farmersdelight:mushroom_rice': true,
  'farmersdelight:roasted_mutton_chops': true,
  'farmersdelight:vegetable_noodles': true,
  'farmersdelight:squid_ink_pasta': true,
  'farmersdelight:grilled_salmon': true,
  'farmersdelight:roast_chicken': true,
  'farmersdelight:stuffed_pumpkin': true,
  'farmersdelight:honey_glazed_ham': true,
  'farmersdelight:shepherds_pie': true,
  'farmersdelight:gleaming_salad': true,
  'vampiresdelight:orchid_cream_soup': true,
  'vampiresdelight:black_mushroom_soup': true,
  'vampiresdelight:garlic_soup': true,
  'vampiresdelight:borscht': true,
  'vampiresdelight:orchid_curry': true,
  'vampiresdelight:black_mushroom_noodles': true,
  'eternal_starlight_delight:aurora_deer_dice_steak_pasta': true,
  'eternal_starlight_delight:starmina_noodle_soup': true,
  'eternal_starlight_delight:aurora_deer_steak_special_lunch': true,
  'eternal_starlight_delight:starlit_salad': true,
  'eternal_starlight_delight:nocturnal_millet_rice': true,
  'eternal_starlight_delight:starlight_soup': true,
  'eternal_starlight_delight:sacred_starlight_soup': true,
  'eternal_starlight_delight:marimold_stew': true,
}

// Inline fallback for cooked Hybrid Aquatic seafood (synced with global.VYX_FEAST_EXTRA_MEALS if provided).
var VYX_FEAST_EXTRA_MEALS = {
  'hybrid_aquatic:cooked_clam': true,
  'hybrid_aquatic:cooked_crab': true,
  'hybrid_aquatic:cooked_crayfish': true,
  'hybrid_aquatic:cooked_fish_meat': true,
  'hybrid_aquatic:cooked_fish_steak': true,
  'hybrid_aquatic:cooked_lobster': true,
  'hybrid_aquatic:cooked_lobster_tail': true,
  'hybrid_aquatic:cooked_mussel': true,
  'hybrid_aquatic:cooked_shrimp': true,
  'hybrid_aquatic:cooked_tentacle': true,
}

var VYX_FEAST_HUNTER_ITEMS = {
  'vampiresdelight:garlic_soup': true,
  'vampiresdelight:borscht': true,
  'vampiresdelight:fish_burger': true,
  'vampiresdelight:hardtack': true,
  'vampiresdelight:roasted_garlic': true,
  'vampirism:garlic_bread': true,
}

// 10 Domain Courses (with vampiresdelight split cleanly into Sanguine Table vs Hunter Table).
// Strictly utility & recovery buffs — zero Strength, Attack Damage, or Spell Power creep.
var VYX_FEAST_FLAVORS = {
  heartland: {
    name: 'Heartland Feast',
    summary: 'Saturation & Regeneration',
  },
  arcane: {
    name: 'Arcane Banquet',
    summary: 'Mana Regen & +25% Mana Refill',
  },
  twilight: {
    name: 'Twilight Feast',
    summary: 'Night Vision & Jump Boost',
  },
  undergarden: {
    name: 'Spore & Rot Course',
    summary: 'Resistance I & Toxin Cleanse',
  },
  aether: {
    name: 'Skyloft Fare',
    summary: 'Slow Falling & Swift Wind',
  },
  starlight: {
    name: 'Starlight Course',
    summary: 'Night Vision & Luck',
  },
  dark: {
    name: 'Dark Banquet',
    summary: 'Fire Resistance & Goety Soul Energy',
  },
  coastal: {
    name: 'Coastal Boil',
    summary: "Water Breathing & Dolphin's Grace",
  },
  coven: {
    name: 'Coven Hearth',
    summary: 'Regeneration, Luck & Full Debuff Cleanse',
  },
  sanguine: {
    name: 'Sanguine Table',
    summary: 'Vampire Blood Feast & Night Vision',
  },
  hunter: {
    name: 'Hunter Table',
    summary: 'Garlic Ward (Resistance I & Cleanse)',
  },
}

var vyxFeastReady = false
var vyxFeastErrOnce = {}
var vyxFeastActiveSessions = new Map()  // posKey -> session
var vyxFeastTrackedBuffs = new Set()    // online player UUID strings with active Raid Meal
var vyxFeastPendingUpgrades = new Map() // offline player UUID -> { exp, hp, grantAbsorption, flavorId }
var vyxFeastTickCounter = 0

function vyxFeastErr(ctx, err) {
  if (!vyxFeastErrOnce[ctx]) {
    vyxFeastErrOnce[ctx] = true
    console.error('[Vyx CampfireFeasts] ' + ctx + ': ' + err)
  }
}

function vyxFeastNow(levelOrServer) {
  if (typeof vyxCrestNow === 'function') {
    return vyxCrestNow(levelOrServer)
  }
  try {
    var srv = levelOrServer && typeof levelOrServer.overworld === 'function'
      ? levelOrServer
      : (levelOrServer && levelOrServer.server ? levelOrServer.server : null)
    if (srv) return Number(srv.overworld().getLevelData().getGameTime())
  } catch (e) {
    vyxFeastErr('now', e)
  }
  return 0
}

function vyxFeastIsFake(player) {
  if (!player) return true
  try {
    if (VyxFeastFakePlayer && player instanceof VyxFeastFakePlayer) return true
    if (typeof player.isFakePlayer === 'function' && player.isFakePlayer()) return true
  } catch (e) {
    vyxFeastErr('isFake', e)
  }
  return false
}

function vyxFeastPlayerName(player) {
  if (!player) return 'Someone'
  try {
    if (player.username) return String(player.username)
    if (typeof player.getName === 'function') return String(player.getName().getString())
  } catch (e) {
    vyxFeastErr('playerName', e)
  }
  return 'Someone'
}

function vyxFeastToArray(collection) {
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
    vyxFeastErr('toArray', e)
  }
  return out
}

function vyxFeastFormatTime(ticks) {
  var totalSec = Math.max(0, Math.ceil(Number(ticks) / 20))
  var mins = Math.floor(totalSec / 60)
  var secs = totalSec % 60
  return mins + ':' + (secs < 10 ? '0' : '') + secs
}

function vyxFeastPlaySound(level, x, y, z, soundId, source, volume, pitch) {
  try {
    var rl = VyxFeastRL.tryParse(soundId)
    if (!rl || !level) return
    var snd = VyxFeastBuiltInReg.SOUND_EVENT.get(rl)
    if (snd) {
      level.playSound(null, x, y, z, snd, source || VyxFeastSoundSource.BLOCKS, volume, pitch)
    }
  } catch (e) {
    vyxFeastErr('playSound_' + soundId, e)
  }
}

function vyxFeastActionBar(player, msg, colorHex) {
  try {
    player.displayClientMessage(Component.literal(msg).color(colorHex), true)
  } catch (e) {
    vyxFeastErr('actionBar', e)
  }
}

function vyxFeastIsLitFeastBlock(block) {
  if (!block) return false
  var id = String(block.id)
  var mode = VYX_FEAST_BLOCKS[id]
  if (!mode) return false
  try {
    var props = block.properties
    var litVal = null
    if (props) {
      litVal = typeof props.get === 'function' ? props.get('lit') : props.lit
    }
    if (mode === 'always') {
      return litVal == null || String(litVal) !== 'false'
    }
    return String(litVal) === 'true'
  } catch (e) {
    vyxFeastErr('checkLit', e)
    return false
  }
}

function vyxFeastInGlobalExtra(mealId) {
  var g = global.VYX_FEAST_EXTRA_MEALS
  if (!g) return false
  if (Array.isArray(g)) return g.indexOf(mealId) >= 0
  if (typeof g === 'object') return Boolean(g[mealId])
  return false
}

function vyxFeastIsMeal(item) {
  if (!item || item.isEmpty()) return false
  var mealId = String(item.id)
  if (VYX_FEAST_EXTRA_MEALS[mealId] || vyxFeastInGlobalExtra(mealId)) return true
  try {
    if (typeof item.hasTag === 'function') {
      if (Boolean(item.hasTag(VYX_FEAST_TAG_RL))) return true
      if (Boolean(item.hasTag(VYX_FEAST_MEAL_TAG_RL))) return true
    }
  } catch (e) {
    vyxFeastErr('mealTag', e)
  }
  return Boolean(VYX_FEAST_FALLBACK_MEALS[mealId])
}

function vyxFeastIsVampire(player) {
  if (!player || !VyxFeastVampire || vyxFeastIsFake(player)) return false
  try {
    var vamp = VyxFeastVampire.get(player)
    return Boolean(vamp && Number(vamp.getLevel()) > 0)
  } catch (e) {
    vyxFeastErr('vampCheck', e)
    return false
  }
}

function vyxFeastClassifyFlavor(item) {
  if (!item || item.isEmpty()) return 'heartland'
  var id = String(item.id)
  var colon = id.indexOf(':')
  var modId = colon > 0 ? id.substring(0, colon) : 'minecraft'

  if (VYX_FEAST_HUNTER_ITEMS[id]) return 'hunter'
  try {
    if (typeof item.hasTag === 'function') {
      if (item.hasTag(VYX_FEAST_HUNTER_FOOD_TAG_RL)) return 'hunter'
      if (item.hasTag(VYX_FEAST_VAMP_FOOD_TAG_RL)) return 'sanguine'
    }
  } catch (e) {
    vyxFeastErr('classifyVampTag', e)
  }

  if (modId === 'vampiresdelight') return 'sanguine'
  if (modId === 'arsdelight') return 'arcane'
  try {
    if (typeof item.hasTag === 'function' && item.hasTag(VYX_FEAST_ARS_MAGIC_TAG_RL)) return 'arcane'
  } catch (e2) { vyxFeastErr('classifyArsTag', e2) }
  if (modId === 'twilightdelight') return 'twilight'
  if (modId === 'undergardendelight') return 'undergarden'
  if (modId === 'aethersdelight') return 'aether'
  if (modId === 'eternal_starlight_delight') return 'starlight'
  if (modId === 'goetydelight') return 'dark'
  if (modId === 'hybrid_aquatic') return 'coastal'
  if (modId === 'hexalia') return 'coven'
  return 'heartland'
}

function vyxFeastRemoveEffects(player, effectIds) {
  if (!player) return
  for (var i = 0; i < effectIds.length; i++) {
    try {
      var rl = VyxFeastRL.tryParse(effectIds[i])
      if (!rl) continue
      var holder = VyxFeastBuiltInReg.MOB_EFFECT.getHolder(rl)
      if (holder && holder.isPresent()) {
        player.removeEffect(holder.get())
      }
    } catch (e) {
      vyxFeastErr('removeEffect_' + effectIds[i], e)
    }
  }
}

function vyxFeastCleanseHarmful(player) {
  if (!player) return
  try {
    var active = vyxFeastToArray(player.getActiveEffects())
    var toRemove = []
    for (var i = 0; i < active.length; i++) {
      var inst = active[i]
      if (!inst) continue
      var effHolder = inst.getEffect()
      var effVal = effHolder && typeof effHolder.value === 'function' ? effHolder.value() : effHolder
      if (effVal && typeof effVal.isBeneficial === 'function' && !effVal.isBeneficial()) {
        toRemove.push(effHolder)
      }
    }
    for (var r = 0; r < toRemove.length; r++) {
      player.removeEffect(toRemove[r])
    }
  } catch (e) {
    vyxFeastErr('cleanseHarmful', e)
  }
}

// Applies the 10-Domain flavor bonus (solo or co-op). When isUpgrade is true, grants only the incremental co-op delta.
function vyxFeastApplyFlavorBuff(player, flavorId, isCoop, isUpgrade) {
  if (!player || !player.isAlive() || vyxFeastIsFake(player)) return
  var fId = VYX_FEAST_FLAVORS[flavorId] ? flavorId : 'heartland'
  var isVamp = vyxFeastIsVampire(player)
  var dur = isCoop ? 6000 : 3600

  try {
    if (fId === 'heartland') {
      if (!isUpgrade) player.potionEffects.add('minecraft:saturation', 10, 0, false, false)
      player.potionEffects.add('minecraft:regeneration', isCoop ? 300 : 200, 0, false, true)
    } else if (fId === 'arcane') {
      player.potionEffects.add('ars_nouveau:mana_regen', isCoop ? 4800 : 3600, isCoop ? 1 : 0, false, true)
      if (!isUpgrade) {
        if (VyxFeastArsCap) {
          try {
            var acap = VyxFeastArsCap.getMana(player)
            if (acap) {
              var amax = Number(acap.getMaxMana())
              var acur = Number(acap.getCurrentMana())
              var aAdd = Math.min(Math.max(0, amax - acur), Math.round(amax * 0.25))
              if (aAdd > 0) acap.addMana(aAdd)
            }
          } catch (ae) { vyxFeastErr('flavor_ars_mana', ae) }
        }
        if (VyxFeastIronsMagic) {
          try {
            var imd = VyxFeastIronsMagic.getPlayerMagicData(player)
            if (imd) {
              var imaxAttr = player.getAttribute('irons_spellbooks:max_mana')
              var imax = imaxAttr ? Number(imaxAttr.getValue()) : 100
              var icur = Number(imd.getMana())
              var iAdd = Math.min(Math.max(0, imax - icur), Math.round(imax * 0.25))
              if (iAdd > 0) {
                imd.setMana(icur + iAdd)
                if (VyxFeastPacketDist && VyxFeastSyncMana) {
                  try { VyxFeastPacketDist.sendToPlayer(player, new VyxFeastSyncMana(imd)) } catch (se) { vyxFeastErr('flavor_irons_sync', se) }
                }
              }
            }
          } catch (ie) { vyxFeastErr('flavor_irons_mana', ie) }
        }
      }
    } else if (fId === 'twilight') {
      player.potionEffects.add('minecraft:night_vision', 3600, 0, false, false)
      player.potionEffects.add('minecraft:jump_boost', isCoop ? 4800 : 3600, isCoop ? 1 : 0, false, true)
    } else if (fId === 'undergarden') {
      player.potionEffects.add('minecraft:resistance', isCoop ? 3000 : 1800, 0, false, true)
      if (!isUpgrade) vyxFeastRemoveEffects(player, ['minecraft:poison', 'minecraft:wither'])
    } else if (fId === 'aether') {
      player.potionEffects.add('minecraft:slow_falling', dur, 0, false, true)
      if (isCoop) {
        player.potionEffects.add('minecraft:speed', 1200, 1, false, true)
      }
    } else if (fId === 'starlight') {
      player.potionEffects.add('minecraft:night_vision', 3600, 0, false, false)
      player.potionEffects.add('minecraft:luck', dur, isCoop ? 1 : 0, false, true)
    } else if (fId === 'dark') {
      player.potionEffects.add('minecraft:fire_resistance', dur, 0, false, true)
      if (VyxFeastGoetySouls) {
        try {
          var totem = VyxFeastGoetyTotem ? VyxFeastGoetyTotem.FindTotem(player) : null
          if (VyxFeastGoetySouls.getSEActive(player) || (totem && !totem.isEmpty())) {
            var soulAmt = isUpgrade ? 75 : (isCoop ? 150 : 75)
            VyxFeastGoetySouls.increaseSouls(player, soulAmt)
          }
        } catch (ge) { vyxFeastErr('flavor_goety_souls', ge) }
      }
    } else if (fId === 'coastal') {
      player.potionEffects.add('minecraft:water_breathing', dur, 0, false, true)
      player.potionEffects.add('minecraft:dolphins_grace', isCoop ? 3600 : 2400, 0, false, true)
    } else if (fId === 'coven') {
      player.potionEffects.add('minecraft:regeneration', isCoop ? 600 : 400, 0, false, true)
      player.potionEffects.add('minecraft:luck', 3600, 0, false, true)
      if (!isUpgrade) vyxFeastCleanseHarmful(player)
    } else if (fId === 'sanguine') {
      player.potionEffects.add('minecraft:night_vision', 3600, 0, false, false)
      if (isVamp && VyxFeastVampire && VyxFeastDrinkCtx) {
        try {
          var vamp = VyxFeastVampire.get(player)
          if (vamp && Number(vamp.getLevel()) > 0) {
            var bloodSip = isUpgrade ? 4 : (isCoop ? 10 : 6)
            vamp.drinkBlood(bloodSip, 1.0, false, VyxFeastDrinkCtx.none())
          }
        } catch (ve) { vyxFeastErr('flavor_vamp_blood', ve) }
        player.potionEffects.add('minecraft:regeneration', isCoop ? 300 : 200, 0, false, true)
      }
    } else if (fId === 'hunter') {
      if (!isVamp) {
        player.potionEffects.add('minecraft:resistance', isCoop ? 2400 : 1800, 0, false, true)
        if (!isUpgrade) vyxFeastRemoveEffects(player, ['minecraft:weakness', 'minecraft:poison'])
      }
    }

    // Fellowship sip for vampires joining any non-garlic co-op feast with human teammates
    if (isCoop && isVamp && fId !== 'sanguine' && fId !== 'hunter' && VyxFeastVampire && VyxFeastDrinkCtx) {
      try {
        var vampFellow = VyxFeastVampire.get(player)
        if (vampFellow && Number(vampFellow.getLevel()) > 0) {
          vampFellow.drinkBlood(2, 0.5, false, VyxFeastDrinkCtx.none())
        }
      } catch (vfe) { vyxFeastErr('flavor_vamp_fellowship', vfe) }
    }
  } catch (e) {
    vyxFeastErr('applyFlavor_' + fId, e)
  }
}

function vyxFeastGrantSkillsXp(player, amount, reason) {
  if (!player || vyxFeastIsFake(player)) return
  try {
    if (global.VYX_SKILLS_HOOKS && typeof global.VYX_SKILLS_HOOKS.grant === 'function') {
      global.VYX_SKILLS_HOOKS.grant(player, 'primordial', amount, reason)
    } else if (typeof global.vyxGrantSkillXp === 'function') {
      global.vyxGrantSkillXp(player, 'primordial', amount, reason)
    }
  } catch (e) {
    vyxFeastErr('skillsHook', e)
  }
}

function vyxFeastGetLevelByDim(server, dimId) {
  if (!server) return null
  try {
    var levels = vyxFeastToArray(server.getAllLevels())
    for (var i = 0; i < levels.length; i++) {
      if (levels[i] && String(levels[i].dimension) === dimId) return levels[i]
    }
  } catch (e) {
    vyxFeastErr('getLevel', e)
  }
  return null
}

function vyxFeastFindOnlinePlayer(server, uuidStr) {
  if (!server || !uuidStr) return null
  var players = vyxFeastToArray(server.players)
  for (var i = 0; i < players.length; i++) {
    var p = players[i]
    if (p && !p.isRemoved() && String(p.uuid) === uuidStr) return p
  }
  return null
}

// =========================================================================
// ATTRIBUTE MODIFIER & HEALTH CAP HANDLING
// =========================================================================
function vyxFeastClampHealth(player) {
  try {
    var maxHp = Number(player.getMaxHealth())
    if (maxHp > 0 && Number(player.getHealth()) > maxHp) {
      player.setHealth(maxHp)
    }
  } catch (e) {
    vyxFeastErr('clampHealth', e)
  }
}

function vyxFeastRemoveHealthModifier(player) {
  if (!player) return
  try {
    var attr = player.getAttribute('minecraft:generic.max_health')
    if (attr && attr.hasModifier(VYX_FEAST_MOD_ID)) {
      attr['removeModifier(net.minecraft.resources.ResourceLocation)'](VYX_FEAST_MOD_ID)
    }
    vyxFeastClampHealth(player)
  } catch (e) {
    vyxFeastErr('removeMod', e)
  }
}

function vyxFeastApplyHealthModifier(player, hpBonus) {
  if (!player || !player.isAlive()) return
  try {
    var attr = player.getAttribute('minecraft:generic.max_health')
    if (!attr) return

    var bonus = Number(hpBonus || 0)
    if (bonus <= 0) {
      vyxFeastRemoveHealthModifier(player)
      return
    }

    // Respect the active attribute's configured max cap (raised by AttributeFix in this pack).
    var existing = attr.getModifier(VYX_FEAST_MOD_ID)
    var existingAmt = existing ? Number(existing.amount()) : 0
    var curMaxWithoutFeast = Number(attr.getValue()) - existingAmt
    var attrCap = 0
    try {
      if (typeof attr.getAttribute === 'function') {
        var holder = attr.getAttribute()
        var aVal = holder && typeof holder.value === 'function' ? holder.value() : holder
        if (aVal && typeof aVal.getMaxValue === 'function') {
          attrCap = Number(aVal.getMaxValue())
        }
      }
    } catch (ce) {
      vyxFeastErr('attrCap', ce)
    }

    var applied = bonus
    if (attrCap > 0) {
      var headroom = Math.max(0, attrCap - curMaxWithoutFeast)
      applied = Math.min(bonus, headroom)
    }

    if (applied <= 0) {
      vyxFeastRemoveHealthModifier(player)
      return
    }

    attr.addOrUpdateTransientModifier(
      new VyxFeastAttrMod(VYX_FEAST_MOD_ID, applied, VyxFeastAttrOp.ADD_VALUE)
    )
    vyxFeastClampHealth(player)
  } catch (e) {
    vyxFeastErr('applyMod', e)
  }
}

function vyxFeastReadCooldownRemaining(player, now) {
  if (!player || !player.persistentData) return 0
  var pd = player.persistentData
  var cdUntil = Number(pd.getLong(VYX_FEAST_PD_CD) || 0)
  if (cdUntil <= 0) return 0
  // Guard against backwards clock jumps or corrupted timestamps.
  if (cdUntil - now > VYX_FEAST_COOLDOWN_TICKS) {
    pd.putLong(VYX_FEAST_PD_CD, 0)
    return 0
  }
  return cdUntil > now ? (cdUntil - now) : 0
}

function vyxFeastClearBuffData(player) {
  if (player && player.persistentData) {
    player.persistentData.putLong(VYX_FEAST_PD_EXP, 0)
    player.persistentData.putInt(VYX_FEAST_PD_HP, 0)
  }
  vyxFeastRemoveHealthModifier(player)
  if (player) vyxFeastTrackedBuffs.delete(String(player.uuid))
}

function vyxFeastSyncPlayer(player, notifyOnExpire) {
  if (!player || vyxFeastIsFake(player)) return
  var pUuid = String(player.uuid)
  var now = vyxFeastNow(player.level || player.server)

  // Apply any co-op upgrade earned while this player was offline.
  var pending = vyxFeastPendingUpgrades.get(pUuid)
  if (pending) {
    vyxFeastPendingUpgrades.delete(pUuid)
    var pendingServer = player.server || (player.level ? player.level.server : null)
    if (pendingServer) vyxFeastSavePending(pendingServer)
    if (now < pending.exp && (pending.exp - now) <= VYX_FEAST_DURATION_TICKS && player.persistentData) {
      player.persistentData.putLong(VYX_FEAST_PD_EXP, pending.exp)
      player.persistentData.putInt(VYX_FEAST_PD_HP, pending.hp)
      if (player.isAlive()) {
        if (pending.grantAbsorption) {
          player.potionEffects.add('minecraft:absorption', VYX_FEAST_EFFECT_TICKS, 0, false, true)
        }
        if (pending.flavorId) {
          vyxFeastApplyFlavorBuff(player, pending.flavorId, true, true)
        }
      }
    }
  }

  var pd = player.persistentData
  if (!pd) {
    vyxFeastRemoveHealthModifier(player)
    vyxFeastTrackedBuffs.delete(pUuid)
    return
  }

  var exp = Number(pd.getLong(VYX_FEAST_PD_EXP) || 0)
  var hp = Number(pd.getInt(VYX_FEAST_PD_HP) || 0)

  if (exp <= 0 || hp <= 0) {
    vyxFeastRemoveHealthModifier(player)
    vyxFeastTrackedBuffs.delete(pUuid)
    return
  }

  // Guard against clock jumps or expiry.
  if (now >= exp || (exp - now) > VYX_FEAST_DURATION_TICKS) {
    vyxFeastClearBuffData(player)
    if (notifyOnExpire && player.isAlive()) {
      vyxFeastActionBar(player, 'Your Raid Meal has worn off.', 0xAAAAAA)
    }
    return
  }

  // Active Raid Meal: ensure transient modifier matches stored bonus.
  if (player.isAlive()) {
    vyxFeastApplyHealthModifier(player, hp)
  }
  vyxFeastTrackedBuffs.add(pUuid)
}

function vyxFeastGrantRaidMeal(player, isCoop, now, flavorId) {
  if (!player || !player.persistentData) return
  var hpBonus = isCoop ? 4 : 2
  var exp = now + VYX_FEAST_DURATION_TICKS
  var cdUntil = now + VYX_FEAST_COOLDOWN_TICKS

  player.persistentData.putLong(VYX_FEAST_PD_EXP, exp)
  player.persistentData.putInt(VYX_FEAST_PD_HP, hpBonus)
  player.persistentData.putLong(VYX_FEAST_PD_CD, cdUntil)

  if (player.isAlive()) {
    vyxFeastApplyHealthModifier(player, hpBonus)
    player.potionEffects.add('minecraft:haste', VYX_FEAST_EFFECT_TICKS, 0, false, true)
    player.potionEffects.add('minecraft:speed', VYX_FEAST_EFFECT_TICKS, 0, false, true)
    if (isCoop) {
      player.potionEffects.add('minecraft:absorption', VYX_FEAST_EFFECT_TICKS, 0, false, true)
    }
    vyxFeastApplyFlavorBuff(player, flavorId || 'heartland', isCoop, false)
  }
  vyxFeastTrackedBuffs.add(String(player.uuid))
}

// Offline co-op upgrades live in server persistent data so a restart
// cannot delete an upgrade a player earned before logging out.
function vyxFeastSavePending(server) {
  if (!server || !server.persistentData) return
  try {
    var pendingObj = {}
    vyxFeastPendingUpgrades.forEach(function (pendingVal, pendingKey) { pendingObj[pendingKey] = pendingVal })
    server.persistentData.putString(VYX_FEAST_SP_PENDING, JSON.stringify(pendingObj))
  } catch (e) {
    vyxFeastErr('savePending', e)
  }
}

function vyxFeastLoadPending(server) {
  if (!server || !server.persistentData) return
  try {
    vyxFeastPendingUpgrades.clear()
    if (!server.persistentData.contains(VYX_FEAST_SP_PENDING)) return
    var pendingRaw = String(server.persistentData.getString(VYX_FEAST_SP_PENDING) || '')
    if (!pendingRaw) return
    var pendingParsed = JSON.parse(pendingRaw)
    var pendingKeys = Object.keys(pendingParsed || {})
    for (var pendingIdx = 0; pendingIdx < pendingKeys.length && vyxFeastPendingUpgrades.size < VYX_FEAST_MAX_PENDING_UPGRADES; pendingIdx++) {
      vyxFeastPendingUpgrades.set(pendingKeys[pendingIdx], pendingParsed[pendingKeys[pendingIdx]])
    }
  } catch (e) {
    vyxFeastErr('loadPending', e)
  }
}

function vyxFeastUpgradePlayerToCoop(server, uuidStr, joinerName, now, flavorId) {
  var exp = now + VYX_FEAST_DURATION_TICKS
  var fId = flavorId || 'heartland'
  var target = vyxFeastFindOnlinePlayer(server, uuidStr)
  if (!target) {
    if (vyxFeastPendingUpgrades.size >= VYX_FEAST_MAX_PENDING_UPGRADES) {
      var oldest = vyxFeastPendingUpgrades.keys().next()
      if (!oldest.done) vyxFeastPendingUpgrades.delete(oldest.value)
    }
    vyxFeastPendingUpgrades.set(uuidStr, { exp: exp, hp: 4, grantAbsorption: true, flavorId: fId })
    vyxFeastSavePending(server)
    return
  }

  if (target.persistentData) {
    target.persistentData.putLong(VYX_FEAST_PD_EXP, exp)
    target.persistentData.putInt(VYX_FEAST_PD_HP, 4)
  }
  if (target.isAlive()) {
    vyxFeastApplyHealthModifier(target, 4)
    target.potionEffects.add('minecraft:absorption', VYX_FEAST_EFFECT_TICKS, 0, false, true)
    vyxFeastApplyFlavorBuff(target, fId, true, true)
    vyxFeastPlaySound(target.level, Number(target.x), Number(target.y), Number(target.z), 'minecraft:block.note_block.chime', VyxFeastSoundSource.PLAYERS, 0.85, 1.45)
  }
  vyxFeastTrackedBuffs.add(uuidStr)
  var flv = VYX_FEAST_FLAVORS[fId] || VYX_FEAST_FLAVORS.heartland
  target.tell(
    Component.literal('[Campfire Feast] ').color(0xFFAA00)
      .append(Component.literal(joinerName + ' joined! ' + flv.name + ' upgraded to Co-op (+4 max health, Absorption I & boosted course buffs).').color(0x55FF55))
  )
}

// =========================================================================
// FEAST START (RIGHT-CLICK LIT CAMPFIRE / MODDED STOVE / OVEN / FIREPLACE)
// =========================================================================
function vyxFeastHandleRightClick(event) {
  var level = event.level
  if (!level || level.isClientSide()) return false
  if (String(event.hand) !== 'MAIN_HAND') return false

  var player = event.player
  if (!player || vyxFeastIsFake(player) || player.isSpectator()) return false
  // Sneaking lets players place skillets/pots or crouch-interact normally.
  if (player.isShiftKeyDown()) return false

  var block = event.block
  if (!vyxFeastIsLitFeastBlock(block)) return false

  var item = event.item
  if (!vyxFeastIsMeal(item)) return false

  var flavorId = vyxFeastClassifyFlavor(item)
  var flavorDef = VYX_FEAST_FLAVORS[flavorId] || VYX_FEAST_FLAVORS.heartland

  // Vampires cannot host a garlic/hunter feast (prevents self-harm & wasted meals)
  if (flavorId === 'hunter' && vyxFeastIsVampire(player)) {
    vyxFeastActionBar(player, 'Garlic turns your stomach — use a Vampire dish instead!', 0xFF5555)
    return true
  }

  var now = vyxFeastNow(level)
  var dimId = String(level.dimension)
  var bx = Number(block.x)
  var by = Number(block.y)
  var bz = Number(block.z)
  var posKey = dimId + '|' + bx + ',' + by + ',' + bz

  var existing = vyxFeastActiveSessions.get(posKey)
  if (existing && now < existing.expiresAt) {
    vyxFeastActionBar(player, 'A feast is already underway here.', 0xFFAA00)
    return true
  }

  var cdRem = vyxFeastReadCooldownRemaining(player, now)
  if (cdRem > 0) {
    vyxFeastActionBar(player, 'Raid Meal on cooldown (' + vyxFeastFormatTime(cdRem) + ' remaining).', 0xFF5555)
    return true
  }

  var dishLabel = ''
  try { dishLabel = String(item.getHoverName().getString()) } catch (de) { dishLabel = String(item.id) }

  // Consume one meal (and return empty bowl/container if any) in survival/adventure.
  if (!player.isCreative()) {
    var container = null
    try {
      if (typeof item.getCraftingRemainingItem === 'function') {
        container = item.getCraftingRemainingItem()
      }
      // Vanilla stews carry their bowl in the food data instead of a crafting remainder.
      if (!container || container.isEmpty()) {
        var food = item.getFoodProperties(player)
        var converts = food ? food.usingConvertsTo() : null
        if (converts && converts.isPresent()) container = converts.get()
      }
    } catch (ce) {
      vyxFeastErr('container', ce)
    }
    item.shrink(1)
    if (container && !container.isEmpty()) {
      var ret = container.copy()
      player.inventory.add(ret)
      if (!ret.isEmpty() && player.block) {
        player.block.popItem(ret)
      }
    }
  }

  // Enforce bounded session map size.
  if (vyxFeastActiveSessions.size >= VYX_FEAST_MAX_SESSIONS) {
    var oldestKey = vyxFeastActiveSessions.keys().next()
    if (!oldestKey.done) vyxFeastActiveSessions.delete(oldestKey.value)
  }

  var cookUuid = String(player.uuid)
  var cookName = vyxFeastPlayerName(player)
  var joiners = {}
  joiners[cookUuid] = true

  vyxFeastActiveSessions.set(posKey, {
    key: posKey,
    dim: dimId,
    x: bx,
    y: by,
    z: bz,
    cookUuid: cookUuid,
    cookName: cookName,
    flavorId: flavorId,
    dishLabel: dishLabel,
    expiresAt: now + VYX_FEAST_WINDOW_TICKS,
    joiners: joiners,
    upgraded: false,
    cdNotified: {},
    vampBlocked: {},
  })

  // Cook immediately joins with solo Raid Meal + Domain Flavor (upgrades automatically if another player joins).
  vyxFeastGrantRaidMeal(player, false, now, flavorId)
  vyxFeastGrantSkillsXp(player, 35, 'campfire_feast_host')

  var cx = bx + 0.5
  var cy = by + 0.9
  var cz = bz + 0.5
  vyxFeastPlaySound(level, cx, cy, cz, 'minecraft:block.bell.use', VyxFeastSoundSource.BLOCKS, 1.0, 1.0)
  level.spawnParticles('minecraft:campfire_cosy_smoke', true, cx, cy, cz, 0.35, 0.25, 0.35, 10, 0.03)
  level.spawnParticles('minecraft:heart', true, cx, cy + 0.2, cz, 0.6, 0.3, 0.6, 6, 0.02)

  player.tell(
    Component.literal('[Campfire Feast] ').color(0xFFAA00)
      .append(Component.literal(cookName + ' served a ' + flavorDef.name + ' (' + dishLabel + ')! Solo Raid Meal + ' + flavorDef.summary + ' active. Teammates can sneak within 10 blocks in 30s to upgrade everyone.').color(0xFFFFFF))
  )

  // Notify nearby players so they know to sneak and join.
  var nearbyPlayers = vyxFeastToArray(level.players)
  var inviteMsg = Component.literal('[Campfire Feast] ').color(0xFFAA00)
    .append(Component.literal(cookName + ' served a ' + flavorDef.name + ' (' + dishLabel + ')! Sneak within 10 blocks in the next 30s to join.').color(0xFFFF55))
  for (var i = 0; i < nearbyPlayers.length; i++) {
    var other = nearbyPlayers[i]
    if (!other || other === player || !other.isAlive() || other.isSpectator() || vyxFeastIsFake(other)) continue
    var dx = Number(other.x) - cx
    var dy = Number(other.y) - (by + 0.5)
    var dz = Number(other.z) - cz
    if (dx * dx + dy * dy + dz * dz <= VYX_FEAST_ANNOUNCE_RADIUS_SQ) {
      other.tell(inviteMsg)
    }
  }

  return true
}

// event.cancel() throws EventExit in KubeJS 7, so keep it outside try/catch.
BlockEvents.rightClicked(function (event) {
  var shouldCancel = false
  try {
    shouldCancel = vyxFeastHandleRightClick(event)
  } catch (e) {
    vyxFeastErr('rightClicked', e)
  }
  if (shouldCancel) event.cancel()
})

// =========================================================================
// ACTIVE FEAST SESSION TICK & RAID MEAL EXPIRY TIMER
// Zero per-tick work when no feast session and no Raid Meal buff is active.
// =========================================================================
function vyxFeastProcessSessions(server, now, emitParticles) {
  var expiredKeys = []
  vyxFeastActiveSessions.forEach(function (session, key) {
    if (now >= session.expiresAt) {
      expiredKeys.push(key)
      return
    }
    var level = vyxFeastGetLevelByDim(server, session.dim)
    if (!level) return
    // Never load a chunk again just to look at a campfire everyone has left.
    if (!level.hasChunk(Math.floor(session.x / 16), Math.floor(session.z / 16))) return

    var block = level.getBlock(session.x, session.y, session.z)
    if (!vyxFeastIsLitFeastBlock(block)) {
      expiredKeys.push(key)
      return
    }

    var cx = session.x + 0.5
    var cy = session.y + 0.5
    var cz = session.z + 0.5

    if (emitParticles) {
      level.spawnParticles('minecraft:campfire_cosy_smoke', true, cx, cy + 0.4, cz, 0.3, 0.2, 0.3, 4, 0.02)
      level.spawnParticles('minecraft:heart', true, cx, cy + 0.6, cz, 0.5, 0.2, 0.5, 2, 0.02)
    }

    var flavorId = session.flavorId || 'heartland'
    var flavorDef = VYX_FEAST_FLAVORS[flavorId] || VYX_FEAST_FLAVORS.heartland
    var players = vyxFeastToArray(level.players)
    for (var i = 0; i < players.length; i++) {
      var p = players[i]
      if (!p || !p.isAlive() || p.isSpectator() || vyxFeastIsFake(p)) continue
      var pUuid = String(p.uuid)
      if (session.joiners[pUuid]) continue

      var sneaking = false
      try {
        sneaking = Boolean(p.isShiftKeyDown() || (typeof p.isCrouching === 'function' && p.isCrouching()))
      } catch (se) {
        vyxFeastErr('sneakCheck', se)
      }
      if (!sneaking) continue

      var dx = Number(p.x) - cx
      var dy = Number(p.y) - cy
      var dz = Number(p.z) - cz
      if (dx * dx + dy * dy + dz * dz > VYX_FEAST_JOIN_RADIUS_SQ) continue

      // Prevent vampires from joining a garlic/hunter feast
      if (flavorId === 'hunter' && vyxFeastIsVampire(p)) {
        if (!session.vampBlocked[pUuid]) {
          session.vampBlocked[pUuid] = true
          vyxFeastActionBar(p, 'Garlic turns your stomach — use a Vampire dish instead!', 0xFF5555)
        }
        continue
      }

      var cdRem = vyxFeastReadCooldownRemaining(p, now)
      if (cdRem > 0) {
        if (!session.cdNotified[pUuid]) {
          session.cdNotified[pUuid] = true
          vyxFeastActionBar(p, 'Raid Meal on cooldown (' + vyxFeastFormatTime(cdRem) + ' remaining).', 0xFF5555)
        }
        continue
      }

      // Joiner qualifies!
      var prevJoiners = Object.keys(session.joiners)
      session.joiners[pUuid] = true
      var isCoop = (prevJoiners.length + 1) >= 2
      var joinerName = vyxFeastPlayerName(p)

      vyxFeastGrantRaidMeal(p, isCoop, now, flavorId)
      vyxFeastGrantSkillsXp(p, 20, 'campfire_feast_join')
      vyxFeastPlaySound(level, Number(p.x), Number(p.y), Number(p.z), 'minecraft:block.note_block.chime', VyxFeastSoundSource.PLAYERS, 0.85, 1.2)
      level.spawnParticles('minecraft:heart', true, Number(p.x), Number(p.y) + 1.2, Number(p.z), 0.3, 0.3, 0.3, 5, 0.02)

      var buffDesc = isCoop
        ? '+4 max health (10m), Haste I, Speed I, Absorption I (3m) + ' + flavorDef.summary + '.'
        : '+2 max health (10m), Haste I, Speed I (3m) + ' + flavorDef.summary + '.'
      p.tell(
        Component.literal('[Campfire Feast] ').color(0xFFAA00)
          .append(Component.literal('Joined ' + session.cookName + "'s " + flavorDef.name + '! Raid Meal: ' + buffDesc).color(0x55FF55))
      )

      // Upgrade any earlier solo joiners (e.g. the cook) as soon as a 2nd player joins.
      if (isCoop && !session.upgraded) {
        session.upgraded = true
        for (var j = 0; j < prevJoiners.length; j++) {
          vyxFeastUpgradePlayerToCoop(server, prevJoiners[j], joinerName, now, flavorId)
        }
      }
    }
  })

  for (var k = 0; k < expiredKeys.length; k++) {
    vyxFeastActiveSessions.delete(expiredKeys[k])
  }
}

ServerEvents.tick(function (event) {
  if (!vyxFeastReady) {
    // First tick after a start or /reload: pick up Raid Meals that are still running.
    vyxFeastReady = true
    vyxFeastLoadPending(event.server)
    var online = vyxFeastToArray(event.server.players)
    for (var o = 0; o < online.length; o++) vyxFeastSyncPlayer(online[o], false)
  }
  if (vyxFeastActiveSessions.size === 0 && vyxFeastTrackedBuffs.size === 0) return
  vyxFeastTickCounter++

  try {
    var server = event.server
    var now = vyxFeastNow(server)

    if (vyxFeastActiveSessions.size > 0 && (vyxFeastTickCounter % 5 === 0)) {
      vyxFeastProcessSessions(server, now, vyxFeastTickCounter % 15 === 0)
    }

    if (vyxFeastTrackedBuffs.size > 0 && (vyxFeastTickCounter % 40 === 0)) {
      var uuids = []
      vyxFeastTrackedBuffs.forEach(function (id) { uuids.push(id) })
      for (var i = 0; i < uuids.length; i++) {
        var p = vyxFeastFindOnlinePlayer(server, uuids[i])
        if (!p) {
          vyxFeastTrackedBuffs.delete(uuids[i])
        } else {
          vyxFeastSyncPlayer(p, true)
        }
      }
    }
  } catch (e) {
    vyxFeastErr('tick', e)
  }
})

// =========================================================================
// LIFECYCLE: LOGIN, CLONE, RESPAWN, LOGOUT, RELOAD
// =========================================================================
PlayerEvents.loggedIn(function (event) {
  try {
    vyxFeastSyncPlayer(event.player, false)
  } catch (e) {
    vyxFeastErr('loggedIn', e)
  }
})

PlayerEvents.cloned(function (event) {
  try {
    var oldData = event.oldPlayer ? event.oldPlayer.persistentData : null
    var newData = event.entity ? event.entity.persistentData : null
    if (oldData && newData) {
      var exp = Number(oldData.getLong(VYX_FEAST_PD_EXP) || 0)
      var hp = Number(oldData.getInt(VYX_FEAST_PD_HP) || 0)
      var cd = Number(oldData.getLong(VYX_FEAST_PD_CD) || 0)
      if (exp > 0) newData.putLong(VYX_FEAST_PD_EXP, exp)
      if (hp > 0) newData.putInt(VYX_FEAST_PD_HP, hp)
      if (cd > 0) newData.putLong(VYX_FEAST_PD_CD, cd)
    }
    vyxFeastSyncPlayer(event.entity, false)
  } catch (e) {
    vyxFeastErr('cloned', e)
  }
})

PlayerEvents.respawned(function (event) {
  try {
    var player = event.player
    vyxFeastSyncPlayer(player, false)
    if (player && player.server) {
      player.server.scheduleInTicks(1, function () {
        try {
          if (player && !player.isRemoved() && player.isAlive()) {
            vyxFeastSyncPlayer(player, false)
          }
        } catch (se) {
          vyxFeastErr('respawnDelayed', se)
        }
      })
    }
  } catch (e) {
    vyxFeastErr('respawned', e)
  }
})

PlayerEvents.loggedOut(function (event) {
  try {
    if (event.player) {
      vyxFeastTrackedBuffs.delete(String(event.player.uuid))
    }
  } catch (e) {
    vyxFeastErr('loggedOut', e)
  }
})
