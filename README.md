# Evennia Dungeon Game Development Guide

No idea if this works, pushed to wrong branch in vscode

This document compiles all knowledge and guidance for building a dungeon game with Evennia — covering NPC AI, custom items/armour, character classes/species, turn-based combat mechanics, collaborative combat, custom bosses, loot tables, damage types, armour/class/species integration, and the folder structure with explanations of why each folder exists.

---

## 1. Folder Structure & Why Each Folder Exists

```
dungeon_game/
├── server/
│   ├── conf/
│   │   ├── settings.py      ← ports, DEFAULT_HOME, MAX_NR_CHARACTERS, DB settings
│   └── ...
│   ├── evennia.db3          ← the database (world state persists here)
│   └── portal/              ← server portals (telnet/webclient/websocket wiring)
├── world/                   ← ★ world content modules — rooms, exits, items, NPCs
│   ├── dungeon.py           ← dungeon rooms/exits/NPCs
│   ├── town.py              ← town square + shops
│   ├── items.py             ← custom items/armour
│   ├── combat.py            ← combat mechanics, damage types, armour/class/species logic
│   ├── bosses.py            ← boss NPCs with custom gear
│   ├── loot.py              ← loot tables & random generation
│   └── scripts.py           ← background scripts/processes
├── commands/                ← custom commands players can run
│   ├── look.py, say.py, attack.py, buy.py, wear.py ...
├── typeclasses/
│   ├── rooms.py             ← Room, Exit typeclasses (custom behavior)
│   ├── characters.py        ← Character typeclass (classes/species logic)
│   ├── objects.py           ← Object/item typeclass (armour/weapons)
│   └── accounts.py          ← Account typeclass
├── web/                     ← web client, REST API, Django admin
└── README.md
```

| Folder | Purpose | Why it exists |
| --- | --- | --- |
| `world/` | Rooms, exits, items, NPCs, combat handlers, loot tables | Modules here **run automatically at server startup** — build functions execute on boot, so the world is built every time the server starts |
| `commands/` | Custom commands (buy, wear, attack, loot) | Commands are auto-loaded; players can run them without restarting |
| `typeclasses/` | Custom Room/Character/Object/Exit classes | Defines behavior logic — e.g., how armour reduces damage, how species affect stats |
| `server/conf/` | Settings (ports, DEFAULT_HOME, MAX_NR_CHARACTERS) | Controls server configuration — starting location, character limits, DB |
| `server/portal/` | Portal wiring (telnet/webclient/websocket) | Handles how clients connect — ports 4000 (telnet), 4001 (web client), 4002 (websocket) |
| `server/evennia.db3` | Database | World state persists here — rooms/items/NPCs survive restarts, shared across all players |
| `web/` | Web client + REST API + Django admin | Built-in browser client, API endpoints, admin editing interface |

---

## 2. NPC AI

NPC behavior is handled via **message handlers** — functions that trigger when events occur. Attach handlers to objects so NPCs react autonomously:

```python
from evennia import create_object

def make_guard():
    guard = create_object('typeclasses.characters.Character',
                          key='Dungeon Guard', location=entrance)
    guard.attributes.add('desc', 'A gruff guard eyes you suspiciously.')

    # msg handler: fires whenever someone says something in this room
    def on_say(obj, kwargs, *args, **kwargs_data):
        caller = kwargs_data['caller']
        guard.msg('%s says, %s' % (caller.key, kwargs_data.get('content', '')))

    guard.msg_handlers.add('say', on_say)

make_guard()
```

**NPC AI patterns:**

* `msg_handlers.add('name', function)` — handler fires when that input/event occurs anywhere the object can see
  * NPC wanders: use a script in `world/scripts.py` that periodically moves the NPC
* NPC attacks players: handler triggers combat each round
* NPC reacts to specific commands: handler fires on that command

---

## 3. Custom Items & Armour

Items are generic `Object` typeclass instances placed in rooms. Armour/weapons get custom attributes and behavior via typeclasses or commands:

```python
def create_items():
    sword = create_object('typeclasses.objects.Object', key='iron sword',
                          location=blacksmith)
    sword.attributes.add('desc', 'A sturdy iron blade.')
    sword.attributes.add('damage', '1d6')
    sword.attributes.add('weight', 5)

    armour = create_object('typeclasses.objects.Object', key='chainmail armour',
                           location=blacksmith)
    armour.attributes.add('desc', 'Interlocking metal rings, flexible protection.')
    armour.attributes.add('armor_value', 3)   # damage reduction
    armour.attributes.add('weight', 20)

    shield = create_object('typeclasses.objects.Object', key='wooden shield',
                           location=blacksmith)
    shield.attributes.add('desc', 'A simple wooden shield.')
    shield.attributes.add('armor_value', 2)

create_items()
```

**Custom item behavior:**

* `wear` command in `commands/wear.py`: equip item, apply armor_value to character
  * `damage` attribute: weapon damage rolled in combat
* `armor_value` attribute: reduces incoming damage in combat handlers

```python
# commands/wear.py
class WearCommand(command.Command):
    key = 'wear'
    def func(self):
        caller = self.caller
        args = self.args
        item = caller.location.contents_get(filter=lambda c: c.key == args)[0]
        item.move_to(caller)
        caller.msg('You wear %s.' % item.key)
        caller.attributes.add('armor', item.attributes.get('armor_value', 0))
```

---

## 4. Character Classes & Species

Players create characters with custom classes/species via account creation and character typeclasses:

```python
# typeclasses/characters.py
class Warrior(Character):
    def at_object_creation(self):
        self.attributes.add('class', 'Warrior')
        self.attributes.add('hp', 30)
        self.attributes.add('damage', '2d6')

class Mage(Character):
    def at_object_creation(self):
        self.attributes.add('class', 'Mage')
        self.attributes.add('hp', 20)
        self.attributes.add('mana', 50)

class Elf(Character):
    def at_object_creation(self):
        self.attributes.add('species', 'Elf')
        self.attributes.add('hp', 25)

# Player character creation
acc.create_character(key='Hero')
hero = acc.create_character(key='Hero')
hero.swap_typeclass('typeclasses.characters.Warrior')
hero.attributes.add('class', 'Warrior')
```

**Class/species mechanics:**

* `swap_typeclass()` / `set_class_from_typeclass()` — change character typeclass
  * Attributes store class/species stats: hp, damage, mana, armor
* Commands check character attributes to apply class-specific logic

---

## 5. Turn-Based Combat Mechanics

Combat is turn-based: each attack action fires a combat handler once, per player. Damage accumulates on shared DB rows:

```python
import random

def setup_combat():
    monster = create_object('typeclasses.characters.Character',
                            key='Dungeon Guard', location=entrance)
    monster.attributes.add('hp', 20)
    monster.attributes.add('damage', '1d6')

    # combat handler: fires when a player attacks
    def on_attack(obj, *args, attacker=None, target=None, **kwargs):
        attacker.msg('You swing your sword!')
        target.msg('%s attacks you!' % attacker.key)
        damage = random.randint(1, 6)
        new_hp = target.attributes.get('hp') - damage
        target.attributes.add('hp', new_hp)
        target.msg('You are hit for %d damage. HP: %d' % (damage, new_hp))

        if new_hp <= 0:
            target.msg('%s collapses!' % target.key)
            target.move_to('Limbo')

    monster.msg_handlers.add('attack', on_attack)

setup_combat()
```

**Turn mechanics:**

* Player A types `attack Dungeon Guard` → handler fires once, rolls damage, updates HP
  * Player B typing `attack` simultaneously → handler fires again, independently, against the same monster row
* Both players see each other's attack messages broadcast to the room
* HP stored as DB attribute — changes visible to all players

---

## 6. Collaborative Turn-Based Combat

Multiple players fight together against shared NPCs — each attack fires independently against the same monster row:

```python
def collaborative_combat():
    boss = create_object('typeclasses.characters.Character',
                         key='Dragon Boss', location=treasure_room)
    boss.attributes.add('hp', 100)
    boss.attributes.add('damage', '3d6')

    def on_attack(obj, *args, attacker=None, target=None, **kwargs):
        damage = random.randint(3, 18)
        new_hp = boss.attributes.get('hp') - damage
        boss.attributes.add('hp', new_hp)
        attacker.location.msg_text('%s attacks %s for %d damage. Boss HP: %d'
                                   % (attacker.key, boss.key, damage, new_hp))

        if new_hp <= 0:
            attacker.location.msg_text('%s collapses! The boss is defeated!' % boss.key)
            boss.move_to('Limbo')

    boss.msg_handlers.add('attack', on_attack)

collaborative_combat()
```

**Collaboration mechanics:**

* Player A attacks boss → handler fires, damage subtracted from shared boss HP
  * Player B attacks boss → handler fires again, damage accumulates on the same row
* Both players see the attack broadcast via `msg_text()` — combat is visible to everyone
* When boss dies (`hp <= 0`), the change is global: both players see it die

---

## 7. Custom Bosses with Custom Items & Armour

Bosses are NPCs with custom gear, high HP, and special combat behavior:

```python
def create_boss():
    dragon = create_object('typeclasses.characters.Character',
                           key='Dragon Boss', location=treasure_room)
    dragon.attributes.add('desc', 'A massive dragon with scales gleaming gold.')
    dragon.attributes.add('hp', 100)
    dragon.attributes.add('damage', '3d6')
    dragon.attributes.add('armor', 5)

    # boss weapon
    dragon_claw = create_object('typeclasses.objects.Object',
                                key='dragon claw', location=dragon)
    dragon_claw.attributes.add('damage', '3d6')

    # boss armour
    dragon_scale = create_object('typeclasses.objects.Object',
                                 key='dragon scale armour', location=dragon)
    dragon_scale.attributes.add('armor_value', 5)

    # boss combat handler
    def boss_attack(obj, *args, attacker=None, target=None, **kwargs):
        damage = random.randint(3, 18)
        armor = target.attributes.get('armor', 0)
        effective_damage = damage - armor
        new_hp = target.attributes.get('hp') - effective_damage
        target.attributes.add('hp', new_hp)
        attacker.location.msg_text('%s strikes %s for %d damage!'
                                   % (dragon.key, target.key, effective_damage))

    dragon.msg_handlers.add('attack', boss_attack)

create_boss()
```

**Boss mechanics:**

* Boss has custom weapon/armour attributes (damage, armor_value)
  * Combat handler applies armour reduction to incoming damage
* Boss broadcasts attacks to all players in the room
* Boss can have special abilities via additional handlers

---

## 8. Loot Tables & Random Generation

Loot tables randomly generate items when bosses/NPCs are defeated:

```python
import random

def loot_table():
    LOOT_TABLE = {
        'common': ['rusty sword', 'loaf of bread', 'mug of ale'],
        'uncommon': ['iron sword', 'chainmail armour', 'wooden shield'],
        'rare': ['dragon claw', 'dragon scale armour', 'golden chest'],
    }

    def generate_loot(obj, *args, **kwargs):
        rarity = random.choices(['common', 'uncommon', 'rare'],
                                weights=[60, 30, 10])[0]
        item_name = random.choice(LOOT_TABLE[rarity])

        # create the loot item in the room
        loot_item = create_object('typeclasses.objects.Object',
                                  key=item_name, location=obj.location)
        loot_item.attributes.add('desc', 'Loot dropped by %s.' % obj.key)
        loot_item.attributes.add('rarity', rarity)

        obj.location.msg_text('%s drops %s (%s rarity)!' % (obj.key, item_name, rarity))

    # attach loot handler to boss
    boss.msg_handlers.add('defeat', generate_loot)

loot_table()
```

**Loot mechanics:**

* `random.choices()` with weights — common/uncommon/rare distribution
  * `random.choice()` picks item from the loot table
* Loot item created in the room via `create_object`
* Handler fires when boss/NPC is defeated — broadcasts loot to all players

---

## 9. Damage Types & Armour/Class/Species Integration

Different damage types interact with armour, class, and species stats. The combat module (`world/combat.py`) integrates all of these:

```python
import random

# Damage types with armour interactions
DAMAGE_TYPES = {
    'physical': {'base': (1, 6), 'armour_multiplier': 1.0},
    'fire':     {'base': (1, 4), 'armour_multiplier': 0.5},
    'poison':   {'base': (1, 3), 'armour_multiplier': 0.7},
    'magic':    {'base': (2, 8), 'armour_multiplier': 0.3},
}

# Class multipliers
CLASS_STATS = {
    'Warrior': {'hp': 30, 'damage_mult': 1.5, 'armor_eff': 1.2},
    'Mage':    {'hp': 20, 'damage_mult': 1.0, 'armor_eff': 0.8},
    'Rogue':   {'hp': 25, 'damage_mult': 1.2, 'armor_eff': 1.0},
}

# Species modifiers
SPECIES_STATS = {
    'Human':  {'hp_mult': 1.0, 'armor_bonus': 0},
    'Elf':    {'hp_mult': 1.1, 'armor_bonus': 1},
    'Dwarf':  {'hp_mult': 0.9, 'armor_bonus': 2},
    'Orc':    {'hp_mult': 1.2, 'armor_bonus': 1},
}

def roll_damage(damage_type='physical'):
    base = DAMAGE_TYPES[damage_type]['base']
    return random.randint(base[0], base[1])

def apply_armor(target, raw_damage, damage_type='physical'):
    armor = target.attributes.get('armor', 0)
    class_name = target.attributes.get('class', 'Human')
    species_name = target.attributes.get('species', 'Human')
    class_eff = CLASS_STATS.get(class_name, {}).get('armor_eff', 1.0)
    species_bonus = SPECIES_STATS.get(species_name, {}).get('armor_bonus', 0)
    effective_armor = int(armor * class_eff) + species_bonus
    type_mult = DAMAGE_TYPES[damage_type]['armour_multiplier']
    effective_damage = max(1, int(raw_damage * type_mult) - effective_armor)
    return effective_damage

def get_max_hp(target):
    class_name = target.attributes.get('class', 'Warrior')
    species_name = target.attributes.get('species', 'Human')
    base_hp = CLASS_STATS.get(class_name, {}).get('hp', 20)
    hp_mult = SPECIES_STATS.get(species_name, {}).get('hp_mult', 1.0)
    return int(base_hp * hp_mult)

def combat_handler(obj, *args, attacker=None, target=None, damage_type='physical', **kwargs):
    raw = roll_damage(damage_type)
    effective = apply_armor(target, raw, damage_type)
    current_hp = target.attributes.get('hp', get_max_hp(target))
    new_hp = current_hp - effective
    target.attributes.add('hp', new_hp)
    attacker.msg('You attack with %s damage!' % damage_type)
    target.msg('%s attacks you for %d %s damage! HP: %d/%d'
               % (attacker.key, effective, damage_type, new_hp, get_max_hp(target)))
    if new_hp <= 0:
        target.msg('%s collapses!' % target.key)
```

**Damage type mechanics:**

* Each damage type has a base roll range and an armour multiplier
  * `physical`: armour reduces damage fully (mult 1.0)
* `fire`: armour reduces damage partially (mult 0.5)
* `poison`: armour reduces damage moderately (mult 0.7)
* `magic`: armour reduces damage minimally (mult 0.3)

**Armour + class + species integration:**

* `apply_armor()` combines: raw armour value × class efficiency + species bonus

**Testing damage types live:**

```bash
cd /home/user/dungeon_game
PATH=/home/user/evennia-venv/bin:$PATH evennia start
```

Login `admin`/`dungeonpass123` → `ic Hero` → `attack Dungeon Guard physical|fire|poison|magic`.

* `attack <target>` uses physical damage by default
  * `attack <target> fire` (or poison/magic) applies the damage type multiplier
* Warrior: armor_eff 1.2 (armor works better); Mage: armor_eff 0.8
* Dwarf: armor_bonus +2 (natural toughness); Elf: armor_bonus +1

**HP calculation:**

* `get_max_hp()` = class base HP × species HP multiplier
  * Warrior: 30 HP base; Mage: 20 HP base
* Elf species: 1.1× HP multiplier; Dwarf species: 0.9× HP multiplier

**Combat flow with damage types:**

* Player attacks with `damage_type='fire'` → rolls fire damage, applies armour/class/species reduction
  * Damage broadcast to room via `msg_text()` — all players see the attack
* HP updated on shared DB row — collaborative combat accumulates damage

---

## 10. Applying Changes

* Modules in `world/` run at startup — edit the file and restart
  * Build content live in-game via admin interface (no restart needed)

```bash
cd /home/user/dungeon_game
PATH=/home/user/evennia-venv/bin:$PATH evennia start
```

Login `admin` / `dungeonpass123`, `ic Hero`, explore with `look`/`north`/`south`.

---

## 11. API Gotchas (Evennia 6.x)

* `create_object` signature: `typeclass, key, location, home, permissions, locks, aliases, tags, destination, report_to, nohome, attributes, nattributes` — **no** `desc` **kwarg**
  * Typeclass must be a python path: `typeclasses.rooms.Room`, `typeclasses.exits.Exit`, `typeclasses.characters.Character`
* `location` must be an ObjectDB instance, not a tuple
* Descriptions via `obj.attributes.add('desc', '...')`
* AttributeHandler: `get`, `add`, `batch_add`, `delete_attribute`, `get_all_attributes`
* Exits are objects stored inside rooms; exits need `location=room, destination=target_room`
* Accounts: `AccountDB.objects.create_account(key, email, password, typeclass=None, is_superuser=False, ...)`
* `DefaultAccount.create_character(**kwargs)` returns `(character, errors)` tuple
* Defaults: `DEFAULT_HOME = '#2'`, `BASE_ACCOUNT_TYPECLASS = 'typeclasses.accounts.Account'`, `BASE_CHARACTER_TYPECLASS = 'typeclasses.characters.Character'`
* `swap_typeclass()` / `set_class_from_typeclass()` in typeclasses/models.py
* Puppeting: logged-in account is OOC; `ic <name>` enters the game as that character

---

## 12. Complete Town + Dungeon Layout

```
Town Square (lobby, DEFAULT_HOME)
    east  → Bakery (Baker NPC, bread item)
    west  → Blacksmith (Smith NPC, sword/armour items)
    south → Tavern (Innkeeper NPC, ale item)
    north → Dungeon Entrance
        north → Torchlit Hall
            north → Treasure Room (Dragon Boss, loot table)
```

Players start at Town Square, browse shops via `look`, interact with shopkeepers (`buy`/`sell`), venture north into the dungeon for collaborative combat against bosses, and receive loot drops.
