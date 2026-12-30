"""The 5 Main Paths, 30 Specializations, 50 Triple-Combined Apex Specializations,
2-Slot Buff definitions, and 12 Cross-Mod Keystones.

Slugs are permanent: quest ids, item ids (vyx:emblem_<slug>, vyx:paragon_<slug>,
vyx:crest_<slug>) and textures all derive from this registry.
"""

# 5 Main Paths × 6 Specializations = 30 Specializations
# main slug: (title, tagline, [(special slug, title, focus, mods it joins)])
MAIN_PATHS = {
    "engineer": ("The Engineer", "Build machines, fleets and reactors that solve every problem", [
        ("contraption", "Contraption Engineer", "Kinetic factories, brass automation and moving machinery", "create create_connected create_sa"),
        ("railbaron", "Rail Baron", "Trans-continental trains, logistics networks and mobile packages", "railways create create_mobile_packages createrailwaysnavigator"),
        ("skycaptain", "Sky & Sea Architect", "Physics airships, planes, ships and deep submarines", "aeronautics simulated immersive_aircraft createpropulsion aeroworks"),
        ("industrialist", "Heavy Industrialist", "Multiblocks, steel, diesel refineries and high voltage", "immersiveengineering createdieselgenerators createaddition oritech"),
        ("atomic", "Atomic & Orbital Scientist", "Ore multiplication, fission, fusion, antimatter and orbital rockets", "mekanism mekanismgenerators mekanism_extras powah stellaris ad_astra"),
        ("network", "Cybernetic Architect", "Digital ME storage, conduits, computers, drones and pneumatic exo-armor", "ae2 extendedae megacells enderio computercraft pneumaticcraft appliedpneumatics hostilenetworks"),
    ]),
    "archmage": ("The Archmage", "Master every arcane school, then weave them into one", [
        ("battlemage", "Battlemage", "Cast in melee with spellbooks, runes and spellblades", "irons_spellbooks cataclysm_spellbooks simplyswords create_wizardry"),
        ("sourceweaver", "Source Weaver", "Glyph spells, familiars, warp portals and Source machines", "ars_nouveau arseng ars_creo eio_source_conduits"),
        ("thaumic", "Thaumic Scholar", "Research, aspects, void metal and forbidden arcana", "thaumaturge occultism forbidden_arcanus"),
        ("stargazer", "Stargazer", "Constellations, starlight lenses and celestial attunement", "astralsorcery appliedas eternal_starlight"),
        ("enchanter", "Grand Enchanter", "Apotheosis affixes, gems, reforging and perfect enchantments", "apotheosis apothic_enchanting create_enchantment_industry"),
        ("riftarcanist", "Rift Arcanist", "Waystone grids, planar rifts, forbidden relics and End/Aether arcana", "forbidden_arcanus waystones enderscape aether"),
    ]),
    "occultist": ("The Occultist", "Take power from blood, bone, spirits and shadowed pacts", [
        ("vampire", "Vampire Lord", "Blood, bat flight, night mastery and immortal lordship", "vampirism vampiresdelight create_vampirism neovitae"),
        ("necromancer", "Necromancer", "Raise and command an undead army with dark rituals", "goety goety_cataclysm goetyiron tombstone"),
        ("bloodmage", "Blood Mage", "Sacrificial altars, Life Essence, blood engines and crimson spells", "neovitae evilcraft bmaddon irons_spellbooks"),
        ("reaper", "Soul Reaper", "Harvest spirits with scythes, soulstone and grim malice", "malum evilcraft tombstone"),
        ("demonologist", "Demonologist", "Bind spirits and demons in chalk circles and put them to work", "occultism goety thaumaturge"),
        ("witch", "Dark Covenist", "Brooms, cauldrons, dark brews, hexes and coven rituals", "hexerei goety hexalia farmersdelight"),
    ]),
    "warrior": ("The Warrior", "Conquer every battlefield with forged steel, ordnance and nerve", [
        ("bladeforged", "Blade-Forged Knight", "Custom Silent Gear weapons, heavy plate and melee duels", "silentgear spartanweaponry simplyswords bettercombat"),
        ("ranger", "Ranger", "Precision bows, traps, field mobility and long-range ambushes", "simplybows spartanweaponry naturalist combatroll"),
        ("artillerist", "Artillerist", "Big cannons, muskets, auto-turrets and radar fire control", "createbigcannons cbc_at create_radar musketmod immersiveengineering"),
        ("relichunter", "Relic Hunter", "Leveled relics, artifacts, socketed jewelry and mobility curios", "relics artifacts reliquified_ars_nouveau jewelry"),
        ("slayer", "Boss Slayer", "Every arena, every trophy and the 15 Ascendant trials", "cataclysm mowziesmobs legendary_monsters bosses_of_mass_destruction"),
        ("divine", "Divine Champion", "The twin gates of DivineRPG and Draconic martial supremacy", "divinerpg draconicevolution"),
    ]),
    "primordial": ("The Primordial", "Command beast, fang, tide, wild flora and untamed realms", [
        ("werewolf", "Alpha Werewolf", "Lunar transformations, feral leaps, pack hunting and primal claws", "werewolves vampirism mutantmonsters"),
        ("dragonlord", "Dragonlord", "Slay, hatch, ride and forge the blood of dragons", "iceandfire draconicevolution iceandfire_create"),
        ("mariner", "Abyssal Mariner", "Frozen seas, deep-ocean bosses, tridents and abyssal navigation", "aquamirae cataclysm iceandfire bettertridents"),
        ("beasttamer", "Beast Tamer", "Tame, breed and hunt alongside mythical creatures and wild packs", "naturalist crittersandcompanions species mobs_of_mythology wildernature"),
        ("realmwalker", "Realm Stalker", "Cross Twilight, Aether, Undergarden and the Otherside on your terms", "twilightforest aether undergarden deeperdarker"),
        ("druid", "Verdant Druid", "Botanical rituals, primal herbs and living flora across every realm", "hexalia hexerei twilightforest aether undergarden"),
    ]),
}

SPECIAL = {s[0]: (main, *s[1:]) for main, (_, _, specials) in MAIN_PATHS.items() for s in specials}

# Legacy slugs retired from active paths — kept registered as items so existing saves never error.
RETIRED_MAIN_SLUGS = ("voyager",)
RETIRED_SPEC_SLUGS = ("pressure", "starpath", "governor", "chef")
RETIRED_CREST_SLUGS = ("hearthwitch", "lichregent", "railmagnate")

# 6 Sidebar Folders for the 50 Apex Specializations
APEX_GROUPS = [
    ("apex_pure",     "Apex • Pure Path Masters"),
    ("apex_magitech", "Apex • Magitech & Industry"),
    ("apex_war",      "Apex • War, Steel & Ordnance"),
    ("apex_occult",   "Apex • Blood, Soul & Dark Arts"),
    ("apex_primal",   "Apex • Beasts, Wilds & Primal"),
    ("apex_horizons", "Apex • Arcana, Realms & Relics"),
]

# Slot 1 Buffs: 5 Main Path Emblems (Standard) + 5 Paragon Emblems (Ascended after both Pure Apexes)
# slug: (std_bonus, std_trait, paragon_bonus, paragon_trait, pure_pair, school)
MAIN_BUFFS = {
    "engineer": (
        "+0.75 block reach, +15% mining speed",
        "Haste I while holding tools and slower hunger drain near active work.",
        "+1.5 block reach, +25% mining speed, +3 armor",
        "Haste II while holding tools, slower hunger drain, and +10% projectile & machine combat damage.",
        ("grandartificer", "singularityarch"),
        "tech",
    ),
    "archmage": (
        "+60 max mana, +6% spell power",
        "Spell kills restore 5% of max mana (5s cooldown).",
        "+120 max mana, +12% spell power",
        "Spell kills restore 10% of max mana and grant Speed I for 6s (4s cooldown).",
        ("grandmagister", "astralthaumaturge"),
        "arcane",
    ),
    "occultist": (
        "+2 max health, +4% spell power",
        "Night Vision in darkness; melee and spell hits have a 10% chance to heal 2 health.",
        "+6 max health, +8% spell power",
        "Night Vision in darkness; hits have a 15% chance to heal 3 health and restore 15 Goety soul energy.",
        ("bloodbinder", "undyingsovereign"),
        "blood",
    ),
    "warrior": (
        "+6% attack damage, +2 armor toughness",
        "Blocking or rolling empowers your next attacks for +10% damage for 4 seconds.",
        "+12% attack damage, +4 armor toughness, +2 armor",
        "Blocking or rolling empowers your attacks for +15% damage and grants Resistance I for 4 seconds.",
        ("warmaster", "godslayer"),
        "steel",
    ),
    "primordial": (
        "+8% movement speed, +4 safe fall distance",
        "+8% damage and Regeneration I while outdoors, underwater, or mounted.",
        "+12% movement speed, +8 safe fall distance, +4 max health",
        "+14% damage and Regeneration I while outdoors, underwater, or mounted; Water Breathing when submerged.",
        ("beastrider", "worldshaper"),
        "wild",
    ),
}

# Slot 2 (Tier 2-3): 30 Specialization Emblem Buffs (each Emblem is attunable into Slot 2)
# slug: (bonus_text, trait_text, school)
SPEC_BUFFS = {
    # Engineer
    "contraption":   ("+0.5 block reach, +10% mining speed", "Mining blocks has a 4% chance to drop bonus experience.", "tech"),
    "railbaron":     ("+6% movement speed, +1 luck", "Speed I and Haste I while riding a train or near teammates.", "tech"),
    "skycaptain":    ("+6 safe fall distance, +5% movement speed", "Slow Falling safeguard when dropping below 30% health mid-air.", "sky"),
    "industrialist": ("+3 armor, +1 armor toughness", "Burn time reduced by 35% and +8% melee damage vs burning mobs.", "fire"),
    "atomic":        ("+3 armor, +2 armor toughness", "Resistance I on other planets, in orbit, or while above 80% health.", "tech"),
    "network":       ("+2 armor, +0.5 block reach", "Kills recharge held FE gear slightly and grant brief Speed I.", "tech"),
    # Archmage
    "battlemage":    ("+6% spell power, +4% attack damage", "Melee hits restore 3 mana.", "arcane"),
    "sourceweaver":  ("+50 max mana, +5% spell power", "Spell kills grant Haste I for 6 seconds.", "arcane"),
    "thaumic":       ("+40 max mana, +6% spell power", "Killing hostile mobs restores small Vis/mana bursts.", "void"),
    "stargazer":     ("+5% spell power, +4 safe fall distance", "Night Vision and +8% spell power under the open night sky.", "star"),
    "enchanter":     ("+1.5 luck, +0.5 block reach", "5% chance on kill to drop extra XP orbs.", "arcane"),
    "riftarcanist":  ("+6% movement speed, +40 max mana", "Take 6% less damage outside the Overworld.", "void"),
    # Occultist
    "vampire":       ("+4% attack damage, +2 max health", "Kills heal 6% of your max health (10s cooldown).", "blood"),
    "necromancer":   ("+2 armor, +30 max mana", "Your nearby summons and undead servants gain Strength I.", "soul"),
    "bloodmage":     ("+4 max health, +4% spell power", "Melee and spell hits have an 8% chance to heal 2 health.", "blood"),
    "reaper":        ("+4% crit chance, +4% attack damage", "Deal 8% more damage to enemies below 35% health.", "soul"),
    "demonologist":  ("+6% spell power, +2 armor", "Spell kills restore 15 mana and 8 Goety soul energy.", "soul"),
    "witch":         ("+2 max health, +5% spell power", "Your hits have a 12% chance to inflict Poison or Wither for 4s.", "wild"),
    # Warrior
    "bladeforged":   ("+6% attack damage, +2 armor", "Sprinting melee strikes apply Weakness for 3 seconds.", "steel"),
    "ranger":        ("+8% projectile damage, +5% movement speed", "Arrows hitting beyond 18 blocks deal 10% extra damage.", "steel"),
    "artillerist":   ("+8% projectile damage, +15% knockback resistance", "Explosion and cannon recoil resistance; +10% projectile damage off-ground.", "steel"),
    "relichunter":   ("+1.5 luck, +4% movement speed", "Kills have a 3% chance to drop a Relic Experience Bottle.", "arcane"),
    "slayer":        ("+5% attack damage, +2 armor toughness", "Deal 8% more damage to bosses.", "steel"),
    "divine":        ("+4% attack damage, +3 armor toughness", "Take 6% less damage from bosses and Ascendants.", "star"),
    # Primordial
    "werewolf":      ("+6% attack damage, +6% movement speed", "Strength I and Night Vision under the night sky.", "wild"),
    "dragonlord":    ("+3 armor toughness, burn time halved", "Deal 10% more damage while mounted or against burning targets.", "fire"),
    "mariner":       ("+2 armor, +6% movement speed", "Water Breathing, Dolphin's Grace and +12% damage while wet or underwater.", "frost"),
    "beasttamer":    ("+2 max health, +5% movement speed", "Your tamed animals, mounts and companions within 16 blocks gain Resistance I.", "wild"),
    "realmwalker":   ("+1 luck, +5% movement speed", "Take 7% less damage in Twilight, Aether, Undergarden and Otherside.", "void"),
    "druid":         ("+3 max health, +4% spell power", "Regeneration I while standing outdoors on natural terrain.", "wild"),
}

# One keystone per pairing: made from both (or all) mods, needed by late recipes of each.
KEYSTONES = {
    "keystone_starbound": ("Starbound Alloy", "Astral Sorcery + Stellaris + Ad Astra"),
    "keystone_celestial": ("Celestial Circuit", "Astral Sorcery + Applied Energistics 2"),
    "keystone_sanguine": ("Sanguine Silver", "Vampirism + Werewolves + NeoVitae"),
    "keystone_necrotic": ("Necrotic Core", "Goety + Corail Tombstone + Malum"),
    "keystone_coven": ("Coven's Concord", "Hexerei + Hexalia + Farmer's Delight"),
    "keystone_thaumic": ("Thaumic Pact", "Thaumaturge + Occultism"),
    "keystone_skyforged": ("Skyforged Engine", "Create Aeronautics + Immersive Engineering"),
    "keystone_pressure": ("Pressure Lattice", "PneumaticCraft + Mekanism + Ender IO"),
    "keystone_ballistic": ("Ballistic Core", "Create Big Cannons + Immersive Engineering"),
    "keystone_divine": ("Divine Relic", "DivineRPG + Draconic Evolution"),
    "keystone_spellsteel": ("Spellsteel", "Iron's Spells + Ars Nouveau + Silent Gear"),
    "keystone_beast": ("Beastheart", "Werewolves + Ice and Fire"),
}

# 50 Triple-Combined Apex Specializations (10 Pure Path Masters + 40 Cross-Path Hybrids)
# Every single one of the 30 Specializations feeds into EXACTLY 5 Apex Specializations (1 Pure + 4 Cross-Path)
# with ZERO pair overlaps across all 50 Apexes!
#
# slug: (title, (p1, p2, p3), folder_group, is_pure, play_style, always_on_bonus, trait, school)
HYBRIDS = {
    # =========================================================================
    # FOLDER 0: Apex • Pure Path Masters (10 — 2 per Main Path)
    # =========================================================================
    "grandartificer": (
        "Grand Artificer", ("contraption", "railbaron", "skycaptain"), "apex_pure", True,
        "Pure Engineer mastery: kinetic factories, railways, airships and submarines united",
        "+1.25 block reach, +10% movement speed, +8 safe fall distance",
        "Haste II while mining or building; Regeneration I while airborne, riding trains, or piloting craft.",
        "tech",
    ),
    "singularityarch": (
        "Singularity Architect", ("industrialist", "atomic", "network"), "apex_pure", True,
        "Pure Engineer mastery: heavy steel, antimatter reactors, orbital rockets and AE2/Pneumatic exo-grids",
        "+5 armor, +3 armor toughness, +1.0 block reach",
        "Resistance I in orbit or on other planets; falling below 40% health grants Absorption III for 10s (75s CD).",
        "tech",
    ),
    "grandmagister": (
        "Grand Magister", ("battlemage", "sourceweaver", "enchanter"), "apex_pure", True,
        "Pure Archmage mastery: spellblades, Ars glyphs and Apotheosis god-enchanting",
        "+14% spell power, +90 max mana, +1.5 luck",
        "Melee hits restore 6 mana; spell kills grant Haste II for 10s and drop bonus experience.",
        "arcane",
    ),
    "astralthaumaturge": (
        "Astral Thaumaturge", ("thaumic", "stargazer", "riftarcanist"), "apex_pure", True,
        "Pure Archmage mastery: forbidden aspects, starlight constellations and planar rifts",
        "+12% spell power, +80 max mana, +6 safe fall distance",
        "Take 10% less damage outside the Overworld; +15% spell power and Night Vision under the night sky.",
        "star",
    ),
    "bloodbinder": (
        "Blood Binder", ("bloodmage", "demonologist", "witch"), "apex_pure", True,
        "Pure Occultist mastery: sacrificial blood altars powering demon chalk circles, Goety rituals and coven hexes",
        "+12% spell power, +6 max health",
        "Spell and melee hits have a 15% chance to heal 3 health, inflict Wither for 4s, and restore 20 Goety soul energy.",
        "blood",
    ),
    "undyingsovereign": (
        "Undying Sovereign", ("vampire", "necromancer", "reaper"), "apex_pure", True,
        "Pure Occultist mastery: immortal Vampire lord commanding undead legions and harvested Malum souls",
        "+8% attack damage, +5% crit chance, +4 armor",
        "Kills heal 12% of max health (8s CD); your nearby summons and servants gain Strength II.",
        "soul",
    ),
    "warmaster": (
        "Warmaster", ("bladeforged", "ranger", "artillerist"), "apex_pure", True,
        "Pure Warrior mastery: forged Silent Gear blades, precision archery and heavy cannon ordnance",
        "+10% attack damage, +12% projectile damage, +25% knockback resistance",
        "Sprinting melee hits weaken foes; projectiles beyond 18 blocks deal +18% damage.",
        "steel",
    ),
    "godslayer": (
        "Godslayer", ("relichunter", "slayer", "divine"), "apex_pure", True,
        "Pure Warrior mastery: relic-decked Ascendant hunter wielding Draconic and Divine endgame arms",
        "+10% attack damage, +4 armor toughness, +2 luck",
        "Deal 14% more damage to bosses and Ascendants; kills have a 5% chance to drop a Relic Experience Bottle.",
        "star",
    ),
    "beastrider": (
        "Apex Beastlord", ("werewolf", "dragonlord", "beasttamer"), "apex_pure", True,
        "Pure Primordial mastery: lunar alpha riding dragons and commanding mythical wild packs",
        "+9% attack damage, +4 max health, +3 armor toughness",
        "You, your mount and nearby tamed companions gain Resistance I and Strength I while fighting together.",
        "wild",
    ),
    "worldshaper": (
        "Worldshaper", ("mariner", "realmwalker", "druid"), "apex_pure", True,
        "Pure Primordial mastery: abyssal oceans, primal botany and every outer dimension",
        "+6 max health, +8% movement speed, +1.5 luck",
        "Water Breathing, Dolphin's Grace in water, Regeneration I outdoors, and 10% damage reduction outside the Overworld.",
        "wild",
    ),

    # =========================================================================
    # FOLDER 1: Apex • Magitech & Industry (8)
    # =========================================================================
    "technomancer": (
        "Technomancer", ("network", "sourceweaver", "stargazer"), "apex_magitech", False,
        "Starlight-powered AE2 Source networks and automated glyph casting",
        "+12% spell power, +75 max mana",
        "Killing with a spell grants Haste II for 10s; +10% bonus spell power under the night sky.",
        "tech",
    ),
    "spellwright": (
        "Spellwright", ("contraption", "enchanter", "thaumic"), "apex_magitech", False,
        "Kinetic enchanting lines, Apotheosis gems and Create Thaumaturgy factories",
        "+1.5 luck, +0.75 block reach, +40 max mana",
        "Every mined block has a 6% chance to grant 6 XP and restore 5 mana.",
        "arcane",
    ),
    "soulmachinist": (
        "Soul Machinist", ("atomic", "demonologist", "reaper"), "apex_magitech", False,
        "Fission and antimatter reactors fueled by bound demons and harvested spirits",
        "+5 armor, +2 armor toughness, +4% crit chance",
        "Falling below 40% health grants Absorption II for 10s (80s CD); kills below 30% HP restore 20 soul energy.",
        "soul",
    ),
    "bloodengineer": (
        "Blood Engineer", ("industrialist", "bloodmage", "contraption"), "apex_magitech", False,
        "Industrial blood refineries: pumps, mechanical mixers, tanks and sacrificial altars",
        "+6 max health, +6% attack damage, +0.5 block reach",
        "Melee hits have a 12% chance to heal 2.5 health and apply brief Haste I.",
        "blood",
    ),
    "powertrooper": (
        "Power Trooper", ("network", "relichunter", "artillerist"), "apex_magitech", False,
        "Pneumatic exo-armor, wireless AE2 logistics, relics and heavy ordnance",
        "+4 armor, +10% projectile damage, +1.5 luck",
        "Sprinting hits apply Weakness for 4s; kills have a 4% chance to drop a Relic Experience Bottle.",
        "steel",
    ),
    "rocketeer": (
        "Orbital Vanguard", ("atomic", "skycaptain", "divine"), "apex_magitech", False,
        "Atmosphere-to-orbit rockets, winged craft and Draconic space supremacy",
        "+8 safe fall distance, +4 armor, +2 armor toughness",
        "Resistance I on other planets, in orbit, or while flying above Y=160.",
        "tech",
    ),
    "biomachinist": (
        "Bio-Machinist", ("industrialist", "sourceweaver", "druid"), "apex_magitech", False,
        "Source-fueled biodiesel refineries, botanical automation and living factories",
        "+4 max health, +8% spell power, +40 max mana",
        "Regeneration I outdoors; spell kills restore 20 mana and grant Haste I for 8s.",
        "wild",
    ),
    "riftrail": (
        "Rift Express", ("railbaron", "riftarcanist", "enchanter"), "apex_magitech", False,
        "Portal-jumping Waystone railways and enchanted inter-realm logistics",
        "+1.5 luck, +8% movement speed, +40 max mana",
        "Speed I and Haste I near teammates or trains; take 8% less damage outside the Overworld.",
        "arcane",
    ),

    # =========================================================================
    # FOLDER 2: Apex • War, Steel & Ordnance (8)
    # =========================================================================
    "skyraider": (
        "Dreadnought Raider", ("artillerist", "skycaptain", "mariner"), "apex_war", False,
        "Cannon-armed airships, ocean warships and abyssal siege gunboats",
        "+12% projectile damage, +6 safe fall distance",
        "Projectiles fired while airborne or in water deal 16% more damage; Water Breathing when submerged.",
        "steel",
    ),
    "siegemaster": (
        "Siege Master", ("contraption", "artillerist", "slayer"), "apex_war", False,
        "Kinetic fortresses, heavy cannons and boss-breaking siege lines",
        "+12% projectile damage, +25% knockback resistance, +2 armor toughness",
        "Projectiles beyond 20 blocks deal +15% damage, and all hits deal +8% bonus damage to bosses.",
        "steel",
    ),
    "dragonsmith": (
        "Dragonsmith", ("industrialist", "dragonlord", "bladeforged"), "apex_war", False,
        "Dragonsteel forged in heavy blast furnaces into Silent Gear and Spartan masterpieces",
        "+8% attack damage, +3 armor toughness, burn time halved",
        "Melee hits on burning targets deal 14% more damage and ignite foes briefly.",
        "fire",
    ),
    "thaumicwarrior": (
        "Thaumic Warrior", ("thaumic", "bladeforged", "battlemage"), "apex_war", False,
        "Void-metal runeblades, Iron's Spellbooks melee casting and aspect plate",
        "+10% attack damage, +6% spell power, +50 max mana",
        "Melee hits restore 5 mana; above 75% mana melee hits deal 12% more damage.",
        "arcane",
    ),
    "arcanearcher": (
        "Arcane Archer", ("sourceweaver", "ranger", "riftarcanist"), "apex_war", False,
        "Glyph-tipped bows, warp-shot arrows and Forbidden & Arcanus precision",
        "+12% projectile damage, +60 max mana, +5% movement speed",
        "Projectile hits mark targets for 6s; your next spell on a marked target deals 24% more damage.",
        "arcane",
    ),
    "radiantpaladin": (
        "Radiant Paladin", ("divine", "enchanter", "bladeforged"), "apex_war", False,
        "Apotheosis-socketed holy plate, DivineRPG relics and radiant blades",
        "+8% attack damage, +4 armor, +3 armor toughness",
        "Blocking or killing undead/bosses grants Absorption I for 8s (30s CD).",
        "star",
    ),
    "ironcommando": (
        "Armored Conductor", ("railbaron", "industrialist", "ranger"), "apex_war", False,
        "Armored supply trains, diesel skirmishers and mobile sniper patrols",
        "+10% projectile damage, +3 armor, +6% movement speed",
        "Speed I near teammates; long-range shots beyond 18 blocks apply Slowness II for 4s.",
        "steel",
    ),
    "aegisvanguard": (
        "Aegis Vanguard", ("network", "divine", "werewolf"), "apex_war", False,
        "Pneumatic combat telemetry fused with Draconic shields and feral speed",
        "+4 armor, +3 armor toughness, +8% movement speed",
        "Strength I at night or while below 60% health; take 8% less damage from bosses.",
        "tech",
    ),

    # =========================================================================
    # FOLDER 3: Apex • Blood, Soul & Dark Arts (8)
    # =========================================================================
    "sanguineoverlord": (
        "Sanguine Overlord", ("vampire", "bloodmage", "slayer"), "apex_occult", False,
        "Immortal crimson sovereign hunting Ascendants to feed Tier-5 Blood Altars",
        "+8% attack damage, +6 max health",
        "Deal 10% more damage to bosses; kills heal 10% of max health (8s CD).",
        "blood",
    ),
    "bloodknight": (
        "Blood Knight", ("vampire", "bladeforged", "witch"), "apex_occult", False,
        "Armored vampire duelist weaving hexed blades and crimson sustain",
        "+8% attack damage, +3 armor, +2 max health",
        "Kills heal 10% max health (10s CD) and melee strikes have a 15% chance to inflict Wither for 4s.",
        "blood",
    ),
    "warlock": (
        "Warlock", ("battlemage", "demonologist", "divine"), "apex_occult", False,
        "Forbidden pacts, destructive Iron's spells and Divine/Draconic dark ascension",
        "+15% spell power, +50 max mana, -2 max health",
        "Spell kills restore 35 mana, grant 15 Goety soul energy, and deal +8% bonus damage to bosses.",
        "soul",
    ),
    "plaguewitch": (
        "Plague Witch", ("witch", "necromancer", "druid"), "apex_occult", False,
        "Blighted botany, cauldron curses and rot-borne undead swarms",
        "+8% spell power, +4 max health",
        "Hits have an 18% chance to apply Wither for 5s; your nearby undead summons gain Strength I.",
        "wild",
    ),
    "gravehunter": (
        "Grave Hunter", ("reaper", "slayer", "ranger"), "apex_occult", False,
        "Long-range soul-harvesting tracker claiming every boss trophy",
        "+6% crit chance, +8% projectile damage, +5% attack damage",
        "Deal 14% more damage to bosses and enemies below 35% health.",
        "soul",
    ),
    "soulreaver": (
        "Soul Reaver", ("reaper", "battlemage", "bloodmage"), "apex_occult", False,
        "Crimson scythe-caster weaving Malum spirits, Blood Magic and Iron's spells",
        "+8% spell power, +6% crit chance, +4 max health",
        "Melee hits restore 4 mana and have a 12% chance to heal 2 health.",
        "soul",
    ),
    "abyssalsovereign": (
        "Abyssal Sovereign", ("necromancer", "mariner", "bloodmage"), "apex_occult", False,
        "Undead deep-sea fleet commanding drowned legions and crimson tides",
        "+4 max health, +3 armor, +40 max mana",
        "Water Breathing and +14% damage in water; nearby summons gain Strength I and Resistance I.",
        "frost",
    ),
    "dreadmechanist": (
        "Dread Mechanist", ("necromancer", "contraption", "demonologist"), "apex_occult", False,
        "Soul-powered Create factories staffed by bound demons and undead thralls",
        "+3 armor, +0.75 block reach, +40 max mana",
        "Nearby summons gain Strength I; spell and melee kills grant 12 Goety soul energy.",
        "soul",
    ),

    # =========================================================================
    # FOLDER 4: Apex • Beasts, Wilds & Primal (8)
    # =========================================================================
    "moonseer": (
        "Moonseer", ("stargazer", "werewolf", "druid"), "apex_primal", False,
        "Constellation-attuned lunar lycanthrope channeling starlight and wild flora",
        "+7% attack damage, +7% spell power, +4% movement speed",
        "Strength I, Regeneration I, and Night Vision at night under the open sky.",
        "star",
    ),
    "wildwarden": (
        "Wild Warden", ("beasttamer", "ranger", "druid"), "apex_primal", False,
        "Primal bowman hunting alongside mythical companions and Hexalia nature magic",
        "+10% projectile damage, +4 max health, +6% movement speed",
        "Regeneration I outdoors; your tamed companions and mounts gain Resistance I and Strength I.",
        "wild",
    ),
    "wyrmbinder": (
        "Wyrmbinder", ("dragonlord", "battlemage", "mariner"), "apex_primal", False,
        "Elemental dragon-mage weaving fire, frost and sea-serpent tempest spells",
        "+9% spell power, +3 armor toughness, burn time halved",
        "Deal 12% more damage while mounted, underwater, or against burning targets.",
        "fire",
    ),
    "cursebreaker": (
        "Cursebreaker", ("witch", "relichunter", "werewolf"), "apex_primal", False,
        "Hex-warded relic hunter fighting in lunar beast form with coven brews",
        "+2 luck, +6% attack damage, +6% movement speed",
        "Eating cleanses a negative effect and heals 2 HP (20s CD); 4% chance for kills to drop Relic XP Bottles.",
        "wild",
    ),
    "tidecaller": (
        "Tidecaller", ("mariner", "sourceweaver", "railbaron"), "apex_primal", False,
        "Storm-weaving sea mage linking coastal ports by rail and glyph tides",
        "+8% spell power, +50 max mana, +6% movement speed",
        "Dolphin's Grace & Water Breathing in water; spell kills grant Speed I and Haste I for 8s.",
        "frost",
    ),
    "soulskinner": (
        "Soul Skinner", ("reaper", "werewolf", "riftarcanist"), "apex_primal", False,
        "Planar spirit-harvesting predator stalking outer dimensions in beast form",
        "+6% crit chance, +7% attack damage, +6% movement speed",
        "Take 8% less damage outside the Overworld; deal 12% more damage to enemies below 35% health.",
        "soul",
    ),
    "relictamer": (
        "Relic Tamer", ("relichunter", "beasttamer", "skycaptain"), "apex_primal", False,
        "Sky-faring safari hunter collecting artifacts and airborne mounts",
        "+2 luck, +6 safe fall distance, +5% movement speed",
        "You and your mount gain Resistance I and Regeneration I while riding or gliding.",
        "sky",
    ),
    "hexstalker": (
        "Hex Stalker", ("witch", "slayer", "dragonlord"), "apex_primal", False,
        "Brew-fortified monster hunter slaying dragons and Ascendants with cursed steel",
        "+8% attack damage, +2 armor toughness, burn time halved",
        "Deal 10% more damage to bosses; hits have a 15% chance to inflict Wither for 4s.",
        "fire",
    ),

    # =========================================================================
    # FOLDER 5: Apex • Arcana, Realms & Relics (8)
    # =========================================================================
    "treasurehunter": (
        "Treasure Hunter", ("relichunter", "realmwalker", "riftarcanist"), "apex_horizons", False,
        "Rift-hopping planar delver raiding every dimension's relics and artifacts",
        "+2.5 luck, +8% movement speed",
        "Take 10% less damage outside the Overworld; kills have a 5% chance to drop a Relic Experience Bottle.",
        "arcane",
    ),
    "astralnavigator": (
        "Astral Navigator", ("stargazer", "skycaptain", "realmwalker"), "apex_horizons", False,
        "Navigating sky, starlight and outer dimensions by constellations and airships",
        "+8 safe fall distance, +8% movement speed",
        "Regeneration I while gliding, flying, or above Y=180; take 8% less damage outside the Overworld.",
        "star",
    ),
    "voidpilgrim": (
        "Void Pilgrim", ("thaumic", "realmwalker", "demonologist"), "apex_horizons", False,
        "Eldritch void-scholar binding outer-realm horrors across every dimension",
        "+9% spell power, +50 max mana, +5% movement speed",
        "Take 10% less damage outside the Overworld; spell kills restore 25 mana and 12 soul energy.",
        "void",
    ),
    "starforged": (
        "Starforged", ("atomic", "stargazer", "dragonlord"), "apex_horizons", False,
        "Antimatter starlight forges powering awakened draconic and orbital cores",
        "+4 armor, +4 armor toughness, burn time halved",
        "Resistance I in space or under the night sky; melee hits on burning foes deal 12% more damage.",
        "star",
    ),
    "frontierfleet": (
        "Frontier Fleet", ("railbaron", "artillerist", "beasttamer"), "apex_horizons", False,
        "Armored expedition trains escorting artillery and mythical pack mounts",
        "+10% projectile damage, +15% knockback resistance, +4 max health",
        "Mounts and nearby companions gain Resistance I; Speed I and Haste I near teammates.",
        "steel",
    ),
    "runicmainframe": (
        "Runic Mainframe", ("network", "thaumic", "vampire"), "apex_horizons", False,
        "Nocturnal digital aura networks automating Thaumic research and crimson logistics",
        "+8% spell power, +50 max mana, +3 armor",
        "Kills heal 8% max health (10s CD) and restore 20 mana.",
        "void",
    ),
    "dimensionalstalker": (
        "Dimensional Stalker", ("realmwalker", "vampire", "beasttamer"), "apex_horizons", False,
        "Planar night-stalker taming eldritch beasts across every shadow dimension",
        "+6% attack damage, +6% movement speed, +4 max health",
        "Take 8% less damage outside the Overworld; kills heal 8% max health (10s CD) and buff nearby pets.",
        "blood",
    ),
    "chronoartificer": (
        "Chrono-Artificer", ("atomic", "enchanter", "necromancer"), "apex_horizons", False,
        "Nuclear enchanting engines bending time, death and immortal legions",
        "+4 armor, +1.5 luck, +50 max mana",
        "Falling below 40% health grants Absorption II for 10s (85s CD); nearby undead summons gain Strength I.",
        "soul",
    ),
}

APEX = HYBRIDS
