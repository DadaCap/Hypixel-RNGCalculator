"""When to keep an item selected, to get the most drops in the long run.

Rules of the meter, from the wiki:
- a drop of the selected item resets the stored EXP, or only costs the required EXP when the meter is full;
- a drop of an item that is not selected leaves the stored EXP untouched.

So selecting an item raises its chance, but its drop then costs the EXP already stored.
"""

import math
from collections.abc import Callable
from typing import NamedTuple

from .probability import selected_drop_chance

# Ignores floating-point noise, so that ties keep the item selected.
_NOISE = 1e-12


class MeterUse(NamedTuple):
    kills_per_drop: float
    """Average over many drops."""
    deselect_exp: float
    """Stored EXP at which to deselect the item; the required EXP when it stays selected."""
    reselect_exp: float
    """Stored EXP at which to select it again."""


def best_meter_use(
    chance: Callable[[float], float],
    required_exp: float,
    exp_per_kill: float,
    base_multiplier: float,
    max_multiplier: float,
    always_selected: bool = False,
) -> MeterUse:
    """Find the stored EXP between which the item is better left unselected.

    Policy iteration on the number of kills stored in the meter, from 1 (just reset) to ``full``. The worth of a
    state is how many more drops it leads to than a meter that was just reset.
    """
    full = math.ceil(required_exp / exp_per_kill)
    if full <= 1:
        return MeterUse(1.0, required_exp, required_exp)
    # A full meter keeps this many kills of EXP more than a reset one.
    carried = full - required_exp / exp_per_kill
    unselected = min(1.0, chance(1.0))
    chances = [
        selected_drop_chance(kills * exp_per_kill / required_exp, chance, base_multiplier, max_multiplier)
        for kills in range(1, full)
    ]

    selected = [True] * (full - 1)
    drops_per_kill = _drops_per_kill(selected, chances, unselected, carried)
    while not always_selected:
        better = _improve(selected, chances, unselected, *drops_per_kill)
        improved = _drops_per_kill(better, chances, unselected, carried)
        if improved[0] <= drops_per_kill[0] * (1 + _NOISE):
            break
        selected, drops_per_kill = better, improved

    deselect = selected.index(False) + 1 if False in selected else full
    reselect = next((kills for kills in range(deselect, full) if selected[kills - 1]), full)
    return MeterUse(
        1 / drops_per_kill[0],
        min(required_exp, deselect * exp_per_kill),
        min(required_exp, reselect * exp_per_kill),
    )


def _drops_per_kill(
    selected: list[bool], chances: list[float], unselected: float, carried: float
) -> tuple[float, float]:
    """Return the drops per kill, and the worth of the EXP that a full meter carries over.

    The worth of each state is ``constant + per_rate * drops_per_kill + per_carry * carry_worth``. It is worked out
    from the full meter down to the reset one, whose worth is 0 by definition; that gives the two unknowns.
    """
    constant, per_rate, per_carry = second = 1.0, -1.0, 1.0
    for is_selected, chance in zip(reversed(selected), reversed(chances), strict=True):
        second = constant, per_rate, per_carry
        gained, kept = (chance, 1 - chance) if is_selected else (unselected, 1.0)
        constant, per_rate, per_carry = gained + kept * constant, kept * per_rate - 1, kept * per_carry
    share = carried / (1 - carried * second[2])
    rate = -(constant + per_carry * share * second[0]) / (per_rate + per_carry * share * second[1])
    return rate, share * (second[0] + second[1] * rate)


def _improve(
    selected: list[bool], chances: list[float], unselected: float, rate: float, carry_worth: float
) -> list[bool]:
    """Select the item wherever its better chance outweighs the stored EXP that a drop would cost."""
    better = []
    worth = 1 - rate + carry_worth
    for is_selected, chance in zip(reversed(selected), reversed(chances), strict=True):
        better.append(chance - unselected >= chance * worth - _NOISE)
        gained, kept = (chance, 1 - chance) if is_selected else (unselected, 1.0)
        worth = gained + kept * worth - rate
    return better[::-1]
