// Vyx-Craft 4-Tier Dungeon & Realm Difficulty Scaling (Non-Boss Hostile Mobs)
// Makes dungeons genuinely different difficulty tiers!
//   - Tier 1 (Frontier): Villages, Mineshafts, Small Dungeons, Shipwrecks, Camps -> 1.0x baseline
//   - Tier 2 (Contested): Temples, Strongholds, Mansions, Crypts, Twilight/Nether/Aether, Mid Dungeons Arise -> 1.25x HP / 1.15x DMG / +2 Armor
//   - Tier 3 (Perilous): Hard Dungeons Arise (Foundry/Keep Kayra/Heavenly/Aviary), Undergarden, Starlight, Bastions, Bosses' Rise -> 1.55x HP / 1.30x DMG / +4 Armor
//   - Tier 4 (Abyssal): Ancient Cities, The Otherside, End Cities/Enderscape, Cataclysm Citadels -> 1.85x HP / 1.45x DMG / +6 Armor
// Skips bosses already scaled by vyx_boss_scaling.js and skips non-hostile mobs/villagers/colony citizens.

const VYX_DUNGEON_TIERS = {
  2: { hp: 1.25, dmg: 1.15, armorAdd: 2, armorCap: 12 },
  3: { hp: 1.55, dmg: 1.30, armorAdd: 4, armorCap: 16 },
  4: { hp: 1.85, dmg: 1.45, armorAdd: 6, armorCap: 20 },
}

const VYX_DIM_BASE_TIER = {
  'twilightforest:twilight_forest': 2,
  'minecraft:the_nether': 2,
  'aether:the_aether': 2,
  'undergarden:undergarden': 3,
  'eternal_starlight:starlight': 3,
  'deeperdarker:otherside': 4,
  'minecraft:the_end': 4,
  'stellaris:moon': 4,
  'stellaris:mars': 4,
  'stellaris:venus': 4,
  'stellaris:mercury': 4,
}

const VYX_STRUCT_TIER_4 = [
  'minecraft:ancient_city',
  'minecraft:end_city',
  'cataclysm:ancient_factory',
  'cataclysm:burning_arena',
  'cataclysm:ruined_citadel',
  'cataclysm:acropolis',
  'deeperdarker:',
  'enderscape:',
]

const VYX_STRUCT_TIER_3 = [
  'dungeons_arise:foundry',
  'dungeons_arise:keep_kayra',
  'dungeons_arise:infested_temple',
  'dungeons_arise:heavenly_rider',
  'dungeons_arise:heavenly_challenger',
  'dungeons_arise:heavenly_conqueror',
  'dungeons_arise:aviary',
  'dungeons_arise:scorched_mines',
  'minecraft:bastion_remnant',
  'minecraft:fortress',
  'betterfortresses:',
  'cataclysm:cursed_pyramid',
  'cataclysm:frosted_prison',
  'cataclysm:sunken_city',
  'cataclysm:soul_black_smith',
  'block_factorys_bosses:',
  'bosses_of_mass_destruction:',
  'undergarden:',
  'eternal_starlight:',
]

const VYX_STRUCT_TIER_2 = [
  'dungeons_arise:bandit_towers',
  'dungeons_arise:coliseum',
  'dungeons_arise:illager_fort',
  'dungeons_arise:illager_corsair',
  'dungeons_arise:illager_galley',
  'dungeons_arise:mechanical_nest',
  'dungeons_arise:monastery',
  'dungeons_arise:plague_asylum',
  'dungeons_arise:shiraz_palace',
  'dungeons_arise:thornborn_towers',
  'dungeons_arise:undead_pirate_ship',
  'dungeons_arise:typhon',
  'dungeons_arise:kisegi_sanctuary',
  'minecraft:mansion',
  'minecraft:stronghold',
  'minecraft:trial_chambers',
  'minecraft:monument',
  'betterstrongholds:',
  'betterdeserttemples:',
  'betterjungletemples:',
  'betteroceanmonuments:',
  'graveyard:',
  'aquamirae:',
  'twilightforest:',
  'aether:',
  'deep_aether:',
]

function vyxMatchPrefix(id, list) {
  for (let i = 0; i < list.length; i++) {
    if (id.indexOf(list[i]) === 0) return true
  }
  return false
}

EntityEvents.spawned(event => {
  let entity = event.entity
  if (!entity || !entity.isLiving() || !entity.isMonster()) return

  let pdata = entity.persistentData
  if (pdata.getBoolean('vyx_scaled') || pdata.getBoolean('vyx_dungeon_scaled')) return

  let level = event.level
  if (!level || level.isClientSide()) return

  // 1. Baseline tier from Dimension
  let dimId = String(level.dimension)
  let tier = VYX_DIM_BASE_TIER[dimId] || 1

  // 2. Check enclosing Structure(s) via NeoForge StructureManager (safe fallback if unloaded)
  try {
    let sm = level.structureManager()
    let reg = level.registryAccess().registryOrThrow(
      Java.loadClass('net.minecraft.core.registries.Registries').STRUCTURE
    )
    let all = sm.getAllStructuresAt(entity.blockPosition())
    if (all && !all.isEmpty()) {
      let it = all.keySet().iterator()
      while (it.hasNext()) {
        let key = reg.getKey(it.next())
        if (!key) continue
        let sid = String(key)
        if (vyxMatchPrefix(sid, VYX_STRUCT_TIER_4)) {
          if (tier < 4) tier = 4
        } else if (vyxMatchPrefix(sid, VYX_STRUCT_TIER_3)) {
          if (tier < 3) tier = 3
        } else if (vyxMatchPrefix(sid, VYX_STRUCT_TIER_2)) {
          if (tier < 2) tier = 2
        }
      }
    }
  } catch (err) {
    // Fallback gracefully to dimension baseline if structure lookup is unavailable
  }

  if (tier <= 1) {
    pdata.putBoolean('vyx_dungeon_scaled', true)
    return
  }

  let cfg = VYX_DUNGEON_TIERS[tier]
  let hpAttr = entity.getAttribute('minecraft:generic.max_health')
  if (hpAttr) {
    hpAttr.setBaseValue(hpAttr.baseValue * cfg.hp)
  }

  let dmgAttr = entity.getAttribute('minecraft:generic.attack_damage')
  if (dmgAttr) {
    dmgAttr.setBaseValue(dmgAttr.baseValue * cfg.dmg)
  }

  let armorAttr = entity.getAttribute('minecraft:generic.armor')
  if (armorAttr) {
    armorAttr.setBaseValue(Math.min(armorAttr.baseValue + cfg.armorAdd, cfg.armorCap))
  }

  entity.setHealth(entity.getMaxHealth())
  pdata.putBoolean('vyx_dungeon_scaled', true)
})
