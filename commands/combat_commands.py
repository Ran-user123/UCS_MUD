"""
Combat commands

These commands implement the templated combat mechanics from
typeclasses/combat.py. They follow Evennia's command pattern (docs:
Components/Commands.html, Howtos/Tutorial-Parsing-Commands.html).

Usage in game:
    attack <target>      - start combat with a target
    flee                 - leave combat
    stats                - show your stats/class/species
"""

from evennia.commands.command import Command as BaseCommand
from evennia.utils.utils import lazy_property


class CmdAttack(BaseCommand):
    """
    attack <target>

    Start a turn-based combat with the given target.
    """

    key = "attack"
    aliases = ["atk"]
    locks = "cmd:all()"
    help_category = "Combat"

    def func(self):
        caller = self.caller
        args = self.args

        if not args:
            caller.msg("Usage: attack <target>")
            return

        target = caller.search(args)
        if target is None:
            caller.msg(f"Could not find '{args}'.")
            return

        # only characters may attack, and must be allowed by locks
        if not caller.access(target, "attack"):
            caller.msg("You are not allowed to attack that.")
            return

        caller.db_combat = caller.db_combat or {}
        combat_state = caller.db_combat.get("combat")
        if combat_state:
            caller.msg("You are already in combat!")
            return

        # start combat via the combat mixin
        caller.db_combat["combat"] = caller.start_combat(caller, target)
        caller.msg(f"Combat started with {target.name}!")


class CmdFlee(BaseCommand):
    """
    flee

    End the current combat and flee.
    """

    key = "flee"
    locks = "cmd:all()"
    help_category = "Combat"

    def func(self):
        caller = self.caller
        combat_state = caller.db_combat.get("combat") if hasattr(caller, "db_combat") else None
        if combat_state:
            result = caller.flee()
            caller.msg("You flee from combat!")
            caller.db_combat.pop("combat", None)
        else:
            caller.msg("You are not in combat.")


class CmdStats(BaseCommand):
    """
    stats

    Show your character's stats, species and class.
    """

    key = "stats"
    aliases = ["stat"]
    locks = "cmd:all()"
    help_category = "General"

    def func(self):
        caller = self.caller
        stats = caller.get_stats()
        species = caller.get_species()
        klass = caller.get_class()
        caller.msg(f"Stats: {stats}")
        caller.msg(f"Species: {species}, Class: {klass}")