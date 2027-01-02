// Vyx-Craft Create: Deep Seas Cross-Mod Bridges (NeoForge 1.21.1 · KubeJS 7.2)
// Links create_submarine, create_high_seas, aquamirae, hybrid_aquatic, ad_astra, and pneumaticcraft.
// All item IDs verified against item_catalog.json. Zero global.X assignments.

var VyxSeaAirCap = null
var VyxSeaFakePlayer = null
var vyxSeaErrLogged = {}

function vyxSeaLogOnce(key, err) {
  if (vyxSeaErrLogged[key]) return
  vyxSeaErrLogged[key] = true
  console.error('[Vyx Deep Seas:' + key + '] ' + err)
}

try {
  VyxSeaAirCap = Java.loadClass('me.desht.pneumaticcraft.api.PNCCapabilities').AIR_HANDLER_ITEM
} catch (e) {
  vyxSeaLogOnce('load_air_cap', e)
}

try {
  VyxSeaFakePlayer = Java.loadClass('net.neoforged.neoforge.common.util.FakePlayer')
} catch (e) {
  vyxSeaLogOnce('load_fake_player', e)
}

// =========================================================================
// 1. CROSS-MOD RECIPES: DEEP SEAS <-> AQUATIC <-> PNEUMATICCRAFT <-> AD ASTRA
// =========================================================================
ServerEvents.recipes(event => {
  // --- Stage 1: Coastal Diver (Hybrid Aquatic -> Create Submarine Diving Gear) ---
  event.shaped('create_submarine:diving_chestplate', [
    'C C',
    'WDW',
    'CCC'
  ], {
    C: 'create:copper_sheet',
    W: 'hybrid_aquatic:diving_weight',
    D: 'hybrid_aquatic:diving_suit'
  }).id('vyx:deep_sea_diving_chestplate_upgrade')

  event.shaped('create_submarine:diving_leggings', [
    'CWC',
    'CDC',
    'C C'
  ], {
    C: 'create:copper_sheet',
    W: 'hybrid_aquatic:diving_weight',
    D: 'hybrid_aquatic:diving_leggings'
  }).id('vyx:deep_sea_diving_leggings_upgrade')

  // Seaglide propulsion bridge using Aquamirae Fin + Create Propeller
  event.shaped('create_high_seas:seaglide', [
    ' F ',
    'CPB',
    ' E '
  ], {
    F: 'aquamirae:fin',
    C: 'create:copper_casing',
    P: 'create:propeller',
    B: 'create:brass_sheet',
    E: 'create:electron_tube'
  }).id('vyx:deep_sea_seaglide_aquamirae')

  // --- Stage 2: Pressurized Hull & Pneumatic Air Supply ---
  // Upgrade Decompression Chamber with PneumaticCraft Pressure Gauge
  event.shaped('create_submarine:decompression_chamber', [
    'SGS',
    'MPM',
    'SGS'
  ], {
    S: 'create:copper_sheet',
    G: '#c:glass_blocks',
    M: 'create:mechanical_pump',
    P: 'pneumaticcraft:pressure_gauge'
  }).id('vyx:deep_sea_decompression_pnc')

  // Iron Pressurizer alternate recipe using PneumaticCraft Compressed Iron
  event.shaped('create_submarine:iron_pressurizer', [
    'GGG',
    'PIP',
    'GGG'
  ], {
    G: '#c:glass_blocks',
    P: 'pneumaticcraft:ingot_iron_compressed',
    I: 'pneumaticcraft:pressure_tube'
  }).id('vyx:deep_sea_iron_pressurizer_pnc')

  // Barometer cross-link with PneumaticCraft Pressure Gauge
  event.shaped('create_submarine:barometer', [
    'GCG',
    'PWP',
    'III'
  ], {
    G: '#c:glass_blocks',
    C: 'create:copper_sheet',
    P: 'pneumaticcraft:pressure_gauge',
    W: 'minecraft:water_bucket',
    I: 'pneumaticcraft:ingot_iron_compressed'
  }).id('vyx:deep_sea_barometer_pnc')

  // Oxygene Diffuser (note create_submarine:oxygene_diffuser exact spelling!)
  // Cross-craftable with PneumaticCraft Pressure Tube & Air Canister
  event.shaped('create_submarine:oxygene_diffuser', [
    ' P ',
    'TMT',
    'EAE'
  ], {
    P: 'create:propeller',
    T: 'pneumaticcraft:pressure_tube',
    M: 'create_submarine:phycological_membrane',
    E: 'create:electron_tube',
    A: 'pneumaticcraft:air_canister'
  }).id('vyx:deep_sea_oxygene_diffuser_pnc')

  // Phycological Membrane high-yield Create Mixing from Hybrid Aquatic Glowslime + Kelp + PNC Plastic
  event.custom({
    type: 'create:mixing',
    ingredients: [
      { item: 'hybrid_aquatic:glowslime' },
      { item: 'minecraft:kelp' },
      { item: 'minecraft:kelp' },
      { item: 'pneumaticcraft:plastic' }
    ],
    results: [
      { id: 'create_submarine:phycological_membrane', count: 4 }
    ]
  }).id('vyx:deep_sea_phycological_membrane_mix')

  // PneumaticCraft Pressure Chamber: compress Water + Kelp into Submarine Oxygen Bucket
  event.custom({
    type: 'pneumaticcraft:pressure_chamber',
    inputs: [
      { item: 'minecraft:water_bucket', count: 1 },
      { item: 'minecraft:kelp', count: 4 }
    ],
    pressure: 2.0,
    results: [
      { id: 'create_submarine:oxygen_bucket', count: 1 }
    ]
  }).id('vyx:deep_sea_pnc_oxygen_bucket')

  // --- Stage 3: Abyssal Expedition, Naval Warfare & Ad Astra Life-Support Bridge ---
  // Bidirectional Oxygen Bucket bridge between Create Submarine and Ad Astra
  event.shapeless('ad_astra:oxygen_bucket', [
    'create_submarine:oxygen_bucket'
  ]).id('vyx:deep_sea_oxygen_to_ad_astra')

  event.shapeless('create_submarine:oxygen_bucket', [
    'ad_astra:oxygen_bucket'
  ]).id('vyx:deep_sea_oxygen_from_ad_astra')

  // Ad Astra Oxygen Gear can be assembled from Submarine Oxygene Diffuser + PNC Air Canister
  event.shaped('ad_astra:oxygen_gear', [
    ' S ',
    'ADA',
    'S S'
  ], {
    S: 'ad_astra:steel_plate',
    A: 'pneumaticcraft:air_canister',
    D: 'create_submarine:oxygene_diffuser'
  }).id('vyx:deep_sea_ad_astra_oxygen_gear')

  // Ad Astra Oxygen Distributor bridge from Submarine Electrolyzer + Oxygene Diffuser + Ad Astra Fan
  event.shaped('ad_astra:oxygen_distributor', [
    'SFS',
    'EDO',
    'STS'
  ], {
    S: 'ad_astra:steel_plate',
    F: 'ad_astra:fan',
    E: 'create_submarine:electrolyzer',
    D: 'create_submarine:oxygene_diffuser',
    O: 'ad_astra:gas_tank',
    T: 'pneumaticcraft:pressure_tube'
  }).id('vyx:deep_sea_ad_astra_oxygen_distributor')

  // Hybrid Aquatic Reinforced Diving Armor alternate recipes using Create Sturdy Sheet + Aquamirae Fin
  event.shaped('hybrid_aquatic:reinforced_diving_helmet', [
    'SFS',
    'SHS',
    '   '
  ], {
    S: 'create:sturdy_sheet',
    F: 'aquamirae:fin',
    H: 'hybrid_aquatic:diving_helmet'
  }).id('vyx:deep_sea_reinforced_diving_helmet')

  event.shaped('hybrid_aquatic:reinforced_diving_suit', [
    'SFS',
    'SDS',
    'SWS'
  ], {
    S: 'create:sturdy_sheet',
    F: 'aquamirae:fin',
    D: 'hybrid_aquatic:diving_suit',
    W: 'hybrid_aquatic:diving_weight'
  }).id('vyx:deep_sea_reinforced_diving_suit')

  event.shaped('hybrid_aquatic:reinforced_diving_leggings', [
    'SFS',
    'SLS',
    'S S'
  ], {
    S: 'create:sturdy_sheet',
    F: 'aquamirae:fin',
    L: 'hybrid_aquatic:diving_leggings'
  }).id('vyx:deep_sea_reinforced_diving_leggings')

  event.shaped('hybrid_aquatic:reinforced_diving_boots', [
    'S S',
    'FBF',
    'W W'
  ], {
    S: 'create:sturdy_sheet',
    F: 'aquamirae:fin',
    B: 'hybrid_aquatic:diving_boots',
    W: 'hybrid_aquatic:diving_weight'
  }).id('vyx:deep_sea_reinforced_diving_boots')

  // Aquamirae Oxyhelium synthesis from Submarine Oxygen + PneumaticCraft Air Canister + Aquamirae Esca
  event.shapeless('aquamirae:oxyhelium', [
    'create_submarine:oxygen_bucket',
    'aquamirae:esca',
    'minecraft:glass_bottle'
  ]).replaceIngredient('create_submarine:oxygen_bucket', 'minecraft:bucket')
    .id('vyx:deep_sea_oxyhelium_synthesis')

  // Create Submarine Underwater Mine naval munitions bridge with Aquamirae Sharp Bones + CBC Packed Gunpowder
  event.shaped('create_submarine:underwater_mine', [
    'BIB',
    'IGI',
    'BIB'
  ], {
    B: 'aquamirae:sharp_bones',
    I: 'create:industrial_iron_block',
    G: 'createbigcannons:packed_gunpowder'
  }).id('vyx:deep_sea_underwater_mine_naval')
})

// =========================================================================
// 2. LIVE PNEUMATICCRAFT AIR CANISTER -> DEEP-SEA DIVING BREATH BRIDGE
// =========================================================================
// Every 40 ticks (2s): players underwater wearing a Create Submarine or Hybrid Aquatic
// diving suit while carrying a pressurized PNC Air Canister consume 120 mL air to restore
// full breath, plus gain 5s Conduit Power below Y = 40 (and Water Breathing with Mariner Emblem).
var VYX_SEA_DIVING_CHESTS = {
  'create_submarine:diving_chestplate': true,
  'hybrid_aquatic:diving_suit': true,
  'hybrid_aquatic:reinforced_diving_suit': true,
  'hybrid_aquatic:glowing_diving_suit': true,
  'aquamirae:salvager_suit': true,
  'aquamirae:abyssal_brigandine': true,
  'ad_astra:space_suit': true,
  'ad_astra:netherite_space_suit': true,
}

var VYX_SEA_AIR_CANISTERS = {
  'pneumaticcraft:air_canister': true,
  'pneumaticcraft:reinforced_air_canister': true,
}

function vyxSeaIsValidPlayer(player) {
  if (!player) return false
  if (player.fake) return false
  if (VyxSeaFakePlayer && player instanceof VyxSeaFakePlayer) return false
  if (typeof player.isSpectator === 'function' && player.isSpectator()) return false
  if (typeof player.isRemoved === 'function' && player.isRemoved()) return false
  return true
}

function vyxSeaHasMarinerAffinity(player) {
  try {
    if (player.persistentData) {
      var s2 = String(player.persistentData.getString('vyx_crest') || '')
      if (s2 === 'spec:mariner' || s2 === 'abyssalsovereign' || s2 === 'skyraider') return true
    }
    var mainId = String(player.mainHandItem ? player.mainHandItem.id : '')
    var offId = String(player.offHandItem ? player.offHandItem.id : '')
    if (mainId === 'vyx:emblem_mariner' || offId === 'vyx:emblem_mariner') return true
  } catch (e) {
    vyxSeaLogOnce('mariner_check', e)
  }
  return false
}

ServerEvents.tick(event => {
  try {
    var server = event.server
    if (!server || (Number(server.tickCount) % 40) !== 17) return
    var players = server.players
    if (!players) return
    var n = typeof players.size === 'function' ? Number(players.size()) : players.length
    for (var i = 0; i < n; i++) {
      var player = typeof players.get === 'function' ? players.get(i) : players[i]
      if (!vyxSeaIsValidPlayer(player)) continue
      if (!player.isInWater()) continue

      var chest = player.chestArmorItem
      var chestId = chest ? String(chest.id || '') : ''
      if (!VYX_SEA_DIVING_CHESTS[chestId]) continue

      var maxAir = Number(player.getMaxAirSupply())
      var curAir = Number(player.getAirSupply())
      var isDeep = Number(player.y) < 40
      var mariner = vyxSeaHasMarinerAffinity(player)

      // Consume 120 mL air from the first pressurized PNC Air Canister when breath drops or deep diving
      if (VyxSeaAirCap && (curAir < maxAir - 20 || isDeep)) {
        var inv = player.inventory
        var invSize = inv ? Number(inv.getContainerSize()) : 0
        var consumed = false
        for (var slot = 0; slot < invSize; slot++) {
          var st = inv.getItem(slot)
          if (!st || st.isEmpty()) continue
          if (Number(st.getCount()) > 1) continue
          var stId = String(st.id || '')
          if (!VYX_SEA_AIR_CANISTERS[stId]) continue
          var handler = st.getCapability(VyxSeaAirCap)
          if (!handler) continue
          if (Number(handler.getAir()) >= 120) {
            handler.addAir(-120)
            consumed = true
            break
          }
        }
        if (consumed) {
          player.setAirSupply(maxAir)
          if (isDeep) {
            player.potionEffects.add('minecraft:conduit_power', 110, 0, true, false)
          }
        }
      }

      // Abyssal Mariner affinity grants steady pressure/water stabilization in deep water
      if (mariner && isDeep) {
        player.potionEffects.add('minecraft:water_breathing', 120, 0, true, false)
        player.potionEffects.add('minecraft:dolphins_grace', 100, 0, true, false)
      }
    }
  } catch (e) {
    vyxSeaLogOnce('tick', e)
  }
})
