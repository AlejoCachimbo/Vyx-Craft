// Vyx-Craft Custom Progression Keys & Tier Catalysts
// Textures live in kubejs/assets/vyx/textures/item/<id>.png

StartupEvents.registry('item', event => {
  event.create('vyx:twilight_key')
    .displayName('Twilight Realm Key')
    .rarity('uncommon')
    .glow(true)
    .tooltip('§7Toss into a 2x2 flower-ringed water pool to open the Twilight Forest.')
    .tooltip('§8Craftable via any Tier 1 Playstyle or pure exploration.')

  event.create('vyx:tier_1_catalyst')
    .displayName('Frontier Tier Catalyst (Tier 1)')
    .rarity('common')
    .glow(true)
    .tooltip('§7Synthesized from any Tier 1 Tech, Wizardry, Dark, Bruiser, or Colony path.')

  event.create('vyx:tier_2_catalyst')
    .displayName('Skyfire Tier Catalyst (Tier 2)')
    .rarity('uncommon')
    .glow(true)
    .tooltip('§7Synthesized from any Tier 2 Tech, Wizardry, Dark, Bruiser, or Colony path.')

  event.create('vyx:tier_3_catalyst')
    .displayName('Starlit Tier Catalyst (Tier 3)')
    .rarity('rare')
    .glow(true)
    .tooltip('§7Synthesized from any Tier 3 Tech, Wizardry, Dark, Bruiser, or Colony path.')

  event.create('vyx:tier_4_catalyst')
    .displayName('Abyssal Tier Catalyst (Tier 4)')
    .rarity('epic')
    .glow(true)
    .tooltip('§7Synthesized from any Tier 4 Tech, Wizardry, Dark, Bruiser, or Colony path.')

  event.create('vyx:tier_5_catalyst')
    .displayName('Astral Singularity Catalyst (Tier 5)')
    .rarity('epic')
    .glow(true)
    .tooltip('§7Endgame convergence catalyst for Orbital & Chaos mastery.')
})
