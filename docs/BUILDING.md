# BUILDING.md — How to build your own mechanics, characters, classes, species & weapons

This document explains how to extend the templated base game (`mygame/`) into a
full custom MUD. It walks through every template in order, with code examples and
references to the official Evennia documentation.

---

## Table of contents

1. [The game directory structure](#1)
2. [Typeclasses: the core pattern](#2)
3. [Building Species](#3)
4. [Building Classes](#4)
5. [Building Weapons](#5)
6. [Building Combat mechanics](#6)
7. [Building Skills](#7)
8. [Building Rooms & the world](#8)
9. [Prototypes & the spawner (builder tools)](#9)
10. [Commands & Inputfuncs](#10)
11. [Signals & Tickers (event/timed mechanics)](#11)
12. [Locks & Permissions](#12)
13. [Channels (chat systems)](#13)
14. [Help entries](#14)
15. [Testing & deploying](#15)
16. [Official doc references](#16)

---

## 1. The game directory structure <a name="1"></a>

```
mygame/game/
├── typeclasses/
│   ├── base.py        # CharacterBase, RoomBase — generic hooks for all game objects
│   ├── species.py     # SpeciesMixin + Human/Elf/Orc templates
│   ├── classes.py     # ClassMixin + Warrior/Mage/Thief templates
│   ├── weapons.py     # WeaponMixin + Sword/Bow/Staff templates
│   ├── combat.py      # CombatMixin — turn-based combat engine
│   ├── skills.py      # SkillMixin — learned abilities
│   └── npcs.py        # NPC typeclass for monsters
├── commands/          # look, move, combat commands, skill commands
├── prototypes.py      # Prototype library for spawn/olc
└── utils/             # persistent handlers (combat handler, skill handler)
```

Evennia's convention: your game code lives under `game/`, and the framework
code under `server/` (you never edit `server/`).

---

## 2. Typeclasses: the core pattern <a name="2"></a>

From the docs (`Components/Typeclasses.html`): typeclasses let you represent
any game entity as a Python class without changing the DB schema.

**The golden rule for templates:**

```python
from evennia import EvenObject

class MyThing(EvenObject):
    """A template entity. Add data via attributes, behavior via methods."""
```

Every entity you create (characters, weapons, rooms) inherits from one of
Evennia's typeclasses: `Account`, `Object`, `Script`, `Channel`, or `Obj`
(the generic base). This template's mixins all inherit `EvenObject`.

**AttributeProperty** gives class-level defaults stored as attributes:

```python
from evennia import AttributeProperty

class WeaponMixin(EvenObject):
    damage_dice = AttributeProperty("1d6")
    weight      = AttributeProperty(2)
    hands       = AttributeProperty(1)
```

Every weapon instance automatically gets these defaults unless overridden.

---

## 3. Building Species <a name="3"></a>

Species are templates that modify a character's stats and restrict which classes
they may take. Pattern (from `game/typeclasses/species.py`):

```python
class SpeciesMixin(EvenObject):
    """Mixin applied to characters to give species traits."""

    # Stored as attributes on the character
    species_name = AttributeProperty("Human")
    stat_mods    = AttributeProperty({"strength": 0, "dexterity": 0})
    allowed_classes = AttributeProperty(["Warrior", "Mage", "Thief"])

    def apply_species(self, character):
        """Apply species stat modifiers to the character's stats."""
        for stat, mod in self.stat_mods.items():
            char_stats = character.attributes.get("stats", category="base")
            char_stats[stat] += mod
            character.attributes.add("stats", char_stats, category="base")

class Human(SpeciesMixin):
    species_name = "Human"
    stat_mods = {"strength": 1, "dexterity": 0}

class Elf(SpeciesMixin):
    species_name = "Elf"
    stat_mods = {"strength": -1, "dexterity": 2}
    allowed_classes = ["Mage", "Thief", "Ranger"]

class Orc(SpeciesMixin):
    species_name = "Orc"
    stat_mods = {"strength": 3, "dexterity": -2}
```

**To add a species:** copy any class above, rename it, change `stat_mods` and
`allowed_classes`. Register it in `SPECIES_REGISTRY` (bottom of species.py) so
the character-creation wizard can look it up.

Doc reference: `Components/Attributes.html` (AttributeProperty),
`Components/Typeclasses.html`.

---

## 4. Building Classes <a name="4"></a>

Classes define a character's role: base stats, skills, and equipment rules.
Pattern (from `game/typeclasses/classes.py`):

```python
class ClassMixin(EvenObject):
    class_name = AttributeProperty("Warrior")
    base_stats = AttributeProperty({"strength": 12, "dexterity": 10})
    skill_list = AttributeProperty(["Power Attack", "Shield Block"])
    weapon_pref = AttributeProperty(["Sword", "Axe"])

    def apply_class(self, character):
        character.attributes.add("stats", dict(self.base_stats), category="base")
        character.attributes.add("skills", list(self.skill_list), category="skills")

class Warrior(ClassMixin):
    class_name = "Warrior"
    base_stats = {"strength": 14, "dexterity": 8, "constitution": 12}
    skill_list = ["Power Attack", "Shield Block", "Taunt"]
    weapon_pref = ["Sword", "Axe", "Mace"]

class Mage(ClassMixin):
    class_name = "Mage"
    base_stats = {"strength": 6, "dexterity": 12, "intelligence": 15}
    skill_list = ["Fireball", "Mana Shield"]
    weapon_pref = ["Staff", "Dagger"]

class Thief(ClassMixin):
    class_name = "Thief"
    base_stats = {"strength": 8, "dexterity": 14, "luck": 10}
    skill_list = ["Stealth", "Pickpocket", "Backstab"]
    weapon_pref = ["Dagger", "Shortbow"]
```

Classes are applied when a character is created (see character creation flow in
`Howtos/Web-Character-Generation.html` if you want a web wizard).

---

## 5. Building Weapons <a name="5"></a>

Weapon types are plain game objects with attributes and a wield lock:

```python
class WeaponMixin(EvenObject):
    weapon_name = AttributeProperty("Shortsword")
    damage_dice = AttributeProperty("1d6")
    weight      = AttributeProperty(2)
    hands       = AttributeProperty(1)          # how many hands it takes
    class_req   = AttributeProperty(None)       # None = any class

    # Lock: only characters of the required class may wield
    def setup_wield_lock(self):
        if self.class_req:
            self.locks.add(f"wield(): charclass({self.class_req})")
        else:
            self.locks.add("wield(): everyone")

class Sword(WeaponMixin):
    weapon_name = "Sword"
    damage_dice = "1d8"
    weight = 3
    hands = 1
    class_req = None

class Bow(WeaponMixin):
    weapon_name = "Longbow"
    damage_dice = "1d10"
    weight = 4
    hands = 2          # needs two hands
    class_req = "Ranger"

class Staff(WeaponMixin):
    weapon_name = "Staff"
    damage_dice = "1d4"
    weight = 2
    hands = 1
    class_req = "Mage"
```

Lock syntax reference: `Components/Locks.html` — `lock(): func()` where `func()`
can be `everyone`, `charclass(X)`, `perm(Y)`, `id(Z)`, etc.

For data-driven individual weapons (a specific "Rusty Sword"), use prototypes
instead of a new class — see section 9.

---

## 6. Building Combat mechanics <a name="6"></a>

Combat is implemented in `game/typeclasses/combat.py` following the official
tutorial `Howtos/Turn-based-Combat-System.html`. Core pattern:

```python
class CombatMixin(EvenObject):
    """Turn-based combat: rounds, hit rolls, damage, death."""

    combat_state = AttributeProperty(None)   # stores active combat data

    def start_combat(self, attacker, defender):
        self.combat_state = {
            "attacker": attacker,
            "defender": defender,
            "round": 0,
            "active": True,
        }
        # start a combat script/ticker that runs each round
        from evennia.utils import create
        create.combat_script(name=f"combat_{attacker.id}_{defender.id}",
                             interval=10)   # every 10 seconds = one round

    def attack(self):
        state = self.combat_state
        # hit chance: attacker dexterity vs defender, + weapon bonus
        hit_roll = roll_dice("1d20") + attacker.attributes.get("dexterity")
        if hit_roll >= 10:
            damage = roll_dice(state["attacker"].db.weapon.damage_dice)
            defender.hp -= damage
            defender.msg(f"You are hit for {damage} damage!")
        else:
            defender.msg("You dodge the attack!")

    def end_combat(self):
        self.combat_state = None
        # fire a signal so other systems (loot, respawn) can react
        from evennia import signal
        signal.send("combat_ended", target=self, attacker=...)
```

Dice rolling helper:

```python
import random, re

def roll_dice(dice_string):
    """Parse '1d8' or '2d6+2' and return a total."""
    match = re.match(r"(\d+)d(\d+)(?:\+(\d+))?", dice_string)
    count, sides, bonus = int(match.group(1)), int(match.group(2)), int(match.group(3) or 0)
    return sum(random.randint(1, sides) for _ in range(count)) + bonus
```

Extend combat by:
- Adding class-based modifiers (`Power Attack` skill adds damage)
- Adding weapon speed/hands checks
- Adding death signals (`signal.register("combat_ended", handler)`)

---

## 7. Building Skills <a name="7"></a>

Skills are learned abilities stored as attributes on characters:

```python
class SkillMixin(EvenObject):
    learned_skills = AttributeProperty([], category="skills")

    def learn_skill(self, skill_name):
        if skill_name not in self.learned_skills:
            self.learned_skills.append(skill_name)
            self.attributes.add("skills", self.learned_skills, category="skills")

    def knows_skill(self, skill_name):
        return skill_name in self.learned_skills

class PowerAttack(SkillMixin):
    skill_name = "Power Attack"
    damage_bonus = 2

class Fireball(SkillMixin):
    skill_name = "Fireball"
    mana_cost = 5
```

Gate skill commands with locks:

```python
# in a command func
if caller.knows_skill("Fireball"):
    ...
else:
    caller.msg("You don't know that skill!")
```

---

## 8. Building Rooms & the world <a name="8"></a>

Rooms inherit from `RoomBase` (in base.py):

```python
class RoomBase(EvenRoom):
    """Generic room template: description, exits, item container."""
    room_desc = AttributeProperty("A generic room.")

class TownSquare(RoomBase):
    room_desc = "The busy town square. Exits: north to the market, east to the tavern."
```

Exits are created with `create.exit()` (see `Components/Exits.html`).

For building lots of rooms quickly, use prototypes + the `olc` wizard
(section 9), or the `mapbuilder` contrib.

---

## 9. Prototypes & the spawner <a name="9"></a>

Prototypes are dictionaries describing how to create an object; the spawner
turns them into live game objects. Builders can use them in-game without Python.

`game/prototypes.py`:

```python
PROTOTYPES = {
    "sword":    {"typeclass": "game.typeclasses.weapons.Sword",
                 "attrs": {"weapon_name": "Sword", "damage_dice": "1d8"}},
    "goblin":   {"typeclass": "game.typeclasses.npcs.NPC",
                 "attrs": {"species": "Orc", "level": 1}},
    "townsquare": {"typeclass": "game.typeclasses.rooms.TownSquare"},
}
```

In-game usage:

```
> spawn sword            # creates a Sword object from the prototype
> spawn goblin           # creates an NPC
> olc                    # enters the prototype wizard menu
```

The `olc` menu lets builders create, save, load, and modify prototypes —
a library of prototypes is the recommended builder resource (docs:
`Components/Prototypes.html`).

---

## 10. Commands & Inputfuncs <a name="10"></a>

Commands are Python functions called when players type text. Inputfuncs parse
the command tuple before dispatch. Docs: `Components/Commands.html`,
`Components/Inputfuncs.html`, `Components/Command-Sets.html`.

Example combat commands (`game/commands/combat.py`):

```python
from evennia import Cmd, cmd

@cmd("attack")
def attack(inputfunc, caller, args, kwargs):
    """attack <target>"""
    target = caller.search(args)
    if target:
        caller.db.combat.start_combat(caller, target)
```

Example skill command (`game/commands/skills.py`):

```python
@cmd("learn")
def learn(inputfunc, caller, args, kwargs):
    """learn <skillname>"""
    caller.db.skills.learn_skill(args)
```

Command parsing patterns (finding targets by name, parsing arguments) are
covered in `Howtos/Tutorial-Parsing-Commands.html`.

---

## 11. Signals & Tickers <a name="11"></a>

**Signals** attach handlers to game events without overriding typeclasses:

```python
from evennia import signal

def on_combat_ended(target, **kwargs):
    target.msg(f"Combat over!")
    # drop loot, respawn NPC, etc.

signal.register("combat_ended", on_combat_ended, "delay")
```

Built-in signals you can hook: `character_created`, `object_deleted`,
`channel_message_received`, etc. (docs: `Components/Signals.html`).

**Tickers** run timed background code (weather, regenerating health):

```python
from evennia.utils import create

create.ticker(interval=60*60,  # every hour
               callback=my_weather_script)
```

(docs: `Components/TickerHandler.html`).

---

## 12. Locks & Permissions <a name="12"></a>

Locks enforce who can do what. In-game: `> lock obj = <lockstring>`.
In code: `obj.locks.add(lockstring)` then check with `obj.access(accessing_obj, "view")`.

Common lock functions:

| Lock | Meaning |
|---|---|
| `everyone` | any player |
| `perm(permname)` | account with permission |
| `charclass(Name)` | character of that class |
| `knows_skill(Name)` | custom func check |
| `id(number)` | specific object id |

(docs: `Components/Locks.html`, `Components/Permissions.html`).

---

## 13. Channels (chat systems) <a name="13"></a>

Channels are persistent chat rooms (public chat, guild chat, etc.). Create via
the `chan` command or programmatically. Guild chat example:

```python
from evennia.utils import create

create.channel("guild", aliases=["g"], description="Guild chat channel.")
```

Players join with `> chanjoin guild`. Docs: `Components/Channels.html`.

---

## 14. Help entries <a name="14"></a>

In-game help is managed with `help` entries. Add custom help for your mechanics:

```
> help attack
> help species
> help classes
```

Help entries can be created programmatically (docs: `Components/Help-System.html`).

---

## 15. Testing & deploying <a name="15"></a>

```bash
evennia migrate          # apply DB migrations after schema changes
evennia -s               # run server
pytest                   # run unit tests (Evennia supports them; docs: Coding/Unit-Testing.html)
```

For production, see `Setup/Config-Nginx.html` / `Config-Apache-Proxy.html` and
`Setup/Online-Setup.html`.

---

## 16. Official doc references <a name="16"></a>

Base: https://www.evennia.com/docs/latest/

- Typeclasses: `Components/Typeclasses.html`
- Attributes & AttributeProperty: `Components/Attributes.html`
- Locks: `Components/Locks.html`
- Permissions: `Components/Permissions.html`
- Signals: `Components/Signals.html`
- Inputfuncs: `Components/Inputfuncs.html`
- Commands: `Components/Commands.html`
- Command sets: `Components/Command-Sets.html`
- Prototypes/Spawner: `Components/Prototypes.html`
- Channels: `Components/Channels.html`
- Help system: `Components/Help-System.html`
- Tickers: `Components/TickerHandler.html`
- Batch processors: `Components/Batch-Processors.html`
- Game rule systems: `Howtos/Implementing-a-game-rule-system.html`
- Turn-based combat tutorial: `Howtos/Turn-based-Combat-System.html`
- Basic MUSH-like game tutorial: `Howtos/Tutorial-for-basic-MUSH-like-game.html`
- Character generation (web): `Howtos/Web-Character-Generation.html`
- Installation & settings: `Setup/Installation.html`, `Setup/Settings.html`

Community: Discord https://discord.evennia.com · GitHub https://github.com/evennia/evennia

---

*This BUILDING.md accompanies the templated base game. Follow the patterns,
swap in your own mechanics, and consult the official docs for deeper details.*