//! What each meter asks the player. The command line, the prompts and the window are all built from these tables.

use super::{catacombs::FLOORS, mining::CORPSE_NAMES};
use crate::meter::{Meter, Slayer};

pub const MAX_MAGIC_FIND: f64 = 500.0;

#[derive(Clone, Copy)]
pub enum Choice {
    Toggle,
    /// Whole numbers, both ends included.
    Range(i32, i32),
    Levels(&'static [i32]),
    /// One of these names; its value is the position in the list.
    Names(&'static [&'static str]),
    /// Any number, both ends included.
    Number(f64, f64),
}

#[derive(Clone, Copy)]
pub enum Default {
    Required,
    Value(f64),
    /// The value of another option.
    SameAs(&'static str),
}

/// Magic Find of a bonus missing from the /stats menu, by level.
#[derive(Clone, Copy)]
pub enum MagicFind {
    PerLevel(f64),
    /// One per level, and one more at this level.
    LastLevelCountsDouble(i32),
}

#[derive(Clone, Copy)]
pub struct Opt {
    pub key: &'static str,
    pub label: &'static str,
    pub choice: Choice,
    pub default: Default,
    pub magic_find: Option<MagicFind>,
    /// Slayer tier from which the option has an effect.
    pub min_tier: u8,
}

impl Opt {
    const fn new(key: &'static str, label: &'static str, choice: Choice) -> Self {
        Self { key, label, choice, default: Default::Value(0.0), magic_find: None, min_tier: 0 }
    }

    const fn default(mut self, default: Default) -> Self {
        self.default = default;
        self
    }

    const fn bonus(key: &'static str, label: &'static str, choice: Choice, per_level: f64) -> Self {
        let mut option = Self::new(key, label, choice);
        option.magic_find = Some(MagicFind::PerLevel(per_level));
        option
    }

    const fn min_tier(mut self, tier: u8) -> Self {
        self.min_tier = tier;
        self
    }

    pub fn is_toggle(&self) -> bool {
        matches!(self.choice, Choice::Toggle)
    }

    /// Magic Find the option gives at a level; 0 when it is not a Magic Find bonus.
    pub fn magic_find_at(&self, level: f64) -> f64 {
        match self.magic_find {
            None => 0.0,
            Some(MagicFind::PerLevel(amount)) => level * amount,
            Some(MagicFind::LastLevelCountsDouble(last)) => level + f64::from(level == f64::from(last)),
        }
    }

    /// The allowed values in words, such as "between 0 and 10".
    pub fn allowed(&self) -> String {
        match self.choice {
            Choice::Toggle => "yes or no".into(),
            Choice::Range(low, high) => format!("between {low} and {high}"),
            Choice::Number(low, high) => format!("between {low} and {high}"),
            Choice::Levels(levels) => {
                format!("one of {}", levels.iter().map(i32::to_string).collect::<Vec<_>>().join(", "))
            }
            Choice::Names(names) => format!("one of {}", names.join(", ")),
        }
    }

    pub fn accepts(&self, value: f64) -> bool {
        let whole = value.fract() == 0.0;
        match self.choice {
            Choice::Toggle => value == 0.0 || value == 1.0,
            Choice::Range(low, high) => whole && (f64::from(low)..=f64::from(high)).contains(&value),
            Choice::Levels(levels) => levels.iter().any(|level| f64::from(*level) == value),
            Choice::Names(names) => whole && (0.0..names.len() as f64).contains(&value),
            Choice::Number(low, high) => (low..=high).contains(&value),
        }
    }

    /// Reads a value typed by the player.
    pub fn parse(&self, text: &str) -> Result<f64, String> {
        let text = text.trim().to_lowercase();
        let value = match self.choice {
            Choice::Toggle => match text.as_str() {
                "n" | "no" => Some(0.0),
                "y" | "yes" => Some(1.0),
                _ => None,
            },
            Choice::Names(names) => names.iter().position(|name| *name == text).map(|index| index as f64),
            _ => text.parse().ok(),
        };
        value
            .filter(|value| self.accepts(*value))
            .ok_or_else(|| format!("{} must be {}, got '{text}'", self.key, self.allowed()))
    }

    /// The opposite of `parse`.
    pub fn text(&self, value: f64) -> String {
        match self.choice {
            Choice::Toggle => if value == 1.0 { "yes" } else { "no" }.into(),
            Choice::Names(names) => names[value as usize].into(),
            _ => value.to_string(),
        }
    }
}

const PITY: Opt = Opt::new("pity_level", "Pity level, from Daemon Shards", Choice::Range(0, 10));
const ECHO_OF_BOXES: Opt = Opt::new("echo_of_boxes", "Echo of Boxes level (Cuboa Shard)", Choice::Range(0, 10));
const ECHO_OF_ECHOES: Opt = Opt::new("echo_of_echoes", "Echo of Echoes level (Tiamat Shard)", Choice::Range(0, 10));

const CATACOMBS: &[Opt] = &[
    Opt::new("score", "Average Dungeon Score", Choice::Range(270, 323)).default(Default::Value(300.0)),
    Opt::new("treasure_accessory", "Treasure accessory: 1 Talisman, 2 Ring, 3 Artifact", Choice::Range(0, 3)),
    Opt::new("boss_luck", "Bonus of the Boss Luck perk (Undead Essence Shop)", Choice::Levels(&[0, 1, 3, 5, 10])),
    Opt::new("catacombs_box", "Catacombs Box level (Hideongeon Shard)", Choice::Range(0, 10)),
    ECHO_OF_BOXES,
    ECHO_OF_ECHOES,
    PITY,
];

const NUCLEUS: &[Opt] = &[
    Opt::new("miners_blessing", "Miner's Blessing perk (Heart of the Mountain)", Choice::Toggle),
    Opt::new("high_roller", "High Roller perk (Gemma)", Choice::Toggle),
    Opt::new("nucleic_veins", "Nucleic Veins % of your Mole pet", Choice::Range(0, 100)),
    Opt::new("bigger_box", "Bigger Box level (Hideoncave Shard)", Choice::Range(0, 10)),
    ECHO_OF_BOXES,
    ECHO_OF_ECHOES,
    PITY,
];

const CORPSES: &[Opt] = &[
    Opt::new("corpse", "Corpse type", Choice::Names(CORPSE_NAMES)).default(Default::Required),
    Opt::new(
        "gifts_from_the_departed",
        "Gifts from the Departed level, plus 1 with a Blue Cheese Goblin Omelette",
        Choice::Range(0, 101),
    ),
    Opt::new("milestone", "Frozen Corpse Milestone", Choice::Range(0, 7)),
    PITY,
];

const EXPERIMENTATION: &[Opt] = &[
    // The completion reward alone gives 400,000; the upper end is a sanity limit.
    Opt::new(
        "enchanting_exp",
        "Enchanting XP gained per Metaphysical Superpairs",
        Choice::Number(400_000.0, 40_000_000.0),
    )
    .default(Default::Required),
    Opt::new("guardian_pet", "Mythic Guardian pet active", Choice::Toggle),
    Opt::new("enderman_collection", "Enderman Slayer level 8 reached", Choice::Toggle),
    PITY,
];

const FORTUNE: Choice = Choice::Range(0, 10);

const ZOMBIE_BONUSES: &[Opt] = &[
    Opt::bonus("undead_fortune", "Undead Fortune level (Drowned Shard)", FORTUNE, 0.5),
    Opt::bonus("mayfly_stew", "Mayfly Stew eaten (Year of the Witch)", Choice::Toggle, 1.0),
];
const SPIDER_BONUSES: &[Opt] = &[
    Opt::bonus("shriveled_bracelet", "Shriveled Bracelet worn", Choice::Toggle, 5.0),
    Opt::bonus("arthropod_fortune", "Arthropod Fortune level (Black Widow Shard)", FORTUNE, 0.5),
    Opt::bonus("spider_eye_soup", "Spider Eye Soup eaten (Year of the Witch)", Choice::Toggle, 1.0),
];
const WOLF_BONUSES: &[Opt] = &[
    Opt::bonus("animal_fortune", "Animal Fortune level (Wild Hog Shard)", FORTUNE, 0.5),
    Opt::bonus(
        "animal_accessory",
        "Animal accessory: 1 Applicant's Statement, 2 Student's Studies, 3 Master's Thesis, 4 PhD's Grimoire",
        Choice::Range(0, 4),
        1.0,
    ),
    Opt::bonus("frogspawn_chowder", "Frogspawn Chowder eaten (Year of the Witch)", Choice::Toggle, 1.0),
    Opt::bonus("arcane_fortune", "Arcane Fortune level (Hideonwall Shard)", FORTUNE, 0.5).min_tier(5),
    Opt::bonus("spellweavers_soup", "Spellweaver's Soup eaten (Year of the Witch)", Choice::Toggle, 1.0).min_tier(5),
];
const ENDERMAN_BONUSES: &[Opt] =
    &[Opt::bonus("void_porridge", "Void Porridge eaten (Year of the Witch)", Choice::Toggle, 1.0)];
const BLAZE_BONUSES: &[Opt] =
    &[Opt::bonus("flaming_hot_chilli", "Flaming Hot Chilli eaten (Year of the Witch)", Choice::Toggle, 1.0)];
const SHURIKEN: Opt = Opt::bonus("shuriken", "Boss tagged with an Extremely Real Shuriken", Choice::Toggle, 5.0);

fn slayer_level(last: i32) -> Opt {
    Opt {
        magic_find: Some(MagicFind::LastLevelCountsDouble(last)),
        ..Opt::new("slayer_level", "Slayer level for this boss", Choice::Range(0, last))
    }
}

/// Magic Find bonuses that count against the boss but are not shown in the /stats menu.
fn magic_find_bonuses(slayer: Slayer) -> Vec<Opt> {
    let own_bonuses = match slayer {
        Slayer::Zombie => ZOMBIE_BONUSES,
        Slayer::Spider => SPIDER_BONUSES,
        Slayer::Wolf => WOLF_BONUSES,
        Slayer::Enderman => ENDERMAN_BONUSES,
        Slayer::Blaze => BLAZE_BONUSES,
        // The boss is in the Rift, where the other bonuses do not work.
        Slayer::Vampire => return vec![slayer_level(5), SHURIKEN],
    };
    let mut bonuses = vec![
        slayer_level(9),
        Opt::bonus(
            "habanero_tactics",
            "Habanero Tactics level on your slayer weapon, 0 without Smoldering Polarization",
            Choice::Levels(&[0, 4, 5]),
            1.0,
        ),
        Opt::bonus("wolf_fur_mixin", "Wolf Fur Mixin active", Choice::Toggle, 5.0),
        Opt::bonus("pathfinder", "Mayor Aatrox's Pathfinder perk active", Choice::Toggle, 20.0),
        SHURIKEN,
    ];
    bonuses.extend_from_slice(own_bonuses);
    bonuses
}

/// The options of a meter, in the order they are asked.
pub fn options(meter: Meter) -> Vec<Opt> {
    let slayer = match meter {
        Meter::Slayer(slayer) => slayer,
        Meter::Catacombs(_) => return CATACOMBS.to_vec(),
        Meter::Nucleus => return NUCLEUS.to_vec(),
        Meter::Corpses => return CORPSES.to_vec(),
        Meter::Experimentation => return EXPERIMENTATION.to_vec(),
    };
    let tiers = Choice::Levels(if slayer.has_tier_5() { &[3, 4, 5] } else { &[3, 4] });
    let mut options = vec![
        Opt::new("tier", "Boss tier", tiers).default(Default::Required),
        Opt::new("highest_tier", "Highest tier ever completed", tiers).default(Default::SameAs("tier")),
        PITY,
        Opt::new("base_magic_find", "Magic Find shown in /stats", Choice::Number(0.0, MAX_MAGIC_FIND)),
    ];
    options.extend(magic_find_bonuses(slayer));
    options
}

/// Every meter with the name used to pick it.
pub fn meters() -> Vec<(&'static str, Meter)> {
    let slayers = Slayer::ALL.map(|slayer| (slayer.name(), Meter::Slayer(slayer)));
    let floors = FLOORS.map(|floor| (floor, Meter::Catacombs(floor)));
    let others =
        [("nucleus", Meter::Nucleus), ("corpses", Meter::Corpses), ("experimentation", Meter::Experimentation)];
    slayers.into_iter().chain(floors).chain(others).collect()
}
