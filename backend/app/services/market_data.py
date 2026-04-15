from __future__ import annotations

from datetime import datetime
from typing import Any

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.market_data_cache import MarketDataCache


class MarketDataError(ValueError):
    pass


def normalize_symbol(symbol: str) -> str:
    normalized = (symbol or "").strip().upper()
    if not normalized:
        raise MarketDataError("请输入 A 股代码。")

    if "." in normalized:
        code, exchange = normalized.split(".", 1)
    else:
        code = normalized
        exchange = _infer_exchange(code)

    if not code.isdigit() or len(code) != 6:
        raise MarketDataError("A 股代码格式不正确，应为 6 位数字，例如 000001.SZ。")

    inferred = _infer_exchange(code)
    if exchange not in {"SH", "SZ", "BJ"}:
        raise MarketDataError("仅支持 .SH / .SZ / .BJ 后缀的 A 股代码。")
    if exchange != inferred:
        raise MarketDataError(f"代码 {code} 与交易所后缀不匹配，请检查输入。")

    return f"{code}.{exchange}"


def validate_backtest_dates(start_date: str, end_date: str) -> tuple[str, str]:
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d").date()
        end = datetime.strptime(end_date, "%Y-%m-%d").date()
    except ValueError as exc:
        raise MarketDataError("日期格式必须为 YYYY-MM-DD。") from exc

    if start >= end:
        raise MarketDataError("开始日期必须早于结束日期。")
    return start.isoformat(), end.isoformat()


def normalize_backtest_params(params: dict[str, Any] | None) -> dict[str, Any]:
    raw = dict(params or {})
    start_date, end_date = validate_backtest_dates(
        raw.get("start_date", "2023-01-01"),
        raw.get("end_date", "2024-01-01"),
    )
    initial_capital = float(raw.get("initial_capital", 100000.0))
    if initial_capital <= 0:
        raise MarketDataError("初始资金必须大于 0。")

    return {
        "symbol": normalize_symbol(str(raw.get("symbol", ""))),
        "market": "cn_equity",
        "data_source": "akshare",
        "start_date": start_date,
        "end_date": end_date,
        "initial_capital": initial_capital,
    }


def get_or_fetch_cn_equity_daily_prices(
    session: Session | None,
    symbol: str,
    start_date: str,
    end_date: str,
    market: str = "cn_equity",
    data_source: str = "akshare",
) -> list[dict[str, Any]]:
    canonical_symbol = normalize_symbol(symbol)
    start_date, end_date = validate_backtest_dates(start_date, end_date)

    if session is not None:
        cached = session.execute(
            select(MarketDataCache).where(
                MarketDataCache.symbol == canonical_symbol,
                MarketDataCache.market == market,
                MarketDataCache.data_source == data_source,
                MarketDataCache.interval == "1d",
                MarketDataCache.start_date == start_date,
                MarketDataCache.end_date == end_date,
            )
        ).scalar_one_or_none()
        if cached and cached.payload:
            return list(cached.payload)

    prices = _fetch_akshare_daily_prices(canonical_symbol, start_date, end_date)
    if session is not None:
        cache_row = MarketDataCache(
            symbol=canonical_symbol,
            market=market,
            data_source=data_source,
            interval="1d",
            start_date=start_date,
            end_date=end_date,
            payload=prices,
        )
        session.add(cache_row)
        session.commit()
    return prices


def _infer_exchange(code: str) -> str:
    if not code.isdigit() or len(code) != 6:
        raise MarketDataError("A 股代码格式不正确，应为 6 位数字。")
    prefix = code[0]
    if prefix in {"5", "6", "9"}:
        return "SH"
    if prefix in {"0", "1", "2", "3"}:
        return "SZ"
    if prefix in {"4", "8"}:
        return "BJ"
    raise MarketDataError("暂不支持该 A 股代码前缀。")


def _fetch_akshare_daily_prices(symbol: str, start_date: str, end_date: str) -> list[dict[str, Any]]:
    try:
        import akshare as ak
    except ImportError as exc:
        raise MarketDataError("AkShare 未安装，无法获取 A 股历史行情。") from exc

    raw_symbol = symbol.split(".", 1)[0]
    frame = ak.stock_zh_a_hist(
        symbol=raw_symbol,
        period="daily",
        start_date=start_date.replace("-", ""),
        end_date=end_date.replace("-", ""),
        adjust="",
    )
    return _normalize_akshare_frame(frame, symbol=symbol, start_date=start_date, end_date=end_date)


def _normalize_akshare_frame(
    frame: pd.DataFrame,
    *,
    symbol: str,
    start_date: str,
    end_date: str,
) -> list[dict[str, Any]]:
    if frame is None or frame.empty:
        raise MarketDataError("该股票在所选时间区间内没有可用的日线数据。")

    required_columns = {"日期", "开盘", "收盘", "最高", "最低", "成交量"}
    missing = required_columns - set(frame.columns)
    if missing:
        raise MarketDataError(f"行情数据缺少必要字段：{sorted(missing)}。")

    normalized = frame.copy()
    normalized = normalized.loc[:, ["日期", "开盘", "最高", "最低", "收盘", "成交量"]]
    normalized["日期"] = pd.to_datetime(normalized["日期"]).dt.strftime("%Y-%m-%d")
    normalized = normalized.sort_values("日期").drop_duplicates(subset=["日期"])
    normalized = normalized[
        (normalized["日期"] >= start_date) & (normalized["日期"] <= end_date)
    ]

    prices = [
        {
            "date": row["日期"],
            "open": float(row["开盘"]),
            "high": float(row["最高"]),
            "low": float(row["最低"]),
            "close": float(row["收盘"]),
            "volume": int(row["成交量"]),
            "symbol": symbol,
        }
        for _, row in normalized.iterrows()
    ]
    if not prices:
        raise MarketDataError("该股票在所选时间区间内没有可用的日线数据。")
    return prices
