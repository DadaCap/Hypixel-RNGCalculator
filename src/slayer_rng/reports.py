"""Text tables for the calculator's results."""

from .core.models import HIGHEST_TIER, SLAYER_EXP_BY_TIER, SlayerType
from .core.probability import expected_kills, magic_find_chance, selected_survival_curve
from .core.strategy import search_activate_point, search_deselect_point
from .data.items import items_for_tier
from .services.planner import SelectionStep
from .services.prices import get_prices, price_for
from .services.valuation import coins_per_exp

try:
    from tabulate import tabulate
except ImportError:
    tabulate = None  # type: ignore[assignment]

_EPSILON = 1e-9


def _require_tabulate(caller_name: str) -> None:
    if tabulate is None:
        raise ImportError(f"{caller_name}() requires the 'tabulate' package. Install it with: pip install tabulate")


def _best_meter_use(
    chance: float, required_exp: float, exp_per_kill: float, base_multiplier: float, max_multiplier: float
) -> tuple[float, str]:
    """Return (expected kills, label) for the fastest way to use the meter."""
    always_kills = expected_kills(
        selected_survival_curve(chance, required_exp, exp_per_kill, base_multiplier, max_multiplier)
    )
    deselect = search_deselect_point(chance, required_exp, exp_per_kill, base_multiplier, max_multiplier)
    activate = search_activate_point(chance, required_exp, exp_per_kill, base_multiplier, max_multiplier)

    if deselect.expected_kills <= min(activate.expected_kills, always_kills) + _EPSILON:
        if deselect.switch_kill == deselect.guaranteed_kill:
            label = "Always"
        elif deselect.switch_kill == 0:
            label = "Never"
        else:
            label = f"Up to {deselect.switch_kill * exp_per_kill:,.0f} Exp"
        return deselect.expected_kills, label

    if activate.expected_kills <= always_kills + _EPSILON:
        if activate.switch_kill == 0:
            label = "Always"
        elif activate.switch_kill == activate.guaranteed_kill - 1:
            label = "Never"
        else:
            label = f"From {activate.switch_kill * exp_per_kill:,.0f} Exp"
        return activate.expected_kills, label

    return always_kills, "Always"


def compare_meter_strategies(
    slayer: SlayerType,
    exp_per_kill: float | None = None,
    base_multiplier: float = 1.0,
    max_multiplier: float = 3.0,
    tablefmt: str = "grid",
    *,
    tier: int = HIGHEST_TIER,
    magic_find: float = 0,
) -> str:
    """Return a table of coins per EXP (CPE), coins per boss (CPB) and the best meter use.

    ``exp_per_kill`` defaults to the tier's Slayer EXP.
    """
    _require_tabulate("compare_meter_strategies")

    items = items_for_tier(slayer, tier)
    exp_per_kill = exp_per_kill or SLAYER_EXP_BY_TIER[tier]
    prices = get_prices()
    rows = []
    cpe_by_name = {}
    for item in items:
        chance = magic_find_chance(item.base_chance(tier), magic_find)
        kills, label = _best_meter_use(chance, item.required_exp, exp_per_kill, base_multiplier, max_multiplier)
        cpe = coins_per_exp(item.amount(tier) * price_for(item, prices), kills, exp_per_kill)
        rows.append([item.name, f"{cpe:,.2f}", f"{cpe * exp_per_kill:,.2f}", label])
        cpe_by_name[item.name] = cpe

    if rows:
        rows.append(["BEST", "", "", f": {max(cpe_by_name, key=cpe_by_name.__getitem__)}"])
    return tabulate(
        rows,
        headers=["Item", "CPE", "CPB", "Meter"],
        tablefmt=tablefmt,
        disable_numparse=True,
        colalign=("left", "right", "right", "left"),
    )


def format_selection_plan(plan: list[SelectionStep], tablefmt: str = "grid") -> str:
    """Return the selection plan as a table."""
    _require_tabulate("format_selection_plan")

    rows = [
        [
            number,
            step.name,
            f"{step.start_exp:,.0f} - {step.end_exp:,.0f}",
            "Guaranteed" if step.guaranteed else "Best use of leftover EXP",
        ]
        for number, step in enumerate(plan, start=1)
    ]
    return tabulate(rows, headers=["Step", "Select", "Meter EXP Range", "Outcome"], tablefmt=tablefmt)
