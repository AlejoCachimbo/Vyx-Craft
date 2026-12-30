// Vyx-Craft boss registry: the ONE place that says what a boss is.
// Server scripts read global.VYX_BOSSES (scaling, hit caps, boss bars, party scaling).
// `global` can only be assigned from startup scripts; assigning it in a server script aborts that file.
//
// Fields
//   tier    1-5 progression tier (see VYX_BOSS_TIER_STATS)
//   native  true if the mod already draws its own boss bar (never add a second one)
//   mini    mini-boss: scaled gently, bar only while it is fighting
//   hp/dmg  optional override of the tier's effective multiplier (for bosses with huge stock stats)
//   color   BossBarColor for bosses that get a Vyx bar: PINK BLUE RED GREEN YELLOW PURPLE WHITE
//   noCap   true to skip the single-hit damage cap (boss has its own shield mechanic)

global.VYX_BOSS_TIER_STATS = {
  1: { hp: 1.20, dmg: 1.12, armorAdd: 2, hitCap: 0 },
  2: { hp: 1.85, dmg: 1.45, armorAdd: 4, hitCap: 0 },
  3: { hp: 2.75, dmg: 1.80, armorAdd: 6, hitCap: 0.20 },
  4: { hp: 3.85, dmg: 2.15, armorAdd: 8, hitCap: 0.15 },
  5: { hp: 5.00, dmg: 2.55, armorAdd: 10, hitCap: 0.12 },
}

global.VYX_BOSSES = {
  // ===== Tier 1: Frontier =====
  'mowziesmobs:ferrous_wroughtnaut': { tier: 1, native: true },
  'mowziesmobs:umvuthi': { tier: 1, native: true },
  'mobs_of_mythology:automaton': { tier: 1, color: 'YELLOW' },
  'bosses_of_mass_destruction:void_blossom': { tier: 1, native: true },
  'block_factorys_bosses:pirate_captain': { tier: 1, color: 'RED' },
  'block_factorys_bosses:yeti': { tier: 1, native: true },
  'twilightforest:naga': { tier: 1, native: true },
  'twilightforest:lich': { tier: 1, native: true },
  'twilightforest:minoshroom': { tier: 1, native: true },
  'aether:slider': { tier: 1, native: true },
  'eternal_starlight:the_gatekeeper': { tier: 1, native: true },
  'legendary_monsters:cloud_golem': { tier: 1, native: true },
  'legendary_monsters:skeletosaurus': { tier: 1, color: 'WHITE' },
  'legendary_monsters:dune_sentinel': { tier: 1, color: 'YELLOW' },
  'mutantmonsters:mutant_zombie': { tier: 1, mini: true, color: 'GREEN' },
  'mutantmonsters:mutant_creeper': { tier: 1, mini: true, color: 'GREEN' },
  'mutantmonsters:mutant_skeleton': { tier: 1, mini: true, color: 'WHITE' },
  'mobs_of_mythology:basilisk': { tier: 1, mini: true, color: 'GREEN' },
  'born_in_chaos_v1:sir_pumpkinhead': { tier: 1, mini: true, color: 'YELLOW' },
  'born_in_chaos_v1:missioner': { tier: 1, mini: true, color: 'PURPLE' },
  'born_in_chaos_v1:mother_spider': { tier: 1, mini: true, color: 'RED' },
  'thaumaturge:cultist_leader': { tier: 1, mini: true, color: 'RED' },
  'iceandfire:cyclops': { tier: 1, mini: true, color: 'YELLOW' },
  'iceandfire:gorgon': { tier: 1, mini: true, color: 'GREEN' },

  // ===== Tier 2: Skyfire =====
  'mowziesmobs:frostmaw': { tier: 2, native: true },
  'mowziesmobs:sculptor': { tier: 2, native: true },
  'aquamirae:captain_cornelia': { tier: 2, native: true },
  'aquamirae:maze_mother': { tier: 2, color: 'BLUE' },
  'bosses_of_mass_destruction:lich': { tier: 2, native: true },
  'block_factorys_bosses:sandworm': { tier: 2, native: true },
  'block_factorys_bosses:kraken': { tier: 2, native: true },
  'graveyard:lich': { tier: 2, native: true },
  'born_in_chaos_v1:lord_pumpkinhead': { tier: 2, native: true },
  'born_in_chaos_v1:krampus': { tier: 2, color: 'RED' },
  'twilightforest:knight_phantom': { tier: 2, native: true },
  'twilightforest:hydra': { tier: 2, native: true },
  'twilightforest:ur_ghast': { tier: 2, native: true },
  'twilightforest:alpha_yeti': { tier: 2, native: true },
  'twilightforest:snow_queen': { tier: 2, native: true },
  'aether:valkyrie_queen': { tier: 2, native: true },
  'aether:sun_spirit': { tier: 2, native: true },
  'deep_aether:eots_controller': { tier: 2, native: true },
  'legendary_monsters:frostbitten_golem': { tier: 2, color: 'BLUE' },
  'legendary_monsters:overgrown_colossus': { tier: 2, color: 'GREEN' },
  'legendary_monsters:ancient_guardian': { tier: 2, color: 'BLUE' },
  'legendary_monsters:posessed_paladin': { tier: 2, native: true },
  'legendary_monsters:warped_fungussus': { tier: 2, color: 'BLUE' },
  'cataclysm:netherite_monstrosity': { tier: 2, native: true },
  'irons_spellbooks:dead_king': { tier: 2, native: true, hp: 1.5 },
  'illagerinvasion:invoker': { tier: 2, native: true },
  'ars_nouveau:wilden_boss': { tier: 2, native: true, hp: 1.0 },
  'species:cruncher': { tier: 2, native: true, hp: 1.3 },
  'mutantmonsters:mutant_enderman': { tier: 2, mini: true, color: 'PURPLE' },
  'friendsandfoes:wildfire': { tier: 2, mini: true, color: 'YELLOW' },
  'iceandfire:hydra': { tier: 2, mini: true, color: 'GREEN' },
  'cataclysm:amethyst_crab': { tier: 2, mini: true, color: 'PURPLE' },
  'cataclysm:kobolediator': { tier: 2, mini: true, color: 'YELLOW' },
  'cataclysm:wadjet': { tier: 2, mini: true, color: 'YELLOW' },
  'cataclysm:coralssus': { tier: 2, mini: true, color: 'PINK' },
  'cataclysm:clawdian': { tier: 2, mini: true, color: 'BLUE' },
  'cataclysm:aptrgangr': { tier: 2, mini: true, color: 'BLUE' },
  'thaumaturge:taintacle_giant': { tier: 2, mini: true, color: 'PURPLE' },
  'thaumaturge:cultist_portal_greater': { tier: 2, color: 'RED', hp: 1.0 },

  // ===== Tier 3: Perilous =====
  'undergarden:forgotten_guardian': { tier: 3, color: 'GREEN' },
  'eternal_starlight:starlight_golem': { tier: 3, native: true },
  'eternal_starlight:lunar_monstrosity': { tier: 3, native: true },
  'eternal_starlight:permafrost': { tier: 3, color: 'BLUE' },
  'eternal_starlight:solar_creeper': { tier: 3, native: true },
  'bosses_of_mass_destruction:gauntlet': { tier: 3, native: true },
  'block_factorys_bosses:underworld_knight': { tier: 3, native: true },
  'block_factorys_bosses:infernal_dragon': { tier: 3, native: true },
  'darkdoppelganger:dark_doppelganger': { tier: 3, native: true, hp: 1.0, dmg: 1.0 },
  'legendary_monsters:withered_abomination': { tier: 3, color: 'PURPLE' },
  'legendary_monsters:lava_eater': { tier: 3, color: 'RED' },
  'legendary_monsters:shulker_mimic': { tier: 3, color: 'PINK' },
  'cataclysm:ancient_remnant': { tier: 3, native: true },
  'cataclysm:maledictus': { tier: 3, native: true },
  'cataclysm:the_leviathan': { tier: 3, native: true },
  'cataclysm:scylla': { tier: 3, native: true },
  'minecraft:wither': { tier: 3, native: true, hp: 1.85, dmg: 1.45 },
  'iceandfire:fire_dragon': { tier: 3, hp: 1.35, dmg: 1.25, color: 'RED' },
  'iceandfire:ice_dragon': { tier: 3, hp: 1.35, dmg: 1.25, color: 'BLUE' },
  'iceandfire:lightning_dragon': { tier: 3, hp: 1.35, dmg: 1.25, color: 'PURPLE' },
  'irons_spellbooks:fire_boss': { tier: 3, native: true, hp: 1.5 },
  'neovitae:daemonium_doloris': { tier: 3, native: true },
  'occultism:marid_unbound': { tier: 3, color: 'BLUE', hp: 1.85 },
  'cataclysm:the_prowler': { tier: 3, mini: true, color: 'RED' },
  'cataclysm:ender_golem': { tier: 3, mini: true, color: 'PURPLE' },

  // ===== Tier 4: Abyssal =====
  'minecraft:warden': { tier: 4, native: true },
  'minecraft:ender_dragon': { tier: 4, native: true },
  'bosses_of_mass_destruction:obsidilith': { tier: 4, native: true },
  'cataclysm:the_harbinger': { tier: 4, native: true },
  'legendary_monsters:the_obliterator': { tier: 4, native: true },
  'legendary_monsters:endersent': { tier: 4, color: 'PURPLE' },
  'deeperdarker:stalker': { tier: 4, native: true },
  'thaumaturge:eldritch_warden': { tier: 4, native: true, hp: 2.75 },
  'thaumaturge:eldritch_hierophant': { tier: 4, native: true, hp: 2.75 },
  'thaumaturge:eldritch_golem': { tier: 4, color: 'PURPLE', hp: 2.5 },
  'occultism:possessed_warden': { tier: 4, mini: true, color: 'BLUE' },

  // ===== Tier 5: Cosmic =====
  'cataclysm:ignis': { tier: 5, native: true },
  'cataclysm:ender_guardian': { tier: 5, native: true },
  'stellaris:cheese_boss': { tier: 5, native: true },
  'draconicevolution:draconic_guardian': { tier: 5, native: true, hp: 2.5, dmg: 1.75, noCap: true },
}
