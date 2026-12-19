"""Best available price of an item."""

from dataclasses import dataclass

from ..core.models import MeterDrop, SlayerItem
from .price_sources import (
    SKYHELPER_CACHE_TTL_SECONDS,
    fetch_auction_price,
    fetch_bazaar_prices,
    fetch_skyhelper_prices,
)


@dataclass
class PriceBundle:
    """Price tables keyed by market id."""

    skyhelper: dict[str, float]
    bazaar: dict[str, float]


def _market_id(skyblock_id: str) -> str:
    return skyblock_id.replace(";", "_")


def get_prices(cache: bool = True, cache_ttl: float = SKYHELPER_CACHE_TTL_SECONDS, retries: int = 3) -> PriceBundle:
    """Fetch the price tables used by price_for()."""
    return PriceBundle(
        skyhelper=fetch_skyhelper_prices(cache=cache, cache_ttl=cache_ttl, retries=retries),
        bazaar=fetch_bazaar_prices(cache=cache),
    )


def price_for(item: SlayerItem | MeterDrop, prices: PriceBundle) -> float:
    """Return the unit price from the item's market, then SkyHelper, then 0.

    "untradeable" items are worth 0, whatever SkyHelper lists.
    Pets use the "skyhelper" market, because Coflnet mixes all levels and rarities under one tag.
    """
    if item.market_type == "untradeable":
        return 0.0
    if item.market_type == "bazaar":
        price = prices.bazaar.get(_market_id(item.skyblock_id))
        if price:
            return float(price)
    elif item.market_type == "auction":
        price = fetch_auction_price(item.skyblock_id)
        if price is not None:
            return float(price)
    return float(prices.skyhelper.get(_market_id(item.skyblock_id), 0.0))
