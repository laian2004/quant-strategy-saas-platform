"""Tests for backtest execution and performance metrics."""
from app.services.backtest_engine import compute_metrics, run_backtest
from app.services.market_data import MarketDataError


def test_compute_metrics_includes_extended_fields():
    curve = [100000, 101000, 102500, 101200, 104000, 105500]
    metrics = compute_metrics(curve, 100000)

    assert metrics["total_return"] > 0
    assert "annual_return" in metrics
    assert "sortino_ratio" in metrics
    assert "calmar_ratio" in metrics
    assert metrics["final_equity"] == 105500


def test_run_backtest_returns_meta(monkeypatch):
    prices = [
        {"date": "2024-01-02", "open": 10.0, "high": 10.5, "low": 9.8, "close": 10.2, "volume": 1000, "symbol": "000001.SZ"},
        {"date": "2024-01-03", "open": 10.2, "high": 10.7, "low": 10.0, "close": 10.6, "volume": 1200, "symbol": "000001.SZ"},
        {"date": "2024-01-04", "open": 10.6, "high": 10.9, "low": 10.4, "close": 10.8, "volume": 1300, "symbol": "000001.SZ"},
    ]

    monkeypatch.setattr(
        "app.services.backtest_engine.get_or_fetch_cn_equity_daily_prices",
        lambda **kwargs: prices,
    )
    monkeypatch.setattr(
        "app.services.backtest_engine.execute_strategy_subprocess",
        lambda **kwargs: [100000, 101000, 102200],
    )

    result = run_backtest(
        "def strategy(prices, capital): return [capital] * len(prices)",
        {
            "symbol": "000001",
            "start_date": "2024-01-02",
            "end_date": "2024-01-05",
            "initial_capital": 100000,
        },
    )

    assert "error" not in result
    assert result["meta"]["symbol"] == "000001.SZ"
    assert result["meta"]["market"] == "cn_equity"
    assert result["meta"]["data_source"] == "akshare"
    assert result["meta"]["data_points"] == 3
    assert result["dates"] == ["2024-01-02", "2024-01-03", "2024-01-04"]


def test_run_backtest_reports_market_data_errors(monkeypatch):
    def raise_market_error(**kwargs):
        raise MarketDataError("该股票在所选时间区间内没有可用的日线数据。")

    monkeypatch.setattr(
        "app.services.backtest_engine.get_or_fetch_cn_equity_daily_prices",
        raise_market_error,
    )

    result = run_backtest(
        "def strategy(prices, capital): return [capital] * len(prices)",
        {
            "symbol": "000001.SZ",
            "start_date": "2024-01-02",
            "end_date": "2024-01-05",
            "initial_capital": 100000,
        },
    )

    assert result["error"] == "该股票在所选时间区间内没有可用的日线数据。"


def test_run_backtest_requires_symbol():
    result = run_backtest(
        "def strategy(prices, capital): return [capital] * len(prices)",
        {
            "start_date": "2024-01-02",
            "end_date": "2024-01-05",
            "initial_capital": 100000,
        },
    )

    assert result["error"] == "请输入 A 股代码。"
