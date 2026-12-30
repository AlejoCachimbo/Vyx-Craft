// Vyx-Craft repairs for add-ons that ship broken data.
// A tag that lists one id that does not exist is dropped whole by the game, which would
// switch off every enchantable armour piece, all relics and the aquatic mob rules.

ServerEvents.tags('item', event => {
  event.remove('minecraft:enchantable/equippable', 'darkermagic:whispers_staff')
  event.remove('relics:relics', 'reliquified_irons_spells_and_spellbooks:bloodied_voodoo_doll')
})

ServerEvents.tags('entity_type', event => {
  event.remove('minecraft:aquatic', 'species:tide_monk')
  event.remove('minecraft:not_scary_for_pufferfish', 'species:tide_monk')
})
