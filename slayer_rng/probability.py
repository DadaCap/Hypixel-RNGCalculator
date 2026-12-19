from __future__ import annotations

import math
from typing import List, Tuple


def kills_to_fill(required_exp: float, exp_per: int) -> int:
    return max(1, math.ceil(required_exp / exp_per))


def fill_before_kill(kill_index: int, exp_per: int, required_exp: float) -> float:
    return min(1.0, ((kill_index - 1) * exp_per) / required_exp)


def multiplier(fill: float, base_multiplier: float, max_multiplier: float) -> float:
    return base_multiplier + (max_multiplier - base_multiplier) * fill


def p_selected(fill: float, base_chance: float, base_multiplier: float, max_multiplier: float) -> float:
    if fill >= 1.0:
        return 1.0
    return min(1.0, base_chance * multiplier(fill, base_multiplier, max_multiplier))


def p_unselected(fill: float, base_chance: float) -> float:
    if fill >= 1.0:
        return 1.0
    return min(1.0, base_chance)


def survival_curve_selected(
    base_chance: float, required_exp: float, exp_per: int, base_multiplier: float, max_multiplier: float
) -> Tuple[List[float], int]:
    K = kills_to_fill(required_exp, exp_per) + 1
    S = [1.0] * (K + 1)
    for k in range(1, K + 1):
        fill = fill_before_kill(k, exp_per, required_exp)
        p = p_selected(fill, base_chance, base_multiplier, max_multiplier)
        S[k] = S[k - 1] * (1.0 - p)
    return S, K


def expected_kills_from_survival(S: List[float]) -> float:
    return sum(S[:-1])


def prefix_sums(S: List[float]) -> List[float]:
    PS = [0.0] * len(S)
    running = 0.0
    for k, s in enumerate(S):
        running += s
        PS[k] = running
    return PS
