// Vyx-Craft 5-Tier Ranged Weapon Damage Scaling & Arrow-Damage Bridge (NeoForge 1.21.1 · KubeJS 7)
// Registers into global.vyxCombatHooks.rangedBonus so it runs inside the single
// beforeHurt pipeline in vyx_damage_unification.js (before boss hit cap and overflow divisor).

let VyxAbstractArrow = null
let VyxSgGearData = null
let VyxSgGearProperties = null
try { VyxAbstractArrow = Java.loadClass('net.minecraft.world.entity.projectile.AbstractArrow') } catch (e) {
  console.error('[Vyx RangedScaling] AbstractArrow unavailable: ' + e)
}
try {
  VyxSgGearData = Java.loadClass('net.silentchaos512.gear.util.GearData')
  VyxSgGearProperties = Java.loadClass('net.silentchaos512.gear.setup.gear.GearProperties')
} catch (e) {
  console.error('[Vyx RangedScaling] SilentGear classes unavailable: ' + e)
}

let vyxRangedLogOnce = false
function vyxRangedErr(msg, e) {
  if (!vyxRangedLogOnce) {
    vyxRangedLogOnce = true
    console.error('[Vyx RangedScaling] ' + msg + ': ' + e)
  }
}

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
  { match: /^l2weaponry:(abyss_shock|barbaric_hallow|poseidon_madness|void_escape|shadow_hunter)$/, mult: 1.60 },
  { match: /^l2complements:sonic_shooter$/, mult: 1.60 },

  // === Tier 3 (Perilous / Starlight / Undergarden / Oritech / SimplyBows / Magic Ranged) ===
  { match: /^eternal_starlight:.*(bow|crossbow|boomerang|sling|spear)/, mult: 1.45 },
  { match: /^undergarden:slingshot$/, mult: 1.38 },
  { match: /^eternal_starlight:seeds_launcher$/, mult: 1.45 },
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
  { match: /^immersiveengineering:railgun$/, mult: 1.45 },
  { match: /^ae2:matter_cannon$/, mult: 1.40 },
  { match: /^legendary_monsters:(chorus_cannon|sand_cannon|resurrected_javelin)$/, mult: 1.40 },

  // === Tier 2 (Contested / Netherite / Twilight / Aether / Deep Aether / Muskets / Spartan / Create) ===
  { match: /^better_crossbows:netherite_crossbow$/, mult: 1.35 },
  { match: /^better_crossbows:diamond_crossbow$/, mult: 1.20 },
  { match: /^spartan_weaponry_unofficial:.*netherite/, mult: 1.38 },
  { match: /^spartan_weaponry_unofficial:.*(diamond|steel|silver|platinum|electrum|invar)/, mult: 1.22 },
  { match: /^twilightforest:(triple_bow|seeker_bow|ice_bow|ender_bow)$/, mult: 1.35 },
  { match: /^musketmod:(scoped_musket|musket_with_scope|musket_with_bayonet|musket|blunderbuss|pistol)$/, mult: 1.30 },
  { match: /^immersiveengineering:revolver$/, mult: 1.30 },
  { match: /^vampirism:enhanced_(tech_|double_)?crossbow$/, mult: 1.28 },
  { match: /^vampirism:basic_(tech_|double_)?crossbow$/, mult: 1.15 },
  { match: /^create:potato_cannon$/, mult: 1.28 },
  { match: /^aether:phoenix_bow$/, mult: 1.32 },
  { match: /^deep_aether:storm_bow$/, mult: 1.36 },
  { match: /^ars_nouveau:spell_(bow|crossbow)$/, mult: 1.32 },
  { match: /^iceandfire:(dragonbone_bow|tide_trident)$/, mult: 1.36 },
  { match: /^species:(crankbow|harpoon)$/, mult: 1.28 },
  { match: /^goety:hunters_bow$/, mult: 1.28 },
  { match: /^hexalia:thornbow$/, mult: 1.28 },
  { match: /^twilightdelight:antler_bow$/, mult: 1.32 },
  { match: /^born_in_chaos_v1:pumpkinhandgun$/, mult: 1.28 },
  { match: /^deep_aether:afterburner$/, mult: 1.30 },
  { match: /^simplyswords:dawnquiver$/, mult: 1.32 },
  { match: /^l2weaponry:(netherite|totemic_gold|poseidite|fiery|knightmetal|ironwood|steeleaf)_/, mult: 1.28 },
]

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

function vyxIsPureSpellDamage(source) {
  let id = global.vyxGetDamageTypeId(source)
  if (!id) return false
  return (
    id.indexOf('irons_spellbooks:') === 0 ||
    id.indexOf('cataclysm_spellbooks:') === 0 ||
    id.indexOf('ars_nouveau:') === 0 ||
    id.indexOf('thaumaturge:') === 0 ||
    id.indexOf('malum:') === 0 ||
    id.indexOf('evilcraft:') === 0 ||
    id.indexOf('neovitae:') === 0 ||
    id.indexOf('goety:') === 0 ||
    id.indexOf('astralsorcery:') === 0 ||
    id.indexOf('hexerei:') === 0 ||
    id.indexOf('spell_power:') === 0 ||
    id === 'cataclysm:flame_strike' || id === 'cataclysm:lightning' || id === 'cataclysm:storm_bringer' ||
    id === 'cataclysm:abyssal_burn' || id.indexOf('cataclysm:maledictio') === 0 ||
    id.indexOf('iceandfire:dragon_') === 0 ||
    id === 'minecraft:fireball' || id === 'minecraft:unattributed_fireball' || id === 'minecraft:wither_skull' ||
    id.indexOf('aces_spell_utils:') === 0 ||
    id.indexOf('farmers_spell:') === 0 ||
    id.indexOf('apothic_attributes:') === 0 ||
    id === 'apotheosis:psychic' ||
    id === 'apothic_enchanting:corrupted' ||
    id === 'vampirism:holy_water' ||
    id === 'divinerpg:arcana' ||
    id === 'minecraft:magic' ||
    id === 'minecraft:indirect_magic'
  )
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
    vyxRangedErr('silentGear', e)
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

global.vyxCombatHooks.rangedBonus = function (target, source, attacker, dmg) {
  try {
    let direct = source.immediate
    if (!direct || direct === attacker) return dmg

    let pureSpell = vyxIsPureSpellDamage(source)
    let isArrow = !!(VyxAbstractArrow && direct instanceof VyxAbstractArrow)

    // Arrows, bolts and thrown tridents remember the weapon that fired them. Use it, so swapping the hotbar
    // while the shot is in the air changes nothing. Other projectiles only leave us the hands.
    let firedFrom = isArrow ? direct.getWeaponItem() : null
    let hasFiredFrom = !!firedFrom && !firedFrom.isEmpty()
    let matchedStack = hasFiredFrom ? firedFrom : attacker.mainHandItem
    let mult = vyxRangedMult(matchedStack)
    if (mult <= 1.0 && !hasFiredFrom) {
      matchedStack = attacker.offHandItem
      mult = vyxRangedMult(matchedStack)
    }

    // A bow in hand must not multiply a spell cast from the off hand. Spell-launcher items
    // (staffs, wands, scepters) in the tier table keep their scaling on their own projectiles.
    if (pureSpell && !isArrow && mult > 1.0) {
      let matchedId = matchedStack && !matchedStack.isEmpty() ? String(matchedStack.id) : ''
      if (!/staff|scepter|wand|rod/.test(matchedId)) mult = 1.0
    }

    if (mult <= 1.0 && !(pureSpell && !isArrow)) {
      let projId = String(direct.type)
      mult = vyxProjFallbackMult(projId)
    }

    let arrowBridgeMult = 1.0
    if (VyxAbstractArrow && !isArrow && !pureSpell) {
      let arrowAttr = attacker.getAttribute('apothic_attributes:arrow_damage')
      if (arrowAttr) {
        let arrowVal = Number(arrowAttr.getValue())
        if (isFinite(arrowVal) && arrowVal > 1.0) {
          arrowBridgeMult = 1.0 + Math.min(arrowVal - 1.0, 1.0)
        }
      }
    }

    let totalMult = mult * arrowBridgeMult
    if (!isFinite(totalMult) || totalMult <= 1.0) return dmg
    let scaled = dmg * totalMult
    return isFinite(scaled) ? scaled : dmg
  } catch (e) {
    vyxRangedErr('rangedBonus', e)
    return dmg
  }
}
