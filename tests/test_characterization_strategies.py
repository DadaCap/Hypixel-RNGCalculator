"""Snapshots of the calculator's outputs; refresh on purpose with --update-golden."""

import runpy
from dataclasses import asdict
from pathlib import Path

import pytest

MAIN = Path(__file__).resolve().parent.parent / "main.py"

SLAYERS = ["SPIDER", "WOLF"]
EXP_PER_KILL = [100, 500, 550, 1650]
MULTIPLIERS = [(1.0, 3.0), (2.0, 2.0), (0.0, 3.0), (3.0, 0.0), (1.0, 0.0), (0.0, 0.0)]
PLAN_BUDGETS = [0, 1_000, 3_277, 500_000, 10_000_000, 200_000_000]


@pytest.mark.parametrize("slayer_name", SLAYERS)
def test_item_data(slayer, golden, slayer_name):
    items = slayer.ITEM_DATA[slayer.SlayerType[slayer_name]]
    golden(f"items/{slayer_name}", [asdict(i) for i in items])


@pytest.mark.parametrize("slayer_name", SLAYERS)
def test_raw_meter_value(slayer, golden, slayer_name):
    golden(f"raw/{slayer_name}", slayer.raw_meter_value(slayer.SlayerType[slayer_name]))


@pytest.mark.parametrize("function", ["always", "from"])
@pytest.mark.parametrize("exp_per", EXP_PER_KILL)
@pytest.mark.parametrize("slayer_name", SLAYERS)
def test_estimates_by_exp(slayer, golden, slayer_name, exp_per, function):
    estimate = getattr(slayer, f"estimated_value_if_selected_{function}")
    golden(f"{function}/{slayer_name}/{exp_per}", estimate(slayer.SlayerType[slayer_name], exp_per))


@pytest.mark.parametrize("tier", [3, 4, 5])
@pytest.mark.parametrize("slayer_name", SLAYERS)
def test_estimates_selected_to(slayer, golden, slayer_name, tier):
    result = slayer.estimated_value_if_selected_to(slayer.SlayerType[slayer_name], tier)
    golden(f"to/{slayer_name}/{tier}", result)


@pytest.mark.parametrize("multipliers", MULTIPLIERS)
@pytest.mark.parametrize("function", ["always", "to", "from"])
def test_estimates_by_multiplier(slayer, golden, function, multipliers):
    estimate = getattr(slayer, f"estimated_value_if_selected_{function}")
    result = estimate(slayer.SlayerType.WOLF, 4 if function == "to" else 500, *multipliers)
    golden(f"multiplier/{function}/{multipliers}", result)


@pytest.mark.parametrize("exp_per", EXP_PER_KILL)
@pytest.mark.parametrize("slayer_name", SLAYERS)
def test_comparison_table(slayer, golden, slayer_name, exp_per):
    table = slayer.compare_meter_strategies(slayer.SlayerType[slayer_name], exp_per)
    golden(f"compare/{slayer_name}/{exp_per}", table)


@pytest.mark.parametrize("multipliers", MULTIPLIERS)
def test_comparison_table_multipliers_and_format(slayer, golden, multipliers):
    table = slayer.compare_meter_strategies(slayer.SlayerType.WOLF, 500, *multipliers, tablefmt="plain")
    golden(f"compare/plain/{multipliers}", table)


@pytest.mark.parametrize("budget", PLAN_BUDGETS)
@pytest.mark.parametrize("slayer_name", SLAYERS)
def test_selection_plan(slayer, golden, slayer_name, budget):
    plan = slayer.build_selection_plan(slayer.SlayerType[slayer_name], budget)
    golden(f"plan/{slayer_name}/{budget}", [asdict(step) for step in plan])
    golden(f"plan-table/{slayer_name}/{budget}", slayer.format_selection_plan(plan))


def test_main_script(slayer, golden, capsys):
    runpy.run_path(str(MAIN), run_name="__main__")
    golden("main", capsys.readouterr().out)


def test_public_api(slayer, golden):
    golden("public_api", sorted(slayer.__all__))
