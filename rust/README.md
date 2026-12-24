# RNG Meter in Rust

A Rust version of the Python calculator in this repository, with a command line and a window made with
[GPUI](https://gpui.rs) and [GPUI Kit](https://gpui-kit.com).

Windows programs are on the [releases page](https://github.com/DadaCap/Hypixel-RNGCalculator/releases/latest). They are not signed, so Windows may show a warning the first time.

## Build

You need Rust and, on Windows, the Visual Studio C++ tools.

```powershell
cargo run --release -p rng-meter-app                        # window
cargo run --release -p rng-meter                            # command line, asks for each value
cargo run --release -p rng-meter -- m7 --score 305          # command line with arguments
```

The programs are then in `target/release`: `rng-meter-app.exe` and `rng-meter.exe`.

- `calculator`: game data, calculations, prices and command line. `src/data/options.rs` lists what each meter asks; the
  command line and the window are both built from it.
  `src/profile.rs` imports a profile from the Hypixel API.
- `app`: the window. `src/store.rs` saves its settings.

## Settings

The Settings page of the window, at the bottom of the list of meters, has:

- **Theme:** Light, Dark (default) or OLED, which is the dark theme on pure black.
- **Account:** your Minecraft username, [Hypixel API key](https://developer.hypixel.net) and SkyBlock profile. The
  window then imports, at every start, slayer levels and highest tiers, shard levels, Heart of the Mountain and Essence
  Shop perks, the Frozen Corpse Milestone, the Mole and Guardian pets, and the treasure and animal accessories. The
  Pathfinder perk comes from the current mayor and needs no key.
- **What Hypixel can't tell:** Magic Find, average Dungeon Score, food and so on.

A value that you set yourself wins over the imported one until you undo it. Parts that your in-game API settings hide
are not imported. The level of Gifts from the Departed does not count a Blue Cheese Goblin Omelette: add 1 if you use it.

Settings are saved in `%APPDATA%\RNG Meter Calculator\settings.json`. The API key is not in that file: Windows
Credential Manager keeps it, and "Forget API key" deletes it. The command line does not use these settings.

## Tests

`cargo test -p rng-meter` compares 102 setups, over every meter, with the results of the Python version. After a change
to the Python calculations or data, update the Rust code and create the expected results again from the repository root:

```powershell
python rust/calculator/tests/make_reference.py
```

## Release

Set the new `version` in `Cargo.toml`, run `cargo check` to update `Cargo.lock`, commit both, then push a tag with the
same version:

```powershell
git tag v0.2.0
git push origin main v0.2.0
```

GitHub then runs the tests, builds the Windows programs and publishes the release (`.github/workflows/release.yml`).
