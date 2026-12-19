import argparse

from .core.models import SlayerType
from .core.setup import SlayerSetup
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


def main() -> None:
    parser = _parser()
    options = vars(parser.parse_args())
    try:
        setup = SlayerSetup(SlayerType(options.pop("slayer")), **options)
    except ValueError as error:
        parser.error(str(error))
    print(compare_meter_strategies(setup))
