import argparse
import sys
from collections.abc import Callable
from dataclasses import replace

from .core.models import SlayerType
from .core.setup import MAX_SHARD_LEVEL, SLAYER_EXP_BY_TIER, SlayerSetup
from .reports import compare_meter_strategies


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Compare what to select on your Slayer RNG meter.")
    parser.add_argument("slayer", choices=[slayer.value for slayer in SlayerType])
    parser.add_argument("--tier", type=int, required=True, help="boss tier you farm (3 to 5)")
    parser.add_argument(
        "--magic-find", type=float, default=0, help="total against this boss, without --fortune-level (default: 0)"
    )
    parser.add_argument("--pity-level", type=int, default=0, help="Pity, from Daemon Shards (0 to 10, default: 0)")
    parser.add_argument(
        "--fortune-level",
        type=int,
        default=0,
        help="Arthropod Fortune (Black Widow Shard) for spider, "
        "Animal Fortune (Wild Hog Shard) for wolf (0 to 10, default: 0)",
    )
    parser.add_argument("--highest-tier", type=int, help="highest tier you have ever completed (default: --tier)")
    return parser


def _ask(question: str, build: Callable[[str], SlayerSetup]) -> SlayerSetup:
    """Ask until the answer gives a valid setup."""
    while True:
        try:
            return build(input(f"{question}: ").strip().lower())
        except ValueError as error:
            print(f"  Invalid answer: {error}")


def _ask_setup() -> SlayerSetup:
    names = ", ".join(slayer.value for slayer in SlayerType)
    highest = max(SLAYER_EXP_BY_TIER)
    setup = _ask(f"Slayer ({names})", lambda answer: SlayerSetup(SlayerType(answer), highest))
    fortune = {
        SlayerType.SPIDER: "Arthropod Fortune level, from Black Widow Shards",
        SlayerType.WOLF: "Animal Fortune level, from Wild Hog Shards",
    }[setup.slayer]

    setup = _ask(f"Boss tier ({min(SLAYER_EXP_BY_TIER)} to {highest})", lambda a: replace(setup, tier=int(a)))
    setup = _ask("Magic Find against this boss [0]", lambda a: replace(setup, magic_find=float(a or 0)))
    setup = _ask(
        f"Pity level, from Daemon Shards (0 to {MAX_SHARD_LEVEL}) [0]", lambda a: replace(setup, pity_level=int(a or 0))
    )
    setup = _ask(f"{fortune} (0 to {MAX_SHARD_LEVEL}) [0]", lambda a: replace(setup, fortune_level=int(a or 0)))
    return _ask(
        f"Highest tier ever completed [{setup.tier}]", lambda a: replace(setup, highest_tier=int(a) if a else None)
    )


def _parse_setup() -> SlayerSetup:
    parser = _parser()
    options = vars(parser.parse_args())
    try:
        return SlayerSetup(SlayerType(options.pop("slayer")), **options)
    except ValueError as error:
        parser.error(str(error))


def main() -> None:
    """Read the setup from the arguments, or ask for it when there are none."""
    if len(sys.argv) > 1:
        setup = _parse_setup()
    else:
        try:
            setup = _ask_setup()
        except (EOFError, KeyboardInterrupt):
            sys.exit("\nCancelled.")
    print(compare_meter_strategies(setup))
