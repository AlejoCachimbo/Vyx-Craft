// Vyx-Craft Pufferfish's Skills Bridge (NeoForge 1.21.1 · KubeJS 7.2)
// Connects Vyx Main Paths, Harmony bonus, Boss kills, FTB Quests, Bountiful turn-ins,
// and Path Emblem attunement to Pufferfish's Skills 0.19.2 via the direct Java SkillsAPI.
//
// IMPORTANT KubeJS 7.2 Rule:
// Never reassign `global.VYX_SKILLS_HOOKS = ...` in a server script.
// Startup script `vyx_items.js` allocates `global.VYX_SKILLS_HOOKS`; we only populate methods on it.

var VyxSkillsRL = Java.loadClass('net.minecraft.resources.ResourceLocation')
var VyxSkillsAPI = null
var VyxSkillsFakePlayer = null
var vyxSkillsErrLogged = {}

function vyxSkillsLogOnce(key, err) {
  if (vyxSkillsErrLogged[key]) return
  vyxSkillsErrLogged[key] = true
  console.error('[Vyx Skills Bridge:' + key + '] ' + err)
}

try {
  VyxSkillsAPI = Java.loadClass('net.puffish.skillsmod.api.SkillsAPI')
} catch (e) {
  vyxSkillsLogOnce('load_api', e)
}

try {
  VyxSkillsFakePlayer = Java.loadClass('net.neoforged.neoforge.common.util.FakePlayer')
} catch (e) {
  vyxSkillsLogOnce('load_fake_player', e)
}

var VYX_SKILL_VALID_PATHS = {
  engineer: true,
  archmage: true,
  occultist: true,
  warrior: true,
  primordial: true,
}

var VYX_SKILL_EMBLEM_TO_PATH = {
  'vyx:emblem_engineer': 'engineer',
  'vyx:emblem_archmage': 'archmage',
  'vyx:emblem_occultist': 'occultist',
  'vyx:emblem_warrior': 'warrior',
  'vyx:emblem_primordial': 'primordial',
}

// Per-player cooldown maps to prevent double-grants or boss/attune spam
var vyxSkillBossCd = new Map()      // playerUuid + '|' + bossKey -> readyAtMs
var vyxSkillBossRecent = new Map()  // playerUuid -> epochMs of most recent boss_echo/ascendant grant
var vyxSkillAttuneGrant = new Map() // playerUuid + '|' + pathSlug -> true (per session, backed by persistentData)

function vyxSkillsIsValidPlayer(player) {
  if (!player) return false
  try {
    if (player.fake) return false
    if (VyxSkillsFakePlayer && player instanceof VyxSkillsFakePlayer) return false
    if (typeof player.isCreative === 'function' && player.isCreative()) return false
    if (typeof player.isSpectator === 'function' && player.isSpectator()) return false
    if (typeof player.isRemoved === 'function' && player.isRemoved()) return false
    return true
  } catch (e) {
    vyxSkillsLogOnce('valid_player', e)
    return false
  }
}

function vyxSkillsNormalizePath(pathId) {
  if (!pathId) return ''
  var s = String(pathId).toLowerCase().trim()
  if (s.indexOf('vyx:') === 0) s = s.substring(4)
  if (s.indexOf('paragon_') === 0) s = s.substring(8)
  return VYX_SKILL_VALID_PATHS[s] ? s : ''
}

function vyxSkillsGetActivePath(player) {
  if (!player) return ''
  try {
    if (player.persistentData) {
      var raw = String(player.persistentData.getString('vyx_main_buff') || '')
      if (raw) {
        if (global.VYX_MAIN_BUFFS && global.VYX_MAIN_BUFFS[raw] && global.VYX_MAIN_BUFFS[raw].mainPath) {
          return vyxSkillsNormalizePath(global.VYX_MAIN_BUFFS[raw].mainPath)
        }
        var norm = vyxSkillsNormalizePath(raw)
        if (norm) return norm
      }
    }
  } catch (e) {
    vyxSkillsLogOnce('active_path', e)
  }
  return ''
}

function vyxSkillsGetHarmonyMult(player) {
  try {
    var harmony = 0
    if (global.VYX_CREST_HOOKS && typeof global.VYX_CREST_HOOKS.getHarmonyLevel === 'function') {
      harmony = Number(global.VYX_CREST_HOOKS.getHarmonyLevel(player) || 0)
    }
    if (harmony >= 2) return 1.35
    if (harmony === 1) return 1.15
  } catch (e) {
    vyxSkillsLogOnce('harmony_mult', e)
  }
  return 1.0
}

/**
 * Grants Path Skill XP directly to a vyx:<pathId> Pufferfish category.
 * When `reason` is provided (e.g. 'boss_echo', 'dimensional_surge', 'waystone_contract', 'campfire_feast'),
 * routes to the player's currently attuned Slot 1 Main Path and uses `pathId` as fallback if unattuned.
 * Applies the player's Path Harmony multiplier (+15% Harmony, +35% Pure Mastery).
 * Returns the actual integer XP granted (0 if blocked/unavailable).
 */
function vyxSkillsGrant(player, pathId, xp, reason) {
  if (!VyxSkillsAPI || !vyxSkillsIsValidPlayer(player)) return 0
  var slug = reason
    ? (vyxSkillsGetActivePath(player) || vyxSkillsNormalizePath(pathId))
    : (vyxSkillsNormalizePath(pathId) || vyxSkillsGetActivePath(player))
  var rawXp = Number(xp || 0)
  if (!slug || !(rawXp > 0)) return 0

  var mult = vyxSkillsGetHarmonyMult(player)
  var amount = Math.max(1, Math.round(rawXp * mult))
  try {
    var rl = VyxSkillsRL.fromNamespaceAndPath('vyx', slug)
    var catOpt = VyxSkillsAPI.getCategory(rl)
    if (!catOpt || !catOpt.isPresent()) return 0
    var cat = catOpt.get()
    if (!cat.isUnlocked(player)) return 0
    var expOpt = cat.getExperience()
    if (!expOpt || !expOpt.isPresent()) return 0
    expOpt.get().addTotal(player, amount)
    if (reason === 'boss_echo' || reason === 'ascendant_kill') {
      vyxSkillBossRecent.set(String(player.uuid), Date.now() + 5000)
    }
    return amount
  } catch (e) {
    vyxSkillsLogOnce('grant_' + slug, e)
    return 0
  }
}

/**
 * Grants Path Skill XP to the player's currently attuned Slot 1 Main Path,
 * falling back to `fallbackPath` if the player has no attuned Main Path.
 */
function vyxSkillsGrantFromActivePath(player, xp, fallbackPath) {
  if (!vyxSkillsIsValidPlayer(player)) return 0
  var active = vyxSkillsGetActivePath(player)
  var target = active || vyxSkillsNormalizePath(fallbackPath)
  if (!target) return 0
  return vyxSkillsGrant(player, target, xp)
}

function vyxSkillsOnAscendantKill(player, cfg, entity) {
  if (!vyxSkillsIsValidPlayer(player)) return 0
  var key = String((cfg && (cfg.id || cfg.key)) || (entity && entity.type) || 'ascendant')
  var cdKey = String(player.uuid) + '|asc|' + key
  var nowMs = Date.now()
  if (vyxSkillBossCd.has(cdKey) && nowMs < vyxSkillBossCd.get(cdKey)) return 0
  vyxSkillBossCd.set(cdKey, nowMs + 60000)
  var tier = Math.max(1, Math.min(5, Number((cfg && cfg.tier) || 3)))
  return vyxSkillsGrant(player, 'warrior', tier * 55, 'ascendant_kill')
}

function vyxSkillsOnBossKill(player, entity, tier) {
  if (!vyxSkillsIsValidPlayer(player)) return 0
  var key = String((entity && entity.type) || 'boss')
  var cdKey = String(player.uuid) + '|boss|' + key
  var nowMs = Date.now()
  if (vyxSkillBossCd.has(cdKey) && nowMs < vyxSkillBossCd.get(cdKey)) return 0
  vyxSkillBossCd.set(cdKey, nowMs + 60000)
  var t = Math.max(1, Math.min(5, Number(tier || 1)))
  return vyxSkillsGrant(player, 'warrior', t * 40, 'boss_echo')
}

/**
 * Ensures a vyx:<pathId> category is unlocked for the player.
 */
function vyxSkillsUnlockPath(player, pathId) {
  if (!VyxSkillsAPI || !vyxSkillsIsValidPlayer(player)) return false
  var slug = vyxSkillsNormalizePath(pathId)
  if (!slug) return false
  try {
    var rl = VyxSkillsRL.fromNamespaceAndPath('vyx', slug)
    var catOpt = VyxSkillsAPI.getCategory(rl)
    if (!catOpt || !catOpt.isPresent()) return false
    var cat = catOpt.get()
    if (!cat.isUnlocked(player)) {
      cat.unlock(player)
    }
    return true
  } catch (e) {
    vyxSkillsLogOnce('unlock_' + slug, e)
    return false
  }
}

/**
 * Returns a lightweight summary map of the player's 5 Vyx skill tree levels.
 */
function vyxSkillsGetPlayerSummary(player) {
  var out = {}
  if (!VyxSkillsAPI || !vyxSkillsIsValidPlayer(player)) return out
  var slugs = ['engineer', 'archmage', 'occultist', 'warrior', 'primordial']
  for (var i = 0; i < slugs.length; i++) {
    var slug = slugs[i]
    try {
      var catOpt = VyxSkillsAPI.getCategory(VyxSkillsRL.fromNamespaceAndPath('vyx', slug))
      if (catOpt && catOpt.isPresent()) {
        var cat = catOpt.get()
        var expOpt = cat.getExperience()
        out[slug] = {
          unlocked: Boolean(cat.isUnlocked(player)),
          level: (expOpt && expOpt.isPresent()) ? Number(expOpt.get().getLevel(player)) : 0,
          spent: Number(cat.getSpentPoints(player)),
          left: Number(cat.getPointsLeft(player)),
        }
      }
    } catch (e) {
      vyxSkillsLogOnce('summary_' + slug, e)
    }
  }
  return out
}

// Populate startup-allocated global hook container (NEVER reassign global.VYX_SKILLS_HOOKS!)
if (global.VYX_SKILLS_HOOKS) {
  global.VYX_SKILLS_HOOKS.grant = vyxSkillsGrant
  global.VYX_SKILLS_HOOKS.grantFromActivePath = vyxSkillsGrantFromActivePath
  global.VYX_SKILLS_HOOKS.onAscendantKill = vyxSkillsOnAscendantKill
  global.VYX_SKILLS_HOOKS.onBossKill = vyxSkillsOnBossKill
  global.VYX_SKILLS_HOOKS.unlockPath = vyxSkillsUnlockPath
  global.VYX_SKILLS_HOOKS.getPlayerSummary = vyxSkillsGetPlayerSummary
  global.VYX_SKILLS_HOOKS.getActivePath = vyxSkillsGetActivePath
}

// =========================================================================
// AUTONOMOUS PROGRESSION FEEDERS (Path Emblems, Boss Kills, Bounties, Quests)
// =========================================================================

// 1. Path Emblem attunement: ensure path tree unlocked + one-time initiation XP bonus per path
ItemEvents.rightClicked(event => {
  try {
    var player = event.player
    if (!vyxSkillsIsValidPlayer(player)) return
    var itemId = String(event.item.id || '')
    var pathSlug = VYX_SKILL_EMBLEM_TO_PATH[itemId]
    if (!pathSlug) return

    vyxSkillsUnlockPath(player, pathSlug)
    var pdKey = 'vyx_skill_init_' + pathSlug
    var memKey = String(player.uuid) + '|' + pathSlug
    if (vyxSkillAttuneGrant.has(memKey)) return
    if (player.persistentData && player.persistentData.getBoolean(pdKey)) {
      vyxSkillAttuneGrant.set(memKey, true)
      return
    }
    vyxSkillAttuneGrant.set(memKey, true)
    if (player.persistentData) {
      player.persistentData.putBoolean(pdKey, true)
    }
    var granted = vyxSkillsGrant(player, pathSlug, 75)
    if (granted > 0) {
      player.setStatusMessage(Text.gold('+' + granted + ' Path Skill XP (' + pathSlug + ')'))
    }
  } catch (e) {
    vyxSkillsLogOnce('emblem_use', e)
  }
})

// 2. Boss Kill XP: awards Path XP for bosses registered in global.vyxGetBossDef
//    Uses a 60s per-player per-boss-type cooldown so boss farming cannot abuse XP.
EntityEvents.death(event => {
  try {
    var entity = event.entity
    if (!entity || !entity.level || entity.level.isClientSide()) return
    var bossDef = (typeof global.vyxGetBossDef === 'function') ? global.vyxGetBossDef(entity) : null
    if (!bossDef) return

    var source = event.source
    var killer = source ? source.player : null
    if (!killer && source && source.actual && source.actual.isPlayer && source.actual.isPlayer()) {
      killer = source.actual
    }
    if (!vyxSkillsIsValidPlayer(killer)) return

    var bossKey = String(bossDef.id || entity.type || 'boss')
    var pUuid = String(killer.uuid)
    var cdKey = pUuid + '|' + bossKey
    var nowMs = Date.now()
    // Skip if vyx_boss_echoes / vyx_ascendants already paid skill XP for this kill
    if (vyxSkillBossRecent.has(pUuid) && nowMs < vyxSkillBossRecent.get(pUuid)) return
    if (vyxSkillBossCd.has(cdKey) && nowMs < vyxSkillBossCd.get(cdKey)) return
    vyxSkillBossCd.set(cdKey, nowMs + 60000)

    var tier = Math.max(1, Math.min(5, Number(bossDef.tier || 1)))
    var baseXp = tier * 40
    var granted = vyxSkillsGrantFromActivePath(killer, baseXp, 'warrior')
    if (granted > 0) {
      killer.setStatusMessage(Text.gold('+' + granted + ' Path Skill XP (Boss Slain)'))
    }
  } catch (e) {
    vyxSkillsLogOnce('boss_death', e)
  }
})

// 3. Advancement hook: awards Path XP on Bountiful bounty turn-in & major advancements
PlayerEvents.advancement(event => {
  try {
    var player = event.player
    if (!vyxSkillsIsValidPlayer(player)) return
    var advId = String(event.advancement || '')
    if (!advId) return
    if (advId.indexOf('bountiful:bountiful/bounty_complete') >= 0) {
      vyxSkillsGrantFromActivePath(player, 45, 'primordial')
    } else if (advId.indexOf('minecolonies:') === 0) {
      vyxSkillsGrantFromActivePath(player, 25, 'engineer')
    }
  } catch (e) {
    vyxSkillsLogOnce('advancement', e)
  }
})

// 4. Optional FTB Quests completion hook (guarded so it never fails if KubeJS FTBQuests plugin isn't present)
try {
  if (typeof FTBQuestsEvents !== 'undefined' && FTBQuestsEvents && typeof FTBQuestsEvents.completed === 'function') {
    FTBQuestsEvents.completed(event => {
      try {
        var player = event.player
        if (!vyxSkillsIsValidPlayer(player)) return
        vyxSkillsGrantFromActivePath(player, 35, 'engineer')
      } catch (qe) {
        vyxSkillsLogOnce('ftb_quest_cb', qe)
      }
    })
  }
} catch (e) {
  vyxSkillsLogOnce('ftb_quest_reg', e)
}
