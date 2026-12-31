// Vyx-Craft 5-Tier Dungeon & Realm Difficulty Scaling (Non-Boss Hostile Mobs)
// Pairs with Vyx-Craft's 5-tier weapon damage curve so monsters grow noticeably tougher
// across progression zones while staying realistically clearable with on-tier gear:
//   - Tier 1 (Frontier):  Villages, Mineshafts, Small Dungeons, Shipwrecks -> 1.00x baseline
//   - Tier 2 (Contested): Temples, Strongholds, Mansions, Twilight/Nether/Aether, Mid Dungeons Arise -> 1.45x HP / 1.25x DMG / +3 Armor
//   - Tier 3 (Perilous):  Hard Dungeons Arise, Undergarden, Starlight, Bosses' Rise -> 2.00x HP / 1.50x DMG / +6 Armor
//   - Tier 4 (Abyssal):   Ancient Cities, The Otherside, End Cities/Enderscape, Cataclysm Citadels -> 2.75x HP / 1.80x DMG / +9 Armor
//   - Tier 5 (Cosmic):    Stellaris Space (Moon, Mars, Venus, Mercury) -> 3.60x HP / 2.15x DMG / +12 Armor
// Skips every registry boss (global.VYX_BOSSES) and skips non-hostile mobs/villagers/colony citizens.

const VYX_REG_STRUCTURE = Java.loadClass('net.minecraft.core.registries.Registries').STRUCTURE

let vyxDungeonLogOnce = false
function vyxDungeonErr(msg, e) {
  if (!vyxDungeonLogOnce) {
    vyxDungeonLogOnce = true
    console.error('[Vyx DungeonDifficulty] ' + msg + ': ' + e)
  }
}

const VYX_DUNGEON_TIERS = {
  2: { hp: 1.45, dmg: 1.25, armorAdd: 3, armorCap: 14 },
  3: { hp: 2.00, dmg: 1.50, armorAdd: 6, armorCap: 18 },
  4: { hp: 2.75, dmg: 1.80, armorAdd: 9, armorCap: 22 },
  5: { hp: 3.60, dmg: 2.15, armorAdd: 12, armorCap: 26 },
}

// L2Hostility already scales mobs by dimension (about 1.4 to 1.8 times the health in Tier 2 and 3, 2 to 2.8 times
// in Tier 4 and 5), so these mobs get less from this script. Structures in calmer dimensions use the table above.
const VYX_DIM_TIERS_HIGH = {
  2: { hp: 1.15, dmg: 1.08, armorAdd: 3, armorCap: 14 },
  3: { hp: 1.20, dmg: 1.10, armorAdd: 6, armorCap: 18 },
  4: { hp: 2.00, dmg: 1.45, armorAdd: 9, armorCap: 22 },
  5: { hp: 2.40, dmg: 1.60, armorAdd: 12, armorCap: 26 },
}

const VYX_DIM_BASE_TIER = {
  'twilightforest:twilight_forest': 2,
  'minecraft:the_nether': 2,
  'aether:the_aether': 2,
  'divinerpg:iceika': 2,
  'undergarden:undergarden': 3,
  'eternal_starlight:starlight': 3,
  'divinerpg:eden': 3,
  'divinerpg:wildwood': 3,
  'divinerpg:arcana': 3,
  'deeperdarker:otherside': 4,
  'minecraft:the_end': 4,
  'neovitae:dungeon': 3,
  'thaumaturge:outer_lands': 4,
  'divinerpg:apalachia': 4,
  'divinerpg:skythern': 4,
  'divinerpg:mortum': 4,
  'stellaris:moon': 5,
  'stellaris:mars': 5,
  'stellaris:venus': 5,
  'stellaris:mercury': 5,
  'stellaris:jupiter': 5,
  'stellaris:earth_orbit': 5,
  'stellaris:mars_orbit': 5,
  'stellaris:mercury_orbit': 5,
  'stellaris:venus_orbit': 5,
  'ad_astra:earth_orbit': 5,
  'ad_astra:moon_orbit': 5,
  'ad_astra:moon': 5,
  'ad_astra:mars_orbit': 5,
  'ad_astra:mars': 5,
  'ad_astra:mercury_orbit': 5,
  'ad_astra:mercury': 5,
  'ad_astra:venus_orbit': 5,
  'ad_astra:venus': 5,
  'ad_astra:glacio_orbit': 5,
  'ad_astra:glacio': 5,
}

const VYX_BIOME_BASE_TIER = {
  'vampirism:vampire_forest': 2,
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
  'legendary_monsters:space_station',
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
  'cataclysm:cursed_pyramid',
  'cataclysm:frosted_prison',
  'cataclysm:sunken_city',
  'cataclysm:soul_black_smith',
  'block_factorys_bosses:',
  'bosses_of_mass_destruction:',
  'undergarden:',
  'eternal_starlight:',
  'irons_spellbooks:citadel',
  'irons_spellbooks:ice_spider_den',
  'goety:sorcerous_keep',
  'goety:wind_shrine',
  'goety:crypt_boss',
  'goety:crypt_vault',
  'goety:final_terminal',
  'iceandfire:hydra_cave',
  'iceandfire:fire_dragon_cave',
  'iceandfire:ice_dragon_cave',
  'iceandfire:lightning_dragon_cave',
  'legendary_monsters:ancient_stronghold',
  'legendary_monsters:cloudy_temple',
  'legendary_monsters:collapsed_kingdom',
  'vampirism:mother',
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
  'irons_spellbooks:catacombs',
  'irons_spellbooks:ancient_battleground',
  'irons_spellbooks:evoker_fort',
  'irons_spellbooks:mountain_tower',
  'irons_spellbooks:pyromancer_tower',
  'goety:crypt',
  'goety:dark_manor',
  'goety:ruined_monastery',
  'goety:spider_den',
  'goety:wrecked_mansion',
  'goety:graveyard',
  'vampirism:crypt',
  'vampirism:vampire_altar',
  'divinerpg:ancient_tomb',
  'iceandfire:cyclops_cave',
  'iceandfire:gorgon_temple',
  'iceandfire:graveyard',
  'iceandfire:mausoleum',
  'hexerei:dark_coven',
  'friendsandfoes:citadel',
  'illagerinvasion:illager_fort',
  'illagerinvasion:illusioner_tower',
  'illagerinvasion:labyrinth',
  'mowziesmobs:monastery',
  'perspatium:stone_fortress',
  'evilcraft:dark_temple',
  'betterdungeons:small_nether_dungeon',
  'legendary_monsters:frostbitten_temple',
  'legendary_monsters:mossy_temple',
  'legendary_monsters:shulker_tower',
  'legendary_monsters:ruined_pyramid',
  'terralith:mage_tower',
  'terralith:mage_complex',
  'terralith:spire',
  'terralith:underground/frosted_dungeon',
  'terralith:underground/sunken_tower',
]

function vyxMatchPrefix(id, list) {
  for (let i = 0; i < list.length; i++) {
    if (id.indexOf(list[i]) === 0) return true
  }
  return false
}

EntityEvents.spawned(event => {
  try {
    let entity = event.entity
    if (!entity || !entity.isLiving() || !entity.isMonster()) return

    // Always skip every registry/named boss and every player-owned servant/minion/pet.
    if (global.vyxGetBossDef(entity) || global.vyxIsPlayerServantOrPet(entity)) return

    let pdata = entity.persistentData
    if (
      pdata.getBoolean('vyx_scaled') ||
      pdata.getBoolean('vyx_boss_v2') ||
      pdata.getBoolean('vyx_dungeon_scaled')
    ) {
      return
    }

    let level = event.level
    if (!level || level.isClientSide()) return

    // 1. Baseline tier from Dimension
    let dimId = String(level.dimension)
    let dimTier = VYX_DIM_BASE_TIER[dimId] || 1
    let tier = dimTier
    // Vethea is entered without your own gear and has its own curve: leave its mobs alone.
    if (dimId === 'divinerpg:vethea') return

    // 1b. Biome baseline tier (e.g. Vampirism Vampire Forest in Overworld)
    if (tier < 2) {
      try {
        let biomeHolder = level.getBiome(entity.blockPosition())
        if (biomeHolder && typeof biomeHolder.unwrapKey === 'function') {
          let bOpt = biomeHolder.unwrapKey()
          if (bOpt && bOpt.isPresent()) {
            let bTier = VYX_BIOME_BASE_TIER[String(bOpt.get().location())]
            if (bTier && bTier > tier) tier = bTier
          }
        }
      } catch (berr) {
        vyxDungeonErr('biomeLookup', berr)
      }
    }

    // 2. Check enclosing Structure(s) via NeoForge StructureManager (skip if already T4+ or unloaded)
    if (tier < 4) {
      try {
        let sm = level.structureManager()
        let all = sm.getAllStructuresAt(entity.blockPosition())
        if (all && !all.isEmpty()) {
          let reg = level.registryAccess().registryOrThrow(VYX_REG_STRUCTURE)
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
        vyxDungeonErr('structureLookup', err)
      }
    }

    if (tier <= 1) {
      pdata.putBoolean('vyx_dungeon_scaled', true)
      return
    }

    // Native DivineRPG dimension mobs already carry 100-310 stock HP and 18-26 DMG; skip inflating them further.
    let hpAttr = entity.getAttribute('minecraft:generic.max_health')
    if (String(entity.type).indexOf('divinerpg:') === 0 && hpAttr && hpAttr.baseValue >= 60.0) {
      pdata.putBoolean('vyx_dungeon_scaled', true)
      return
    }

    let cfg = (tier === dimTier && VYX_DIM_TIERS_HIGH[tier]) || VYX_DUNGEON_TIERS[tier]
    if (hpAttr) {
      hpAttr.setBaseValue(hpAttr.baseValue * cfg.hp)
    }

    let dmgAttr = entity.getAttribute('minecraft:generic.attack_damage')
    if (dmgAttr) {
      dmgAttr.setBaseValue(dmgAttr.baseValue * cfg.dmg)
    }

    let armorAttr = entity.getAttribute('minecraft:generic.armor')
    if (armorAttr) {
      let curArmor = armorAttr.baseValue
      armorAttr.setBaseValue(Math.max(curArmor, Math.min(curArmor + cfg.armorAdd, cfg.armorCap)))
    }

    entity.setHealth(entity.getMaxHealth())
    pdata.putBoolean('vyx_dungeon_scaled', true)
  } catch (e) {
    vyxDungeonErr('spawned', e)
  }
})
