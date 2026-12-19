# Slayer RNG

Hypixel SkyBlock Slayer RNG Meter calculator.

Install once with `pip install -e .`, then run it and answer the prompts:

```
python main.py
```

Press Enter to keep the default shown in brackets. To skip the prompts, pass your setup as arguments; the slayer and
`--tier` are then required:

```
python main.py spider --tier 5
python main.py wolf --tier 4 --pity-level 10 --base-magic-find 200 --slayer-level 9 --animal-fortune 5 --pathfinder
```

| Prompt | Argument | Values | Default |
|---|---|---|---|
| Slayer | `spider` or `wolf` | | required |
| Boss tier | `--tier` | 3 to 5 | required |
| Highest tier ever completed | `--highest-tier` | your tier to 5 | your tier |
| Pity level (Daemon Shard) | `--pity-level` | 0 to 10 | 0 |
| Magic Find shown in `/stats` | `--base-magic-find` | 0 to 500 | 0 |

## Final Magic Find

The `/stats` menu leaves out bonuses that only count against some mobs. The calculator adds the ones below to your
`/stats` value, up to the 500 cap, and only asks for those that apply to your boss. Yes/no arguments take no value.

| Bonus | Argument | Values | Magic Find | Boss |
|---|---|---|---|---|
| Slayer level | `--slayer-level` | 0 to 9 | +1 per level, +2 for level 9 | both |
| Habanero Tactics, with Smoldering Polarization | `--habanero-tactics` | 0, 4, 5 | +1 per level | both |
| Wolf Fur Mixin | `--wolf-fur-mixin` | yes/no | +5 | both |
| Aatrox's Pathfinder perk | `--pathfinder` | yes/no | +20, on top of the +20 already in `/stats` | both |
| Extremely Real Shuriken | `--shuriken` | yes/no | +5 | both |
| Shriveled Bracelet | `--shriveled-bracelet` | yes/no | +5 | spider |
| Arthropod Fortune (Black Widow Shard) | `--arthropod-fortune` | 0 to 10 | +0.5 per level | spider |
| Spider Eye Soup | `--spider-eye-soup` | yes/no | +1 | spider |
| Animal Fortune (Wild Hog Shard) | `--animal-fortune` | 0 to 10 | +0.5 per level | wolf |
| Applicant's Statement, Student's Studies, Master's Thesis or PhD's Grimoire | `--animal-accessory` | 0 to 4 | +1 to +4 | wolf |
| Frogspawn Chowder | `--frogspawn-chowder` | yes/no | +1 | wolf |
| Arcane Fortune (Hideonwall Shard) | `--arcane-fortune` | 0 to 10 | +0.5 per level | wolf tier 5 |
| Spellweaver's Soup | `--spellweavers-soup` | yes/no | +1 | wolf tier 5 |

Source: [Magic Find](https://hypixelskyblock.minecraft.wiki/w/Magic_Find) on the Hypixel SkyBlock Wiki.

For development: `pip install --group dev`, then `pytest` and `ruff check .`.
