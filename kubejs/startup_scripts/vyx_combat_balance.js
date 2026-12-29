// Vyx-Craft 5-Tier Weapon Damage & Enchantability Curve (NeoForge 1.21.1 · KubeJS 7)
// Scales melee weapons smoothly across progression tiers while preserving weapon-type
// speed/weight archetypes (fast daggers vs heavy greathammers), so each new tier gives
// a meaningful power jump that matches Vyx-Craft's 5-tier monster & boss HP scaling:
//   - Tier 1 (Frontier): 1.00x baseline (~6-10 DMG)
//   - Tier 2 (Contested — Netherite/Twilight/Aether/Born in Chaos/Dragonbone/Battlemage/Stellaris Steel): ~1.25x (~10-16 DMG)
//   - Tier 3 (Perilous — Undergarden/Starlight/Oritech/Malum/Mid Bosses/Iron's Apex): ~1.50x (~16-23 DMG)
//   - Tier 4 (Abyssal — Otherside/Warden/Cataclysm Apex/Malignant/Sculkium): ~1.75x (~23-30 DMG)
//   - Tier 5 (Cosmic — Ignitium/Eternium/Draconic Pinnacle): ~1.95x (~30-45+ DMG)
//
// Audited against installed JARs:
//   - Enderscape 1.0.9, CreateAddition 1.7.2, Corail Tombstone 9.5.6 contain no melee weapons.
//   - Silent Gear weapons use dynamic material damage (mult 1.0), receiving minEnch 15 only.

const VYX_WEAPON_RULES = [
  // === TIER 5: Cosmic & Pinnacle Weapons (~30-45+ DMG) ===
  { match: /^cataclysm:the_incinerator$/, mult: 1.75, cap: 38.0, minEnch: 22 },
  { match: /^simplycataclysm:ignitium_/, mult: 1.95, cap: 38.0, minEnch: 22 },
  { match: /^l2weaponry:(eternium|ignitium)_/, mult: 1.95, cap: 38.0, minEnch: 22 },
  { match: /^draconicevolution:(draconic|chaotic|wyvern)_(sword|axe|staff|pickaxe|shovel|hoe)$/, mult: 1.15, cap: 60.0, minEnch: 25 },

  // === TIER 4: Abyssal, Otherside & Cataclysm Apex (~23-30 DMG) ===
  { match: /^deeperdarker:(warden|resonarium)_/, mult: 1.80, cap: 29.0, minEnch: 20 },
  { match: /^cataclysm:(soul_render|ceraunus|infernal_forge|void_forge|brontes|gauntlet_of_|meat_shredder|the_annihilator|the_immolator|tidal_claws|astrape|ancient_spear|wrath_of_the_desert|coral_bardiche|coral_spear|chitin_claw|zweiender)/, mult: 1.65, cap: 30.0, minEnch: 20 },
  { match: /^cataclysm_spellbooks:/, mult: 1.65, cap: 28.0, minEnch: 20 },
  { match: /^simplycataclysm:(witherite|cursium)_/, mult: 1.75, cap: 29.0, minEnch: 20 },
  { match: /^l2weaponry:(sculkium|witherite|cursium)_/, mult: 1.75, cap: 29.0, minEnch: 20 },
  { match: /^l2weaponry:(abyss_|axe_of_|dogmatic_|hammer_of_|haunting_|spear_of_|barbaric_|blade_of_|chevalier|claw_of_|shadow_|storm_|void_|ancient_traveller|poseidon_madness|soul_harvester|vampire_desire)/, mult: 1.70, cap: 30.0, minEnch: 20 },
  { match: /^malum:(malignant_|sundering_anchor$|edge_of_deliverance$)/, mult: 1.75, cap: 28.0, minEnch: 20 },
  { match: /^bosses_of_mass_destruction:earthdive_spear$/, mult: 1.75, cap: 28.0, minEnch: 18 },
  { match: /^forbidden_arcanus:draco_arcanus_/, mult: 1.65, cap: 27.0, minEnch: 20 },
  { match: /^mekanism:meka_tool$/, mult: 1.50, cap: 30.0, minEnch: 20 },
  { match: /^simplyswords:(awakened_lichblade|caelestis|the_devourer|ionbound_stormscale|harbinger|enigma|riftmane|dreadtide|dreadwhisper|wraithmaw)$/, mult: 1.55, cap: 26.0, minEnch: 20 },

  // === TIER 3-4 NORMALIZED: Ice & Fire Dragonsteel (already high base 21-25) ===
  { match: /^iceandfire:dragonsteel_/, mult: 1.05, cap: 28.0, minEnch: 20 },
  { match: /^l2weaponry:(fire|ice|lightning)_dragonsteel_/, mult: 1.05, cap: 28.0, minEnch: 20 },

  // === TIER 3: Perilous — Undergarden, Starlight, Oritech, Malum, Mid Bosses (~16-23 DMG) ===
  { match: /^undergarden:(cloggrum|froststeel|utherium|forgotten)_/, mult: 1.50, cap: 22.0, minEnch: 16 },
  { match: /^l2weaponry:(cloggrum|froststeel|utherium|forgotten)_/, mult: 1.50, cap: 22.0, minEnch: 16 },
  { match: /^eternal_starlight:/, mult: 1.50, cap: 23.0, minEnch: 16 },
  { match: /^oritech:(chainsaw|promethium_|electric_mace|hand_drill)/, mult: 1.50, cap: 23.0, minEnch: 18 },
  { match: /^malum:(soul_stained_|tyrving|weight_of_worlds|crude_scythe|spellweaving_|mnemonic_hex_staff|erosion_scepter|totemic_staff)/, mult: 1.45, cap: 22.0, minEnch: 16 },
  { match: /^occultism:iesnium_/, mult: 1.45, cap: 21.0, minEnch: 18 },
  { match: /^forbidden_arcanus:reinforced_deorum_/, mult: 1.45, cap: 21.0, minEnch: 18 },
  { match: /^thaumaturge:(void_|primal_crusher|elemental_|crimson_blade$)/, mult: 1.50, cap: 22.0, minEnch: 18 },
  { match: /^legendary_monsters:/, mult: 1.45, cap: 23.0, minEnch: 16 },
  { match: /^block_factorys_bosses:/, mult: 1.45, cap: 23.0, minEnch: 16 },
  { match: /^cataclysm:black_steel_/, mult: 1.50, cap: 22.0, minEnch: 16 },
  { match: /^simplycataclysm:(ancient_metal|black_steel)_/, mult: 1.50, cap: 22.0, minEnch: 16 },
  { match: /^l2weaponry:(shulkerate|ancient_metal|black_steel)_/, mult: 1.50, cap: 22.0, minEnch: 16 },
  { match: /^evilcraft:(mace_of_|spikey_claws|vengeance_|vein_sword$|necromancer_staff$)/, mult: 1.45, cap: 22.0, minEnch: 16 },
  { match: /^neovitae:(sentient_|lex_vitae$)/, mult: 1.45, cap: 22.0, minEnch: 18 },
  { match: /^mekanism:atomic_disassembler$/, mult: 1.25, cap: 23.0, minEnch: 18 },
  { match: /^mekanismtools:(refined_obsidian|refined_glowstone)_/, mult: 1.45, cap: 22.0, minEnch: 18 },
  { match: /^irons_spellbooks:(hellrazor|keeper_flamberge|legionnaire_flamberge|misery|spellbreaker|boreal_blade|twilight_gale|decrepit_scythe|pyrium_staff|improved_blood_staff|staff_of_the_nines)$/, mult: 1.45, cap: 22.0, minEnch: 20 },

  // === TIER 2: Contested — Netherite, Twilight, Aether, Deep Aether, Born in Chaos, Dragonbone (~10-16 DMG) ===
  { match: /^minecraft:netherite_(sword|axe|pickaxe|shovel|hoe)$/, mult: 1.25, cap: 15.0, minEnch: 15 },
  { match: /^simplyswords:(netherite|runic)_/, mult: 1.25, cap: 17.0, minEnch: 16 },
  { match: /^simplyswords:(arcanethyst|awakening|bloodwake|bramblethorn|brimstone|chompolotl|dawnquiver|decaying_relic|dormant_relic|emberblade|emberlash|flamewind|frostfall|gloampiercer|hearthflame|hiveheart|icewhisper|livyatan|magiblade|magic_estoc|magiscythe|magispear|mjolnir|molten_edge|ribboncleaver|righteous_relic|shadowsting|slumbering_lichblade|soulkeeper|soulpyre|soulrender|soulstalker|soulstealer|stars_edge|stormbringer|storms_edge|stormscale|sunfire|tainted_relic|tempest|thunderbrand|toxic_longsword|twilight|twisted_blade|waking_lichblade|watcher_claymore|watching_warglaive|waxweaver|whisperwind|wickpiercer|wraithfang)/, mult: 1.35, cap: 19.0, minEnch: 18 },
  { match: /^spartan_weaponry_unofficial:(netherite_|(boomerang|javelin|tomahawk|throwing_knife)_netherite$)/, mult: 1.25, cap: 17.0, minEnch: 15 },
  { match: /^spartan_weaponry_unofficial:((steel|silver|platinum|electrum|invar)_|(boomerang|javelin|tomahawk|throwing_knife)_(diamond|steel|silver|platinum|electrum|invar)$)/, mult: 1.15, cap: 14.0, minEnch: 14 },
  { match: /^l2weaponry:(netherite|totemic_gold|poseidite|fiery|knightmetal|ironwood|steeleaf)_/, mult: 1.25, cap: 16.0, minEnch: 16 },
  { match: /^twilightforest:(fiery|knightmetal|ice|glass|giant|diamond_minotaur|gold_minotaur|steeleaf|ironwood)_/, mult: 1.25, cap: 16.0, minEnch: 16 },
  { match: /^aether:(gravitite|valkyrie|phoenix|neptune|vampire|flaming|holy|lightning|pig_slayer|hammer_of_kingbdogz)/, mult: 1.25, cap: 16.0, minEnch: 16 },
  { match: /^deep_aether:(skyjade|stratus|storm|blade_of_luck)/, mult: 1.28, cap: 17.0, minEnch: 16 },
  { match: /^born_in_chaos_v1:/, mult: 1.25, cap: 18.0, minEnch: 15 },
  { match: /^mowziesmobs:/, mult: 1.25, cap: 17.0, minEnch: 15 },
  { match: /^aquamirae:/, mult: 1.25, cap: 17.0, minEnch: 15 },
  { match: /^iceandfire:(dragonbone|silver|myrmex|tide|dread|ghost|hippogryph|stymphalian|troll_weapon)/, mult: 1.25, cap: 18.0, minEnch: 16 },
  { match: /^irons_spellbooks:/, mult: 1.25, cap: 17.0, minEnch: 18 },
  { match: /^ars_nouveau:(enchanters_sword|enchanters_gauntlet|wand)$/, mult: 1.35, cap: 18.0, minEnch: 20 },
  { match: /^thaumaturge:thaumium_/, mult: 1.22, cap: 15.0, minEnch: 18 },
  { match: /^mekanismtools:(osmium|steel|bronze)_/, mult: 1.22, cap: 16.0, minEnch: 15 },
  { match: /^stellaris:steel_(sword|axe|pickaxe|shovel|hoe)$/, mult: 1.20, cap: 15.0, minEnch: 15 },
  { match: /^musketmod:musket_with_bayonet$/, mult: 1.20, cap: 13.0, minEnch: 14 },

  // === SILENT GEAR: Keep dynamic material damage, ensure healthy base enchantability ===
  { match: /^silentgear:(sword|katana|machete|spear|trident|mace|knife|dagger|axe|hammer|bow|crossbow|slingshot|paxel|pickaxe|shovel|hoe|sickle|saw|mattock|prospector_hammer|excavator)$/, mult: 1.0, cap: 100.0, minEnch: 15 },
]

function vyxFindWeaponRule(id) {
  for (let i = 0; i < VYX_WEAPON_RULES.length; i++) {
    if (VYX_WEAPON_RULES[i].match.test(id)) return VYX_WEAPON_RULES[i]
  }
  return null
}

ItemEvents.modification(event => {
  let seen = {}
  for (let i = 0; i < VYX_WEAPON_RULES.length; i++) {
    let rule = VYX_WEAPON_RULES[i]
    event.modify(rule.match, item => {
      let id = String(item.item())
      if (seen[id]) return
      seen[id] = true

      // Scale base attack damage cleanly while preserving weapon-class speed ratios
      if (rule.mult > 1.0) {
        try {
          let baseDmg = item.getBaseAttackDamage()
          if (baseDmg && baseDmg >= 2.0) {
            let scaled = Math.min(baseDmg * rule.mult, rule.cap)
            scaled = Math.round(scaled * 2.0) / 2.0
            if (scaled > baseDmg) {
              item.setBaseAttackDamage(scaled)
            }
          }
        } catch (e) {
          // Non-weapon items (armor, materials, etc.) safely skipped
        }
      }

      // Ensure tiered weapons/tools have non-zero enchantability for the Enchanting Table
      try {
        item.setTier(tier => {
          if (tier.enchantmentValue < rule.minEnch) {
            tier.setEnchantmentValue(rule.minEnch)
          }
        })
      } catch (e) {
        // Non-tiered items safely skipped
      }
    })
  }
})
