"""Tests for the bot's order handling and signal logging. No network calls."""

import logging
from unittest.mock import MagicMock

import pytest

from main import TradingBot
from risk.position_manager import PositionManager
from utils.logger import log_signal


@pytest.fixture
def bot():
    """A bot holding a long position, with every external component mocked."""
    instance = TradingBot.__new__(TradingBot)
    instance.logger = MagicMock()
    instance.settings = MagicMock()
    instance.settings.get_trading_config.return_value = {"symbol": "BTC/USDT"}
    instance.order_executor = MagicMock()
    instance.strategy = MagicMock()
    instance.database = MagicMock()
    instance.position_manager = PositionManager(account_balance=10000.0)
    instance.position_manager.open_position("long", 100.0)
    return instance


def test_failed_close_order_keeps_the_position(bot):
    bot.order_executor.close_position.return_value = {"success": False, "error": "down"}

    bot._close_position(98.0, "Stop loss")

    assert bot.position_manager.current_position == "long"
    assert bot.position_manager.current_balance == 10000.0


def test_successful_close_order_clears_the_position(bot):
    bot.order_executor.close_position.return_value = {"success": True}
    bot.database.get_open_trades.return_value = [{"id": 1}]

    bot._close_position(98.0, "Stop loss")

    assert bot.position_manager.current_position is None


def test_log_signal_accepts_hold_without_emas():
    log_signal(
        logging.getLogger("test"),
        {"signal": "hold", "indicators": {"oscillator": 0.1, "signal_line": 0.2, "close": 1}},
    )
