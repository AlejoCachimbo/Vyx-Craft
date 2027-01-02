// Vyx-Craft Blood & Energy Cross-Mod Compatibility (NeoForge 1.21.1 · KubeJS 7)
// 1. 5-Mod Blood Unification: bridges EvilCraft (evilcraft:blood), Neo Vitae (neovitae:essentia_vitae_source),
//    Vampirism (vampirism:blood), Hexerei (hexerei:blood_fluid), and Iron's Spellbooks (irons_spellbooks:blood_vial)
//    via unified fluid tags, a conflict-free directed 4-bucket & 4-fluid Create Mixing ring (strict 1:1 mB conservation),
//    lossless bottle/vial swaps (250 mB), and Create Spout Filling / Item Drain Emptying.
// 2. Energy Unification: Create Crafts & Additions bridges Create SU <-> FE natively alongside
//    Mekanism (set to FORGE_ENERGY), Oritech, Powah!, AE2, Draconic Evolution, Stellaris, Pipez & Tesseract.

ServerEvents.tags('fluid', function (event) {
  // Single canonical source of truth for cross-mod blood fluid tags
  event.add('c:blood', [
    'evilcraft:blood',
    'neovitae:essentia_vitae_source',
    'neovitae:essentia_vitae_flowing',
    'vampirism:blood',
    'hexerei:blood_fluid',
  ])
  event.add('neovitae:essentia_vitae', [
    'evilcraft:blood',
    'vampirism:blood',
    'hexerei:blood_fluid',
  ])
  event.add('neovitae:essentia_vitae_source', [
    'evilcraft:blood',
    'vampirism:blood',
    'hexerei:blood_fluid',
  ])
  event.add('vampirism:blood', [
    'evilcraft:blood',
    'neovitae:essentia_vitae_source',
    'hexerei:blood_fluid',
  ])
})

ServerEvents.recipes(function (event) {
  // === 1:1 Lossless Directed 4-Bucket Ring (Zero Polymorph / Recipe Collisions) ===
  // EvilCraft -> Neo Vitae -> Vampirism -> Hexerei -> EvilCraft
  // Each result is already a full bucket, so consumeIngredient prevents empty-bucket duplication.
  event.shapeless('neovitae:essentia_vitae_bucket', [
    'evilcraft:bucket_blood',
  ]).consumeIngredient('evilcraft:bucket_blood').id('vyx:compat_blood_evilcraft_to_neovitae_bucket')

  event.shapeless('vampirism:blood_bucket', [
    'neovitae:essentia_vitae_bucket',
  ]).consumeIngredient('neovitae:essentia_vitae_bucket').id('vyx:compat_blood_neovitae_to_vampirism_bucket')

  event.shapeless('hexerei:blood_bucket', [
    'vampirism:blood_bucket',
  ]).consumeIngredient('vampirism:blood_bucket').id('vyx:compat_blood_vampirism_to_hexerei_bucket')

  event.shapeless('evilcraft:bucket_blood', [
    'hexerei:blood_bucket',
  ]).consumeIngredient('hexerei:blood_bucket').id('vyx:compat_blood_hexerei_to_evilcraft_bucket')

  // === EvilCraft Condensed Blood (500 mB each) -> Neo Vitae Essentia Vitae Bucket (1,000 mB) ===
  event.shapeless('neovitae:essentia_vitae_bucket', [
    'evilcraft:condensed_blood',
    'evilcraft:condensed_blood',
    'minecraft:bucket',
  ]).id('vyx:compat_condensed_blood_to_neovitae_bucket')

  // === Lossless 250 mB / 500 mB / 1,000 mB Vial & Bottle Conversions ===
  event.shapeless('2x irons_spellbooks:blood_vial', [
    'evilcraft:condensed_blood',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
  ]).id('vyx:compat_condensed_blood_to_blood_vials')

  event.shapeless('4x irons_spellbooks:blood_vial', [
    'neovitae:essentia_vitae_bucket',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
  ]).id('vyx:compat_neovitae_bucket_to_blood_vials')

  event.shapeless('4x irons_spellbooks:blood_vial', [
    'evilcraft:bucket_blood',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
  ]).id('vyx:compat_evilcraft_bucket_to_blood_vials')

  event.shapeless('4x irons_spellbooks:blood_vial', [
    'vampirism:blood_bucket',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
  ]).id('vyx:compat_vampirism_bucket_to_blood_vials')

  event.shapeless('4x irons_spellbooks:blood_vial', [
    'hexerei:blood_bucket',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
    'minecraft:glass_bottle',
  ]).id('vyx:compat_hexerei_bucket_to_blood_vials')

  event.shapeless('neovitae:essentia_vitae_bucket', [
    'irons_spellbooks:blood_vial',
    'irons_spellbooks:blood_vial',
    'irons_spellbooks:blood_vial',
    'irons_spellbooks:blood_vial',
    'minecraft:bucket',
  ]).id('vyx:compat_blood_vials_to_neovitae_bucket')

  event.shapeless('hexerei:blood_bucket', [
    'hexerei:blood_bottle',
    'hexerei:blood_bottle',
    'hexerei:blood_bottle',
    'hexerei:blood_bottle',
    'minecraft:bucket',
  ]).id('vyx:compat_hexerei_bottles_to_blood_bucket')

  // 1:1 lossless swap between Hexerei Blood Bottle (250 mB) and Iron's Blood Vial (250 mB)
  event.shapeless('irons_spellbooks:blood_vial', [
    'hexerei:blood_bottle',
  ]).consumeIngredient('hexerei:blood_bottle').id('vyx:compat_hexerei_bottle_to_blood_vial')

  event.shapeless('hexerei:blood_bottle', [
    'irons_spellbooks:blood_vial',
  ]).consumeIngredient('irons_spellbooks:blood_vial').id('vyx:compat_blood_vial_to_hexerei_bottle')

  // === Canonical Directed 4-Fluid Create Basin Mixing Ring (1:1 mB, Zero Collisions) ===
  // Every fluid has exactly ONE un-catalyzed single-fluid Create Mixing output, so Mechanical
  // Mixers never deadlock or need filters; chaining 1-3 basins reaches any target blood fluid.
  event.custom({
    type: 'create:mixing',
    ingredients: [
      { type: 'neoforge:single', fluid: 'evilcraft:blood', amount: 250 },
    ],
    results: [
      { id: 'neovitae:essentia_vitae_source', amount: 250 },
    ],
  }).id('vyx:compat_create_mix_evilcraft_to_neovitae')

  event.custom({
    type: 'create:mixing',
    ingredients: [
      { type: 'neoforge:single', fluid: 'neovitae:essentia_vitae_source', amount: 250 },
    ],
    results: [
      { id: 'vampirism:blood', amount: 250 },
    ],
  }).id('vyx:compat_create_mix_neovitae_to_vampirism')

  event.custom({
    type: 'create:mixing',
    ingredients: [
      { type: 'neoforge:single', fluid: 'vampirism:blood', amount: 250 },
    ],
    results: [
      { id: 'hexerei:blood_fluid', amount: 250 },
    ],
  }).id('vyx:compat_create_mix_vampirism_to_hexerei')

  event.custom({
    type: 'create:mixing',
    ingredients: [
      { type: 'neoforge:single', fluid: 'hexerei:blood_fluid', amount: 250 },
    ],
    results: [
      { id: 'evilcraft:blood', amount: 250 },
    ],
  }).id('vyx:compat_create_mix_hexerei_to_evilcraft')

  event.custom({
    type: 'create:mixing',
    ingredients: [
      { item: 'evilcraft:condensed_blood' },
    ],
    results: [
      { id: 'neovitae:essentia_vitae_source', amount: 500 },
    ],
  }).id('vyx:compat_create_mix_condensed_to_neovitae')

  // === Automated Create Spout Filling (Strict 250 mB; zero collision with vyx:ni_create_vampirism_blood_bottle) ===
  event.custom({
    type: 'create:filling',
    ingredients: [
      { item: 'minecraft:glass_bottle' },
      { type: 'neoforge:single', fluid: 'evilcraft:blood', amount: 250 },
    ],
    results: [
      { id: 'irons_spellbooks:blood_vial' },
    ],
  }).id('vyx:compat_create_fill_blood_vial_evilcraft')

  event.custom({
    type: 'create:filling',
    ingredients: [
      { item: 'minecraft:glass_bottle' },
      { type: 'neoforge:single', fluid: 'neovitae:essentia_vitae_source', amount: 250 },
    ],
    results: [
      { id: 'irons_spellbooks:blood_vial' },
    ],
  }).id('vyx:compat_create_fill_blood_vial_neovitae')

  event.custom({
    type: 'create:filling',
    ingredients: [
      { item: 'minecraft:glass_bottle' },
      { type: 'neoforge:single', fluid: 'hexerei:blood_fluid', amount: 250 },
    ],
    results: [
      { id: 'hexerei:blood_bottle' },
    ],
  }).id('vyx:compat_create_fill_hexerei_blood_bottle')

  // === Automated Create Item Drain Emptying (Strict 250 mB, zero fluid duplication) ===
  event.custom({
    type: 'create:emptying',
    ingredients: [
      { item: 'irons_spellbooks:blood_vial' },
    ],
    results: [
      { id: 'minecraft:glass_bottle' },
      { id: 'evilcraft:blood', amount: 250 },
    ],
  }).id('vyx:compat_create_empty_blood_vial')

  event.custom({
    type: 'create:emptying',
    ingredients: [
      { item: 'hexerei:blood_bottle' },
    ],
    results: [
      { id: 'minecraft:glass_bottle' },
      { id: 'hexerei:blood_fluid', amount: 250 },
    ],
  }).id('vyx:compat_create_empty_hexerei_blood_bottle')

  event.custom({
    type: 'create:emptying',
    ingredients: [
      { item: 'vampirism:vampire_blood_bottle' },
    ],
    results: [
      { id: 'minecraft:glass_bottle' },
      { id: 'vampirism:blood', amount: 250 },
    ],
  }).id('vyx:compat_create_empty_vampire_blood_bottle')
})
