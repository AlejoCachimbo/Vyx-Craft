// Vyx-Craft 5-Tier Boss Difficulty Scaling (NeoForge 1.21.1 · KubeJS 7)
// Tuned alongside Vyx-Craft's 5-tier weapon damage curve & L2Hostility rebalancing so
// every tier feels dramatically stronger than the last, yet every boss is realistically
// beatable with gear obtainable at that tier:
//   - Tier 1 (Frontier):  1.15x HP · 1.10x DMG (Iron/Diamond/Early Modded: ~7-10 DMG)
//   - Tier 2 (Contested): 1.55x HP · 1.30x DMG (Netherite/Twilight/Aether: ~11-16 DMG)
//   - Tier 3 (Perilous):  2.15x HP · 1.55x DMG (Undergarden/Starlight/Oritech: ~16-23 DMG)
//   - Tier 4 (Abyssal):   2.95x HP · 1.85x DMG (Otherside/Warden/Cataclysm: ~23-30 DMG)
//   - Tier 5 (Cosmic):    3.85x HP · 2.20x DMG (Ignitium/Eternium/Draconic: ~32-48+ DMG)

const VYX_TIER_1 = { hp: 1.15, dmg: 1.10, armorMult: 1.05, armorFloor: 2, armorCap: 10 }
const VYX_TIER_2 = { hp: 1.55, dmg: 1.30, armorMult: 1.18, armorFloor: 4, armorCap: 14 }
const VYX_TIER_3 = { hp: 2.15, dmg: 1.55, armorMult: 1.25, armorFloor: 6, armorCap: 18 }
const VYX_TIER_3_SPECIAL = { hp: 1.50, dmg: 1.30, armorMult: 1.15, armorFloor: 5, armorCap: 18 }
const VYX_TIER_4 = { hp: 2.95, dmg: 1.85, armorMult: 1.32, armorFloor: 8, armorCap: 24 }
const VYX_TIER_5 = { hp: 3.85, dmg: 2.20, armorMult: 1.40, armorFloor: 10, armorCap: 28 }
const VYX_CHAOS_OVERRIDE = { hp: 1.45, dmg: 1.25, armorMult: 1.15, armorFloor: 10, armorCap: 28 }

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

  // === TIER 5: Pinnacle & Chaos Finale ===
  'cataclysm:ignis': VYX_TIER_5,
  'cataclysm:ender_guardian': VYX_TIER_5,
  'draconicevolution:draconic_guardian': VYX_CHAOS_OVERRIDE,
}

EntityEvents.spawned(event => {
  let entity = event.entity
  if (!entity || !entity.isLiving()) return

  let cfg = VYX_BOSS_TIERS[entity.type]
  if (!cfg) return

  let pdata = entity.persistentData
  if (pdata.getBoolean('vyx_scaled')) return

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
    let baseArmor = armorAttr.baseValue
    let nextArmor = baseArmor > 0
      ? Math.min(baseArmor * cfg.armorMult, cfg.armorCap)
      : cfg.armorFloor
    armorAttr.setBaseValue(nextArmor)
  }

  entity.setHealth(entity.getMaxHealth())
  pdata.putBoolean('vyx_scaled', true)
})
