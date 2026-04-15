"""
Backtest engine: executes strategy code in a subprocess sandbox,
fetches real CN equity daily data, and computes performance metrics.
"""
from __future__ import annotations

import math
from typing import Any

from sqlalchemy.orm import Session

from app.services.market_data import (
    MarketDataError,
    get_or_fetch_cn_equity_daily_prices,
    normalize_backtest_params,
)
from app.services.sandbox_runner import (
    StrategyMemoryError,
    StrategySandboxError,
    StrategyTimeoutError,
    StrategyValidationError,
    execute_strategy_subprocess,
)


def compute_metrics(equity_curve: list[float], initial_capital: float) -> dict[str, float]:
    """Compute core performance metrics from an equity curve."""
    if len(equity_curve) < 2 or initial_capital <= 0:
        return {"error": "权益曲线数据不足。"}

    returns = []
    for i in range(1, len(equity_curve)):
        previous = equity_curve[i - 1]
        current = equity_curve[i]
        if previous <= 0:
            returns.append(0.0)
        else:
            returns.append((current - previous) / previous)

    total_return = (equity_curve[-1] / initial_capital) - 1
    average_return = sum(returns) / len(returns) if returns else 0.0
    variance = sum((value - average_return) ** 2 for value in returns) / len(returns) if returns else 0.0
    std_return = math.sqrt(variance)
    downside_returns = [value for value in returns if value < 0]
    downside_variance = (
        sum(value**2 for value in downside_returns) / len(downside_returns)
        if downside_returns
        else 0.0
    )
    downside_std = math.sqrt(downside_variance)

    peak = equity_curve[0]
    max_drawdown = 0.0
    for value in equity_curve:
        peak = max(peak, value)
        if peak > 0:
            max_drawdown = max(max_drawdown, (peak - value) / peak)

    periods = max(len(returns), 1)
    annual_return = (equity_curve[-1] / initial_capital) ** (252 / periods) - 1 if equity_curve[-1] > 0 else -1.0
    sharpe_ratio = (average_return / std_return) * math.sqrt(252) if std_return > 0 else 0.0
    sortino_ratio = (average_return / downside_std) * math.sqrt(252) if downside_std > 0 else 0.0
    calmar_ratio = annual_return / max_drawdown if max_drawdown > 0 else 0.0
    win_rate = (sum(1 for value in returns if value > 0) / len(returns)) if returns else 0.0

    return {
        "total_return": round(total_return * 100, 2),
        "annual_return": round(annual_return * 100, 2),
        "sharpe_ratio": round(sharpe_ratio, 4),
        "sortino_ratio": round(sortino_ratio, 4),
        "calmar_ratio": round(calmar_ratio, 4),
        "max_drawdown": round(max_drawdown * 100, 2),
        "win_rate": round(win_rate * 100, 2),
        "total_trades": len(returns),
        "final_equity": round(equity_curve[-1], 2),
    }


def run_backtest(code: str, params: dict[str, Any], session: Session | None = None) -> dict[str, Any]:
    """Execute a user strategy against real CN equity daily data."""
    try:
        normalized_params = normalize_backtest_params(params)
        prices = get_or_fetch_cn_equity_daily_prices(
            session=session,
            symbol=normalized_params["symbol"],
            start_date=normalized_params["start_date"],
            end_date=normalized_params["end_date"],
            market=normalized_params["market"],
            data_source=normalized_params["data_source"],
        )
        equity_curve = execute_strategy_subprocess(
            code=code,
            prices=prices,
            capital=normalized_params["initial_capital"],
        )
    except (MarketDataError, StrategyValidationError, StrategyTimeoutError, StrategyMemoryError, StrategySandboxError) as exc:
        return {"error": str(exc)}

    if len(equity_curve) < 2:
        return {"error": "策略必须返回至少两个点的权益曲线。"}

    result_prices = prices[: len(equity_curve)]
    metrics = compute_metrics(equity_curve, normalized_params["initial_capital"])
    if "error" in metrics:
        return {"error": metrics["error"]}

    return {
        "metrics": metrics,
        "equity_curve": [round(value, 2) for value in equity_curve],
        "dates": [price["date"] for price in result_prices],
        "price_data": result_prices,
        "meta": {
            "symbol": normalized_params["symbol"],
            "market": normalized_params["market"],
            "data_source": normalized_params["data_source"],
            "data_points": len(result_prices),
            "data_start": result_prices[0]["date"],
            "data_end": result_prices[-1]["date"],
        },
    }
