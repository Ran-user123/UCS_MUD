# MyGame — A Templated Base Evennia MUD

This repository is a **base version of an Evennia MUD** designed as a *template*:
you extend it to build your own mechanics, characters, classes, species, weapon
types, combat systems, and any other game mechanics you want. Nothing here is
hard-coded into a particular game style — every mechanic lives in a modular
"template" directory that you can copy, edit, or replace.

---

## 1. What is Evennia?

[Evennia](https://www.evennia.com) is an open-source Python-based **MU* creation
system** (MUD / MUSH / MOO-style games). It runs on the Django web framework and
the Twisted networking engine, so your game can speak multiple protocols
(MUSH, Telnet, WebSocket) simultaneously, and it has a built-in website, web admin,
REST API, and web client.

The official documentation (last updated Feb 2026, latest release **6.0.0**) is at:

> https://www.evennia.com/docs/latest/index.html

Key pages this template relies on:

| Topic | Doc page |
|---|---|
| What Evennia is | `Evennia-Introduction.html` |
| Typeclasses (the core data storage system) | `Components/Typeclasses.html` |
| Attributes (persistent data on objects) | `Components/Attributes.html` |
| Locks (access rules / permissions) | `Components/Locks.html` |
| Signals (event hooks for custom mechanics) | `Components/Signals.html` |
| Inputfuncs (command parsing) | `Components/Inputfuncs.html` |
| Prototypes / Spawner (template objects) | `Components/Prototypes.html` |
| Implementing a game rule system | `Howtos/Implementing-a-game-rule-system.html` |
| Turn-based combat tutorial | `Howtos/Turn-based-Combat-System.html` |
| Tutorial: basic MUSH-like game | `Howtos/Tutorial-for-basic-MUSH-like-game.html` |
| Installation | `Setup/Installation.html` |
| Settings | `Setup/Settings.html` |

---

## 2. Project layout (this template)

```
mygame/
├── server/                     # Evennia's own server machinery (don't edit)
├── typeclasses/                # Game-specific typeclasses (templates live here)
│   ├── species.py              # SpeciesMixin + Human/Elf/Dwarf/Orc templates
│   ├── classes.py              # ClassMixin + Warrior/Mage/Thief/Ranger templates
│   ├── weapons.py              # WeaponTemplate + Sword/Axe/Mace/Staff/Bow templates
│   ├── combat.py               # CombatMixin: turn-based combat mechanics + dice roller
│   ├── skills.py               # SkillMixin: learn/use skills + registry
│   ├── npcs.py                 # NPC typeclass, spawner-friendly
│   ├── characters.py           # Character combining all mixins (species/class/combat/skills)
│   ├── objects.py / rooms.py / exits.py / scripts.py / accounts.py / channels.py
├── commands/                   # Game commands
│   ├── combat_commands.py      # attack / flee / stats commands
│   ├── skill_commands.py       # learn / skills commands
│   ├── command.py              # base Command (Evennia pattern)
│   └── default_cmdsets.py      # cmdsets; templated commands added here
├── world/                      # world-level data
│   ├── prototypes_library.py   # Prototype library for spawn/OLC builder
│   ├── prototypes.py           # scaffold prototypes
│   └── help_entries.py         # in-game help entries
├── docs/                       # This README + BUILDING.md
└── README.md                   # Quick start
```

(Commands are under `commands/`, prototypes under `world/` — this matches
Evennia's standard game directory layout.)

### Why "templates" everywhere?

Evennia's core philosophy is **typeclasses**: Python classes that store game data
in the database *without* changing the database schema. You never need a new DB
table to add a new sword or a new species — you just add a new Python class, or
even a new *prototype* (a dictionary describing an object) that the spawner turns
into live game objects. This template shows both approaches:

1. **Typeclass templates** — for mechanics that need code/behavior
   (combat rules, species traits, class abilities).
2. **Prototype templates** — for data-driven instances (individual swords,
   NPCs, rooms) that builders create in-game via `spawn`/`olc`.

---

## 3. Quick start

### Install

```bash
# Python 3.10+ recommended. Inside a virtualenv:
pip install evennia
```

### Create a fresh game (or use this template)

```bash
evennia --init mygame        # scaffolds a standard Evennia project
```

This template already contains the game directory, so:

```bash
cd mygame
evennia                      # start the server
```

### First-time setup

```bash
evennia migrate              # apply database migrations
evennia -s                   # run the server
```

Then in the web admin (http://localhost:4000/admin), create a superuser, and log
in to the game (http://localhost:4001) with your account.

### In-game basics

```
> register myname:myemail@example.com:mypassword
> login myname
> create mycharacter          # creates your first character
> examine / look / etc        # standard Evennia commands work out of the box
```

---

## 4. The core concept: Typeclasses

From the official docs (`Components/Typeclasses.html`):

> "Typeclasses form the core of Evennia's data storage. It allows Evennia to
> represent any number of different game entities as Python classes, without
> having to modify the database schema for every new type."

The inheritance chain in Evennia:

```
                  ┌───────────┐
                  │TypedObject│
                  └─────▲─────┘
   ┌───────────────┬────┴────┬──────────────────┐
┌─┴─────┐   ┌─────┴───┐  ┌───┴─────┐   ┌─────┴───┐
│Account│   │Script   │  │Channel  │   │Object   │
│  DB   │   │  DB     │  │  DB     │   │  DB     │
└──▲────┘   └──▲──────┘  └──▲──────┘   └──▲──────┘
        ...your game classes inherit from these...
```

**Rule of thumb:** inherit from `EvenObject` (or its subclasses) for anything
that exists in the game world. Add data via attributes, behavior via methods,
and access control via locks.

### Attributes

Attributes are persistent data stored on any entity:

```python
# in code
char.attributes.add("strength", 15, category="stats")
value = char.attributes.get("strength", category="stats")

# in game (via commands)
> set obj/myattr = "test"
```

Evennia also offers `AttributeProperty` at the class level:

```python
from evennia import AttributeProperty

class MyWeapon(EvenObject):
    damage_dice = AttributeProperty("1d6")   # stored attribute, class default
```

This template's `species.py`, `classes.py`, and `weapons.py` all use
`AttributeProperty` so every instance automatically gets sensible defaults —
this is the templating mechanism for *data*.

### Locks

Locks are access rules. The lockdown philosophy: entities are inaccessible
unless explicitly allowed.

```python
obj.locks.add("view():perm(view); everyone")
obj.locks.add("attack():charclass( Warrior ) or charclass( Mage )")
```

This template uses locks in `combat.py` to enforce who may attack whom, and
in `weapons.py` to enforce who may wield which weapon.

### Signals

Signals let you attach functionality to game events without overriding
typeclasses:

```python
from evennia import signal
signal.register("character_created", my_handler, "delay")
```

The template registers signals for death handling, XP awards, and combat
event logging — see `game/mechanics/` docs in `BUILDING.md`.

---

## 5. The template building blocks

### Species (`game/typeclasses/species.py`)

Each species is a Python class inheriting from `SpeciesMixin`, which itself
inherits `EvenObject` behavior traits onto characters. Species templates define
stat modifiers, natural traits (e.g., "Elf: +2 dexterity"), and allowed classes.

```python
class Human(SpeciesMixin):
    stat_mods = {"strength": 1, "dexterity": 0}
    allowed_classes = ["Warrior", "Mage", "Thief"]

class Elf(SpeciesMixin):
    stat_mods = {"strength": -1, "dexterity": 2}
    allowed_classes = ["Mage", "Thief", "Ranger"]
```

To add a species: copy the pattern, change the name and stat mods. No database
migration needed — Evennia stores this in attributes.

### Classes (`game/typeclasses/classes.py`)

Classes define a character's role: starting stats, skill lists, and equipment
preferences. Same templating pattern as species.

### Weapons (`game/typeclasses/weapons.py`)

Weapon types are objects (not characters) with attributes: `damage_dice`,
`weight`, `hands`, `wield_lock`, `class_requirement`. Each weapon instance can
also be created via prototypes in-game (`spawn sword`), so builders without
Python access can still make custom weapons.

### Combat (`game/typeclasses/combat.py` and `game/mechanics/`)

A `CombatMixin` implements turn-based combat using Evennia's built-in patterns
(see `Howtos/Turn-based-Combat-System.html`). It uses:

- **Turn-based rounds** via a `combat_script` or tickers
- **Hit chance rolls** (attribute-based + class modifiers)
- **Damage formulas** from the weapon's `damage_dice` attribute
- **Death signal handlers** to respawn or drop loot

### Skills (`game/typeclasses/skills.py`)

A `SkillMixin` stores learned skills as attributes; skills gate abilities and
commands via locks (e.g., a "Fireball" command requires `knows_skill(Fireball)`).

---

## 6. Prototypes & the spawner

From `Components/Prototypes.html`:

> "The prototype is a Python dictionary that describes per-instance changes to
> an object. ... Having a library of interesting prototypes is a good resource
> for builders."

`game/prototypes.py` contains a prototype library:

```python
PROTOTYPES = {
    "sword": {
        "typeclass": "game.typeclasses.weapons.Sword",
        "attrs": {"damage_dice": "1d8", "weight": 3, "hands": 1},
    },
    "goblin": {
        "typeclass": "game.typeclasses.npcs.NPC",
        "attrs": {"species": "Orc", "level": 1},
    },
}
```

In-game, builders run `spawn sword` or use the `olc` menu wizard to create,
save, and tweak prototypes without touching Python.

---

## 7. Where to learn more (official docs)

All paths below are relative to https://www.evennia.com/docs/latest/ :

- `Evennia-Introduction.html` — what Evennia is, architecture overview
- `Components/Components-Overview.html` — all core components
- `Components/Typeclasses.html` — typeclasses (read this FIRST)
- `Components/Attributes.html` — attribute storage & `AttributeProperty`
- `Components/Locks.html` — access rules
- `Components/Signals.html` — event-driven mechanics
- `Components/Inputfuncs.html` — how commands are parsed & dispatched
- `Components/Prototypes.html` — spawner & prototype wizard (`olc`)
- `Components/Commands.html` / `Components/Command-Sets.html` — making commands
- `Components/Channels.html` — chat channels (public/私聊 systems)
- `Components/Help-System.html` — in-game help entries
- `Components/TickerHandler.html` — timed background events (weather, etc.)
- `Components/Batch-Processors.html` — heavy background processing
- `Howtos/Implementing-a-game-rule-system.html` — dice rollers, GM systems
- `Howtos/Turn-based-Combat-System.html` — full combat tutorial
- `Howtos/Tutorial-for-basic-MUSH-like-game.html` — basic MUSH-style game
- `Setup/Installation.html`, `Setup/Settings.html` — install & configuration

Community resources:

- Discord: https://discord.evennia.com (official Evennia server)
- GitHub: https://github.com/evennia/evennia
- Evennia wiki on the docs site: `Links.html`

---

## 8. How to build your own game (summary)

1. Read `BUILDING.md` in this repo — it walks through every template.
2. Start from `game/typeclasses/base.py` — extend it for your mechanics.
3. Add species/classes/weapons by copying template classes in
   `game/typeclasses/`.
4. Use prototypes for data-driven objects (weapons, NPCs, rooms).
5. Use signals + tickers for timed/event mechanics.
6. Use locks for permissions (who can attack/wield/learn what).
7. Refer to the official docs pages listed in section 7 for details.

The template is deliberately minimal: it gives you *patterns*, not a finished
game. Delete what you don't use, rename things, and make the game yours.

---

*Generated as a template base for a custom Evennia MUD. Verified against the
official Evennia documentation (v6.0.0, docs updated February 2026).*