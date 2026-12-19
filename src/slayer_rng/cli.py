from .core.models import SlayerType
from .reports import compare_meter_strategies


def main() -> None:
    print(compare_meter_strategies(SlayerType.SPIDER, 1650))
    print(compare_meter_strategies(SlayerType.WOLF, 550))
