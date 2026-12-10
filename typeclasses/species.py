"""
Species templates

This module contains *species templates* for the templated base game.
A species is a set of traits applied to a character: stat modifiers,
natural resistances, and which classes the species may take.

Species are implemented as plain Python classes inheriting from
`SpeciesMixin`. No database migration is needed to add a new species -
Evennia's typeclass system stores species data as attributes on objects.

To add your own species: copy one of the classes below, rename it,
change `stat_mods`/`resists`, and register it in SPECIES_REGISTRY.
See docs/BUILDING.md section 3 and the official Evennia docs page
`Components/Typeclasses.html` and `Components/Attributes.html`.
"""

from evennia.typeclasses.attributes import AttributeProperty


class SpeciesMixin:
    """
    Mixin giving species traits to any entity (usually a Character).

    Attributes are stored persistently on the object via AttributeProperty,
    which gives sensible defaults to every instance automatically.
    """

    species_name = AttributeProperty("None")
    stat_mods = AttributeProperty({"strength": 0, "dexterity": 0, "intelligence": 0})
    resists = AttributeProperty([])
    weaknesses = AttributeProperty([])
    allowed_classes = AttributeProperty(["Warrior", "Mage", "Thief"])

    def apply_species(self, character):
        """
        Apply this species' stat modifiers to the given character's
        base stats (stored in the 'stats' attribute category).
        """
        stats = character.attributes.get("stats", category="base", default={})
        for stat, mod in self.stat_mods.items():
            stats[stat] = stats.get(stat, 10) + mod
            character.attributes.add("stats", stats, category="base")
        character.attributes.add("species", self.species_name, category="species")
        character.attributes.add("resists", list(self.resists), category="species")
        character.attributes.add("weaknesses", list(self.weaknesses), category="species")


# ---------------------------------------------------------------------------
# Concrete species templates - copy/edit these to make your own species
# ---------------------------------------------------------------------------


class Human(SpeciesMixin):
    """Baseline species: balanced stats, no special traits."""
    species_name = "Human"
    stat_mods = {"strength": 1, "dexterity": 1, "intelligence": 1}
    allowed_classes = ["Warrior", "Mage", "Thief"]


class Elf(SpeciesMixin):
    """Agile species: dexterity bonus, weakness to strength-based attacks."""
    species_name = "Elf"
    stat_mods = {"strength": -1, "dexterity": 2, "intelligence": 1}
    resists = ["magic"]
    weaknesses = ["physical"]
    allowed_classes = ["Mage", "Thief", "Ranger"]


class Dwarf(SpeciesMixin):
    """Sturdy species: strength and constitution bonus."""
    species_name = "Dwarf"
    stat_mods = {"strength": 2, "dexterity": -1}
    resists = ["poison"]
    allowed_classes = ["Warrior", "Cleric"]


class Orc(SpeciesMixin):
    """Brutal species: high strength, low intelligence."""
    species_name = "Orc"
    stat_mods = {"strength": 3, "intelligence": -2}
    weaknesses = ["magic"]
    allowed_classes = ["Warrior", "Shaman"]


# ---------------------------------------------------------------------------
# Registry: lookup table used by character creation / spawner
# ---------------------------------------------------------------------------

SPECIES_REGISTRY = {
    "Human": Human,
    "Elf": Elf,
    "Dwarf": Dwarf,
    "Orc": Orc,
}


def get_species(name):
    """Return the species class for a given name, or None."""
    return SPECIES_REGISTRY.get(name)