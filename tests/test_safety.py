"""Tests for the switch between testnet and live trading. No network calls."""

import pytest

from config import settings as settings_module
from config.settings import Settings
from exchange.binance_client import BinanceClient


@pytest.fixture
def env(monkeypatch):
    """Isolate Settings from AWS Secrets Manager and the local environment."""
    monkeypatch.setattr(settings_module, "BOTO3_AVAILABLE", False)
    for name in ("BINANCE_TESTNET", "BINANCE_API_KEY", "BINANCE_API_SECRET"):
        monkeypatch.delenv(name, raising=False)
    return monkeypatch


def test_testnet_client_uses_testnet_urls():
    client = BinanceClient("", "", testnet=True)

    assert client.exchange.urls["api"]["private"].startswith("https://testnet.binance.vision")


def test_live_client_uses_production_urls():
    client = BinanceClient("", "", testnet=False)

    assert client.exchange.urls["api"]["private"].startswith("https://api.binance.com")


@pytest.mark.parametrize("value", ["true", "TRUE", "1", "yes", "flase", ""])
def test_anything_but_false_stays_on_testnet(env, value):
    env.setenv("BINANCE_TESTNET", value)

    assert Settings().testnet is True


def test_explicit_false_enables_live_trading(env):
    env.setenv("BINANCE_TESTNET", " False ")

    assert Settings().testnet is False
