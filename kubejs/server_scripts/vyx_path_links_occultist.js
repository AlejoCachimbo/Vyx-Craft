// Vyx-Craft Occultist Path Recipe Links (NeoForge 1.21.1 · KubeJS 7)
// Cross-mod ingredient links spread across the six Occultist paths so allied
// mods reinforce each other at mid and late milestones without gating starters.

ServerEvents.recipes(event => {
  // === Vampire Lord ===
  // Altar of Infusion channels Graveyard Dark Iron instead of plain gold for higher vampire rituals.
  event.replaceInput({ id: 'vampirism:vampire/altar_infusion' }, '#c:ingots/gold', 'graveyard:dark_iron_ingot')
  // Blood Grinder feeds organs through a Create Chute instead of a vanilla hopper, linking blood extraction to Create logistics.
  event.replaceInput({ id: 'vampirism:general/blood_grinder' }, 'minecraft:hopper', 'create:chute')
  // Iron's Vampiric Spell Book binds its covers with Vampirism Blood-Infused Iron instead of generic Arcane Ingots.
  event.replaceInput({ id: 'irons_spellbooks:cursed_doll_spell_book' }, 'irons_spellbooks:arcane_ingot', 'vampirism:blood_infused_iron_ingot')

  // === Alpha Werewolf ===
  // Improved Wolfsbane Diffuser blends Hexerei Moon Dust brewed under a full moon instead of plain planks.
  event.replaceInput({ id: 'werewolves:wolfsbane_diffuser_improved' }, '#minecraft:planks', 'hexerei:moon_dust')
  // Hexalia Ghostveil is lined with Werewolf Pelts instead of plain leather, linking lycanthrope hunts to herbal stealth gear.
  event.replaceInput({ id: 'hexalia:ghostveil' }, 'minecraft:leather', 'werewolves:pelt')

  // === Necromancer ===
  // Goety Totem of Souls anchors its soul reservoir with a Corail Tombstone Impregnated Diamond instead of a soul lantern.
  event.replaceInput({ id: 'goety:totem_of_souls' }, 'minecraft:soul_lantern', 'tombstone:impregnated_diamond')
  // Goety Focus Bag is stitched with Malum Soulwoven Silk instead of gold to hold Necroturgy focuses.
  event.replaceInput({ id: 'goety:focus_bag' }, '#c:ingots/gold', 'malum:soulwoven_silk')
  // Born in Chaos Bonescaller Staff channels Goety Ectoplasm instead of plain bones to raise undead allies.
  event.replaceInput({ id: 'born_in_chaos_v1:staffofthe_summoner_k' }, 'minecraft:bone', 'goety:ectoplasm')

  // === Blood Mage ===
  // EvilCraft Promise of Tenacity II binds a NeoVitae Tabula Robur instead of an ender pearl, uniting both blood-infusion lines.
  event.replaceInput({ id: 'evilcraft:crafting/promise_tier_2' }, '#c:ender_pearls', 'neovitae:tabula_robur')
  // NeoVitae Ritual Diviner uses a Thaumaturge Thaumium Ingot as its core rod instead of a wooden stick.
  event.replaceInput({ id: 'neovitae:ritual_diviner' }, '#c:rods/wooden', 'thaumaturge:ingot_thaumium')
  // EvilCraft Purifier channels enchantment stripping through an Apotheosis Gem-Fused Slate instead of a Dark Block.
  event.replaceInput({ id: 'evilcraft:crafting/purifier' }, 'evilcraft:dark_block', 'apotheosis:gem_fused_slate')

  // === Soul Reaper ===
  // Forbidden & Arcanus Soul Extractor focuses soul harvesting through Malum Refined Soulstone instead of a quartz block.
  event.replaceInput({ id: 'forbidden_arcanus:soul_extractor' }, 'minecraft:quartz_block', 'malum:refined_soulstone')
  // Forbidden & Arcanus Corrupti Dust blends Graveyard Corruption instead of nether wart for dark forging.
  event.replaceInput({ id: 'forbidden_arcanus:corrupti_dust' }, 'minecraft:nether_wart', 'graveyard:corruption')
  // EvilCraft Vengeance Pickaxe is forged with Malum Soulstained Steel instead of diamonds to join malice and spirit smithing.
  event.replaceInput({ id: 'evilcraft:crafting/vengeance_pickaxe' }, '#c:gems/diamond', 'malum:soul_stained_steel_ingot')

  // === Demonologist ===
  // Occultism Impure Red Chalk for Afrit and Marid pentacles binds a Malum Infernal Spirit instead of redstone dust.
  event.replaceInput({ id: 'occultism:crafting/chalk_red_impure' }, '#c:dusts/redstone', 'malum:infernal_spirit')
  // Occultism Inert Storage Accessor uses a Thaumaturge Thaumium Ingot instead of silver to stabilize remote dimensional access.
  event.replaceInput({ id: 'occultism:crafting/storage_remote_inert' }, '#c:ingots/silver', 'thaumaturge:ingot_thaumium')
})
