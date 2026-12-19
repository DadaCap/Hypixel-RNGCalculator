import importlib
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import dotenv
import pytest

GOLDEN_PATH = Path(__file__).with_name("golden.json")


def pytest_addoption(parser):
    parser.addoption("--update-golden", action="store_true", help="rewrite golden.json from current outputs")


def _fake_price(key: str) -> float:
    """Distinct, stable, realistic-looking price per id."""
    return 1_000.0 + sum(ord(c) * (i + 1) for i, c in enumerate(key)) * 137.5


class FakeNetwork:
    """Stands in for urlopen; each source can be replaced by a payload or an exception."""

    def __init__(self):
        self.requests = []
        self.skyhelper = _DefaultPrices("skyhelper")
        self.bazaar = _DefaultPrices("bazaar")
        self.sold = None
        self.active = []

    def urlopen(self, request, timeout=None):
        url = request if isinstance(request, str) else request.full_url
        self.requests.append(url)
        payload = self._payload(url)
        if isinstance(payload, Exception):
            raise payload
        return _Response(payload)

    def count(self, fragment):
        return sum(fragment in url for url in self.requests)

    def _payload(self, url):
        if "pricesV2.json" in url:
            return self.skyhelper.build() if isinstance(self.skyhelper, _DefaultPrices) else self.skyhelper
        if "/skyblock/bazaar" in url:
            return self.bazaar.build() if isinstance(self.bazaar, _DefaultPrices) else self.bazaar
        if "/active/bin" in url:
            return self.active
        if "/sold" in url:
            return self.sold if self.sold is not None else [sale(_fake_price(url.split("/")[-2]))]
        raise AssertionError(f"unexpected URL {url}")


class _DefaultPrices:
    def __init__(self, source):
        self.source = source

    def build(self):
        items = {i.skyblock_id.replace(";", "_") for group in _package().ITEM_DATA.values() for i in group}
        if self.source == "skyhelper":
            return {i: _fake_price(i) / 2 for i in items}
        return {
            "products": {i: {"quick_status": {"sellPrice": _fake_price(i), "buyPrice": -1.0}} for i in items}
        }


class _Response:
    def __init__(self, payload):
        self._body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def sale(price, days_ago=1, **overrides):
    end = (datetime.now(timezone.utc) - timedelta(days=days_ago)).isoformat()
    return {"bin": True, "end": end, "highestBidAmount": price, "count": 1, **overrides}


def _package():
    return sys.modules["slayer_rng"]


def _forget_package():
    for name in [m for m in sys.modules if m.split(".")[0] == "slayer_rng"]:
        del sys.modules[name]


@pytest.fixture
def network(monkeypatch):
    fake = FakeNetwork()
    monkeypatch.setattr(urllib.request, "urlopen", fake.urlopen)
    return fake


@pytest.fixture
def slayer(network, monkeypatch):
    """A freshly imported package (empty caches) that never reads the real .env."""
    monkeypatch.setattr(dotenv, "load_dotenv", lambda *a, **k: False)
    monkeypatch.setenv("HYPIXEL_API_KEY", "test-key")
    _forget_package()
    yield importlib.import_module("slayer_rng")
    _forget_package()


@pytest.fixture
def golden(request):
    def check(name, actual):
        stored = json.loads(GOLDEN_PATH.read_text("utf-8")) if GOLDEN_PATH.exists() else {}
        actual = json.loads(json.dumps(actual))
        if request.config.getoption("--update-golden"):
            stored[name] = actual
            GOLDEN_PATH.write_text(json.dumps(stored, indent=1, sort_keys=True) + "\n", "utf-8")
            return
        _assert_close(stored[name], actual, name)

    return check


def _assert_close(expected, actual, where):
    assert type(expected) is type(actual), where
    if isinstance(expected, dict):
        assert list(expected) == sorted(actual), where
        for key in expected:
            _assert_close(expected[key], actual[key], f"{where}.{key}")
    elif isinstance(expected, list):
        assert len(expected) == len(actual), where
        for i, pair in enumerate(zip(expected, actual)):
            _assert_close(*pair, f"{where}[{i}]")
    elif isinstance(expected, float):
        assert actual == pytest.approx(expected, rel=1e-12, abs=0), where
    else:
        assert actual == expected, where
