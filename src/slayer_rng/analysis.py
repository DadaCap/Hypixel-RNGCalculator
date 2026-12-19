from __future__ import annotations

from typing import Dict, List, Tuple

from .core.models import SlayerType
from .core.probability import expected_kills_from_survival, survival_curve_selected
from .core.strategy import search_activate_point, search_deselect_point
from .data.items import ITEM_DATA
from .services.prices import get_prices, price_for
from .tables import require_tabulate, tabulate

_EPSILON = 1e-9


def raw_meter_value(sType: SlayerType) -> Dict[str, float]:
    prices = get_prices()
    result: Dict[str, float] = {}
    for item in ITEM_DATA[sType]:
        price = price_for(item, prices)
        result[item.skyblock_id] = (item.amount * price) / item.required_exp
    return result


def estimated_value_if_selected_always(
    sType: SlayerType,
    exp_per: int = 500,
    base_multiplier: float = 1.0,
    max_multiplier: float = 3.0,
) -> Dict[str, Tuple[float, float]]:
    prices = get_prices()
    result: Dict[str, Tuple[float, float]] = {}
    for item in ITEM_DATA[sType]:
        price = price_for(item, prices)
        S, _K = survival_curve_selected(item.base_chance, item.required_exp, exp_per, base_multiplier, max_multiplier)
        expected_kills = expected_kills_from_survival(S)
        expected_exp = expected_kills * exp_per
        coins_per_exp = (item.amount * price) / expected_exp if expected_exp > 0 else 0.0
        result[item.skyblock_id] = (coins_per_exp, expected_kills)
    return result


def estimated_value_if_selected_to(
    sType: SlayerType,
    tier: int,
    base_multiplier: float = 1.0,
    max_multiplier: float = 3.0,
) -> Dict[str, Tuple[float, float, float]]:
    exp_per = 500
    prices = get_prices()
    result: Dict[str, Tuple[float, float, float]] = {}

    for item in ITEM_DATA[sType]:
        price = price_for(item, prices)
        amount = item.amount_by_tier.get(tier, item.amount)

        best_expected_kills, best_m, _K = search_deselect_point(item, exp_per, base_multiplier, max_multiplier)

        expected_exp = best_expected_kills * exp_per
        coins_per_exp = (amount * price) / expected_exp if expected_exp > 0 else 0.0
        exp_at_deselect = min(item.required_exp, best_m * exp_per)
        result[item.skyblock_id] = (coins_per_exp, best_expected_kills, exp_at_deselect)

    return result


def estimated_value_if_selected_from(
    sType: SlayerType,
    exp_per: int = 500,
    base_multiplier: float = 1.0,
    max_multiplier: float = 3.0,
) -> Dict[str, Tuple[float, float]]:
    prices = get_prices()
    result: Dict[str, Tuple[float, float]] = {}

    for item in ITEM_DATA[sType]:
        price = price_for(item, prices)
        best_expected_kills, _best_j, _K = search_activate_point(item, exp_per, base_multiplier, max_multiplier)

        expected_exp = best_expected_kills * exp_per
        coins_per_exp = (item.amount * price) / expected_exp if expected_exp > 0 else 0.0
        result[item.skyblock_id] = (coins_per_exp, best_expected_kills)

    return result


def compare_meter_strategies(
    sType: SlayerType,
    exp_per: int = 500,
    base_multiplier: float = 1.0,
    max_multiplier: float = 3.0,
    tablefmt: str = "grid",
) -> str:
    require_tabulate("compare_meter_strategies")

    prices = get_prices()
    rows: List[List[str]] = []
    cpe_values: List[float] = []

    for item in ITEM_DATA[sType]:
        price = price_for(item, prices)

        E_always = expected_kills_from_survival(
            survival_curve_selected(item.base_chance, item.required_exp, exp_per, base_multiplier, max_multiplier)[0]
        )
        E_to, best_m, K = search_deselect_point(item, exp_per, base_multiplier, max_multiplier)
        E_from, best_j, _K2 = search_activate_point(item, exp_per, base_multiplier, max_multiplier)

        if E_to <= E_from + _EPSILON and E_to <= E_always + _EPSILON:
            best_expected_kills = E_to
            if best_m >= K - _EPSILON:
                meter_label = "Always"
            elif best_m <= _EPSILON:
                meter_label = "Never"
            else:
                meter_label = f"Up to {best_m * exp_per:,.0f} Exp"
        elif E_from <= E_always + _EPSILON:
            best_expected_kills = E_from
            if best_j <= _EPSILON:
                meter_label = "Always"
            elif best_j >= K - 1 - _EPSILON:
                meter_label = "Never"
            else:
                meter_label = f"From {best_j * exp_per:,.0f} Exp"
        else:
            best_expected_kills = E_always
            meter_label = "Always"

        expected_exp = best_expected_kills * exp_per
        cpe = (item.amount * price) / expected_exp if expected_exp > 0 else 0.0
        cpb = cpe * exp_per

        rows.append([item.name, f"{cpe:,.2f}", f"{cpb:,.2f}", meter_label])
        cpe_values.append(cpe)

    if rows:
        best_idx = max(range(len(rows)), key=lambda i: cpe_values[i])
        best_name = ITEM_DATA[sType][best_idx].name
        rows.append(["BEST", "", "", f": {best_name}"])

    return tabulate(rows, headers=["Item", "CPE", "CPB", "Meter"], tablefmt=tablefmt)
