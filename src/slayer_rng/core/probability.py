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


def magic_find_chance(base_chance: float, magic_find: float) -> float:
    """Drop chance of an unselected item, before capping at 100%."""
    if not magic_find >= 0:
        raise ValueError(f"magic_find must be 0 or more, got {magic_find}")
    return base_chance * (1 + magic_find / 100)


def selected_drop_chance(fill: float, chance: float, base_multiplier: float, max_multiplier: float) -> float:
    """Chance that the selected item drops on one kill; a full meter guarantees it.

    ``chance`` already includes Magic Find. Unconfirmed: the wiki marks the formula that combines
    Magic Find with the meter bonus as "Confirm".
    """
    if fill >= 1.0:
        return 1.0
    return min(1.0, chance * meter_multiplier(fill, base_multiplier, max_multiplier))


def selected_survival_curve(
    chance: float, required_exp: float, exp_per_kill: float, base_multiplier: float, max_multiplier: float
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
