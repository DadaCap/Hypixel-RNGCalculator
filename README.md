# Slayer RNG

Hypixel SkyBlock Slayer RNG Meter calculator.

Install once with `pip install -e .`, then give your slayer and tier:

```
python main.py spider --tier 5
python main.py wolf --tier 4 --magic-find 200 --pity-level 10 --fortune-level 5
```

Bonuses default to 0. Run `python main.py --help` to see them all.

For development: `pip install --group dev`, then `pytest` and `ruff check .`.
