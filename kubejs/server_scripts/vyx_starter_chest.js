// Vyx-Craft Unique Max-Space Starter Backpack (Auto-Given on First Join)
// Automatically grants every player their own unique "Vyx-Craft Sovereign Pack"
// (max-space 120-slot / 7-upgrade Netherite Backpack) the first time they enter a world,
// pre-fitted with essential QoL upgrades and pre-packed with every essential mod guide & frontier goodie.
// Tracked per-player via vanilla scoreboard entity tags (survives death, dimension travel, and restarts).

// Pre-installed upgrades (slots 0-3; leaves slots 4-6 open for player customization)
const VYX_STARTER_UPGRADES = [
  'sophisticatedbackpacks:everlasting_upgrade',    // Indestructible (immune to lava, fire, explosions, void)
  'sophisticatedbackpacks:stack_upgrade_tier_2',   // 4x stack limit (256/slot x 120 slots = 30,720 items!)
  'sophisticatedbackpacks:crafting_upgrade',       // Built-in portable crafting grid
  'sophisticatedbackpacks:sleeping_upgrade',       // Built-in portable sleeping bag
]

// Organized neatly by 12-column rows inside the 120-slot (10x12) backpack
// Rows 5-10 (72+ slots) stay completely empty and ready for adventure loot!
const VYX_STARTER_GOODIES = [
  // Row 1 (Slots 0-11): Core Questbook, Navigation, Waystones & Rations
  [0,  'ftbquests:book', 1],
  [1,  'naturescompass:naturescompass', 1],
  [2,  'explorerscompass:explorerscompass', 1],
  [3,  'waystones:warp_stone', 1],
  [4,  'waystones:waystone', 2],
  [5,  'minecraft:spyglass', 1],
  [6,  'minecraft:lantern', 8],
  [7,  'minecraft:torch', 32],
  [8,  'farmersdelight:steak_and_potatoes', 8],
  [9,  'farmersdelight:apple_cider', 4],
  [10, 'minecraft:oak_boat', 1],
  [11, 'minecraft:compass', 1],

  // Row 2 (Slots 12-19): Starter Frontier Tools, Blueprints & Engineering Utilities
  [12, 'minecraft:stone_pickaxe', 1],
  [13, 'minecraft:stone_axe', 1],
  [14, 'minecraft:stone_shovel', 1],
  [15, 'farmersdelight:flint_knife', 1],
  [16, 'silentgear:blueprint_package', 1],
  [17, 'create:wrench', 1],
  [18, 'create:goggles', 1],
  [19, 'minecraft:bundle', 1],
  [20, 'eccentrictome:tome', 1],

  // Row 3 (Slots 24-35): Arcane, Occult & RPG Guide Library
  [24, 'patchouli:guide_book[patchouli:book="apotheosis:apoth_chronicle"]', 1],
  [25, 'patchouli:guide_book[patchouli:book="irons_spellbooks:iss_guide_book"]', 1],
  [26, 'patchouli:guide_book[patchouli:book="l2hostility:hostility_guide"]', 1],
  [27, 'ars_nouveau:worn_notebook', 1],
  [28, 'occultism:dictionary_of_spirits', 1],
  [29, 'malum:encyclopedia_arcana', 1],
  [30, 'evilcraft:origins_of_darkness', 1],
  [31, 'thaumaturge:runed_tablet', 1],
  [32, 'iceandfire:bestiary', 1],
  [33, 'aether:book_of_lore', 1],
  [34, 'eternal_starlight:book', 1],
  [35, 'parcool:parcool_guide', 1],

  // Row 4 (Slots 36-41): Tech, Blood Magic & Gear Guide Library
  [36, 'ae2:guide', 1],
  [37, 'powah:book', 1],
  [38, 'draconicevolution:info_tablet', 1],
  [39, 'silentgear:guide_book', 1],
  [40, 'silentgear:material_book', 1],
  [41, 'neovitae:guide_book', 1],
]

// Loose starter books auto-granted by mods on first join are already inside the Sovereign Pack.
const VYX_DUPLICATE_STARTER_IDS = {
  'ftbquests:book': true,
  'patchouli:guide_book': true,
  'ars_nouveau:worn_notebook': true,
  'occultism:dictionary_of_spirits': true,
  'malum:encyclopedia_arcana': true,
  'evilcraft:origins_of_darkness': true,
  'thaumaturge:runed_tablet': true,
  'iceandfire:bestiary': true,
  'aether:book_of_lore': true,
  'eternal_starlight:book': true,
  'parcool:parcool_guide': true,
  'ae2:guide': true,
  'powah:book': true,
  'draconicevolution:info_tablet': true,
  'silentgear:guide_book': true,
  'silentgear:material_book': true,
  'silentgear:blueprint_package': true,
  'fieldguide:field_guide': true,
  'neovitae:guide_book': true,
}

function vyxSafeItemOf(spec, count) {
  var bracketIdx = spec.indexOf('[')
  var baseId = bracketIdx >= 0 ? spec.substring(0, bracketIdx) : spec
  if (!Item.exists(baseId)) {
    console.warn('[Vyx-Craft Starter Pack] Item does not exist, skipping: ' + spec)
    return null
  }
  return count && count > 1 ? Item.of(spec, count) : Item.of(spec)
}

function vyxBuildStarterBackpack(baseStack) {
  var pack = baseStack.copy()
  try {
    pack = pack.withCustomName(
      Text.of('✦ Vyx-Craft Sovereign Pack ✦').gold().bold().italic(false)
    )
    pack = pack.withLore([
      Text.of('Unique Max-Space Starter Relic · 120 Slots · 7 Upgrade Slots').aqua().italic(false),
      Text.of('Pre-fitted: Everlasting · 4x Stack · Crafting · Sleeping').gray().italic(false),
      Text.of('Pre-packed with Vyx-Craft Guides, Compasses, Waystones & Rations.').lightPurple().italic(false),
    ])

    var BackpackWrapper = Java.loadClass('net.p3pp3rf1y.sophisticatedbackpacks.backpack.wrapper.BackpackWrapper')
    var wrapper = BackpackWrapper.fromStack(pack)
    wrapper.setSlotNumbers(120, 7)
    // Unique Vyx-Craft Astral Obsidian (#1E1338) + Starlight Cyan (#22D3EE) trim
    wrapper.setColors(0x1E1338, 0x22D3EE)
    wrapper.setPersistent(true)

    var upg = wrapper.getUpgradeHandler()
    for (var i = 0; i < VYX_STARTER_UPGRADES.length; i++) {
      try {
        var uStack = vyxSafeItemOf(VYX_STARTER_UPGRADES[i], 1)
        if (uStack && !uStack.isEmpty()) {
          upg.setStackInSlot(i, uStack)
        }
      } catch (e) {
        console.warn('[Vyx-Craft Starter Pack] Skipped upgrade ' + VYX_STARTER_UPGRADES[i] + ': ' + e)
      }
    }
    upg.saveInventory()

    var inv = wrapper.getInventoryHandler()
    for (var j = 0; j < VYX_STARTER_GOODIES.length; j++) {
      var entry = VYX_STARTER_GOODIES[j]
      var slot = entry[0]
      var itemSpec = entry[1]
      var count = entry[2]
      try {
        var gStack = vyxSafeItemOf(itemSpec, count)
        if (gStack && !gStack.isEmpty()) {
          inv.setStackInSlot(slot, gStack)
        }
      } catch (e) {
        console.warn('[Vyx-Craft Starter Pack] Skipped goodie ' + itemSpec + ': ' + e)
      }
    }
    inv.saveInventory()
    return pack
  } catch (e) {
    console.error('[Vyx-Craft Starter Pack] Failed to build starter backpack: ' + e)
    return pack
  }
}

function vyxSweepDuplicateStarterBooks(player) {
  try {
    var inv = player.inventory
    var size = inv.getContainerSize()
    var removed = 0
    for (var i = 0; i < size; i++) {
      var stack = inv.getItem(i)
      if (stack && !stack.isEmpty() && VYX_DUPLICATE_STARTER_IDS[String(stack.id)]) {
        inv.setItem(i, Item.empty)
        removed++
      }
    }
    if (removed > 0) {
      player.sendInventoryUpdate()
    }
  } catch (e) {
    console.warn('[Vyx-Craft Starter Pack] Duplicate book sweep warning: ' + e)
  }
}

function vyxGrantSovereignPack(player, server) {
  try {
    if (!player || !player.isAlive()) return
    if (player.tags.contains('vyx_sovereign_pack')) return

    vyxSweepDuplicateStarterBooks(player)
    var baseStack = Item.of('sophisticatedbackpacks:netherite_backpack')
    var starterPack = vyxBuildStarterBackpack(baseStack)
    player.addTag('vyx_sovereign_pack')
    player.give(starterPack)
    player.sendInventoryUpdate()
    console.info('[Vyx-Craft Starter Pack] Granted Vyx-Craft Sovereign Pack to ' + player.username)

    player.tell(
      Text.of('✦ You received the ').gray()
        .append(Text.of('Vyx-Craft Sovereign Pack').gold().bold())
        .append(Text.of('! Open it for 120 slots (4x stack), all mod guides, compasses, Waystones & starter supplies.').gray())
    )

    // One final sweep 20 ticks later in case any mod grants a delayed advancement book
    server.scheduleInTicks(20, function () {
      if (player && player.isAlive()) {
        vyxSweepDuplicateStarterBooks(player)
      }
    })
  } catch (e) {
    console.error('[Vyx-Craft Starter Pack] Error granting Sovereign Pack: ' + e)
  }
}

PlayerEvents.loggedIn(function (event) {
  var player = event.player
  var server = event.server
  if (!player) return
  if (player.tags.contains('vyx_sovereign_pack')) return

  // Schedule 10 ticks (0.5s) after join so singleplayer/multiplayer Overworld BackpackStorage,
  // player inventory sync, and other mods' first-join hooks have all finished initializing.
  server.scheduleInTicks(10, function () {
    vyxGrantSovereignPack(player, server)
  })
})
