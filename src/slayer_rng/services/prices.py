from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from ..core.models import SlayerItem
from .price_sources import (
    SKYHELPER_CACHE_TTL_SECONDS,
    fetch_auction_price,
    fetch_bazaar_prices,
    fetch_skyhelper_prices,
)


@dataclass
class PriceBundle:
    skyhelper: Dict[str, float]
    bazaar: Dict[str, float]


def _market_id(skyblock_id: str) -> str:
    return skyblock_id.replace(";", "_")


def get_prices(cache: bool = True, cache_ttl: float = SKYHELPER_CACHE_TTL_SECONDS, retries: int = 3) -> PriceBundle:
    return PriceBundle(
        skyhelper=fetch_skyhelper_prices(cache=cache, cache_ttl=cache_ttl, retries=retries),
        bazaar=fetch_bazaar_prices(cache=cache),
    )


def price_for(item: SlayerItem, prices: PriceBundle) -> float:
    if item.market_type == "bazaar":
        price = prices.bazaar.get(_market_id(item.skyblock_id))
        if price:
            return float(price)
    else:
        price = fetch_auction_price(item.skyblock_id)
        if price is not None:
            return float(price)
    return float(prices.skyhelper.get(_market_id(item.skyblock_id), 0.0))
