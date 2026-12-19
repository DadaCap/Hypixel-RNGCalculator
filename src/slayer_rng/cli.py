import argparse
import sys
from collections.abc import Callable
from dataclasses import replace

from .core.models import SlayerType
from .core.setup import MAX_PITY_LEVEL, SLAYER_EXP_BY_TIER, SlayerSetup
from .data.magic_find import MAGIC_FIND_BONUSES, MagicFindBonus, bonuses_for
from .reports import compare_meter_strategies

_YES_NO = {"": 0, "n": 0, "no": 0, "y": 1, "yes": 1}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Compare what to select on your Slayer RNG meter. Run without arguments to be asked for each value."
    )
    parser.add_argument("slayer", choices=[slayer.value for slayer in SlayerType])
    parser.add_argument("--tier", type=int, required=True, help="boss tier you farm (3 to 5)")
    parser.add_argument("--highest-tier", type=int, help="highest tier you have ever completed (default: --tier)")
    parser.add_argument("--pity-level", type=int, default=0, help="Pity, from Daemon Shards (0 to 10, default: 0)")
    parser.add_argument("--base-magic-find", type=float, default=0, help="Magic Find shown in /stats (default: 0)")

    group = parser.add_argument_group("Magic Find bonuses not shown in /stats")
    for bonus in MAGIC_FIND_BONUSES:
        flag = "--" + bonus.key.replace("_", "-")
        scope = f"{bonus.slayer.value} only, " if bonus.slayer else ""
        if bonus.min_tier > min(SLAYER_EXP_BY_TIER):
            scope += f"tier {bonus.min_tier} only, "
        if bonus.is_toggle:
            group.add_argument(flag, action="store_const", const=1, help=f"{bonus.label} ({scope}default: no)")
        else:
            group.add_argument(
                flag, type=int, metavar="LEVEL", help=f"{bonus.label} ({scope}{bonus.levels}, default: 0)"
            )
    return parser


def _ask(question: str, build: Callable[[str], SlayerSetup]) -> SlayerSetup:
    """Ask until the answer gives a valid setup."""
    while True:
        try:
            return build(input(f"{question}: ").strip().lower())
        except ValueError as error:
            print(f"  Invalid answer: {error}")


def _ask_bonus(setup: SlayerSetup, bonus: MagicFindBonus) -> SlayerSetup:
    def with_level(level: int) -> SlayerSetup:
        return replace(setup, magic_find_bonuses={**setup.magic_find_bonuses, bonus.key: level})

    def from_yes_no(answer: str) -> SlayerSetup:
        if answer not in _YES_NO:
            raise ValueError("answer y or n")
        return with_level(_YES_NO[answer])

    if bonus.is_toggle:
        return _ask(f"{bonus.label} (y/n) [n]", from_yes_no)
    return _ask(f"{bonus.label} ({bonus.levels}) [0]", lambda answer: with_level(int(answer or 0)))


def _ask_setup() -> SlayerSetup:
    names = ", ".join(slayer.value for slayer in SlayerType)
    lowest, highest = min(SLAYER_EXP_BY_TIER), max(SLAYER_EXP_BY_TIER)
    setup = _ask(f"Slayer ({names})", lambda a: SlayerSetup(SlayerType(a), highest))
    setup = _ask(f"Boss tier ({lowest} to {highest})", lambda a: replace(setup, tier=int(a)))
    setup = _ask(
        f"Highest tier ever completed [{setup.tier}]", lambda a: replace(setup, highest_tier=int(a) if a else None)
    )
    setup = _ask(
        f"Pity level, from Daemon Shards (0 to {MAX_PITY_LEVEL}) [0]", lambda a: replace(setup, pity_level=int(a or 0))
    )
    setup = _ask("Magic Find shown in /stats [0]", lambda a: replace(setup, base_magic_find=float(a or 0)))
    for bonus in bonuses_for(setup.slayer, setup.tier):
        setup = _ask_bonus(setup, bonus)
    return setup


def _parse_setup() -> SlayerSetup:
    parser = _parser()
    options = vars(parser.parse_args())
    levels = {bonus.key: options.pop(bonus.key) for bonus in MAGIC_FIND_BONUSES}
    options["magic_find_bonuses"] = {key: level for key, level in levels.items() if level is not None}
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
    print(f"Final Magic Find: {setup.final_magic_find:g}")
    print(compare_meter_strategies(setup))
