"""Tests for CN equity market data normalization."""
import pandas as pd
import pytest

from app.services.market_data import (
    MarketDataError,
    _normalize_akshare_frame,
    normalize_backtest_params,
    normalize_symbol,
    validate_backtest_dates,
)


def test_normalize_symbol_supports_plain_code():
    assert normalize_symbol("000001") == "000001.SZ"
    assert normalize_symbol("600519") == "600519.SH"


def test_normalize_symbol_rejects_wrong_exchange_suffix():
    with pytest.raises(MarketDataError, match="交易所后缀不匹配"):
        normalize_symbol("600519.SZ")


def test_validate_backtest_dates_rejects_reversed_range():
    with pytest.raises(MarketDataError, match="开始日期必须早于结束日期"):
        validate_backtest_dates("2024-02-01", "2024-01-01")


def test_normalize_backtest_params_fills_market_defaults():
    params = normalize_backtest_params(
        {
            "symbol": "000001",
            "start_date": "2024-01-02",
            "end_date": "2024-01-10",
            "initial_capital": 250000,
        }
    )

    assert params["symbol"] == "000001.SZ"
    assert params["market"] == "cn_equity"
    assert params["data_source"] == "akshare"
    assert params["initial_capital"] == 250000.0


def test_normalize_akshare_frame_maps_columns():
    frame = pd.DataFrame(
        [
            {"日期": "2024-01-03", "开盘": 10.2, "最高": 10.7, "最低": 10.0, "收盘": 10.6, "成交量": 1200},
            {"日期": "2024-01-02", "开盘": 10.0, "最高": 10.5, "最低": 9.8, "收盘": 10.2, "成交量": 1000},
        ]
    )

    prices = _normalize_akshare_frame(
        frame,
        symbol="000001.SZ",
        start_date="2024-01-02",
        end_date="2024-01-05",
    )

    assert len(prices) == 2
    assert prices[0]["date"] == "2024-01-02"
    assert prices[0]["close"] == 10.2
    assert prices[1]["symbol"] == "000001.SZ"
