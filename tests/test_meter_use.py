"""The best use of the meter, checked against a simulation of its rules."""

import random

import pytest

from slayer_rng.core.probability import proportional_chance, weighted_rolls_chance
from slayer_rng.core.strategy import best_meter_use


def simulate(chance, required_exp, exp_per_kill, deselect_exp, reselect_exp, kills=300_000):
    """Average kills per drop when the item is not selected between two amounts of stored EXP."""
    rng = random.Random(1)
    stored = drops = 0
    for _ in range(kills):
        if stored >= required_exp:
            drops += 1
            stored -= required_exp
        elif stored < deselect_exp or stored >= reselect_exp:
            if rng.random() < chance(1 + 2 * stored / required_exp):
                drops += 1
                stored = 0
        elif rng.random() < chance(1):
            drops += 1
        stored += exp_per_kill
    return kills / drops


@pytest.mark.parametrize("always_selected", [False, True])
@pytest.mark.parametrize(
    ("chance", "required_exp", "exp_per_kill"),
    [
        (proportional_chance(0.01), 5_000, 500),
        (proportional_chance(0.02), 10_000, 550),
        (weighted_rolls_chance(500, 307_212, 17), 50_000, 1_000),
        (weighted_rolls_chance(10_000, 307_212, 17), 4_000, 1_100),
    ],
    ids=["exact-fill", "with-carry-over", "nucleus-fossil", "common"],
)
def test_kills_per_drop_match_a_simulation(chance, required_exp, exp_per_kill, always_selected):
    use = best_meter_use(chance, required_exp, exp_per_kill, 1, 3, always_selected)
    simulated = simulate(chance, required_exp, exp_per_kill, use.deselect_exp, use.reselect_exp)
    assert use.kills_per_drop == pytest.approx(simulated, rel=0.01)


@pytest.mark.parametrize("percent", [1, 5, 30])
def test_no_other_range_is_better(percent):
    chance = proportional_chance(percent / 100)
    use = best_meter_use(chance, 10_000, 1_000, 1, 3)
    assert use.reselect_exp == 10_000
    others = [simulate(chance, 10_000, 1_000, exp, 10_000) for exp in range(1_000, 11_000, 3_000)]
    assert all(use.kills_per_drop <= other * 1.01 for other in others)
    assert use.kills_per_drop <= best_meter_use(chance, 10_000, 1_000, 1, 3, always_selected=True).kills_per_drop


def test_rare_item_is_deselected_in_the_second_half():
    """A drop at half of the meter costs about half a drop, as much as the doubled chance gives."""
    use = best_meter_use(proportional_chance(1e-7), 100_000, 100, 1, 3)
    assert use.deselect_exp == pytest.approx(50_000, abs=200)
    # The meter alone gives a drop each time it fills.
    assert use.kills_per_drop == pytest.approx(1_000, rel=1e-3)


def test_likely_item_stays_selected():
    assert best_meter_use(proportional_chance(0.5), 10_000, 1_000, 1, 3).deselect_exp == 10_000


def test_action_that_fills_the_meter_always_drops():
    assert best_meter_use(proportional_chance(0.01), 1_000, 1_500, 1, 3).kills_per_drop == 1
