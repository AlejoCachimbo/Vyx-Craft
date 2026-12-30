"""The 5 Main Paths, their 30 Specializations, 24 Advanced Specializations and the 12 keystones.

Slugs are permanent: quest ids, item ids (vyx:emblem_<slug>, vyx:crest_<slug>) and textures use them.
"""

# main slug: (title, tagline, [(special slug, title, focus, mods it joins)])
MAIN_PATHS = {
    "engineer": ("The Engineer", "Build machines that build the rest", [
        ("contraption", "Contraption Engineer", "Kinetic factories and moving machines", "create create_connected create_sa"),
        ("railbaron", "Rail Baron", "Trains, logistics and supply lines", "railways create create_mobile_packages createrailwaysnavigator"),
        ("industrialist", "Heavy Industrialist", "Multiblocks, steel, diesel and high voltage", "immersiveengineering createdieselgenerators createaddition oritech"),
        ("atomic", "Atomic Scientist", "Ore multiplication, fission, fusion and antimatter", "mekanism mekanismgenerators mekanism_extras mekmm powah"),
        ("network", "Network Architect", "Digital storage, conduits and computers", "ae2 extendedae megacells enderio computercraft appmek"),
        ("pressure", "Pressure Technician", "Compressed air, drones and programmed defense", "pneumaticcraft appliedpneumatics hostilenetworks mekanism"),
    ]),
    "archmage": ("The Archmage", "Learn every school, then bend them together", [
        ("battlemage", "Battlemage", "Cast in melee with spellbooks and spellblades", "irons_spellbooks cataclysm_spellbooks simplyswords create_wizardry"),
        ("sourceweaver", "Source Weaver", "Glyph spells, familiars and source machines", "ars_nouveau arseng ars_creo eio_source_conduits"),
        ("thaumic", "Thaumic Scholar", "Research, aspects and forbidden study", "thaumaturge occultism forbidden_arcanus"),
        ("stargazer", "Stargazer", "Constellations, starlight and attunement", "astralsorcery appliedas eternal_starlight"),
        ("witch", "Hedge Witch", "Herbs, brews, brooms and covens", "hexerei hexalia farmersdelight goety"),
        ("enchanter", "Grand Enchanter", "Affixes, gems and perfect enchantments", "apotheosis apothic_enchanting create_enchantment_industry"),
    ]),
    "occultist": ("The Occultist", "Take power from blood, bone and spirits", [
        ("vampire", "Vampire Lord", "Blood, levels and lordship over the night", "vampirism vampiresdelight create_vampirism neovitae"),
        ("werewolf", "Alpha Werewolf", "Beast, survivalist and human forms", "werewolves vampirism mutantmonsters"),
        ("necromancer", "Necromancer", "Raise and command an undead army", "goety goety_cataclysm goetyiron tombstone"),
        ("bloodmage", "Blood Mage", "Altars, crests and the price of power", "neovitae evilcraft bmaddon irons_spellbooks"),
        ("reaper", "Soul Reaper", "Harvest spirits with scythe and malice", "malum evilcraft tombstone"),
        ("demonologist", "Demonologist", "Bind spirits in chalk and put them to work", "occultism goety thaumaturge"),
    ]),
    "warrior": ("The Warrior", "Win with steel, aim and nerve", [
        ("bladeforged", "Blade-Forged Knight", "Custom weapons, plate and duels", "silentgear spartanweaponry simplyswords bettercombat"),
        ("ranger", "Ranger", "Bows, traps and speed", "simplybows spartanweaponry naturalist"),
        ("artillerist", "Artillerist", "Cannons, muskets and radar", "createbigcannons cbc_at create_radar musketmod immersiveengineering"),
        ("dragonlord", "Dragonlord", "Slay, tame and wear dragons", "iceandfire draconicevolution iceandfire_create"),
        ("relichunter", "Relic Hunter", "Set relics, artifacts and jewelry", "relics artifacts reliquified_ars_nouveau jewelry"),
        ("slayer", "Boss Slayer", "Every arena, every trophy, the Ascendants", "cataclysm mowziesmobs legendary_monsters bosses_of_mass_destruction"),
    ]),
    "voyager": ("The Voyager", "Cross every sky and settle every shore", [
        ("starpath", "Star Path Astronaut", "From starlight to rockets to another sun", "stellaris ad_astra astralsorcery eternal_starlight"),
        ("skycaptain", "Sky Captain", "Airships, planes and physics", "aeronautics simulated immersive_aircraft createpropulsion aeroworks"),
        ("realmwalker", "Realm Walker", "Twilight, Aether, Undergarden and the Otherside", "twilightforest aether undergarden deeperdarker"),
        ("divine", "Divine Champion", "The twin gates of DivineRPG", "divinerpg draconicevolution"),
        ("governor", "Colony Governor", "Towns, guards, trade and claims", "minecolonies guardvillagers bountiful"),
        ("chef", "Grand Chef", "A kitchen that feeds an army", "farmersdelight create_central_kitchen sliceanddice twilightdelight arsdelight"),
    ]),
}

SPECIAL = {s[0]: (main, *s[1:]) for main, (_, _, specials) in MAIN_PATHS.items() for s in specials}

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

# Advanced Specializations: each combines two Specializations from different Main Paths into one play style with its own page (hybrid_<slug>)
# and a Crest (vyx:crest_<slug>). Attune to one Crest at a time for its bonus.
# slug: (title, path a, path b, how it plays, always-on bonus, trait)
HYBRIDS = {
    "technomancer": ("Technomancer", "network", "sourceweaver", "Run Source and spells through a digital network",
        "+10% spell power, +50 max mana", "Killing with a spell gives Haste II for 10 seconds."),
    "spellwright": ("Spellwright", "contraption", "enchanter", "Automate enchanting, affixes and gems on kinetic lines",
        "+1 luck, +0.5 block reach", "Each block you mine has a 5% chance to give 5 experience."),
    "soulmachinist": ("Soul Machinist", "atomic", "demonologist", "Bound spirits working beside reactors",
        "+4 armor, +2 armor toughness", "Falling below 40% health gives Absorption II for 10 seconds, once every 90 seconds."),
    "bloodengineer": ("Blood Engineer", "industrialist", "bloodmage", "Industrial blood: pumps, tanks and altars",
        "+4 max health, +5% attack damage", "Melee hits have a 10% chance to heal 2 health."),
    "siegemaster": ("Siege Master", "contraption", "artillerist", "Moving forts with real guns",
        "+10% projectile damage, +20% knockback resistance", "Projectiles that hit from more than 20 blocks away deal 15% more damage."),
    "powertrooper": ("Power Trooper", "pressure", "bladeforged", "Pressurized armor and a forged blade",
        "+3 armor, +5% movement speed", "Melee hits while sprinting apply Weakness for 4 seconds."),
    "dragonsmith": ("Dragonsmith", "industrialist", "dragonlord", "Dragon bone and dragonsteel in heavy furnaces",
        "+3 armor toughness, burn time halved", "Melee hits on burning targets deal 10% more damage."),
    "rocketeer": ("Rocketeer", "atomic", "starpath", "Nuclear industry on other planets",
        "+6 safe fall distance, +3 armor", "Resistance I while you are on another planet or in orbit."),
    "railmagnate": ("Rail Magnate", "railbaron", "governor", "Colonies joined by trains",
        "+1 luck, +2 max health", "Speed I and Haste I while a teammate is within 32 blocks."),
    "moonseer": ("Moonseer", "stargazer", "werewolf", "Starlight by night, claws by moonlight",
        "+5% attack damage, +5% spell power", "Strength I and Night Vision at night under the open sky."),
    "warlock": ("Warlock", "battlemage", "demonologist", "Pacts, familiars and destructive spells",
        "+12% spell power, -2 max health", "Killing with a spell restores 30 mana and gives 10 Goety soul energy."),
    "plaguewitch": ("Plague Witch", "witch", "necromancer", "Brews and curses carried by the dead",
        "+5% spell power, +2 max health", "Your hits have a 15% chance to apply Wither for 4 seconds."),
    "thaumicwarrior": ("Thaumic Warrior", "thaumic", "bladeforged", "Void metal, runes and aspect-charged steel",
        "+8% attack damage, +40 max mana", "Melee hits restore 4 mana. Above 80% mana they also deal 10% more damage."),
    "arcanearcher": ("Arcane Archer", "sourceweaver", "ranger", "Enchanted arrows and glyph-tipped bows",
        "+10% projectile damage, +40 max mana", "Projectile hits mark a target for 6 seconds. Your next spell on it deals 20% more damage."),
    "astralnavigator": ("Astral Navigator", "stargazer", "skycaptain", "Fly by the constellations",
        "+6 safe fall distance, +5% movement speed", "Regeneration I while gliding, flying or above height 200."),
    "hearthwitch": ("Hearth Witch", "witch", "chef", "A kitchen that heals and protects",
        "+2 max health, +1 luck", "Eating heals you and teammates within 16 blocks for 2 health and removes one harmful effect, once every 30 seconds."),
    "bloodknight": ("Blood Knight", "vampire", "bladeforged", "A vampire in plate armor",
        "+6% attack damage, +2 armor", "Kills heal 10% of your max health, once every 10 seconds."),
    "beastrider": ("Beast Rider", "werewolf", "dragonlord", "Fight from the back of something larger",
        "+5% attack damage, +2 max health", "You and your mount have Resistance I while you ride a living creature."),
    "gravehunter": ("Grave Hunter", "reaper", "slayer", "Collect the souls of bosses",
        "+5% critical hit chance, +5% attack damage", "You deal 10% more damage to bosses below 30% health."),
    "lichregent": ("Lich Regent", "necromancer", "governor", "A living town with an undead garrison",
        "+3 armor, +30 max mana", "Your summons and pets within 16 blocks have Strength I."),
    "voidpilgrim": ("Void Pilgrim", "demonologist", "realmwalker", "Third Eye open in every realm",
        "+5% movement speed, +5% spell power", "You take 8% less damage outside the Overworld."),
    "skyraider": ("Sky Raider", "artillerist", "skycaptain", "Air support with cannons and bombs",
        "+8% projectile damage, +4 safe fall distance", "Projectiles you fire while off the ground deal 12% more damage."),
    "godslayer": ("Godslayer", "slayer", "divine", "The hardest bosses of every realm",
        "+5% attack damage, +2 armor toughness", "You deal 8% more damage to bosses."),
    "treasurehunter": ("Treasure Hunter", "relichunter", "realmwalker", "Loot every realm and wear the best of it",
        "+2 luck, +5% movement speed", "Kills have a 4% chance to drop a Relic Experience Bottle."),
}
