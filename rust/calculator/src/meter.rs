//! What the player farms, and the drops it can give.

use std::collections::BTreeMap;

use crate::chest::{self, ChestSetup};
use crate::data::options::{Default, MAX_MAGIC_FIND, Opt, options};
use crate::data::{Corpse, MeterItem, SlayerItem, catacombs, experimentation, mining, slayers};

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Market {
    Bazaar,
    Auction,
    /// Pets, because Coflnet mixes all levels and rarities under one tag.
    SkyHelper,
    Untradeable,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Slayer {
    Zombie,
    Spider,
    Wolf,
    Enderman,
    Blaze,
    Vampire,
}

impl Slayer {
    pub const ALL: [Self; 6] = [Self::Zombie, Self::Spider, Self::Wolf, Self::Enderman, Self::Blaze, Self::Vampire];

    pub fn name(self) -> &'static str {
        match self {
            Self::Zombie => "zombie",
            Self::Spider => "spider",
            Self::Wolf => "wolf",
            Self::Enderman => "enderman",
            Self::Blaze => "blaze",
            Self::Vampire => "vampire",
        }
    }

    pub fn has_tier_5(self) -> bool {
        !matches!(self, Self::Enderman | Self::Blaze)
    }

    fn items(self) -> &'static [SlayerItem] {
        match self {
            Self::Zombie => slayers::ZOMBIE,
            Self::Spider => slayers::SPIDER,
            Self::Wolf => slayers::WOLF,
            Self::Enderman => slayers::ENDERMAN,
            Self::Blaze => slayers::BLAZE,
            Self::Vampire => slayers::VAMPIRE,
        }
    }

    /// Meter EXP per boss. Tiers I and II do not fill the meter.
    fn exp(self, tier: u8) -> f64 {
        match (self, tier) {
            (Self::Vampire, 3) => 60.0,
            (Self::Vampire, 4) => 120.0,
            (Self::Vampire, _) => 150.0,
            (_, 3) => 100.0,
            (_, 4) => 500.0,
            _ => 1_500.0,
        }
    }

    fn required_exp_factor(self) -> f64 {
        if self == Self::Vampire { 225.0 } else { 500.0 }
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Meter {
    Slayer(Slayer),
    /// f1 to f7, or m1 to m7 for Master Mode.
    Catacombs(&'static str),
    Nucleus,
    Corpses,
    Experimentation,
}

impl Meter {
    /// What fills the meter once.
    pub fn action(self) -> &'static str {
        match self {
            Self::Slayer(_) => "boss",
            Self::Catacombs(_) => "run",
            Self::Nucleus => "bundle",
            Self::Corpses => "corpse",
            Self::Experimentation => "game",
        }
    }
}

/// Drop chance per action for a given meter multiplier; 1 means not selected. May exceed 1 before capping.
#[derive(Clone, Copy, Debug)]
pub enum Chance {
    /// A drop with its own odds, which the meter multiplies.
    Proportional(f64),
    /// At least one copy in several loot table rolls; the meter multiplies the weight. Rolls may be an average.
    WeightedRolls { weight: f64, total_weight: f64, rolls: f64 },
    /// Exact at multipliers 1, 2 and 3; a parabola through these points in between.
    Chest([f64; 3]),
}

impl Chance {
    pub fn at(&self, multiplier: f64) -> f64 {
        match *self {
            Self::Proportional(chance) => chance * multiplier,
            Self::WeightedRolls { weight, total_weight, rolls } => {
                let roll_chance = multiplier * weight / (total_weight + (multiplier - 1.0) * weight);
                1.0 - (1.0 - roll_chance).powf(rolls)
            }
            Self::Chest([at_1, at_2, at_3]) => {
                let bend = (at_3 - 2.0 * at_2 + at_1) / 2.0;
                at_1 + (multiplier - 1.0) * (at_2 - at_1) + (multiplier - 1.0) * (multiplier - 2.0) * bend
            }
        }
    }
}

/// A drop that can be selected on the meter.
#[derive(Clone, Debug)]
pub struct Drop {
    pub id: &'static str,
    pub name: &'static str,
    pub market: Market,
    pub required_exp: f64,
    pub chance: Chance,
    pub amount: f64,
    /// Coins paid to claim the drop.
    pub cost: f64,
}

impl Drop {
    fn new(item: &MeterItem, chance: Chance, amount: f64) -> Self {
        Self {
            id: item.id,
            name: item.name,
            market: item.market,
            required_exp: item.required_exp,
            chance,
            amount,
            cost: 0.0,
        }
    }
}

/// Values of the options by key.
pub type Values = BTreeMap<&'static str, f64>;

/// A meter with a valid value for each of its options.
#[derive(Clone, Debug)]
pub struct Setup {
    pub meter: Meter,
    values: Values,
}

impl Setup {
    /// Checks the given values and fills in the defaults of the missing ones.
    pub fn new(meter: Meter, given: &Values) -> Result<Self, String> {
        let options = options(meter);
        if let Some(key) = given.keys().find(|key| options.iter().all(|option| option.key != **key)) {
            return Err(format!("{key} is not an option of this meter"));
        }
        let mut values = Values::new();
        for option in &options {
            let value = match (given.get(option.key), option.default) {
                (Some(value), _) => *value,
                (None, Default::Value(value)) => value,
                (None, Default::SameAs(key)) => values[key],
                (None, Default::Required) => return Err(format!("{} is required", option.key)),
            };
            if !option.accepts(value) {
                return Err(format!("{} must be {}, got {value}", option.key, option.allowed()));
            }
            values.insert(option.key, value);
        }
        let setup = Self { meter, values };
        setup.check(&options)?;
        Ok(setup)
    }

    /// Rules that involve more than one option.
    fn check(&self, options: &[Opt]) -> Result<(), String> {
        match self.meter {
            Meter::Slayer(_) => {
                if self.value("highest_tier") < self.value("tier") {
                    return Err("highest_tier must be at least the boss tier".into());
                }
                let tier = self.tier();
                match options.iter().find(|option| option.min_tier > tier && self.value(option.key) != 0.0) {
                    Some(option) => Err(format!("{} must be 0 below tier {}", option.key, option.min_tier)),
                    None => Ok(()),
                }
            }
            Meter::Catacombs(floor) => chest::check_score(floor, self.value("score")),
            _ => Ok(()),
        }
    }

    fn value(&self, key: &str) -> f64 {
        self.values[key]
    }

    fn tier(&self) -> u8 {
        self.value("tier") as u8
    }

    /// Meter EXP per boss, run, bundle, corpse or game, Pity included.
    pub fn exp_per_action(&self) -> f64 {
        let base = match self.meter {
            Meter::Slayer(slayer) => slayer.exp(self.tier()),
            Meter::Catacombs(_) => chest::meter_score(self.value("score")),
            Meter::Nucleus => 1_000.0,
            Meter::Corpses => self.corpse().exp,
            // The meter gets 0.1% of the Enchanting XP.
            Meter::Experimentation => self.value("enchanting_exp") / 1_000.0,
        };
        base * (100.0 + self.value("pity_level")) / 100.0
    }

    /// Menu Magic Find plus every conditional bonus, up to the stat cap. None where Magic Find has no effect.
    pub fn final_magic_find(&self) -> Option<f64> {
        let Meter::Slayer(_) = self.meter else { return None };
        let bonuses: f64 = options(self.meter).iter().map(|option| option.magic_find_at(self.value(option.key))).sum();
        Some((self.value("base_magic_find") + bonuses).min(MAX_MAGIC_FIND))
    }

    /// The items this setup can get and select on the meter.
    pub fn drops(&self) -> Vec<Drop> {
        match self.meter {
            Meter::Slayer(slayer) => self.slayer_drops(slayer),
            Meter::Catacombs(floor) => self.chest_drops(floor),
            Meter::Nucleus => self.nucleus_drops(),
            Meter::Corpses => self.corpse_drops(),
            Meter::Experimentation => self.superpairs_drops(),
        }
    }

    /// Unconfirmed: the wiki marks the formula that multiplies Magic Find and the meter bonus as "Confirm".
    fn slayer_drops(&self, slayer: Slayer) -> Vec<Drop> {
        let tier = self.tier();
        let magic_find = self.final_magic_find().unwrap_or(0.0);
        slayer
            .items()
            .iter()
            .filter(|item| item.min_tier <= tier)
            .map(|item| Drop {
                id: item.id,
                name: item.name,
                market: item.market,
                required_exp: item.required_exp(self.value("highest_tier") as u8, slayer.required_exp_factor()),
                chance: Chance::Proportional(item.base_chance(tier) * (1.0 + magic_find / 100.0)),
                amount: item.amount(tier),
                cost: 0.0,
            })
            .collect()
    }

    fn chest_drops(&self, floor: &'static str) -> Vec<Drop> {
        let chest = ChestSetup {
            floor,
            score: self.value("score"),
            treasure_accessory: self.value("treasure_accessory"),
            bonus: self.value("boss_luck") + self.boosted_box_level("catacombs_box"),
        };
        catacombs::floor_loot(floor)
            .iter()
            .zip(chest.loot_chances())
            .filter_map(|(entry, chances)| {
                Some(Drop {
                    id: entry.id,
                    name: entry.name,
                    market: entry.market,
                    required_exp: entry.required_score?.into(),
                    chance: catacombs::dye_chance(entry.name).map_or(Chance::Chest(chances), Chance::Proportional),
                    amount: 1.0,
                    cost: entry.added_cost,
                })
            })
            .collect()
    }

    fn nucleus_drops(&self) -> Vec<Drop> {
        let extra_roll_percent = self.value("nucleic_veins") + 5.0 * self.boosted_box_level("bigger_box");
        let rolls = 17.0 + self.value("miners_blessing") + self.value("high_roller") + extra_roll_percent / 100.0;
        let rolled =
            |item, weight, total_weight| Drop::new(item, Chance::WeightedRolls { weight, total_weight, rolls }, 1.0);
        let mut drops: Vec<Drop> = mining::NUCLEUS_LOOT
            .iter()
            .map(|(item, weight)| rolled(item, *weight, mining::NUCLEUS_TOTAL_WEIGHT))
            .collect();
        drops.push(rolled(&mining::JADE_DYE, mining::JADE_DYE_ROLL_CHANCE, 1.0));
        drops
    }

    fn corpse(&self) -> &'static Corpse {
        mining::corpse(mining::CORPSE_NAMES[self.value("corpse") as usize])
    }

    fn corpse_drops(&self) -> Vec<Drop> {
        let corpse = self.corpse();
        let milestone = self.value("milestone");
        let milestone_percent = 10.0 * f64::from(milestone >= 3.0) + 10.0 * f64::from(milestone >= 6.0);
        let extra_roll_percent = 0.2 * self.value("gifts_from_the_departed") + milestone_percent;
        let rolls = corpse.average_rolls + extra_roll_percent / 100.0;
        let rolled = |item, weight, total_weight, amount| {
            Drop::new(item, Chance::WeightedRolls { weight, total_weight, rolls }, amount)
        };
        let mut drops: Vec<Drop> = corpse
            .loot
            .iter()
            .map(|(item, stacks)| {
                let weight: f64 = stacks.iter().map(|(weight, _)| weight).sum();
                let average_amount = stacks.iter().map(|(weight, amount)| weight * amount).sum::<f64>() / weight;
                rolled(item, weight, corpse.total_weight, average_amount)
            })
            .collect();
        drops.push(rolled(&mining::FROSTBITTEN_DYE, corpse.dye_roll_chance, 1.0, 1.0));
        drops
    }

    /// Unconfirmed: the menu odds are taken as the chance per game, and the two ultra-rare bonuses as additive.
    fn superpairs_drops(&self) -> Vec<Drop> {
        const ULTRA_RARE_PERCENT: f64 = 0.027;
        let ultra_rare_bonus = 1.0 + 0.07 * self.value("guardian_pet") + 0.15 * self.value("enderman_collection");
        experimentation::SUPERPAIRS_REWARDS
            .iter()
            .map(|(item, percent)| {
                let bonus = if *percent == ULTRA_RARE_PERCENT { ultra_rare_bonus } else { 1.0 };
                Drop::new(item, Chance::Proportional(percent / 100.0 * bonus), 1.0)
            })
            .collect()
    }

    /// Level of a "Box" attribute after Echo of Boxes (+2% per level), itself raised by Echo of Echoes (+5%).
    fn boosted_box_level(&self, key: &str) -> f64 {
        let echo_boost = 1.0 + self.value("echo_of_echoes") * 0.05;
        self.value(key) * (1.0 + self.value("echo_of_boxes") * 0.02 * echo_boost)
    }
}
