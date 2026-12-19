"""Search for the kill at which selecting or deselecting an item gives the fastest first drop."""

from collections.abc import Callable
from itertools import accumulate
from typing import NamedTuple

from .probability import expected_kills, selected_survival_curve

# Ignores floating-point noise, so that ties keep the item selected.
_MIN_IMPROVEMENT = 1.0 - 1e-9


class SwitchPoint(NamedTuple):
    expected_kills: float
    switch_kill: int
    guaranteed_kill: int


def search_deselect_point(
    chance: Callable[[float], float],
    required_exp: float,
    exp_per_kill: float,
    base_multiplier: float,
    max_multiplier: float,
) -> SwitchPoint:
    """Find how many kills to keep the item selected before deselecting it."""
    survival = selected_survival_curve(chance, required_exp, exp_per_kill, base_multiplier, max_multiplier)
    survival_sums = list(accumulate(survival))
    last_kill = len(survival) - 1
    unselected_chance = min(1.0, chance(1.0))

    best = SwitchPoint(expected_kills(survival), last_kill, last_kill)
    for selected_kills in range(last_kill):
        unselected_kills = last_kill - 1 - selected_kills
        if unselected_kills <= 0:
            tail = 0.0
        elif unselected_chance <= 0:
            tail = float(unselected_kills)
        else:
            tail = (
                survival[selected_kills]
                * (1.0 - unselected_chance)
                * (1.0 - (1.0 - unselected_chance) ** unselected_kills)
                / unselected_chance
            )
        kills = survival_sums[selected_kills] + tail
        if kills < best.expected_kills * _MIN_IMPROVEMENT:
            best = SwitchPoint(kills, selected_kills, last_kill)
    return best


def search_activate_point(
    chance: Callable[[float], float],
    required_exp: float,
    exp_per_kill: float,
    base_multiplier: float,
    max_multiplier: float,
) -> SwitchPoint:
    """Find how many kills to wait before selecting the item."""
    survival = selected_survival_curve(chance, required_exp, exp_per_kill, base_multiplier, max_multiplier)
    survival_sums = list(accumulate(survival))
    last_kill = len(survival) - 1
    unselected_chance = min(1.0, chance(1.0))

    best = SwitchPoint(expected_kills(survival), 0, last_kill)
    for unselected_kills in range(last_kill):
        if survival[unselected_kills] <= 0:
            continue
        if unselected_chance <= 0:
            unselected_part = float(unselected_kills)
        else:
            unselected_part = (1.0 - (1.0 - unselected_chance) ** (unselected_kills + 1)) / unselected_chance
        selected_part = (
            (1.0 - unselected_chance) ** unselected_kills
            / survival[unselected_kills]
            * (survival_sums[last_kill - 1] - survival_sums[unselected_kills])
        )
        kills = unselected_part + selected_part
        if kills < best.expected_kills * _MIN_IMPROVEMENT:
            best = SwitchPoint(kills, unselected_kills, last_kill)
    return best
