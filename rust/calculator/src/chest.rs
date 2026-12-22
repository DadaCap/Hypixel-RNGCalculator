//! Catacombs floors: what the best reward chest of a run contains.
//!
//! The run is assumed to claim its best chest, the only one the meter acts on.

use std::collections::BTreeMap;

use crate::data::ChestLoot;
use crate::data::catacombs::floor_loot;

const S_PLUS_SCORE: f64 = 300.0;

pub struct ChestSetup {
    pub floor: &'static str,
    pub score: f64,
    pub treasure_accessory: f64,
    /// Quality added by Boss Luck and Catacombs Box.
    pub bonus: f64,
}

/// An S run only opens the best chest where it is an Obsidian one, or in M7 where a full clear opens every chest.
pub fn check_score(floor: &str, score: f64) -> Result<(), String> {
    if score < S_PLUS_SCORE && matches!(floor, "f5" | "f6" | "f7" | "m5" | "m6") {
        return Err(format!("score must be at least {S_PLUS_SCORE} on {floor} to open the Bedrock Chest"));
    }
    Ok(())
}

/// Score added to the meter: S runs count for 70%.
pub fn meter_score(score: f64) -> f64 {
    if score >= S_PLUS_SCORE { score } else { score * 0.7 }
}

fn base_quality(floor: &str) -> f64 {
    match floor {
        "f1" => 300.0,
        "f2" | "m1" => 320.0,
        "f3" | "f4" => 330.0,
        "m2" => 340.0,
        "m3" => 350.0,
        "m4" => 355.0,
        "f5" | "f6" | "f7" => 370.0,
        "m5" => 405.0,
        "m6" => 410.0,
        "m7" => 420.0,
        _ => unreachable!("unknown floor {floor}"),
    }
}

impl ChestSetup {
    /// Quality the chest spends on its loot; the game applies the accessory and bonuses twice.
    fn quality(&self) -> i32 {
        let mut quality = base_quality(self.floor);
        if self.score >= S_PLUS_SCORE {
            quality = (quality * 1.05).floor();
        }
        for _ in 0..2 {
            quality = (quality * (1.0 + self.treasure_accessory / 100.0) + self.bonus + 0.5).floor();
        }
        quality as i32
    }

    /// Chance per chest of every entry of the floor, at meter multipliers 1, 2 and 3.
    pub fn loot_chances(&self) -> Vec<[f64; 3]> {
        let loot = floor_loot(self.floor);
        let quality = self.quality();
        let unselected = chances(loot, quality, None);
        (0..loot.len())
            .map(|index| {
                // Not on the meter, or a dye, which is not rolled.
                if loot[index].required_score.is_none() || loot[index].weight == 0.0 {
                    return [unselected[index]; 3];
                }
                let at = |multiplier| chances(loot, quality, Some((index, multiplier)))[index];
                [unselected[index], at(2.0), at(3.0)]
            })
            .collect()
    }
}

/// Chance per chest of every entry, when the meter multiplies the weight of the `boosted` one.
///
/// The chest keeps rolling entries it can still afford and has not rolled yet, each one using up quality.
fn chances(loot: &[ChestLoot], quality: i32, boosted: Option<(usize, f64)>) -> Vec<f64> {
    let mut weights: Vec<f64> = loot.iter().map(|entry| entry.weight).collect();
    if let Some((index, multiplier)) = boosted {
        weights[index] *= multiplier;
    }
    let mut chances = vec![0.0; loot.len()];
    // Rolled entries as a bit mask, with the probability and the quality left.
    let mut states = BTreeMap::from([(0_u64, (1.0, quality))]);
    while !states.is_empty() {
        let mut next_states = BTreeMap::new();
        for (rolled, (probability, quality_left)) in states {
            let eligible = |index: &usize| {
                weights[*index] > 0.0 && rolled >> index & 1 == 0 && loot[*index].quality <= quality_left
            };
            let total_weight: f64 = (0..loot.len()).filter(eligible).map(|index| weights[index]).sum();
            for index in (0..loot.len()).filter(eligible) {
                let roll_probability = probability * weights[index] / total_weight;
                chances[index] += roll_probability;
                let state = next_states.entry(rolled | 1 << index).or_insert((0.0, quality_left - loot[index].quality));
                state.0 += roll_probability;
            }
        }
        states = next_states;
    }
    chances
}
