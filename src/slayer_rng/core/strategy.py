from __future__ import annotations

from typing import Tuple

from .models import SlayerItem
from .probability import expected_kills_from_survival, prefix_sums, survival_curve_selected


def search_deselect_point(
    item: SlayerItem, exp_per: int, base_multiplier: float, max_multiplier: float
) -> Tuple[float, int, int]:
    S_sel, K = survival_curve_selected(item.base_chance, item.required_exp, exp_per, base_multiplier, max_multiplier)
    PS = prefix_sums(S_sel)
    q = min(1.0, item.base_chance)

    best_m = K
    best_expected_kills = expected_kills_from_survival(S_sel)

    for m in range(0, K):
        M = K - 1 - m
        if M <= 0:
            tail = 0.0
        elif q <= 0:
            tail = float(M)
        else:
            tail = S_sel[m] * (1.0 - q) * (1.0 - (1.0 - q) ** M) / q
        expected_kills = PS[m] + tail
        if expected_kills < best_expected_kills * (1.0 - 1e-9):
            best_expected_kills = expected_kills
            best_m = m

    return best_expected_kills, best_m, K


def search_activate_point(
    item: SlayerItem, exp_per: int, base_multiplier: float, max_multiplier: float
) -> Tuple[float, int, int]:
    S_sel, K = survival_curve_selected(item.base_chance, item.required_exp, exp_per, base_multiplier, max_multiplier)
    PS = prefix_sums(S_sel)
    q = min(1.0, item.base_chance)

    best_j = 0
    best_expected_kills = expected_kills_from_survival(S_sel)

    for j in range(0, K):
        if S_sel[j] <= 0:
            continue
        if q <= 0:
            unselected_part = float(j)
        else:
            unselected_part = (1.0 - (1.0 - q) ** (j + 1)) / q
        selected_part = ((1.0 - q) ** j) / S_sel[j] * (PS[K - 1] - PS[j])
        expected_kills = unselected_part + selected_part
        if expected_kills < best_expected_kills * (1.0 - 1e-9):
            best_expected_kills = expected_kills
            best_j = j

    return best_expected_kills, best_j, K
