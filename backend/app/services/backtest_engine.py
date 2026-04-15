"""
Backtest engine: executes strategy code in a restricted sandbox,
generates simulated price data, and computes performance metrics.
"""
import math
import random
from typing import Any


def generate_price_data(
    start_date: str, end_date: str, initial_price: float = 100.0
) -> list[dict]:
    """Generate simulated daily OHLCV price data."""
    from datetime import datetime, timedelta

    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    days = (end - start).days
    if days <= 0:
        days = 252

    prices = []
    price = initial_price
    for i in range(days):
        date = start + timedelta(days=i)
        if date.weekday() >= 5:
            continue
        change = random.gauss(0.0005, 0.02)
        open_p = price
        close_p = price * (1 + change)
        high_p = max(open_p, close_p) * (1 + abs(random.gauss(0, 0.005)))
        low_p = min(open_p, close_p) * (1 - abs(random.gauss(0, 0.005)))
        volume = random.randint(100000, 5000000)
        prices.append({
            "date": date.strftime("%Y-%m-%d"),
            "open": round(open_p, 2),
            "high": round(high_p, 2),
            "low": round(low_p, 2),
            "close": round(close_p, 2),
            "volume": volume,
        })
        price = close_p
    return prices


def compute_metrics(equity_curve: list[float], initial_capital: float) -> dict:
    """Compute Sharpe ratio, max drawdown, total return, etc."""
    if len(equity_curve) < 2:
        return {"error": "Insufficient data"}

    returns = []
    for i in range(1, len(equity_curve)):
        r = (equity_curve[i] - equity_curve[i - 1]) / equity_curve[i - 1]
        returns.append(r)

    total_return = (equity_curve[-1] - initial_capital) / initial_capital
    avg_return = sum(returns) / len(returns) if returns else 0
    std_return = (
        math.sqrt(sum((r - avg_return) ** 2 for r in returns) / len(returns))
        if returns
        else 1
    )
    sharpe_ratio = (avg_return / std_return) * math.sqrt(252) if std_return > 0 else 0

    peak = equity_curve[0]
    max_drawdown = 0
    for val in equity_curve:
        if val > peak:
            peak = val
        dd = (peak - val) / peak
        if dd > max_drawdown:
            max_drawdown = dd

    win_trades = sum(1 for r in returns if r > 0)
    win_rate = win_trades / len(returns) if returns else 0

    return {
        "total_return": round(total_return * 100, 2),
        "sharpe_ratio": round(sharpe_ratio, 4),
        "max_drawdown": round(max_drawdown * 100, 2),
        "win_rate": round(win_rate * 100, 2),
        "total_trades": len(returns),
        "final_equity": round(equity_curve[-1], 2),
        "annual_return": round(total_return / max(len(equity_curve) / 252, 0.01) * 100, 2),
    }


def run_backtest(code: str, params: dict) -> dict:
    """
    Execute strategy code in a sandboxed environment and return results.
    The strategy code should define a `strategy(prices, capital)` function
    that returns a list of equity values.
    """
    start_date = params.get("start_date", "2023-01-01")
    end_date = params.get("end_date", "2024-01-01")
    initial_capital = params.get("initial_capital", 100000.0)

    prices = generate_price_data(start_date, end_date)
    if not prices:
        return {"error": "No price data generated"}

    # Sandbox execution
    sandbox_globals: dict[str, Any] = {
        "__builtins__": {
            "range": range, "len": len, "max": max, "min": min,
            "abs": abs, "sum": sum, "round": round, "float": float,
            "int": int, "list": list, "dict": dict, "enumerate": enumerate,
            "zip": zip, "map": map, "filter": filter, "sorted": sorted,
            "True": True, "False": False, "None": None,
            "print": lambda *a, **k: None,
        }
    }
    sandbox_locals: dict[str, Any] = {}

    try:
        exec(code, sandbox_globals, sandbox_locals)
    except Exception as e:
        return {"error": f"Strategy code compilation error: {str(e)}"}

    strategy_fn = sandbox_locals.get("strategy")
    if not callable(strategy_fn):
        return {"error": "Strategy must define a `strategy(prices, capital)` function"}

    try:
        equity_curve = strategy_fn(prices, initial_capital)
    except Exception as e:
        return {"error": f"Strategy execution error: {str(e)}"}

    if not isinstance(equity_curve, list) or len(equity_curve) < 2:
        return {"error": "Strategy must return a list of equity values"}

    metrics = compute_metrics(equity_curve, initial_capital)
    dates = [p["date"] for p in prices[: len(equity_curve)]]

    return {
        "metrics": metrics,
        "equity_curve": [round(v, 2) for v in equity_curve],
        "dates": dates,
        "price_data": prices[: len(equity_curve)],
    }
