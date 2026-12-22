//! The settings file. The API key is not in it: the system's credential store keeps it.

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::{env, fs, io};

use rng_meter::data::options::{meters, options};
use serde_json::{Map, Value, json};

use crate::appearance::Appearance;
use crate::settings::{Id, id};

/// A SkyBlock profile and the answers it gives.
#[derive(Clone, Debug, PartialEq)]
pub struct Profile {
    pub id: String,
    pub name: String,
    pub values: HashMap<Id, f64>,
}

#[derive(Debug, Default, PartialEq)]
pub struct Saved {
    pub appearance: Appearance,
    pub username: String,
    pub profiles: Vec<Profile>,
    /// Id of the profile in use.
    pub profile: String,
    pub answers: HashMap<Id, f64>,
}

impl Saved {
    pub fn current_profile(&self) -> Option<&Profile> {
        self.profiles.iter().find(|profile| profile.id == self.profile)
    }
}

pub fn path() -> Option<PathBuf> {
    let folder = env::var_os("APPDATA")
        .or_else(|| env::var_os("XDG_CONFIG_HOME"))
        .map(PathBuf::from)
        .or_else(|| Some(PathBuf::from(env::var_os("HOME")?).join(".config")))?;
    Some(folder.join("RNG Meter Calculator").join("settings.json"))
}

/// The saved settings, or the default ones with the reason when the file cannot be used.
pub fn load(path: &Path) -> (Saved, Option<String>) {
    let text = match fs::read_to_string(path) {
        Ok(text) => text,
        Err(error) if error.kind() == io::ErrorKind::NotFound => return (Saved::default(), None),
        Err(error) => return (Saved::default(), Some(format!("Your settings could not be read: {error}"))),
    };
    match serde_json::from_str(&text) {
        Ok(json) => (from_json(&json), None),
        Err(error) => {
            // The next save replaces the file, so a copy of it is kept.
            let copy = path.with_extension("broken.json");
            let kept = fs::copy(path, &copy).map_or_else(
                |error| format!("it could not be copied: {error}"),
                |_| format!("a copy is in {}", copy.display()),
            );
            (Saved::default(), Some(format!("Your settings file is damaged ({error}); {kept}")))
        }
    }
}

/// Writes next to the file first, so that a crash cannot leave half of it.
pub fn save(path: &Path, saved: &Saved) -> io::Result<()> {
    if let Some(folder) = path.parent() {
        fs::create_dir_all(folder)?;
    }
    let new = path.with_extension("new.json");
    fs::write(&new, format!("{:#}\n", to_json(saved)))?;
    fs::rename(new, path)
}

fn values_to_json(values: &HashMap<Id, f64>) -> Value {
    values.iter().map(|((scope, key), value)| (format!("{scope}.{key}"), json!(value))).collect::<Map<_, _>>().into()
}

fn to_json(saved: &Saved) -> Value {
    let profiles = saved
        .profiles
        .iter()
        .map(|profile| json!({"id": profile.id, "name": profile.name, "values": values_to_json(&profile.values)}));
    json!({
        "theme": saved.appearance.name(),
        "username": saved.username,
        "profile": saved.profile,
        "profiles": profiles.collect::<Vec<_>>(),
        "answers": values_to_json(&saved.answers),
    })
}

/// Leaves out what the options do not accept, such as values of another version.
fn values_from_json(json: &Value) -> HashMap<Id, f64> {
    meters()
        .into_iter()
        .flat_map(|(_, meter)| options(meter).into_iter().map(move |option| (id(meter, option.key), option)))
        .filter_map(|((scope, key), option)| {
            let value = json[format!("{scope}.{key}")].as_f64()?;
            option.accepts(value).then_some(((scope, key), value))
        })
        .collect()
}

fn from_json(json: &Value) -> Saved {
    let text = |json: &Value| json.as_str().unwrap_or_default().to_string();
    let profiles = json["profiles"].as_array().into_iter().flatten();
    Saved {
        appearance: Appearance::ALL
            .into_iter()
            .find(|appearance| json["theme"] == appearance.name())
            .unwrap_or_default(),
        username: text(&json["username"]),
        profile: text(&json["profile"]),
        profiles: profiles
            .map(|profile| Profile {
                id: text(&profile["id"]),
                name: text(&profile["name"]),
                values: values_from_json(&profile["values"]),
            })
            .collect(),
        answers: values_from_json(&json["answers"]),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn folder(name: &str) -> PathBuf {
        let folder = env::temp_dir().join(format!("rng-meter-{name}-{}", std::process::id()));
        fs::create_dir_all(&folder).unwrap();
        folder
    }

    #[test]
    fn settings_are_read_back() {
        let folder = folder("saved");
        let path = folder.join("new folder").join("settings.json");
        assert_eq!(load(&path), (Saved::default(), None));
        let saved = Saved {
            appearance: Appearance::Oled,
            username: "Someone".into(),
            profile: "2".into(),
            profiles: vec![Profile {
                id: "2".into(),
                name: "Lemon".into(),
                values: HashMap::from([(("wolf", "slayer_level"), 7.0)]),
            }],
            answers: HashMap::from([(("slayers", "base_magic_find"), 212.5), (("wolf", "tier"), 4.0)]),
        };
        save(&path, &saved).unwrap();
        save(&path, &saved).unwrap();
        assert_eq!(load(&path), (saved, None));
        fs::remove_dir_all(folder).unwrap();
    }

    #[test]
    fn a_damaged_file_is_kept_and_wrong_values_are_ignored() {
        let folder = folder("damaged");
        let path = folder.join("settings.json");
        fs::write(&path, "{\"theme\": ").unwrap();
        let (saved, warning) = load(&path);
        assert_eq!(saved, Saved::default());
        assert!(warning.unwrap().contains("copy"));
        assert_eq!(fs::read_to_string(folder.join("settings.broken.json")).unwrap(), "{\"theme\": ");
        fs::remove_dir_all(folder).unwrap();

        let json = json!({"theme": "Pink", "answers": {"wolf.tier": 9, "wolf.slayer_level": 3, "x.y": 1}});
        assert_eq!(from_json(&json).answers, HashMap::from([(("wolf", "slayer_level"), 3.0)]));
        assert_eq!(from_json(&json).appearance, Appearance::Dark);
    }
}
