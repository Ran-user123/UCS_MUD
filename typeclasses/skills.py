"""
Skill mechanics template

This module contains *skill mechanics* for the templated base game.
Skills are learned abilities stored as attributes on characters.
Commands that require skills gate their use with locks or func checks
(docs: Components/Locks.html, Components/Permissions.html).

To add your own skill: copy one below, rename it, adjust effects.
See docs/BUILDING.md section 7.
"""

from evennia.typeclasses.attributes import AttributeProperty


class SkillMixin:
    """
    Mixin giving learned-skill behavior to a character.
    """

    learned_skills = AttributeProperty([], category="skills")

    def learn_skill(self, skill_name):
        """Add a skill to the character's learned skills."""
        skills = list(self.learned_skills)
        if skill_name not in skills:
            skills.append(skill_name)
            self.attributes.add("skills", skills, category="skills")
            self.msg(f"You learn {skill_name}!")
            return True
        self.msg(f"You already know {skill_name}.")
        return False

    def knows_skill(self, skill_name):
        """Check whether the character knows a given skill."""
        return skill_name in self.learned_skills

    def skill_info(self):
        """Return all learned skills."""
        return list(self.learned_skills)


class PowerAttack(SkillMixin):
    """Combat skill: adds bonus damage to attacks."""
    skill_name = "Power Attack"
    damage_bonus = 2


class Fireball(SkillMixin):
    """Magic skill: costs mana, deals fire damage."""
    skill_name = "Fireball"
    mana_cost = 5
    damage = "2d6"


class Stealth(SkillMixin):
    """Utility skill: improves hiding chance."""
    skill_name = "Stealth"
    hide_bonus = 3


class ShieldBlock(SkillMixin):
    """Defense skill: reduces incoming damage."""
    skill_name = "Shield Block"
    block_bonus = 1


class Backstab(SkillMixin):
    """Offensive skill: bonus damage when attacking from stealth."""
    skill_name = "Backstab"
    damage_bonus = 4


# Registry of available skills (used by skill commands)
SKILL_REGISTRY = {
    "Power Attack": PowerAttack,
    "Fireball": Fireball,
    "Stealth": Stealth,
    "Shield Block": ShieldBlock,
    "Backstab": Backstab,
}


def get_skill(name):
    """Return the skill template for a given name, or None."""
    return SKILL_REGISTRY.get(name)