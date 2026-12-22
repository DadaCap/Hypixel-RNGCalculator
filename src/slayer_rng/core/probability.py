"""Drop chances while the RNG meter fills.

A "kill" stands for any action that fills the meter: a boss, a dungeon run, a corpse...
A chance function gives the drop chance per kill for a given meter multiplier.
"""

from collections.abc import Callable


def meter_multiplier(fill: float, base_multiplier: float, max_multiplier: float) -> float:
    return base_multiplier + (max_multiplier - base_multiplier) * fill


def magic_find_chance(base_chance: float, magic_find: float) -> float:
    """Drop chance of an unselected item, before capping at 100%."""
    return base_chance * (1 + magic_find / 100)


def proportional_chance(chance: float) -> Callable[[float], float]:
    """Chance of a drop with its own odds, which the meter multiplies."""
    return lambda multiplier: chance * multiplier


def weighted_rolls_chance(weight: float, total_weight: float, rolls: float) -> Callable[[float], float]:
    """Chance to get the item at least once in several loot table rolls; the meter multiplies its weight.

    ``rolls`` may be an average. Extra copies from the same action are not counted.
    """

    def chance(multiplier: float) -> float:
        roll_chance = multiplier * weight / (total_weight + (multiplier - 1) * weight)
        return 1 - (1 - roll_chance) ** rolls

    return chance


def selected_drop_chance(
    fill: float, chance: Callable[[float], float], base_multiplier: float, max_multiplier: float
) -> float:
    """Chance that the selected item drops on one kill; a full meter guarantees it."""
    if fill >= 1.0:
        return 1.0
    return min(1.0, chance(meter_multiplier(fill, base_multiplier, max_multiplier)))
