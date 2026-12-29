// Vyx-Craft 5-Tier Ranged Weapon Damage Scaling & Arrow-Damage Bridge (NeoForge 1.21.1 · KubeJS 7)
// Keeps bows, crossbows, muskets, slingshots, potato cannons, throwing weapons, lasers,
// Silent Gear ranged gear, and tridents scaling smoothly alongside melee across Tiers 1-5.
// Also bridges apothic_attributes:arrow_damage onto non-AbstractArrow modded projectiles
// (which Apothic Attributes skips natively) without double-dipping real arrows.

let VyxAbstractArrow = null
let VyxSgGearData = null
let VyxSgGearProperties = null
try { VyxAbstractArrow = Java.loadClass('net.minecraft.world.entity.projectile.AbstractArrow') } catch (e) {}
try {
  VyxSgGearData = Java.loadClass('net.silentchaos512.gear.util.GearData')
  VyxSgGearProperties = Java.loadClass('net.silentchaos512.gear.setup.gear.GearProperties')
} catch (e) {}

const VYX_RANGED_TIER_MULT = [
  // === Tier 5 (Cosmic / Pinnacle) ===
  { match: /^draconicevolution:(draconic|chaotic)_bow$/, mult: 1.35 },
  { match: /^draconicevolution:wyvern_bow$/, mult: 1.25 },
  { match: /^l2weaponry:(eternium|ignitium)_/, mult: 1.85 },

  // === Tier 4 (Abyssal / Cataclysm / Otherside / Malignant) ===
  { match: /^cataclysm:(cursed_bow|wrath_of_the_desert|laser_gatling|wither_assault_shoulder_weapon|void_assault_shoulder_weapon|astrape|ceraunus|brontes|coral_spear|coral_bardiche)$/, mult: 1.65 },
  { match: /^deeperdarker:sonorous_staff$/, mult: 1.65 },
  { match: /^l2weaponry:(sculkium|witherite|cursium)_/, mult: 1.65 },
  { match: /^bosses_of_mass_destruction:earthdive_spear$/, mult: 1.65 },
  { match: /^malum:(sundering_anchor$|malignant_)/, mult: 1.60 },

  // === Tier 3 (Perilous / Starlight / Undergarden / Oritech / SimplyBows / Magic Ranged) ===
  { match: /^eternal_starlight:.*(bow|crossbow|boomerang|sling|spear)/, mult: 1.45 },
  { match: /^undergarden:slingshot$/, mult: 1.38 },
  { match: /^simplybows:/, mult: 1.45 },
  { match: /^oritech:portable_laser$/, mult: 1.48 },
  { match: /^mekanism:electric_bow$/, mult: 1.38 },
  { match: /^neovitae:(sentient_bow|amethyst_throwing_dagger|throwing_dagger|throwing_dagger_syringe|tipped_throwing_dagger)$/, mult: 1.40 },
  { match: /^evilcraft:(vengeance_focus|piercing_vengeance_focus|necromancer_staff|lightning_grenade)$/, mult: 1.40 },
  { match: /^malum:(mnemonic_hex_staff|erosion_scepter|totemic_staff|soul_stained_steel_scythe)$/, mult: 1.42 },
  { match: /^thaumaturge:(wand|pech_wand|grapple_gun)$/, mult: 1.35 },
  { match: /^l2weaponry:(shulkerate|ancient_metal|black_steel|cloggrum|froststeel|utherium|forgotten)_/, mult: 1.45 },
  { match: /^aquamirae:tempest_trident$/, mult: 1.45 },
  { match: /^block_factorys_bosses:kraken_trident$/, mult: 1.45 },
  { match: /^irons_spellbooks:autoloader_crossbow$/, mult: 1.38 },

  // === Tier 2 (Contested / Netherite / Twilight / Aether / Deep Aether / Muskets / Spartan / Create) ===
  { match: /^better_crossbows:netherite_crossbow$/, mult: 1.35 },
  { match: /^better_crossbows:diamond_crossbow$/, mult: 1.20 },
  { match: /^spartan_weaponry_unofficial:.*netherite/, mult: 1.38 },
  { match: /^spartan_weaponry_unofficial:.*(diamond|steel|silver|platinum|electrum|invar)/, mult: 1.22 },
  { match: /^twilightforest:(triple_bow|seeker_bow|ice_bow|ender_bow)$/, mult: 1.35 },
  { match: /^musketmod:(scoped_musket|musket_with_bayonet|musket|blunderbuss|pistol)$/, mult: 1.30 },
  { match: /^create:potato_cannon$/, mult: 1.28 },
  { match: /^aether:phoenix_bow$/, mult: 1.32 },
  { match: /^deep_aether:storm_bow$/, mult: 1.36 },
  { match: /^ars_nouveau:spell_(bow|crossbow)$/, mult: 1.32 },
  { match: /^iceandfire:(dragonbone_bow|tide_trident)$/, mult: 1.36 },
  { match: /^species:(crankbow|harpoon)$/, mult: 1.28 },
  { match: /^l2weaponry:(netherite|totemic_gold|poseidite|fiery|knightmetal|ironwood|steeleaf)_/, mult: 1.28 },
]

// Fallback projectile-entity patterns for thrown consumables/boomerangs/daggers where
// the hand slot may already be empty or switched by the time the projectile lands.
const VYX_PROJ_FALLBACK_MULT = [
  { match: /^cataclysm:/, mult: 1.45 },
  { match: /^neovitae:.*dagger/, mult: 1.40 },
  { match: /^l2weaponry:/, mult: 1.35 },
  { match: /^eternal_starlight:.*boomerang/, mult: 1.45 },
  { match: /^spartan_weaponry_unofficial:/, mult: 1.25 },
  { match: /^musketmod:bullet$/, mult: 1.30 },
  { match: /^undergarden:.*(pebble|slingshot|rotten_blisterberry)/, mult: 1.38 },
  { match: /^create:potato_projectile$/, mult: 1.28 },
]

// Pure magic spell damage sources are scaled in vyx_damage_unification.js and should
// NOT receive the non-arrow apothic_attributes:arrow_damage bridge.
function vyxIsPureSpellDamage(source) {
  try {
    let holder = source.typeHolder()
    if (holder) {
      let keyOpt = holder.unwrapKey()
      if (keyOpt && keyOpt.isPresent()) {
        let id = String(keyOpt.get().location()).toLowerCase()
        if (
          id.indexOf('irons_spellbooks:') === 0 ||
          id.indexOf('cataclysm_spellbooks:') === 0 ||
          id.indexOf('ars_nouveau:') === 0 ||
          id.indexOf('thaumaturge:') === 0 ||
          id.indexOf('malum:') === 0 ||
          id.indexOf('evilcraft:') === 0 ||
          id.indexOf('neovitae:') === 0 ||
          id === 'minecraft:magic' ||
          id === 'minecraft:indirect_magic'
        ) {
          return true
        }
      }
    }
  } catch (e) {}
  return false
}

function vyxSilentGearRangedMult(stack) {
  if (!stack || stack.isEmpty()) return 1.0
  let id = String(stack.id)
  if (!/^silentgear:(bow|crossbow|slingshot|trident|spear)$/.test(id)) return 1.0

  let stat = 0.0
  try {
    if (VyxSgGearData && VyxSgGearProperties) {
      let props = VyxSgGearData.getProperties(stack)
      if (props) {
        stat = Number(props.getNumber(VyxSgGearProperties.RANGED_DAMAGE))
        if (!stat || stat <= 0) {
          stat = Number(props.getNumber(VyxSgGearProperties.ATTACK_DAMAGE)) * 0.5
        }
      }
    }
  } catch (e) {
    stat = 2.0
  }

  if (stat >= 7.0) return 1.65
  if (stat >= 5.0) return 1.48
  if (stat >= 3.0) return 1.32
  if (stat >= 1.5) return 1.18
  return 1.08
}

function vyxRangedMult(stack) {
  if (!stack || stack.isEmpty()) return 1.0
  let itemId = String(stack.id)
  if (itemId.indexOf('silentgear:') === 0) {
    return vyxSilentGearRangedMult(stack)
  }
  for (let i = 0; i < VYX_RANGED_TIER_MULT.length; i++) {
    if (VYX_RANGED_TIER_MULT[i].match.test(itemId)) return VYX_RANGED_TIER_MULT[i].mult
  }
  return 1.0
}

function vyxProjFallbackMult(projId) {
  for (let i = 0; i < VYX_PROJ_FALLBACK_MULT.length; i++) {
    if (VYX_PROJ_FALLBACK_MULT[i].match.test(projId)) return VYX_PROJ_FALLBACK_MULT[i].mult
  }
  return 1.0
}

EntityEvents.beforeHurt(event => {
  try {
    let source = event.source
    if (!source) return
    let attacker = source.player
    if (!attacker) return
    let direct = source.immediate
    // Only scale player-fired projectiles (immediate entity != player)
    if (!direct || direct === attacker) return
    let target = event.entity
    if (!target || target.isPlayer()) return

    let mult = vyxRangedMult(attacker.mainHandItem)
    if (mult <= 1.0) mult = vyxRangedMult(attacker.offHandItem)
    if (mult <= 1.0) {
      let projId = String(direct.type)
      mult = vyxProjFallbackMult(projId)
    }

    // Bridge apothic_attributes:arrow_damage onto non-AbstractArrow modded projectiles
    // (muskets, slingshots, potato cannons, throwing daggers, Cataclysm/Oritech ranged)
    // without double-dipping real AbstractArrow projectiles or pure magic spells.
    let arrowBridgeMult = 1.0
    if (VyxAbstractArrow && !(direct instanceof VyxAbstractArrow) && !vyxIsPureSpellDamage(source)) {
      let arrowAttr = attacker.getAttribute('apothic_attributes:arrow_damage')
      if (arrowAttr) {
        let arrowVal = Number(arrowAttr.getValue())
        if (arrowVal > 1.0) {
          arrowBridgeMult = 1.0 + Math.min(arrowVal - 1.0, 1.0)
        }
      }
    }

    let totalMult = mult * arrowBridgeMult
    if (totalMult > 1.0) {
      let nextDmg = event.damage * totalMult
      if (global.vyxCapBossHit) {
        nextDmg = global.vyxCapBossHit(target, nextDmg, attacker, source)
      }
      event.setDamage(nextDmg)
    }
  } catch (e) {
    // Never interrupt entity damage ticking
  }
})
