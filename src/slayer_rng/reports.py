"""Text tables for the calculator's results."""

from .core.models import MeterDrop
from .core.probability import expected_kills, selected_survival_curve
from .core.setup import MeterSetup
from .core.strategy import search_activate_point, search_deselect_point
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


def _best_meter_use(
    drop: MeterDrop, exp_per_kill: float, base_multiplier: float, max_multiplier: float
) -> tuple[float, str]:
    """Return (expected kills, label) for the fastest way to use the meter."""
    curve_inputs = (drop.chance, drop.required_exp, exp_per_kill, base_multiplier, max_multiplier)
    always_kills = expected_kills(selected_survival_curve(*curve_inputs))
    deselect = search_deselect_point(*curve_inputs)
    activate = search_activate_point(*curve_inputs)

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
        kills, label = _best_meter_use(drop, exp, base_multiplier, max_multiplier)
        value = drop_value(drop, prices)
        cpe = coins_per_exp(value, kills, exp)
        gain = cpe * exp - value * min(1.0, drop.chance(1.0))
        rows.append([drop.name, f"{cpe:,.2f}", f"{cpe * exp:,.2f}", f"{gain:,.2f}", label])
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
