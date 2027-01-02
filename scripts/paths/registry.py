"""The 5 Main Paths, 30 Specializations, 110 Triple-Combined Apex Specializations
(30 Pure Path Masters + 80 Cross-Path Hybrids), 2-Slot Buff definitions,
and 12 Cross-Mod Keystones.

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

# 8 Unified Cross-Path Atlas Folders for the 80 Cross-Path Hybrids (10 per folder).
# Note: The 30 Pure Path Masters live inline on their own Main Path pages and retain
# folder_group = "apex_pure" on their HYBRIDS entries for metadata/filtering.
APEX_GROUPS = [
    ("apex_magitech",   "Apex • Magitech & Forge"),
    ("apex_industry",   "Apex • Engines, Rails & Sky"),
    ("apex_warfare",    "Apex • War, Steel & Ordnance"),
    ("apex_occult_war", "Apex • Blood, Blade & Shadow"),
    ("apex_dark_arts",  "Apex • Coven, Soul & Necromancy"),
    ("apex_primal",     "Apex • Dragon, Beast & Tide"),
    ("apex_arcana",     "Apex • Starlight, Rift & Runes"),
    ("apex_horizons",   "Apex • Realms, Relics & Convergence"),
]

# Slot 1 Buffs: 5 Main Path Emblems (Standard) + 5 Paragon Emblems (Ascended after any 2 of 6 Pure Apexes)
# slug: (std_bonus, std_trait, paragon_bonus, paragon_trait, pure_masters_6tuple, school)
# Legacy 2 Pure slugs are always first in the 6-tuple for backward compatibility.
MAIN_BUFFS = {
    "engineer": (
        "+0.75 block reach, +15% mining speed",
        "Haste I and slower hunger drain while holding a tool.",
        "+1.5 block reach, +25% mining speed, +3 armor",
        "Haste II and slower hunger drain while holding a tool, and +10% projectile damage.",
        ("grandartificer", "singularityarch", "titanfoundry", "omnigridadmiral", "ironfreightmaster", "stratospheresov"),
        "tech",
    ),
    "archmage": (
        "+60 max mana, +6% spell power",
        "Spell kills restore 5% of max mana (5s cooldown).",
        "+120 max mana, +12% spell power",
        "Spell kills restore 10% of max mana and grant Speed I for 6s (4s cooldown).",
        ("grandmagister", "astralthaumaturge", "spellforgesavant", "nexusarchon", "arcaneinquisitor", "celestialartificer"),
        "arcane",
    ),
    "occultist": (
        "+2 max health, +4% spell power",
        "Night Vision in darkness; melee and spell hits have a 10% chance to heal 2 health.",
        "+6 max health, +8% spell power",
        "Night Vision in darkness; hits have a 15% chance to heal 3 health and restore 15 Goety soul energy.",
        ("bloodbinder", "undyingsovereign", "nightmaredemon", "crimsonsoulwitch", "sanguinepactlord", "nightshadevampire"),
        "blood",
    ),
    "warrior": (
        "+6% attack damage, +2 armor toughness",
        "Blocking or rolling empowers your next attacks for +10% damage for 4 seconds.",
        "+12% attack damage, +4 armor toughness, +2 armor",
        "Blocking or rolling empowers your attacks for +15% damage and grants Resistance I for 4 seconds.",
        ("warmaster", "godslayer", "vanguardparagon", "siegestalker", "dreadnoughtknight", "relicmarksman"),
        "steel",
    ),
    "primordial": (
        "+8% movement speed, +4 safe fall distance",
        "+8% damage and Regeneration I while outdoors, underwater, or mounted.",
        "+12% movement speed, +8 safe fall distance, +4 max health",
        "+14% damage and Regeneration I while outdoors, underwater, or mounted; Water Breathing when submerged.",
        ("beastrider", "worldshaper", "wyrmtidesovereign", "moongrovealpha", "primalleviathan", "wildwoodpilgrim"),
        "wild",
    ),
}

# Slot 2 (Tier 2-3): 30 Specialization Emblem Buffs (each Emblem is attunable into Slot 2)
# slug: (bonus_text, trait_text, school)
SPEC_BUFFS = {
    # Engineer
    "contraption":   ("+0.5 block reach, +10% mining speed", "Mining blocks has a 4% chance to grant 4 bonus experience.", "tech"),
    "railbaron":     ("+6% movement speed, +1 luck", "Speed I and Haste I while riding a train or near teammates.", "tech"),
    "skycaptain":    ("+6 safe fall distance, +5% movement speed", "Slow Falling safeguard when dropping below 30% health mid-air.", "sky"),
    "industrialist": ("+3 armor, +1 armor toughness", "Burn time reduced by 35% and +8% melee damage vs burning mobs.", "fire"),
    "atomic":        ("+3 armor, +2 armor toughness", "Resistance I on other planets, in orbit, or above Y=160.", "tech"),
    "network":       ("+2 armor, +0.5 block reach", "Kills recharge held FE gear slightly and grant brief Speed I.", "tech"),
    # Archmage
    "battlemage":    ("+6% spell power, +4% attack damage", "Melee hits restore 3 mana.", "arcane"),
    "sourceweaver":  ("+50 max mana, +5% spell power", "Spell kills grant Haste I for 6 seconds.", "arcane"),
    "thaumic":       ("+40 max mana, +6% spell power", "Killing a hostile mob restores 10 mana.", "void"),
    "stargazer":     ("+5% spell power, +4 safe fall distance", "Night Vision and +8% spell power under the open night sky.", "star"),
    "enchanter":     ("+1.5 luck, +0.5 block reach", "5% chance on kill to gain 12 bonus experience.", "arcane"),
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
    "artillerist":   ("+8% projectile damage, +15% knockback resistance", "Take 10% less explosion damage. Projectiles fired while airborne deal 10% more damage.", "steel"),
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

# 110 Triple-Combined Apex Specializations (30 Pure Path Masters + 80 Cross-Path Hybrids)
# Every single one of the 30 Specializations feeds into EXACTLY 11 Apex Specializations
# (3 Pure Path Masters + 8 Cross-Path Hybrids) with ZERO duplicate parent triples!
# Each of the 5 Main Paths has EXACTLY 6 Pure Masters; each of the 8 Cross-Path Atlas groups has EXACTLY 10 Apexes.
#
# slug: (title, (p1, p2, p3), folder_group, is_pure, play_style, always_on_bonus, trait, school)
HYBRIDS = {
    # =========================================================================
    # PURE PATH MASTERS (30 — 6 per Main Path, inline on Main Path pages)
    # =========================================================================
    # --- Legacy 10 Pure Path Masters (preserved verbatim) ---
    "grandartificer": (
        "Grand Artificer", ("contraption", "railbaron", "skycaptain"), "apex_pure", True,
        "Pure Engineer mastery: kinetic factories, railways, airships and submarines united",
        "+1.25 block reach, +10% movement speed, +8 safe fall distance",
        "Haste II while holding a tool. Regeneration I while airborne or riding.",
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
        "Your mount gains Resistance I and Strength I while you ride it. Nearby tamed companions gain both.",
        "wild",
    ),
    "worldshaper": (
        "Worldshaper", ("mariner", "realmwalker", "druid"), "apex_pure", True,
        "Pure Primordial mastery: abyssal oceans, primal botany and every outer dimension",
        "+6 max health, +8% movement speed, +1.5 luck",
        "Water Breathing, Dolphin's Grace in water, Regeneration I outdoors, and 10% damage reduction outside the Overworld.",
        "wild",
    ),
    # --- 20 New Pure Path Masters (4 per Main Path) ---
    # Engineer (4)
    "titanfoundry": (
        "Titan Foundry-Master", ("contraption", "industrialist", "atomic"), "apex_pure", True,
        "Pure Engineer mastery: kinetic smelters, heavy diesel blast furnaces and fission refineries united",
        "+4 armor, +2 armor toughness, +1.0 block reach, burn time halved",
        "Haste II while holding a tool; melee hits on burning foes deal 14% more damage and mined blocks have a 6% chance for 6 XP.",
        "fire",
    ),
    "omnigridadmiral": (
        "Omnigrid Admiral", ("railbaron", "skycaptain", "network"), "apex_pure", True,
        "Pure Engineer mastery: trans-continental trains, physics airships and wireless AE2 logistics networks",
        "+10% movement speed, +8 safe fall distance, +1.0 block reach",
        "Speed I and Haste I on trains or near teammates; kills recharge held FE gear by 3,000 FE.",
        "tech",
    ),
    "ironfreightmaster": (
        "Iron Freight-Master", ("contraption", "railbaron", "industrialist"), "apex_pure", True,
        "Pure Engineer mastery: brass contraptions, heavy freight locomotives and steel diesel refineries",
        "+4 armor, +15% mining speed, +8% movement speed",
        "Speed I and Haste II while riding a train or holding a tool; take 10% less fire and explosion damage.",
        "steel",
    ),
    "stratospheresov": (
        "Stratosphere Sovereign", ("skycaptain", "atomic", "network"), "apex_pure", True,
        "Pure Engineer mastery: physics aircraft, orbital rockets and pneumatic cybernetic exo-grids",
        "+4 armor, +3 armor toughness, +8 safe fall distance",
        "Resistance I on other planets or above Y=150; Slow Falling below 35% health mid-air and kills recharge held FE gear.",
        "lightning",
    ),
    # Archmage (4)
    "spellforgesavant": (
        "Spellforge Savant", ("battlemage", "thaumic", "stargazer"), "apex_pure", True,
        "Pure Archmage mastery: spellblade combat, void aspects and celestial constellation attunement",
        "+12% spell power, +8% attack damage, +80 max mana",
        "Melee hits restore 6 mana; Night Vision and +14% spell power under the open night sky.",
        "arcane",
    ),
    "nexusarchon": (
        "Nexus Archon", ("sourceweaver", "enchanter", "riftarcanist"), "apex_pure", True,
        "Pure Archmage mastery: Source glyph networks, Apotheosis enchanting and planar rift mastery",
        "+10% spell power, +90 max mana, +2 luck, +6% movement speed",
        "Take 10% less damage outside the Overworld; spell kills grant Haste II for 8s and 12 bonus XP.",
        "arcane",
    ),
    "arcaneinquisitor": (
        "Arcane Inquisitor", ("battlemage", "sourceweaver", "thaumic"), "apex_pure", True,
        "Pure Archmage mastery: relentless spellblades, Source glyphs and forbidden Thaumic power",
        "+14% spell power, +6% attack damage, +80 max mana",
        "Melee hits restore 6 mana; above 70% mana your spells and melee strikes deal 12% more damage.",
        "lightning",
    ),
    "celestialartificer": (
        "Celestial Artificer", ("enchanter", "stargazer", "riftarcanist"), "apex_pure", True,
        "Pure Archmage mastery: starlit lenses, god-forged enchanting and inter-realm rift weaving",
        "+10% spell power, +2 luck, +6 safe fall distance, +60 max mana",
        "Take 10% less damage outside the Overworld; +12% spell power under the night sky and 8% chance on kill for 16 XP.",
        "holy",
    ),
    # Occultist (4)
    "nightmaredemon": (
        "Nightmare Archfiend", ("vampire", "demonologist", "necromancer"), "apex_pure", True,
        "Pure Occultist mastery: immortal vampire lord binding demons and commanding undead legions",
        "+10% spell power, +4 armor, +4 max health",
        "Kills heal 10% max health (8s CD) and restore 20 Goety soul energy; nearby summons gain Strength II.",
        "soul",
    ),
    "crimsonsoulwitch": (
        "Crimson Soul-Witch", ("bloodmage", "reaper", "witch"), "apex_pure", True,
        "Pure Occultist mastery: blood altars, Malum soul scythes and virulent coven curses",
        "+10% spell power, +6% crit chance, +6 max health",
        "Deal 12% more damage to enemies below 35% health; hits have a 16% chance to heal 3 health and inflict Wither.",
        "blood",
    ),
    "sanguinepactlord": (
        "Sanguine Pact-Lord", ("bloodmage", "demonologist", "reaper"), "apex_pure", True,
        "Pure Occultist mastery: blood-fueled demon pacts and soul-reaping malice",
        "+10% spell power, +5% crit chance, +4 max health, +3 armor",
        "Deal 10% more damage below 35% target HP; spell and melee kills restore 25 mana, 18 soul energy, and heal 2.5 HP.",
        "blood",
    ),
    "nightshadevampire": (
        "Nightshade Sovereign", ("vampire", "necromancer", "witch"), "apex_pure", True,
        "Pure Occultist mastery: nocturnal vampire regent weaving plague brews and risen hordes",
        "+8% attack damage, +8% spell power, +4 max health",
        "Kills heal 10% max health (9s CD); hits have a 15% chance to inflict Poison or Wither, and nearby summons gain Strength II.",
        "soul",
    ),
    # Warrior (4)
    "vanguardparagon": (
        "Vanguard Paragon", ("bladeforged", "slayer", "divine"), "apex_pure", True,
        "Pure Warrior mastery: forged heavy blades, Ascendant boss slaying and Draconic-Divine resilience",
        "+12% attack damage, +4 armor, +4 armor toughness",
        "Deal 12% more damage to bosses and take 10% less damage from them; sprinting melee hits inflict Weakness.",
        "holy",
    ),
    "siegestalker": (
        "Siege Stalker", ("ranger", "artillerist", "relichunter"), "apex_pure", True,
        "Pure Warrior mastery: long-range sniping, heavy cannon fire and leveled mobility relics",
        "+14% projectile damage, +20% knockback resistance, +2 luck",
        "Projectiles beyond 18 blocks or fired mid-air deal +16% damage; 5% chance on kill to drop a Relic XP Bottle.",
        "steel",
    ),
    "dreadnoughtknight": (
        "Dreadnought Knight", ("bladeforged", "artillerist", "slayer"), "apex_pure", True,
        "Pure Warrior mastery: armored melee juggernaut backed by heavy cannon volleys and boss-breaking might",
        "+10% attack damage, +10% projectile damage, +4 armor, +25% knockback resistance",
        "Take 15% less explosion damage; deal 12% more damage to bosses and sprinting hits weaken targets.",
        "steel",
    ),
    "relicmarksman": (
        "Relic Marksman", ("ranger", "relichunter", "divine"), "apex_pure", True,
        "Pure Warrior mastery: divine archery amplified by relic curios and Draconic precision",
        "+14% projectile damage, +3 armor toughness, +2 luck, +6% movement speed",
        "Arrows beyond 18 blocks deal +16% damage; take 8% less damage from bosses and 5% chance on kill for Relic XP.",
        "holy",
    ),
    # Primordial (4)
    "wyrmtidesovereign": (
        "Wyrmtide Sovereign", ("dragonlord", "mariner", "realmwalker"), "apex_pure", True,
        "Pure Primordial mastery: riding dragons across abyssal oceans and every outer dimension",
        "+4 armor toughness, +8% movement speed, burn time halved",
        "Water Breathing & Dolphin's Grace in water; +14% damage while mounted, wet, or vs burning foes, and 10% DR outside the Overworld.",
        "frost",
    ),
    "moongrovealpha": (
        "Moongrove Alpha", ("werewolf", "beasttamer", "druid"), "apex_pure", True,
        "Pure Primordial mastery: lunar pack alpha channeling living wildwood botany and mythical beasts",
        "+8% attack damage, +6 max health, +8% movement speed",
        "Strength I & Night Vision under the night sky; Regeneration I outdoors, and nearby tamed companions gain Strength I & Resistance I.",
        "nature",
    ),
    "primalleviathan": (
        "Primal Leviathan", ("werewolf", "dragonlord", "mariner"), "apex_pure", True,
        "Pure Primordial mastery: apex predator of fang, flame and abyssal sea",
        "+9% attack damage, +3 armor toughness, +6% movement speed, burn time halved",
        "Water Breathing & Dolphin's Grace when wet; Strength I at night; +14% damage while wet, mounted, or vs burning foes.",
        "fire",
    ),
    "wildwoodpilgrim": (
        "Wildwood Pilgrim", ("beasttamer", "realmwalker", "druid"), "apex_pure", True,
        "Pure Primordial mastery: dimensional druid wandering every wild realm with mythical pack guardians",
        "+6 max health, +8% movement speed, +2 luck",
        "Take 10% less damage outside the Overworld; Regeneration I outdoors and nearby tamed pets gain Resistance I & Strength I.",
        "nature",
    ),

    # =========================================================================
    # ATLAS 1: Apex • Magitech & Forge (10)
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
    "biomachinist": (
        "Bio-Machinist", ("industrialist", "sourceweaver", "druid"), "apex_magitech", False,
        "Source-fueled biodiesel refineries, botanical automation and living factories",
        "+4 max health, +8% spell power, +40 max mana",
        "Regeneration I outdoors; spell kills restore 20 mana and grant Haste I for 8s.",
        "wild",
    ),
    "sanguinemainframe": (
        "Sanguine Mainframe", ("network", "bloodmage", "necromancer"), "apex_magitech", False,
        "Blood-cooled AE2 digital arrays and Hostile Neural Networks powered by Life Essence and dark souls",
        "+4 max health, +3 armor, +50 max mana, +0.75 block reach",
        "Hits have a 12% chance to heal 2.5 HP; kills recharge held FE gear by 2,500 FE and empower nearby summons with Strength I.",
        "blood",
    ),
    "arcreactorsmith": (
        "Arc-Reactor Spellsmith", ("atomic", "contraption", "battlemage"), "apex_magitech", False,
        "Fission-cored kinetic spell-forges uniting Mekanism reactors, Create brass and Iron's spellblades",
        "+8% spell power, +6% attack damage, +3 armor, +0.75 block reach",
        "Melee hits restore 5 mana; Resistance I on other planets or above Y=160 and Haste I while holding tools.",
        "lightning",
    ),
    "crimsonreactor": (
        "Crimson Reactor", ("atomic", "bloodmage", "thaumic"), "apex_magitech", False,
        "Nuclear-thaumic blood reactors channeling sacrificial Life Essence into void-metal cores",
        "+9% spell power, +5 max health, +3 armor, +2 armor toughness",
        "Hits have a 12% chance to heal 2.5 HP; kills restore 18 mana, and falling below 40% HP grants Absorption II (80s CD).",
        "blood",
    ),
    "clockworkenchanter": (
        "Clockwork Enchanter", ("contraption", "network", "enchanter"), "apex_magitech", False,
        "Automated Create-AE2 enchanting lines minting flawless Apotheosis gems at scale",
        "+2 luck, +1.0 block reach, +12% mining speed",
        "Mined blocks have a 6% chance for 6 XP; kills have an 8% chance for 14 XP and recharge held FE gear.",
        "tech",
    ),
    "solarforgewarden": (
        "Solar-Forge Warden", ("atomic", "thaumic", "witch"), "apex_magitech", False,
        "Fusion-heated cauldron crucibles distilling forbidden aspects and radiant witch-brews",
        "+8% spell power, +4 armor, +2 armor toughness, +4 max health",
        "Resistance I on other planets or above Y=160; hits have a 14% chance to inflict Wither and kills restore 15 mana.",
        "fire",
    ),

    # =========================================================================
    # ATLAS 2: Apex • Engines, Rails & Sky (10)
    # =========================================================================
    "rocketeer": (
        "Orbital Vanguard", ("atomic", "skycaptain", "divine"), "apex_industry", False,
        "Atmosphere-to-orbit rockets, winged craft and Draconic space supremacy",
        "+8 safe fall distance, +4 armor, +2 armor toughness",
        "Resistance I on other planets, in orbit, or while flying above Y=160.",
        "tech",
    ),
    "riftrail": (
        "Rift Express", ("railbaron", "riftarcanist", "enchanter"), "apex_industry", False,
        "Portal-jumping Waystone railways and enchanted inter-realm logistics",
        "+1.5 luck, +8% movement speed, +40 max mana",
        "Speed I and Haste I near teammates or trains; take 8% less damage outside the Overworld.",
        "arcane",
    ),
    "ironcommando": (
        "Armored Conductor", ("railbaron", "industrialist", "ranger"), "apex_industry", False,
        "Armored supply trains, diesel skirmishers and mobile sniper patrols",
        "+10% projectile damage, +3 armor, +6% movement speed",
        "Speed I near teammates; long-range shots beyond 18 blocks apply Slowness II for 4s.",
        "steel",
    ),
    "frontierfleet": (
        "Frontier Fleet", ("railbaron", "artillerist", "beasttamer"), "apex_industry", False,
        "Armored expedition trains escorting artillery and mythical pack mounts",
        "+10% projectile damage, +15% knockback resistance, +4 max health",
        "Mounts and nearby companions gain Resistance I; Speed I and Haste I near teammates.",
        "steel",
    ),
    "abyssalautomaton": (
        "Abyssal Automaton", ("contraption", "network", "mariner"), "apex_industry", False,
        "Pressurized brass-and-AE2 deep-sea diving rigs harvesting the frozen abyss",
        "+3 armor, +0.75 block reach, +12% mining speed, +6% movement speed",
        "Water Breathing, Dolphin's Grace & +14% damage while wet; kills recharge held FE gear by 2,500 FE.",
        "frost",
    ),
    "spiritlineexpress": (
        "Spirit-Line Express", ("railbaron", "demonologist", "druid"), "apex_industry", False,
        "Bound spirits and living botanical engines powering ghost-rail supply lines across realms",
        "+8% movement speed, +6% spell power, +4 max health",
        "Speed I & Haste I on trains or near teammates; Regeneration I outdoors, and spell kills restore 18 mana & 10 soul energy.",
        "nature",
    ),
    "phantomcovenline": (
        "Phantom Coven-Line", ("railbaron", "reaper", "witch"), "apex_industry", False,
        "Spectral witch-express hauling cauldron brews and harvested spirits through the midnight mist",
        "+7% movement speed, +5% crit chance, +6% spell power",
        "Deal 12% more damage below 35% target HP; hits have a 14% chance to inflict Poison or Wither, and Speed I on trains.",
        "soul",
    ),
    "crimsoncorsair": (
        "Crimson Corsair", ("skycaptain", "sourceweaver", "vampire"), "apex_industry", False,
        "Nocturnal skyship pirate raining Source glyph volleys from crimson-sailed gunships",
        "+7% spell power, +6 safe fall distance, +50 max mana, +3 max health",
        "Kills heal 9% max health (9s CD) and spell kills grant Haste I for 8s; Slow Falling safeguard below 35% HP mid-air.",
        "blood",
    ),
    "covenskyfleet": (
        "Coven Sky-Fleet", ("skycaptain", "witch", "battlemage"), "apex_industry", False,
        "Broom-riding and airship-borne battle-witches hurling hexed spells from above the clouds",
        "+9% spell power, +6 safe fall distance, +6% movement speed",
        "Melee hits restore 4 mana; hits have a 14% chance to inflict Poison or Wither, and Regeneration I while airborne.",
        "arcane",
    ),
    "hellfirewartrain": (
        "Hellfire War-Train", ("railbaron", "artillerist", "demonologist"), "apex_industry", False,
        "Armored cannon locomotives stoked by bound afrits and demon-forged shells",
        "+11% projectile damage, +20% knockback resistance, +6% movement speed",
        "Take 12% less explosion damage; Speed I & Haste I on trains or near teammates, and kills restore 12 Goety soul energy.",
        "fire",
    ),

    # =========================================================================
    # ATLAS 3: Apex • War, Steel & Ordnance (10)
    # =========================================================================
    "powertrooper": (
        "Power Trooper", ("network", "relichunter", "artillerist"), "apex_warfare", False,
        "Pneumatic exo-armor, wireless AE2 logistics, relics and heavy ordnance",
        "+4 armor, +10% projectile damage, +1.5 luck",
        "Sprinting hits apply Weakness for 4s; kills have a 4% chance to drop a Relic Experience Bottle.",
        "steel",
    ),
    "skyraider": (
        "Dreadnought Raider", ("artillerist", "skycaptain", "mariner"), "apex_warfare", False,
        "Cannon-armed airships, ocean warships and abyssal siege gunboats",
        "+12% projectile damage, +6 safe fall distance",
        "Projectiles fired while airborne or in water deal 16% more damage; Water Breathing when submerged.",
        "steel",
    ),
    "siegemaster": (
        "Siege Master", ("contraption", "artillerist", "slayer"), "apex_warfare", False,
        "Kinetic fortresses, heavy cannons and boss-breaking siege lines",
        "+12% projectile damage, +25% knockback resistance, +2 armor toughness",
        "Projectiles beyond 20 blocks deal +15% damage, and all hits deal +8% bonus damage to bosses.",
        "steel",
    ),
    "dragonsmith": (
        "Dragonsmith", ("industrialist", "dragonlord", "bladeforged"), "apex_warfare", False,
        "Dragonsteel forged in heavy blast furnaces into Silent Gear and Spartan masterpieces",
        "+8% attack damage, +3 armor toughness, burn time halved",
        "Melee hits on burning targets deal 14% more damage and ignite foes briefly.",
        "fire",
    ),
    "radiantpaladin": (
        "Radiant Paladin", ("divine", "enchanter", "bladeforged"), "apex_warfare", False,
        "Apotheosis-socketed holy plate, DivineRPG relics and radiant blades",
        "+8% attack damage, +4 armor, +3 armor toughness",
        "Blocking or killing undead/bosses grants Absorption I for 8s (30s CD).",
        "star",
    ),
    "aegisvanguard": (
        "Aegis Vanguard", ("network", "divine", "werewolf"), "apex_warfare", False,
        "Pneumatic combat telemetry fused with Draconic shields and feral speed",
        "+4 armor, +3 armor toughness, +8% movement speed",
        "Strength I at night or while below 60% health; take 8% less damage from bosses.",
        "tech",
    ),
    "arcanefoundry": (
        "Arcane Foundry-Gunner", ("industrialist", "artillerist", "thaumic"), "apex_warfare", False,
        "Void-metal heavy artillery cast in Immersive Engineering foundries and charged with vis",
        "+11% projectile damage, +3 armor, +20% knockback resistance",
        "Take 15% less explosion damage; kills restore 15 mana, and hits on burning targets deal 12% more damage.",
        "fire",
    ),
    "orbitalexterminator": (
        "Orbital Exterminator", ("atomic", "slayer", "realmwalker"), "apex_warfare", False,
        "Space-suited Ascendant hunter purging cosmic and outer-realm bosses with nuclear ordnance",
        "+8% attack damage, +4 armor, +3 armor toughness",
        "Deal 12% more damage to bosses; take 8% less damage outside the Overworld and Resistance I on other planets.",
        "tech",
    ),
    "planarbombardier": (
        "Planar Bombardier", ("artillerist", "riftarcanist", "realmwalker"), "apex_warfare", False,
        "Inter-dimensional artillery specialist hauling heavy ordnance through Waystones and outer rifts",
        "+12% projectile damage, +20% knockback resistance, +6% movement speed",
        "Take 10% less damage outside the Overworld and 12% less explosion damage; airborne projectiles deal +14% damage.",
        "arcane",
    ),
    "dreadartillerist": (
        "Dread Cannoneer", ("reaper", "artillerist", "mariner"), "apex_warfare", False,
        "Ghost-ship gunner firing soul-forged broadsides across frozen and haunted seas",
        "+11% projectile damage, +5% crit chance, +15% knockback resistance",
        "Water Breathing in water; deal 14% more damage while wet or against enemies below 35% health.",
        "soul",
    ),

    # =========================================================================
    # ATLAS 4: Apex • Blood, Blade & Shadow (10 — includes Blood Dragon)
    # =========================================================================
    "blooddragon": (
        "Blood Dragon", ("dragonlord", "bloodmage", "vampire"), "apex_occult_war", False,
        "Sanguine wyrm-lord drinking dragonfire and Life Essence to fuel immortal crimson ascension",
        "+9% attack damage, +6 max health, +3 armor toughness, burn time halved",
        "Deal 14% more damage while mounted or vs burning foes; hits have a 16% chance to ignite & heal 3 HP (5 HP mounted), and kills heal 10% max HP (8s CD).",
        "blood",
    ),
    "sanguineoverlord": (
        "Sanguine Overlord", ("vampire", "bloodmage", "slayer"), "apex_occult_war", False,
        "Immortal crimson sovereign hunting Ascendants to feed Tier-5 Blood Altars",
        "+8% attack damage, +6 max health",
        "Deal 10% more damage to bosses; kills heal 10% of max health (8s CD).",
        "blood",
    ),
    "bloodknight": (
        "Blood Knight", ("vampire", "bladeforged", "witch"), "apex_occult_war", False,
        "Armored vampire duelist weaving hexed blades and crimson sustain",
        "+8% attack damage, +3 armor, +2 max health",
        "Kills heal 10% max health (10s CD) and melee strikes have a 15% chance to inflict Wither for 4s.",
        "blood",
    ),
    "gravehunter": (
        "Grave Hunter", ("reaper", "slayer", "ranger"), "apex_occult_war", False,
        "Long-range soul-harvesting tracker claiming every boss trophy",
        "+6% crit chance, +8% projectile damage, +5% attack damage",
        "Deal 14% more damage to bosses and enemies below 35% health.",
        "soul",
    ),
    "soulreaver": (
        "Soul Reaver", ("reaper", "battlemage", "bloodmage"), "apex_occult_war", False,
        "Crimson scythe-caster weaving Malum spirits, Blood Magic and Iron's spells",
        "+8% spell power, +6% crit chance, +4 max health",
        "Melee hits restore 4 mana and have a 12% chance to heal 2 health.",
        "soul",
    ),
    "soulskinner": (
        "Soul Skinner", ("reaper", "werewolf", "riftarcanist"), "apex_occult_war", False,
        "Planar spirit-harvesting predator stalking outer dimensions in beast form",
        "+6% crit chance, +7% attack damage, +6% movement speed",
        "Take 8% less damage outside the Overworld; deal 12% more damage to enemies below 35% health.",
        "soul",
    ),
    "bloodmoonpredator": (
        "Bloodmoon Predator", ("vampire", "werewolf", "ranger"), "apex_occult_war", False,
        "Apex nocturnal stalker uniting vampire bloodlust, lunar fury and long-range ambush archery",
        "+8% attack damage, +10% projectile damage, +7% movement speed",
        "Strength I & Night Vision under the night sky; arrows beyond 18 blocks deal +12% damage, and kills heal 9% max HP (9s CD).",
        "blood",
    ),
    "demonberserker": (
        "Demon-Blooded Berserker", ("werewolf", "bladeforged", "demonologist"), "apex_occult_war", False,
        "Feral blade-master bound in demonic chalk pacts, surging stronger as blood spills",
        "+10% attack damage, +3 armor, +6% movement speed",
        "Strength I at night or below 55% health; sprinting melee hits weaken foes and kills restore 15 Goety soul energy.",
        "fire",
    ),
    "soulexecutioner": (
        "Soul-Forged Executioner", ("enchanter", "slayer", "reaper"), "apex_occult_war", False,
        "Mythic-enchanted soul reaper executing weakened bosses and harvesting perfected essences",
        "+7% crit chance, +8% attack damage, +1.5 luck",
        "Deal 14% more damage to bosses and enemies below 35% health; kills have a 6% chance to grant 16 bonus XP.",
        "soul",
    ),
    "blightedreaver": (
        "Blighted Reaver", ("druid", "reaper", "relichunter"), "apex_occult_war", False,
        "Rot-scything artifact stalker harvesting spirits and relics from decaying wilds",
        "+6% crit chance, +4 max health, +2 luck",
        "Regeneration I outdoors; deal 12% more damage below 35% target HP and 4% chance on kill for a Relic XP Bottle.",
        "nature",
    ),

    # =========================================================================
    # ATLAS 5: Apex • Coven, Soul & Necromancy (10)
    # =========================================================================
    "warlock": (
        "Warlock", ("battlemage", "demonologist", "divine"), "apex_dark_arts", False,
        "Forbidden pacts, destructive Iron's spells and Divine/Draconic dark ascension",
        "+15% spell power, +50 max mana, -4 max health",
        "Spell kills restore 35 mana, grant 15 Goety soul energy, and deal +8% bonus damage to bosses.",
        "soul",
    ),
    "plaguewitch": (
        "Plague Witch", ("witch", "necromancer", "druid"), "apex_dark_arts", False,
        "Blighted botany, cauldron curses and rot-borne undead swarms",
        "+8% spell power, +4 max health",
        "Hits have an 18% chance to apply Wither for 5s; your nearby undead summons gain Strength I.",
        "wild",
    ),
    "abyssalsovereign": (
        "Abyssal Sovereign", ("necromancer", "mariner", "bloodmage"), "apex_dark_arts", False,
        "Undead deep-sea fleet commanding drowned legions and crimson tides",
        "+4 max health, +3 armor, +40 max mana",
        "Water Breathing and +14% damage in water; nearby summons gain Strength I and Resistance I.",
        "frost",
    ),
    "dreadmechanist": (
        "Dread Mechanist", ("necromancer", "contraption", "demonologist"), "apex_dark_arts", False,
        "Soul-powered Create factories staffed by bound demons and undead thralls",
        "+3 armor, +0.75 block reach, +40 max mana",
        "Nearby summons gain Strength I; spell and melee kills grant 12 Goety soul energy.",
        "soul",
    ),
    "cursebreaker": (
        "Cursebreaker", ("witch", "relichunter", "werewolf"), "apex_dark_arts", False,
        "Hex-warded relic hunter fighting in lunar beast form with coven brews",
        "+2 luck, +6% attack damage, +6% movement speed",
        "Eating cleanses a negative effect and heals 2 HP (20s CD); 4% chance for kills to drop Relic XP Bottles.",
        "wild",
    ),
    "dracolich": (
        "Dracolich Ascendant", ("dragonlord", "necromancer", "divine"), "apex_dark_arts", False,
        "Undying draconic necromancer commanding risen skeletal hosts with Draconic-Divine supremacy",
        "+4 armor, +4 armor toughness, +50 max mana, burn time halved",
        "Take 8% less damage from bosses; nearby summons gain Strength II & Resistance I, and kills grant 15 Goety soul energy.",
        "soul",
    ),
    "starlitironlich": (
        "Starlit Iron-Lich", ("industrialist", "necromancer", "stargazer"), "apex_dark_arts", False,
        "Steel-clad celestial necromancer powering astral rituals with industrial blast furnaces",
        "+4 armor, +8% spell power, +50 max mana",
        "Night Vision & +12% spell power under the night sky; nearby undead summons gain Strength I & Resistance I.",
        "soul",
    ),
    "sanguinebotanist": (
        "Crimson Briar-Lord", ("bloodmage", "druid", "ranger"), "apex_dark_arts", False,
        "Blood-fed wildwood marksman cultivating thorny rituals and crimson healing blooms",
        "+9% projectile damage, +6 max health, +6% spell power",
        "Regeneration I outdoors; projectile and spell hits have a 14% chance to heal 2.5 HP and inflict Poison for 4s.",
        "blood",
    ),
    "familiararchon": (
        "Familiar Archon", ("beasttamer", "demonologist", "sourceweaver"), "apex_dark_arts", False,
        "Grand summoner uniting mythical tamed beasts, Ars familiars and bound Occultism spirits",
        "+8% spell power, +60 max mana, +4 max health",
        "Nearby tamed companions and bound summons gain Strength I & Resistance I; spell kills restore 20 mana & 10 soul energy.",
        "arcane",
    ),
    "voidspellsinger": (
        "Void Spellsinger", ("thaumic", "sourceweaver", "necromancer"), "apex_dark_arts", False,
        "Eldritch choir-mage weaving Thaumic void aspects, Ars glyphs and dark soul resonance",
        "+11% spell power, +70 max mana, +2 armor",
        "Spell kills restore 22 mana and grant Haste I for 8s; nearby undead summons gain Strength I.",
        "arcane",
    ),

    # =========================================================================
    # ATLAS 6: Apex • Dragon, Beast & Tide (10 — includes Dragon Sorcerer)
    # =========================================================================
    "dragonsorcerer": (
        "Dragon Sorcerer", ("dragonlord", "sourceweaver", "stargazer"), "apex_primal", False,
        "Starlight-attuned dragon caster channeling Ars Source glyphs and ancient draconic flame",
        "+12% spell power, +80 max mana, +3 armor toughness, burn time halved",
        "+12% spell power under the night sky and +12% damage while mounted or vs burning foes; spell kills restore 20 mana & grant Resistance I for 6s.",
        "arcane",
    ),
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
    "tidecaller": (
        "Tidecaller", ("mariner", "sourceweaver", "railbaron"), "apex_primal", False,
        "Storm-weaving sea mage linking coastal ports by rail and glyph tides",
        "+8% spell power, +50 max mana, +6% movement speed",
        "Dolphin's Grace & Water Breathing in water; spell kills grant Speed I and Haste I for 8s.",
        "frost",
    ),
    "hexstalker": (
        "Hex Stalker", ("witch", "slayer", "dragonlord"), "apex_primal", False,
        "Brew-fortified monster hunter slaying dragons and Ascendants with cursed steel",
        "+8% attack damage, +2 armor toughness, burn time halved",
        "Deal 10% more damage to bosses; hits have a 15% chance to inflict Wither for 4s.",
        "fire",
    ),
    "leviathanhunter": (
        "Leviathan Hunter", ("mariner", "slayer", "bladeforged"), "apex_primal", False,
        "Deep-ocean boss slayer cleaving sea serpents and abyssal horrors with heavy Silent Gear blades",
        "+9% attack damage, +3 armor, +2 armor toughness",
        "Water Breathing & Dolphin's Grace when wet; +14% damage while wet and +10% damage to bosses.",
        "frost",
    ),
    "mythiclycan": (
        "Mythic Lycan", ("enchanter", "slayer", "werewolf"), "apex_primal", False,
        "Apotheosis-empowered lunar werewolf tearing through Mythic bosses under the full moon",
        "+9% attack damage, +7% movement speed, +1.5 luck",
        "Strength I & Night Vision under the night sky; deal 12% more damage to bosses and 6% chance on kill for 14 XP.",
        "nature",
    ),
    "radiantwildhunter": (
        "Radiant Wild-Hunter", ("ranger", "divine", "beasttamer"), "apex_primal", False,
        "Divine-armed mounted archer hunting Ascendants alongside armored wild companions",
        "+11% projectile damage, +3 armor toughness, +4 max health",
        "Arrows beyond 18 blocks deal +14% damage; take 8% less damage from bosses and mounts/pets gain Resistance I.",
        "holy",
    ),
    "tidalbotanist": (
        "Tidal Botanist", ("contraption", "mariner", "druid"), "apex_primal", False,
        "Waterwheel-driven kelp & herb bio-harvesters cultivating abyssal flora across every coast",
        "+4 max health, +0.75 block reach, +12% mining speed, +6% movement speed",
        "Water Breathing & Dolphin's Grace when wet; Regeneration I outdoors, and mined blocks have a 5% chance for 5 XP.",
        "nature",
    ),

    # =========================================================================
    # ATLAS 7: Apex • Starlight, Rift & Runes (10)
    # =========================================================================
    "thaumicwarrior": (
        "Thaumic Warrior", ("thaumic", "bladeforged", "battlemage"), "apex_arcana", False,
        "Void-metal runeblades, Iron's Spellbooks melee casting and aspect plate",
        "+10% attack damage, +6% spell power, +50 max mana",
        "Melee hits restore 5 mana; above 75% mana melee hits deal 12% more damage.",
        "arcane",
    ),
    "arcanearcher": (
        "Arcane Archer", ("sourceweaver", "ranger", "riftarcanist"), "apex_arcana", False,
        "Glyph-tipped bows, warp-shot arrows and Forbidden & Arcanus precision",
        "+12% projectile damage, +60 max mana, +5% movement speed",
        "Projectile hits mark targets for 6s; your next spell on a marked target deals 24% more damage.",
        "arcane",
    ),
    "voidpilgrim": (
        "Void Pilgrim", ("thaumic", "realmwalker", "demonologist"), "apex_arcana", False,
        "Eldritch void-scholar binding outer-realm horrors across every dimension",
        "+9% spell power, +50 max mana, +5% movement speed",
        "Take 10% less damage outside the Overworld; spell kills restore 25 mana and 12 soul energy.",
        "void",
    ),
    "starforged": (
        "Starforged", ("atomic", "stargazer", "dragonlord"), "apex_arcana", False,
        "Antimatter starlight forges powering awakened draconic and orbital cores",
        "+4 armor, +4 armor toughness, burn time halved",
        "Resistance I in space or under the night sky; melee hits on burning foes deal 12% more damage.",
        "star",
    ),
    "runicmainframe": (
        "Runic Mainframe", ("network", "thaumic", "vampire"), "apex_arcana", False,
        "Nocturnal digital aura networks automating Thaumic research and crimson logistics",
        "+8% spell power, +50 max mana, +3 armor",
        "Kills heal 8% max health (10s CD) and restore 20 mana.",
        "void",
    ),
    "chronoartificer": (
        "Chrono-Artificer", ("atomic", "enchanter", "necromancer"), "apex_arcana", False,
        "Nuclear enchanting engines bending time, death and immortal legions",
        "+4 armor, +1.5 luck, +50 max mana",
        "Falling below 40% health grants Absorption II for 10s (85s CD); nearby undead summons gain Strength I.",
        "soul",
    ),
    "cyberspellblade": (
        "Cyber-Spellblade", ("network", "battlemage", "bladeforged"), "apex_arcana", False,
        "Pneumatic exo-frame duelist welding Silent Gear spellblades to digital combat telemetry",
        "+9% attack damage, +7% spell power, +3 armor",
        "Melee hits restore 5 mana and sprinting strikes inflict Weakness; kills recharge held FE gear by 2,500 FE and grant Speed I.",
        "lightning",
    ),
    "arcanerelicshot": (
        "Arcane Relic-Marksman", ("battlemage", "ranger", "relichunter"), "apex_arcana", False,
        "Spell-slinging relic archer chaining enchanted arrows into devastating arcane finishers",
        "+11% projectile damage, +7% spell power, +1.5 luck",
        "Arrows beyond 18 blocks deal +14% damage and restore 6 mana; 4% chance on kill to drop a Relic XP Bottle.",
        "arcane",
    ),
    "eclipseharbinger": (
        "Eclipse Harbinger", ("vampire", "stargazer", "riftarcanist"), "apex_arcana", False,
        "Star-eclipsing night lord drifting between outer realms on nocturnal starlight",
        "+8% spell power, +60 max mana, +6% movement speed, +3 max health",
        "Night Vision & +12% spell power under the night sky; take 8% less damage outside the Overworld and kills heal 8% max HP (10s CD).",
        "soul",
    ),
    "celestialoracle": (
        "Celestial Oracle", ("stargazer", "divine", "witch"), "apex_arcana", False,
        "Star-reading coven prophet blending celestial constellations, Draconic-Divine wards and potent brews",
        "+9% spell power, +3 armor toughness, +4 max health",
        "Night Vision & +12% spell power under the night sky; take 8% less damage from bosses and eating cleanses a debuff (20s CD).",
        "holy",
    ),

    # =========================================================================
    # ATLAS 8: Apex • Realms, Relics & Convergence (10)
    # =========================================================================
    "relictamer": (
        "Relic Tamer", ("relichunter", "beasttamer", "skycaptain"), "apex_horizons", False,
        "Sky-faring safari hunter collecting artifacts and airborne mounts",
        "+2 luck, +6 safe fall distance, +5% movement speed",
        "You and your mount gain Resistance I and Regeneration I while riding or gliding.",
        "sky",
    ),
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
    "dimensionalstalker": (
        "Dimensional Stalker", ("realmwalker", "vampire", "beasttamer"), "apex_horizons", False,
        "Planar night-stalker taming eldritch beasts across every shadow dimension",
        "+6% attack damage, +6% movement speed, +4 max health",
        "Take 8% less damage outside the Overworld; kills heal 8% max health (10s CD) and buff nearby pets.",
        "blood",
    ),
    "riftwyrmadmiral": (
        "Rift-Wyrm Admiral", ("dragonlord", "skycaptain", "riftarcanist"), "apex_horizons", False,
        "Airship and dragon-riding planar commander crossing dimensional rifts on flaming wings",
        "+8 safe fall distance, +3 armor toughness, +6% movement speed, +50 max mana",
        "Take 8% less damage outside the Overworld; +12% damage while mounted or airborne, and Slow Falling safeguard below 35% HP.",
        "fire",
    ),
    "ironrelichunter": (
        "Iron Reliquary", ("industrialist", "relichunter", "enchanter"), "apex_horizons", False,
        "Diesel-age artifact collector reforging socketed jewelry and Apotheosis relics in steel mills",
        "+2.5 luck, +3 armor, +2 armor toughness",
        "Kills have a 5% chance to drop a Relic XP Bottle and 6% chance for 14 bonus XP; burn time reduced by 35%.",
        "steel",
    ),
    "riftbladetamer": (
        "Rift-Blade Tamer", ("beasttamer", "bladeforged", "riftarcanist"), "apex_horizons", False,
        "Planar sword-rider leading mythical packs through Waystones and outer rifts",
        "+8% attack damage, +6% movement speed, +50 max mana",
        "Take 8% less damage outside the Overworld; sprinting hits weaken foes, and mounts/pets gain Resistance I & Strength I.",
        "steel",
    ),
    "astralmonarch": (
        "Astral Monarch", ("divine", "skycaptain", "relichunter"), "apex_horizons", False,
        "Relic-crowned sovereign commanding winged sky-fleets with Divine & Draconic authority",
        "+3 armor toughness, +8 safe fall distance, +2 luck, +6% movement speed",
        "Take 8% less damage from bosses; Regeneration I while flying or gliding, and 5% chance on kill for a Relic XP Bottle.",
        "holy",
    ),
    "safarifoundry": (
        "Safari Foundry", ("industrialist", "beasttamer", "realmwalker"), "apex_horizons", False,
        "Heavy diesel expedition rigs capturing and equipping mythical packs across outer realms",
        "+4 armor, +4 max health, +6% movement speed",
        "Take 8% less damage outside the Overworld; burn time reduced by 35%, and mounts/tamed companions gain Resistance I.",
        "steel",
    ),
    "moonrailstalker": (
        "Moon-Rail Stalker", ("railbaron", "realmwalker", "werewolf"), "apex_horizons", False,
        "Nocturnal inter-realm express hunted by lunar pack-runners bounding between stations",
        "+8% attack damage, +8% movement speed, +1.5 luck",
        "Strength I & Night Vision at night; Speed I & Haste I on trains or near teammates, and 8% DR outside the Overworld.",
        "nature",
    ),
}

APEX = HYBRIDS
