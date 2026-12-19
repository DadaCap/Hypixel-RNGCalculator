from __future__ import annotations

import json
import os
import time
import urllib.request
import urllib.error
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple

from .core.models import SlayerItem

_SKYHELPER_PRICES_URL = "https://raw.githubusercontent.com/SkyHelperBot/Prices/main/pricesV2.json"
_HYPIXEL_BAZAAR_URL = "https://api.hypixel.net/v2/skyblock/bazaar"
_COFLNET_BASE = "https://sky.coflnet.com/api"

_SKYHELPER_CACHE: Dict[str, object] = {"data": None, "fetched_at": 0.0}
_SKYHELPER_CACHE_TTL_SECONDS = 5 * 60

_BAZAAR_CACHE: Dict[str, object] = {"data": None, "fetched_at": 0.0}
_BAZAAR_CACHE_TTL_SECONDS = 60

_AH_PRICE_CACHE: Dict[str, Tuple[float, float]] = {}
_AH_PRICE_CACHE_TTL_SECONDS = 5 * 60


@dataclass
class PriceBundle:
    skyhelper: Dict[str, float]
    bazaar: Dict[str, float]


def _fetch_skyhelper_prices(cache: bool = True, cache_ttl: float = _SKYHELPER_CACHE_TTL_SECONDS, retries: int = 3) -> Dict[str, float]:
    now = time.time()
    if cache and _SKYHELPER_CACHE["data"] is not None and (now - _SKYHELPER_CACHE["fetched_at"]) < cache_ttl:
        return _SKYHELPER_CACHE["data"]  # type: ignore[return-value]

    for _ in range(max(1, retries)):
        try:
            with urllib.request.urlopen(_SKYHELPER_PRICES_URL, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            _SKYHELPER_CACHE["data"] = data
            _SKYHELPER_CACHE["fetched_at"] = now
            return data
        except (urllib.error.URLError, json.JSONDecodeError):
            continue

    if _SKYHELPER_CACHE["data"] is not None:
        return _SKYHELPER_CACHE["data"]  # type: ignore[return-value]
    return {}


def _fetch_official_bazaar_prices(cache: bool = True, cache_ttl: float = _BAZAAR_CACHE_TTL_SECONDS) -> Dict[str, float]:
    now = time.time()
    if cache and _BAZAAR_CACHE["data"] is not None and (now - _BAZAAR_CACHE["fetched_at"]) < cache_ttl:
        return _BAZAAR_CACHE["data"]  # type: ignore[return-value]

    api_key = os.environ.get("HYPIXEL_API_KEY")
    if not api_key:
        return _BAZAAR_CACHE["data"] or {}  # type: ignore[return-value]

    try:
        req = urllib.request.Request(_HYPIXEL_BAZAAR_URL, headers={"API-Key": api_key})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        products = data.get("products", {})
        prices = {
            pid: p["quick_status"]["sellPrice"]
            for pid, p in products.items()
            if "quick_status" in p and "sellPrice" in p["quick_status"]
        }
        _BAZAAR_CACHE["data"] = prices
        _BAZAAR_CACHE["fetched_at"] = now
        return prices
    except (urllib.error.URLError, json.JSONDecodeError, KeyError):
        return _BAZAAR_CACHE["data"] or {}  # type: ignore[return-value]


def _coflnet_tag(skyblock_id: str) -> str:
    return skyblock_id.split(";")[0]


def _market_id(skyblock_id: str) -> str:
    return skyblock_id.replace(";", "_")


def _fetch_ah_7d_avg_lowest_bin(
    skyblock_id: str, days: int = 7, cache: bool = True, cache_ttl: float = _AH_PRICE_CACHE_TTL_SECONDS
) -> Optional[float]:
    now = time.time()
    if cache and skyblock_id in _AH_PRICE_CACHE:
        price, fetched_at = _AH_PRICE_CACHE[skyblock_id]
        if now - fetched_at < cache_ttl:
            return price

    tag = _coflnet_tag(skyblock_id)
    price: Optional[float] = None

    try:
        url = f"{_COFLNET_BASE}/auctions/tag/{tag}/sold?pageSize=1000"
        with urllib.request.urlopen(url, timeout=15) as resp:
            sold = json.loads(resp.read().decode("utf-8"))
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        unit_prices: List[float] = []
        for auc in sold:
            if not auc.get("bin"):
                continue
            end_str = auc.get("end")
            if end_str:
                try:
                    end_dt = datetime.fromisoformat(end_str.replace("Z", "+00:00"))
                except ValueError:
                    end_dt = None
                if end_dt is not None:
                    if end_dt.tzinfo is None:
                        end_dt = end_dt.replace(tzinfo=timezone.utc)
                    if end_dt < cutoff:
                        continue
            amount = auc.get("highestBidAmount") or auc.get("startingBid")
            count = max(1, auc.get("count", 1))
            if amount:
                unit_prices.append(amount / count)
        if unit_prices:
            price = sum(unit_prices) / len(unit_prices)
    except (urllib.error.URLError, json.JSONDecodeError, ValueError, TypeError):
        price = None

    if price is None:
        try:
            url = f"{_COFLNET_BASE}/auctions/tag/{tag}/active/bin"
            with urllib.request.urlopen(url, timeout=15) as resp:
                active = json.loads(resp.read().decode("utf-8"))
            candidates = [
                a["startingBid"] / max(1, a.get("count", 1))
                for a in active
                if a.get("bin") and a.get("startingBid")
            ]
            if candidates:
                price = min(candidates)
        except (urllib.error.URLError, json.JSONDecodeError, ValueError, TypeError):
            price = None

    if price is not None:
        _AH_PRICE_CACHE[skyblock_id] = (price, now)
    return price


def get_prices(cache: bool = True, cache_ttl: float = _SKYHELPER_CACHE_TTL_SECONDS, retries: int = 3) -> PriceBundle:
    return PriceBundle(
        skyhelper=_fetch_skyhelper_prices(cache=cache, cache_ttl=cache_ttl, retries=retries),
        bazaar=_fetch_official_bazaar_prices(cache=cache),
    )


def price_for(item: SlayerItem, prices: PriceBundle) -> float:
    if item.market_type == "bazaar":
        p = prices.bazaar.get(_market_id(item.skyblock_id))
        if p:
            return float(p)
    else:
        p = _fetch_ah_7d_avg_lowest_bin(item.skyblock_id)
        if p is not None:
            return float(p)
    return float(prices.skyhelper.get(_market_id(item.skyblock_id), 0.0))
