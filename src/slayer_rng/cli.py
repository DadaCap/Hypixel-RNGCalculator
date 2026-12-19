import argparse
import sys
from collections.abc import Callable, Sequence
from dataclasses import MISSING, Field, fields, replace
from functools import partial
from typing import Any

from .core.catacombs import CatacombsSetup
from .core.experimentation import ExperimentationSetup
from .core.mining import CorpseSetup, NucleusSetup
from .core.models import SlayerType
from .core.setup import MAX_PITY_LEVEL, SLAYER_EXP_BY_TIER, MeterSetup, SlayerSetup, describe_levels
from .data.catacombs import FLOOR_LOOT
from .data.magic_find import MAGIC_FIND_BONUSES, MagicFindBonus, bonuses_for
from .reports import compare_meter_strategies

_SLAYERS = {slayer.value: slayer for slayer in SlayerType}
# Every other meter: what it is, and how to build its setup from its options.
_METERS: dict[str, tuple[str, type[MeterSetup], Callable[..., MeterSetup]]] = {
    **{floor: ("Catacombs floor", CatacombsSetup, partial(CatacombsSetup, floor)) for floor in FLOOR_LOOT},
    "nucleus": ("Crystal Nucleus", NucleusSetup, NucleusSetup),
    "corpses": ("Frozen Corpses", CorpseSetup, CorpseSetup),
    "experimentation": ("Experimentation Table", ExperimentationSetup, ExperimentationSetup),
}
_METER_NAMES = (
    f"{', '.join(_SLAYERS)}, f1 to f7, m1 to m7, {', '.join(name for name in _METERS if name not in FLOOR_LOOT)}"
)
_YES_NO = {"": 0, "n": 0, "no": 0, "y": 1, "yes": 1}


def _options(setup_class: type[MeterSetup]) -> list[Field]:
    """Fields the player answers, Pity last."""
    options = [setup_field for setup_field in fields(setup_class) if "label" in setup_field.metadata]
    return sorted(options, key=lambda setup_field: setup_field.name == "pity_level")


def _value_type(setup_field: Field) -> Callable[[str], Any]:
    levels = setup_field.metadata.get("levels")
    return float if levels is None else type(levels[0])


def _is_toggle(levels: Sequence[Any] | None) -> bool:
    return levels == (0, 1)


def _flag(name: str) -> str:
    return "--" + name.replace("_", "-")


def _add_slayer_arguments(parser: argparse.ArgumentParser, slayer: SlayerType) -> None:
    tiers = list(SLAYER_EXP_BY_TIER[slayer])
    parser.add_argument("--tier", type=int, required=True, help=f"boss tier you farm ({tiers[0]} to {tiers[-1]})")
    parser.add_argument("--highest-tier", type=int, help="highest tier you have ever completed (default: --tier)")
    parser.add_argument("--pity-level", type=int, default=0, help="Pity, from Daemon Shards (0 to 10, default: 0)")
    parser.add_argument("--base-magic-find", type=float, default=0, help="Magic Find shown in /stats (default: 0)")

    group = parser.add_argument_group("Magic Find bonuses not shown in /stats")
    for bonus in MAGIC_FIND_BONUSES:
        if slayer not in bonus.slayers:
            continue
        scope = f"tier {bonus.min_tier} only, " if bonus.min_tier > tiers[0] else ""
        if bonus.is_toggle:
            group.add_argument(
                _flag(bonus.key), action="store_const", const=1, help=f"{bonus.label} ({scope}default: no)"
            )
        else:
            group.add_argument(
                _flag(bonus.key),
                type=int,
                metavar="LEVEL",
                help=f"{bonus.label} ({scope}{bonus.levels}, default: 0)",
            )


def _add_option_arguments(parser: argparse.ArgumentParser, setup_class: type[MeterSetup]) -> None:
    for setup_field in _options(setup_class):
        levels = setup_field.metadata.get("levels")
        label = setup_field.metadata["label"].replace("%", "%%")
        if _is_toggle(levels):
            parser.add_argument(_flag(setup_field.name), action="store_const", const=1, default=0, help=label)
            continue
        details = [] if levels is None else [describe_levels(levels)]
        required = setup_field.default is MISSING
        if not required:
            details.append(f"default: {setup_field.default}")
        parser.add_argument(
            _flag(setup_field.name),
            type=_value_type(setup_field),
            required=required,
            default=None if required else setup_field.default,
            metavar="VALUE",
            help=f"{label} ({', '.join(details)})" if details else label,
        )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Compare what to select on your RNG meter. Run without arguments to be asked for each value."
    )
    meters = parser.add_subparsers(dest="meter", required=True, metavar="meter", help=_METER_NAMES)
    for name, slayer in _SLAYERS.items():
        _add_slayer_arguments(meters.add_parser(name), slayer)
    for name, (description, setup_class, _) in _METERS.items():
        _add_option_arguments(meters.add_parser(name, description=description), setup_class)
    return parser


def _ask[T](question: str, build: Callable[[str], T]) -> T:
    """Ask until the answer is valid."""
    while True:
        try:
            return build(input(f"{question}: ").strip().lower())
        except ValueError as error:
            print(f"  Invalid answer: {error}")


def _yes_no(answer: str) -> int:
    if answer not in _YES_NO:
        raise ValueError("answer y or n")
    return _YES_NO[answer]


def _ask_bonus(setup: SlayerSetup, bonus: MagicFindBonus) -> SlayerSetup:
    def with_level(level: int) -> SlayerSetup:
        return replace(setup, magic_find_bonuses={**setup.magic_find_bonuses, bonus.key: level})

    if bonus.is_toggle:
        return _ask(f"{bonus.label} (y/n) [n]", lambda answer: with_level(_yes_no(answer)))
    return _ask(f"{bonus.label} ({bonus.levels}) [0]", lambda answer: with_level(int(answer or 0)))


def _ask_slayer_setup(slayer: SlayerType) -> SlayerSetup:
    lowest, highest = min(SLAYER_EXP_BY_TIER[slayer]), max(SLAYER_EXP_BY_TIER[slayer])
    setup = _ask(f"Boss tier ({lowest} to {highest})", lambda a: SlayerSetup(slayer, int(a)))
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


def _ask_option_setup(name: str) -> MeterSetup:
    _, setup_class, build = _METERS[name]
    answers: dict[str, Any] = {}

    def with_answer(setup_field: Field, answer: str) -> MeterSetup:
        if _is_toggle(setup_field.metadata.get("levels")):
            value = _yes_no(answer)
        elif not answer and setup_field.default is not MISSING:
            value = setup_field.default
        else:
            value = _value_type(setup_field)(answer)
        setup = build(**answers, **{setup_field.name: value})
        answers[setup_field.name] = value
        return setup

    for setup_field in _options(setup_class):
        levels = setup_field.metadata.get("levels")
        question = setup_field.metadata["label"]
        if _is_toggle(levels):
            question += " (y/n) [n]"
        else:
            question += f" ({describe_levels(levels)})" if levels is not None else ""
            question += f" [{setup_field.default}]" if setup_field.default is not MISSING else ""
        setup = _ask(question, partial(with_answer, setup_field))
    return setup


def _meter_name(answer: str) -> str:
    if answer not in _SLAYERS and answer not in _METERS:
        raise ValueError("pick one of the listed meters")
    return answer


def _ask_setup() -> MeterSetup:
    name = _ask(f"Meter ({_METER_NAMES})", _meter_name)
    return _ask_slayer_setup(_SLAYERS[name]) if name in _SLAYERS else _ask_option_setup(name)


def _parse_setup() -> MeterSetup:
    parser = _parser()
    options = vars(parser.parse_args())
    name = options.pop("meter")
    try:
        if name in _METERS:
            return _METERS[name][2](**options)
        bonus_keys = {bonus.key for bonus in MAGIC_FIND_BONUSES} & options.keys()
        levels = {key: options.pop(key) for key in bonus_keys}
        options["magic_find_bonuses"] = {key: level for key, level in levels.items() if level is not None}
        return SlayerSetup(_SLAYERS[name], **options)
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
    if isinstance(setup, SlayerSetup):
        print(f"Final Magic Find: {setup.final_magic_find:g}")
    print(compare_meter_strategies(setup))
