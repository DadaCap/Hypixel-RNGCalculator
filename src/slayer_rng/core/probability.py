"""Drop chances while the RNG meter fills.

A survival curve lists, for each kill count, the chance that the item has not dropped yet.
"""

import math


def kills_to_fill(required_exp: float, exp_per_kill: float) -> int:
    return max(1, math.ceil(required_exp / exp_per_kill))


def fill_before_kill(kill: int, exp_per_kill: float, required_exp: float) -> float:
    return min(1.0, ((kill - 1) * exp_per_kill) / required_exp)


def meter_multiplier(fill: float, base_multiplier: float, max_multiplier: float) -> float:
    return base_multiplier + (max_multiplier - base_multiplier) * fill


def selected_drop_chance(fill: float, base_chance: float, base_multiplier: float, max_multiplier: float) -> float:
    """Chance that the selected item drops on one kill; a full meter guarantees it."""
    if fill >= 1.0:
        return 1.0
    return min(1.0, base_chance * meter_multiplier(fill, base_multiplier, max_multiplier))


def selected_survival_curve(
    base_chance: float, required_exp: float, exp_per_kill: float, base_multiplier: float, max_multiplier: float
) -> list[float]:
    """Survival curve of an always selected item, ending at its guaranteed kill."""
    survival = [1.0]
    for kill in range(1, guaranteed_kill(required_exp, exp_per_kill) + 1):
        fill = fill_before_kill(kill, exp_per_kill, required_exp)
        chance = selected_drop_chance(fill, base_chance, base_multiplier, max_multiplier)
        survival.append(survival[-1] * (1.0 - chance))
    return survival


def guaranteed_kill(required_exp: float, exp_per_kill: float) -> int:
    """The kill after the one that fills the meter."""
    return kills_to_fill(required_exp, exp_per_kill) + 1


def expected_kills(survival: list[float]) -> float:
    return sum(survival[:-1])
