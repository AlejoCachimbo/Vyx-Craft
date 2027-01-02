// Vyx-Craft Realm Subtitles & First-Entry Lore Whispers (NeoForge 1.21.1 · KubeJS 7)
// Pairs Traveler's Titles dimension banners with Vyx progression tier, realm tagline,
// and resident Ascendant cues, plus a one-time atmospheric lore whisper on first entry.
// Strictly server-local state (never assigns global.* in a server script).

const VYX_REALM_CHECK_INTERVAL = 20 // 1 second

const VYX_REALM_INFO = {
  'minecraft:overworld': {
    color: 0xE8F4E5,
    subtitle: 'Tier 1 · Frontier Homeworld · Ascendant: Thalassor (Oceans)',
    whisper: null,
  },
  'minecraft:the_nether': {
    color: 0xE04826,
    subtitle: 'Tier 2 · Caldera of Cinders · Ascendant: Cinderlord Azhgar',
    whisper: 'Heat shimmers across basalt wastes; somewhere beneath the lava seas, Cinderlord Azhgar waits.',
    sound: 'minecraft:ambient.nether_wastes.mood',
  },
  'minecraft:the_end': {
    color: 0xA864F5,
    subtitle: 'Tier 4–5 · Shattered Void · Ascendants: Vesper & VYX, the Convergence',
    whisper: 'Distance folds above the starless chasm. Both Vesper and the Convergence answer here.',
    sound: 'minecraft:block.portal.travel',
  },
  'twilightforest:twilight_forest': {
    color: 0x4FD1B5,
    subtitle: 'Tier 1–2 · Canopy of Eternal Dusk · Ascendant: Oberyx, the Briar King',
    whisper: 'A perpetual dusk hangs over gnarled spires; ancient roots stir beneath the moss.',
    sound: 'minecraft:block.amethyst_block.chime',
  },
  'aether:the_aether': {
    color: 0xDCEEFF,
    subtitle: 'Tier 1–2 · Archipelagos of Sky & Cloud · Ascendant: Zephyrion',
    whisper: 'High winds sweep sunlit holystone bridges where cloud-giants and sky-wyrms drift.',
    sound: 'minecraft:block.amethyst_block.chime',
  },
  'undergarden:undergarden': {
    color: 0x78C257,
    subtitle: 'Tier 3 · Subterranean Spore Cavern · Ascendant: Morgrath, the Rotking',
    whisper: 'Damp air thick with glowing spores—the Rotking rules every root beneath the bedrock.',
    sound: 'minecraft:ambient.cave',
  },
  'eternal_starlight:starlight': {
    color: 0x6E9EFF,
    subtitle: 'Tier 3 · Realm of Perpetual Starfall · Ascendant: Astraea',
    whisper: 'Shattered constellations drift overhead; Astraea remembers the sky before it fell.',
    sound: 'minecraft:block.amethyst_block.chime',
  },
  'deeperdarker:otherside': {
    color: 0x2EF2E0,
    subtitle: 'Tier 4 · Silent Sculk Abyss · Ascendant: The Hollow Choir',
    whisper: 'Every footstep wakes the gloomslate. Listen closely—the Hollow Choir hears you first.',
    sound: 'minecraft:entity.warden.ambient',
  },
  'thaumaturge:outer_lands': {
    color: 0xB45CFF,
    subtitle: 'Tier 4 · Labyrinth Between Worlds · Ascendant: Yth\'agul',
    whisper: 'Geometry bends behind eldritch stone. Yth\'agul watches every seam pried open.',
    sound: 'minecraft:ambient.cave',
  },
  'neovitae:dungeon': {
    color: 0xC92A3E,
    subtitle: 'Tier 3 · Crimson Demon Labyrinth · Ascendant: Haemarch',
    whisper: 'Iron echoes down blood-lit corridors where Haemarch answers ancient pacts.',
    sound: 'minecraft:ambient.crimson_forest.mood',
  },
  'create_abyss:abyss': {
    color: 0x2E7FA8,
    subtitle: 'Tier 3 · The Sunken Trench · Deep-Sea Expedition',
    whisper: 'Crushing currents swallow the surface light; distant leviathan songs vibrate the hull.',
    sound: 'minecraft:ambient.underwater.enter',
  },

  // DivineRPG Realms
  'divinerpg:iceika': {
    color: 0x9EE8FF,
    subtitle: 'Tier 2 · Eternal Nocturnal Winter · Divine Realm',
    whisper: 'Bitter gales scour frozen timber under an endless winter sky.',
    sound: 'minecraft:block.powder_snow.step',
  },
  'divinerpg:arcana': {
    color: 0xB894FF,
    subtitle: 'Tier 3 · Sealed Halls of Arcana · Divine Dungeon',
    whisper: 'Enchanted wards seal every archway; bring steel and patience into the labyrinth.',
    sound: 'minecraft:block.enchantment_table.use',
  },
  'divinerpg:eden': {
    color: 0xF5D76E,
    subtitle: 'Tier 3 · Golden Sunlit Meadow · Divine Twilight I',
    whisper: 'Golden leaves drift across floating plateaus—the first threshold of the Divine realms.',
    sound: 'minecraft:block.amethyst_block.chime',
  },
  'divinerpg:wildwood': {
    color: 0x4A90D9,
    subtitle: 'Tier 3 · Azure Canopy · Divine Twilight II',
    whisper: 'Cobalt boughs tower over wild twilight beasts stalking the glades.',
    sound: 'minecraft:block.amethyst_block.chime',
  },
  'divinerpg:apalachia': {
    color: 0xD472F5,
    subtitle: 'Tier 4 · Amethyst Dusk · Divine Twilight III',
    whisper: 'Violet starlight suffuses the soil; darker guardians patrol the horizon.',
    sound: 'minecraft:block.amethyst_block.chime',
  },
  'divinerpg:skythern': {
    color: 0xE6EEFF,
    subtitle: 'Tier 4 · Pale Cloud-Peaks · Divine Twilight IV',
    whisper: 'Bone-white cliffs hang above an abyssal drop; only the seasoned endure Skythern.',
    sound: 'minecraft:block.amethyst_block.chime',
  },
  'divinerpg:mortum': {
    color: 0xB83B3B,
    subtitle: 'Tier 4 · Shadowed Citadel · Divine Twilight V',
    whisper: 'Light refuses to linger in Mortum. Every shadow hides an ancient twilight demon.',
    sound: 'minecraft:ambient.cave',
  },
  'divinerpg:vethea': {
    color: 0xE872B8,
    subtitle: 'Tier 5 · Four-Tiered Dreamworld · Divine Nightmare',
    whisper: 'You cross into a waking dream where familiar gear yields to Vethean relics.',
    sound: 'minecraft:block.portal.travel',
  },

  // Planetary Surfaces
  'ad_astra:moon': {
    color: 0xCFD8E3,
    subtitle: 'Tier 5 · Airless Lunar Regolith · Low-Gravity Frontier',
    whisper: 'Dead silence settles over pale craters; check your oxygen seals.',
    sound: 'minecraft:block.beacon.ambient',
  },
  'stellaris:moon': {
    color: 0xCFD8E3,
    subtitle: 'Tier 5 · Airless Lunar Regolith · Low-Gravity Frontier',
    whisper: 'Dead silence settles over pale craters; check your oxygen seals.',
    sound: 'minecraft:block.beacon.ambient',
  },
  'ad_astra:mars': {
    color: 0xE87A54,
    subtitle: 'Tier 5 · Red Rust Canyons · Ascendant: Ares Prime',
    whisper: 'Rust dust scours the ridges where Ares Prime claims the canyons.',
    sound: 'minecraft:block.beacon.ambient',
  },
  'stellaris:mars': {
    color: 0xE87A54,
    subtitle: 'Tier 5 · Red Rust Canyons · Ascendant: Ares Prime',
    whisper: 'Rust dust scours the ridges where Ares Prime claims the canyons.',
    sound: 'minecraft:block.beacon.ambient',
  },
  'ad_astra:venus': {
    color: 0xF2C94C,
    subtitle: 'Tier 5 · Acidic Sulphur Wastes · Ascendant: Ishtar',
    whisper: 'Golden acid haze chokes the sky; Ishtar rules the molten sulphur basins.',
    sound: 'minecraft:block.beacon.ambient',
  },
  'stellaris:venus': {
    color: 0xF2C94C,
    subtitle: 'Tier 5 · Acidic Sulphur Wastes · Ascendant: Ishtar',
    whisper: 'Golden acid haze chokes the sky; Ishtar rules the molten sulphur basins.',
    sound: 'minecraft:block.beacon.ambient',
  },
  'ad_astra:mercury': {
    color: 0xD4C4B0,
    subtitle: 'Tier 5 · Scorched Solar Terminator · Ascendant: Hermaion',
    whisper: 'Blinding solar glare bakes the basalt crust—Hermaion races the terminator line.',
    sound: 'minecraft:block.beacon.ambient',
  },
  'stellaris:mercury': {
    color: 0xD4C4B0,
    subtitle: 'Tier 5 · Scorched Solar Terminator · Ascendant: Hermaion',
    whisper: 'Blinding solar glare bakes the basalt crust—Hermaion races the terminator line.',
    sound: 'minecraft:block.beacon.ambient',
  },
  'ad_astra:glacio': {
    color: 0x8CE6FF,
    subtitle: 'Tier 5 · Cryogenic Ice World · Ascendant: Jove',
    whisper: 'Crystalline frost sweeps the outer frontier under a razor-bright sun.',
    sound: 'minecraft:block.beacon.ambient',
  },
  'stellaris:jupiter': {
    color: 0xE8A87C,
    subtitle: 'Tier 5 · Gas-Giant Storm Deck · Ascendant: Jove',
    whisper: 'Endless cyclonic thunder rolls beneath the deck; Jove holds the eye of the storm.',
    sound: 'minecraft:block.beacon.ambient',
  },

  // Orbital Vacuum Dimensions
  'ad_astra:earth_orbit': {
    color: 0xB8C9E8,
    subtitle: 'Orbit · Zero-G Vacuum · Overworld Station',
    whisper: 'The atmosphere falls away into silent starlight.',
  },
  'ad_astra:moon_orbit': {
    color: 0xB8C9E8,
    subtitle: 'Orbit · Zero-G Vacuum · Lunar High Orbit',
    whisper: 'Pale lunar craters rotate silently below.',
  },
  'ad_astra:mars_orbit': {
    color: 0xB8C9E8,
    subtitle: 'Orbit · Zero-G Vacuum · Martian High Orbit',
    whisper: 'A rust-red sphere hangs suspended in the black.',
  },
  'ad_astra:venus_orbit': {
    color: 0xB8C9E8,
    subtitle: 'Orbit · Zero-G Vacuum · Venusian High Orbit',
    whisper: 'Thick golden storm bands churn beneath your hull.',
  },
  'ad_astra:mercury_orbit': {
    color: 0xB8C9E8,
    subtitle: 'Orbit · Zero-G Vacuum · Inner Solar Orbit',
    whisper: 'Fierce solar light glints across the station plating.',
  },
  'ad_astra:glacio_orbit': {
    color: 0xB8C9E8,
    subtitle: 'Orbit · Zero-G Vacuum · Outer Cryo Orbit',
    whisper: 'A frozen blue world glimmers against deep space.',
  },
  'stellaris:earth_orbit': {
    color: 0xB8C9E8,
    subtitle: 'Orbit · Zero-G Vacuum · Overworld Station',
    whisper: 'The atmosphere falls away into silent starlight.',
  },
  'stellaris:mars_orbit': {
    color: 0xB8C9E8,
    subtitle: 'Orbit · Zero-G Vacuum · Martian High Orbit',
    whisper: 'A rust-red sphere hangs suspended in the black.',
  },
  'stellaris:venus_orbit': {
    color: 0xB8C9E8,
    subtitle: 'Orbit · Zero-G Vacuum · Venusian High Orbit',
    whisper: 'Thick golden storm bands churn beneath your hull.',
  },
  'stellaris:mercury_orbit': {
    color: 0xB8C9E8,
    subtitle: 'Orbit · Zero-G Vacuum · Inner Solar Orbit',
    whisper: 'Fierce solar light glints across the station plating.',
  },

  // Pocket Dimensions
  'ae2:spatial_storage': {
    color: 0x66E3FF,
    subtitle: 'Pocket · Applied Energistics Spatial Cell',
    whisper: 'Matter held static inside a crystalline storage lattice.',
  },
  'irons_spellbooks:pocket_dimension': {
    color: 0xC494F5,
    subtitle: 'Pocket · Arcane Sanctuary',
    whisper: 'A quiet refuge folded outside mortal space.',
  },
  'ars_nouveau:jar': {
    color: 0xD8B4FE,
    subtitle: 'Pocket · Containment Jar',
    whisper: 'Curved glass encloses a miniature sanctuary.',
  },
}

const vyxLastDimByUuid = {}

function vyxHasSeenRealmLore(player, dimId) {
  try {
    var raw = String(player.persistentData.getString('vyx_realm_lore_seen') || '')
    if (!raw) return false
    var parts = raw.split(',')
    for (var i = 0; i < parts.length; i++) {
      if (parts[i] === dimId) return true
    }
  } catch (e) {}
  return false
}

function vyxMarkRealmLoreSeen(player, dimId) {
  try {
    var raw = String(player.persistentData.getString('vyx_realm_lore_seen') || '')
    var parts = raw ? raw.split(',') : []
    if (parts.indexOf(dimId) < 0) {
      parts.push(dimId)
      player.persistentData.putString('vyx_realm_lore_seen', parts.join(','))
    }
  } catch (e) {}
}

function vyxSendRealmEntryCue(server, player, dimId) {
  var info = VYX_REALM_INFO[dimId]
  if (!info) return
  try {
    player.displayClientMessage(Component.literal(info.subtitle).color(info.color), true)
    if (info.whisper && !vyxHasSeenRealmLore(player, dimId)) {
      vyxMarkRealmLoreSeen(player, dimId)
      player.tell(
        Component.literal('✦ ').color(info.color)
          .append(Component.literal(info.whisper).gray().italic())
      )
      if (info.sound) {
        server.runCommandSilent(
          'execute as ' + String(player.username) + ' at @s run playsound ' + info.sound + ' ambient @s ~ ~ ~ 0.55 1.0'
        )
      }
    }
  } catch (e) {}
}

PlayerEvents.loggedIn(event => {
  try {
    var player = event.player
    if (!player || !player.level) return
    var dimId = String(player.level.dimension)
    vyxLastDimByUuid[String(player.uuid)] = dimId
    if (dimId === 'minecraft:overworld') {
      vyxMarkRealmLoreSeen(player, dimId)
    }
  } catch (e) {}
})

PlayerEvents.loggedOut(event => {
  try {
    if (event.player) {
      delete vyxLastDimByUuid[String(event.player.uuid)]
    }
  } catch (e) {}
})

ServerEvents.tick(event => {
  var server = event.server
  if (server.tickCount % VYX_REALM_CHECK_INTERVAL !== 0) return
  try {
    var ps = server.players
    var n = typeof ps.size === 'function' ? Number(ps.size()) : ps.length
    for (var i = 0; i < n; i++) {
      var p = typeof ps.get === 'function' ? ps.get(i) : ps[i]
      if (!p || p.isRemoved() || !p.level) continue
      var uuid = String(p.uuid)
      var curDim = String(p.level.dimension)
      var prevDim = vyxLastDimByUuid[uuid]
      if (prevDim === undefined) {
        vyxLastDimByUuid[uuid] = curDim
        continue
      }
      if (prevDim !== curDim) {
        vyxLastDimByUuid[uuid] = curDim
        vyxSendRealmEntryCue(server, p, curDim)
      }
    }
  } catch (e) {}
})
