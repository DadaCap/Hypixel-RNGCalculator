from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple, Union

_SKYHELPER_PRICES_URL = "https://raw.githubusercontent.com/SkyHelperBot/Prices/main/pricesV2.json"
_HYPIXEL_BAZAAR_URL = "https://api.hypixel.net/v2/skyblock/bazaar"
_COFLNET_AUCTIONS_URL = "https://sky.coflnet.com/api/auctions/tag"

SKYHELPER_CACHE_TTL_SECONDS = 5 * 60
_BAZAAR_CACHE_TTL_SECONDS = 60
_AUCTION_CACHE_TTL_SECONDS = 5 * 60

_REQUEST_TIMEOUT_SECONDS = 15
_SALES_WINDOW = timedelta(days=7)

_FETCH_ERRORS = (urllib.error.URLError, json.JSONDecodeError)
_AUCTION_ERRORS = (urllib.error.URLError, ValueError, TypeError)


class _PriceCache:
    """Last successful price table of one source."""

    def __init__(self) -> None:
        self.prices: Optional[Dict[str, float]] = None
        self.fetched_at = 0.0

    def is_fresh(self, now: float, ttl: float) -> bool:
        return self.prices is not None and now - self.fetched_at < ttl

    def store(self, prices: Dict[str, float], now: float) -> None:
        self.prices = prices
        self.fetched_at = now


_skyhelper_cache = _PriceCache()
_bazaar_cache = _PriceCache()
_auction_cache: Dict[str, Tuple[float, float]] = {}


def _get_json(request: Union[str, urllib.request.Request]) -> Any:
    with urllib.request.urlopen(request, timeout=_REQUEST_TIMEOUT_SECONDS) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_skyhelper_prices(
    cache: bool = True, cache_ttl: float = SKYHELPER_CACHE_TTL_SECONDS, retries: int = 3
) -> Dict[str, float]:
    """Return SkyHelper prices, or the last known ones when the source is down."""
    now = time.time()
    if cache and _skyhelper_cache.is_fresh(now, cache_ttl):
        return _skyhelper_cache.prices or {}

    for _ in range(max(1, retries)):
        try:
            prices = _get_json(_SKYHELPER_PRICES_URL)
        except _FETCH_ERRORS:
            continue
        _skyhelper_cache.store(prices, now)
        return prices

    return _skyhelper_cache.prices or {}


def fetch_bazaar_prices(cache: bool = True, cache_ttl: float = _BAZAAR_CACHE_TTL_SECONDS) -> Dict[str, float]:
    """Return official instant-sell prices, or the last known ones when the source is down."""
    now = time.time()
    if cache and _bazaar_cache.is_fresh(now, cache_ttl):
        return _bazaar_cache.prices or {}

    api_key = os.environ.get("HYPIXEL_API_KEY")
    if not api_key:
        return _bazaar_cache.prices or {}

    try:
        products = _get_json(urllib.request.Request(_HYPIXEL_BAZAAR_URL, headers={"API-Key": api_key})).get("products", {})
    except _FETCH_ERRORS:
        return _bazaar_cache.prices or {}

    prices = {
        product_id: product["quick_status"]["sellPrice"]
        for product_id, product in products.items()
        if "sellPrice" in product.get("quick_status", {})
    }
    _bazaar_cache.store(prices, now)
    return prices


def fetch_auction_price(
    skyblock_id: str, cache: bool = True, cache_ttl: float = _AUCTION_CACHE_TTL_SECONDS
) -> Optional[float]:
    """Return the mean recent BIN sale price, else the lowest active BIN, else None."""
    now = time.time()
    if cache and skyblock_id in _auction_cache:
        cached_price, fetched_at = _auction_cache[skyblock_id]
        if now - fetched_at < cache_ttl:
            return cached_price

    tag = skyblock_id.split(";")[0]
    price = _mean_recent_sale_price(tag)
    if price is None:
        price = _lowest_active_bin(tag)
    if price is not None:
        _auction_cache[skyblock_id] = (price, now)
    return price


def _mean_recent_sale_price(tag: str) -> Optional[float]:
    try:
        auctions = _get_json(f"{_COFLNET_AUCTIONS_URL}/{tag}/sold?pageSize=1000")
        cutoff = datetime.now(timezone.utc) - _SALES_WINDOW
        unit_prices: List[float] = []
        for auction in auctions:
            if not auction.get("bin") or _ended_before(auction.get("end"), cutoff):
                continue
            paid = auction.get("highestBidAmount") or auction.get("startingBid")
            count = max(1, auction.get("count", 1))
            if paid:
                unit_prices.append(paid / count)
    except _AUCTION_ERRORS:
        return None
    return sum(unit_prices) / len(unit_prices) if unit_prices else None


def _ended_before(end: Optional[str], cutoff: datetime) -> bool:
    """Auctions with a missing or unreadable end date count as recent."""
    if not end:
        return False
    try:
        ended_at = datetime.fromisoformat(end.replace("Z", "+00:00"))
    except ValueError:
        return False
    if ended_at.tzinfo is None:
        ended_at = ended_at.replace(tzinfo=timezone.utc)
    return ended_at < cutoff


def _lowest_active_bin(tag: str) -> Optional[float]:
    try:
        auctions = _get_json(f"{_COFLNET_AUCTIONS_URL}/{tag}/active/bin")
        unit_prices = [
            auction["startingBid"] / max(1, auction.get("count", 1))
            for auction in auctions
            if auction.get("bin") and auction.get("startingBid")
        ]
    except _AUCTION_ERRORS:
        return None
    return min(unit_prices, default=None)
