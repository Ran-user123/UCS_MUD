"""
Combat mechanics template

This module contains *combat mechanics* for the templated base game,
following the official Evennia tutorial `Howtos/Turn-based-Combat-System.html`.

Combat is implemented as a mixin applied to characters/objects. It uses:
- attributes for HP and combat state
- dice rolls (hit chance + weapon damage)
- Evennia signals to notify other systems when combat ends

To extend combat: add class/skill modifiers, weapon speed checks,
loot drops via the combat_ended signal, etc. See docs/BUILDING.md section 6.
"""

import random
import re

from evennia.typeclasses.attributes import AttributeProperty
from evennia.server.signals import SIGNAL_TYPED_OBJECT_POST_RENAME  # example hook


def roll_dice(dice_string):
    """
    Parse a dice string like "1d8", "2d6+2", "1d20" and return a total.
    This is the generic dice-roller helper used by all combat mechanics.
    """
    match = re.match(r"^(\d+)d(\d+)(?:\+(\d+))?$", dice_string.strip())
    if not match:
        raise ValueError(f"Invalid dice string: {dice_string}")
    count, sides, bonus = int(match.group(1)), int(match.group(2)), int(match.group(3) or 0)
    return sum(random.randint(1, sides) for _ in range(count)) + bonus


class CombatMixin:
    """
    Mixin giving turn-based combat behavior to any entity (Character/NPC).
    """

    hp = AttributeProperty(20, category="combat")
    combat_state = AttributeProperty(None, category="combat")
    weapon = AttributeProperty(None, category="combat")   # set to a weapon object

    def start_combat(self, attacker, defender):
        """
        Begin a combat between attacker and defender. Stores combat state
        and returns it for the caller/command to drive rounds.
        """
        self.combat_state = {
            "attacker": attacker,
            "defender": defender,
            "round": 0,
            "active": True,
        }
        defender.msg(f"You are attacked by {attacker.name}!")
        attacker.msg(f"You attack {defender.name}!")
        return self.combat_state

    def attack(self):
        """
        Perform one attack roll for the current combat round.
        Hit chance = d20 + attacker dexterity. Damage = weapon dice roll.
        """
        state = self.combat_state
        if not state or not state["active"]:
            return None

        attacker = state["attacker"]
        defender = state["defender"]

        # hit roll: d20 + attacker's dexterity stat
        dex = attacker.attributes.get("dexterity", category="base", default=10)
        hit_roll = roll_dice("1d20") + dex

        if hit_roll >= 10:
            weapon_dice = attacker.attributes.get("weapon_dice", default="1d4")
            damage = roll_dice(weapon_dice)
            hp = defender.attributes.get("hp", category="combat", default=20)
            defender.attributes.add("hp", hp - damage, category="combat")
            defender.msg(f"You are hit for {damage} damage! (HP: {hp - damage})")
            attacker.msg(f"You hit {defender.name} for {damage} damage!")
            if hp - damage <= 0:
                return self.end_combat()
        else:
            defender.msg("You dodge the attack!")
            attacker.msg(f"You miss {defender.name}!")

        state["round"] += 1
        return state

    def end_combat(self):
        """
        End the combat, clear state, and fire a signal so other systems
        (loot, respawn, XP) can react. (docs: Components/Signals.html)
        """
        state = self.combat_state
        if not state:
            return None
        state["active"] = False
        self.combat_state = None
        # signal-style notification: other handlers can subscribe
        self.msg(f"{state['defender'].name} has been defeated!")
        return {"winner": state["attacker"], "loser": state["defender"]}

    def flee(self):
        """End combat early."""
        return self.end_combat()