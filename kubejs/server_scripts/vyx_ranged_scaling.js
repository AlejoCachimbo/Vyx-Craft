// Vyx-Craft 5-Tier Ranged Weapon Damage Scaling (NeoForge 1.21.1 · KubeJS 7)
// Keeps bows, crossbows, muskets, throwing weapons, and tridents scaling smoothly
// alongside melee weapons across Tiers 1-5 so archers & gunslingers remain competitive
// all the way through Cataclysm, The Otherside, Space, and the Chaos Guardian.

const VYX_RANGED_TIER_MULT = [
  // Tier 5 (Cosmic / Pinnacle)
  { match: /^draconicevolution:(draconic|chaotic)_bow$/, mult: 1.35 },
  { match: /^draconicevolution:wyvern_bow$/, mult: 1.25 },
  { match: /^l2weaponry:(eternium|ignitium)_/, mult: 1.85 },

  // Tier 4 (Abyssal / Cataclysm / Otherside)
  { match: /^cataclysm:(cursed_bow|wrath_of_the_desert|laser_gatling|wither_assault|void_assault|astrape)/, mult: 1.65 },
  { match: /^l2weaponry:(sculkium|witherite|cursium)_/, mult: 1.65 },
  { match: /^bosses_of_mass_destruction:earthdive_spear$/, mult: 1.65 },

  // Tier 3 (Perilous / Starlight / Undergarden / Mid Bosses)
  { match: /^eternal_starlight:.*(bow|crossbow|boomerang|sling)/, mult: 1.45 },
  { match: /^undergarden:slingshot$/, mult: 1.35 },
  { match: /^simplybows:/, mult: 1.40 },
  { match: /^l2weaponry:(shulkerate|ancient_metal|black_steel)_/, mult: 1.45 },
  { match: /^aquamirae:tempest_trident$/, mult: 1.45 },
  { match: /^block_factorys_bosses:kraken_trident$/, mult: 1.45 },

  // Tier 2 (Contested / Netherite / Aether / Deep Aether / Muskets / Spartan)
  { match: /^better_crossbows:netherite_crossbow$/, mult: 1.35 },
  { match: /^better_crossbows:diamond_crossbow$/, mult: 1.20 },
  { match: /^spartan_weaponry_unofficial:netherite_/, mult: 1.35 },
  { match: /^spartan_weaponry_unofficial:(diamond|steel|silver|platinum|electrum|invar)_/, mult: 1.18 },
  { match: /^musketmod:(scoped_musket|musket_with_bayonet|musket|blunderbuss|pistol)$/, mult: 1.28 },
  { match: /^aether:phoenix_bow$/, mult: 1.30 },
  { match: /^deep_aether:storm_bow$/, mult: 1.35 },
  { match: /^ars_nouveau:spell_(bow|crossbow)$/, mult: 1.28 },
  { match: /^iceandfire:(dragonbone_bow|tide_trident)$/, mult: 1.35 },
  { match: /^species:(crankbow|harpoon)$/, mult: 1.25 },
  { match: /^l2weaponry:(netherite|totemic_gold|poseidite|fiery|knightmetal)_/, mult: 1.28 },
]

function vyxRangedMult(itemId) {
  for (let i = 0; i < VYX_RANGED_TIER_MULT.length; i++) {
    if (VYX_RANGED_TIER_MULT[i].match.test(itemId)) return VYX_RANGED_TIER_MULT[i].mult
  }
  return 1.0
}

NativeEvents.onEvent('net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent', event => {
  let source = event.getSource()
  if (!source) return
  let attacker = source.getEntity()
  let direct = source.getDirectEntity()
  // Only scale player-fired projectiles (direct entity != attacker)
  if (!attacker || !direct || attacker === direct || !attacker.isPlayer()) return
  let target = event.getEntity()
  if (!target || target.isPlayer()) return

  let mainId = String(attacker.mainHandItem.id)
  let offId = String(attacker.offHandItem.id)
  let mult = vyxRangedMult(mainId)
  if (mult <= 1.0) mult = vyxRangedMult(offId)
  if (mult > 1.0) {
    event.setAmount(event.getAmount() * mult)
  }
})
