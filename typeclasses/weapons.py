"""
Weapon templates

This module contains *weapon type templates* for the templated base game.
Weapon types are game objects (not characters) with attributes describing
their damage dice, weight, hand requirement, and class restrictions.

A *lock* enforces who may wield a weapon (see docs/BUILDING.md section 5
and official docs `Components/Locks.html`).

To add your own weapon type: copy one below, rename it, change attributes.
Individual weapon instances (e.g. "Rusty Sword") are better created via
prototypes + spawner rather than new classes - see game/prototypes.py.
"""

from evennia.typeclasses.attributes import AttributeProperty


class WeaponTemplate:
    """
    Base class for all weapon types. Stores weapon data as attributes
    and sets up a wield lock based on class requirements.
    """

    weapon_name = AttributeProperty("Unknown weapon")
    damage_dice = AttributeProperty("1d4")
    weight = AttributeProperty(1)
    hands = AttributeProperty(1)          # how many hands the weapon takes
    class_req = AttributeProperty(None)   # None = any class may wield
    speed = AttributeProperty(10)         # initiative cost in combat rounds

    def setup_wield_lock(self):
        """
        Add a lock so only characters of the required class may wield this
        weapon. Uses Evennia's lock system (docs: Components/Locks.html).
        """
        if self.class_req:
            self.locks.add(f"wield(): charclass({self.class_req})")
        else:
            self.locks.add("wield(): everyone")

    def wield_info(self):
        """Return a description of this weapon's stats."""
        return {
            "name": self.weapon_name,
            "damage": self.damage_dice,
            "weight": self.weight,
            "hands": self.hands,
            "class_req": self.class_req or "any",
        }


class Sword(WeaponTemplate):
    """Standard one-handed melee weapon."""
    weapon_name = "Sword"
    damage_dice = "1d8"
    weight = 3
    hands = 1
    class_req = None


class Axe(WeaponTemplate):
    """Heavy one-handed melee weapon."""
    weapon_name = "Axe"
    damage_dice = "1d10"
    weight = 4
    hands = 1
    class_req = None


class Mace(WeaponTemplate):
    """Blunt weapon, good against armored enemies."""
    weapon_name = "Mace"
    damage_dice = "1d6"
    weight = 5
    hands = 1
    class_req = None


class Staff(WeaponTemplate):
    """Magical focus weapon."""
    weapon_name = "Staff"
    damage_dice = "1d4"
    weight = 2
    hands = 1
    class_req = "Mage"


class Dagger(WeaponTemplate):
    """Light one-handed weapon, good for thieves."""
    weapon_name = "Dagger"
    damage_dice = "1d4"
    weight = 1
    hands = 1
    class_req = None


class Shortbow(WeaponTemplate):
    """One-handed ranged weapon."""
    weapon_name = "Shortbow"
    damage_dice = "1d6"
    weight = 3
    hands = 2
    class_req = None


class Longbow(WeaponTemplate):
    """Two-handed ranged weapon, Ranger-only."""
    weapon_name = "Longbow"
    damage_dice = "1d10"
    weight = 4
    hands = 2
    class_req = "Ranger"


# ---------------------------------------------------------------------------
# Registry: lookup table used by spawner / builders
# ---------------------------------------------------------------------------

WEAPON_REGISTRY = {
    "Sword": Sword,
    "Axe": Axe,
    "Mace": Mace,
    "Staff": Staff,
    "Dagger": Dagger,
    "Shortbow": Shortbow,
    "Longbow": Longbow,
}


def get_weapon(name):
    """Return the weapon template for a given name, or None."""
    return WEAPON_REGISTRY.get(name)