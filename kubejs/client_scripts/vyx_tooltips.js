// Vyx-Craft Unified Client Tooltips (NeoForge 1.21.1 · KubeJS 7.2)
// Uses ItemEvents.modifyTooltips + native TooltipRequirements ({ shift: false / true })
// so normal item hovering executes ZERO JavaScript per frame.
// Shift-only dynamicTooltips ('vyx:live_weapon', 'vyx:progression_status') provide live
// weapon DPS readback and live Slot 1 / Slot 2 attunement status.
// All lines are strictly <= 32 visible characters to respect Legendary Tooltips max_tooltip_width = 185.

(function () {
  var BuiltInRegistries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
  var Registries = Java.loadClass('net.minecraft.core.registries.Registries')
  var TagKey = Java.loadClass('net.minecraft.tags.TagKey')
  var ResourceLocation = Java.loadClass('net.minecraft.resources.ResourceLocation')
  var Attributes = Java.loadClass('net.minecraft.world.entity.ai.attributes.Attributes')
  var EquipmentSlot = Java.loadClass('net.minecraft.world.entity.EquipmentSlot')

  var TIER_NAMES = {
    1: 'Frontier',
    1.5: 'Alloy',
    2: 'Skyfire',
    3: 'Starlit',
    4: 'Abyssal',
    5: 'Cosmic',
    6: 'Finale',
  }

  var TIER_COLORS = {
    1: '§f',
    1.5: '§7',
    2: '§a',
    3: '§b',
    4: '§d',
    5: '§6',
    6: '§5',
  }

  var SCHOOL_META = {
    fire: { label: 'Fire', color: '§6', glyph: '🔥', combos: ['+Frost: Thermal Shock (-Armor)', '+Nature: Wildfire (AoE Burn)', '+Tech/Arcane/Steel: React'] },
    frost: { label: 'Frost', color: '§b', glyph: '❄', combos: ['+Fire: Thermal Shock (-Armor)', '+Lightning: Superconduct', '+Tech/Arcane/Steel: React'] },
    lightning: { label: 'Lightning', color: '§e', glyph: '⚡', combos: ['+Frost: Superconduct (Chain)', '+Tech/Arcane/Steel: React'] },
    soul: { label: 'Soul', color: '§5', glyph: '✦', combos: ['+Holy: Judgement (+50% Undead)', '+Blood: Exsanguinate (Heal)', '+Tech/Arcane/Steel: React'] },
    arcane: { label: 'Arcane', color: '§d', glyph: '✧', combos: ['+Any Element: Overcharge', '(+25 Mana / +4 Vis refund)'] },
    blood: { label: 'Blood', color: '§c', glyph: '♦', combos: ['+Soul: Exsanguinate (25% Heal)', '+Tech/Arcane/Steel: React'] },
    holy: { label: 'Holy', color: '§e', glyph: '☀', combos: ['+Soul: Judgement (+50% Undead)', '+Tech/Arcane/Steel: React'] },
    nature: { label: 'Nature', color: '§a', glyph: '❖', combos: ['+Fire: Wildfire (AoE Burn)', '+Tech/Arcane/Steel: React'] },
    tech: { label: 'Tech', color: '§3', glyph: '⚙', combos: ['+Any Element: Overload', '(Stun + 5,000 FE recharge)'] },
    steel: { label: 'Steel', color: '§7', glyph: '⚔', combos: ['Detonates any mark (Shatter)', 'Needs >=85% swing charge'] },
  }

  var KEYSTONE_INFO = {
    keystone_starbound: ['Astral Resonating Altar (Night)', '1B Liquid Starlight'],
    keystone_celestial: ['AE2 Inscriber (Press Mode)', 'Bridges Astral + AE2'],
    keystone_sanguine: ['NeoVitae Hellfire Forge', '256 Will Drain'],
    keystone_necrotic: ['Malum Spirit Infusion', '16 Wicked + 8 Eldritch'],
    keystone_coven: ['Hexerei Mixing Cauldron', 'Heated Water (1B)'],
    keystone_thaumic: ['Thaumaturge Arcane Workbench', '100 Vis + 4x25 Crystals'],
    keystone_skyforged: ['IE Arc Furnace (102k FE)', 'Bridges Aeronautics + IE'],
    keystone_pressure: ['Pneumatic Pressure Chamber', '4.5 bar Pressure'],
    keystone_ballistic: ['Create Mechanical Crafting', 'Bridges Big Cannons + IE'],
    keystone_divine: ['Draconic Wyvern Fusion', '500k FE Fusion Craft'],
    keystone_spellsteel: ['Ars Enchanting Apparatus', '5,000 Source Cost'],
    keystone_beast: ['Hunter Weapon Table', 'Lava Fuel (1)'],
  }

  var REMEMBRANCE_SHORTCUTS = {
    'mowziesmobs:wrought_helmet': '4x Sigil of Socketing (U)',
    'mowziesmobs:ice_crystal': '8x Relic XP Bottle (U)',
    'mobs_of_mythology:automaton_head': '3x Precision Mechanism (U)',
    'bosses_of_mass_destruction:void_thorn': '4x Source Gem Block (U)',
    'bosses_of_mass_destruction:ancient_anima': '4x Legendary Ink (U)',
    'graveyard:corruption': '4x Soul Stained Steel (U)',
    'block_factorys_bosses:ice_gauntlet': '4x Crimson Steel Ingot (U)',
    'block_factorys_bosses:dragon_skull': '3x Fire Dragonsteel (U)',
    'darkdoppelganger:shadow_orb': '2x Eldritch Manuscript (U)',
    'aquamirae:abyssal_amethyst': '2x Apothic Seashelf (U)',
    'iceandfire:fire_dragon_heart': '3x Oritech Fluxite (U)',
    'iceandfire:ice_dragon_heart': '3x Legendary Ink (U)',
    'iceandfire:lightning_dragon_heart': '3x Powah Niotic Crystal (U)',
    'legendary_monsters:corrupted_soul': '2x Runic Tablet (U)',
    'legendary_monsters:withered_horn': '2x Runic Tablet (U)',
    'twilightforest:lich_trophy': 'Warp Stone shortcut (U)',
    'twilightforest:hydra_trophy': '4x Powah Ender Core (U)',
    'aether:victory_medal': '2x Iron Upgrade Orb (U)',
    'deep_aether:medal_of_honor': '3x Iron Upgrade Orb (U)',
    'cataclysm:ignitium_ingot': '2x Godforged Pearl (U)',
    'cataclysm:void_core': '2x Draconic Wyvern Core (U)',
    'deeperdarker:warden_carapace': '2x Echoing Sculkshelf (U)',
    'divinerpg:mortum_heart': '6x Draconium Ingot (U)',
    'divinerpg:eden_heart': '1x Celestial Crystal (U)',
    'goety:forbidden_fragment': '4x Occultism Marid (U)',
    'goety:void_echo': '3x Octadic Capacitor (U)',
  }

  var BLOOD_RING_ITEMS = {
    'evilcraft:bucket_blood': '1:1 <-> NeoVitae & 4x Vials',
    'evilcraft:condensed_blood': '2x -> NeoVitae / 2x Vials',
    'neovitae:essentia_vitae_bucket': '1:1 <-> EvilCraft & 4x Vials',
    'irons_spellbooks:blood_vial': '4x -> NeoVitae / EvilCraft',
  }

  var HNN_SANGUINE_ITEMS = {
    'sanguine_networks:virtual_sacrificer': 'Sanguine LP: Dark Gem 2.5x, T3 3.5x',
    'sanguine_networks:suffering_incorporated': 'Sanguine LP: Dark Gem 2.5x, T3 3.5x',
    'hostilenetworks:prediction_matrix': 'Gate: Cloggrum + Tech T2 + T2 Cat',
    'hostilenetworks:blank_data_model': 'Cross-craft: AE2 + NeoVitae + Blood',
  }

  var COHESION_SHORTCUT_CRESTS = {
    technomancer: true, spellwright: true, soulmachinist: true, bloodengineer: true,
    siegemaster: true, powertrooper: true, thaumicwarrior: true, warlock: true,
    moonseer: true, plaguewitch: true, arcanearcher: true, astralnavigator: true,
    bloodknight: true, beastrider: true, gravehunter: true, voidpilgrim: true,
    dragonsmith: true, rocketeer: true, skyraider: true, godslayer: true,
    treasurehunter: true, aegisvanguard: true, starforged: true, chronoartificer: true,
  }

  var VYX_PROGRESSION_TAGS = [
    { tag: 'vyx:tech_t1', short: 'Tech T1', tier: 1, domain: true },
    { tag: 'vyx:tech_t2', short: 'Tech T2', tier: 2, domain: true },
    { tag: 'vyx:tech_t3', short: 'Tech T3', tier: 3, domain: true },
    { tag: 'vyx:tech_t4', short: 'Tech T4', tier: 4, domain: true },
    { tag: 'vyx:wizardry_t1', short: 'Wiz T1', tier: 1, domain: true },
    { tag: 'vyx:wizardry_t2', short: 'Wiz T2', tier: 2, domain: true },
    { tag: 'vyx:wizardry_t3', short: 'Wiz T3', tier: 3, domain: true },
    { tag: 'vyx:wizardry_t4', short: 'Wiz T4', tier: 4, domain: true },
    { tag: 'vyx:dark_t1', short: 'Dark T1', tier: 1, domain: true },
    { tag: 'vyx:dark_t2', short: 'Dark T2', tier: 2, domain: true },
    { tag: 'vyx:dark_t3', short: 'Dark T3', tier: 3, domain: true },
    { tag: 'vyx:dark_t4', short: 'Dark T4', tier: 4, domain: true },
    { tag: 'vyx:bruiser_t1', short: 'Bruiser T1', tier: 1, domain: true },
    { tag: 'vyx:bruiser_t2', short: 'Bruiser T2', tier: 2, domain: true },
    { tag: 'vyx:bruiser_t3', short: 'Bruiser T3', tier: 3, domain: true },
    { tag: 'vyx:bruiser_t4', short: 'Bruiser T4', tier: 4, domain: true },
    { tag: 'vyx:colony_t1', short: 'Colony T1', tier: 1, domain: true },
    { tag: 'vyx:colony_t2', short: 'Colony T2', tier: 2, domain: true },
    { tag: 'vyx:realm_t1', short: 'Realm T1', tier: 1, domain: false },
    { tag: 'vyx:realm_t2', short: 'Realm T2', tier: 2, domain: false },
    { tag: 'vyx:realm_t3', short: 'Realm T3', tier: 3, domain: false },
    { tag: 'vyx:realm_t4', short: 'Realm T4', tier: 4, domain: false },
    { tag: 'vyx:realm_t5', short: 'Realm T5', tier: 5, domain: false },
    { tag: 'vyx:boss_t1', short: 'Boss T1', tier: 1, boss: true },
    { tag: 'vyx:boss_t2', short: 'Boss T2', tier: 2, boss: true },
    { tag: 'vyx:boss_t3', short: 'Boss T3', tier: 3, boss: true },
    { tag: 'vyx:boss_t4', short: 'Boss T4', tier: 4, boss: true },
    { tag: 'vyx:tier_1_catalyst', short: 'Cat T1', tier: 1, cat: true },
    { tag: 'vyx:tier_2_catalyst', short: 'Cat T2', tier: 2, cat: true },
    { tag: 'vyx:tier_3_catalyst', short: 'Cat T3', tier: 3, cat: true },
    { tag: 'vyx:tier_4_catalyst', short: 'Cat T4', tier: 4, cat: true },
    { tag: 'vyx:tier_5_catalyst', short: 'Cat T5', tier: 5, cat: true },
  ]

  function vyxStripCodes(str) {
    return String(str || '').replace(/§[0-9a-fk-or]/gi, '')
  }

  // Wraps plain text cleanly to <= 32 visible characters per line for Legendary Tooltips (185px).
  function vyxWrap32(text, prefix) {
    var col = prefix || '§7'
    var raw = String(text || '').trim()
    if (!raw) return []
    if (vyxStripCodes(raw).length <= 32) return [col + raw]
    var words = raw.split(/\s+/)
    var out = []
    var line = ''
    for (var i = 0; i < words.length; i++) {
      var w = words[i]
      var cand = line ? (line + ' ' + w) : w
      if (vyxStripCodes(cand).length <= 32) {
        line = cand
      } else {
        if (line) out.push(col + line)
        line = w.length > 32 ? w.substring(0, 32) : w
      }
    }
    if (line) out.push(col + line)
    return out
  }

  function vyxPushLines(arr, lines) {
    for (var i = 0; i < lines.length; i++) arr.push(lines[i])
  }

  function vyxToComponents(strLines) {
    var comps = []
    for (var i = 0; i < strLines.length; i++) {
      comps.push(Text.of(strLines[i]))
    }
    return comps
  }

  function vyxTagMembers(tagStr) {
    var ids = []
    try {
      var rl = ResourceLocation.tryParse(tagStr)
      if (!rl) return ids
      var key = TagKey.create(Registries.ITEM, rl)
      var opt = BuiltInRegistries.ITEM.getTag(key)
      if (opt && opt.isPresent()) {
        var holderSet = opt.get()
        for (var i = 0; i < holderSet.size(); i++) {
          var item = holderSet.get(i).value()
          var itemKey = BuiltInRegistries.ITEM.getKey(item)
          if (itemKey) ids.push(String(itemKey))
        }
      }
    } catch (e) {}
    return ids
  }

  function vyxArmorSetTier(matchStr) {
    if (matchStr.indexOf('dark_metal_armor') >= 0) return 2
    if (matchStr.indexOf('refined_obsidian') >= 0) return 3
    if (matchStr.indexOf('tyr_') >= 0 || matchStr.indexOf('jet_suit') >= 0) return 5
    return 4
  }

  function vyxDetectImplicitSchool(itemId) {
    if (itemId === 'create:potato_cannon' || itemId === 'immersiveengineering:railgun' || itemId === 'ae2:matter_cannon') {
      return 'tech'
    }
    if (itemId.indexOf('ars_nouveau:') === 0 && itemId.indexOf('spell_book') >= 0) return 'arcane'
    if (itemId.indexOf('irons_spellbooks:') === 0 && (itemId.indexOf('spell_book') >= 0 || itemId.indexOf('_staff') >= 0)) {
      if (itemId.indexOf('blaze') >= 0 || itemId.indexOf('pyrium') >= 0) return 'fire'
      if (itemId.indexOf('ice') >= 0) return 'frost'
      if (itemId.indexOf('blood') >= 0 || itemId.indexOf('necronomicon') >= 0) return 'blood'
      if (itemId.indexOf('druidic') >= 0) return 'nature'
      return 'arcane'
    }
    return null
  }

  function vyxAscendantSetPieceTitle(sp) {
    if (!sp) return ''
    return String(sp).replace(/^setpiece_/, '').replace(/_/g, ' ').replace(/\b\w/g, function (c) { return c.toUpperCase() })
  }

  ItemEvents.modifyTooltips(function (event) {
    try {
      var cb = global.VYX_COMBAT_BALANCE || null
      var res = global.VYX_RESONANCE || null
      var weaponElements = (res && res.WEAPON_ELEMENTS) ? res.WEAPON_ELEMENTS : {}
      var crests = global.VYX_CRESTS || {}
      var legacyCrests = global.VYX_LEGACY_CRESTS || {}
      var mainBuffs = global.VYX_MAIN_BUFFS || {}
      var specBuffs = global.VYX_SPEC_BUFFS || {}
      var ascendants = global.VYX_ASCENDANTS || {}

      // 1. Pre-index tag memberships in ONE pass so multi-tag items never duplicate lines.
      var itemTags = {} // itemId -> [tagDef, ...]
      for (var t = 0; t < VYX_PROGRESSION_TAGS.length; t++) {
        var tDef = VYX_PROGRESSION_TAGS[t]
        var members = vyxTagMembers(tDef.tag)
        for (var m = 0; m < members.length; m++) {
          var mid = members[m]
          if (!itemTags[mid]) itemTags[mid] = []
          itemTags[mid].push(tDef)
        }
      }

      var feastMealSet = {}
      var fdMeals = vyxTagMembers('farmersdelight:meals')
      for (var fm = 0; fm < fdMeals.length; fm++) feastMealSet[fdMeals[fm]] = true
      var extraMeals = global.VYX_FEAST_EXTRA_MEALS || []
      for (var em = 0; em < extraMeals.length; em++) feastMealSet[extraMeals[em]] = true

      var waystoneSet = {}
      var wsBlocks = vyxTagMembers('waystones:waystones')
      for (var ws = 0; ws < wsBlocks.length; ws++) waystoneSet[wsBlocks[ws]] = true
      if (wsBlocks.length === 0) waystoneSet['waystones:waystone'] = true

      var feastStations = {
        'minecraft:campfire': true,
        'minecraft:soul_campfire': true,
        'farmersdelight:stove': true,
      }

      var weaponRules = (cb && cb.WEAPON_RULES) ? cb.WEAPON_RULES : []
      var armorSets = (cb && cb.ARMOR_SETS) ? cb.ARMOR_SETS : []
      var tierDps = (cb && cb.TIER_DPS) ? cb.TIER_DPS : {}
      var tierMaxHit = (cb && cb.TIER_MAX_HIT) ? cb.TIER_MAX_HIT : {}
      var notLifted = (cb && cb.NOT_LIFTED) ? cb.NOT_LIFTED : null

      // 2. Iterate BuiltInRegistries.ITEM ONCE and emit consolidated ItemTooltipData per item.
      var keyIt = BuiltInRegistries.ITEM.keySet().iterator()
      while (keyIt.hasNext()) {
        var itemId = String(keyIt.next())
        var isVyxItem = itemId.indexOf('vyx:') === 0
        var compact = []
        var shiftLines = []
        var dynWeapon = false
        var dynStatus = false

        // --- A. Native vyx:* items (never duplicate existing startup tooltips) ---
        if (isVyxItem) {
          var path = itemId.substring(4)

          if (path === 'twilight_key') {
            vyxPushLines(shiftLines, [
              '§bTwilight Portal Activator',
              '§7Replaces vanilla Diamond via',
              '§8#twilightforest:portal/activator',
              '§7Toss in 2x2 flower water pool.',
            ])
          } else if (path.indexOf('tier_') === 0 && path.indexOf('_catalyst') > 0) {
            var cTier = Number(path.charAt(5)) || 1
            vyxPushLines(shiftLines, [
              '§6Universal Tier ' + cTier + ' Fallback',
              '§7Any #vyx:tier_' + cTier + '_catalyst item',
              '§7substitutes in Dimension Gates.',
            ])
            if (cTier === 5) shiftLines.push('§dKeeps Dragon Egg on craft.')
          } else if (path.indexOf('paragon_') === 0) {
            var pMain = path.substring(8)
            var pDef = mainBuffs[path]
            vyxPushLines(shiftLines, [
              '§dSlot 1 · Kept on Craft',
              '§7Unlock: both Pure Apexes of',
              '§7this path. Swap CD: 60s.',
              '§6★ Harmony +10% · ★★ Pure +20%',
            ])
            if (pDef && pDef.purePair) {
              vyxPushLines(shiftLines, vyxWrap32('Pure: ' + pDef.purePair.join(' + '), '§8'))
            }
            dynStatus = true
          } else if (path.indexOf('emblem_') === 0) {
            var eSlug = path.substring(7)
            if (mainBuffs[eSlug]) {
              vyxPushLines(shiftLines, [
                '§6Slot 1 · Kept on Craft',
                '§7Swap CD: 60s (0s to clear).',
                '§7Harmony: +10% Res w/ match,',
                '§6Pure: +20% Res & -1s CD.',
              ])
              dynStatus = true
            } else if (specBuffs[eSlug]) {
              var sDef = specBuffs[eSlug]
              vyxPushLines(shiftLines, [
                '§eSlot 2 · Kept on Craft',
                '§7Swap CD: 60s (0s to clear).',
                '§7Match Slot 1 Main Path for',
                '§a★ Path Harmony (+10% Res).',
              ])
              if (sDef.school) {
                vyxPushLines(shiftLines, vyxWrap32('Favored School: ' + sDef.school, '§d'))
              }
              dynStatus = true
            }
          } else if (path.indexOf('crest_') === 0) {
            var cSlug = path.substring(6)
            if (!legacyCrests[cSlug]) {
              var cDef = crests[cSlug]
              vyxPushLines(shiftLines, [
                (cDef && cDef.isPure ? '§6Slot 2 Pure Apex · Kept' : '§eSlot 2 Apex Crest · Kept'),
                '§7Swap CD: 60s · /vyx buffs',
              ])
              if (cDef && cDef.isPure) {
                shiftLines.push('§6★★ Pure Mastery: +20% Res,-1sCD')
              } else {
                shiftLines.push('§a★ Path Harmony: +10% Res dmg')
              }
              if (COHESION_SHORTCUT_CRESTS[cSlug]) {
                shiftLines.push('§bTip: 2-Emblem Cohesion recipe!')
              }
              dynStatus = true
            }
          } else if (path.indexOf('keystone_') === 0) {
            var kInfo = KEYSTONE_INFO[path]
            if (kInfo) {
              vyxPushLines(shiftLines, vyxWrap32('Craft: ' + kInfo[0], '§b'))
              vyxPushLines(shiftLines, vyxWrap32(kInfo[1], '§7'))
            }
            vyxPushLines(shiftLines, [
              '§6Alt Boss Route (skip any mod):',
              '§74x #vyx:tier_4_catalyst + Star',
              '§7+ #vyx:boss_t4 + theme item',
            ])
          } else if (path.indexOf('sigil_') === 0) {
            var sigId = path.substring(6)
            var aCfg = ascendants[sigId]
            if (aCfg) {
              vyxPushLines(shiftLines, [
                '§6Solo HP: ' + aCfg.hp + ' · Party +30%/ally',
                '§7Party Cap: 2.20x · 5s Ritual',
                '§7Phases: 66% / 33%' + (aCfg.phases && aCfg.phases.length >= 4 ? ' / 10%' : ''),
              ])
              if (aCfg.setPiece) {
                vyxPushLines(shiftLines, vyxWrap32('Set-Piece: ' + vyxAscendantSetPieceTitle(aCfg.setPiece), '§d'))
              }
              shiftLines.push('§aAll participants get loot!')
            }
          } else if (path.indexOf('remembrance_') === 0) {
            var remId = path.substring(12)
            var rCfg = ascendants[remId]
            if (rCfg) {
              vyxPushLines(shiftLines, [
                '§bTier ' + rCfg.tier + ' Ascendant Remembrance',
                remId === 'convergence'
                  ? '§7Endgame Convergence recipes.'
                  : '§7Used in Seals & mod recipes.',
                '§8Press [U] in EMI for uses.',
              ])
            }
          } else if (path === 'seal_of_realms' || path === 'seal_of_cosmos') {
            vyxPushLines(shiftLines, [
              '§dConvergence Finale Component',
              '§7Combine both Seals to craft',
              '§6vyx:sigil_convergence.',
            ])
          }

          if (shiftLines.length > 0 || dynStatus) {
            event.add(itemId, { shift: false }, [Text.of('§8Hold [Shift] for Vyx info')])
            if (shiftLines.length > 0) {
              event.add(itemId, { shift: true }, vyxToComponents(shiftLines))
            }
            if (dynStatus) {
              event.modify(itemId, function (b) { b.dynamic('vyx:progression_status') })
            }
          }
          continue
        }

        // --- B. Non-vyx items: Weapons, Armor, Resonance, Tags, Feasts, Contracts, Trophies ---
        var wRule = null
        for (var wr = 0; wr < weaponRules.length; wr++) {
          if (weaponRules[wr].match.test(itemId)) { wRule = weaponRules[wr]; break }
        }

        var aSet = null
        for (var as = 0; as < armorSets.length; as++) {
          if (armorSets[as].match.test(itemId)) { aSet = armorSets[as]; break }
        }

        var wElem = weaponElements[itemId] || null
        var school = wElem ? wElem.school : vyxDetectImplicitSchool(itemId)
        var sMeta = school ? SCHOOL_META[school] : null
        var tags = itemTags[itemId] || null
        var isFeastMeal = Boolean(feastMealSet[itemId])
        var isFeastStation = Boolean(feastStations[itemId])
        var isWarpDust = itemId === 'waystones:warp_dust'
        var isWaystone = Boolean(waystoneSet[itemId])
        var remShortcut = REMEMBRANCE_SHORTCUTS[itemId] || null
        var bloodNote = BLOOD_RING_ITEMS[itemId] || null
        var hnnNote = HNN_SANGUINE_ITEMS[itemId] || null

        // Build ONE compact badge line (priority-merged so max 1 badge + 1 shift hint!)
        var badgeParts = []

        if (wRule && wRule.tier) {
          var tCol = TIER_COLORS[wRule.tier] || '§f'
          var tName = TIER_NAMES[wRule.tier] || ('T' + wRule.tier)
          badgeParts.push(tCol + '⚔ T' + wRule.tier + ' ' + tName)
          var refDps = tierDps[wRule.tier]
          var maxHit = tierMaxHit[wRule.tier]
          if (refDps) {
            var swLo = (refDps * 0.85).toFixed(1)
            var swHi = (refDps * 1.25).toFixed(1)
            var slLo = (refDps * 0.72).toFixed(1)
            var slHi = (refDps * 1.12).toFixed(1)
            shiftLines.push(tCol + '⚔ Tier ' + wRule.tier + ' ' + tName + ' Weapon')
            shiftLines.push('§7DPS: §f' + swLo + '-' + swHi + ' §8(slow ' + slLo + '-' + slHi + ')')
            shiftLines.push('§7Max Hit: §f' + (maxHit || '-') + ' §8· Min Ench: ' + (wRule.minEnch || 15))
            if (notLifted && notLifted.test(itemId)) {
              shiftLines.push('§8Spell/Tool: base dmg unlifted')
            }
          }
          dynWeapon = true
        } else if (wRule && itemId.indexOf('silentgear:') === 0) {
          badgeParts.push('§b⚙ Dynamic Material Scaling')
          shiftLines.push('§bSilent Gear: Material Scaled')
          shiftLines.push('§7Min Enchantability: ' + (wRule.minEnch || 15))
          dynWeapon = true
        }

        if (aSet) {
          var aTier = vyxArmorSetTier(String(aSet.match))
          var aCol = TIER_COLORS[aTier] || '§f'
          var setTot = aSet.armor[0] + aSet.armor[1] + aSet.armor[2] + aSet.armor[3]
          if (badgeParts.length === 0) badgeParts.push(aCol + '🛡 Armor T' + aTier + ' Rebalanced')
          shiftLines.push(aCol + '🛡 Armor Rebalanced: Tier ' + aTier)
          shiftLines.push('§7Set: §f' + setTot + ' Armor · ' + (aSet.tough * 4) + ' Tough')
        }

        if (sMeta) {
          if (badgeParts.length === 1 && vyxStripCodes(badgeParts[0]).length <= 18) {
            badgeParts[0] = badgeParts[0] + ' §8· ' + sMeta.color + sMeta.glyph + ' ' + sMeta.label
          } else if (badgeParts.length === 0) {
            badgeParts.push(sMeta.color + '✦ Resonance: ' + sMeta.label)
          }
          shiftLines.push(sMeta.color + '✦ Resonance: ' + sMeta.label + ' §8(Duo +50%)')
          for (var sc = 0; sc < sMeta.combos.length; sc++) {
            vyxPushLines(shiftLines, vyxWrap32(sMeta.combos[sc], '§7'))
          }
        } else if (wRule && wRule.tier && !(notLifted && notLifted.test(itemId))) {
          shiftLines.push('§7Steel: >=85% swing -> Shatter')
        }

        if (tags && tags.length > 0) {
          var bossTier = 0
          var shownShorts = []
          var hasDomainForTier = {}
          for (var tg = 0; tg < tags.length; tg++) {
            if (tags[tg].domain) hasDomainForTier[tags[tg].tier] = true
            if (tags[tg].boss && tags[tg].tier > bossTier) bossTier = tags[tg].tier
          }
          for (var tg2 = 0; tg2 < tags.length; tg2++) {
            var td = tags[tg2]
            if (td.cat && hasDomainForTier[td.tier]) continue // suppress redundant Cat TN
            if (shownShorts.indexOf(td.short) < 0) shownShorts.push(td.short)
          }
          if (badgeParts.length === 0) {
            if (bossTier > 0) {
              badgeParts.push('§6★ Boss Trophy (Tier ' + bossTier + ')')
            } else if (shownShorts.length > 0) {
              var merged = '◆ Vyx: ' + shownShorts.slice(0, 2).join(' · ')
              if (vyxStripCodes(merged).length > 32) merged = '◆ Vyx: ' + shownShorts[0]
              badgeParts.push('§b' + merged)
            }
          }
          var tagNames = []
          for (var tn = 0; tn < tags.length; tn++) tagNames.push('#' + tags[tn].tag)
          vyxPushLines(shiftLines, vyxWrap32('Tags: ' + tagNames.join(', '), '§8'))
          shiftLines.push('§7Used in Gates & Tier Bridges.')
        }

        if (remShortcut) {
          if (badgeParts.length === 0) badgeParts.push('§6★ Boss Prestige Trophy')
          vyxPushLines(shiftLines, vyxWrap32('Prestige: ' + remShortcut, '§6'))
        }

        if (isFeastMeal) {
          if (badgeParts.length === 0) badgeParts.push('§6✦ Campfire Feast Meal')
          vyxPushLines(shiftLines, [
            '§6Campfire Feast Meal:',
            '§7R-Click lit Campfire/Stove',
            '§710m: +2 HP (+4 & Abs I co-op)',
            '§7Haste I + Speed I (3m)·15m CD',
          ])
        } else if (isFeastStation) {
          if (badgeParts.length === 0) badgeParts.push('§6✦ Hosts Campfire Feasts')
          vyxPushLines(shiftLines, [
            '§6Campfire Feast Station:',
            '§7R-Click w/ cooked meal (stand)',
            '§7Allies sneak <=10b in 30s',
            '§7Co-op: +4 HP + Abs I (10m)',
          ])
        }

        if (isWarpDust || isWaystone) {
          if (badgeParts.length === 0) badgeParts.push('§b✦ Starts Waystone Contracts')
          vyxPushLines(shiftLines, [
            '§bWaystone Contracts:',
            '§7Sneak+R-Click w/ Warp Dust',
            '§712m dim team task · 12m CD',
            '§aCo-op bonus: +1 Relic XP',
          ])
        }

        if (bloodNote) {
          if (badgeParts.length === 0) badgeParts.push('§c✦ Unified Blood Ring')
          vyxPushLines(shiftLines, [
            '§cVyx Blood Unification:',
            '§7' + bloodNote,
            '§8Shapeless & Create Mixer (U)',
          ])
        }

        if (hnnNote) {
          if (badgeParts.length === 0) badgeParts.push('§5✦ Vyx Cross-Mod Integration')
          vyxPushLines(shiftLines, vyxWrap32(hnnNote, '§d'))
        }

        if (badgeParts.length > 0 || shiftLines.length > 0) {
          if (badgeParts.length > 0) compact.push(badgeParts[0])
          if (shiftLines.length > 0 || dynWeapon) compact.push('§8Hold [Shift] for Vyx info')

          event.add(itemId, { shift: false }, vyxToComponents(compact))
          if (shiftLines.length > 0) {
            event.add(itemId, { shift: true }, vyxToComponents(shiftLines))
          }
          if (dynWeapon) {
            event.modify(itemId, function (b) { b.dynamic('vyx:live_weapon') })
          }
        }
      }
    } catch (e) {
      console.error('[Vyx Tooltips] modifyTooltips error: ' + e)
    }
  })

  // Shift-only live weapon DPS readout (accounts for Apotheosis affixes, gems, Silent Gear materials).
  ItemEvents.dynamicTooltips('vyx:live_weapon', function (event) {
    if (!event.shift) return
    try {
      var stack = event.item
      if (!stack || stack.isEmpty()) return
      var baseDmg = 1.0
      var addSpd = 4.0
      var mulBaseSpd = 1.0
      var mulTotSpd = 1.0
      var mulBaseDmg = 1.0
      var mulTotDmg = 1.0
      var foundDmg = false

      stack.forEachModifier(EquipmentSlot.MAINHAND, function (attrHolder, mod) {
        try {
          var amt = Number(mod.amount())
          var op = String(mod.operation())
          if (attrHolder.equals(Attributes.ATTACK_DAMAGE)) {
            foundDmg = true
            if (op === 'ADD_VALUE') baseDmg += amt
            else if (op === 'ADD_MULTIPLIED_BASE') mulBaseDmg += amt
            else mulTotDmg *= (1.0 + amt)
          } else if (attrHolder.equals(Attributes.ATTACK_SPEED)) {
            if (op === 'ADD_VALUE') addSpd += amt
            else if (op === 'ADD_MULTIPLIED_BASE') mulBaseSpd += amt
            else mulTotSpd *= (1.0 + amt)
          }
        } catch (me) {}
      })

      if (!foundDmg) return
      var effDmg = baseDmg * mulBaseDmg * mulTotDmg
      var effSpd = Math.max(0.2, addSpd * mulBaseSpd * mulTotSpd)
      var effDps = effDmg * effSpd
      event.add([
        Text.of('§7Live DPS: §e' + effDps.toFixed(1) + ' §8(' + effDmg.toFixed(1) + 'x' + effSpd.toFixed(2) + '/s)'),
      ])
    } catch (e) {}
  })

  // Shift-only live progression / attunement / harmony status on Vyx Emblems, Paragons & Crests.
  ItemEvents.dynamicTooltips('vyx:progression_status', function (event) {
    if (!event.shift) return
    try {
      var st = global.VYX_CLIENT_STATUS
      if (!st) return
      var itemId = String(event.item.id)
      var path = itemId.indexOf('vyx:') === 0 ? itemId.substring(4) : ''
      var lines = []
      var slot1 = String(st.slot1 || '')
      var slot2 = String(st.slot2 || '')
      var harmony = Number(st.harmony || 0)

      var isAttuned = false
      if (path.indexOf('paragon_') === 0 && slot1 === path) isAttuned = true
      else if (path.indexOf('emblem_') === 0) {
        var slug = path.substring(7)
        if (slot1 === slug || slot2 === ('spec:' + slug)) isAttuned = true
      } else if (path.indexOf('crest_') === 0) {
        if (slot2 === path.substring(6)) isAttuned = true
      }

      if (isAttuned) {
        lines.push(Text.of('§a✓ Currently Attuned!'))
      } else if (slot1 || slot2) {
        var s1Label = slot1 ? ((global.VYX_MAIN_BUFFS && global.VYX_MAIN_BUFFS[slot1]) ? global.VYX_MAIN_BUFFS[slot1].title : slot1) : 'Empty'
        lines.push(Text.of('§8Slot 1: ' + s1Label.substring(0, 22)))
      }

      if (harmony === 2) lines.push(Text.of('§6★★ Pure Mastery Active'))
      else if (harmony === 1) lines.push(Text.of('§a★ Path Harmony Active'))

      if (lines.length > 0) event.add(lines)
    } catch (e) {}
  })
})()
