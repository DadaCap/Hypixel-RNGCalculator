from slayer_rng import SlayerType, build_selection_plan, compare_meter_strategies, format_selection_plan

if __name__ == "__main__":
    print(compare_meter_strategies(SlayerType.SPIDER, 1650))
    print(compare_meter_strategies(SlayerType.WOLF, 550))
