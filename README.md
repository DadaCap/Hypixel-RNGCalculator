# Slayer RNG

Hypixel SkyBlock RNG Meter calculator. It compares the items you can select on a meter, with live prices, for all of
them: Slayer, Catacombs, Crystal Nucleus, Frozen Corpses and Experimentation Table.

Install once with `pip install -e .`, then run it and answer the prompts:

```
python main.py
```

Press Enter to keep the default shown in brackets. To skip the prompts, pass your setup as arguments, starting with
the meter:

```
python main.py spider --tier 5
python main.py wolf --tier 4 --pity-level 10 --base-magic-find 200 --slayer-level 9 --animal-fortune 5 --pathfinder
python main.py m7 --score 305 --treasure-accessory 3 --boss-luck 10
python main.py nucleus --miners-blessing --high-roller
python main.py corpses --corpse vanguard --milestone 6
python main.py experimentation --enchanting-exp 1000000
```

`python main.py <meter> --help` lists the arguments of a meter. Every meter also takes `--pity-level` (Pity attribute,
Daemon Shard), 0 to 10.

In the table, CPE is coins per meter EXP, and the next column is coins per boss, run, bundle, corpse or game.
Gain is the part of that second value that comes from the meter, without the drops you would get anyway. BEST is the
item with the highest gain.

All values are averages over many drops. The Meter column says when to select the item:

- **Always:** keep it selected.
- **Up to X Exp, then when full:** deselect it when the stored EXP reaches X, and select it again when the meter is full.
- **When full:** only select it when the meter is full.

Deselecting can be better because a drop of the selected item resets the meter, while a drop of an item that is not
selected does not touch it. For a rare item, that loss outweighs the better chance from about half of the meter.

There is also a [Rust version](rust/README.md) with a window, which can import your profile from the Hypixel API.
[Download it for Windows](https://github.com/DadaCap/Hypixel-RNGCalculator/releases/latest).

## Slayer

Meters: `zombie`, `spider`, `wolf`, `enderman`, `blaze`, `vampire`.

| Prompt | Argument | Values | Default |
|---|---|---|---|
| Boss tier | `--tier` | 3 to 5; 3 or 4 for enderman and blaze | required |
| Highest tier ever completed | `--highest-tier` | from your tier | your tier |
| Magic Find shown in `/stats`, in the Rift for vampire | `--base-magic-find` | 0 to 500 | 0 |

### Final Magic Find

The `/stats` menu leaves out bonuses that only count against some mobs. The calculator adds the ones below to your
`/stats` value, up to the 500 cap, and only asks for those that apply to your boss. Yes/no arguments take no value.

| Bonus | Argument | Values | Magic Find | Boss |
|---|---|---|---|---|
| Slayer level | `--slayer-level` | 0 to 9 | +1 per level, +2 for the last one (level 9, or 5 for vampire) | all |
| Habanero Tactics, with Smoldering Polarization | `--habanero-tactics` | 0, 4, 5 | +1 per level | all but vampire |
| Wolf Fur Mixin | `--wolf-fur-mixin` | yes/no | +5 | all but vampire |
| Aatrox's Pathfinder perk | `--pathfinder` | yes/no | +20, on top of the +20 already in `/stats` | all but vampire |
| Extremely Real Shuriken | `--shuriken` | yes/no | +5 | all |
| Undead Fortune (Drowned Shard) | `--undead-fortune` | 0 to 10 | +0.5 per level | zombie |
| Mayfly Stew | `--mayfly-stew` | yes/no | +1 | zombie |
| Void Porridge | `--void-porridge` | yes/no | +1 | enderman |
| Flaming Hot Chilli | `--flaming-hot-chilli` | yes/no | +1 | blaze |
| Shriveled Bracelet | `--shriveled-bracelet` | yes/no | +5 | spider |
| Arthropod Fortune (Black Widow Shard) | `--arthropod-fortune` | 0 to 10 | +0.5 per level | spider |
| Spider Eye Soup | `--spider-eye-soup` | yes/no | +1 | spider |
| Animal Fortune (Wild Hog Shard) | `--animal-fortune` | 0 to 10 | +0.5 per level | wolf |
| Applicant's Statement, Student's Studies, Master's Thesis or PhD's Grimoire | `--animal-accessory` | 0 to 4 | +1 to +4 | wolf |
| Frogspawn Chowder | `--frogspawn-chowder` | yes/no | +1 | wolf |
| Arcane Fortune (Hideonwall Shard) | `--arcane-fortune` | 0 to 10 | +0.5 per level | wolf tier 5 |
| Spellweaver's Soup | `--spellweavers-soup` | yes/no | +1 | wolf tier 5 |

## Catacombs

Meters: `f1` to `f7`, and `m1` to `m7` for Master Mode. The calculator simulates the rolls of the best chest (Obsidian up
to floor 4, Bedrock from floor 5), assumes you claim it, and deducts what the item adds to the chest price.

| Prompt | Argument | Values | Default |
|---|---|---|---|
| Average Dungeon Score | `--score` | 270 to 323; from 300 on F5, F6, F7, M5 and M6 | 300 |
| Treasure Talisman, Ring or Artifact | `--treasure-accessory` | 0 to 3 | 0 |
| Boss Luck perk bonus | `--boss-luck` | 0, 1, 3, 5, 10 | 0 |
| Catacombs Box (Hideongeon Shard) | `--catacombs-box` | 0 to 10 | 0 |
| Echo of Boxes (Cuboa Shard) | `--echo-of-boxes` | 0 to 10 | 0 |
| Echo of Echoes (Tiamat Shard) | `--echo-of-echoes` | 0 to 10 | 0 |

## Crystal Nucleus

Meter: `nucleus`. The options add loot rolls to the bundle.

| Prompt | Argument | Values | Default |
|---|---|---|---|
| Miner's Blessing | `--miners-blessing` | yes/no | no |
| High Roller | `--high-roller` | yes/no | no |
| Mole pet's Nucleic Veins, in % | `--nucleic-veins` | 0 to 100 | 0 |
| Bigger Box (Hideoncave Shard) | `--bigger-box` | 0 to 10 | 0 |
| Echo of Boxes (Cuboa Shard) | `--echo-of-boxes` | 0 to 10 | 0 |
| Echo of Echoes (Tiamat Shard) | `--echo-of-echoes` | 0 to 10 | 0 |

## Frozen Corpses

Meter: `corpses`. It assumes you only loot one type of corpse.

| Prompt | Argument | Values | Default |
|---|---|---|---|
| Corpse type | `--corpse` | `lapis`, `tungsten`, `umber`, `vanguard` | required |
| Gifts from the Departed, +1 with a Blue Cheese Goblin Omelette | `--gifts-from-the-departed` | 0 to 101 | 0 |
| Frozen Corpse Milestone | `--milestone` | 0 to 7 | 0 |

## Experimentation Table

Meter: `experimentation`. Only Metaphysical Superpairs, the one stake with known odds.

| Prompt | Argument | Values | Default |
|---|---|---|---|
| Enchanting XP gained per Superpairs | `--enchanting-exp` | 400,000 or more | required |
| Mythic Guardian pet | `--guardian-pet` | yes/no | no |
| Enderman Slayer level 8 | `--enderman-collection` | yes/no | no |

## Accuracy

Data comes from the [Hypixel SkyBlock Wiki](https://hypixelskyblock.minecraft.wiki/w/RNG_Meters) (SkyBlock 0.27.3,
December 2026). The wiki itself is unsure about these points:

- how Magic Find combines with the meter bonus of slayers;
- some required Dungeon Scores;
- the Blaze meter: its menu on the wiki predates 0.27.3, so every drop of the boss is listed;
- Superpairs odds, taken here as the chance per game;
- Dead Man's Chestplate from Vanguard corpses, left out because its weight is unknown;
- the EXP that the Precious Pearl needs: 50,000 in the menu, which is used here, but 35,000 in a table.

The meter applies to every roll of a Crystal Nucleus Bundle, not only to the first one: a Hypixel admin
[confirmed it](https://hypixelskyblock.minecraft.wiki/w/RNG_Meters#Trivia). When one action gives several copies of an
item, only one is counted, which slightly undervalues common Nucleus and corpse items.

The meter is assumed to store EXP while no item is selected, and to keep it when you change the selection.

Wolf leaves out ten tier V drops. Items without a market price, such as Gemstone Crystals, count as 0 coins.

For development: `pip install --group dev`, then `pytest` and `ruff check .`.
