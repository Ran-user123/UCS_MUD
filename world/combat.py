import random

# Damage types with armour interactions
DAMAGE_TYPES = {
    'physical': {'base': (1, 6), 'armour_multiplier': 1.0},
    'fire':     {'base': (1, 4), 'armour_multiplier': 0.5},
    'poison':   {'base': (1, 3), 'armour_multiplier': 0.7},
    'magic':    {'base': (2, 8), 'armour_multiplier': 0.3},
}

# Class multipliers
CLASS_STATS = {
    'Warrior': {'hp': 30, 'damage_mult': 1.5, 'armor_eff': 1.2},
    'Mage':    {'hp': 20, 'damage_mult': 1.0, 'armor_eff': 0.8},
    'Rogue':   {'hp': 25, 'damage_mult': 1.2, 'armor_eff': 1.0},
}

# Species modifiers
SPECIES_STATS = {
    'Human':  {'hp_mult': 1.0, 'armor_bonus': 0},
    'Elf':    {'hp_mult': 1.1, 'armor_bonus': 1},
    'Dwarf':  {'hp_mult': 0.9, 'armor_bonus': 2},
    'Orc':    {'hp_mult': 1.2, 'armor_bonus': 1},
}


def roll_damage(damage_type='physical'):
    base = DAMAGE_TYPES[damage_type]['base']
    return random.randint(base[0], base[1])


def apply_armor(target, raw_damage, damage_type='physical'):
    """Apply armor reduction based on class effectiveness, species bonus and damage type."""
    armor = target.attributes.get('armor', 0)
    class_name = target.attributes.get('class', 'Warrior')
    species_name = target.attributes.get('species', 'Human')
    class_eff = CLASS_STATS.get(class_name, {}).get('armor_eff', 1.0)
    species_bonus = SPECIES_STATS.get(species_name, {}).get('armor_bonus', 0)
    effective_armor = int(armor * class_eff) + species_bonus
    type_mult = DAMAGE_TYPES[damage_type]['armour_multiplier']
    return max(1, int(raw_damage * type_mult) - effective_armor)


def get_max_hp(target):
    """Maximum HP based on class base hp and species multiplier."""
    class_name = target.attributes.get('class', 'Warrior')
    species_name = target.attributes.get('species', 'Human')
    base_hp = CLASS_STATS.get(class_name, {}).get('hp', 20)
    hp_mult = SPECIES_STATS.get(species_name, {}).get('hp_mult', 1.0)
    return int(base_hp * hp_mult)


def combat_handler(obj, *args, attacker=None, target=None, damage_type='physical', **kwargs):
    """Msg handler: roll damage, apply armor, update HP and send messages."""
    raw = roll_damage(damage_type)
    effective = apply_armor(target, raw, damage_type)
    current_hp = target.attributes.get('hp', get_max_hp(target))
    new_hp = current_hp - effective
    target.attributes.add('hp', new_hp)
    attacker.msg('You attack with %s damage!' % damage_type)
    target.msg('%s attacks you for %d %s damage! HP: %d/%d'
               % (attacker.key, effective, damage_type, new_hp, get_max_hp(target)))
    if new_hp <= 0:
        target.msg('%s collapses!' % target.key)
