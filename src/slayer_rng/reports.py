"""Text tables for the calculator's results."""

from .core.models import MeterDrop
from .core.setup import MeterSetup
from .core.strategy import MeterUse, best_meter_use
from .services.planner import SelectionStep
from .services.prices import get_prices
from .services.valuation import coins_per_exp, drop_value

try:
    from tabulate import tabulate
except ImportError:
    tabulate = None  # type: ignore[assignment]

_EPSILON = 1e-9


def _require_tabulate(caller_name: str) -> None:
    if tabulate is None:
        raise ImportError(f"{caller_name}() requires the 'tabulate' package. Install it with: pip install tabulate")


def _label(use: MeterUse, drop: MeterDrop, exp_per_kill: float) -> str:
    if use.deselect_exp == drop.required_exp:
        return "Always"
    again = "when full" if use.reselect_exp == drop.required_exp else f"from {use.reselect_exp:,.0f} Exp"
    if use.deselect_exp <= exp_per_kill:
        return again.capitalize()
    return f"Up to {use.deselect_exp:,.0f} Exp, then {again}"


def compare_meter_strategies(
    setup: MeterSetup,
    base_multiplier: float = 1.0,
    max_multiplier: float = 3.0,
    tablefmt: str = "grid",
) -> str:
    """Return a table of coins per EXP (CPE), coins per action, and the best meter use.

    The second header is CP plus the first letter of the action, such as CPB for a boss or CPR for a run.
    Gain is the part of it that the meter adds to the drops you would get without selecting the item; BEST has the most.
    """
    _require_tabulate("compare_meter_strategies")

    prices = get_prices()
    rows = []
    gain_by_name = {}
    exp = setup.exp_per_action
    for drop in setup.drops():
        use = best_meter_use(drop.chance, drop.required_exp, exp, base_multiplier, max_multiplier)
        value = drop_value(drop, prices)
        cpe = coins_per_exp(value, use.kills_per_drop, exp)
        gain = cpe * exp - value * min(1.0, drop.chance(1.0))
        rows.append([drop.name, f"{cpe:,.2f}", f"{cpe * exp:,.2f}", f"{gain:,.2f}", _label(use, drop, exp)])
        gain_by_name[drop.name] = gain

    rows.append(["BEST", "", "", "", f": {max(gain_by_name, key=gain_by_name.__getitem__)}"])
    return tabulate(
        rows,
        headers=["Item", "CPE", f"CP{setup.action[0].upper()}", "Gain", "Meter"],
        tablefmt=tablefmt,
        disable_numparse=True,
        colalign=("left", "right", "right", "right", "left"),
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
