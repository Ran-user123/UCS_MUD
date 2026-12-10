"""
Prototype library

Prototypes are dictionaries that describe how to create individual game
objects from typeclass templates. The spawner (docs: Components/Prototypes.html)
turns them into live objects via the `spawn` command or `evennia.prototypes.spawner.spawn`.

This library gives builders template objects without writing Python:
    spawn sword      -> creates a Sword weapon object
    spawn goblin     -> creates an Orc NPC
    spawn townsquare -> creates a TownSquare room

Prototype keywords (official docs):
- prototype_key, prototype_parent, key, typeclass, location, home,
  destination, permissions, locks, aliases, attrs, tags
"""

# ---------------------------------------------------------------------------
# Weapon prototypes (data-driven weapon instances)
# ---------------------------------------------------------------------------

SWORD = {
    "key": "sword",
    "typeclass": "typeclasses.weapons.Sword",
    "aliases": ["sword"],
    "attrs": [("weapon_name", "Sword"), ("damage_dice", "1d8"), ("weight", 3)],
    "locks": "wield(): everyone",
}

AXE = {
    "key": "axe",
    "typeclass": "typeclasses.weapons.Axe",
    "aliases": ["axe"],
    "attrs": [("weapon_name", "Axe"), ("damage_dice", "1d10"), ("weight", 4)],
    "locks": "wield(): everyone",
}

STAFF = {
    "key": "staff",
    "typeclass": "typeclasses.weapons.Staff",
    "aliases": ["staff"],
    "attrs": [("weapon_name", "Staff"), ("damage_dice", "1d4"), ("weight", 2)],
    "locks": "wield(): charclass(Mage)",
}

DAGGER = {
    "key": "dagger",
    "typeclass": "typeclasses.weapons.Dagger",
    "aliases": ["dagger"],
    "attrs": [("weapon_name", "Dagger"), ("damage_dice", "1d4"), ("weight", 1)],
    "locks": "wield(): everyone",
}

# ---------------------------------------------------------------------------
# NPC prototypes (monsters)
# ---------------------------------------------------------------------------

GOBLIN = {
    "key": "goblin",
    "typeclass": "typeclasses.npcs.NPC",
    "aliases": ["goblin"],
    "attrs": [("npc_name", "Goblin"), ("species", "Orc"), ("level", 1)],
}

ORC_WARRIOR = {
    "prototype_parent": "GOBLIN",
    "key": "orc warrior",
    "typeclass": "typeclasses.npcs.NPC",
    "aliases": ["orc warrior"],
    "attrs": [("npc_name", "Orc Warrior"), ("species", "Orc"), ("level", 3), ("hp", 25)],
}

# ---------------------------------------------------------------------------
# Room prototypes (world locations)
# ---------------------------------------------------------------------------

TOWNSQUARE = {
    "key": "town square",
    "typeclass": "typeclasses.rooms.Room",
    "attrs": [("desc", "The busy town square. Exits: north to the market, east to the tavern.")],
}

TAVERN = {
    "prototype_parent": "TOWNSQUARE",
    "key": "tavern",
    "typeclass": "typeclasses.rooms.Room",
    "attrs": [("desc", "A warm tavern. Exits: west back to the town square.")],
}