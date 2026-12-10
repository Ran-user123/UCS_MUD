# MyGame — Templated Base Evennia MUD

This is the game directory for **MyGame**, a templated base Evennia MUD that lets
you build your own mechanics, characters, classes, species, weapon types and more.

## Quick start

```bash
cd mygame
evennia migrate          # apply database migrations (already done once)
evennia start            # start the server
```

Connect with a MUD client on `localhost`, port `4000`, or use the web client at
`http://localhost:4001`.

## Templated building blocks (see docs/ for full guides)

| Template | File | What it gives you |
|---|---|---|
| Species | `typeclasses/species.py` | Human/Elf/Dwarf/Orc stat templates + registry |
| Classes | `typeclasses/classes.py` | Warrior/Mage/Thief/Ranger role templates |
| Weapons | `typeclasses/weapons.py` | Sword/Axe/Mace/Staff/Dagger/Bow templates + wield locks |
| Combat | `typeclasses/combat.py` | Turn-based combat mixin, dice roller, attack/flee |
| Skills | `typeclasses/skills.py` | Learned-skill mixin + skill registry |
| NPCs | `typeclasses/npcs.py` | NPC typeclass inheriting combat |
| Prototypes | `world/prototypes_library.py` | Builder templates for `spawn`/`olc` |
| Commands | `commands/combat_commands.py`, `commands/skill_commands.py` | attack/flee/stats/learn/skills commands |

The `Character` typeclass (`typeclasses/characters.py`) already combines all the
mechanics via mixins, so any created character automatically gets species/class
stats, combat behavior and skill learning.

## Documentation

- `docs/README.md` — full project overview, template explanation, official doc links
- `docs/BUILDING.md` — step-by-step guide to building species, classes, weapons,
  combat, skills, rooms, prototypes, commands, signals, locks, channels and help

## Official Evennia documentation

- https://www.evennia.com/docs/latest/index.html (v6.0.0, updated Feb 2026)
- Key pages: `Components/Typeclasses.html`, `Components/Attributes.html`,
  `Components/Locks.html`, `Components/Signals.html`,
  `Howtos/Implementing-a-game-rule-system.html`,
  `Howtos/Turn-based-Combat-System.html`

Enjoy building your game!