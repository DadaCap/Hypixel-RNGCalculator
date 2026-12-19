"""Locks in price lookup, fallback and caching behaviour."""

import http.client
import importlib
import sys
import time
import urllib.error

import pytest
from conftest import _forget_package, sale

OFFLINE = urllib.error.URLError("offline")
FAILURES = [
    OFFLINE,
    TimeoutError("timed out"),
    http.client.IncompleteRead(b""),
    http.client.RemoteDisconnected("closed"),
    b"not json",
    b"\xff",
]


@pytest.fixture
def bazaar_item(slayer):
    return slayer.SlayerItem("ENCHANTMENT_X;6", "X", 0.1, 1, "bazaar")


@pytest.fixture
def auction_item(slayer):
    return slayer.SlayerItem("RUNE_X;1", "X", 0.1, 1, "auction")


def bundle(slayer, bazaar=None):
    return slayer.PriceBundle(skyhelper={"ENCHANTMENT_X_6": 7, "RUNE_X_1": 9}, bazaar=bazaar or {})


def test_bazaar_item_uses_sell_price(slayer, network):
    network.bazaar = {"products": {"A": {"quick_status": {"sellPrice": 5.0, "buyPrice": 6.0}}, "B": {}}}
    assert slayer.get_prices().bazaar == {"A": 5.0}


def test_bazaar_price_then_skyhelper(slayer, bazaar_item):
    assert slayer.price_for(bazaar_item, bundle(slayer, {"ENCHANTMENT_X_6": 3})) == 3.0
    assert slayer.price_for(bazaar_item, bundle(slayer, {"ENCHANTMENT_X_6": 0})) == 7.0


def test_bazaar_needs_no_api_key(slayer, network, monkeypatch):
    monkeypatch.delenv("HYPIXEL_API_KEY", raising=False)
    assert slayer.get_prices().bazaar
    assert network.count("bazaar") == 1


def test_sold_average_filters_and_divides(slayer, network, auction_item):
    network.sold = [
        sale(100),
        sale(600, count=2),
        sale(None, startingBid=200),
        sale(1_000_000, days_ago=8),
        sale(1_000_000, bin=False),
        sale(400, end="not a date"),
    ]
    assert slayer.price_for(auction_item, bundle(slayer)) == 250.0
    assert network.count("/tag/RUNE_X/sold") == 1


def test_no_recent_sales_uses_lowest_active_bin(slayer, network, auction_item):
    network.sold = [sale(100, days_ago=30)]
    network.active = [
        {"bin": True, "startingBid": 90, "count": 3},
        {"bin": True, "startingBid": 50},
        {"bin": False, "startingBid": 1},
    ]
    assert slayer.price_for(auction_item, bundle(slayer)) == 30.0


@pytest.mark.parametrize("failure", FAILURES)
def test_auction_failure_uses_skyhelper(slayer, network, auction_item, failure):
    network.sold = network.active = failure
    assert slayer.price_for(auction_item, bundle(slayer)) == 9.0


@pytest.mark.parametrize("failure", FAILURES)
def test_everything_down_gives_empty_prices(slayer, network, auction_item, failure):
    network.skyhelper = network.bazaar = network.sold = network.active = failure
    prices = slayer.get_prices()
    assert prices == slayer.PriceBundle(skyhelper={}, bazaar={})
    assert network.count("pricesV2") == 3
    assert slayer.price_for(auction_item, prices) == 0.0


def test_responses_are_cached_then_expire(slayer, network, auction_item, monkeypatch):
    start = time.time()

    def fetch_all_at(offset):
        monkeypatch.setattr(time, "time", lambda: start + offset)
        slayer.price_for(auction_item, slayer.get_prices())
        return network.count("pricesV2"), network.count("bazaar"), network.count("/sold")

    assert fetch_all_at(0) == (1, 1, 1)
    assert fetch_all_at(59) == (1, 1, 1)
    assert fetch_all_at(61) == (1, 2, 1)
    assert fetch_all_at(301) == (2, 3, 2)


def test_cache_can_be_bypassed(slayer, network):
    slayer.get_prices()
    slayer.get_prices(cache=False)
    assert (network.count("pricesV2"), network.count("bazaar")) == (2, 2)


def test_stale_prices_survive_an_outage(slayer, network):
    before = slayer.get_prices()
    network.skyhelper = network.bazaar = OFFLINE
    assert slayer.get_prices(cache=False) == before


def test_missing_tabulate_is_reported_on_use(slayer, monkeypatch):
    _forget_package()
    monkeypatch.setitem(sys.modules, "tabulate", None)
    package = importlib.import_module("slayer_rng")
    with pytest.raises(ImportError, match="pip install tabulate"):
        package.compare_meter_strategies(package.SlayerSetup(package.SlayerType.WOLF, 5))
    with pytest.raises(ImportError, match="pip install tabulate"):
        package.format_selection_plan([])


def test_requests_identify_the_client(slayer, network, auction_item):
    slayer.price_for(auction_item, slayer.get_prices())
    assert network.user_agents == {"slayer-rng/0.1"}
