"""Tests for the backtest engine."""
import pytest
from app.services.backtest_engine import run_backtest, generate_price_data, compute_metrics


def test_generate_price_data():
    prices = generate_price_data("2023-01-01", "2023-06-01")
    assert len(prices) > 50
    for p in prices:
        assert "date" in p
        assert "open" in p
        assert "close" in p
        assert "high" in p
        assert "low" in p
        assert "volume" in p
        assert p["high"] >= p["low"]


def test_compute_metrics():
    curve = [100000, 101000, 102000, 101500, 103000, 104000]
    metrics = compute_metrics(curve, 100000)
    assert "total_return" in metrics
    assert "sharpe_ratio" in metrics
    assert "max_drawdown" in metrics
    assert metrics["total_return"] > 0


def test_run_backtest_ma_cross():
    from app.templates.ma_cross import TEMPLATE
    result = run_backtest(TEMPLATE["code"], {
        "start_date": "2023-01-01",
        "end_date": "2023-12-01",
        "initial_capital": 100000,
    })
    assert "error" not in result
    assert "metrics" in result
    assert "equity_curve" in result
    assert "dates" in result
    assert len(result["equity_curve"]) > 0


def test_run_backtest_momentum():
    from app.templates.momentum import TEMPLATE
    result = run_backtest(TEMPLATE["code"], {
        "start_date": "2023-01-01",
        "end_date": "2023-12-01",
        "initial_capital": 100000,
    })
    assert "error" not in result
    assert "metrics" in result


def test_run_backtest_invalid_code():
    result = run_backtest("x = 1 + ", {})
    assert "error" in result


def test_run_backtest_no_strategy_function():
    result = run_backtest("x = 1", {})
    assert "error" in result
    assert "strategy" in result["error"].lower()


def test_run_backtest_bad_return():
    code = "def strategy(prices, capital): return 42"
    result = run_backtest(code, {})
    assert "error" in result
