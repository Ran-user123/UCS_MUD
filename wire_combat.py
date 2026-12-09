import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'server.conf.settings')
import django
django.setup()
import evennia
evennia._init()
from evennia.utils import search
from commands.attack import AttackCmdSet
from world.combat import combat_handler, get_max_hp

def wire():
    for name in ('Dungeon Guard', 'Dungeon Master'):
        objs = search.search_object(name)
        if objs:
            npc = objs[0]
            npc.attributes.batch_add(('armor', 2), ('hp', 25), ('class', 'Warrior'), ('species', 'Human'))
            npc.msg_handlers.add('attack', combat_handler)
            print('Wired %s with combat handler.' % npc.key)
        else:
            print('%s not found.' % name)
    heroes = search.search_object('Hero')
    if heroes:
        hero = heroes[0]
        hero.attributes.batch_add(('armor', 3), ('class', 'Warrior'), ('species', 'Dwarf'))
        hero.attributes.add('hp', get_max_hp(hero))
        hero.cmdset.add(AttackCmdSet, permanent=True)
        print('Wired Hero: armor=3, Warrior/Dwarf, hp=%d, AttackCmdSet added.' % hero.attributes.get('hp'))
    else:
        print('Hero not found.')

if __name__ == '__main__':
    wire()
