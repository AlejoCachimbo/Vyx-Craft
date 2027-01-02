// Vyx-Craft 5-Tier Weapon Damage & Enchantability Curve (NeoForge 1.21.1 · KubeJS 7)
//
// Every melee weapon with a tier ends up inside that tier's damage-per-second band, whatever mod it is from.
// The rule's multiplier runs first, then the band lifts weak weapons and trims overpowered ones. Damage is
// changed, never speed, so daggers stay fast and hammers stay heavy. (T1 is everything without a rule.)
//
//   Tier                                   sword-type DPS     slow weapons (under 1.2 swings/s)   biggest base hit
//   1   Frontier   (diamond sword)         about 11           about 9                             -
//   1.5 Alloys     (steel, silver, osmium) 11.5 - 16.9        9.7 - 15.1                          17
//   2   Contested  (netherite, Twilight)   13.6 - 20.0        11.5 - 17.9                         20
//   3   Perilous   (Undergarden, Starlight)17.9 - 26.3        15.1 - 23.5                         26
//   4   Abyssal    (Otherside, Cataclysm)  23.0 - 33.8        19.4 - 30.2                         34
//   5   Cosmic     (Ignitium, Eternium)    28.9 - 42.5        24.5 - 38.1                         42
//
// Staffs, wands, tools and knives are not lifted: their power is in spells or mining.
// Vethea gear (DivineRPG) keeps its own numbers: you enter Vethea without your items and start over there.
//
// Audited against installed JARs:
//   - Enderscape 1.0.9, CreateAddition 1.7.2, Corail Tombstone 9.5.6 contain no melee weapons.
//   - Silent Gear weapons use dynamic material damage (mult 1.0), receiving minEnch 15 only.

const VyxItemAttrEvent = Java.loadClass('net.neoforged.neoforge.event.ItemAttributeModifierEvent')
const VyxBalanceAttrs = Java.loadClass('net.minecraft.world.entity.ai.attributes.Attributes')
const VyxBalanceItem = Java.loadClass('net.minecraft.world.item.Item')
const VyxBalanceAttrMod = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier')
const VyxBalanceAttrOp = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier$Operation')
const VyxBalanceSlotGroup = Java.loadClass('net.minecraft.world.entity.EquipmentSlotGroup')

const VYX_TIER_DPS = { 1.5: 13.5, 2: 16, 3: 21, 4: 27, 5: 34 }
const VYX_TIER_MAX_HIT = { 1.5: 17, 2: 20, 3: 26, 4: 34, 5: 42 }
const VYX_NOT_LIFTED = /staff|wand|scepter|cane$|lightning_rod|brazier|gospel|pickaxe|shovel|shifter|_hoe|hoe_|paxel|knife|shickaxe|drill|disassembler|meka_tool|flesh|branches|glass_/

const VYX_WEAPON_RULES = [
  // === TIER 5: Cosmic & Pinnacle Weapons (~30-45+ DMG) ===
  { tier: 5, match: /^cataclysm:the_incinerator$/, mult: 1.75, cap: 38.0, minEnch: 22 },
  { tier: 5, match: /^simplycataclysm:ignitium_/, mult: 2.35, cap: 38.0, minEnch: 22 },
  { tier: 5, match: /^l2weaponry:(eternium|ignitium)_/, mult: 2.35, cap: 38.0, minEnch: 22 },
  { tier: 5, match: /^draconicevolution:(draconic|chaotic|wyvern)_(sword|axe|staff|pickaxe|shovel|hoe)$/, mult: 1.15, cap: 60.0, minEnch: 25 },
  { tier: 5, match: /^divinerpg:halite_blade$/, mult: 0.85, cap: 29.0, minEnch: 20 },
  { tier: 5, match: /^l2complements:eternium_/, mult: 2.35, cap: 38.0, minEnch: 22 },
  { match: /^divinerpg:(karos_rockmaul|everlight|everbright|arksiane_(hammer|backsword|claw))$/, mult: 1.0, cap: 40.0, minEnch: 22, allowNerf: true },

  // === TIER 4: Abyssal, Otherside & Cataclysm Apex (~23-30 DMG) ===
  { tier: 4, match: /^deeperdarker:(warden|resonarium)_/, mult: 1.80, cap: 29.0, minEnch: 20 },
  { tier: 4, match: /^cataclysm:(soul_render|ceraunus|infernal_forge|void_forge|brontes|gauntlet_of_|meat_shredder|the_annihilator|the_immolator|tidal_claws|astrape|ancient_spear|wrath_of_the_desert|coral_bardiche|coral_spear|chitin_claw|zweiender)/, mult: 1.65, cap: 30.0, minEnch: 20 },
  { tier: 4, match: /^cataclysm_spellbooks:/, mult: 1.65, cap: 28.0, minEnch: 20 },
  { tier: 4, match: /^simplycataclysm:(witherite|cursium)_/, mult: 1.75, cap: 29.0, minEnch: 20 },
  { tier: 4, match: /^l2weaponry:(sculkium|witherite|cursium)_/, mult: 1.75, cap: 29.0, minEnch: 20 },
  { tier: 4, match: /^l2weaponry:(abyss_|axe_of_|dogmatic_|hammer_of_|haunting_|spear_of_|barbaric_|blade_of_|chevalier|claw_of_|shadow_|storm_|void_|ancient_traveller|poseidon_madness|soul_harvester|vampire_desire)/, mult: 1.70, cap: 30.0, minEnch: 20 },
  { tier: 4, match: /^malum:(malignant_|sundering_anchor$|edge_of_deliverance$)/, mult: 1.75, cap: 28.0, minEnch: 20 },
  { tier: 4, match: /^bosses_of_mass_destruction:earthdive_spear$/, mult: 1.75, cap: 28.0, minEnch: 18 },
  { tier: 4, match: /^forbidden_arcanus:draco_arcanus_/, mult: 1.65, cap: 27.0, minEnch: 20 },
  { tier: 4, match: /^mekanism:meka_tool$/, mult: 1.50, cap: 30.0, minEnch: 20 },
  { tier: 4, match: /^simplyswords:(awakened_lichblade|caelestis|the_devourer|ionbound_stormscale|harbinger|enigma|riftmane|dreadtide|dreadwhisper|wraithmaw)$/, mult: 1.55, cap: 26.0, minEnch: 20 },
  { tier: 4, match: /^goety:blade_of_ender$/, mult: 2.75, cap: 25.0, minEnch: 20 },
  { tier: 4, match: /^divinerpg:(mortum_(axe|blade)|skythern_(axe|blade))$/, mult: 0.85, cap: 29.0, minEnch: 20 },
  { tier: 4, match: /^divinerpg:apalachia_(axe|blade)$/, mult: 1.0, cap: 29.0, minEnch: 18 },
  { match: /^divinerpg:(heliosis|karos)_(hammer|backsword|claw)$/, mult: 1.0, cap: 29.0, minEnch: 18, allowNerf: true },
  { tier: 4, match: /^l2complements:sculkium_/, mult: 1.75, cap: 29.0, minEnch: 20 },

  // === TIER 4: Ice & Fire Dragonsteel (stage 4-5 dragons) ===
  { tier: 4, match: /^iceandfire:dragonsteel_/, mult: 0.85, allowNerf: true, cap: 28.0, minEnch: 20 },
  { tier: 4, match: /^l2weaponry:(fire|ice|lightning)_dragonsteel_/, mult: 0.85, allowNerf: true, cap: 28.0, minEnch: 20 },

  // === TIER 3: Perilous — Undergarden, Starlight, Oritech, Malum, Mid Bosses (~16-23 DMG) ===
  { tier: 3, match: /^undergarden:(cloggrum|froststeel|utherium|forgotten)_/, mult: 1.50, cap: 22.0, minEnch: 16 },
  { tier: 3, match: /^l2weaponry:(cloggrum|froststeel|utherium|forgotten)_/, mult: 1.50, cap: 22.0, minEnch: 16 },
  { tier: 3, match: /^eternal_starlight:/, mult: 1.50, cap: 23.0, minEnch: 16 },
  { tier: 3, match: /^oritech:(chainsaw|promethium_|electric_mace|hand_drill)/, mult: 1.50, cap: 23.0, minEnch: 18 },
  { tier: 3, match: /^malum:(soul_stained_|tyrving|weight_of_worlds|crude_scythe|spellweaving_|mnemonic_hex_staff|erosion_scepter|totemic_staff)/, mult: 1.45, cap: 22.0, minEnch: 16 },
  { tier: 3, match: /^occultism:iesnium_/, mult: 1.45, cap: 21.0, minEnch: 18 },
  { tier: 3, match: /^forbidden_arcanus:reinforced_deorum_/, mult: 1.45, cap: 21.0, minEnch: 18 },
  { tier: 3, match: /^thaumaturge:(void_|primal_crusher|elemental_|crimson_blade$)/, mult: 1.50, cap: 22.0, minEnch: 18 },
  { tier: 3, match: /^legendary_monsters:/, mult: 1.45, cap: 23.0, minEnch: 16 },
  { tier: 3, match: /^block_factorys_bosses:/, mult: 1.45, cap: 23.0, minEnch: 16 },
  { tier: 3, match: /^cataclysm:black_steel_/, mult: 1.50, cap: 22.0, minEnch: 16 },
  { tier: 3, match: /^simplycataclysm:(ancient_metal|black_steel)_/, mult: 1.50, cap: 22.0, minEnch: 16 },
  { tier: 3, match: /^l2weaponry:(shulkerate|ancient_metal|black_steel)_/, mult: 1.50, cap: 22.0, minEnch: 16 },
  { tier: 3, match: /^evilcraft:(mace_of_|spikey_claws|vengeance_|vein_sword$|necromancer_staff$)/, mult: 1.45, cap: 22.0, minEnch: 16 },
  { tier: 3, match: /^neovitae:(sentient_|lex_vitae$)/, mult: 1.45, cap: 22.0, minEnch: 18 },
  { tier: 3, match: /^mekanism:atomic_disassembler$/, mult: 1.25, cap: 23.0, minEnch: 18 },
  { tier: 3, match: /^mekanismtools:(refined_obsidian|refined_glowstone)_/, mult: 1.45, cap: 22.0, minEnch: 18 },
  { tier: 3, match: /^irons_spellbooks:(hellrazor|keeper_flamberge|legionnaire_flamberge|misery|spellbreaker|boreal_blade|twilight_gale|decrepit_scythe|pyrium_staff|improved_blood_staff|staff_of_the_nines)$/, mult: 1.45, cap: 22.0, minEnch: 20 },
  { tier: 3, match: /^goety:(death_scythe|bonehead_hammer|abyss_staff|stormlander|philosophers_mace|fell_blade|frozen_blade)$/, mult: 1.85, cap: 21.0, minEnch: 18 },
  { tier: 3, match: /^vampirism:(hunter_axe|heart_striker|heart_seeker)_ultimate$/, mult: 1.55, cap: 21.0, minEnch: 18 },
  { tier: 3, match: /^astralsorcery:iridescent_crystal_(sword|axe|pickaxe|shovel)$/, mult: 1.50, cap: 22.0, minEnch: 20 },
  { tier: 3, match: /^divinerpg:(wildwood_(axe|blade)|eden_(axe|blade)|livicia_sword)$/, mult: 1.0, cap: 22.0, minEnch: 16 },
  { match: /^divinerpg:quadrotic_(hammer|backsword|claw)$/, mult: 1.0, cap: 22.0, minEnch: 16, allowNerf: true },
  { tier: 3, match: /^l2complements:shulkerate_/, mult: 1.50, cap: 22.0, minEnch: 16 },
  { tier: 3, match: /^goetydelight:(false_proverbs|apocalyptium_knife)$/, mult: 1.0, cap: 22.0, minEnch: 16 },
  { tier: 3, match: /^twilightforest:giant_sword$/, mult: 1.0, cap: 22.0, minEnch: 16 },
  { tier: 3, match: /^divinerpg:(arcanite_blade|arcanium_saber|storm_sword)$/, mult: 2.0, cap: 18.0, minEnch: 18 },

  // === TIER 2: Contested — Netherite, Twilight, Aether, Deep Aether, Born in Chaos, Dragonbone (~10-16 DMG) ===
  { tier: 2, match: /^minecraft:netherite_(sword|axe|pickaxe|shovel|hoe)$/, mult: 1.25, cap: 15.0, minEnch: 15 },
  { tier: 2, match: /^simplyswords:(netherite|runic)_/, mult: 1.25, cap: 17.0, minEnch: 16 },
  { tier: 2, match: /^simplyswords:(arcanethyst|awakening|bloodwake|bramblethorn|brimstone|chompolotl|dawnquiver|decaying_relic|dormant_relic|emberblade|emberlash|flamewind|frostfall|gloampiercer|hearthflame|hiveheart|icewhisper|livyatan|magiblade|magic_estoc|magiscythe|magispear|mjolnir|molten_edge|ribboncleaver|righteous_relic|shadowsting|slumbering_lichblade|soulkeeper|soulpyre|soulrender|soulstalker|soulstealer|stars_edge|stormbringer|storms_edge|stormscale|sunfire|tainted_relic|tempest|thunderbrand|toxic_longsword|twilight|twisted_blade|waking_lichblade|watcher_claymore|watching_warglaive|waxweaver|whisperwind|wickpiercer|wraithfang)/, mult: 1.35, cap: 19.0, minEnch: 18 },
  { tier: 2, match: /^spartan_weaponry_unofficial:(netherite_|(boomerang|javelin|tomahawk|throwing_knife)_netherite$)/, mult: 1.25, cap: 17.0, minEnch: 15 },
  { tier: 1.5, match: /^spartan_weaponry_unofficial:((steel|silver|platinum|electrum|invar)_|(boomerang|javelin|tomahawk|throwing_knife)_(diamond|steel|silver|platinum|electrum|invar)$)/, mult: 1.15, cap: 14.0, minEnch: 14 },
  { tier: 1.5, match: /^(l2weaponry|twilightforest):(ironwood|steeleaf)_/, mult: 1.15, cap: 14.0, minEnch: 16 },
  { tier: 2, match: /^l2weaponry:(netherite|totemic_gold|poseidite|fiery|knightmetal)_/, mult: 1.25, cap: 16.0, minEnch: 16 },
  { tier: 2, match: /^twilightforest:(fiery|knightmetal|ice|glass|giant|diamond_minotaur|gold_minotaur)_/, mult: 1.25, cap: 16.0, minEnch: 16 },
  { tier: 2, match: /^aether:(gravitite|valkyrie|phoenix|neptune|vampire|flaming|holy|lightning|pig_slayer|hammer_of_kingbdogz)/, mult: 1.25, cap: 16.0, minEnch: 16 },
  { tier: 2, match: /^deep_aether:(skyjade|stratus|storm|blade_of_luck)/, mult: 1.28, cap: 17.0, minEnch: 16 },
  { tier: 2, match: /^born_in_chaos_v1:/, mult: 1.25, cap: 18.0, minEnch: 15 },
  { tier: 2, match: /^mowziesmobs:/, mult: 1.25, cap: 17.0, minEnch: 15 },
  { tier: 2, match: /^aquamirae:/, mult: 1.25, cap: 17.0, minEnch: 15 },
  { tier: 2, match: /^iceandfire:(dragonbone|silver|myrmex|tide|dread|ghost|hippogryph|stymphalian|troll_weapon)/, mult: 1.25, cap: 18.0, minEnch: 16 },
  { tier: 2, match: /^irons_spellbooks:/, mult: 1.25, cap: 17.0, minEnch: 18 },
  { tier: 2, match: /^ars_nouveau:(enchanters_sword|enchanters_gauntlet|wand)$/, mult: 1.35, cap: 18.0, minEnch: 20 },
  { tier: 1.5, match: /^thaumaturge:thaumium_/, mult: 1.22, cap: 15.0, minEnch: 18 },
  { tier: 1.5, match: /^mekanismtools:(osmium|steel|bronze)_/, mult: 1.22, cap: 16.0, minEnch: 15 },
  { tier: 1.5, match: /^stellaris:steel_(sword|axe|pickaxe|shovel|hoe)$/, mult: 1.20, cap: 15.0, minEnch: 15 },
  { tier: 1.5, match: /^immersiveengineering:(sword|axe|pickaxe|shovel|hoe)_steel$/, mult: 1.20, cap: 15.0, minEnch: 15 },
  { tier: 1.5, match: /^create_sa:(rose_quartz|blazing)_(sword|axe|cleaver|pickaxe|shovel)$/, mult: 1.20, cap: 14.0, minEnch: 15 },
  { tier: 2, match: /^goety:(dark_scythe|dark_metal_scythe|dark_sword|dark_axe|rampaging_axe|great_hammer|diamond_ice_axe|reinforced_ice_axe)$/, mult: 1.35, cap: 16.0, minEnch: 16 },
  { tier: 2, match: /^vampirism:(hunter_axe|heart_striker|heart_seeker)_enhanced$/, mult: 1.25, cap: 16.0, minEnch: 15 },
  { tier: 2, match: /^astralsorcery:crystal_(sword|axe|pickaxe|shovel)$/, mult: 1.35, cap: 18.0, minEnch: 18 },
  { tier: 2, match: /^divinerpg:(icicle_dagger|snowslash)$/, mult: 0.75, cap: 15.0, minEnch: 15 },
  { tier: 2, match: /^divinerpg:(((red_|yellow_|green_|blue_|black_|gray_)?(ender|divine)_sword)|divine_axe|enderice|icine_sword|sandslash|shadow_saber|glacial_blade|flaming_fury|(bedrock|frozen|fury|corrupted)_maul|bedrock_(sword|axe)|death_bringer|(frostking|glacier|soulfire)_sword|corrupted_axe)$/, mult: 1.0, cap: 20.0, minEnch: 15 },
  { tier: 2, match: /^l2complements:(totemic_gold|poseidite)_/, mult: 1.25, cap: 16.0, minEnch: 16 },
  { tier: 2, match: /^cataclysm:(athame|khopesh)$/, mult: 1.25, cap: 16.0, minEnch: 15 },
  { tier: 2, match: /^species:spectralibur$/, mult: 1.0, cap: 16.0, minEnch: 15 },
  { tier: 2, match: /^musketmod:musket_with_bayonet$/, mult: 1.20, cap: 13.0, minEnch: 14 },

  // === SILENT GEAR: Keep dynamic material damage, ensure healthy base enchantability ===
  { match: /^silentgear:(sword|katana|machete|spear|trident|mace|knife|dagger|axe|hammer|bow|crossbow|slingshot|paxel|pickaxe|shovel|hoe|sickle|saw|mattock|prospector_hammer|excavator)$/, mult: 1.0, cap: 100.0, minEnch: 15 },
]

function vyxFindWeaponRule(id) {
  for (let i = 0; i < VYX_WEAPON_RULES.length; i++) {
    if (VYX_WEAPON_RULES[i].match.test(id)) return VYX_WEAPON_RULES[i]
  }
  return null
}

// rule: the weapon's rule. base: attack damage modifier (without the player's own 1). speed: swings per second.
// magic: extra magic damage the weapon deals on every hit. Returns the new attack damage modifier.
function vyxTierDamage(id, rule, base, speed, magic) {
  if (!isFinite(base)) return base
  if (!isFinite(speed) || speed <= 0) speed = 1.6
  if (!isFinite(magic) || magic < 0) magic = 0
  let dmg = base
  if (rule.mult !== 1.0 || rule.allowNerf) {
    let scaled = Math.min(base * rule.mult, rule.cap)
    if (rule.allowNerf || rule.mult < 1.0 || scaled > base) dmg = scaled
  }
  if (rule.tier && base < 100) {
    let ref = VYX_TIER_DPS[rule.tier]
    let slow = speed < 1.2
    let swings = Math.max(speed, 0.4)
    let lo = Math.min(ref * (slow ? 0.72 : 0.85) / swings, VYX_TIER_MAX_HIT[rule.tier]) - 1.0 - magic
    let hi = Math.min(ref * (slow ? 1.12 : 1.25) / swings, VYX_TIER_MAX_HIT[rule.tier]) - 1.0 - magic
    if (dmg > hi) dmg = hi
    if (dmg < lo && !VYX_NOT_LIFTED.test(id)) dmg = lo
  }
  let rounded = Math.max(1.0, Math.round(dmg * 2.0) / 2.0)
  return isFinite(rounded) ? rounded : Math.max(1.0, base)
}

// Reads damage, swings per second and extra magic damage from a list of attribute modifiers.
function vyxReadWeapon(list) {
  let base = -1.0, add = 4.0, mulBase = 1.0, mulTotal = 1.0, magic = 0.0
  for (let i = 0; i < list.size(); i++) {
    let entry = list.get(i)
    let attr = entry.attribute()
    let mod = entry.modifier()
    let amount = Number(mod.amount())
    if (mod.id().equals(VyxBalanceItem.BASE_ATTACK_DAMAGE_ID)) {
      base = amount
    } else if (attr.equals(VyxBalanceAttrs.ATTACK_SPEED)) {
      let op = String(mod.operation())
      if (op === 'ADD_VALUE') add += amount
      else if (op === 'ADD_MULTIPLIED_BASE') mulBase += amount
      else mulTotal *= 1.0 + amount
    } else if (String(attr.getRegisteredName()) === 'lodestone:magic_damage') {
      magic += amount
    }
  }
  return { base: base, speed: add * mulBase * mulTotal, magic: magic }
}

// Damage already set below. Goety overwrites it for most of its weapons, but not for all of them.
const vyxGoetyDone = {}

// Warn, never error: KubeJS refuses to start the game when a startup script logs an error.
// First occurrence per site only, with the item id: a silent skip here hid whole weapon families.
let vyxBalErrSeen = {}
function vyxBalErr(site, id, e) {
  if (vyxBalErrSeen[site]) return
  vyxBalErrSeen[site] = true
  console.warn('[Vyx CombatBalance] ' + site + ' ' + id + ': ' + e)
}

ItemEvents.modification(event => {
  let seen = {}
  for (let i = 0; i < VYX_WEAPON_RULES.length; i++) {
    let rule = VYX_WEAPON_RULES[i]
    event.modify(rule.match, item => {
      let id = String(item.item())
      if (seen[id]) return
      seen[id] = true

      if (rule.tier || rule.mult !== 1.0 || rule.allowNerf) {
        try {
          let w = vyxReadWeapon(item.getAttributeModifiers().modifiers())
          if (w.base >= 2.0) {
            let dmg = vyxTierDamage(id, rule, w.base, w.speed, w.magic)
            if (Math.abs(dmg - w.base) >= 0.01) {
              item.setBaseAttackDamage(dmg)
              vyxGoetyDone[id] = dmg
            }
          }
        } catch (e) {
          vyxBalErr('weaponDamage', id, e)
        }
      }

      // Ensure tiered weapons/tools have non-zero enchantability for the Enchanting Table
      try {
        // setTier also resets durability to the tier's own value, which halves paxels. Put it back.
        let durability = Number(item.item().getDefaultInstance().getMaxDamage())
        item.setTier(tier => {
          if (tier.enchantmentValue < rule.minEnch) {
            tier.setEnchantmentValue(rule.minEnch)
          }
        })
        if (durability > 0) item.setMaxDamage(durability)
      } catch (e) {
        // Cataclysm weapons are not tiered items, so they have no tier to raise.
        if (String(e).indexOf('not a tool') < 0) vyxBalErr('setTierEnch', id, e)
      }
    })
  }
})

// Goety overrides weapon attack damage at runtime via ItemAttributeModifierEvent (ConfiguredItemAttributeEvents),
// which overwrites ItemEvents.modification changes. Live gear shows the same for Cataclysm weapons (all unscaled),
// Legendary Monsters (ItemAttributesRegistry event) and Deep Aether's skyjade rework event: their live damage
// sits outside their tier bands. Apply VYX_WEAPON_RULES at LOWEST priority for those namespaces too. The
// vyxGoetyDone guard keeps this once-only: if ItemEvents.modification already stuck, the base already matches.
let vyxGoetyAttrLogged = false
const VYX_ATTR_EVENT_PREFIXES = ['goety:', 'cataclysm:', 'legendary_monsters:', 'deep_aether:',
  'spartan_weaponry_unofficial:', 'evilcraft:', 'bosses_of_mass_destruction:']

NativeEvents.onEvent('lowest', VyxItemAttrEvent, event => {
  try {
    let stack = event.getItemStack()
    if (!stack || stack.isEmpty()) return
    let id = String(stack.id)
    let inScope = false
    for (let p = 0; p < VYX_ATTR_EVENT_PREFIXES.length; p++) {
      if (id.indexOf(VYX_ATTR_EVENT_PREFIXES[p]) === 0) { inScope = true; break }
    }
    if (!inScope) return
    let rule = vyxFindWeaponRule(id)
    if (!rule) return

    let w = vyxReadWeapon(event.getModifiers())
    // Some mods give their weapon damage under their own modifier id. The first plain main hand bonus is the weapon's own.
    let ownId = null
    if (w.base < 0) {
      let mods = event.getModifiers()
      for (let m = 0; m < mods.size() && ownId === null; m++) {
        let own = mods.get(m)
        if (own.attribute().equals(VyxBalanceAttrs.ATTACK_DAMAGE) && String(own.modifier().operation()) === 'ADD_VALUE' &&
            String(own.slot().getSerializedName()) === 'mainhand') {
          ownId = own.modifier().id()
          w.base = Number(own.modifier().amount())
        }
      }
    }
    if (w.base < 2.0) return
    if (vyxGoetyDone[id] && Math.abs(vyxGoetyDone[id] - w.base) < 0.01) return // already scaled
    let scaled = vyxTierDamage(id, rule, w.base, w.speed, w.magic)
    if (Math.abs(scaled - w.base) >= 0.01) {
      if (ownId !== null) event.removeModifier(VyxBalanceAttrs.ATTACK_DAMAGE, ownId)
      event.replaceModifier(
        VyxBalanceAttrs.ATTACK_DAMAGE,
        new VyxBalanceAttrMod(VyxBalanceItem.BASE_ATTACK_DAMAGE_ID, scaled, VyxBalanceAttrOp.ADD_VALUE),
        VyxBalanceSlotGroup.MAINHAND
      )
    }
  } catch (e) {
    if (!vyxGoetyAttrLogged) {
      vyxGoetyAttrLogged = true
      console.warn('[Vyx CombatBalance] weapon ItemAttributeModifierEvent: ' + e)
    }
  }
})


// Armor sets that were far off their tier. Values: [helmet, chestplate, leggings, boots], then toughness per piece.
// For scale: netherite 20 + 12, Tier 3 about 20-26 + 12, Tier 4 about 27-30 + 16, Tier 5 (Ignitium) 32 + 16.
const VYX_ARMOR_SETS = [
  { match: /^born_in_chaos_v1:dark_metal_armor_/, armor: [4, 9, 6, 3], tough: 3 },       // T2, was 24 + 20
  { match: /^mekanismtools:refined_obsidian_/, armor: [4, 10, 7, 4], tough: 3 },         // T3, was 31 + 20
  { match: /^deeperdarker:warden_/, armor: [5, 10, 8, 5], tough: 4 },                    // T4, was 24 + 16
  { match: /^deeperdarker:resonarium_/, armor: [5, 9, 7, 4], tough: 3 },                 // T4, was 20 + 8
  { match: /^malum:malignant_stronghold_/, armor: [5, 9, 7, 4], tough: 3 },              // T4, was 20 + 8
  { match: /^iceandfire:dragonsteel_(fire|ice|lightning)_/, armor: [5, 11, 9, 5], tough: 4 }, // T4, was 34 + 24
  { match: /^forbidden_arcanus:tyr_/, armor: [6, 11, 9, 6], tough: 3 },                  // T5, was 37 + 12
  { match: /^stellaris:jet_suit_/, armor: [4, 9, 7, 4], tough: 4 },                      // T5, was 20 + 8 (Ad Astra's has 24 + 20)
]
const VYX_ARMOR_SLOTS = ['head', 'chest', 'legs', 'feet']

ItemEvents.modification(event => {
  VYX_ARMOR_SETS.forEach(set => {
    event.modify(set.match, item => {
      try {
        // Armor builds its values from its material, so read the finished list and store our own copy.
        let list = item.item().getDefaultInstance().getAttributeModifiers().modifiers()
        let next = []
        let changed = false
        for (let i = 0; i < list.size(); i++) {
          let entry = list.get(i)
          let mod = entry.modifier()
          let slot = VYX_ARMOR_SLOTS.indexOf(String(entry.slot().getSerializedName()))
          let value = null
          if (slot >= 0 && entry.attribute().equals(VyxBalanceAttrs.ARMOR)) value = set.armor[slot]
          else if (slot >= 0 && entry.attribute().equals(VyxBalanceAttrs.ARMOR_TOUGHNESS)) value = set.tough
          if (value === null) {
            next.push([entry.attribute(), mod, entry.slot()])
          } else {
            next.push([entry.attribute(), new VyxBalanceAttrMod(mod.id(), value, mod.operation()), entry.slot()])
            changed = true
          }
        }
        if (changed) next.forEach(n => item.addAttributeModifier(n[0], n[1], n[2]))
      } catch (e) {
        console.warn('[Vyx CombatBalance] armor ' + set.match + ': ' + e)
      }
    })
  })
})

global.VYX_COMBAT_BALANCE = {
  TIER_DPS: VYX_TIER_DPS,
  TIER_MAX_HIT: VYX_TIER_MAX_HIT,
  NOT_LIFTED: VYX_NOT_LIFTED,
  WEAPON_RULES: VYX_WEAPON_RULES,
  ARMOR_SETS: VYX_ARMOR_SETS,
  findWeaponRule: vyxFindWeaponRule,
}
