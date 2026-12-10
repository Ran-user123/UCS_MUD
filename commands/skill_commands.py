"""
Skill commands

These commands implement the templated skill mechanics from
typeclasses/skills.py.

Usage in game:
    learn <skillname>    - learn a skill
    skills               - list learned skills
"""

from evennia.commands.command import Command as BaseCommand


class CmdLearn(BaseCommand):
    """
    learn <skillname>

    Learn the named skill (must be in the skill registry).
    """

    key = "learn"
    locks = "cmd:all()"
    help_category = "Skills"

    def func(self):
        caller = self.caller
        args = self.args.strip()

        if not args:
            caller.msg("Usage: learn <skillname>")
            return

        from typeclasses.skills import get_skill
        skill = get_skill(args)
        if skill is None:
            caller.msg(f"Unknown skill '{args}'. Try: learn Power Attack, learn Fireball ...")
            return

        caller.learn_skill(args)


class CmdSkills(BaseCommand):
    """
    skills

    List all skills you have learned.
    """

    key = "skills"
    locks = "cmd:all()"
    help_category = "Skills"

    def func(self):
        caller = self.caller
        skills = caller.skill_info()
        if skills:
            caller.msg("Known skills: " + ", ".join(skills))
        else:
            caller.msg("You have not learned any skills yet.")