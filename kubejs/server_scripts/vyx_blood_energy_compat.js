// Vyx-Craft Blood & Energy Cross-Mod Compatibility (NeoForge 1.21.1 · KubeJS 7)
// 1. Blood Unification: bridges EvilCraft Blood (evilcraft:blood / bucket_blood / condensed_blood),
//    Neo Vitae Life Essence (neovitae:essentia_vitae_source / essentia_vitae_bucket), and
//    Iron's Spellbooks Blood Vials (irons_spellbooks:blood_vial) via shared fluid tags,
//    lossless 1:1 bucket/solid/vial conversions, and automated Create Basin Mixing.
// 2. Energy Unification: Create Crafts & Additions bridges Create SU <-> FE natively alongside
//    Mekanism (set to FORGE_ENERGY), Oritech, Powah!, AE2, Draconic Evolution, Stellaris, Pipez & Tesseract.

ServerEvents.tags('fluid', function (event) {
  // Unify EvilCraft Blood & Neo Vitae Essentia Vitae under shared fluid tags
  event.add('c:blood', [
    'evilcraft:blood',
    'neovitae:essentia_vitae_source',
    'neovitae:essentia_vitae_flowing',
  ])
  event.add('neovitae:essentia_vitae', ['evilcraft:blood'])
  event.add('neovitae:essentia_vitae_source', ['evilcraft:blood'])
})

ServerEvents.recipes(function (event) {
  // === 1:1 Lossless Blood Bucket Conversions (EvilCraft <-> Neo Vitae) ===
  // The result is a full bucket already, so the old one must not leave an empty bucket behind.
  event.shapeless('neovitae:essentia_vitae_bucket', [
    'evilcraft:bucket_blood',
  ]).consumeIngredient('evilcraft:bucket_blood').id('vyx:compat_blood_evilcraft_to_neovitae_bucket')

  event.shapeless('evilcraft:bucket_blood', [
    'neovitae:essentia_vitae_bucket',
  ]).consumeIngredient('neovitae:essentia_vitae_bucket').id('vyx:compat_blood_neovitae_to_evilcraft_bucket')

  // === EvilCraft Condensed Blood (500 mB each) -> Neo Vitae Essentia Vitae Bucket (1,000 mB) ===
  event.shapeless('neovitae:essentia_vitae_bucket', [
    'evilcraft:condensed_blood',
    'evilcraft:condensed_blood',
    'minecraft:bucket',
  ]).id('vyx:compat_condensed_blood_to_neovitae_bucket')

  // === Iron's Spellbooks Blood Vials <-> EvilCraft & Neo Vitae Blood ===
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

  event.shapeless('neovitae:essentia_vitae_bucket', [
    'irons_spellbooks:blood_vial',
    'irons_spellbooks:blood_vial',
    'irons_spellbooks:blood_vial',
    'irons_spellbooks:blood_vial',
    'minecraft:bucket',
  ]).id('vyx:compat_blood_vials_to_neovitae_bucket')

  // === Automated 1:1 Blood Fluid Pipe Conversion via Create Mechanical Mixer ===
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
      { id: 'evilcraft:blood', amount: 250 },
    ],
  }).id('vyx:compat_create_mix_neovitae_to_evilcraft')

  event.custom({
    type: 'create:mixing',
    ingredients: [
      { item: 'evilcraft:condensed_blood' },
    ],
    results: [
      { id: 'neovitae:essentia_vitae_source', amount: 500 },
    ],
  }).id('vyx:compat_create_mix_condensed_to_neovitae')
})
