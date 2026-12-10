"""
Class templates

This module contains *class templates* for the templated base game.
A class defines a character's role: base stats, a skill list, and
preferred weapon types.

Classes are plain Python classes inheriting from `ClassMixin`, stored as
attributes on characters (no DB migration needed).

To add your own class: copy one below, rename it, change `base_stats`,
`skill_list`, and register it in CLASS_REGISTRY.
See docs/BUILDING.md section 4 and official docs `Components/Typeclasses.html`.
"""

from evennia.typeclasses.attributes import AttributeProperty


class ClassMixin:
    """
    Mixin giving class traits to any entity (usually a Character).
    """

    class_name = AttributeProperty("None")
    base_stats = AttributeProperty({"strength": 10, "dexterity": 10})
    skill_list = AttributeProperty([])
    weapon_pref = AttributeProperty([])
    hp_base = AttributeProperty(20)

    def apply_class(self, character):
        """
        Apply this class's base stats and skills to the given character.
        """
        character.attributes.add("class", self.class_name, category="class")
        character.attributes.add("skills", list(self.skill_list), category="skills")
        character.attributes.add("weapon_pref", list(self.weapon_pref), category="class")
        character.attributes.add("hp", self.hp_base, category="combat")


# ---------------------------------------------------------------------------
# Concrete class templates - copy/edit these to make your own classes
# ---------------------------------------------------------------------------


class Warrior(ClassMixin):
    """Fighter class: high HP, strength-based, melee weapons."""
    class_name = "Warrior"
    base_stats = {"strength": 14, "dexterity": 8, "constitution": 12}
    skill_list = ["Power Attack", "Shield Block", "Taunt"]
    weapon_pref = ["Sword", "Axe", "Mace"]
    hp_base = 30


class Mage(ClassMixin):
    """Spellcaster class: high intelligence, staff/dagger weapons."""
    class_name = "Mage"
    base_stats = {"strength": 6, "dexterity": 12, "intelligence": 15}
    skill_list = ["Fireball", "Mana Shield"]
    weapon_pref = ["Staff", "Dagger"]
    hp_base = 15


class Thief(ClassMixin):
    """Rogue class: high dexterity/luck, light weapons."""
    class_name = "Thief"
    base_stats = {"strength": 8, "dexterity": 14, "luck": 10}
    skill_list = ["Stealth", "Pickpocket", "Backstab"]
    weapon_pref = ["Dagger", "Shortbow"]
    hp_base = 20


class Ranger(ClassMixin):
    """Archery/hybrid class: bows and scouting skills."""
    class_name = "Ranger"
    base_stats = {"strength": 10, "dexterity": 13, "perception": 12}
    skill_list = ["Track", "Aimed Shot"]
    weapon_pref = ["Shortbow", "Longbow", "Dagger"]
    hp_base = 22


# ---------------------------------------------------------------------------
# Registry: lookup table used by character creation / spawner
# ---------------------------------------------------------------------------

CLASS_REGISTRY = {
    "Warrior": Warrior,
    "Mage": Mage,
    "Thief": Thief,
    "Ranger": Ranger,
}


def get_class(name):
    """Return the class template for a given name, or None."""
    return CLASS_REGISTRY.get(name)