// Occultism's natural Otherworld blocks only flip UNCOVERED=true inside Block.playerDestroy().
// Tree-cutting mods (Panda's Falling Trees, HT's TreeChop) call Block.getDrops() /
// Block.dropResources() directly, bypassing playerDestroy() and dropping disguised oak loot even
// when the player has Third Eye or an Otherworld-tier tool.
// Remap covered drops to uncovered drops whenever the loot context's player + tool satisfy
// Occultism's own IOtherworldBlock harvest tier check.

var $OWLootParams = Java.loadClass('net.minecraft.world.level.storage.loot.parameters.LootContextParams')
var $OWPlayer = Java.loadClass('net.minecraft.world.entity.player.Player')
var $OWItemStack = Java.loadClass('net.minecraft.world.item.ItemStack')
var $OWRegistriesLoot = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
var $IOtherworldBlock = Java.loadClass('com.klikli_dev.occultism.common.block.otherworld.IOtherworldBlock')

var OW_DROP_REMAP = {
  'occultism:otherworld_log_natural': {
    'minecraft:oak_log': 'occultism:otherworld_log',
  },
  'occultism:stripped_otherworld_log_natural': {
    'minecraft:stripped_oak_log': 'occultism:stripped_otherworld_log',
  },
  'occultism:otherworld_leaves_natural': {
    'minecraft:oak_leaves': 'occultism:otherworld_leaves_natural',
    'minecraft:oak_sapling': 'occultism:otherworld_sapling_natural',
  },
  'occultism:otherworld_sapling_natural': {
    'minecraft:oak_sapling': 'occultism:otherworld_sapling_natural',
  },
}

LootJS.modifiers(function (event) {
  event
    .addBlockModifier(Object.keys(OW_DROP_REMAP))
    .customAction(function (context, loot) {
      var state = context.getParamOrNull($OWLootParams.BLOCK_STATE)
      if (!state) return
      var block = state.getBlock()
      if (!(block instanceof $IOtherworldBlock)) return
      if (state.getValue($IOtherworldBlock.UNCOVERED)) return

      var entity = context.getParamOrNull($OWLootParams.THIS_ENTITY)
      if (!(entity instanceof $OWPlayer)) return

      var tool = context.getParamOrNull($OWLootParams.TOOL)
      if (!tool) tool = $OWItemStack.EMPTY

      if (block.getPlayerHarvestTier(entity, tool).getLevel() < block.getTier().getLevel()) return

      var blockId = String($OWRegistriesLoot.BLOCK.getKey(block))
      var remap = OW_DROP_REMAP[blockId]
      if (!remap) return

      loot.modifyItems(function (stack) {
        if (stack.isEmpty()) return stack
        var itemId = String($OWRegistriesLoot.ITEM.getKey(stack.getItem()))
        var target = remap[itemId]
        return target ? Item.of(target, stack.getCount()) : stack
      })
    })
})
