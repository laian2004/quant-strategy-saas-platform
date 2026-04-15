"""Tests for subprocess sandbox validation and execution."""
import pytest

from app.core.config import settings
from app.services.sandbox_runner import (
    StrategyTimeoutError,
    StrategyValidationError,
    execute_strategy_subprocess,
    validate_strategy_code,
)


def test_validate_strategy_code_rejects_import():
    with pytest.raises(StrategyValidationError, match="禁止使用 import"):
        validate_strategy_code("import os\n\ndef strategy(prices, capital):\n    return [capital] * len(prices)\n")


def test_execute_strategy_subprocess_returns_equity_curve():
    prices = [
        {"date": "2024-01-02", "open": 10.0, "high": 10.5, "low": 9.8, "close": 10.2, "volume": 1000, "symbol": "000001.SZ"},
        {"date": "2024-01-03", "open": 10.2, "high": 10.7, "low": 10.0, "close": 10.6, "volume": 1200, "symbol": "000001.SZ"},
        {"date": "2024-01-04", "open": 10.6, "high": 10.9, "low": 10.4, "close": 10.8, "volume": 1300, "symbol": "000001.SZ"},
    ]

    curve = execute_strategy_subprocess(
        """
def strategy(prices, capital):
    return [capital, capital * 1.01, capital * 1.02]
""",
        prices,
        100000,
    )

    assert curve == [100000.0, 101000.0, 102000.0]


def test_execute_strategy_subprocess_rejects_invalid_output():
    prices = [
        {"date": "2024-01-02", "open": 10.0, "high": 10.5, "low": 9.8, "close": 10.2, "volume": 1000, "symbol": "000001.SZ"},
        {"date": "2024-01-03", "open": 10.2, "high": 10.7, "low": 10.0, "close": 10.6, "volume": 1200, "symbol": "000001.SZ"},
    ]

    with pytest.raises(Exception, match="权益曲线"):
        execute_strategy_subprocess(
            """
def strategy(prices, capital):
    return 42
""",
            prices,
            100000,
        )


def test_execute_strategy_subprocess_times_out(monkeypatch):
    prices = [
        {"date": "2024-01-02", "open": 10.0, "high": 10.5, "low": 9.8, "close": 10.2, "volume": 1000, "symbol": "000001.SZ"},
        {"date": "2024-01-03", "open": 10.2, "high": 10.7, "low": 10.0, "close": 10.6, "volume": 1200, "symbol": "000001.SZ"},
    ]

    monkeypatch.setattr(settings, "EXECUTION_TIMEOUT_SECONDS", 1)

    with pytest.raises(StrategyTimeoutError, match="超时"):
        execute_strategy_subprocess(
            """
def strategy(prices, capital):
    while True:
        pass
""",
            prices,
            100000,
        )
