//! What the Hypixel API knows about a player, as answers to the options of the meters.

use std::io::Read as _;

use base64::Engine as _;
use base64::prelude::BASE64_STANDARD;
use flate2::read::GzDecoder;
use serde_json::{Map, Value};
use ureq::Agent;

use crate::market::agent;
use crate::meter::{Meter, Slayer};

const MOJANG_PLAYER_URL: &str = "https://api.mojang.com/users/profiles/minecraft";
const HYPIXEL_PROFILES_URL: &str = "https://api.hypixel.net/v2/skyblock/profiles";
const HYPIXEL_ELECTION_URL: &str = "https://api.hypixel.net/v2/resources/skyblock/election";

const MAX_PROFILES_BYTES: u64 = 64 * 1024 * 1024;
const MAX_BAG_BYTES: u64 = 16 * 1024 * 1024;

/// Options that `fetch_profiles` and `pathfinder_active` can answer; the player has to set the others.
pub const IMPORTED: &[&str] = &[
    "highest_tier",
    "slayer_level",
    "enderman_collection",
    "pity_level",
    "echo_of_boxes",
    "echo_of_echoes",
    "catacombs_box",
    "bigger_box",
    "undead_fortune",
    "arthropod_fortune",
    "animal_fortune",
    "arcane_fortune",
    "miners_blessing",
    "gifts_from_the_departed",
    "boss_luck",
    "high_roller",
    "milestone",
    "nucleic_veins",
    "guardian_pet",
    "treasure_accessory",
    "animal_accessory",
    "pathfinder",
];

// Experience and shards needed for each level, from the NotEnoughUpdates repository.
const ZOMBIE_AND_SPIDER_EXP: [f64; 9] = [5., 15., 200., 1_000., 5_000., 20_000., 100_000., 400_000., 1_000_000.];
const SLAYER_EXP: [f64; 9] = [10., 30., 250., 1_500., 5_000., 20_000., 100_000., 400_000., 1_000_000.];
const VAMPIRE_EXP: [f64; 5] = [20., 75., 240., 840., 2_400.];
const UNCOMMON_SHARDS: [f64; 10] = [1., 3., 6., 10., 15., 21., 28., 36., 48., 64.];
const RARE_SHARDS: [f64; 10] = [1., 3., 6., 9., 13., 17., 22., 28., 36., 48.];
const LEGENDARY_SHARDS: [f64; 10] = [1., 2., 3., 5., 7., 9., 12., 15., 19., 24.];

/// Option, name of its attribute in the API and shards needed for each level.
const ATTRIBUTES: [(&str, &str, &[f64; 10]); 9] = [
    ("pity_level", "pity", &LEGENDARY_SHARDS),
    ("echo_of_echoes", "echo_of_echoes", &LEGENDARY_SHARDS),
    ("echo_of_boxes", "echo_of_boxes", &UNCOMMON_SHARDS),
    ("bigger_box", "bigger_box", &UNCOMMON_SHARDS),
    ("catacombs_box", "catacomb_box", &RARE_SHARDS),
    // The API kept the attribute's former name.
    ("undead_fortune", "humanoid_ruler", &RARE_SHARDS),
    ("arthropod_fortune", "arthropod_fortune", &RARE_SHARDS),
    ("animal_fortune", "animal_fortune", &RARE_SHARDS),
    ("arcane_fortune", "arcane_fortune", &RARE_SHARDS),
];

/// Lapis, Umber, Tungsten and Vanguard corpses needed for each Frozen Corpse Milestone.
const MILESTONES: [[f64; 4]; 7] = [
    [10., 0., 0., 0.],
    [25., 1., 1., 0.],
    [50., 5., 5., 0.],
    [100., 10., 10., 1.],
    [250., 25., 25., 5.],
    [500., 50., 50., 10.],
    [1_000., 100., 100., 20.],
];
const CORPSES: [&str; 4] = ["lapis", "umber", "tungsten", "vanguard"];

const BOSS_LUCK_BONUS: [f64; 5] = [0., 1., 3., 5., 10.];

/// Weakest first; the level of the option is the position, starting at 1.
const TREASURE_ACCESSORIES: [&str; 3] = ["TREASURE_TALISMAN", "TREASURE_RING", "TREASURE_ARTIFACT"];
const ANIMAL_ACCESSORIES: [&str; 4] = ["APPLICANT_STATEMENT", "STUDENT_STUDIES", "MASTER_THESIS", "PHD_GRIMOIRE"];

/// Experience from each level of a legendary pet to the next.
const LEGENDARY_PET_EXP: [u32; 99] = [
    660, 730, 800, 880, 960, 1050, 1150, 1260, 1380, 1510, 1650, 1800, 1960, 2130, 2310, 2500, 2700, 2920, 3160, 3420,
    3700, 4000, 4350, 4750, 5200, 5700, 6300, 7000, 7800, 8700, 9700, 10800, 12000, 13300, 14700, 16200, 17800, 19500,
    21300, 23200, 25200, 27400, 29800, 32400, 35200, 38200, 41400, 44800, 48400, 52200, 56200, 60400, 64800, 69400,
    74200, 79200, 84700, 90700, 97200, 104200, 111700, 119700, 128200, 137200, 146700, 156700, 167700, 179700, 192700,
    206700, 221700, 237700, 254700, 272700, 291700, 311700, 333700, 357700, 383700, 411700, 441700, 476700, 516700,
    561700, 611700, 666700, 726700, 791700, 861700, 936700, 1016700, 1101700, 1191700, 1286700, 1386700, 1496700,
    1616700, 1746700, 1886700,
];

/// A SkyBlock profile of the player.
#[derive(Clone, Debug, PartialEq)]
pub struct Profile {
    pub id: String,
    /// The fruit it is named after.
    pub name: String,
    /// The one the player used last.
    pub selected: bool,
    /// Answers to the options, each with a meter that asks for it. Parts hidden by the player's API settings are absent.
    pub values: Vec<(Meter, &'static str, f64)>,
}

/// The profiles of a player, or what went wrong in words for them.
pub fn fetch_profiles(username: &str, api_key: &str) -> Result<Vec<Profile>, String> {
    let username = username.trim();
    if username.is_empty() || username.len() > 16 || !username.chars().all(|c| c.is_ascii_alphanumeric() || c == '_') {
        return Err("Enter your Minecraft username: letters, digits and _, at most 16".into());
    }
    let api_key = api_key.trim();
    if api_key.is_empty() || !api_key.chars().all(|c| c.is_ascii_alphanumeric() || c == '-') {
        return Err("Enter your Hypixel API key".into());
    }

    let agent = agent();
    let player = get(&agent, &format!("{MOJANG_PLAYER_URL}/{username}"), None).map_err(|error| match error {
        ureq::Error::StatusCode(204 | 404) => format!("There is no Minecraft player named {username}"),
        error => format!("Mojang could not look up {username}: {error}"),
    })?;
    let uuid = player["id"].as_str().ok_or("Mojang gave an unexpected answer")?;

    let answer =
        get(&agent, &format!("{HYPIXEL_PROFILES_URL}?uuid={uuid}"), Some(api_key)).map_err(|error| match error {
            ureq::Error::StatusCode(403) => "Hypixel refused the API key: it may be wrong or expired".into(),
            ureq::Error::StatusCode(429) => "Too many requests with this API key, try again in a few minutes".into(),
            error => format!("Hypixel did not answer: {error}"),
        })?;
    let profiles = parse_profiles(&answer, uuid);
    if profiles.is_empty() { Err(format!("{username} has no SkyBlock profile")) } else { Ok(profiles) }
}

/// Whether the Pathfinder perk of Mayor Aatrox is active right now. Needs no API key.
pub fn pathfinder_active() -> Result<bool, String> {
    let answer = get(&agent(), HYPIXEL_ELECTION_URL, None).map_err(|error| error.to_string())?;
    parse_pathfinder(&answer).ok_or_else(|| "unexpected answer".into())
}

fn get(agent: &Agent, url: &str, api_key: Option<&str>) -> Result<Value, ureq::Error> {
    let mut request = agent.get(url);
    if let Some(key) = api_key {
        // Without redirects, the key cannot reach another server.
        request = request.header("API-Key", key).config().max_redirects(0).build();
    }
    request.call()?.body_mut().with_config().limit(MAX_PROFILES_BYTES).read_json()
}

fn parse_pathfinder(election: &Value) -> Option<bool> {
    let mayor = election["mayor"].as_object()?;
    let perks = mayor.get("perks").and_then(Value::as_array).into_iter().flatten();
    let minister_perk = mayor.get("minister").map(|minister| &minister["perk"]);
    Some(perks.chain(minister_perk).any(|perk| perk["name"] == "Pathfinder"))
}

fn parse_profiles(answer: &Value, uuid: &str) -> Vec<Profile> {
    let profiles = answer["profiles"].as_array().into_iter().flatten();
    profiles
        .filter_map(|profile| {
            let member = &profile["members"][uuid];
            Some(Profile {
                id: profile["profile_id"].as_str()?.into(),
                name: profile["cute_name"].as_str()?.into(),
                selected: profile["selected"] == true,
                values: member.is_object().then(|| member_values(member))?,
            })
        })
        .collect()
}

/// How many of these increasing amounts are reached.
fn level(amount: f64, needed: &[f64]) -> f64 {
    needed.iter().take_while(|needed| amount >= **needed).count() as f64
}

/// The number under a key; 0 when it is missing, because the API leaves out what was never done.
fn number(object: &Map<String, Value>, key: &str) -> f64 {
    object.get(key).and_then(Value::as_f64).unwrap_or(0.0)
}

fn member_values(member: &Value) -> Vec<(Meter, &'static str, f64)> {
    let mut values = Vec::new();

    if let Some(bosses) = member["slayer"]["slayer_bosses"].as_object() {
        for slayer in Slayer::ALL {
            let empty = Map::new();
            let boss = bosses.get(slayer.name()).and_then(Value::as_object).unwrap_or(&empty);
            let needed: &[f64] = match slayer {
                Slayer::Zombie | Slayer::Spider => &ZOMBIE_AND_SPIDER_EXP,
                Slayer::Vampire => &VAMPIRE_EXP,
                _ => &SLAYER_EXP,
            };
            let slayer_level = level(number(boss, "xp"), needed);
            values.push((Meter::Slayer(slayer), "slayer_level", slayer_level));
            if slayer == Slayer::Enderman {
                values.push((Meter::Experimentation, "enderman_collection", f64::from(slayer_level >= 8.0)));
            }
            // The API counts tiers from 0.
            let tiers = if slayer.has_tier_5() { 3..=5 } else { 3..=4 };
            if let Some(tier) = tiers.rev().find(|tier| number(boss, &format!("boss_kills_tier_{}", tier - 1)) > 0.0) {
                values.push((Meter::Slayer(slayer), "highest_tier", f64::from(tier)));
            }
        }
    }

    if let Some(stacks) = member["attributes"]["stacks"].as_object() {
        for (key, attribute, needed) in ATTRIBUTES {
            let meter = match key {
                "undead_fortune" => Meter::Slayer(Slayer::Zombie),
                "arthropod_fortune" => Meter::Slayer(Slayer::Spider),
                "animal_fortune" | "arcane_fortune" => Meter::Slayer(Slayer::Wolf),
                "catacombs_box" => Meter::Catacombs("f7"),
                _ => Meter::Nucleus,
            };
            values.push((meter, key, level(number(stacks, attribute), needed)));
        }
    }

    if let Some(nodes) = member["skill_tree"]["nodes"]["mining"].as_object() {
        values.push((Meter::Nucleus, "miners_blessing", number(nodes, "miners_blessing").min(1.0)));
        let gifts = number(nodes, "gifts_from_the_departed").min(100.0);
        values.push((Meter::Corpses, "gifts_from_the_departed", gifts));
    }

    if let Some(perks) = member["player_data"]["perks"].as_object() {
        let boss_luck = number(perks, "catacombs_boss_luck") as usize;
        values.push((Meter::Catacombs("f7"), "boss_luck", BOSS_LUCK_BONUS[boss_luck.min(BOSS_LUCK_BONUS.len() - 1)]));
        values.push((Meter::Nucleus, "high_roller", number(perks, "high_roller").min(1.0)));
    }

    if let Some(looted) = member["glacite_player_data"]["corpses_looted"].as_object() {
        let reached = |needed: &&[f64; 4]| {
            CORPSES.iter().zip(needed.iter()).all(|(corpse, needed)| number(looted, corpse) >= *needed)
        };
        values.push((Meter::Corpses, "milestone", MILESTONES.iter().take_while(reached).count() as f64));
    }

    if let Some(pets) = member["pets_data"]["pets"].as_array() {
        let moles = pets.iter().filter(|pet| pet["type"] == "MOLE");
        let nucleic_veins = moles.map(|mole| legendary_pet_level(mole["exp"].as_f64().unwrap_or(0.0)));
        // The pet gives 1% per level.
        values.push((Meter::Nucleus, "nucleic_veins", nucleic_veins.fold(0.0, f64::max)));
        let mythic_guardian = pets.iter().any(|pet| {
            pet["type"] == "GUARDIAN"
                && (pet["tier"] == "MYTHIC" || pet["tier"] == "LEGENDARY" && pet["heldItem"] == "PET_ITEM_TIER_BOOST")
        });
        values.push((Meter::Experimentation, "guardian_pet", f64::from(mythic_guardian)));
    }

    if let Some(bag) = member["inventory"]["bag_contents"]["talisman_bag"]["data"].as_str().and_then(unpack) {
        values.push((Meter::Catacombs("f7"), "treasure_accessory", best_item(&bag, &TREASURE_ACCESSORIES)));
        values.push((Meter::Slayer(Slayer::Wolf), "animal_accessory", best_item(&bag, &ANIMAL_ACCESSORIES)));
    }
    values
}

fn legendary_pet_level(mut exp: f64) -> f64 {
    let gained = LEGENDARY_PET_EXP.iter().take_while(|needed| {
        exp -= f64::from(**needed);
        exp >= 0.0
    });
    1.0 + gained.count() as f64
}

/// The NBT data of a bag, which the API gives compressed and in base64.
fn unpack(data: &str) -> Option<Vec<u8>> {
    let compressed = BASE64_STANDARD.decode(data).ok()?;
    let mut nbt = Vec::new();
    GzDecoder::new(compressed.as_slice()).take(MAX_BAG_BYTES).read_to_end(&mut nbt).ok()?;
    Some(nbt)
}

/// Position, from 1, of the last of these items that the bag contains, or 0.
fn best_item(nbt: &[u8], ids: &[&str]) -> f64 {
    let contains = |id: &str| {
        // A string tag named "id": type, length and text of the name, then length and text of the value.
        let mut tag = b"\x08\x00\x02id\x00".to_vec();
        tag.push(id.len() as u8);
        tag.extend_from_slice(id.as_bytes());
        nbt.windows(tag.len()).any(|window| window == tag)
    };
    ids.iter().rposition(|id| contains(id)).map_or(0.0, |index| index as f64 + 1.0)
}

#[cfg(test)]
mod tests {
    use std::collections::BTreeSet;
    use std::io::Write as _;

    use flate2::{Compression, write::GzEncoder};
    use serde_json::json;

    use super::*;
    use crate::data::options::{meters, options};

    fn bag(ids: &[&str]) -> String {
        let mut gzip = GzEncoder::new(Vec::new(), Compression::fast());
        for id in ids {
            gzip.write_all(b"\x08\x00\x02id\x00").unwrap();
            gzip.write_all(&[id.len() as u8]).unwrap();
            gzip.write_all(id.as_bytes()).unwrap();
        }
        BASE64_STANDARD.encode(gzip.finish().unwrap())
    }

    fn answer() -> Value {
        json!({"profiles": [
            {"profile_id": "1", "cute_name": "Apple", "selected": false, "members": {"me": {}}},
            {"profile_id": "2", "cute_name": "Lemon", "selected": true, "members": {"friend": {}, "me": {
                "slayer": {"slayer_bosses": {
                    "wolf": {"xp": 20_000, "boss_kills_tier_2": 9, "boss_kills_tier_3": 1},
                    "enderman": {"xp": 399_999.0, "boss_kills_tier_3": 4},
                    "vampire": {"xp": 2_400, "boss_kills_tier_4": 1},
                    "spider": {},
                }},
                "attributes": {"stacks": {"pity": 24, "echo_of_boxes": 35, "humanoid_ruler": 3}},
                "skill_tree": {"nodes": {"mining": {"gifts_from_the_departed": 40, "toggle_miners_blessing": true}}},
                "player_data": {"perks": {"catacombs_boss_luck": 4, "high_roller": 1}},
                "glacite_player_data": {"corpses_looted": {"lapis": 900, "umber": 60, "tungsten": 60, "vanguard": 4}},
                "pets_data": {"pets": [
                    {"type": "MOLE", "tier": "LEGENDARY", "exp": 1_390},
                    {"type": "GUARDIAN", "tier": "LEGENDARY", "heldItem": "PET_ITEM_TIER_BOOST"},
                ]},
                "inventory": {"bag_contents": {"talisman_bag": {
                    "data": bag(&["TREASURE_TALISMAN", "TREASURE_RING", "NOT_THE_PHD_GRIMOIRE", "APPLICANT_STATEMENT"])
                }}},
            }}},
            {"profile_id": "3", "cute_name": "Left", "members": {"friend": {}}},
        ]})
    }

    #[test]
    fn profile_answers_the_options() {
        let profiles = parse_profiles(&answer(), "me");
        assert_eq!(profiles.iter().map(|profile| profile.name.as_str()).collect::<Vec<_>>(), ["Apple", "Lemon"]);
        assert!(profiles[0].values.is_empty() && profiles[1].selected);

        let value = |meter: Meter, key: &str| {
            profiles[1].values.iter().find(|(m, k, _)| *m == meter && *k == key).map(|(_, _, value)| *value)
        };
        let slayer =
            |slayer| (value(Meter::Slayer(slayer), "slayer_level"), value(Meter::Slayer(slayer), "highest_tier"));
        assert_eq!(slayer(Slayer::Wolf), (Some(6.0), Some(4.0)));
        assert_eq!(slayer(Slayer::Enderman), (Some(7.0), Some(4.0)));
        assert_eq!(slayer(Slayer::Vampire), (Some(5.0), Some(5.0)));
        assert_eq!(slayer(Slayer::Spider), (Some(0.0), None));
        assert_eq!(value(Meter::Experimentation, "enderman_collection"), Some(0.0));
        assert_eq!(value(Meter::Nucleus, "pity_level"), Some(10.0));
        assert_eq!(value(Meter::Nucleus, "echo_of_boxes"), Some(7.0));
        assert_eq!(value(Meter::Nucleus, "echo_of_echoes"), Some(0.0));
        assert_eq!(value(Meter::Slayer(Slayer::Zombie), "undead_fortune"), Some(2.0));
        assert_eq!(value(Meter::Nucleus, "miners_blessing"), Some(0.0));
        assert_eq!(value(Meter::Corpses, "gifts_from_the_departed"), Some(40.0));
        assert_eq!(value(Meter::Catacombs("f7"), "boss_luck"), Some(10.0));
        assert_eq!(value(Meter::Nucleus, "high_roller"), Some(1.0));
        // Enough Lapis, Umber and Tungsten corpses for VI, but only enough Vanguard ones for IV.
        assert_eq!(value(Meter::Corpses, "milestone"), Some(4.0));
        assert_eq!(value(Meter::Nucleus, "nucleic_veins"), Some(3.0));
        assert_eq!(value(Meter::Experimentation, "guardian_pet"), Some(1.0));
        assert_eq!(value(Meter::Catacombs("f7"), "treasure_accessory"), Some(2.0));
        assert_eq!(value(Meter::Slayer(Slayer::Wolf), "animal_accessory"), Some(1.0));
    }

    #[test]
    fn every_imported_value_is_allowed_by_its_option() {
        let values = &parse_profiles(&answer(), "me")[1].values;
        for (meter, key, value) in values {
            let option = options(*meter).into_iter().find(|option| option.key == *key);
            assert!(option.is_some_and(|option| option.accepts(*value)), "{key} = {value}");
        }
        let mut keys: BTreeSet<_> = values.iter().map(|(_, key, _)| *key).collect();
        keys.insert("pathfinder");
        assert_eq!(keys, IMPORTED.iter().copied().collect());
        let asked: BTreeSet<_> = meters().iter().flat_map(|(_, meter)| options(*meter)).map(|o| o.key).collect();
        assert!(keys.is_subset(&asked));
    }

    #[test]
    fn pet_levels_end_at_100() {
        assert_eq!(legendary_pet_level(0.0), 1.0);
        assert_eq!(legendary_pet_level(659.0), 1.0);
        assert_eq!(legendary_pet_level(25_353_230.0), 100.0);
        assert_eq!(legendary_pet_level(9e9), 100.0);
    }

    #[test]
    fn pathfinder_counts_from_the_mayor_or_the_minister() {
        let perk = json!({"name": "Pathfinder"});
        assert_eq!(parse_pathfinder(&json!({"mayor": {"perks": [perk]}})), Some(true));
        assert_eq!(parse_pathfinder(&json!({"mayor": {"perks": [], "minister": {"perk": perk}}})), Some(true));
        assert_eq!(parse_pathfinder(&json!({"mayor": {"perks": [{"name": "EZPZ"}]}})), Some(false));
        assert_eq!(parse_pathfinder(&json!({"success": false})), None);
    }

    #[test]
    fn bad_input_is_refused_before_any_request() {
        assert!(fetch_profiles("../x", "key").unwrap_err().contains("username"));
        assert!(fetch_profiles("Notch", " ").unwrap_err().contains("API key"));
    }
}
