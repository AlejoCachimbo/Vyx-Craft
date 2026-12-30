// Cross-mod recipe links for the six Archmage specialized paths.
// Each link replaces one ingredient of a mid- or late-game crafting recipe with a material from another mod in that path.

ServerEvents.recipes(event => {
  // === Battlemage ===
  // Imbuing weapons and combining scrolls on an Arcane Anvil channels Ars Nouveau Source Gem Blocks instead of plain Amethyst Blocks.
  event.replaceInput({ id: 'irons_spellbooks:arcane_anvil' }, 'minecraft:amethyst_block', 'ars_nouveau:source_gem_block')
  // Forging the anti-caster Spellbreaker reinforces its blade with Silent Gear Crimson Steel Ingots instead of Diamonds.
  event.replaceInput({ id: 'irons_spellbooks:spellbreaker' }, '#c:gems/diamond', 'silentgear:crimson_steel_ingot')
  // Heating arcane dishes on a Farmer's Spell Cindersoul Stove uses Apotheosis Gem Dust in its ember core.
  event.replaceInput({ id: 'farmers_spell:cinderous_stove' }, 'irons_spellbooks:cinder_essence', 'apotheosis:gem_dust')

  // === Source Weaver ===
  // Triggering an Ars Nouveau Basic Spell Turret on redstone pulses requires a Create Electron Tube regulator.
  event.replaceInput({ id: 'ars_nouveau:basic_spell_turret' }, '#c:storage_blocks/redstone', 'create:electron_tube')
  // Burning Ars Nouveau ritual tablets in a Ritual Brazier uses Malum Hallowed Gold Ingots to anchor spirit energy.
  event.replaceInput({ id: 'ars_nouveau:ritual_brazier' }, '#c:ingots/gold', 'malum:hallowed_gold_ingot')

  // === Thaumic Scholar ===
  // Binding high-tier Occultism Cyan Chalk fuses Thaumaturge Salis Mundus with Iesnium and Echo dust instead of Glow Ink.
  event.replaceInput({ id: 'occultism:crafting/chalk_cyan_impure' }, 'minecraft:glow_ink_sac', 'thaumaturge:salis_mundus')
  // Running EvilCraft's Sanguinary Environmental Accumulator indoors uses Thaumium Ingots instead of Iron Blocks.
  event.replaceInput({ id: 'evilcraft:crafting/sanguinary_environmental_accumulator' }, '#c:storage_blocks/iron', 'thaumaturge:ingot_thaumium')
  // Tracking your Goety Arca soul network with an Arca Compass uses Thaumium Ingots instead of Ender Pearls.
  event.replaceInput({ id: 'goety:arca_compass' }, '#c:ender_pearls', 'thaumaturge:ingot_thaumium')

  // === Stargazer ===
  // Housing digitized starlight in Applied Astral requires Eternal Starlight Aethersent Ingots instead of Iron.
  event.replaceInput({ id: 'appliedas:lumen_cell_housing' }, '#c:ingots/iron', 'eternal_starlight:aethersent_ingot')
  // Harvesting off-world light with a Stellaris Solar Panel uses an Astral Sorcery Starmetal Ingot instead of Lapis.
  event.replaceInput({ id: 'stellaris:misc/solar_panel' }, 'minecraft:lapis_lazuli', 'astralsorcery:starmetal_ingot')
  // Monitoring sealed habitats with an Ad Astra Oxygen Sensor uses an Iron's Spellbooks Ice Rune instead of a Redstone Block.
  event.replaceInput({ id: 'ad_astra:oxygen_sensor' }, 'minecraft:redstone_block', 'irons_spellbooks:ice_rune')

  // === Hedge Witch ===
  // Weaving a Hexalia Purity Idol to cleanse curses incorporates Vampirism Garlic as a protective ward instead of Salt.
  event.replaceInput({ id: 'hexalia:purity_idol' }, '#hexalia:salt', 'vampirism:garlic')
  // Storing Goety Witch's Brews in a Brew Bag uses a Hexalia Rustic Bottle liner instead of a plain Glass Bottle.
  event.replaceInput({ id: 'goety:brew_bag' }, 'minecraft:glass_bottle', 'hexalia:rustic_bottle')

  // === Grand Enchanter ===
  // Imprinting maxed enchanted books on a Create Printer uses Apotheosis Gem-Fused Slate as its press bed.
  event.replaceInput({ id: 'create_enchantment_industry:crafting/printer' }, '#c:storage_blocks/iron', 'apotheosis:gem_fused_slate')
  // Transcribing exact enchanted books on an Ender IO Enchanter uses Iron's Spellbooks Arcane Ingots instead of Diamonds.
  event.replaceInput({ id: 'enderio:enchanter' }, '#c:gems/diamond', 'irons_spellbooks:arcane_ingot')
  // Mythic affix reforging on an Apotheosis Reforging Table uses Silent Gear Blaze Gold Ingots instead of Nether Bricks.
  event.replaceInput({ id: 'apotheosis:reforging_table' }, 'minecraft:nether_bricks', 'silentgear:blaze_gold_ingot')
})
