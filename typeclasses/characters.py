"""
Characters

Characters are (by default) Objects setup to be puppeted by Accounts.
They are what you "see" in game. This template extends the default
Character with the templated mechanics: species, classes, combat, skills.

See docs/BUILDING.md for how to build your own characters, species,
classes and mechanics on top of this template.
"""

from evennia.objects.objects import DefaultCharacter

from .objects import ObjectParent
from .species import SpeciesMixin
from .classes import ClassMixin
from .combat import CombatMixin
from .skills import SkillMixin


class Character(ObjectParent, SpeciesMixin, ClassMixin, CombatMixin, SkillMixin, DefaultCharacter):
    """
    The templated Character: combines the base Evennia Character with
    species/class/combat/skill mixins, so every character automatically
    gets the templated mechanics.

    To create a character with a species/class, call the mixin methods:
        char.apply_species("Human")
        char.apply_class("Warrior")
    """

    def at_object_creation(self):
        """Hook called when the character is first created."""
        super().at_object_creation()
        # apply default species/class templates (edit defaults here)
        self.apply_species("Human")
        self.apply_class("Warrior")
        self.msg("Character created. Use 'help' to see available commands.")

    def get_stats(self):
        """Return this character's combined stats."""
        return self.attributes.get("stats", category="base", default={})

    def get_class(self):
        return self.attributes.get("class", category="class")

    def get_species(self):
        return self.attributes.get("species", category="species")