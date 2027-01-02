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

// Shared reload-safe hook tables allocated in startup_scripts (never assign global.X = ... in server/client scripts).
global.VYX_WAYPOINT_SYNC = global.VYX_WAYPOINT_SYNC || {}
global.VYX_SKILLS_HOOKS = global.VYX_SKILLS_HOOKS || {}
global.VYX_ATMOSPHERE_HOOKS = global.VYX_ATMOSPHERE_HOOKS || {}
global.VYX_CLIENT_STATUS = global.VYX_CLIENT_STATUS || {}
global.VYX_FEAST_EXTRA_MEALS = global.VYX_FEAST_EXTRA_MEALS || [
  'hybrid_aquatic:cooked_clam',
  'hybrid_aquatic:cooked_crab',
  'hybrid_aquatic:cooked_crayfish',
  'hybrid_aquatic:cooked_fish_meat',
  'hybrid_aquatic:cooked_fish_steak',
  'hybrid_aquatic:cooked_lobster',
  'hybrid_aquatic:cooked_lobster_tail',
  'hybrid_aquatic:cooked_mussel',
  'hybrid_aquatic:cooked_shrimp',
  'hybrid_aquatic:cooked_tentacle',
]

// NeoForge PlayerChangedDimensionEvent bridge for waypoint & atmosphere resync (warn only in startup scripts).
try {
  var VyxItemsDimChangeEvent = Java.loadClass('net.neoforged.neoforge.event.entity.player.PlayerEvent$PlayerChangedDimensionEvent')
  NativeEvents.onEvent(VyxItemsDimChangeEvent, event => {
    try {
      if (global.VYX_WAYPOINT_SYNC && typeof global.VYX_WAYPOINT_SYNC.onDimChange === 'function') {
        global.VYX_WAYPOINT_SYNC.onDimChange(event)
      }
    } catch (we) {
      console.warn('[Vyx Items] waypoint onDimChange error: ' + we)
    }
    try {
      if (global.VYX_ATMOSPHERE_HOOKS && typeof global.VYX_ATMOSPHERE_HOOKS.onDimChange === 'function') {
        global.VYX_ATMOSPHERE_HOOKS.onDimChange(event)
      }
    } catch (ae) {
      console.warn('[Vyx Items] atmosphere onDimChange error: ' + ae)
    }
  })
} catch (e) {
  console.warn('[Vyx Items] PlayerChangedDimensionEvent bridge unavailable: ' + e)
}
