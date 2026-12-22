//! The best way to use the meter for each drop, and what it is worth in the long run.
//!
//! Rules of the meter, from the wiki:
//! - a drop of the selected item resets the stored EXP, or only costs the required EXP when the meter is full;
//! - a drop of an item that is not selected leaves the stored EXP untouched.
//!
//! So selecting an item raises its chance, but its drop then costs the EXP already stored. A "kill" stands for any
//! action that fills the meter: a boss, a dungeon run, a corpse...

use std::collections::HashMap;

use crate::meter::{Chance, Drop, Setup};

/// Ignores floating-point noise, so that ties keep the item selected.
const NOISE: f64 = 1e-12;
const EPSILON: f64 = 1e-9;

/// Unit price by item id; a missing item is worth 0.
pub type Prices = HashMap<&'static str, f64>;

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum MeterUse {
    Always,
    /// Deselect the item when the stored EXP reaches this, and select it again when the meter is full.
    UpTo(f64),
    WhenFull,
}

/// The kills between two resets of the meter, by the number of kills it stores: from 1, just after a reset, to a full
/// meter, which is not in the lists.
struct Cycle {
    /// Chance of the selected item for each number of stored kills.
    chances: Vec<f64>,
    unselected_chance: f64,
    /// Kills of EXP that a full meter keeps after its drop, on top of what a reset one has.
    carried: f64,
}

/// Drops per kill, and what the EXP carried over by a full meter is worth in drops.
struct Rate {
    drops_per_kill: f64,
    carry_worth: f64,
}

impl Cycle {
    fn new(chance: &Chance, required_exp: f64, exp_per_kill: f64) -> Self {
        let full = (required_exp / exp_per_kill).ceil() as usize;
        let selected_chance = |kills: usize| chance.at(1.0 + 2.0 * kills as f64 * exp_per_kill / required_exp).min(1.0);
        Self {
            chances: (1..full).map(selected_chance).collect(),
            unselected_chance: chance.at(1.0).min(1.0),
            carried: full as f64 - required_exp / exp_per_kill,
        }
    }

    /// Drops gained by a kill, and chance to keep the stored EXP.
    fn outcome(&self, selected: bool, chance: f64) -> (f64, f64) {
        if selected { (chance, 1.0 - chance) } else { (self.unselected_chance, 1.0) }
    }

    /// The worth of a number of stored kills is how many more drops it leads to than a meter that was just reset.
    ///
    /// It is `constant + per_rate * drops_per_kill + per_carry * carry_worth`, worked out from the full meter down to
    /// the reset one, whose worth is 0 by definition; that gives the two unknowns.
    fn rate(&self, selected: &[bool]) -> Rate {
        let (mut constant, mut per_rate, mut per_carry) = (1.0, -1.0, 1.0);
        let mut second = (constant, per_rate, per_carry);
        for (selected, chance) in selected.iter().zip(&self.chances).rev() {
            second = (constant, per_rate, per_carry);
            let (gained, kept) = self.outcome(*selected, *chance);
            (constant, per_rate, per_carry) = (gained + kept * constant, kept * per_rate - 1.0, kept * per_carry);
        }
        let share = self.carried / (1.0 - self.carried * second.2);
        let drops_per_kill = -(constant + per_carry * share * second.0) / (per_rate + per_carry * share * second.1);
        Rate { drops_per_kill, carry_worth: share * (second.0 + second.1 * drops_per_kill) }
    }

    /// Selects the item wherever its better chance outweighs the stored EXP that a drop would cost.
    fn improve(&self, selected: &[bool], rate: &Rate) -> Vec<bool> {
        let mut worth = 1.0 - rate.drops_per_kill + rate.carry_worth;
        let mut better = selected.to_vec();
        for (selected, chance) in better.iter_mut().zip(&self.chances).rev() {
            let (gained, kept) = self.outcome(*selected, *chance);
            *selected = chance - self.unselected_chance >= chance * worth - NOISE;
            worth = gained + kept * worth - rate.drops_per_kill;
        }
        better
    }
}

/// The average kills per drop of the best way to use the meter, found by policy iteration.
fn best_meter_use(drop: &Drop, exp_per_kill: f64) -> (f64, MeterUse) {
    if exp_per_kill >= drop.required_exp {
        return (1.0, MeterUse::Always);
    }
    let cycle = Cycle::new(&drop.chance, drop.required_exp, exp_per_kill);
    let mut selected = vec![true; cycle.chances.len()];
    let mut rate = cycle.rate(&selected);
    loop {
        let better = cycle.improve(&selected, &rate);
        let improved = cycle.rate(&better);
        if improved.drops_per_kill <= rate.drops_per_kill * (1.0 + NOISE) {
            break;
        }
        (selected, rate) = (better, improved);
    }
    // Once the item is better left unselected, it stays so until the meter is full.
    let meter_use = match selected.iter().position(|selected| !selected) {
        None => MeterUse::Always,
        Some(0) => MeterUse::WhenFull,
        Some(index) => MeterUse::UpTo((index + 1) as f64 * exp_per_kill),
    };
    (1.0 / rate.drops_per_kill, meter_use)
}

/// What selecting one item gives.
#[derive(Clone, Debug)]
pub struct Row {
    pub name: &'static str,
    pub required_exp: f64,
    /// Coins from one drop, the cost of claiming it deducted.
    pub value: f64,
    /// Average actions per drop, over many drops.
    pub actions_per_drop: f64,
    pub coins_per_exp: f64,
    pub coins_per_action: f64,
    /// Part of `coins_per_action` that the meter adds to the drops you would get without selecting the item.
    pub gain: f64,
    pub meter_use: MeterUse,
}

/// Coins gained from the drop; one that costs more than it sells for is left unclaimed.
fn drop_value(drop: &Drop, prices: &Prices) -> f64 {
    (drop.amount * prices.get(drop.id).copied().unwrap_or(0.0) - drop.cost).max(0.0)
}

pub fn compare(setup: &Setup, prices: &Prices) -> Vec<Row> {
    let exp = setup.exp_per_action();
    setup
        .drops()
        .iter()
        .map(|drop| {
            let (actions_per_drop, meter_use) = best_meter_use(drop, exp);
            let value = drop_value(drop, prices);
            let coins_per_exp = value / (actions_per_drop * exp);
            let coins_per_action = coins_per_exp * exp;
            Row {
                name: drop.name,
                required_exp: drop.required_exp,
                value,
                actions_per_drop,
                coins_per_exp,
                coins_per_action,
                gain: coins_per_action - value * drop.chance.at(1.0).min(1.0),
                meter_use,
            }
        })
        .collect()
}

/// The row with the highest gain, the first one on a tie.
pub fn best(rows: &[Row]) -> Option<&Row> {
    rows.iter().reduce(|best, row| if row.gain > best.gain { row } else { best })
}

/// Selecting one item for a part of the EXP budget.
#[derive(Clone, Debug)]
pub struct SelectionStep {
    pub name: &'static str,
    pub start_exp: f64,
    pub end_exp: f64,
    pub guaranteed: bool,
}

/// Splits a meter EXP budget: each item once, best guaranteed value first; leftover EXP goes to the best item.
pub fn selection_plan(setup: &Setup, prices: &Prices, total_meter_exp: f64) -> Vec<SelectionStep> {
    let mut drops = setup.drops();
    let value_per_exp = |drop: &Drop| drop_value(drop, prices) / drop.required_exp;
    drops.sort_by(|a, b| value_per_exp(b).total_cmp(&value_per_exp(a)));

    let mut plan = Vec::new();
    let mut position = 0.0;
    let mut budget_left = total_meter_exp;
    for drop in &drops {
        if budget_left <= EPSILON {
            return plan;
        }
        let span = drop.required_exp.min(budget_left);
        let guaranteed = span >= drop.required_exp - EPSILON;
        plan.push(SelectionStep { name: drop.name, start_exp: position, end_exp: position + span, guaranteed });
        position += span;
        budget_left -= span;
    }
    if budget_left > EPSILON {
        let (name, end_exp) = (drops[0].name, position + budget_left);
        plan.push(SelectionStep { name, start_exp: position, end_exp, guaranteed: false });
    }
    plan
}
