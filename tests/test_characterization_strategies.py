"""Snapshots of the calculator's outputs; refresh on purpose with --update-golden."""

import runpy
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

MAIN = Path(__file__).resolve().parent.parent / "main.py"

SLAYERS = ["SPIDER", "WOLF"]
SETUPS = {
    "tier3": {"tier": 3},
    "tier4": {"tier": 4},
    "tier4-completed5": {"tier": 4, "highest_tier": 5},
    "tier5": {"tier": 5},
    "tier5-pity10": {"tier": 5, "pity_level": 10},
    "tier5-all": {"tier": 5, "pity_level": 7, "fortune_level": 9, "magic_find": 200},
}
MULTIPLIERS = [(1.0, 3.0), (2.0, 2.0), (0.0, 3.0), (3.0, 0.0), (1.0, 0.0), (0.0, 0.0)]
PLAN_BUDGETS = [0, 1_000, 3_277, 500_000, 10_000_000, 200_000_000]


def make_setup(slayer, slayer_name, options):
    return slayer.SlayerSetup(slayer.SlayerType[slayer_name], **options)


@pytest.mark.parametrize("slayer_name", SLAYERS)
def test_item_data(slayer, golden, slayer_name):
    items = slayer.ITEM_DATA[slayer.SlayerType[slayer_name]]
    golden(f"items/{slayer_name}", [asdict(i) for i in items])


@pytest.mark.parametrize("function", ["always", "to", "from"])
@pytest.mark.parametrize("name", SETUPS)
@pytest.mark.parametrize("slayer_name", SLAYERS)
def test_estimates_by_setup(slayer, golden, slayer_name, name, function):
    estimate = getattr(slayer, f"estimated_value_if_selected_{function}")
    golden(f"{function}/{slayer_name}/{name}", estimate(make_setup(slayer, slayer_name, SETUPS[name])))


@pytest.mark.parametrize("name", SETUPS)
@pytest.mark.parametrize("slayer_name", SLAYERS)
def test_raw_meter_value(slayer, golden, slayer_name, name):
    golden(f"raw/{slayer_name}/{name}", slayer.raw_meter_value(make_setup(slayer, slayer_name, SETUPS[name])))


@pytest.mark.parametrize("multipliers", MULTIPLIERS)
@pytest.mark.parametrize("function", ["always", "to", "from"])
def test_estimates_by_multiplier(slayer, golden, function, multipliers):
    estimate = getattr(slayer, f"estimated_value_if_selected_{function}")
    result = estimate(make_setup(slayer, "WOLF", SETUPS["tier4"]), *multipliers)
    golden(f"multiplier/{function}/{multipliers}", result)


@pytest.mark.parametrize("name", SETUPS)
@pytest.mark.parametrize("slayer_name", SLAYERS)
def test_comparison_table(slayer, golden, slayer_name, name):
    table = slayer.compare_meter_strategies(make_setup(slayer, slayer_name, SETUPS[name]))
    golden(f"compare/{slayer_name}/{name}", table)


@pytest.mark.parametrize("multipliers", MULTIPLIERS)
def test_comparison_table_multipliers_and_format(slayer, golden, multipliers):
    setup = make_setup(slayer, "WOLF", SETUPS["tier4"])
    golden(f"compare/plain/{multipliers}", slayer.compare_meter_strategies(setup, *multipliers, tablefmt="plain"))


@pytest.mark.parametrize("budget", PLAN_BUDGETS)
@pytest.mark.parametrize("name", ["tier4", "tier5"])
@pytest.mark.parametrize("slayer_name", SLAYERS)
def test_selection_plan(slayer, golden, slayer_name, name, budget):
    plan = slayer.build_selection_plan(make_setup(slayer, slayer_name, SETUPS[name]), budget)
    golden(f"plan/{slayer_name}/{name}/{budget}", [asdict(step) for step in plan])
    golden(f"plan-table/{slayer_name}/{name}/{budget}", slayer.format_selection_plan(plan))


def run_main(monkeypatch, *arguments):
    monkeypatch.setattr(sys, "argv", ["main.py", *arguments])
    runpy.run_path(str(MAIN), run_name="__main__")


@pytest.mark.parametrize(
    ("arguments", "slayer_name", "options"),
    [
        (["spider", "--tier", "5"], "SPIDER", {"tier": 5}),
        (
            "wolf --tier 4 --highest-tier 5 --magic-find 150.5 --pity-level 3 --fortune-level 2".split(),
            "WOLF",
            {"tier": 4, "highest_tier": 5, "magic_find": 150.5, "pity_level": 3, "fortune_level": 2},
        ),
    ],
)
def test_main_script_uses_its_arguments(slayer, monkeypatch, capsys, arguments, slayer_name, options):
    run_main(monkeypatch, *arguments)
    expected = slayer.compare_meter_strategies(make_setup(slayer, slayer_name, options))
    assert capsys.readouterr().out == expected + "\n"


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        (["spider"], "required: --tier"),
        (["spider", "--tier", "2"], "tier must be one of"),
        (["spider", "--tier", "5", "--pity-level", "11"], "pity_level must be between 0 and 10"),
    ],
)
def test_main_script_rejects_bad_arguments(slayer, monkeypatch, capsys, arguments, message):
    with pytest.raises(SystemExit):
        run_main(monkeypatch, *arguments)
    assert message in capsys.readouterr().err


def answer_prompts(monkeypatch, *answers):
    """Answer each prompt in turn; like a closed terminal, raise EOFError when none are left."""
    remaining = list(answers)
    questions = []

    def fake_input(question):
        questions.append(question)
        if not remaining:
            raise EOFError
        return remaining.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)
    return questions


@pytest.mark.parametrize(
    ("answers", "slayer_name", "options"),
    [
        (["spider", "5", "", "", "", ""], "SPIDER", {"tier": 5}),
        (
            [" Wolf ", "4", "150.5", "3", "2", "5"],
            "WOLF",
            {"tier": 4, "highest_tier": 5, "magic_find": 150.5, "pity_level": 3, "fortune_level": 2},
        ),
        (
            ["zombie", "wolf", "", "2", "4", "-1", "abc", "10", "11", "1", "1.5", "2", "3", ""],
            "WOLF",
            {"tier": 4, "magic_find": 10, "pity_level": 1, "fortune_level": 2},
        ),
    ],
    ids=["defaults", "everything", "asks-again-after-bad-answers"],
)
def test_main_script_prompts_without_arguments(slayer, monkeypatch, capsys, answers, slayer_name, options):
    questions = answer_prompts(monkeypatch, *answers)
    run_main(monkeypatch)
    assert len(questions) == len(answers)
    assert len(set(questions)) == 6
    expected = slayer.compare_meter_strategies(make_setup(slayer, slayer_name, options))
    assert capsys.readouterr().out.endswith(expected + "\n")


def test_main_script_does_not_prompt_with_arguments(slayer, monkeypatch):
    questions = answer_prompts(monkeypatch)
    run_main(monkeypatch, "spider", "--tier", "5")
    assert questions == []


def test_main_script_stops_cleanly_when_prompts_are_cancelled(slayer, monkeypatch):
    answer_prompts(monkeypatch, "spider")
    with pytest.raises(SystemExit, match="Cancelled"):
        run_main(monkeypatch)


def test_public_api(slayer, golden):
    golden("public_api", sorted(slayer.__all__))
