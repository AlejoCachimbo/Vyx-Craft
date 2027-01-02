// Vyx-Craft Closed-Loop 5-Tier Boss Scaling & Party Scaling (NeoForge 1.21.1 · KubeJS 7)
// Reads all tiers, multipliers, and armor bonuses solely from global.VYX_BOSSES / VYX_NAMED_BOSSES.
// Uses permanent attribute modifiers (`vyx:boss_tier`) so Ice & Fire dragon stage changes,
// Vampirism Baron levels, and chunk reloads preserve scaling, compensating for L2Hostility closed-loop.
// AttributeFix raises generic.max_health well past 1024 so real health is used directly.

const VyxAttrMod = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier')
const VyxAttrOp = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier$Operation')
const VyxRL = Java.loadClass('net.minecraft.resources.ResourceLocation')
const VYX_BOSS_MOD_ID = VyxRL.parse('vyx:boss_tier')
const VYX_RECHECK_TICKS = [2, 10, 40, 100]
const VYX_PARTY_RANGE_SQ = 64.0 * 64.0

let vyxBossLogOnce = false
function vyxBossErr(msg, e) {
  if (!vyxBossLogOnce) {
    vyxBossLogOnce = true
    console.error('[Vyx BossScaling] ' + msg + ': ' + e)
  }
}

// Compute unclamped attribute values from live modifiers, excluding our own modifier
// and separating any l2hostility:* modifiers so we compensate closed-loop.
function vyxInspectAttr(attr) {
  let base = Number(attr.getBaseValue())
  let addStock = 0.0
  let mulBaseStock = 0.0
  let mulTotalStock = 1.0
  let addL2 = 0.0
  let mulBaseL2 = 0.0
  let mulTotalL2 = 1.0

  let it = attr.getModifiers().iterator()
  while (it.hasNext()) {
    let mod = it.next()
    let mid = String(mod.id())
    if (mid === 'vyx:boss_tier') continue
    let amt = Number(mod.amount())
    let op = String(mod.operation())
    let isL2 = mid.indexOf('l2hostility:') === 0

    if (op === 'ADD_VALUE' || op === 'ADDITION') {
      if (isL2) addL2 += amt
      else addStock += amt
    } else if (op === 'ADD_MULTIPLIED_BASE' || op === 'MULTIPLY_BASE') {
      if (isL2) mulBaseL2 += amt
      else mulBaseStock += amt
    } else if (op === 'ADD_MULTIPLIED_TOTAL' || op === 'MULTIPLY_TOTAL') {
      if (isL2) mulTotalL2 *= (1.0 + amt)
      else mulTotalStock *= (1.0 + amt)
    }
  }

  let stockVal = (base + addStock) * (1.0 + mulBaseStock) * mulTotalStock
  let withL2Val = (base + addStock + addL2) * (1.0 + mulBaseStock + mulBaseL2) * mulTotalStock * mulTotalL2
  return { stockVal: stockVal, withL2Val: withL2Val }
}

function vyxSetBossMod(attr, amt, op) {
  if (Math.abs(amt) < 0.0001) {
    attr['removeModifier(net.minecraft.resources.ResourceLocation)'](VYX_BOSS_MOD_ID)
  } else {
    attr.addOrReplacePermanentModifier(new VyxAttrMod(VYX_BOSS_MOD_ID, amt, op))
  }
}

function vyxCountNearbySurvivalPlayers(entity) {
  let level = entity.level
  if (!level) return 0
  let players = level.players
  if (!players) return 0
  let count = 0
  let len = typeof players.size === 'function' ? players.size() : players.length
  for (let i = 0; i < len; i++) {
    let p = typeof players.get === 'function' ? players.get(i) : players[i]
    if (!p || !p.isAlive() || p.isSpectator() || p.isCreative()) continue
    if (p.distanceToSqr(entity) <= VYX_PARTY_RANGE_SQ) {
      count++
    }
  }
  return count
}

// Tamed pets, player-owned Goety servants, Vampirism/Werewolves minions, and corpses never get boss scaling.
function vyxIsPetOrCorpse(entity) {
  return !entity.isAlive() || global.vyxIsPlayerServantOrPet(entity) || vyxEchoIsExcluded(entity)
}

// A mob scaled while wild and tamed/claimed later goes back to its own stats.
function vyxClearBossScaling(entity) {
  let pdata = entity.persistentData
  if (!pdata.getBoolean('vyx_boss_v2')) return
  let ids = ['minecraft:generic.max_health', 'minecraft:generic.attack_damage', 'minecraft:generic.armor']
  for (let i = 0; i < ids.length; i++) {
    let attr = entity.getAttribute(ids[i])
    if (attr) attr['removeModifier(net.minecraft.resources.ResourceLocation)'](VYX_BOSS_MOD_ID)
  }
  if (Number(entity.getHealth()) > Number(entity.getMaxHealth())) entity.setHealth(entity.getMaxHealth())
  pdata.putDouble('vyx_overflow', 1.0)
  pdata.putBoolean('vyx_party_locked', false)
  pdata.putDouble('vyx_party_mult', 1.0)
  pdata.putBoolean('vyx_boss_v2', false)
  pdata.remove('vyx_tier')
  pdata.remove('vyx_hit_cap')
  pdata.remove('vyx_mini')
  pdata.remove('vyx_scaled_hp')
}

function vyxSchedulePartyResetCheck(entity) {
  let server = entity.server
  if (!server) return
  server.scheduleInTicks(100, () => {
    try {
      if (!entity || !entity.isAlive() || entity.isRemoved()) return
      let pdata = entity.persistentData
      if (!pdata.getBoolean('vyx_party_locked')) return

      if (Number(entity.getHealth()) >= Number(entity.getMaxHealth()) - 0.5) {
        if (vyxCountNearbySurvivalPlayers(entity) === 0) {
          pdata.putBoolean('vyx_party_locked', false)
          pdata.putDouble('vyx_party_mult', 1.0)
          vyxApplyBossScaling(entity, false)
          return
        }
      }
      vyxSchedulePartyResetCheck(entity)
    } catch (e) {
      vyxBossErr('partyResetCheck', e)
    }
  })
}

function vyxApplyBossScaling(entity, preserveHpRatio) {
  let pdata = entity.persistentData
  // Legacy bosses from the old base-inflating script are left untouched.
  if (pdata.getBoolean('vyx_scaled') && !pdata.getBoolean('vyx_boss_v2')) return false

  let target = global.vyxGetBossTargetForEntity(entity)
  if (!target) return false

  let prevMax = Number(entity.getMaxHealth())
  let prevHp = Number(entity.getHealth())
  let hpRatio = prevMax > 0 ? Math.min(1.0, Math.max(0.0, prevHp / prevMax)) : 1.0

  let partyMult = pdata.getBoolean('vyx_party_locked')
    ? Math.max(1.0, Number(pdata.getDouble('vyx_party_mult')) || 1.0)
    : 1.0

  // 1. Max Health (closed-loop against live L2Hostility modifiers; real HP via AttributeFix)
  let hpAttr = entity.getAttribute('minecraft:generic.max_health')
  if (hpAttr) {
    let info = vyxInspectAttr(hpAttr)
    if (info.stockVal > 0 && info.withL2Val > 0) {
      let wantedHp = Math.min(target.hpMax, Math.max(target.hpMin, info.stockVal * target.hp)) * partyMult
      let modAmt = Math.max(-0.95, (wantedHp / info.withL2Val) - 1.0)
      vyxSetBossMod(hpAttr, modAmt, VyxAttrOp.ADD_MULTIPLIED_TOTAL)

      // Migrate any old saved boss off vyx_overflow now that real max_health holds the full HP.
      if (Number(pdata.getDouble('vyx_overflow')) > 1.0) {
        pdata.putDouble('vyx_overflow', 1.0)
      }
      if (Number(pdata.getDouble('vyx_base_overflow')) > 1.0) {
        pdata.putDouble('vyx_base_overflow', 1.0)
      }
    }
  }

  // 2. Attack Damage (closed-loop against live L2Hostility modifiers)
  let dmgAttr = entity.getAttribute('minecraft:generic.attack_damage')
  if (dmgAttr) {
    let dInfo = vyxInspectAttr(dmgAttr)
    if (dInfo.stockVal > 0 && dInfo.withL2Val > 0) {
      let wantedDmg = Math.min(target.dmgMax, dInfo.stockVal * target.dmg)
      let dModAmt = Math.max(-0.95, (wantedDmg / dInfo.withL2Val) - 1.0)
      vyxSetBossMod(dmgAttr, dModAmt, VyxAttrOp.ADD_MULTIPLIED_TOTAL)
    }
  }

  // 3. Armor (tier bonus, with the total held under the tier's limit so heavy armor does not stall a fight)
  let armorAttr = entity.getAttribute('minecraft:generic.armor')
  if (armorAttr && target.armorAdd > 0) {
    let ownArmor = vyxInspectAttr(armorAttr).withL2Val
    vyxSetBossMod(armorAttr, Math.min(target.armorAdd, target.armorMax - ownArmor), VyxAttrOp.ADD_VALUE)
  }

  let newMax = Number(entity.getMaxHealth())
  if (newMax > 0) {
    if (preserveHpRatio) {
      let restored = Math.min(newMax, Math.max(1.0, newMax * hpRatio))
      entity.setHealth(restored)
      pdata.putDouble('vyx_expected_hp', restored)
    } else {
      entity.setHealth(newMax)
      pdata.putDouble('vyx_expected_hp', newMax)
    }
  }

  pdata.putBoolean('vyx_boss_v2', true)
  pdata.putInt('vyx_tier', Number(target.tier || 1))
  pdata.putFloat('vyx_hit_cap', Number(target.hitCap || 0))
  pdata.putBoolean('vyx_mini', Boolean(target.mini))
  if (newMax > 0) pdata.putDouble('vyx_scaled_hp', newMax)
  return true
}

// Register party-lock hook called inside the single beforeHurt pipeline in vyx_damage_unification.js.
// Only a real fighter locks it in: a mob, lava or a creative player must not fix a boss at solo strength.
global.vyxCombatHooks.partyLock = function (target, source, attacker) {
  try {
    if (!attacker || attacker.isCreative() || attacker.isSpectator()) return
    let pdata = target.persistentData
    if (pdata.getBoolean('vyx_scaled') && !pdata.getBoolean('vyx_boss_v2')) return
    if (pdata.getBoolean('vyx_party_locked')) return

    let count = Math.max(1, vyxCountNearbySurvivalPlayers(target))
    let partyMult = global.vyxPartyFactor(count)
    pdata.putDouble('vyx_party_mult', partyMult)
    pdata.putBoolean('vyx_party_locked', true)

    if (partyMult > 1.001) {
      vyxApplyBossScaling(target, true)
    }

    vyxSchedulePartyResetCheck(target)
  } catch (e) {
    vyxBossErr('partyLock', e)
  }
}

EntityEvents.spawned(event => {
  try {
    let entity = event.entity
    if (!entity || !entity.isLiving()) return
    let level = event.level
    if (!level || level.isClientSide()) return

    if (!global.vyxGetBossDef(entity)) return
    if (vyxIsPetOrCorpse(entity)) {
      if (entity.isAlive()) vyxClearBossScaling(entity)
      return
    }

    let pdata = entity.persistentData
    if (pdata.getBoolean('vyx_scaled') && !pdata.getBoolean('vyx_boss_v2')) return

    let alreadyScaled = pdata.getBoolean('vyx_boss_v2')
    if (!vyxApplyBossScaling(entity, alreadyScaled)) return

    if (pdata.getBoolean('vyx_party_locked')) {
      vyxSchedulePartyResetCheck(entity)
    }

    // Re-check a few times while undamaged so L2Hostility and dragon stage setup are compensated.
    let server = entity.server
    if (server && (!alreadyScaled || Number(entity.getHealth()) >= Number(entity.getMaxHealth()) - 0.5)) {
      for (let i = 0; i < VYX_RECHECK_TICKS.length; i++) {
        let delay = VYX_RECHECK_TICKS[i]
        server.scheduleInTicks(delay, () => {
          try {
            if (!entity || entity.isRemoved() || vyxIsPetOrCorpse(entity)) return
            let expectedHp = Number(entity.persistentData.getDouble('vyx_expected_hp'))
            let curMax = Number(entity.getMaxHealth())
            let undamagedFloor = expectedHp > 0 ? Math.min(expectedHp, curMax) : curMax
            if (Number(entity.getHealth()) < undamagedFloor - 0.5) return
            vyxApplyBossScaling(entity, false)
          } catch (e) {
            vyxBossErr('recheck', e)
          }
        })
      }
    }
  } catch (e) {
    vyxBossErr('spawned', e)
  }
})

// =========================================================================
// NATURAL-SPAWN SPACING CAP FOR ROAMING BIOME BOSSES (96 BLOCKS)
// Prevents natural/chunk spawns from stacking multiple Barons, Alphas,
// Krampus, or Born in Chaos / Mutant mini-bosses on top of each other.
// Spawn eggs, commands, rituals, structures, and Dimensional Surges bypass this.
// =========================================================================
const VyxSpawnAABB = Java.loadClass('net.minecraft.world.phys.AABB')
const VyxSpawnBuiltInReg = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')

if (global.VYX_SPAWN_GUARD_HOOKS) {
  global.VYX_SPAWN_GUARD_HOOKS.onFinalizeSpawn = function (event) {
    try {
      if (!event || event.isSpawnCancelled()) return
      let spawnType = String(event.getSpawnType())
      if (spawnType !== 'NATURAL' && spawnType !== 'CHUNK_GENERATION') return

      let mob = event.getEntity()
      if (!mob) return
      let typeKey = VyxSpawnBuiltInReg.ENTITY_TYPE.getKey(mob.getType())
      if (!typeKey) return
      let typeId = String(typeKey)
      if (!global.VYX_ROAMING_BOSSES || !global.VYX_ROAMING_BOSSES[typeId]) return

      let level = event.getLevel()
      if (!level || level.isClientSide()) return

      let r = Number(global.VYX_ROAMING_BOSS_SPACING || 96)
      let rSq = r * r
      let x = Number(event.getX())
      let y = Number(event.getY())
      let z = Number(event.getZ())
      let box = new VyxSpawnAABB(x - r, y - r, z - r, x + r, y + r, z + r)
      let nearby = level.getEntitiesOfClass(mob.getClass(), box)
      if (!nearby) return

      let len = typeof nearby.size === 'function' ? Number(nearby.size()) : nearby.length
      for (let i = 0; i < len; i++) {
        let other = typeof nearby.get === 'function' ? nearby.get(i) : nearby[i]
        if (!other || other === mob || !other.isAlive() || other.isRemoved()) continue
        let otherKey = VyxSpawnBuiltInReg.ENTITY_TYPE.getKey(other.getType())
        if (!otherKey || String(otherKey) !== typeId) continue
        let dx = Number(other.getX()) - x
        let dy = Number(other.getY()) - y
        let dz = Number(other.getZ()) - z
        if (dx * dx + dy * dy + dz * dz <= rSq) {
          event.setSpawnCancelled(true)
          return
        }
      }
    } catch (e) {
      vyxBossErr('roamingSpawnGuard', e)
    }
  }
}
