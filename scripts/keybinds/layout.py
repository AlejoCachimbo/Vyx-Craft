#!/usr/bin/env python3
"""Single source of truth for the Vyx-Craft default keybind layout.

Generates:
  - config/defaultoptions/keybindings.txt  (Default Options mod for new installs)
  - scripts/keybinds/migration.json        (Migration table for existing players)
  - docs/KEYBINDS.md                       (Player cheat sheet + ASCII keyboard map)

Run:
  python3 scripts/keybinds/layout.py
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
KEYBINDINGS_OUT = REPO_ROOT / "config" / "defaultoptions" / "keybindings.txt"
MIGRATION_OUT = REPO_ROOT / "scripts" / "keybinds" / "migration.json"
DOCS_OUT = REPO_ROOT / "docs" / "KEYBINDS.md"

UNBOUND = "key.keyboard.unknown"


@dataclass(frozen=True)
class Bind:
    id: str
    key: str            # e.g. "key.keyboard.v" or "key.keyboard.unknown"
    modifier: str       # "NONE", "ALT", "SHIFT", "CONTROL"
    orig_key: str       # Mod's original default key (from bytecode)
    orig_modifier: str  # Mod's original default modifier (from bytecode)
    label: str          # Short player-facing action label
    group: str          # Theme group name (or "Unbound (Rare / Duplicate)")
    mod: str            # Mod display name
    reason: str         # Why this key/modifier/unbound choice was made

    def format_value(self, key: str | None = None, modifier: str | None = None) -> str:
        k = self.key if key is None else key
        m = self.modifier if modifier is None else modifier
        if m == "NONE" or k == UNBOUND:
            return k
        return f"{k}:{m}"

    def orig_value(self) -> str:
        return self.format_value(self.orig_key, self.orig_modifier)

    def target_value(self) -> str:
        return self.format_value(self.key, self.modifier)


# Vanilla keys: NEVER touched by layout.py (Rule 4).
VANILLA_KEYS: frozenset[str] = frozenset({
    "key.attack", "key.use", "key.forward", "key.left", "key.back", "key.right",
    "key.jump", "key.sneak", "key.sprint", "key.drop", "key.inventory", "key.chat",
    "key.playerlist", "key.pickItem", "key.command", "key.socialInteractions",
    "key.screenshot", "key.togglePerspective", "key.smoothCamera", "key.fullscreen",
    "key.spectatorOutlines", "key.swapOffhand", "key.saveToolbarActivator",
    "key.loadToolbarActivator", "key.advancements",
    *(f"key.hotbar.{i}" for i in range(1, 10)),
})

# Combat keys: secondary actions may ONLY use ALT (never SHIFT or CONTROL) (Rule 1).
COMBAT_KEYS: frozenset[str] = frozenset({
    "key.keyboard.q", "key.keyboard.e", "key.keyboard.r", "key.keyboard.f",
    "key.keyboard.g", "key.keyboard.v", "key.keyboard.c", "key.keyboard.x",
    "key.keyboard.z",
    *(f"key.keyboard.{i}" for i in range(1, 10)),
    *(f"key.mouse.{i}" for i in range(1, 16)),
    "key.mouse.left", "key.mouse.right", "key.mouse.middle",
})

# Bytecode-verified mods/keys that read raw GLFW keycodes instead of KeyMapping modifiers.
# Modifiers will NOT work on these keybinds — keep them plain or unbound.
RAW_KEY_PREFIXES: tuple[str, ...] = (
    "key.ars_nouveau.",
    "key.cataclysm.",
    "key.oritech.",
    "key.aether.",
    "key.clientsort.",
    "key.spartan_weaponry_unofficial.",
    "railways.keyinfo.",
)

# GUI-only prefixes/IDs verified via bytecode (do not conflict with IN_GAME binds).
GUI_ONLY_PREFIXES: tuple[str, ...] = (
    "key.jei.",
    "key.ftbquests.gui.",
    "key.ftbquests.gui_editor.",
    "key.ftbquests.gui_quest_panel.",
    "key.craftingtweaks.",
    "key.clientsort.",
    "key.silentgear.",
    "key.sophisticatedcore.",
    "key.simplytooltips.",
    "legendarytooltips.key.",
    "key.extendedae.",
)

GUI_ONLY_IDS: frozenset[str] = frozenset({
    "key.guideme.guide",
    "key.apotheosis.link_item_to_chat",
    "key.apotheosis.compare_equipment",
    "key.mekanism.description",
    "key.ponder.ponder",
    "key.ars_nouveau.open_documentation",
    "key.relics.research_relic",
    "deployer.key.value_edit_box",
})

# Explicit overlap whitelist for IN_GAME / UNIVERSAL binds (Rule 3).
# Keyed by (key_code, modifier) -> {"ids": frozenset, "reason": str}.
OVERLAP_WHITELIST: dict[tuple[str, str], dict[str, object]] = {
    ("key.keyboard.z", "NONE"): {
        "ids": frozenset({
            "key.cataclysm.ability",
            "key.cataclysm.helmet_ability",
            "key.legendary_monsters.helmet_ability",
            "key.deep_aether.stratus_dash_ability.desc",
            "key.deeperdarker.boost",
        }),
        "reason": "Mutually exclusive armor/set abilities (cannot wear two helmets/sets simultaneously; Cataclysm reads raw keys so stays plain Z).",
    },
    ("key.keyboard.c", "NONE"): {
        "ids": frozenset({
            "key.saveToolbarActivator",
            "justzoom.keybinds.keybind.zoom",
        }),
        "reason": "Vanilla saveToolbarActivator only fires in Creative mode; Just Zoom is Survival/general.",
    },
    ("key.keyboard.x", "NONE"): {
        "ids": frozenset({
            "key.loadToolbarActivator",
            "key.ars_nouveau.next_slot",
            "key.dragon_down",
        }),
        "reason": "loadToolbarActivator is Creative-only; dragon_down only fires while riding an Ice & Fire dragon.",
    },
    ("key.keyboard.q", "ALT"): {
        "ids": frozenset({
            "keys.vampirism.suck",
            "keys.werewolves.bite",
        }),
        "reason": "Mutually exclusive Vampirism factions (a player cannot be both a Vampire and a Werewolf).",
    },
    ("key.keyboard.e", "ALT"): {
        "ids": frozenset({
            "keys.werewolves.leap",
            "keys.vampirism.vision",
        }),
        "reason": "Mutually exclusive Vampirism factions (Werewolf Leap vs Vampire Switch Vision).",
    },
    ("key.keyboard.r", "NONE"): {
        "ids": frozenset({
            "keybinds.combat_roll.roll",
            "key.dragon_fireAttack",
            "key.immersive_aircraft.dismount",
            "key.createbigcannons.pitch_mode",
            "key.hexerei.broomActivate",
            "key.goety.mount.roar",
            "key.ad_astra.open_radio",
        }),
        "reason": "Combat Roll is on foot only; the rest only fire while riding/piloting a mutually exclusive mount, vehicle, cannon carriage, or broom.",
    },
    ("key.keyboard.s", "NONE"): {
        "ids": frozenset({
            "key.back",
            "key.immersiveengineering.magnetEquip",
        }),
        "reason": "Immersive Engineering intentionally uses double-tap S via a custom conflict context to equip the Magnetic Shield Glove without blocking walking backward.",
    },
    ("key.keyboard.g", "NONE"): {
        "ids": frozenset({
            "key.simplyswords.mainhand_ability",
            "key.dragon_strike",
        }),
        "reason": "dragon_strike only fires while riding an Ice & Fire dragon.",
    },
    ("key.keyboard.b", "NONE"): {
        "ids": frozenset({
            "key.sophisticatedbackpacks.open_backpack",
            "key.immersive_aircraft.boost",
        }),
        "reason": "immersive_aircraft.boost only fires while piloting an aircraft.",
    },
    ("key.keyboard.h", "NONE"): {
        "ids": frozenset({
            "accessories.key.open_accessories_screen",
            "key.immersive_machinery.action",
        }),
        "reason": "immersive_machinery.action only fires while piloting a machine.",
    },
    ("key.keyboard.grave.accent", "NONE"): {
        "ids": frozenset({
            "key.l2mods.dig",
            "key.immersive_aircraft.mouse_control",
        }),
        "reason": "immersive_aircraft.mouse_control only fires while piloting an aircraft.",
    },
    ("key.keyboard.m", "NONE"): {
        "ids": frozenset({
            "gui.xaero_open_map",
            "key.structurize.mirror",
        }),
        "reason": "Structurize mirror only activates while placing a build-tool schematic preview.",
    },
    ("key.keyboard.space", "NONE"): {
        "ids": frozenset({
            "key.jump",
            "key.aether.gravitite_jump_ability.desc",
            "pneumaticcraft.boots.jet_boots",
            "key.hexerei.broomUp",
            "key.create_sa.flying",
        }),
        "reason": "Vanilla Jump augmented by mutually exclusive flight/mount-ascend controls (Gravitite set, Pneumatic Jet Boots, Create SA Jetpack, Hexerei Broom).",
    },
    ("key.keyboard.f12", "NONE"): {
        "ids": frozenset({
            "railways.keyinfo.bogey_menu",
            "railways.keyinfo.cycle_menu",
        }),
        "reason": "Mutually exclusive Steam 'n' Rails held-item radial menus (Train Track/Bogey vs cyclable blocks); CRKeys reads raw keys so both stay plain on modifier-free F12.",
    },
    ("key.mouse.left", "NONE"): {
        "ids": frozenset({
            "key.attack",
            "key.createbigcannons.fire_controlled_cannon",
            "create_radar.key.binocular.fire",
        }),
        "reason": "Melee attack is suppressed while piloting a controlled cannon or scoping Radar Binoculars; cannon and binoculars cannot be active simultaneously.",
    },
    ("key.mouse.right", "NONE"): {
        "ids": frozenset({
            "key.use",
            "key.neovitae.blood_shield",
        }),
        "reason": "Blood Shield only activates while holding the NeoVitae Orb of Vitae.",
    },
    ("key.mouse.middle", "NONE"): {
        "ids": frozenset({
            "key.pickItem",
            "key.immersiveengineering.railgunZoom",
        }),
        "reason": "IE ItemKeybindConflictContext restricts Railgun Zoom to when holding a scoped Railgun, separate from Pick Block.",
    },
    ("key.keyboard.left.alt", "NONE"): {
        "ids": frozenset({
            "key.irons_spellbooks.spell_bar_modifier",
            "create.keyinfo.alt_modifier",
            "key.l2mods.alt",
            "key.immersive_aircraft.free_look",
            "keyinfo.copycats.fill_copycat",
        }),
        "reason": "Pure modifier / scroll / tooltip / copycat hold keys and vehicle-only holds; none open GUIs or disrupt Alt+key combos.",
    },
    ("key.keyboard.left.shift", "NONE"): {
        "ids": frozenset({
            "key.sneak",
            "key.sprint",
            "create.keyinfo.shift_modifier",
            "key.jade.show_details",
            "key.mekanism.details",
            "key.ae2.mouse_wheel_item_modifier",
            "key.l2mods.shift",
            "key.hexerei.broomDismount",
            "key.aeroworks.joystick.free_camera",
        }),
        "reason": "Passive hold/tooltip modifiers alongside vanilla sneak/sprint, plus context-exclusive dismount/escape/camera holds (Hexerei Broom, Aeroworks Joystick).",
    },
    ("key.keyboard.left.control", "NONE"): {
        "ids": frozenset({
            "key.sneak",
            "key.sprint",
            "create.keyinfo.ctrl_modifier",
            "key.ae2.part_placement_opposite",
            "key.mekanism.key_boost",
            "key.hexerei.broomDown",
        }),
        "reason": "Passive hold/placement/boost modifiers alongside vanilla sneak/sprint, plus Broom descend while riding a Hexerei Broom.",
    },
    ("key.keyboard.up", "NONE"): {
        "ids": frozenset({
            "key.structurize.move_forward",
            "key.shouldersurfing.adjust_camera_in",
            "key.l2mods.up",
            "key.extend",
            "key.create_sa.increase_reach",
        }),
        "reason": "Context-exclusive arrow keys: Structurize build preview, third-person Shoulder Surfing, L2 overlay, Species Springling, Create SA Drone reach.",
    },
    ("key.keyboard.down", "NONE"): {
        "ids": frozenset({
            "key.structurize.move_back",
            "key.shouldersurfing.adjust_camera_out",
            "key.l2mods.down",
            "key.retract",
            "key.create_sa.decrease_reach",
        }),
        "reason": "Context-exclusive arrow keys: Structurize build preview, third-person Shoulder Surfing, L2 overlay, Species Springling, Create SA Drone reach.",
    },
    ("key.keyboard.left", "NONE"): {
        "ids": frozenset({
            "key.structurize.move_left",
            "key.shouldersurfing.adjust_camera_left",
            "key.l2mods.left",
        }),
        "reason": "Context-exclusive arrow keys: Structurize build preview, third-person Shoulder Surfing, L2 overlay.",
    },
    ("key.keyboard.right", "NONE"): {
        "ids": frozenset({
            "key.structurize.move_right",
            "key.shouldersurfing.adjust_camera_right",
            "key.l2mods.right",
        }),
        "reason": "Context-exclusive arrow keys: Structurize build preview, third-person Shoulder Surfing, L2 overlay.",
    },
}

# Master keybind layout — single source of truth.
LAYOUT: list[Bind] = [
    # --- Combat & Dodge ---
    Bind("keybinds.combat_roll.roll", "key.keyboard.r", "NONE", "key.keyboard.r", "NONE",
         "Dodge Roll", "Combat & Weapons", "Combat Roll", "Primary combat dodge on R."),
    Bind("key.simplyswords.mainhand_ability", "key.keyboard.g", "NONE", UNBOUND, "NONE",
         "Mainhand Weapon Ability", "Combat & Weapons", "Simply Swords", "Primary weapon ability on G."),
    Bind("key.simplyswords.offhand_ability", "key.keyboard.g", "ALT", UNBOUND, "NONE",
         "Offhand Weapon Ability", "Combat & Weapons", "Simply Swords", "Secondary weapon ability on Alt+G (combat-safe ALT)."),
    Bind("justzoom.keybinds.keybind.zoom", "key.keyboard.c", "NONE", "key.keyboard.z", "NONE",
         "Zoom (Hold)", "Combat & Weapons", "Just Zoom", "Standard OptiFine/Zoom key on C."),
    Bind("key.deep_aether.slider_eye_ability", "key.keyboard.c", "ALT", "key.keyboard.left.alt", "NONE",
         "Slider Slam (Slider's Eye)", "Combat & Weapons", "Deep Aether", "Moved off Left Alt onto combat-safe Alt+C."),

    # --- Iron's Spellbooks ---
    Bind("key.irons_spellbooks.spellbook_cast", "key.keyboard.v", "NONE", "key.keyboard.v", "NONE",
         "Cast Selected Spell", "Iron's Spellbooks", "Iron's Spellbooks", "Primary spell cast on V."),
    Bind("key.irons_spellbooks.spell_wheel", "key.keyboard.v", "ALT", "key.keyboard.r", "NONE",
         "Spell Wheel (Hold)", "Iron's Spellbooks", "Iron's Spellbooks", "Moved off R (Combat Roll) onto Alt+V."),
    Bind("key.irons_spellbooks.spell_quick_cast_1", "key.keyboard.1", "ALT", UNBOUND, "NONE",
         "Quick Cast Slot 1", "Iron's Spellbooks", "Iron's Spellbooks", "Quick cast 1 on Alt+1."),
    Bind("key.irons_spellbooks.spell_quick_cast_2", "key.keyboard.2", "ALT", UNBOUND, "NONE",
         "Quick Cast Slot 2", "Iron's Spellbooks", "Iron's Spellbooks", "Quick cast 2 on Alt+2."),
    Bind("key.irons_spellbooks.spell_quick_cast_3", "key.keyboard.3", "ALT", UNBOUND, "NONE",
         "Quick Cast Slot 3", "Iron's Spellbooks", "Iron's Spellbooks", "Quick cast 3 on Alt+3."),
    Bind("key.irons_spellbooks.spell_quick_cast_4", "key.keyboard.4", "ALT", UNBOUND, "NONE",
         "Quick Cast Slot 4", "Iron's Spellbooks", "Iron's Spellbooks", "Quick cast 4 on Alt+4."),
    Bind("key.irons_spellbooks.spell_quick_cast_5", "key.keyboard.5", "ALT", UNBOUND, "NONE",
         "Quick Cast Slot 5", "Iron's Spellbooks", "Iron's Spellbooks", "Quick cast 5 on Alt+5."),

    # --- Ars Nouveau (plain keys only: bytecode-verified raw GLFW key checks) ---
    Bind("key.ars_nouveau.next_slot", "key.keyboard.x", "NONE", "key.keyboard.x", "NONE",
         "Next Spell Slot", "Ars Nouveau", "Ars Nouveau", "Plain X (Ars reads raw GLFW keycodes without KeyModifier)."),
    Bind("key.ars_nouveau.previous_slot", "key.keyboard.left.bracket", "NONE", "key.keyboard.z", "NONE",
         "Previous Spell Slot", "Ars Nouveau", "Ars Nouveau", "Plain [ (Ars ignores modifiers; [ is GUI-only in SophisticatedCore)."),
    Bind("key.ars_nouveau.open_book", "key.keyboard.right.bracket", "NONE", "key.keyboard.c", "NONE",
         "Open Spell Book", "Ars Nouveau", "Ars Nouveau", "Plain ] (Ars ignores modifiers; ] is GUI-only in SophisticatedCore)."),
    Bind("key.ars_nouveau.selection_hud", "key.keyboard.semicolon", "NONE", "key.keyboard.v", "NONE",
         "Spell Selection Radial HUD", "Ars Nouveau", "Ars Nouveau", "Plain ; (Ars ignores modifiers; moved off V)."),

    # --- Armor Abilities (Z family; Cataclysm is raw-key so stays plain) ---
    Bind("key.cataclysm.ability", "key.keyboard.z", "NONE", "key.keyboard.v", "NONE",
         "Cataclysm Ability", "Armor Abilities", "L_Ender's Cataclysm", "Plain Z (Cataclysm reads raw keys; moved off V)."),
    Bind("key.cataclysm.helmet_ability", "key.keyboard.z", "NONE", "key.keyboard.c", "NONE",
         "Cataclysm Helmet Ability", "Armor Abilities", "L_Ender's Cataclysm", "Plain Z (mutually exclusive helmet family)."),
    Bind("key.cataclysm.chestplate_ability", "key.keyboard.apostrophe", "NONE", "key.keyboard.y", "NONE",
         "Cataclysm Chestplate Ability", "Armor Abilities", "L_Ender's Cataclysm", "Plain ' (raw-key safe; separate from helmet/boots)."),
    Bind("key.cataclysm.boots_ability", "key.keyboard.comma", "NONE", "key.keyboard.v", "NONE",
         "Cataclysm Boots Ability", "Armor Abilities", "L_Ender's Cataclysm", "Plain , (raw-key safe; separate from helmet/chestplate)."),
    Bind("key.legendary_monsters.helmet_ability", "key.keyboard.z", "NONE", "key.keyboard.c", "NONE",
         "Legendary Monsters Helmet Ability", "Armor Abilities", "Legendary Monsters", "Plain Z (mutually exclusive helmet family)."),
    Bind("key.deep_aether.stratus_dash_ability.desc", "key.keyboard.z", "NONE", "key.keyboard.r", "NONE",
         "Stratus Armor Dash", "Armor Abilities", "Deep Aether", "Plain Z (mutually exclusive full-set ability; moved off R)."),
    Bind("key.deeperdarker.boost", "key.keyboard.z", "NONE", "key.keyboard.b", "NONE",
         "Soul Elytra Boost", "Armor Abilities", "Deeper and Darker", "Plain Z (mutually exclusive chestplate boost; moved off B)."),
    Bind("key.legendary_monsters.mossy_chestplate_ability", "key.keyboard.z", "ALT", "key.keyboard.r", "NONE",
         "Mossy Chestplate Ability", "Armor Abilities", "Legendary Monsters", "Alt+Z (modifier-safe; moved off R)."),
    Bind("key.legendary_monsters.fiery_boots_ability", "key.keyboard.x", "ALT", "key.keyboard.x", "NONE",
         "Fiery Boots Ability", "Armor Abilities", "Legendary Monsters", "Alt+X (modifier-safe; moved off plain X)."),

    # --- Bags & Storage (B family) ---
    Bind("key.sophisticatedbackpacks.open_backpack", "key.keyboard.b", "NONE", "key.keyboard.b", "NONE",
         "Open Backpack", "Bags & Storage", "Sophisticated Backpacks", "Primary backpack key on B."),
    Bind("key.sophisticatedbackpacks.tool_swap", "key.keyboard.b", "SHIFT", UNBOUND, "NONE",
         "Backpack Tool Swap", "Bags & Storage", "Sophisticated Backpacks", "Shift+B in B family."),
    Bind("key.occultism.backpack", "key.keyboard.b", "CONTROL", "key.keyboard.b", "NONE",
         "Open Occultism Satchel", "Bags & Storage", "Occultism", "Ctrl+B in B family."),
    Bind("key.occultism.ender_bag", "key.keyboard.b", "ALT", "key.keyboard.v", "NONE",
         "Open Occultism Ender Satchel", "Bags & Storage", "Occultism", "Alt+B in B family (moved off V)."),

    # --- Accessories & Gear (H family) ---
    Bind("accessories.key.open_accessories_screen", "key.keyboard.h", "NONE", "key.keyboard.h", "NONE",
         "Open Accessories Screen", "Accessories & Gear", "Accessories", "Primary accessories menu on H."),
    Bind("key.hostilenetworks.open_deep_learner", "key.keyboard.h", "SHIFT", "key.keyboard.u", "NONE",
         "Open Deep Learner Curio", "Accessories & Gear", "Hostile Neural Networks", "Shift+H in H family."),
    Bind("key.mekanism.key_hud", "key.keyboard.h", "CONTROL", "key.keyboard.h", "NONE",
         "Toggle Mekanism HUD", "Accessories & Gear", "Mekanism", "Ctrl+H in H family."),
    Bind("key.oracle_index.open", "key.keyboard.h", "ALT", "key.keyboard.h", "NONE",
         "Open Oracle Index", "Accessories & Gear", "Oracle Index", "Alt+H in H family."),

    # --- Quests, Party & Claims (J family) ---
    Bind("key.ftbquests.quests", "key.keyboard.j", "NONE", UNBOUND, "NONE",
         "Open Quest Book", "Quests, Party & Claims", "FTB Quests", "Primary quest book on J."),
    Bind("key.ftbteams.open_gui", "key.keyboard.j", "SHIFT", UNBOUND, "NONE",
         "Open Party / Teams", "Quests, Party & Claims", "FTB Teams", "Shift+J in J family."),
    Bind("key.ftbchunks.claim_manager", "key.keyboard.j", "CONTROL", UNBOUND, "NONE",
         "Open Chunk Claims", "Quests, Party & Claims", "FTB Chunks", "Ctrl+J in J family."),
    Bind("key.ftbquests.cycle_pinned_tracker", "key.keyboard.j", "ALT", UNBOUND, "NONE",
         "Toggle Pinned Quest Tracker", "Quests, Party & Claims", "FTB Quests", "Alt+J in J family."),

    # --- Character & Progression (K family) ---
    Bind("key.puffish_skills.open", "key.keyboard.k", "NONE", "key.keyboard.k", "NONE",
         "Open Skill Tree", "Character & Progression", "Pufferfish's Skills", "Primary skill tree on K."),
    Bind("tombstone.message.knowledge_of_death", "key.keyboard.k", "SHIFT", UNBOUND, "NONE",
         "Knowledge of Death", "Character & Progression", "Corail Tombstone", "Shift+K in K family."),
    Bind("key.apotheosis.toggle_attribute_bonuses", "key.keyboard.k", "CONTROL", "key.keyboard.k", "CONTROL",
         "Toggle Boots Attribute Bonuses", "Character & Progression", "Apotheosis", "Ctrl+K (mod default) in K family."),
    Bind("key.apotheosis.toggle_radial_mining", "key.keyboard.k", "ALT", "key.keyboard.o", "CONTROL",
         "Toggle Radial Mining", "Character & Progression", "Apotheosis", "Alt+K in K family (frees Ctrl+O for Iris Toggle Shaders)."),

    # --- Maps & Waypoints (M & N families) ---
    Bind("gui.xaero_open_map", "key.keyboard.m", "NONE", "key.keyboard.m", "NONE",
         "Open World Map", "Maps & Waypoints", "Xaero's World Map", "Primary world map on M."),
    Bind("gui.xaero_waypoints_key", "key.keyboard.m", "SHIFT", "key.keyboard.u", "NONE",
         "Waypoints List", "Maps & Waypoints", "Xaero's Minimap", "Shift+M in M family."),
    Bind("gui.xaero_minimap_settings", "key.keyboard.m", "CONTROL", "key.keyboard.y", "NONE",
         "Minimap Settings", "Maps & Waypoints", "Xaero's Minimap", "Ctrl+M in M family."),
    Bind("gui.xaero_enlarge_map", "key.keyboard.m", "ALT", "key.keyboard.z", "NONE",
         "Enlarge Minimap", "Maps & Waypoints", "Xaero's Minimap", "Alt+M in M family (moved off Z)."),
    Bind("gui.xaero_new_waypoint", "key.keyboard.n", "NONE", "key.keyboard.b", "NONE",
         "New Waypoint", "Maps & Waypoints", "Xaero's Minimap", "Primary new waypoint on N (moved off B)."),
    Bind("gui.xaero_instant_waypoint", "key.keyboard.n", "SHIFT", "key.keyboard.keypad.add", "NONE",
         "Quick Waypoint", "Maps & Waypoints", "Xaero's Minimap", "Shift+N in N family (moved off Numpad + for 60% keyboards)."),
    Bind("gui.xaero_open_settings", "key.keyboard.n", "CONTROL", "key.keyboard.right.bracket", "NONE",
         "World Map Settings", "Maps & Waypoints", "Xaero's World Map", "Ctrl+N in N family (frees ] for Ars)."),
    Bind("key.occultism.storage_remote", "key.keyboard.n", "ALT", "key.keyboard.n", "NONE",
         "Occultism Storage Accessor", "Maps & Waypoints", "Occultism", "Alt+N (moved off plain N)."),

    # --- Tech & Modes (I & L families + Backslash for raw-key Oritech) ---
    Bind("key.mekanism.mode", "key.keyboard.i", "NONE", "key.keyboard.n", "NONE",
         "Mekanism Item Mode Switch", "Tech & Modes", "Mekanism", "Primary mode switch on I."),
    Bind("key.mekanism.head_mode", "key.keyboard.i", "SHIFT", "key.keyboard.v", "NONE",
         "Mekanism Head Mode", "Tech & Modes", "Mekanism", "Shift+I in I family (moved off V)."),
    Bind("key.mekanism.chest_mode", "key.keyboard.i", "CONTROL", "key.keyboard.g", "NONE",
         "Mekanism Chest Mode", "Tech & Modes", "Mekanism", "Ctrl+I in I family (moved off G)."),
    Bind("key.mekanism.module_tweaker", "key.keyboard.i", "ALT", "key.keyboard.backslash", "NONE",
         "Mekanism Module Tweaker", "Tech & Modes", "Mekanism", "Alt+I in I family (frees \\ for raw-key Oritech)."),
    Bind("key.mekanism.legs_mode", "key.keyboard.l", "SHIFT", "key.keyboard.j", "NONE",
         "Mekanism Legs Mode", "Tech & Modes", "Mekanism", "Shift+L (moved off J)."),
    Bind("key.mekanism.feet_mode", "key.keyboard.l", "CONTROL", "key.keyboard.b", "NONE",
         "Mekanism Feet Mode", "Tech & Modes", "Mekanism", "Ctrl+L (moved off B)."),
    Bind("key.oritech.augment_screen", "key.keyboard.backslash", "NONE", "key.keyboard.g", "NONE",
         "Oritech Implant Controls (Hold)", "Tech & Modes", "Oritech", "Plain \\ (Oritech reads raw isKeyDown; moved off G)."),

    # --- AE2 & Shaders (O family) ---
    Bind("key.ae2.wireless_terminal", "key.keyboard.o", "NONE", UNBOUND, "NONE",
         "AE2 Wireless Terminal", "AE2 & Shaders", "Applied Energistics 2", "Primary wireless terminal on O."),
    Bind("iris.keybind.shaderPackSelection", "key.keyboard.o", "SHIFT", "key.keyboard.o", "NONE",
         "Shaderpack Selection", "AE2 & Shaders", "Iris", "Shift+O in O family."),
    Bind("iris.keybind.toggleShaders", "key.keyboard.o", "CONTROL", "key.keyboard.keypad.subtract", "NONE",
         "Toggle Shaders", "AE2 & Shaders", "Iris", "Ctrl+O in O family (moved off Numpad - for 60% keyboards)."),
    Bind("iris.keybind.reload", "key.keyboard.o", "ALT", "key.keyboard.r", "NONE",
         "Reload Shaders", "AE2 & Shaders", "Iris", "Alt+O in O family (moved off R)."),

    # --- Relics & Artifacts (U & P families) ---
    Bind("key.relics.active_abilities_list", "key.keyboard.u", "NONE", "key.keyboard.left.alt", "NONE",
         "Relics Active Abilities Menu", "Relics & Artifacts", "Relics", "Moved off Left Alt onto U."),
    Bind("artifacts.key.night_vision_goggles.toggle", "key.keyboard.u", "SHIFT", UNBOUND, "NONE",
         "Toggle Night Vision Goggles", "Relics & Artifacts", "Artifacts", "Shift+U in U family."),
    Bind("artifacts.key.universal_attractor.toggle", "key.keyboard.u", "CONTROL", UNBOUND, "NONE",
         "Toggle Universal Attractor", "Relics & Artifacts", "Artifacts", "Ctrl+U in U family."),
    Bind("artifacts.key.scarf_of_invisibility.toggle", "key.keyboard.u", "ALT", UNBOUND, "NONE",
         "Toggle Scarf of Invisibility", "Relics & Artifacts", "Artifacts", "Alt+U in U family."),
    Bind("artifacts.key.charm_of_shrinking.toggle", "key.keyboard.p", "SHIFT", UNBOUND, "NONE",
         "Toggle Charm of Shrinking", "Relics & Artifacts", "Artifacts", "Shift+P out-of-combat toggle."),
    Bind("artifacts.key.charm_of_sinking.toggle", "key.keyboard.p", "CONTROL", UNBOUND, "NONE",
         "Toggle Charm of Sinking", "Relics & Artifacts", "Artifacts", "Ctrl+P out-of-combat toggle."),
    Bind("artifacts.key.helium_flamingo.activate", "key.keyboard.p", "ALT", UNBOUND, "NONE",
         "Activate Helium Flamingo", "Relics & Artifacts", "Artifacts", "Alt+P out-of-combat toggle."),

    # --- Draconic Evolution (Y family) ---
    Bind("key.draconicevolution.tool_config", "key.keyboard.y", "NONE", "key.keyboard.c", "NONE",
         "Draconic Tool Config", "Draconic Evolution", "Draconic Evolution", "Primary Draconic config on Y (moved off C)."),
    Bind("key.draconicevolution.toggle_flight", "key.keyboard.y", "SHIFT", UNBOUND, "NONE",
         "Draconic Toggle Flight", "Draconic Evolution", "Draconic Evolution", "Shift+Y in Y family."),
    Bind("key.draconicevolution.toggle_magnet", "key.keyboard.y", "CONTROL", UNBOUND, "NONE",
         "Draconic Toggle Magnet", "Draconic Evolution", "Draconic Evolution", "Ctrl+Y in Y family."),
    Bind("key.draconicevolution.tool_modules", "key.keyboard.y", "ALT", "key.keyboard.c", "SHIFT",
         "Draconic Tool Modules", "Draconic Evolution", "Draconic Evolution", "Alt+Y in Y family (moved off Shift+C)."),

    # --- Create & Camera (moved off Left Alt) ---
    Bind("create.keyinfo.toolbelt", "key.keyboard.t", "ALT", "key.keyboard.left.alt", "NONE",
         "Create Toolbox Radial", "Create & Camera", "Create", "Moved off Left Alt onto Alt+T."),
    Bind("create.keyinfo.toolmenu", "key.keyboard.t", "SHIFT", "key.keyboard.left.alt", "NONE",
         "Create Schematic Overlay", "Create & Camera", "Create", "Moved off Left Alt onto Shift+T (Apotheosis link_item_to_chat is GUI-only)."),
    Bind("key.shouldersurfing.free_look", "key.keyboard.f", "ALT", "key.keyboard.left.alt", "NONE",
         "Shoulder Surfing Free Look", "Create & Camera", "Shoulder Surfing", "Moved off Left Alt onto combat-safe Alt+F."),
    Bind("key.shouldersurfing.swap_shoulder", "key.keyboard.l", "ALT", "key.keyboard.u", "NONE",
         "Swap Shoulder Camera", "Create & Camera", "Shoulder Surfing", "Moved off U (Relics) onto Alt+L."),

    # --- Intentionally Unbound (Duplicates / Rare / Clutter) ---
    Bind("key.block_factorys_bosses.dodge_roll", UNBOUND, "NONE", "key.keyboard.z", "NONE",
         "Bosses' Rise Dodge Roll", "Unbound (Rare / Duplicate)", "Bosses' Rise", "Duplicates Combat Roll on R."),
    Bind("key.ftbchunks.map", UNBOUND, "NONE", "key.keyboard.m", "NONE",
         "FTB Chunks Fullscreen Map", "Unbound (Rare / Duplicate)", "FTB Chunks", "Replaced by Xaero's World Map on M (claims on Ctrl+J)."),
    Bind("key.aether.open_accessories.desc", UNBOUND, "NONE", "key.keyboard.i", "NONE",
         "Aether Accessories Screen", "Unbound (Rare / Duplicate)", "The Aether", "Replaced by unified Accessories screen on H."),
    Bind("key.dungeonconfig.open", UNBOUND, "NONE", "key.keyboard.k", "NONE",
         "Dungeon Config Menu", "Unbound (Rare / Duplicate)", "Dungeon Config", "Admin/config screen; conflicted with Skill Tree on K."),
    Bind("justzoom.keybinds.keybind.open_options", UNBOUND, "NONE", "key.keyboard.b", "NONE",
         "Just Zoom Options", "Unbound (Rare / Duplicate)", "Just Zoom", "Rare config menu; conflicted with Backpack on B."),
    Bind("key.fieldguide.open", UNBOUND, "NONE", "key.keyboard.b", "NONE",
         "Open Field Guide", "Unbound (Rare / Duplicate)", "Field Guide", "Rare guide screen; conflicted with Backpack on B."),
    Bind("key.evilcraft.fart", UNBOUND, "NONE", "key.keyboard.p", "NONE",
         "EvilCraft Toggle Farting", "Unbound (Rare / Duplicate)", "EvilCraft", "Novelty toggle; conflicted with Social Interactions on P."),
    Bind("key.evilcraft.exaltedCrafting", UNBOUND, "NONE", "key.keyboard.c", "NONE",
         "EvilCraft Exalted Crafter", "Unbound (Rare / Duplicate)", "EvilCraft", "Rare; conflicted with Zoom on C."),
    Bind("key.aether.invisibility_toggle.desc", UNBOUND, "NONE", "key.keyboard.v", "NONE",
         "Aether Invisibility Cloak Toggle", "Unbound (Rare / Duplicate)", "The Aether", "Rare; conflicted with Iron's Cast on V."),
    Bind("key.deep_aether.toggle_skyjade_transparency", UNBOUND, "NONE", "key.keyboard.v", "NONE",
         "Toggle Skyjade Transparency", "Unbound (Rare / Duplicate)", "Deep Aether", "Cosmetic; conflicted with Iron's Cast on V."),
    Bind("key.deeperdarker.transmit", UNBOUND, "NONE", "key.keyboard.v", "NONE",
         "Use Sculk Transmitter", "Unbound (Rare / Duplicate)", "Deeper and Darker", "Rare; conflicted with Iron's Cast on V."),
    Bind("key.twilightforest.swap_hotbar", UNBOUND, "NONE", "key.keyboard.v", "NONE",
         "Twilight Forest Swap Hotbar", "Unbound (Rare / Duplicate)", "Twilight Forest", "Rare; conflicted with Iron's Cast on V."),
    Bind("key.twilightforest.zoom", UNBOUND, "NONE", "key.keyboard.z", "NONE",
         "Twilight Forest Goggles Zoom", "Unbound (Rare / Duplicate)", "Twilight Forest", "Replaced by Just Zoom on C."),
    Bind("key.twilightforest.item_display_map_cycle", UNBOUND, "NONE", "key.keyboard.c", "NONE",
         "Cycle Item Display Maps", "Unbound (Rare / Duplicate)", "Twilight Forest", "Rare; conflicted with Zoom on C."),
    Bind("key.stellaris.jetsuit_mode", UNBOUND, "NONE", "key.keyboard.v", "NONE",
         "Stellaris Jet Suit Mode", "Unbound (Rare / Duplicate)", "Stellaris", "Rare late-game; conflicted with Iron's Cast on V."),
    Bind("key.stellaris.freeze_planet_menu", UNBOUND, "NONE", "key.keyboard.x", "NONE",
         "Stellaris Freeze Planet Menu", "Unbound (Rare / Duplicate)", "Stellaris", "Rare; conflicted with Ars Next Slot on X."),
    Bind("key.stellaris.tablet_info", UNBOUND, "NONE", "key.keyboard.n", "NONE",
         "Stellaris Tablet Info", "Unbound (Rare / Duplicate)", "Stellaris", "Rare; conflicted with New Waypoint on N."),
    Bind("key.ars_nouveau.head_curio_hotkey", UNBOUND, "NONE", "key.keyboard.g", "NONE",
         "Ars Head Curio Menu", "Unbound (Rare / Duplicate)", "Ars Nouveau", "Rare; conflicted with Simply Swords on G."),
    Bind("key.species.disguise_action", UNBOUND, "NONE", "key.keyboard.g", "NONE",
         "Species Disguise Action", "Unbound (Rare / Duplicate)", "Species", "Rare; conflicted with Simply Swords on G."),
    Bind("key.thaumaturge.thaumonomicon", UNBOUND, "NONE", "key.keyboard.n", "NONE",
         "Open Thaumonomicon", "Unbound (Rare / Duplicate)", "Thaumaturge", "Rare; conflicted with New Waypoint on N."),
    Bind("key.thaumaturge.change_focus", UNBOUND, "NONE", "key.keyboard.f", "NONE",
         "Change Wand Focus", "Unbound (Rare / Duplicate)", "Thaumaturge", "Conflicted with vanilla Swap Offhand on F."),
    Bind("key.thaumaturge.toggle_hover", UNBOUND, "NONE", "key.keyboard.h", "NONE",
         "Activate Hover Harness", "Unbound (Rare / Duplicate)", "Thaumaturge", "Rare; conflicted with Accessories on H."),
    Bind("key.thaumaturge.misc_toggle", UNBOUND, "NONE", "key.keyboard.g", "NONE",
         "Misc Wand Toggle", "Unbound (Rare / Duplicate)", "Thaumaturge", "Rare; conflicted with Simply Swords on G."),
    Bind("key.neovitae.edit_hud", UNBOUND, "NONE", "key.keyboard.h", "NONE",
         "NeoVitae Edit HUD", "Unbound (Rare / Duplicate)", "NeoVitae", "One-time HUD setup; conflicted with Accessories on H."),
    Bind("key.neovitae.lex_mode", UNBOUND, "NONE", "key.keyboard.period", "NONE",
         "Lex Vitae Cycle Mode", "Unbound (Rare / Duplicate)", "NeoVitae", "Rare; unbound to keep punctuation clean."),
    Bind("treechop.key.open_settings_overlay", UNBOUND, "NONE", "key.keyboard.n", "NONE",
         "TreeChop Settings Overlay", "Unbound (Rare / Duplicate)", "HT's TreeChop", "Rare config overlay; conflicted with New Waypoint on N."),
    Bind("key.simplytooltips.capture_gif", UNBOUND, "NONE", "key.keyboard.h", "NONE",
         "Capture Tooltip GIF", "Unbound (Rare / Duplicate)", "Simply Tooltips", "Rare; fired a chat message every time Accessories (H) was opened."),
    Bind("key.spartan_weaponry_unofficial.access_quiver", UNBOUND, "NONE", "key.keyboard.i", "NONE",
         "Access Quiver", "Unbound (Rare / Duplicate)", "Spartan Weaponry", "Rare; conflicted with Mekanism Mode on I."),
    Bind("key.sophisticatedbackpacks.inventory_interaction", UNBOUND, "NONE", "key.keyboard.c", "NONE",
         "Backpack Block Interaction", "Unbound (Rare / Duplicate)", "Sophisticated Backpacks", "Rare; conflicted with Zoom on C."),
    Bind("key.sophisticatedbackpacks.toggle_upgrade_1", UNBOUND, "NONE", "key.keyboard.z", "ALT",
         "Toggle Backpack Upgrade 1", "Unbound (Rare / Duplicate)", "Sophisticated Backpacks", "Frees Alt+Z for Mossy Chestplate."),
    Bind("key.sophisticatedbackpacks.toggle_upgrade_2", UNBOUND, "NONE", "key.keyboard.x", "ALT",
         "Toggle Backpack Upgrade 2", "Unbound (Rare / Duplicate)", "Sophisticated Backpacks", "Frees Alt+X for Fiery Boots."),
    Bind("key.legendary_monsters.roar_ability", UNBOUND, "NONE", "key.keyboard.r", "NONE",
         "Skeloraptor Roar Ability", "Unbound (Rare / Duplicate)", "Legendary Monsters", "Rare; conflicted with Combat Roll on R."),
    Bind("key.l2mods.swap", UNBOUND, "NONE", "key.keyboard.r", "NONE",
         "L2 Swap", "Unbound (Rare / Duplicate)", "L2Library", "Conflicted with Combat Roll on R."),
    Bind("key.l2mods.wheel", UNBOUND, "NONE", "key.keyboard.x", "NONE",
         "L2 Wheel", "Unbound (Rare / Duplicate)", "L2Library", "Conflicted with Ars Next Slot on X."),
    Bind("key.draconicevolution.place_item", UNBOUND, "NONE", "key.keyboard.p", "NONE",
         "Draconic Place Item", "Unbound (Rare / Duplicate)", "Draconic Evolution", "Rare; conflicted with Social Interactions on P."),
    Bind("key.kubejs.kubedex", UNBOUND, "NONE", "key.keyboard.keypad.subtract", "NONE",
         "KubeJS KubeDex", "Unbound (Rare / Duplicate)", "KubeJS", "Dev tool; removes Numpad - clutter."),
    Bind("placebo.toggleWings", UNBOUND, "NONE", "key.keyboard.keypad.8", "NONE",
         "Placebo Supporter Wings", "Unbound (Rare / Duplicate)", "Placebo", "Cosmetic; removes Numpad clutter."),
    Bind("placebo.toggleTrails", UNBOUND, "NONE", "key.keyboard.keypad.9", "NONE",
         "Placebo Supporter Trails", "Unbound (Rare / Duplicate)", "Placebo", "Cosmetic; removes Numpad clutter."),

    # --- Vampirism & Werewolves (Alt+Q/E/R combat + Alt+6..0 / Shift+0 / Ctrl+0) ---
    Bind("keys.vampirism.suck", "key.keyboard.q", "ALT", "key.keyboard.v", "NONE",
         "Vampire Feed (Suck Blood)", "Vampirism & Werewolves", "Vampirism", "Combat-safe Alt+Q; shares with Werewolf Bite (mutually exclusive factions)."),
    Bind("keys.werewolves.bite", "key.keyboard.q", "ALT", "key.keyboard.v", "NONE",
         "Werewolf Bite", "Vampirism & Werewolves", "Werewolves", "Combat-safe Alt+Q; shares with Vampire Feed (mutually exclusive factions)."),
    Bind("keys.werewolves.leap", "key.keyboard.e", "ALT", "key.keyboard.left.control", "NONE",
         "Werewolf Leap", "Vampirism & Werewolves", "Werewolves", "Combat-safe Alt+E (moved off Left Ctrl); shares with Vampire Vision (mutually exclusive factions)."),
    Bind("keys.vampirism.vision", "key.keyboard.e", "ALT", "key.keyboard.n", "NONE",
         "Vampire Switch Vision", "Vampirism & Werewolves", "Vampirism", "Combat-safe Alt+E (moved off N); shares with Werewolf Leap (mutually exclusive factions)."),
    Bind("keys.vampirism.action", "key.keyboard.r", "ALT", "key.keyboard.r", "NONE",
         "Faction Action Wheel", "Vampirism & Werewolves", "Vampirism", "Combat-safe Alt+R (moved off plain R Combat Roll); opens Vampire/Werewolf/Hunter action wheel."),
    Bind("keys.vampirism.action1", "key.keyboard.6", "ALT", "key.keyboard.1", "ALT",
         "Faction Quick Action 1", "Vampirism & Werewolves", "Vampirism", "Moved off Alt+1 (Iron's Spellbooks Quick Cast 1) onto combat-safe Alt+6."),
    Bind("keys.vampirism.action2", "key.keyboard.7", "ALT", "key.keyboard.2", "ALT",
         "Faction Quick Action 2", "Vampirism & Werewolves", "Vampirism", "Moved off Alt+2 (Iron's Spellbooks Quick Cast 2) onto combat-safe Alt+7."),
    Bind("keys.vampirism.action3", "key.keyboard.8", "ALT", "key.keyboard.3", "ALT",
         "Faction Quick Action 3", "Vampirism & Werewolves", "Vampirism", "Moved off Alt+3 (Iron's Spellbooks Quick Cast 3) onto combat-safe Alt+8."),
    Bind("keys.vampirism.minion_task", "key.keyboard.9", "ALT", UNBOUND, "NONE",
         "Minion Task Wheel", "Vampirism & Werewolves", "Vampirism", "Combat-safe Alt+9 right after Faction Quick Actions 1-3."),
    Bind("keys.vampirism.select_ammo", "key.keyboard.0", "ALT", "key.keyboard.c", "NONE",
         "Hunter Select Arrow Type", "Vampirism & Werewolves", "Vampirism", "Combat-safe Alt+0 (moved off C Zoom)."),
    Bind("keys.vampirism.select_skills", "key.keyboard.0", "SHIFT", "key.keyboard.p", "NONE",
         "Vampirism Menu", "Vampirism & Werewolves", "Vampirism", "Shift+0 in 0 family (moved off P Social Interactions)."),
    Bind("keys.vampirism.skill_screen", "key.keyboard.0", "CONTROL", UNBOUND, "NONE",
         "Vampirism Skill Screen", "Vampirism & Werewolves", "Vampirism", "Ctrl+0 paired with Vampirism Menu on Shift+0."),

    # --- Goety (. Wand/Focus family, / Servants & Brew family, - Lich family, R Ravager Mount) ---
    Bind("key.goety.focusCircle", "key.keyboard.period", "NONE", "key.keyboard.x", "NONE",
         "Open Focus Wheel", "Goety", "Goety", "Plain . (single-press combat-safe radial; moved off X Ars Next Slot)."),
    Bind("key.goety.activate_curio", "key.keyboard.period", "ALT", "key.keyboard.g", "NONE",
         "Activate Goety Curio", "Goety", "Goety", "Combat-safe Alt+. in Goety . family (moved off G)."),
    Bind("key.goety.wand", "key.keyboard.period", "SHIFT", "key.keyboard.z", "NONE",
         "Open Wand Focus Slot", "Goety", "Goety", "Shift+. in Goety . family (moved off Z Armor Abilities)."),
    Bind("key.goety.bag", "key.keyboard.period", "CONTROL", "key.keyboard.c", "NONE",
         "Open Focus Bag", "Goety", "Goety", "Ctrl+. in Goety . family (moved off C Zoom)."),
    Bind("key.goety.ceaseFire", "key.keyboard.slash", "ALT", "key.keyboard.b", "NONE",
         "Servants Ceasefire / Attack", "Goety", "Goety", "Combat-safe Alt+/ right beside Goety . family (moved off B Backpack)."),
    Bind("key.goety.dismiss", "key.keyboard.slash", "SHIFT", "key.keyboard.keypad.decimal", "NONE",
         "Dismiss Temporary Servants", "Goety", "Goety", "Shift+/ paired with Ceasefire (moved off Numpad . for 60% keyboards)."),
    Bind("key.goety.witch.brewCircle", "key.keyboard.slash", "CONTROL", "key.keyboard.j", "NONE",
         "Open Brew Wheel", "Goety", "Goety", "Ctrl+/ in Goety / family (moved off J Quests)."),
    Bind("key.goety.lich.lichForm", "key.keyboard.minus", "ALT", "key.keyboard.n", "NONE",
         "Toggle Lich Form", "Goety", "Goety", "Alt+- in Goety Lich - family (moved off N Waypoint)."),
    Bind("key.goety.lich.nightVision", "key.keyboard.minus", "SHIFT", "key.keyboard.m", "NONE",
         "Lich Night Vision", "Goety", "Goety", "Shift+- in Goety Lich - family (moved off M Map)."),
    Bind("key.goety.lich.magnet", "key.keyboard.minus", "CONTROL", "key.keyboard.r", "NONE",
         "Lich Magnet", "Goety", "Goety", "Ctrl+- in Goety Lich - family (moved off R Roll)."),
    Bind("key.goety.mount.roar", "key.keyboard.r", "NONE", "key.keyboard.r", "NONE",
         "Ravager Mount Roar", "Goety", "Goety", "Plain R (mod default; only fires while riding a Goety Ravager)."),

    # --- PneumaticCraft Armor (0 Kick + F6 family + Space Jet Boots) ---
    Bind("pneumaticcraft.boots.jet_boots", "key.keyboard.space", "NONE", "key.keyboard.space", "NONE",
         "Pneumatic Jet Boots Thrust", "Armor & Flight", "PneumaticCraft", "Space (mod default; augments Jump only while wearing Pneumatic Jet Boots)."),
    Bind("pneumaticcraft.boots.kick", "key.keyboard.0", "NONE", "key.keyboard.x", "CONTROL",
         "Pneumatic Boots Kick", "Armor & Flight", "PneumaticCraft", "Plain 0 (direct 60% combat-safe key; moved off illegal Ctrl+X)."),
    Bind("pneumaticcraft.armor.options", "key.keyboard.f6", "NONE", "key.keyboard.u", "NONE",
         "Pneumatic Armor Options", "Armor & Flight", "PneumaticCraft", "Primary Pneumatic Armor menu on F6 (moved off U Relics)."),
    Bind("pneumaticcraft.chestplate.launcher", "key.keyboard.f6", "ALT", "key.keyboard.c", "CONTROL",
         "Pneumatic Chestplate Launcher", "Armor & Flight", "PneumaticCraft", "Combat-safe Alt+F6 in F6 family (moved off illegal Ctrl+C)."),
    Bind("pneumaticcraft.helmet.hack", "key.keyboard.f6", "SHIFT", "key.keyboard.h", "NONE",
         "Pneumatic Helmet Hacking", "Armor & Flight", "PneumaticCraft", "Shift+F6 in F6 family (moved off H Accessories)."),
    Bind("pneumaticcraft.helmet.debugging.drone", "key.keyboard.f6", "CONTROL", "key.keyboard.y", "NONE",
         "Pneumatic Drone Debugging", "Armor & Flight", "PneumaticCraft", "Ctrl+F6 in F6 family (moved off Y Draconic)."),

    # --- Ad Astra & Jetpacks (Ctrl+` + F10 family + Space/Arrows) ---
    Bind("key.ad_astra.toggle_suit_flight", "key.keyboard.grave.accent", "CONTROL", "key.keyboard.v", "NONE",
         "Toggle Space Suit Flight", "Armor & Flight", "Ad Astra", "Ctrl+` direct 60% flight toggle (moved off V Iron's Cast)."),
    Bind("key.create_sa.flying", "key.keyboard.space", "NONE", "key.keyboard.space", "NONE",
         "Create SA Jetpack Thrust", "Armor & Flight", "Create Stuff 'N Additions", "Space (mod default; only fires while wearing a Create SA Jetpack)."),

    # --- Ender IO, Immersive Engineering & Mekanism Add-ons (` family, = family, IE item-exclusive) ---
    Bind("key.enderio.travel_staff", "key.keyboard.grave.accent", "ALT", "key.keyboard.g", "NONE",
         "Staff of Travelling Blink", "Ender IO, IE & Mekanism Add-ons", "Ender IO", "Combat-safe left-hand Alt+` (moved off G Simply Swords)."),
    Bind("key.enderio.toggle_magnet", "key.keyboard.grave.accent", "SHIFT", "key.keyboard.m", "NONE",
         "Toggle Electromagnet", "Ender IO, IE & Mekanism Add-ons", "Ender IO", "Shift+` paired with Staff of Travelling (moved off M Map)."),
    Bind("key.immersiveengineering.magnetEquip", "key.keyboard.s", "NONE", "key.keyboard.s", "NONE",
         "Magnetic Shield Glove (Double-Tap)", "Ender IO, IE & Mekanism Add-ons", "Immersive Engineering", "Double-tap S (mod default; custom IE conflict context safely shares S with Walk Back)."),
    Bind("key.immersiveengineering.railgunZoom", "key.mouse.middle", "NONE", "key.mouse.middle", "NONE",
         "Railgun Scope Zoom", "Ender IO, IE & Mekanism Add-ons", "Immersive Engineering", "Mouse Middle (mod default; ItemKeybindConflictContext only activates while holding scoped Railgun)."),
    Bind("key.immersiveengineering.chemthrowerSwitch", "key.keyboard.f10", "CONTROL", UNBOUND, "NONE",
         "Switch Chemthrower Tanks", "Ender IO, IE & Mekanism Add-ons", "Immersive Engineering", "Ctrl+F10 engineering tool toggle."),
    Bind("key.mekanismcurios.quickteleport", "key.keyboard.equal", "ALT", "key.keyboard.i", "NONE",
         "Mekanism Quick-Teleport", "Ender IO, IE & Mekanism Add-ons", "Mekanism Curios", "Alt+= in = family (moved off I Mekanism Mode)."),
    Bind("key.mekanismcurios.portableteleporter", "key.keyboard.equal", "SHIFT", "key.keyboard.u", "NONE",
         "Open Portable Teleporter", "Ender IO, IE & Mekanism Add-ons", "Mekanism Curios", "Shift+= in = family (moved off U Relics)."),
    Bind("key.mekanismcurios.protableqio", "key.keyboard.equal", "CONTROL", "key.keyboard.y", "NONE",
         "Open Portable QIO", "Ender IO, IE & Mekanism Add-ons", "Mekanism Curios", "Ctrl+= in = family (moved off Y Draconic; note upstream typo 'protableqio')."),

    # --- Vehicles, Brooms, Cannons & Create Add-ons (F8/F9/F12 + context-exclusive) ---
    Bind("create_mobile_packages.keyinfo.open_portable_stock_ticker", "key.keyboard.f8", "NONE", "key.keyboard.g", "NONE",
         "Open Portable Stock Ticker", "Vehicles, Brooms & Create Add-ons", "Create Mobile Packages", "Plain F8 in Create F8 family (moved off G Simply Swords)."),
    Bind("create_mobile_packages.keyinfo.open_player_networks_screen", "key.keyboard.f8", "SHIFT", "key.keyboard.h", "NONE",
         "Mobile Packages Networks", "Vehicles, Brooms & Create Add-ons", "Create Mobile Packages", "Shift+F8 paired with Stock Ticker (moved off H Accessories)."),
    Bind("simulated.keyinfo.rotate_mode", "key.keyboard.f9", "NONE", "key.keyboard.tab", "NONE",
         "Physics Staff Rotate Mode", "Vehicles, Brooms & Create Add-ons", "Create Aeronautics / Simulated", "Plain F9 in Vehicles F9 family (moved off Tab Player List)."),
    Bind("create_radar.key.binocular.use", "key.keyboard.f9", "ALT", "key.keyboard.v", "NONE",
         "Radar Binocular Designate", "Vehicles, Brooms & Create Add-ons", "Create Radar", "Alt+F9 in Vehicles F9 family (moved off V Iron's Cast)."),
    Bind("key.tracks.open_tuning", "key.keyboard.f9", "SHIFT", "key.keyboard.j", "NONE",
         "Open Tracks Tuning", "Vehicles, Brooms & Create Add-ons", "Tracks", "Shift+F9 in Vehicles F9 family (moved off J Quests)."),
    Bind("key.aero_cam_sync.toggle", "key.keyboard.f9", "CONTROL", "key.keyboard.i", "NONE",
         "Toggle Vehicle Camera Tilt", "Vehicles, Brooms & Create Add-ons", "Aero Cam Sync", "Ctrl+F9 in Vehicles F9 family (moved off I Mekanism Mode)."),
    Bind("railways.keyinfo.bogey_menu", "key.keyboard.f12", "NONE", "key.keyboard.left.alt", "NONE",
         "Open Bogey Menu", "Vehicles, Brooms & Create Add-ons", "Steam 'n' Rails", "Plain F12 (raw-key safe via CRKeys; moved off Left Alt; shares F12 with Cycle Menu)."),
    Bind("railways.keyinfo.cycle_menu", "key.keyboard.f12", "NONE", "key.keyboard.left.alt", "NONE",
         "Open Block Cycle Menu", "Vehicles, Brooms & Create Add-ons", "Steam 'n' Rails", "Plain F12 (raw-key safe via CRKeys; moved off Left Alt; mutually exclusive item with Bogey Menu)."),
    Bind("key.createbigcannons.fire_controlled_cannon", "key.mouse.left", "NONE", "key.mouse.left", "NONE",
         "Fire Controlled Cannon", "Vehicles, Brooms & Create Add-ons", "Create Big Cannons", "Mouse Left (mod default; only fires while controlling a cannon)."),
    Bind("key.createbigcannons.pitch_mode", "key.keyboard.r", "NONE", "key.keyboard.c", "NONE",
         "Cannon Carriage Pitch Mode", "Vehicles, Brooms & Create Add-ons", "Create Big Cannons", "Plain R mount/vehicle family (moved off C Zoom; only fires on a cannon carriage)."),
    Bind("create_radar.key.binocular.fire", "key.mouse.left", "NONE", "key.mouse.left", "NONE",
         "Radar Binocular Fire", "Vehicles, Brooms & Create Add-ons", "Create Radar", "Mouse Left (mod default; only fires while scoping Radar Binoculars)."),
    Bind("key.hexerei.broomUp", "key.keyboard.space", "NONE", "key.keyboard.space", "NONE",
         "Broom Ascend", "Vehicles, Brooms & Create Add-ons", "Hexerei", "Space (mod default; only fires while riding a Hexerei Broom)."),
    Bind("key.hexerei.broomDown", "key.keyboard.left.control", "NONE", "key.keyboard.left.control", "NONE",
         "Broom Descend", "Vehicles, Brooms & Create Add-ons", "Hexerei", "Left Ctrl (mod default; only fires while riding a Hexerei Broom)."),
    Bind("key.hexerei.broomDismount", "key.keyboard.left.shift", "NONE", "key.keyboard.left.shift", "NONE",
         "Broom Dismount", "Vehicles, Brooms & Create Add-ons", "Hexerei", "Left Shift (mod default; matches vanilla dismount while riding a Broom)."),
    Bind("key.hexerei.broomActivate", "key.keyboard.r", "NONE", "key.keyboard.g", "NONE",
         "Broom Activate / Brush", "Vehicles, Brooms & Create Add-ons", "Hexerei", "Plain R mount/vehicle family (moved off G Simply Swords; only fires while riding a Broom)."),
    Bind("key.ad_astra.open_radio", "key.keyboard.r", "NONE", "key.keyboard.r", "NONE",
         "Rover / Vehicle Radio", "Vehicles, Brooms & Create Add-ons", "Ad Astra", "Plain R mount/vehicle family (mod default; only fires while riding an Ad Astra vehicle)."),
    Bind("key.aeroworks.joystick.free_camera", "key.keyboard.left.shift", "NONE", "key.keyboard.left.shift", "NONE",
         "Joystick Free Camera", "Vehicles, Brooms & Create Add-ons", "Aeroworks", "Left Shift (mod default; JOYSTICK_ACTIVE_CONTEXT only fires at an Aeroworks Joystick)."),
    Bind("keyinfo.copycats.fill_copycat", "key.keyboard.left.alt", "NONE", "key.keyboard.left.alt", "NONE",
         "Fill Copycat (Hold + Right-Click)", "Vehicles, Brooms & Create Add-ons", "Copycats+", "Left Alt (mod default; passive hold modifier when right-clicking a multistate copycat)."),
    Bind("key.create_sa.increase_reach", "key.keyboard.up", "NONE", "key.keyboard.up", "NONE",
         "Drone Increase Reach", "Vehicles, Brooms & Create Add-ons", "Create Stuff 'N Additions", "Up Arrow (mod default; context-exclusive drone control)."),
    Bind("key.create_sa.decrease_reach", "key.keyboard.down", "NONE", "key.keyboard.down", "NONE",
         "Drone Decrease Reach", "Vehicles, Brooms & Create Add-ons", "Create Stuff 'N Additions", "Down Arrow (mod default; context-exclusive drone control)."),

    # --- GUI-Only New Mod Defaults (kept unchanged; skipped by IN_GAME conflict checks) ---
    Bind("key.extendedae.viewpattern", "key.keyboard.p", "NONE", "key.keyboard.p", "NONE",
         "View Pattern (GUI)", "GUI-Only Defaults", "ExtendedAE", "GUI-only (KeyConflictContext.GUI); kept at mod default P."),
    Bind("key.extendedae.set_amount", "key.mouse.middle", "NONE", "key.mouse.middle", "NONE",
         "Set Pattern Amount (GUI)", "GUI-Only Defaults", "ExtendedAE", "GUI-only (KeyConflictContext.GUI); kept at mod default Mouse Middle."),
    Bind("deployer.key.value_edit_box", "key.mouse.middle", "NONE", "key.mouse.middle", "NONE",
         "Open Value Edit Box (GUI)", "GUI-Only Defaults", "Deployer", "GUI-only (ValueSettingsScreenMixin); kept at mod default Mouse Middle."),

    # --- Intentionally Unbound (New Mods: Rare / Cosmetic / Duplicate / Settings) ---
    Bind("key.goety.lich.laugh", UNBOUND, "NONE", "key.keyboard.k", "NONE",
         "Goety Lich Laugh", "Unbound (Rare / Duplicate)", "Goety", "Cosmetic emote; conflicted with Skill Tree on K."),
    Bind("key.goety.witch.brewBag", UNBOUND, "NONE", "key.keyboard.h", "NONE",
         "Goety Open Brew Bag", "Unbound (Rare / Duplicate)", "Goety", "Rare witch bag; Brew Wheel is on Ctrl+/, conflicted with Accessories on H."),
    Bind("key.goety.witch.robe", UNBOUND, "NONE", "key.keyboard.v", "NONE",
         "Goety Open Witches Robe", "Unbound (Rare / Duplicate)", "Goety", "Rare robe slot; conflicted with Iron's Cast on V."),
    Bind("key.goety.witch.extractPotions", UNBOUND, "NONE", "key.keyboard.g", "NONE",
         "Goety Extract Potions", "Unbound (Rare / Duplicate)", "Goety", "Rare witch action; conflicted with Simply Swords on G."),
    Bind("key.goety.mount.freeRoam", UNBOUND, "NONE", "key.keyboard.h", "NONE",
         "Goety Mount Autonomous", "Unbound (Rare / Duplicate)", "Goety", "Rare mount toggle; conflicted with Accessories on H."),
    Bind("key.hexerei.glasses_zoom", UNBOUND, "NONE", "key.keyboard.z", "NONE",
         "Hexerei Glasses Zoom", "Unbound (Rare / Duplicate)", "Hexerei", "Duplicate of Just Zoom on C."),
    Bind("key.hexerei.book_hovering_recipe", UNBOUND, "NONE", "key.keyboard.r", "NONE",
         "Hexerei Book Hover Recipe", "Unbound (Rare / Duplicate)", "Hexerei", "Raw-key in-world altar lookup; conflicted with Combat Roll on R (use JEI R)."),
    Bind("key.hexerei.book_hovering_uses", UNBOUND, "NONE", "key.keyboard.u", "NONE",
         "Hexerei Book Hover Uses", "Unbound (Rare / Duplicate)", "Hexerei", "Raw-key in-world altar lookup; conflicted with Relics on U (use JEI U)."),
    Bind("key.createrailwaysnavigator.route_overlay_options", UNBOUND, "NONE", "key.keyboard.r", "NONE",
         "Train Route Overlay Settings", "Unbound (Rare / Duplicate)", "Create Railways Navigator", "Rare HUD overlay settings; conflicted with Combat Roll on R."),
    Bind("key.dragonlib.overlay_interaction_mode", UNBOUND, "NONE", UNBOUND, "NONE",
         "DragonLib Overlay Interaction", "Unbound (Rare / Duplicate)", "DragonLib", "Rare HUD overlay settings toggle; mod default unbound."),
    Bind("key.aero_cam_sync.open_config", UNBOUND, "NONE", UNBOUND, "NONE",
         "Aero Cam Sync Config", "Unbound (Rare / Duplicate)", "Aero Cam Sync", "Mod settings screen; mod default unbound."),
    Bind("key.aero_cam_sync.add_mainhand_item_client", UNBOUND, "NONE", UNBOUND, "NONE",
         "Aero Cam Sync Blacklist Item", "Unbound (Rare / Duplicate)", "Aero Cam Sync", "Rare item blacklist settings key; mod default unbound."),
    Bind("simulated.keyinfo.scroll_up", UNBOUND, "NONE", UNBOUND, "NONE",
         "Physics Staff Scroll Up", "Unbound (Rare / Duplicate)", "Create Aeronautics / Simulated", "Keyboard fallback for mouse wheel; mod default unbound."),
    Bind("simulated.keyinfo.scroll_down", UNBOUND, "NONE", UNBOUND, "NONE",
         "Physics Staff Scroll Down", "Unbound (Rare / Duplicate)", "Create Aeronautics / Simulated", "Keyboard fallback for mouse wheel; mod default unbound."),
    Bind("key.mekanismadditions.voice", UNBOUND, "NONE", "key.keyboard.u", "NONE",
         "Walkie Talkie Voice (Hold)", "Unbound (Rare / Duplicate)", "Mekanism Additions", "Conflicted with Relics abilities on U; niche walkie-talkie push-to-talk, bind manually if you carry one."),

    # --- Optional Extra Slots & Per-Upgrade Toggles (Mod Default Unbound) ---
    *(
        Bind(f"keys.vampirism.action{i}", UNBOUND, "NONE", UNBOUND, "NONE",
             f"Faction Quick Action {i}", "Unbound (Optional Slots)", "Vampirism",
             "Optional extra faction quick slot; Action Wheel is on Alt+R and Quick Actions 1-3 on Alt+6..8.")
        for i in range(4, 10)
    ),
    *(
        Bind(uid, UNBOUND, "NONE", UNBOUND, "NONE",
             ulabel, "Unbound (Optional Slots)", umod,
             "Optional Pneumatic Armor per-upgrade toggle; managed inside Pneumatic Armor Options (F6).")
        for uid, ulabel, umod in (
            ("pneumaticcraft.armor.upgrade.ad_astra_giselle_addon.acid_rain_proof", "Pneumatic Upgrade: Acid Rain Proof", "Ad Astra Giselle Addon"),
            ("pneumaticcraft.armor.upgrade.ad_astra_giselle_addon.gravity_normalizing", "Pneumatic Upgrade: Gravity Normalizing", "Ad Astra Giselle Addon"),
            ("pneumaticcraft.armor.upgrade.ad_astra_giselle_addon.space_breathing", "Pneumatic Upgrade: Space Breathing", "Ad Astra Giselle Addon"),
            ("pneumaticcraft.armor.upgrade.ad_astra_giselle_addon.space_fire_proof", "Pneumatic Upgrade: Space Fire Proof", "Ad Astra Giselle Addon"),
            ("pneumaticcraft.armor.upgrade.air_conditioning", "Pneumatic Upgrade: Air Conditioning", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.block_tracker", "Pneumatic Upgrade: Block Tracker", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.block_tracker.module.end_portal", "Pneumatic Block Tracker: End Portals", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.block_tracker.module.energy", "Pneumatic Block Tracker: Energy", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.block_tracker.module.fluids", "Pneumatic Block Tracker: Fluids", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.block_tracker.module.hackables", "Pneumatic Block Tracker: Hackables", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.block_tracker.module.inventories", "Pneumatic Block Tracker: Inventories", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.block_tracker.module.misc", "Pneumatic Block Tracker: Misc", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.block_tracker.module.spawner", "Pneumatic Block Tracker: Spawners", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.charging", "Pneumatic Upgrade: Auto-Charger", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.coordinate_tracker", "Pneumatic Upgrade: Coordinate Tracker", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.core_components", "Pneumatic Upgrade: Core Components", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.elytra", "Pneumatic Upgrade: Elytra", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.ender_visor", "Pneumatic Upgrade: Ender Visor", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.entity_tracker", "Pneumatic Upgrade: Entity Tracker", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.fall_protection", "Pneumatic Upgrade: Fall Protection", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.jet_boots", "Pneumatic Upgrade: Jet Boots", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.jet_boots.module.builder_mode", "Pneumatic Jet Boots: Builder Mode", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.jet_boots.module.flight_stabilizers", "Pneumatic Jet Boots: Flight Stabilizers", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.jet_boots.module.hover", "Pneumatic Jet Boots: Hover", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.jet_boots.module.smart_hover", "Pneumatic Jet Boots: Smart Hover", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.jump_boost", "Pneumatic Upgrade: Jump Boost", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.magnet", "Pneumatic Upgrade: Magnet", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.night_vision", "Pneumatic Upgrade: Night Vision", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.reach_distance", "Pneumatic Upgrade: Reach Boost", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.run_speed", "Pneumatic Upgrade: Run Speed", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.scuba", "Pneumatic Upgrade: SCUBA", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.search", "Pneumatic Upgrade: Item Search", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.step_assist", "Pneumatic Upgrade: Step Assist", "PneumaticCraft"),
            ("pneumaticcraft.armor.upgrade.stomp", "Pneumatic Upgrade: Stomp", "PneumaticCraft"),
        )
    ),
]


def _human_key(key: str, modifier: str) -> str:
    if key == UNBOUND:
        return "Unbound"
    pretty = key.replace("key.keyboard.", "").replace("key.mouse.", "Mouse ")
    names = {
        "left.bracket": "[", "right.bracket": "]", "backslash": "\\",
        "semicolon": ";", "apostrophe": "'", "comma": ",", "period": ".",
        "slash": "/", "grave.accent": "`", "left.alt": "Left Alt",
        "left.shift": "Left Shift", "left.control": "Left Ctrl",
        "equal": "=", "minus": "-",
    }
    label = names.get(pretty, pretty.upper() if len(pretty) == 1 else pretty.title())
    if modifier == "NONE":
        return label
    mod_name = {"ALT": "Alt", "SHIFT": "Shift", "CONTROL": "Ctrl"}[modifier]
    return f"{mod_name}+{label}"


def _md_code(label: str) -> str:
    if "`" in label:
        return f"`` {label} ``"
    return f"`{label}`"


def write_keybindings_txt() -> None:
    KEYBINDINGS_OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"key_{b.id}:{b.target_value()}" for b in LAYOUT]
    KEYBINDINGS_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def write_migration_json() -> None:
    MIGRATION_OUT.parent.mkdir(parents=True, exist_ok=True)
    table = {
        b.id: {"orig": b.orig_value(), "target": b.target_value()}
        for b in LAYOUT
        if b.orig_value() != b.target_value()
    }
    MIGRATION_OUT.write_text(json.dumps(table, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def _sync_updater_table(path: Path, start_marker: str, end_marker: str, body: str) -> None:
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    if start_marker not in text or end_marker not in text:
        return
    pre, rest = text.split(start_marker, 1)
    _, post = rest.split(end_marker, 1)
    updated = f"{pre}{start_marker}\n{body}\n{end_marker}{post}"
    if updated != text:
        path.write_text(updated, encoding="utf-8", newline="\n")


def sync_updaters() -> None:
    # "v": 2 marks keys added after the first migration, so players who already had that one still get them.
    v1_keys = set(json.loads((Path(__file__).parent / "v1_keys.json").read_text(encoding="utf-8")))
    table = {
        b.id: {"orig": b.orig_value(), "target": b.target_value(), **({} if b.id in v1_keys else {"v": 2})}
        for b in LAYOUT
        if b.orig_value() != b.target_value()
    }
    # Compact JSON for .sh (embedded inside python3 heredoc, 8-space indented)
    sh_json = json.dumps(table, separators=(",", ":"), sort_keys=True)
    _sync_updater_table(
        REPO_ROOT / "vyx-auto-update.sh",
        "# BEGIN VYX-KEYBINDS-V1 TABLE",
        "# END VYX-KEYBINDS-V1 TABLE",
        f"        MIGRATION = json.loads({sh_json!r})",
    )
    # PowerShell single-quoted here-string JSON for .ps1
    ps_json = json.dumps(table, separators=(",", ":"), sort_keys=True)
    _sync_updater_table(
        REPO_ROOT / "vyx-auto-update.ps1",
        "# BEGIN VYX-KEYBINDS-V1 TABLE",
        "# END VYX-KEYBINDS-V1 TABLE",
        f"$keybindMigrationJson = @'\n{ps_json}\n'@",
    )


def write_docs_md() -> None:
    DOCS_OUT.parent.mkdir(parents=True, exist_ok=True)
    # Group player-facing tables by situation so the cheat sheet stays short and scannable.
    situations: list[tuple[str, tuple[str, ...]]] = [
        ("Combat & Weapons", ("Combat & Weapons",)),
        ("Magic: Iron's Spellbooks & Ars Nouveau", ("Iron's Spellbooks", "Ars Nouveau")),
        ("Magic: Goety", ("Goety",)),
        ("Factions: Vampirism & Werewolves", ("Vampirism & Werewolves",)),
        ("Armor & Flight", ("Armor Abilities", "Armor & Flight")),
        ("Bags, Accessories, Quests & Skills", ("Bags & Storage", "Accessories & Gear", "Quests, Party & Claims", "Character & Progression")),
        ("Maps & Waypoints", ("Maps & Waypoints",)),
        ("Tech, Energy & Logistics", ("Tech & Modes", "AE2 & Shaders", "Draconic Evolution", "Ender IO, IE & Mekanism Add-ons")),
        ("Create, Vehicles & Brooms", ("Create & Camera", "Vehicles, Brooms & Create Add-ons")),
        ("Relics & Artifacts", ("Relics & Artifacts",)),
    ]
    by_group: dict[str, list[Bind]] = {}
    for b in LAYOUT:
        by_group.setdefault(b.group, []).append(b)

    out: list[str] = [
        "# Vyx-Craft Keybinds Cheat Sheet",
        "",
        "Clean default layout for 60% and full keyboards. **Left Alt** is a pure modifier; combat keys only use **Alt** (never Shift/Ctrl) so sprinting and sneaking never hijack combat abilities.",
        "",
        "## Keyboard Map (Primary Keys)",
        "",
        "```text",
        "  `   1   2   3   4   5   6   7   8   9   0   -   =",
        " Dig [Alt+1..5: Iron's] [Alt+6..9: Vamp] Kick Lich MekC",
        "",
        "      Q    W    E    R    T    Y    U    I    O    P    [    ]    \\",
        "     Drop  ^   Inv Roll Chat Drac Relc Mode AE2  Soc  Ars- ArsB Orit",
        "    [A:Fd]Move[A:Lp]A:Act     Tool Actv Mek  Term      Prev Book Augm",
        "",
        "      A    S    D    F    G    H    J    K    L    ;    '",
        "     <--  \\/   --> Offh Wepn Accs Qsts Skil Adv  Ars  Cat",
        "          Move     Hand Abil      Book Tree      HUD  Chst",
        "",
        "      Z    X    C    V    B    N    M    ,    .    /",
        "     Armr Ars+ Zoom Cast Bag  New  Map  Cat Goet Cmd",
        "     Abil Next      Iron Back Wpt  Wrld Boot Focs Srvt",
        "",
        "  [F6: Pneumatic Armor]  [F7: Dragon View]  [F8: Create Logistics]  [F9: Vehicles/Aero]",
        "  [Ctrl+F10: IE Chem]     [F12: Steam 'n' Rails]  [Left Alt: Modifier]",
        "```",
        "",
        "- **Shift / Ctrl / Alt families:** `B` Bags, `H` Accessories, `J` Quests/Claims, `K` Skills/Apotheosis, `M` Maps, `N` Waypoints, `I`/`L` Mekanism, `O` AE2/Shaders, `U`/`P` Relics/Artifacts, `Y` Draconic, `` ` `` Ender IO/Ad Astra, `.` / `/` / `-` Goety, `=` Mekanism Curios, `0` Vampirism, `F6` PneumaticCraft, `F8` Create Logistics, `F9` Vehicles/Aero, `Ctrl+F10` IE Chemthrower.",
        "- **GUI-only keys unchanged:** EMI/JEI (`R` Recipe, `U` Uses, `A` Bookmark, `Ctrl+F` Search, `Ctrl+O` Overlay), ExtendedAE (`P` Pattern, `Middle Click` Amount), Deployer (`Middle Click` Value Box), Crafting Tweaks, ClientSort (`Middle Click`), FTB Quests GUI.",
        "- **Raw-key mods:** Ars Nouveau (`X`, `[`, `]`, `;`), Cataclysm (`Z`, `'`, `,`), Oritech (`\\`), and Steam 'n' Rails (`F12`) read raw keys without modifiers, so they stay on plain keys.",
        "",
    ]

    for title, groups in situations:
        items = [b for g in groups for b in by_group.get(g, [])]
        if not items:
            continue
        out.append(f"## {title}")
        out.append("")
        out.append("| Key | Action | Mod |")
        out.append("| --- | --- | --- |")
        for b in items:
            out.append(f"| {_md_code(_human_key(b.key, b.modifier))} | {b.label} | {b.mod} |")
        out.append("")

    out.append("## Allowed Context Overlaps")
    out.append("")
    out.append("These keys intentionally share a bind because they cannot activate in the same situation:")
    out.append("")
    for (k, m), info in OVERLAP_WHITELIST.items():
        out.append(f"- **{_md_code(_human_key(k, m))}**: {info['reason']}")
    out.append("")

    unbound = by_group.get("Unbound (Rare / Duplicate)", [])
    opt_unbound = by_group.get("Unbound (Optional Slots)", [])
    if unbound or opt_unbound:
        out.append("## Unbound by Default (Bind Manually if Needed)")
        out.append("")
        if opt_unbound:
            out.append(
                f"Also left unbound at mod default ({len(opt_unbound)} optional keys): "
                "Vampirism Quick Actions 4–9 (use Action Wheel `Alt+R` or Quick Actions 1–3 `Alt+6..8`) "
                "and PneumaticCraft's 34 individual armor upgrade toggles (toggle inside Pneumatic Armor Options `F6`)."
            )
            out.append("")
        if unbound:
            out.append("| Action | Mod | Reason |")
            out.append("| --- | --- | --- |")
            for b in unbound:
                out.append(f"| {b.label} (`{b.id}`) | {b.mod} | {b.reason} |")
            out.append("")

    DOCS_OUT.write_text("\n".join(out), encoding="utf-8", newline="\n")


def main() -> None:
    write_keybindings_txt()
    write_migration_json()
    write_docs_md()
    sync_updaters()
    changed = sum(1 for b in LAYOUT if b.orig_value() != b.target_value())
    print(f"Wrote {KEYBINDINGS_OUT.relative_to(REPO_ROOT)} ({len(LAYOUT)} entries)")
    print(f"Wrote {MIGRATION_OUT.relative_to(REPO_ROOT)} ({changed} migrated entries)")
    print(f"Wrote {DOCS_OUT.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
