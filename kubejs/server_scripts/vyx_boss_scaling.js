// Vyx-Craft 5-Tier Boss Difficulty Scaling (NeoForge 1.21.1 · KubeJS 7)
// L2Hostility-Compensated Effective Scaling:
//   L2Hostility applies ADD_MULTIPLIED_TOTAL on top of base attributes using:
//     HP_L2  = 1 + level * 0.018 * healthScale
//     DMG_L2 = 1 + level * 0.010 * attackScale
//   Many bosses also ship built-in L2Hostility entity configs (base 20-50, healthScale 0.5-1.0)
//   that stack with dimension base levels (Overworld 0, Twilight 18, Aether 20, Nether 22,
//   Undergarden 38, Starlight 42, Otherside 58, End 60, Space 75-100).
//
//   To prevent extreme double-scaling (e.g. 7x-9x HP End/Otherside/Space bosses), this script
//   defines the TARGET EFFECTIVE HP & DMG multipliers per tier and compensates for expected
//   L2Hostility scaling so every boss lands smoothly on Vyx-Craft's 5-tier progression curve:
//     - Tier 1 (Frontier):  ~1.20x effective HP · ~1.12x effective DMG
//     - Tier 2 (Contested): ~1.85x effective HP · ~1.45x effective DMG
//     - Tier 3 (Perilous):  ~2.75x effective HP · ~1.80x effective DMG
//     - Tier 4 (Abyssal):   ~3.85x effective HP · ~2.15x effective DMG
//     - Tier 5 (Cosmic):    ~5.00x effective HP · ~2.55x effective DMG
//     - Chaos Guardian:     ~2.50x effective HP · ~1.75x effective DMG (respects crystal/shield loop)

const VYX_L2_HP_FACTOR = 0.018
const VYX_L2_DMG_FACTOR = 0.010

// Mirrors kubejs/data/l2hostility/l2hostility_config/difficulty/*.json
const VYX_L2_DIM_BASE = {
  'minecraft:overworld': 0,
  'twilightforest:twilight_forest': 18,
  'aether:the_aether': 20,
  'minecraft:the_nether': 22,
  'undergarden:undergarden': 38,
  'eternal_starlight:starlight': 42,
  'neovitae:dungeon': 48,
  'thaumaturge:outer_lands': 52,
  'deeperdarker:otherside': 58,
  'minecraft:the_end': 60,
  'stellaris:earth_orbit': 70,
  'stellaris:moon': 75,
  'stellaris:mars_orbit': 80,
  'stellaris:mars': 85,
  'stellaris:mercury_orbit': 85,
  'stellaris:mercury': 90,
  'stellaris:venus_orbit': 90,
  'stellaris:venus': 95,
  'stellaris:jupiter': 100,
}

// Mirrors l2hostility-3.0.18.jar built-in entity configs (base level, healthScale, attackScale)
const VYX_L2_ENTITY_CFG = {
  'bosses_of_mass_destruction:void_blossom': { base: 50, hpScale: 1.0, atkScale: 1.0 },
  'bosses_of_mass_destruction:lich': { base: 50, hpScale: 1.0, atkScale: 1.0 },
  'bosses_of_mass_destruction:gauntlet': { base: 50, hpScale: 1.0, atkScale: 1.0 },
  'bosses_of_mass_destruction:obsidilith': { base: 50, hpScale: 1.0, atkScale: 1.0 },
  'cataclysm:netherite_monstrosity': { base: 50, hpScale: 0.5, atkScale: 0.8 },
  'cataclysm:ancient_remnant': { base: 50, hpScale: 0.5, atkScale: 0.8 },
  'cataclysm:maledictus': { base: 50, hpScale: 0.5, atkScale: 0.8 },
  'cataclysm:the_leviathan': { base: 50, hpScale: 0.5, atkScale: 0.8 },
  'cataclysm:scylla': { base: 50, hpScale: 0.5, atkScale: 0.8 },
  'cataclysm:the_harbinger': { base: 50, hpScale: 0.5, atkScale: 0.8 },
  'cataclysm:ignis': { base: 50, hpScale: 0.5, atkScale: 0.8 },
  'cataclysm:ender_guardian': { base: 50, hpScale: 0.5, atkScale: 0.8 },
  'twilightforest:naga': { base: 20, hpScale: 1.0, atkScale: 1.0 },
  'twilightforest:lich': { base: 30, hpScale: 1.0, atkScale: 1.0 },
  'twilightforest:minoshroom': { base: 30, hpScale: 1.0, atkScale: 1.0 },
  'twilightforest:alpha_yeti': { base: 30, hpScale: 1.0, atkScale: 1.0 },
  'twilightforest:knight_phantom': { base: 50, hpScale: 1.0, atkScale: 1.0 },
  'twilightforest:hydra': { base: 50, hpScale: 1.0, atkScale: 1.0 },
  'twilightforest:ur_ghast': { base: 50, hpScale: 1.0, atkScale: 1.0 },
  'twilightforest:snow_queen': { base: 50, hpScale: 1.0, atkScale: 1.0 },
  'minecraft:warden': { base: 20, hpScale: 1.0, atkScale: 1.0 },
  'minecraft:wither': { base: 50, hpScale: 1.0, atkScale: 1.0 },
  'minecraft:ender_dragon': { base: 50, hpScale: 1.0, atkScale: 1.0 },
}

// Target EFFECTIVE HP & DMG multipliers (post-L2Hostility) + armor tuning
const VYX_TIER_1 = { hp: 1.20, dmg: 1.12, armorMult: 1.05, armorFloor: 2, armorCap: 10 }
const VYX_TIER_2 = { hp: 1.85, dmg: 1.45, armorMult: 1.18, armorFloor: 4, armorCap: 14 }
const VYX_TIER_3 = { hp: 2.75, dmg: 1.80, armorMult: 1.25, armorFloor: 6, armorCap: 18 }
const VYX_TIER_3_SPECIAL = { hp: 1.85, dmg: 1.45, armorMult: 1.15, armorFloor: 5, armorCap: 18 }
const VYX_TIER_4 = { hp: 3.85, dmg: 2.15, armorMult: 1.32, armorFloor: 8, armorCap: 24 }
const VYX_TIER_5 = { hp: 5.00, dmg: 2.55, armorMult: 1.40, armorFloor: 10, armorCap: 28 }
const VYX_CHAOS_OVERRIDE = { hp: 2.50, dmg: 1.75, armorMult: 1.15, armorFloor: 10, armorCap: 28 }

const VYX_BOSS_TIERS = {
  // === TIER 1: Frontier & Early Overworld/Twilight/Aether Bosses ===
  'mowziesmobs:ferrous_wroughtnaut': VYX_TIER_1,
  'mowziesmobs:umvuthi': VYX_TIER_1,
  'mobs_of_mythology:automaton': VYX_TIER_1,
  'bosses_of_mass_destruction:void_blossom': VYX_TIER_1,
  'block_factorys_bosses:pirate_captain': VYX_TIER_1,
  'block_factorys_bosses:yeti': VYX_TIER_1,
  'twilightforest:naga': VYX_TIER_1,
  'twilightforest:lich': VYX_TIER_1,
  'twilightforest:minoshroom': VYX_TIER_1,
  'aether:slider': VYX_TIER_1,
  'eternal_starlight:the_gatekeeper': VYX_TIER_1,
  'legendary_monsters:cloud_golem': VYX_TIER_1,
  'legendary_monsters:skeletosaurus': VYX_TIER_1,
  'legendary_monsters:dune_sentinel': VYX_TIER_1,

  // === TIER 2: Sky, Fire, Ocean & Mid-Game Bosses ===
  'mowziesmobs:frostmaw': VYX_TIER_2,
  'mowziesmobs:sculptor': VYX_TIER_2,
  'aquamirae:captain_cornelia': VYX_TIER_2,
  'aquamirae:maze_mother': VYX_TIER_2,
  'bosses_of_mass_destruction:lich': VYX_TIER_2,
  'block_factorys_bosses:sandworm': VYX_TIER_2,
  'block_factorys_bosses:kraken': VYX_TIER_2,
  'graveyard:lich': VYX_TIER_2,
  'born_in_chaos_v1:lord_pumpkinhead': VYX_TIER_2,
  'born_in_chaos_v1:krampus': VYX_TIER_2,
  'twilightforest:knight_phantom': VYX_TIER_2,
  'twilightforest:hydra': VYX_TIER_2,
  'twilightforest:ur_ghast': VYX_TIER_2,
  'twilightforest:alpha_yeti': VYX_TIER_2,
  'twilightforest:snow_queen': VYX_TIER_2,
  'aether:valkyrie_queen': VYX_TIER_2,
  'aether:sun_spirit': VYX_TIER_2,
  'deep_aether:eots_controller': VYX_TIER_2,
  'legendary_monsters:frostbitten_golem': VYX_TIER_2,
  'legendary_monsters:overgrown_colossus': VYX_TIER_2,
  'legendary_monsters:ancient_guardian': VYX_TIER_2,
  'legendary_monsters:posessed_paladin': VYX_TIER_2,
  'legendary_monsters:warped_fungussus': VYX_TIER_2,
  'cataclysm:netherite_monstrosity': VYX_TIER_2,

  // === TIER 3: Under-Realms, Starlight & Heavy Raid Bosses ===
  'undergarden:forgotten_guardian': VYX_TIER_3,
  'eternal_starlight:starlight_golem': VYX_TIER_3,
  'eternal_starlight:lunar_monstrosity': VYX_TIER_3,
  'eternal_starlight:permafrost': VYX_TIER_3,
  'bosses_of_mass_destruction:gauntlet': VYX_TIER_3,
  'block_factorys_bosses:underworld_knight': VYX_TIER_3,
  'block_factorys_bosses:infernal_dragon': VYX_TIER_3,
  'darkdoppelganger:dark_doppelganger': VYX_TIER_3,
  'legendary_monsters:withered_abomination': VYX_TIER_3,
  'legendary_monsters:lava_eater': VYX_TIER_3,
  'legendary_monsters:shulker_mimic': VYX_TIER_3,
  'cataclysm:ancient_remnant': VYX_TIER_3,
  'cataclysm:maledictus': VYX_TIER_3,
  'cataclysm:the_leviathan': VYX_TIER_3,
  'cataclysm:scylla': VYX_TIER_3,

  // === TIER 3 SPECIAL: Pre-scaled / AI-overhauled Bosses ===
  // Wither Reincarnated overhauls minecraft:wither AI/lifesteal; I&F Dragons already scale by Stage 1-5
  'minecraft:wither': VYX_TIER_3_SPECIAL,
  'iceandfire:fire_dragon': VYX_TIER_3_SPECIAL,
  'iceandfire:ice_dragon': VYX_TIER_3_SPECIAL,
  'iceandfire:lightning_dragon': VYX_TIER_3_SPECIAL,

  // === TIER 4: Abyss, Void & Apex Calamities ===
  'minecraft:warden': VYX_TIER_4,
  'minecraft:ender_dragon': VYX_TIER_4,
  'bosses_of_mass_destruction:obsidilith': VYX_TIER_4,
  'cataclysm:the_harbinger': VYX_TIER_4,
  'legendary_monsters:the_obliterator': VYX_TIER_4,
  'legendary_monsters:endersent': VYX_TIER_4,

  // === TIER 5: Pinnacle, Space & Chaos Finale ===
  'cataclysm:ignis': VYX_TIER_5,
  'cataclysm:ender_guardian': VYX_TIER_5,
  'stellaris:cheese_boss': VYX_TIER_5,
  'draconicevolution:draconic_guardian': VYX_CHAOS_OVERRIDE,
}

EntityEvents.spawned(event => {
  try {
    let entity = event.entity
    if (!entity || !entity.isLiving()) return

    let entityId = String(entity.type)
    let cfg = VYX_BOSS_TIERS[entityId]
    if (!cfg) return

    let pdata = entity.persistentData
    if (pdata.getBoolean('vyx_scaled')) return

    let dimId = ''
    try { dimId = String(event.level.dimension) } catch (e) {}
    let dimBase = VYX_L2_DIM_BASE[dimId] || 0
    let entL2 = VYX_L2_ENTITY_CFG[entityId]
    let expectedLv = dimBase + (entL2 ? entL2.base : 0)
    let l2HpScale = entL2 ? entL2.hpScale : 1.0
    let l2AtkScale = entL2 ? entL2.atkScale : 1.0

    let expectedL2Hp = 1.0 + expectedLv * VYX_L2_HP_FACTOR * l2HpScale
    let expectedL2Dmg = 1.0 + expectedLv * VYX_L2_DMG_FACTOR * l2AtkScale

    // Compensate base multipliers so (baseMult * L2Hostility) hits our exact tier target
    let appliedHpMult = Math.max(1.0, cfg.hp / expectedL2Hp)
    let appliedDmgMult = Math.max(1.0, cfg.dmg / expectedL2Dmg)

    let hpAttr = entity.getAttribute('minecraft:generic.max_health')
    if (hpAttr && appliedHpMult > 1.001) {
      hpAttr.setBaseValue(Math.round(hpAttr.baseValue * appliedHpMult))
    }

    let dmgAttr = entity.getAttribute('minecraft:generic.attack_damage')
    if (dmgAttr && appliedDmgMult > 1.001) {
      dmgAttr.setBaseValue(Math.round(dmgAttr.baseValue * appliedDmgMult * 10.0) / 10.0)
    }

    let armorAttr = entity.getAttribute('minecraft:generic.armor')
    if (armorAttr) {
      let baseArmor = armorAttr.baseValue
      let nextArmor = baseArmor > 0
        ? Math.min(baseArmor * cfg.armorMult, cfg.armorCap)
        : cfg.armorFloor
      armorAttr.setBaseValue(nextArmor)
    }

    entity.setHealth(entity.getMaxHealth())
    pdata.putBoolean('vyx_scaled', true)
  } catch (e) {
    // Never interrupt entity spawning
  }
})
