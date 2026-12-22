//! Game data: the loot tables, and the options of each meter.

pub mod catacombs;
pub mod experimentation;
pub mod mining;
pub mod options;
pub mod slayers;

use crate::meter::Market;

/// A drop of a slayer boss. The slices hold (tier, value) pairs for values that depend on the tier.
pub struct SlayerItem {
    pub id: &'static str,
    pub name: &'static str,
    pub market: Market,
    pub min_tier: u8,
    chance_percent: f64,
    chance_by_tier: &'static [(u8, f64)],
    amount_by_tier: &'static [(u8, f64)],
    fixed_required_exp: Option<u32>,
}

impl SlayerItem {
    const fn new(id: &'static str, name: &'static str, chance_percent: f64, min_tier: u8, market: Market) -> Self {
        Self {
            id,
            name,
            market,
            min_tier,
            chance_percent,
            chance_by_tier: &[],
            amount_by_tier: &[],
            fixed_required_exp: None,
        }
    }

    const fn chances(mut self, by_tier: &'static [(u8, f64)]) -> Self {
        self.chance_by_tier = by_tier;
        self
    }

    const fn amounts(mut self, by_tier: &'static [(u8, f64)]) -> Self {
        self.amount_by_tier = by_tier;
        self
    }

    const fn required(mut self, exp: u32) -> Self {
        self.fixed_required_exp = Some(exp);
        self
    }

    /// Meter EXP for a guaranteed drop, given the highest tier completed and the factor of the boss.
    pub fn required_exp(&self, completed_tier: u8, factor: f64) -> f64 {
        if let Some(exp) = self.fixed_required_exp {
            return exp.into();
        }
        let highest_percent = self
            .chance_by_tier
            .iter()
            .filter(|(tier, _)| *tier <= completed_tier)
            .map(|(_, percent)| *percent)
            .reduce(f64::max)
            .unwrap_or(self.chance_percent);
        (100.0 * factor / highest_percent).floor()
    }

    /// Drop chance per kill as a fraction, before Magic Find and the meter.
    pub fn base_chance(&self, tier: u8) -> f64 {
        value_at(self.chance_by_tier, tier).unwrap_or(self.chance_percent) / 100.0
    }

    pub fn amount(&self, tier: u8) -> f64 {
        value_at(self.amount_by_tier, tier).unwrap_or(1.0)
    }
}

fn value_at(by_tier: &[(u8, f64)], tier: u8) -> Option<f64> {
    by_tier.iter().find(|(t, _)| *t == tier).map(|(_, value)| *value)
}

/// One entry of a chest; `required_score` is None when the RNG meter does not offer it.
pub struct ChestLoot {
    pub id: &'static str,
    pub name: &'static str,
    pub market: Market,
    pub quality: i32,
    pub weight: f64,
    pub added_cost: f64,
    pub required_score: Option<u32>,
}

impl ChestLoot {
    const fn new(
        id: &'static str,
        name: &'static str,
        market: Market,
        quality: i32,
        weight: u32,
        added_cost: u32,
        required_score: Option<u32>,
    ) -> Self {
        Self { id, name, market, quality, weight: weight as f64, added_cost: added_cost as f64, required_score }
    }
}

pub struct MeterItem {
    pub id: &'static str,
    pub name: &'static str,
    pub market: Market,
    pub required_exp: f64,
}

impl MeterItem {
    const fn new(id: &'static str, name: &'static str, market: Market, required_exp: u32) -> Self {
        Self { id, name, market, required_exp: required_exp as f64 }
    }
}

/// A part of a loot table: its weight, and the amount it drops.
pub type Stack = (f64, f64);

/// Loot table of a corpse type.
pub struct Corpse {
    pub exp: f64,
    pub average_rolls: f64,
    pub dye_roll_chance: f64,
    pub total_weight: f64,
    pub loot: &'static [(MeterItem, &'static [Stack])],
}
