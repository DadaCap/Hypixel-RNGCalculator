"""Drop chances while the RNG meter fills.

A "kill" stands for any action that fills the meter: a boss, a dungeon run, a corpse...
A chance function gives the drop chance per kill for a given meter multiplier.
A survival curve lists, for each kill count, the chance that the item has not dropped yet.
"""

import math
from collections.abc import Callable


def kills_to_fill(required_exp: float, exp_per_kill: float) -> int:
    return max(1, math.ceil(required_exp / exp_per_kill))


def fill_before_kill(kill: int, exp_per_kill: float, required_exp: float) -> float:
    return min(1.0, ((kill - 1) * exp_per_kill) / required_exp)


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


def selected_survival_curve(
    chance: Callable[[float], float],
    required_exp: float,
    exp_per_kill: float,
    base_multiplier: float,
    max_multiplier: float,
) -> list[float]:
    """Survival curve of an always selected item, ending at its guaranteed kill."""
    survival = [1.0]
    for kill in range(1, guaranteed_kill(required_exp, exp_per_kill) + 1):
        fill = fill_before_kill(kill, exp_per_kill, required_exp)
        kill_chance = selected_drop_chance(fill, chance, base_multiplier, max_multiplier)
        survival.append(survival[-1] * (1.0 - kill_chance))
    return survival


def guaranteed_kill(required_exp: float, exp_per_kill: float) -> int:
    """The kill after the one that fills the meter."""
    return kills_to_fill(required_exp, exp_per_kill) + 1


def expected_kills(survival: list[float]) -> float:
    return sum(survival[:-1])
