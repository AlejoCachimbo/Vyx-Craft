// Vyx-Craft EMI Information Pages & Virtual World Interactions (NeoForge 1.21.1 · KubeJS 7.2)
// Uses RecipeViewerEvents.addInformation('item', ...) natively wired to EMI 1.1.24,
// plus ClientEvents.generateAssets('after_mods', ...) for extra emi:world_interaction cards.
// Driven dynamically by global.* startup tables so new Crests (e.g. 50 -> 110+) work automatically.

(function () {
  var BuiltInRegistries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')

  var KEYSTONE_META = {
    keystone_starbound: {
      mods: 'Astral Sorcery + Stellaris + Ad Astra',
      craft: 'Astral Resonating Altar at night with 1,000 mB Liquid Starlight, Starmetal, Resonating Gems, Heavy Metal, Etrionic Capacitor & Tier 3 Catalyst.',
      bossItem: 'End Crystal',
    },
    keystone_celestial: {
      mods: 'Astral Sorcery + Applied Energistics 2',
      craft: 'AE2 Inscriber (Press Mode): Resonating Gem (top), #vyx:tier_3_catalyst (middle), Starmetal Ingot (bottom).',
      bossItem: 'Spyglass',
    },
    keystone_sanguine: {
      mods: 'Vampirism + Werewolves + NeoVitae',
      craft: 'NeoVitae Hellfire Forge (256 Will drain): Blood-Infused Enhanced Iron, Dark Pelt, Tabula Animata & Human Heart.',
      bossItem: 'Redstone Block',
    },
    keystone_necrotic: {
      mods: 'Goety + Corail Tombstone + Malum',
      craft: 'Malum Spirit Infusion (16 Wicked, 8 Eldritch): Dark Ingot + Impregnated Diamond, Essence of Undeath & 2x Soul-Stained Steel.',
      bossItem: 'Wither Skeleton Skull',
    },
    keystone_coven: {
      mods: "Hexerei + Hexalia + Farmer's Delight",
      craft: 'Heated Hexerei Mixing Cauldron (1,000 mB Water): Moon Dust, Infused Fabric, Sage Bundle, Mutavis, Dream Paste, Tree Resin, Honey Ham & Roast Chicken.',
      bossItem: 'Brewing Stand',
    },
    keystone_thaumic: {
      mods: 'Thaumaturge + Occultism',
      craft: 'Thaumaturge Arcane Workbench (100 Vis + 25 Ordo/Perditio/Ignis/Aer): Thaumium, Salis Mundus, Iesnium, Afrit Essence & Spirit-Attuned Crystal.',
      bossItem: 'Lodestone',
    },
    keystone_skyforged: {
      mods: 'Create Aeronautics + Immersive Engineering',
      craft: 'IE Arc Furnace (102,400 FE): Levitite + Gyroscopic Mechanism, Advanced Electronic Component, Aluminum Plate & Precision Mechanism.',
      bossItem: 'Phantom Membrane',
    },
    keystone_pressure: {
      mods: 'PneumaticCraft + Mekanism + Ender IO',
      craft: 'PneumaticCraft Pressure Chamber (4.5 bar): PCB, 2x Advanced Pressure Tube, Elite Control Circuit, Atomic Alloy, 2x Vibrant Alloy & Double-Layer Capacitor.',
      bossItem: 'Piston',
    },
    keystone_ballistic: {
      mods: 'Create Big Cannons + Immersive Engineering',
      craft: 'Create Mechanical Crafter (5x5): Steel Plates, Nethersteel, Steel Mechanical Components, MV Coils, Big Cartridge Sheet & Precision Mechanism.',
      bossItem: 'Crossbow',
    },
    keystone_divine: {
      mods: 'DivineRPG + Draconic Evolution',
      craft: 'Draconic Fusion Crafting (Wyvern Tier, 500,000 FE): Draconium Core + Eden/Wildwood/Apalachia Gems, Arcanium, 2x Draconium, T4 Catalyst & T3 Boss Trophy.',
      bossItem: 'Golden Apple',
    },
    keystone_spellsteel: {
      mods: "Iron's Spells + Ars Nouveau + Silent Gear",
      craft: 'Ars Enchanting Apparatus (5,000 Source): Azure Electrum + Arcane Ingot, Legendary Ink, Source Gem Block, Wilden Tribute, Crimson Steel & T3 Catalyst.',
      bossItem: 'Enchanting Table',
    },
    keystone_beast: {
      mods: 'Werewolves + Ice and Fire',
      craft: 'Hunter Weapon Table (1 Lava): Dragon Scales, Dragonbone, Dark Pelt, Fire Dragon Blood, Werewolf Tooth, Liver & T3 Catalyst.',
      bossItem: 'Saddle',
    },
  }

  var COHESION_CRESTS = {
    technomancer: true, spellwright: true, soulmachinist: true, bloodengineer: true,
    siegemaster: true, powertrooper: true, thaumicwarrior: true, warlock: true,
    moonseer: true, plaguewitch: true, arcanearcher: true, astralnavigator: true,
    bloodknight: true, beastrider: true, gravehunter: true, voidpilgrim: true,
    dragonsmith: true, rocketeer: true, skyraider: true, godslayer: true,
    treasurehunter: true, aegisvanguard: true, starforged: true, chronoartificer: true,
  }

  function vyxFormatSetPiece(sp) {
    if (!sp) return ''
    return String(sp).replace(/^setpiece_/, '').replace(/_/g, ' ').replace(/\b\w/g, function (c) { return c.toUpperCase() })
  }

  RecipeViewerEvents.addInformation('item', function (event) {
    try {
      var mainBuffs = global.VYX_MAIN_BUFFS || {}
      var specBuffs = global.VYX_SPEC_BUFFS || {}
      var crests = global.VYX_CRESTS || {}
      var legacyCrests = global.VYX_LEGACY_CRESTS || {}
      var ascendants = global.VYX_ASCENDANTS || {}
      var res = global.VYX_RESONANCE || {}
      var mainTitles = global.VYX_MAIN_TITLES || {}

      // 1. 12 Keystones + Boss-Route Fallback
      var kKeys = Object.keys(KEYSTONE_META)
      for (var ki = 0; ki < kKeys.length; ki++) {
        var kid = kKeys[ki]
        var km = KEYSTONE_META[kid]
        event.add('vyx:' + kid, [
          'Cross-Mod Keystone: ' + km.mods,
          '',
          'Primary Recipe: ' + km.craft,
          '',
          'Boss-Route Fallback (Skip Any Mod): Craft in a standard Crafting Table with 4x #vyx:tier_4_catalyst + 1x Nether Star + 1x #vyx:boss_t4 + 1x ' + km.bossItem + '.',
          '',
          'Press [U] on this Keystone to view all late-game upgrades it unlocks.',
        ])
      }

      // 2. 5 Main Emblems & 5 Paragon Emblems (Slot 1)
      var mainSlugs = Object.keys(mainTitles)
      for (var mi = 0; mi < mainSlugs.length; mi++) {
        var mSlug = mainSlugs[mi]
        var mDef = mainBuffs[mSlug]
        var pDef = mainBuffs['paragon_' + mSlug]
        if (mDef) {
          event.add('vyx:emblem_' + mSlug, [
            'Slot 1 · Main Path Emblem (' + mDef.title + ')',
            'Always-On: ' + mDef.bonusText,
            'Trait: ' + mDef.traitText,
            '',
            '2-Slot Attunement: Right-click to attune in Slot 1 (60s per-slot swap cooldown). Shift+Right-click to clear (0s CD). Use /vyx buffs to inspect.',
            'Kept on Craft: Never consumed when used as a crafting catalyst (cohesion recipes require a manual crafting table).',
            'Path Harmony: Match Slot 1 with a matching Spec Emblem or 1-2 Apex parents for ★ Path Harmony (+10% Resonance dmg), or all 3 parents of a Pure Apex Crest for ★★ Pure Mastery (+20% Resonance dmg & -1s reaction CD).',
          ])
        }
        if (pDef) {
          var pairStr = (pDef.purePair && pDef.purePair.length) ? pDef.purePair.join(' + ') : 'both Pure Apex Crests'
          event.add('vyx:paragon_' + mSlug, [
            'Slot 1 · Paragon Ascension Emblem (' + pDef.title + ')',
            'Always-On: ' + pDef.bonusText,
            'Trait: ' + pDef.traitText,
            '',
            'Paragon Unlock: Unlocked by forging both Pure Apex Crests of ' + (mainTitles[mSlug] || mSlug) + ' (' + pairStr + ').',
            'Kept on Craft & grants full Path Harmony / Pure Mastery synergy in Slot 1. Right-click to attune, Shift+Right-click to clear.',
          ])
        }
      }

      // 3. 30 Specialization Emblems (Slot 2)
      var sSlugs = Object.keys(specBuffs)
      for (var si = 0; si < sSlugs.length; si++) {
        var sSlug = sSlugs[si]
        var sDef = specBuffs[sSlug]
        var parentMain = mainTitles[sDef.mainPath] || sDef.mainPath
        event.add('vyx:emblem_' + sSlug, [
          'Slot 2 · Specialization Emblem (' + sDef.title + ')',
          'Always-On: ' + sDef.bonusText,
          'Trait: ' + sDef.traitText,
          'Favored Resonance School: ' + (sDef.school || 'Any') + ' (+15% dmg).',
          '',
          'Path Harmony: Attune alongside Emblem or Paragon of ' + parentMain + ' in Slot 1 for ★ Path Harmony (+10% Resonance dmg).',
          'Kept on Craft: Never consumed in Crest or Cohesion recipes. Right-click to attune (60s CD), Shift+Right-click to clear.',
        ])
      }

      // 4. ALL Apex Crests (dynamically covers 50, 110, or any future registered vyx:crest_*)
      var seenCrestIds = {}
      var cSlugs = Object.keys(crests)
      for (var ci = 0; ci < cSlugs.length; ci++) {
        var cSlug = cSlugs[ci]
        var c = crests[cSlug]
        var itemId = 'vyx:crest_' + cSlug
        seenCrestIds[itemId] = true
        var pNames = []
        if (c.parents) {
          for (var pi = 0; pi < c.parents.length; pi++) {
            var ps = c.parents[pi]
            pNames.push(specBuffs[ps] ? specBuffs[ps].title : ps)
          }
        }
        var lines = [
          'Slot 2 · ' + (c.isPure ? 'Pure Path Master Apex Crest' : 'Hybrid Apex Specialization Crest') + ' (' + c.title + ')',
          'Parents: ' + (pNames.length ? pNames.join(' + ') : 'Cross-Path Mastery'),
          'Always-On: ' + c.bonusText,
          'Trait: ' + c.traitText,
          'Resonance Bonus: +15% reaction damage with ' + (c.school || 'favored') + ' school.',
          '',
          c.isPure
            ? '★★ Pure Mastery: Pair with ' + (mainTitles[c.mainPath] || c.mainPath) + ' in Slot 1 for +20% Resonance damage and -1s reaction cooldown!'
            : '★ Path Harmony: Pair with a Main/Paragon Emblem matching any parent specialization for +10% Resonance damage (Wildcard = 0%).',
          'Kept on Craft · Right-click to attune (60s CD) · Shift+Right-click to clear · /vyx buffs.',
        ]
        if (COHESION_CRESTS[cSlug]) {
          lines.push('Cohesion Shortcut: Can also be crafted cheaper on a Crafting Table using its first two parent Emblems (kept!) + 2 parent materials + Tier 2 Catalyst.')
        }
        event.add(itemId, lines)
      }

      // Catch any newly registered vyx:crest_* items not yet in global.VYX_CRESTS
      try {
        var regIt = BuiltInRegistries.ITEM.keySet().iterator()
        while (regIt.hasNext()) {
          var rid = String(regIt.next())
          if (rid.indexOf('vyx:crest_') !== 0 || seenCrestIds[rid]) continue
          var extraSlug = rid.substring('vyx:crest_'.length)
          if (legacyCrests[extraSlug]) continue
          event.add(rid, [
            'Slot 2 · Apex Specialization Crest',
            'Right-click to attune in Slot 2 (60s swap CD). Shift+Right-click to clear (0s CD). Use /vyx buffs to inspect.',
            'Kept on Craft. Pair with a matching Slot 1 Main/Paragon Emblem for ★ Path Harmony (+10% Resonance) or ★★ Pure Mastery (+20% Resonance & -1s CD).',
          ])
        }
      } catch (ce) {}

      // 5. 5 Tier Catalysts & Twilight Realm Key
      for (var t = 1; t <= 5; t++) {
        var catLines = [
          'Tier ' + t + ' Progression Catalyst (#vyx:tier_' + t + '_catalyst)',
          '',
          'Universal Substitution: Any milestone item tagged #vyx:tier_' + t + '_catalyst (matching Tier ' + t + ' Tech, Wizardry, Dark, Bruiser, or Colony milestones) can be used directly in Dimension Gates and recipes!',
          'Crafting vyx:tier_' + t + '_catalyst itself is the universal cross-path fallback when you prefer to convert materials.',
        ]
        if (t === 5) {
          catLines.push('Endgame Note: Crafting the Tier 5 Catalyst keeps your Dragon Egg intact.')
        }
        event.add('vyx:tier_' + t + '_catalyst', catLines)
      }

      event.add('vyx:twilight_key', [
        'Twilight Realm Key (#twilightforest:portal/activator)',
        '',
        'Replaces the vanilla Diamond as the Twilight Forest portal activator.',
        'Build a 2x2 water pool surrounded by flowers, mushrooms, ferns, or saplings, then toss the Twilight Key into the water to ignite the portal.',
      ])

      // 6. 15 Ascendant Sigils, 15 Remembrances & 2 Convergence Seals
      var ascIds = Object.keys(ascendants)
      for (var ai = 0; ai < ascIds.length; ai++) {
        var aId = ascIds[ai]
        var a = ascendants[aId]
        var conds = ['Dimensions: ' + (a.dims ? a.dims.join(', ') : 'Any')]
        if (a.overworldNightOnly) conds.push('Overworld requires Night (anytime in Demon Realm dungeon).')
        if (a.requireWater) conds.push('Must be summoned in/beside water in an ocean, beach, or river biome.')
        conds.push('Requires 3x3x3 clear space above altar & cannot be inside another team\'s FTB claimed chunk.')

        event.add('vyx:sigil_' + aId, [
          'Ascendant Summon Sigil: ' + a.name + ' (Tier ' + a.tier + ')',
          'Solo Effective HP: ' + a.hp + ' · Party Scaling: +30% per extra player (cap 2.20x).',
          'Phases: ' + (a.phases ? a.phases.length : 3) + ' phases (66% / 33%' + (a.phases && a.phases.length >= 4 ? ' / 10%' : '') + '). Signature Set-Piece: ' + vyxFormatSetPiece(a.setPiece) + '.',
          '',
          conds.join(' '),
          'Ritual Safety: 5-second summoning ritual. Sigil is consumed ONLY when the boss manifests, and refunded if the party wipes or leaves for 45 seconds.',
          'Shared Loot: Every participating player receives their own Remembrance and full boss spoils!',
        ])

        event.add('vyx:remembrance_' + aId, [
          'Remembrance of ' + a.name + ' (Tier ' + a.tier + ')',
          '',
          'Awarded individually to every player who participates in defeating ' + a.name + '.',
          aId === 'convergence'
            ? 'Used in pinnacle Convergence endgame recipes. Press [U] to inspect.'
            : 'Used in high-value cross-mod shortcuts and to forge the Seal of the Seven Realms / Seal of the Seven Cosmos for VYX, the Convergence.',
        ])
      }

      event.add(['vyx:seal_of_realms', 'vyx:seal_of_cosmos'], [
        'Convergence Seal',
        '',
        'Seal of the Seven Realms binds the 7 earthly/realm Ascendant Remembrances; Seal of the Seven Cosmos binds the 7 abyssal/orbital Remembrances.',
        'Combine both Seals to forge vyx:sigil_convergence and challenge VYX, the Convergence in the End!',
      ])

      // 7. Elemental Resonance System Guide
      var resonanceGuide = [
        'Vyx-Craft Elemental Resonance Combos',
        '1) Apply an Elemental Mark (6s) with a spell, elemental weapon, or tech attack.',
        '2) Hit with a DIFFERENT school from a DIFFERENT mod family, OR from a second player (Duo +50%!), OR a >=85% charged melee hit (Steel -> Shatter).',
        'Cooldown: 1.5s per mob (0.5s with ★★ Pure Mastery).',
        '',
        '• Thermal Shock (Fire + Frost): Burst + -4 Armor for 5s',
        '• Superconduct (Lightning + Frost): Chains to 3 nearby hostiles',
        '• Wildfire (Fire + Nature): 4.5-block AoE burn explosion',
        '• Judgement (Soul + Holy): Heavy burst (+50% vs Undead)',
        '• Exsanguinate (Blood + Soul): Burst + 25% lifesteal heal',
        '• Overcharge (Arcane + Any): Refunds +25 Iron/Ars Mana & +4 Vis',
        '• Overload (Tech + Any): Brief stun + charges 5,000 FE to gear',
        '• Shatter (Any + Steel): Heavy physical detonation',
      ]
      var resTargets = [
        'vyx:tier_1_catalyst',
        'ars_nouveau:novice_spell_book',
        'ars_nouveau:apprentice_spell_book',
        'ars_nouveau:archmage_spell_book',
        'irons_spellbooks:iron_spell_book',
        'irons_spellbooks:gold_spell_book',
        'irons_spellbooks:diamond_spell_book',
        'irons_spellbooks:netherite_spell_book',
      ]
      if (res.WEAPON_ELEMENTS) {
        var weKeys = Object.keys(res.WEAPON_ELEMENTS)
        for (var wi = 0; wi < weKeys.length; wi++) resTargets.push(weKeys[wi])
      }
      event.add(resTargets, resonanceGuide)

      // 8. Boss Echoes & Dimensional Surges Guides
      event.add(['vyx:tier_1_catalyst', 'vyx:tier_2_catalyst'], [
        'Boss Echoes & Dimensional Surges',
        '',
        'Boss Echoes: Defeating any Boss or Ascendant automatically channels resonant rewards into mod systems you carry or wear (FE recharge, Mana, Malum spirits, NeoVitae LP, Thaumaturge knowledge, Relics XP, Goety souls, Apotheosis gems, MineColonies; 60s per-boss CD).',
        '',
        'Dimensional Surges & Blood Moon: Periodic realm-wide events (Blood Moon rolls 5% each night in Overworld and blocks sleep). Clear 3-4 waves and slay the final Mini-Boss for a Surge Cache! Solar Flare charges FE gear passively. Toggle opt-out with /vyxsurge off and waypoints with /vyxwaypoints.',
      ])

      // 9. Campfire Feasts & Waystone Contracts
      event.add(['minecraft:campfire', 'minecraft:soul_campfire', 'farmersdelight:stove'], [
        'Campfire Feasts (Raid Meal System)',
        '',
        'Stand (not sneaking) and right-click a lit Campfire, Soul Campfire, or Stove with any #farmersdelight:meals dish or cooked Hybrid Aquatic seafood.',
        '30-second join window: nearby teammates sneak within 10 blocks to join.',
        'Solo: +2 Max HP (10m) + Haste I & Speed I (3m). Co-op (2+): +4 Max HP (10m) + Absorption I, Haste I & Speed I (3m). 15m cooldown.',
      ])

      event.add(['waystones:warp_dust', '#waystones:waystones'], [
        'Waystone Contracts (Team Mini-Quests)',
        '',
        'Sneak + Right-click any Waystone while holding Warp Dust in your main hand (spends 1 dust) to launch a 12-minute dimension-locked team contract (Hostiles, Elites, Resonance Combos, or Natural Ores).',
        'Normal right-click (teleport) and sneak+right-click without dust (edit) stay unchanged.',
        'Rewards: Tier-scaled utility kits + path supplies + 1 bonus Relic XP Bottle for every contributor in co-op (2+ players). 12m cooldown.',
      ])

      // 10. Blood Ring & HNN / Sanguine Networks
      event.add([
        'evilcraft:bucket_blood',
        'evilcraft:condensed_blood',
        'neovitae:essentia_vitae_bucket',
        'irons_spellbooks:blood_vial',
      ], [
        'Vyx Blood Ring (Cross-Mod Blood Unification)',
        '',
        'EvilCraft Blood, NeoVitae Essentia Vitae, and Iron\'s Spellbooks Blood Vials are unified under #c:blood and freely convertible 1:1.',
        '• Shapeless Crafting: Lossless 1:1 bucket swaps, 2x Condensed Blood -> Essentia Vitae Bucket, 4x Blood Vials <-> 1 Bucket.',
        '• Automation: Create Mechanical Mixer converts 250 mB EvilCraft Blood <-> 250 mB Essentia Vitae and melts Condensed Blood (500 mB) seamlessly.',
      ])

      event.add([
        'hostilenetworks:sim_chamber',
        'hostilenetworks:loot_fabricator',
        'hostilenetworks:prediction_matrix',
        'hostilenetworks:blank_data_model',
        'sanguine_networks:virtual_sacrificer',
        'sanguine_networks:suffering_incorporated',
      ], [
        'Hostile Neural Networks & Sanguine Networks Integration',
        '',
        '• HNN Prediction Matrix is gated to Tier 2/3 via Undergarden Cloggrum + #vyx:tech_t2 + #vyx:tier_2_catalyst.',
        '• Blank Data Model can be cross-crafted via Sanguine/NeoVitae + AE2 + Condensed Blood.',
        '• Sanguine Networks Custom LP Catalysts: EvilCraft Dark Power Gem (2.5x LP, 40 uses) and Vyx Tier 3 Catalyst (3.5x LP, 80 uses)!',
      ])
    } catch (e) {
      console.error('[Vyx EMI Info] addInformation error: ' + e)
    }
  })

  // Emit additional emi:world_interaction cards into KubeJS's virtual client resource pack.
  ClientEvents.generateAssets('after_mods', function (event) {
    try {
      event.json('emi:recipe/additions/vyx_wi_campfire_feast', {
        type: 'emi:world_interaction',
        left: ['item:minecraft:campfire', 'item:minecraft:soul_campfire', 'item:farmersdelight:stove'],
        right: '#item:farmersdelight:meals',
        output: 'item:farmersdelight:roast_chicken',
      })

      event.json('emi:recipe/additions/vyx_wi_waystone_contract', {
        type: 'emi:world_interaction',
        left: '#item:waystones:waystones',
        right: 'item:waystones:warp_dust',
        output: 'item:relics:relic_experience_bottle',
      })

      event.json('emi:recipe/additions/vyx_wi_blood_ring', {
        type: 'emi:world_interaction',
        left: 'item:evilcraft:bucket_blood',
        right: 'item:irons_spellbooks:blood_vial',
        output: 'item:neovitae:essentia_vitae_bucket',
      })
    } catch (e) {
      console.warn('[Vyx EMI Info] generateAssets skipped: ' + e)
    }
  })
})()
