"""Coin value of selecting each item on the RNG meter."""

from ..core.models import HIGHEST_TIER, SLAYER_EXP_BY_TIER, SlayerType
from ..core.probability import expected_kills, magic_find_chance, selected_survival_curve
from ..core.strategy import search_activate_point, search_deselect_point
from ..data.items import items_for_tier
from .prices import get_prices, price_for


def coins_per_exp(value: float, kills: float, exp_per_kill: float) -> float:
    exp = kills * exp_per_kill
    return value / exp if exp > 0 else 0.0


def raw_meter_value(slayer: SlayerType, tier: int = HIGHEST_TIER) -> dict[str, float]:
    """Return coins per meter EXP by item id, counting only the guaranteed drop."""
    prices = get_prices()
    return {
        item.skyblock_id: item.amount(tier) * price_for(item, prices) / item.required_exp
        for item in items_for_tier(slayer, tier)
    }


def estimated_value_if_selected_always(
    slayer: SlayerType,
    exp_per_kill: float | None = None,
    base_multiplier: float = 1.0,
    max_multiplier: float = 3.0,
    *,
    tier: int = HIGHEST_TIER,
    magic_find: float = 0,
) -> dict[str, tuple[float, float]]:
    """Return (coins per EXP, expected kills) by item id when the item stays selected.

    ``exp_per_kill`` defaults to the tier's Slayer EXP.
    """
    items = items_for_tier(slayer, tier)
    if exp_per_kill is None:
        exp_per_kill = SLAYER_EXP_BY_TIER[tier]
    prices = get_prices()
    result = {}
    for item in items:
        chance = magic_find_chance(item.base_chance(tier), magic_find)
        kills = expected_kills(
            selected_survival_curve(chance, item.required_exp, exp_per_kill, base_multiplier, max_multiplier)
        )
        value = item.amount(tier) * price_for(item, prices)
        result[item.skyblock_id] = (coins_per_exp(value, kills, exp_per_kill), kills)
    return result


def estimated_value_if_selected_to(
    slayer: SlayerType,
    tier: int = HIGHEST_TIER,
    base_multiplier: float = 1.0,
    max_multiplier: float = 3.0,
    *,
    magic_find: float = 0,
) -> dict[str, tuple[float, float, float]]:
    """Return (coins per EXP, expected kills, EXP at which to deselect) by item id."""
    items = items_for_tier(slayer, tier)
    exp_per_kill = SLAYER_EXP_BY_TIER[tier]
    prices = get_prices()
    result = {}
    for item in items:
        chance = magic_find_chance(item.base_chance(tier), magic_find)
        best = search_deselect_point(chance, item.required_exp, exp_per_kill, base_multiplier, max_multiplier)
        value = item.amount(tier) * price_for(item, prices)
        result[item.skyblock_id] = (
            coins_per_exp(value, best.expected_kills, exp_per_kill),
            best.expected_kills,
            min(item.required_exp, best.switch_kill * exp_per_kill),
        )
    return result


def estimated_value_if_selected_from(
    slayer: SlayerType,
    exp_per_kill: float | None = None,
    base_multiplier: float = 1.0,
    max_multiplier: float = 3.0,
    *,
    tier: int = HIGHEST_TIER,
    magic_find: float = 0,
) -> dict[str, tuple[float, float]]:
    """Return (coins per EXP, expected kills) by item id when selected at the best moment.

    ``exp_per_kill`` defaults to the tier's Slayer EXP.
    """
    items = items_for_tier(slayer, tier)
    if exp_per_kill is None:
        exp_per_kill = SLAYER_EXP_BY_TIER[tier]
    prices = get_prices()
    result = {}
    for item in items:
        chance = magic_find_chance(item.base_chance(tier), magic_find)
        kills = search_activate_point(
            chance, item.required_exp, exp_per_kill, base_multiplier, max_multiplier
        ).expected_kills
        value = item.amount(tier) * price_for(item, prices)
        result[item.skyblock_id] = (coins_per_exp(value, kills, exp_per_kill), kills)
    return result
