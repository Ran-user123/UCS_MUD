from evennia import Command, CmdSet
from evennia import search_object

VALID_DAMAGE_TYPES = ('physical', 'fire', 'poison', 'magic')


class AttackCommand(Command):
    key = 'attack'
    aliases = 'kill,fight'

    def func(self):
        caller = self.caller
        args = self.args.strip()
        if not args:
            caller.msg('Usage: attack <target> [physical|fire|poison|magic]')
            return
        parts = args.split()
        target_name = parts[0]
        damage_type = 'physical'
        if len(parts) > 1 and parts[1].lower() in VALID_DAMAGE_TYPES:
            damage_type = parts[1].lower()
        targets = search_object(target_name)
        if not targets:
            caller.msg("Could not find '%s'." % target_name)
            return
        target = targets[0]
        if target.location != caller.location:
            caller.msg('%s is not here.' % target.key)
            return
        from world.combat import combat_handler
        combat_handler(target, attacker=caller, target=target, damage_type=damage_type)


class AttackCmdSet(CmdSet):
    key = 'AttackCmdSet'

    def at_cmdset_creation(self):
        self.add(AttackCommand)
