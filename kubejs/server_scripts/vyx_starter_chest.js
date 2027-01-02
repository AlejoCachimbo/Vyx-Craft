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
// All mod guidebooks are pre-packed inside the Eccentric Tome in slot 1,
// leaving Rows 3-10 (96+ slots) completely empty and ready for adventure loot!
const VYX_STARTER_GOODIES = [
  // Row 1 (Slots 0-11): Questbook, Packed Eccentric Tome (slot 1), Navigation, Waystones & Rations
  [0,  'ftbquests:book', 1],
  [2,  'naturescompass:naturescompass', 1],
  [3,  'explorerscompass:explorerscompass', 1],
  [4,  'waystones:warp_stone', 1],
  [5,  'waystones:waystone', 2],
  [6,  'minecraft:spyglass', 1],
  [7,  'minecraft:lantern', 8],
  [8,  'minecraft:torch', 32],
  [9,  'farmersdelight:steak_and_potatoes', 8],
  [10, 'farmersdelight:apple_cider', 4],
  [11, 'minecraft:oak_boat', 1],

  // Row 2 (Slots 12-20): Starter Frontier Tools, Blueprints & Engineering Utilities
  [12, 'minecraft:stone_pickaxe', 1],
  [13, 'minecraft:stone_axe', 1],
  [14, 'minecraft:stone_shovel', 1],
  [15, 'farmersdelight:flint_knife', 1],
  [16, 'silentgear:blueprint_package', 1],
  [17, 'create:wrench', 1],
  [18, 'create:goggles', 1],
  [19, 'minecraft:bundle', 1],
  [20, 'minecraft:compass', 1],
]

// All mod guidebooks packed directly inside the starter Eccentric Tome (slot 1)
const VYX_TOME_BOOKS = [
  'patchouli:guide_book[patchouli:book="apotheosis:apoth_chronicle"]',
  'patchouli:guide_book[patchouli:book="irons_spellbooks:iss_guide_book"]',
  'patchouli:guide_book[patchouli:book="l2hostility:hostility_guide"]',
  'ars_nouveau:worn_notebook',
  'occultism:dictionary_of_spirits',
  'malum:encyclopedia_arcana',
  'evilcraft:origins_of_darkness',
  'thaumaturge:runed_tablet',
  'iceandfire:bestiary',
  'aether:book_of_lore',
  'eternal_starlight:book',
  'neovitae:guide_book',
  'ae2:guide',
  'powah:book',
  'draconicevolution:info_tablet',
  'silentgear:guide_book',
  'silentgear:material_book',
  'immersiveengineering:manual',
  'patchouli:guide_book[patchouli:book="pneumaticcraft:book"]',
  'patchouli:guide_book[patchouli:book="enderio:guide"]',
  'patchouli:guide_book[patchouli:book="goety:black_book"]',
  'patchouli:guide_book[patchouli:book="goety:witches_brew"]',
  'patchouli:guide_book[patchouli:book="ad_astra:astrodux"]',
  'patchouli:guide_book[patchouli:book="divinerpg:divine"]',
  'patchouli:guide_book[patchouli:book="twilightdelight:twilight_guide"]',
  'astralsorcery:tome',
  'hexerei:book_of_shadows',
  'hexalia:verdant_grimoire',
  'wildernature:field_guide',
  'legendary_monsters:guide_book',
  'stellaris:tablet',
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
  'ae2:guide': true,
  'powah:book': true,
  'draconicevolution:info_tablet': true,
  'silentgear:guide_book': true,
  'silentgear:material_book': true,
  'silentgear:blueprint_package': true,
  'wildernature:field_guide': true,
  'legendary_monsters:guide_book': true,
  'stellaris:tablet': true,
  'neovitae:guide_book': true,
  'immersiveengineering:manual': true,
  'astralsorcery:tome': true,
  'hexerei:book_of_shadows': true,
  'hexalia:verdant_grimoire': true,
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

function vyxBuildPackedTome() {
  var tome = vyxSafeItemOf('eccentrictome:tome', 1)
  if (!tome || tome.isEmpty()) return null
  try {
    var Tomes = Java.loadClass('website.eccentric.tome.Tomes')
    for (var i = 0; i < VYX_TOME_BOOKS.length; i++) {
      var bookSpec = VYX_TOME_BOOKS[i]
      try {
        var bookStack = vyxSafeItemOf(bookSpec, 1)
        if (!bookStack || bookStack.isEmpty()) continue
        var nextTome = Tomes.attach(tome, bookStack)
        if (nextTome && !nextTome.isEmpty()) {
          tome = nextTome
        }
      } catch (bookErr) {
        console.warn('[Vyx-Craft Starter Pack] Failed to pack book ' + bookSpec + ': ' + bookErr)
      }
    }
  } catch (e) {
    console.warn('[Vyx-Craft Starter Pack] Eccentric Tome packing skipped: ' + e)
  }
  return tome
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
    var packedTome = vyxBuildPackedTome()
    if (packedTome && !packedTome.isEmpty()) {
      inv.setStackInSlot(1, packedTome)
    }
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

// The entity tag alone is not proof enough (tags can be lost on death/clone),
// so the granted set also lives in server persistent data, keyed by player UUID.
var VYX_STARTER_FLAG_KEY = 'vyx_starter_granted'

function vyxStarterHasFlag(server, uuidStr) {
  try {
    if (!server || !server.persistentData || !server.persistentData.contains(VYX_STARTER_FLAG_KEY)) return false
    var flagObj = JSON.parse(String(server.persistentData.getString(VYX_STARTER_FLAG_KEY) || '{}'))
    return !!(flagObj && flagObj[uuidStr])
  } catch (e) {
    console.error('[Vyx-Craft Starter Pack] Failed to read granted flag: ' + e)
    return false
  }
}

function vyxStarterSetFlag(server, uuidStr) {
  try {
    if (!server || !server.persistentData) return
    var flagObj2 = {}
    if (server.persistentData.contains(VYX_STARTER_FLAG_KEY)) {
      flagObj2 = JSON.parse(String(server.persistentData.getString(VYX_STARTER_FLAG_KEY) || '{}')) || {}
    }
    flagObj2[uuidStr] = true
    server.persistentData.putString(VYX_STARTER_FLAG_KEY, JSON.stringify(flagObj2))
  } catch (e) {
    console.error('[Vyx-Craft Starter Pack] Failed to write granted flag: ' + e)
  }
}

function vyxGrantSovereignPack(player, server) {
  try {
    if (!player || !player.isAlive()) return
    if (player.tags.contains('vyx_sovereign_pack') || vyxStarterHasFlag(server, String(player.uuid))) return

    vyxSweepDuplicateStarterBooks(player)
    var baseStack = Item.of('sophisticatedbackpacks:netherite_backpack')
    var starterPack = vyxBuildStarterBackpack(baseStack)
    player.addTag('vyx_sovereign_pack')
    vyxStarterSetFlag(server, String(player.uuid))
    player.give(starterPack)
    player.sendInventoryUpdate()
    console.info('[Vyx-Craft Starter Pack] Granted Vyx-Craft Sovereign Pack to ' + player.username)

    player.tell(
      Text.of('✦ You received the ').gray()
        .append(Text.of('Vyx-Craft Sovereign Pack').gold().bold())
        .append(Text.of('! It holds all mod guides, compasses, Waystones and starter supplies.').gray())
    )
    // The four keys every new player needs, once.
    player.tell(
      Text.of('B').gold().append(Text.of(' backpack · ').gray())
        .append(Text.of('J').gold()).append(Text.of(' quests · ').gray())
        .append(Text.of('Shift+J').gold()).append(Text.of(' team · ').gray())
        .append(Text.of('Ctrl+J').gold()).append(Text.of(' claim land').gray())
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
  if (player.tags.contains('vyx_sovereign_pack')) {
    // Backfill the server-side flag for players granted before it existed.
    vyxStarterSetFlag(server, String(player.uuid))
    return
  }
  if (vyxStarterHasFlag(server, String(player.uuid))) return

  // Schedule 10 ticks (0.5s) after join so singleplayer/multiplayer Overworld BackpackStorage,
  // player inventory sync, and other mods' first-join hooks have all finished initializing.
  // Look the player up again: after a disconnect in between, the old object would swallow the pack.
  var joinUuid = String(player.uuid)
  server.scheduleInTicks(10, function () {
    var online = server.players
    for (var onlineIdx = 0; onlineIdx < online.size(); onlineIdx++) {
      if (String(online.get(onlineIdx).uuid) === joinUuid) {
        vyxGrantSovereignPack(online.get(onlineIdx), server)
        return
      }
    }
  })
})
