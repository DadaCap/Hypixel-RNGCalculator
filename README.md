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
python main.py wolf --tier 4 --magic-find 200 --pity-level 10 --fortune-level 5
```

| Prompt | Argument | Values | Default |
|---|---|---|---|
| Slayer | `spider` or `wolf` | | required |
| Boss tier | `--tier` | 3 to 5 | required |
| Magic Find against this boss, without the Fortune level below | `--magic-find` | 0 or more | 0 |
| Pity level (Daemon Shard) | `--pity-level` | 0 to 10 | 0 |
| Arthropod Fortune (Black Widow Shard) for spider, Animal Fortune (Wild Hog Shard) for wolf | `--fortune-level` | 0 to 10 | 0 |
| Highest tier ever completed | `--highest-tier` | your tier to 5 | your tier |

For development: `pip install --group dev`, then `pytest` and `ruff check .`.
