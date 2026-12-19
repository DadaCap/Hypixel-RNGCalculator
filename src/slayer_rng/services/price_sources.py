"""Cached access to the three price APIs."""

import http.client
import json
import time
import urllib.request
from datetime import UTC, datetime, timedelta
from typing import Any

_SKYHELPER_PRICES_URL = "https://raw.githubusercontent.com/SkyHelperBot/Prices/main/pricesV2.json"
_HYPIXEL_BAZAAR_URL = "https://api.hypixel.net/v2/skyblock/bazaar"
_COFLNET_AUCTIONS_URL = "https://sky.coflnet.com/api/auctions/tag"

SKYHELPER_CACHE_TTL_SECONDS = 5 * 60
_BAZAAR_CACHE_TTL_SECONDS = 60
_AUCTION_CACHE_TTL_SECONDS = 5 * 60

_REQUEST_TIMEOUT_SECONDS = 15
# Coflnet blocks urllib's default User-Agent and asks clients to identify themselves.
_USER_AGENT = "slayer-rng/0.1"
_SALES_WINDOW = timedelta(days=7)

# OSError covers URLError and timeouts; ValueError covers invalid JSON and UTF-8.
_FETCH_ERRORS = (OSError, http.client.HTTPException, ValueError)
_AUCTION_ERRORS = (*_FETCH_ERRORS, TypeError)


class _PriceCache:
    """Last successful price table of one source."""

    def __init__(self) -> None:
        self.prices: dict[str, float] | None = None
        self.fetched_at = 0.0

    def is_fresh(self, now: float, ttl: float) -> bool:
        return self.prices is not None and now - self.fetched_at < ttl

    def store(self, prices: dict[str, float], now: float) -> None:
        self.prices = prices
        self.fetched_at = now


_skyhelper_cache = _PriceCache()
_bazaar_cache = _PriceCache()
_auction_cache: dict[str, tuple[float, float]] = {}


def _get_json(url: str) -> Any:
    request = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    with urllib.request.urlopen(request, timeout=_REQUEST_TIMEOUT_SECONDS) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_skyhelper_prices(
    cache: bool = True, cache_ttl: float = SKYHELPER_CACHE_TTL_SECONDS, retries: int = 3
) -> dict[str, float]:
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


def fetch_bazaar_prices(cache: bool = True, cache_ttl: float = _BAZAAR_CACHE_TTL_SECONDS) -> dict[str, float]:
    """Return official instant-sell prices, or the last known ones when the source is down."""
    now = time.time()
    if cache and _bazaar_cache.is_fresh(now, cache_ttl):
        return _bazaar_cache.prices or {}

    try:
        products = _get_json(_HYPIXEL_BAZAAR_URL).get("products", {})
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
) -> float | None:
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


def _mean_recent_sale_price(tag: str) -> float | None:
    try:
        auctions = _get_json(f"{_COFLNET_AUCTIONS_URL}/{tag}/sold?pageSize=1000")
        cutoff = datetime.now(UTC) - _SALES_WINDOW
        unit_prices: list[float] = []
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


def _ended_before(end: str | None, cutoff: datetime) -> bool:
    """Auctions with a missing or unreadable end date count as recent."""
    if not end:
        return False
    try:
        ended_at = datetime.fromisoformat(end)
    except ValueError:
        return False
    if ended_at.tzinfo is None:
        ended_at = ended_at.replace(tzinfo=UTC)
    return ended_at < cutoff


def _lowest_active_bin(tag: str) -> float | None:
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
