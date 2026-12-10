"""
NPC template

This module contains the *NPC typeclass* for monsters/NPCs in the world.
NPCs are objects puppeted by nothing (no player account) but behave like
characters in combat and can be spawned from prototypes.

To add your own NPC: copy the NPC class below, or create prototype-based
NPCs in game/prototypes.py (builder-friendly, no Python needed).
See docs/BUILDING.md sections 6 and 9.
"""

from evennia.typeclasses.attributes import AttributeProperty

from .combat import CombatMixin


class NPC(CombatMixin):
    """
    A generic NPC typeclass. Inherits combat behavior and stores NPC
    traits as attributes.
    """

    npc_name = AttributeProperty("Generic NPC")
    level = AttributeProperty(1)
    species = AttributeProperty("Human")
    gold_drop = AttributeProperty(5)

    def combat_attack(self):
        """NPC attacks its target using its own attack roll."""
        return self.attack()

    def give_gold(self):
        """Drop gold when defeated."""
        return self.attributes.get("gold_drop", default=5)