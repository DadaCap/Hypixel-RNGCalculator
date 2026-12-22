//! The answers of the player, kept while they move from one meter to another.

use std::collections::{HashMap, HashSet};

use rng_meter::data::options::{Choice, Default, Opt, meters, options};
use rng_meter::meter::{Meter, Setup, Slayer, Values};
use rng_meter::profile::IMPORTED;

/// Segments are used for options with at most this many values.
const MAX_SEGMENTS: i32 = 8;

/// Who shares an answer, and the key of its option.
pub type Id = (&'static str, &'static str);

/// Where the answer to an option is kept.
pub fn id(meter: Meter, key: &'static str) -> Id {
    let scope = match (meter, key) {
        // Attributes that are the same whatever the player farms.
        (_, "pity_level" | "echo_of_boxes" | "echo_of_echoes") => "player",
        // The Rift, where the vampire is, has its own stats.
        (
            Meter::Slayer(Slayer::Zombie | Slayer::Spider | Slayer::Wolf | Slayer::Enderman | Slayer::Blaze),
            "base_magic_find" | "habanero_tactics" | "wolf_fur_mixin" | "pathfinder" | "shuriken",
        ) => "slayers",
        (Meter::Slayer(slayer), _) => slayer.name(),
        (Meter::Catacombs(_), _) => "catacombs",
        (Meter::Nucleus, _) => "nucleus",
        (Meter::Corpses, _) => "corpses",
        (Meter::Experimentation, _) => "experimentation",
    };
    (scope, key)
}

/// Options about the player that the API cannot answer, each with a meter that asks for it.
pub fn manual_options() -> Vec<(Meter, Opt)> {
    let mut seen = HashSet::new();
    meters()
        .into_iter()
        .flat_map(|(_, meter)| options(meter).into_iter().map(move |option| (meter, option)))
        // The tier and the corpse are what to farm, which is chosen with the meter.
        .filter(|(_, option)| !IMPORTED.contains(&option.key) && !matches!(option.key, "tier" | "corpse"))
        .filter(|(meter, option)| seen.insert(id(*meter, option.key)))
        .collect()
}

/// An answer, or what is wrong with it.
type Answer = Result<f64, String>;

#[derive(Default)]
pub struct Settings {
    answers: HashMap<Id, Answer>,
    /// What the API knows, used where the player gave no answer.
    imported: HashMap<Id, f64>,
}

impl Settings {
    pub fn new(answers: HashMap<Id, f64>) -> Self {
        Self { answers: answers.into_iter().map(|(id, value)| (id, Ok(value))).collect(), imported: HashMap::new() }
    }

    /// The valid answers of the player.
    pub fn answers(&self) -> HashMap<Id, f64> {
        self.answers.iter().filter_map(|(id, answer)| Some((*id, *answer.as_ref().ok()?))).collect()
    }

    pub fn import(&mut self, values: HashMap<Id, f64>) {
        self.imported = values;
    }

    /// What the API says, unless it contradicts the chosen tier.
    pub fn imported(&self, meter: Meter, key: &'static str) -> Option<f64> {
        let value = self.imported.get(&id(meter, key)).copied()?;
        let too_low = key == "highest_tier" && self.get(meter, "tier").is_some_and(|tier| value < tier);
        (!too_low).then_some(value)
    }

    pub fn is_answered(&self, meter: Meter, key: &'static str) -> bool {
        self.answers.contains_key(&id(meter, key))
    }

    /// Goes back to the imported value or the default.
    pub fn reset(&mut self, meter: Meter, key: &'static str) {
        self.answers.remove(&id(meter, key));
    }

    pub fn set(&mut self, meter: Meter, key: &'static str, value: f64) {
        if self.imported(meter, key) == Some(value) {
            // Not kept, so that it follows the profile.
            self.reset(meter, key);
        } else {
            self.answers.insert(id(meter, key), Ok(value));
        }
        if key == "tier" && self.get(meter, "highest_tier").is_some_and(|highest| highest < value) {
            self.reset(meter, "highest_tier");
        }
    }

    /// Takes the text of an input; an empty one goes back to the default.
    pub fn set_text(&mut self, meter: Meter, option: &Opt, text: &str) {
        // Thousands separators are only there to be readable.
        let text = text.replace([',', ' '], "");
        if text.is_empty() {
            return self.reset(meter, option.key);
        }
        match option.parse(&text) {
            Ok(value) => self.set(meter, option.key, value),
            Err(_) => {
                let error = format!("Enter a number {}", option.allowed());
                self.answers.insert(id(meter, option.key), Err(error));
            }
        }
    }

    /// The value chosen by the player, or else the imported one.
    pub fn get(&self, meter: Meter, key: &'static str) -> Option<f64> {
        match self.answers.get(&id(meter, key)) {
            Some(answer) => answer.as_ref().ok().copied(),
            None => self.imported(meter, key),
        }
    }

    pub fn error(&self, meter: Meter, key: &'static str) -> Option<&str> {
        self.answers.get(&id(meter, key))?.as_ref().err().map(String::as_str)
    }

    /// The value in effect: the chosen one, or the default.
    pub fn value(&self, meter: Meter, option: &Opt) -> Option<f64> {
        self.get(meter, option.key).or_else(|| match option.default {
            Default::Required => None,
            Default::Value(value) => Some(value),
            Default::SameAs(key) => self.get(meter, key),
        })
    }

    /// Options to show: those without effect on the chosen tier are left out.
    pub fn visible_options(&self, meter: Meter) -> Vec<Opt> {
        let tier = self.get(meter, "tier");
        let mut options = options(meter);
        options.retain(|option| tier.is_none_or(|tier| f64::from(option.min_tier) <= tier));
        options
    }

    /// The setup to calculate, or what the player still has to do.
    pub fn setup(&self, meter: Meter) -> Result<Setup, String> {
        let options = self.visible_options(meter);
        if let Some(option) = options.iter().find(|option| self.error(meter, option.key).is_some()) {
            return Err(format!("Check “{}”", option.label));
        }
        if let Some(option) = options.iter().find(|option| self.value(meter, option).is_none()) {
            return Err(format!("Set “{}” to see the results", option.label));
        }
        let values: Values =
            options.iter().filter_map(|option| Some((option.key, self.get(meter, option.key)?))).collect();
        Setup::new(meter, &values).map_err(|error| {
            // Messages start with the key of the option.
            options.iter().fold(error, |error, option| match error.strip_prefix(option.key) {
                Some(rest) if rest.starts_with(' ') => format!("{}{rest}", option.label),
                _ => error,
            })
        })
    }
}

/// The values to show side by side, or None when the option needs an input.
pub fn segments(option: &Opt) -> Option<Vec<f64>> {
    match option.choice {
        Choice::Levels(levels) => Some(levels.iter().copied().map(f64::from).collect()),
        Choice::Names(names) => Some((0..names.len()).map(|index| index as f64).collect()),
        Choice::Range(low, high) if high - low < MAX_SEGMENTS => Some((low..=high).map(f64::from).collect()),
        Choice::Range(..) | Choice::Number(..) | Choice::Toggle => None,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const WOLF: Meter = Meter::Slayer(Slayer::Wolf);

    fn option(meter: Meter, key: &str) -> Opt {
        options(meter).into_iter().find(|option| option.key == key).unwrap()
    }

    #[test]
    fn required_options_are_asked_for() {
        let mut settings = Settings::default();
        assert_eq!(settings.setup(WOLF).unwrap_err(), "Set “Boss tier” to see the results");
        settings.set(WOLF, "tier", 4.0);
        assert!(settings.setup(WOLF).is_ok());
        assert!(settings.setup(Meter::Slayer(Slayer::Spider)).is_err());
        assert!(settings.setup(Meter::Nucleus).is_ok());
    }

    #[test]
    fn options_of_a_higher_tier_are_ignored() {
        let mut settings = Settings::default();
        settings.set(WOLF, "tier", 5.0);
        settings.set(WOLF, "arcane_fortune", 10.0);
        assert_eq!(settings.setup(WOLF).unwrap().final_magic_find(), Some(5.0));
        settings.set(WOLF, "tier", 4.0);
        assert_eq!(settings.setup(WOLF).unwrap().final_magic_find(), Some(0.0));
    }

    #[test]
    fn highest_tier_follows_the_boss_tier() {
        let mut settings = Settings::default();
        let highest = option(WOLF, "highest_tier");
        settings.set(WOLF, "tier", 3.0);
        assert_eq!(settings.value(WOLF, &highest), Some(3.0));
        settings.set(WOLF, "highest_tier", 4.0);
        settings.set(WOLF, "tier", 5.0);
        assert_eq!(settings.value(WOLF, &highest), Some(5.0));
    }

    #[test]
    fn floors_share_their_settings_and_attributes_are_shared_by_all() {
        let mut settings = Settings::default();
        settings.set(Meter::Catacombs("f7"), "boss_luck", 10.0);
        settings.set(Meter::Catacombs("f7"), "pity_level", 3.0);
        assert_eq!(settings.get(Meter::Catacombs("m7"), "boss_luck"), Some(10.0));
        assert_eq!(settings.setup(Meter::Nucleus).unwrap().exp_per_action(), 1_030.0);
    }

    #[test]
    fn wrong_texts_are_reported() {
        let mut settings = Settings::default();
        let exp = option(Meter::Experimentation, "enchanting_exp");
        settings.set_text(Meter::Experimentation, &exp, "12");
        assert!(settings.error(Meter::Experimentation, exp.key).is_some());
        assert!(settings.setup(Meter::Experimentation).unwrap_err().starts_with("Check"));
        settings.set_text(Meter::Experimentation, &exp, "1,000,000");
        assert_eq!(settings.get(Meter::Experimentation, exp.key), Some(1_000_000.0));
        settings.set_text(Meter::Experimentation, &exp, "");
        assert!(settings.setup(Meter::Experimentation).unwrap_err().starts_with("Set"));
    }

    #[test]
    fn rules_between_options_use_their_labels() {
        let mut settings = Settings::default();
        settings.set(Meter::Catacombs("f1"), "score", 280.0);
        assert!(settings.setup(Meter::Catacombs("f1")).is_ok());
        let error = settings.setup(Meter::Catacombs("f5")).unwrap_err();
        assert!(error.starts_with("Average Dungeon Score must be at least 300"), "{error}");
    }

    #[test]
    fn answers_win_over_imported_values() {
        let mut settings = Settings::default();
        settings.import(HashMap::from([(id(WOLF, "slayer_level"), 7.0), (id(WOLF, "highest_tier"), 4.0)]));
        settings.set(WOLF, "tier", 4.0);
        assert_eq!(settings.setup(WOLF).unwrap().final_magic_find(), Some(7.0));
        settings.set(WOLF, "slayer_level", 9.0);
        assert_eq!(settings.setup(WOLF).unwrap().final_magic_find(), Some(10.0));
        // The profile's own value is not an answer, so a later import can change it.
        settings.set(WOLF, "slayer_level", 7.0);
        assert!(!settings.is_answered(WOLF, "slayer_level"));
        // Fighting tier V means that tier IV is no longer the highest.
        settings.set(WOLF, "tier", 5.0);
        assert!(settings.setup(WOLF).is_ok());
        assert_eq!(settings.value(WOLF, &option(WOLF, "highest_tier")), Some(5.0));
    }

    #[test]
    fn manual_options_are_listed_once() {
        let options = manual_options();
        let count = |key: &str| options.iter().filter(|(_, option)| option.key == key).count();
        // One for the Rift and one for the other slayers.
        assert_eq!(count("base_magic_find"), 2);
        assert_eq!(count("wolf_fur_mixin"), 1);
        assert_eq!(count("score"), 1);
        assert_eq!(count("slayer_level") + count("tier") + count("pity_level"), 0);
    }
}
