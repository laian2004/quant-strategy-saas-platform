#!/usr/bin/env python3
"""End-to-end smoke test for QuantSaaS live A-share backtests."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request


def request_json(method: str, url: str, payload: dict | None = None, token: str | None = None) -> dict | list:
    data = None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8")
            return json.loads(body or "{}")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"{method} {url} failed: {exc.code} {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"{method} {url} failed: {exc.reason}") from exc


def ensure_health(base_url: str) -> dict:
    health = request_json("GET", f"{base_url}/api/health")
    if not isinstance(health, dict) or health.get("status") != "ok":
        raise RuntimeError(f"Health check failed: {health}")
    return health


def ensure_templates(base_url: str) -> list[dict]:
    templates = request_json("GET", f"{base_url}/api/templates")
    if not isinstance(templates, list) or len(templates) < 1:
        raise RuntimeError("Template endpoint returned no strategies.")
    return templates


def ensure_strategy(base_url: str, token: str, strategy_name: str | None = None) -> dict:
    strategies = request_json("GET", f"{base_url}/api/strategies/", token=token)
    if not isinstance(strategies, list):
        raise RuntimeError("Strategy list response is not a list.")
    if strategy_name:
        for strategy in strategies:
            if strategy.get("name") == strategy_name:
                return strategy
    if strategies:
        return strategies[0]

    strategy = request_json(
        "POST",
        f"{base_url}/api/strategies/",
        token=token,
        payload={
            "name": "Smoke Test Strategy",
            "description": "Used by the end-to-end smoke test.",
            "code": (
                "def strategy(prices, capital):\n"
                "    curve = []\n"
                "    for index, _ in enumerate(prices):\n"
                "        curve.append(capital * (1 + 0.001 * index))\n"
                "    return curve\n"
            ),
        },
    )
    return strategy


def poll_backtest(base_url: str, token: str, backtest_id: int, timeout_seconds: int, poll_interval: float) -> dict:
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        status = request_json("GET", f"{base_url}/api/backtest/status/{backtest_id}", token=token)
        if status["status"] in {"completed", "failed"}:
            return status
        time.sleep(poll_interval)
    raise RuntimeError(f"Backtest {backtest_id} did not finish within {timeout_seconds} seconds.")


def ensure_history_contains(base_url: str, token: str, backtest_id: int) -> list[dict]:
    history = request_json("GET", f"{base_url}/api/backtest/history", token=token)
    if not isinstance(history, list):
        raise RuntimeError("Backtest history response is not a list.")
    if not any(item.get("id") == backtest_id for item in history):
        raise RuntimeError(f"Backtest {backtest_id} not found in history.")
    return history


def validate_report(report: dict, expected_symbol: str) -> tuple[dict, dict]:
    result = report.get("result") or {}
    meta = result.get("meta") or {}
    metrics = result.get("metrics") or {}

    required_meta = {"symbol", "market", "data_source", "data_points", "data_start", "data_end"}
    required_metrics = {"total_return", "annual_return", "sharpe_ratio", "max_drawdown", "final_equity"}

    missing_meta = sorted(required_meta - set(meta.keys()))
    missing_metrics = sorted(required_metrics - set(metrics.keys()))
    if missing_meta:
        raise RuntimeError(f"Report meta is missing fields: {missing_meta}")
    if missing_metrics:
        raise RuntimeError(f"Report metrics are missing fields: {missing_metrics}")
    if meta["symbol"] != expected_symbol:
        raise RuntimeError(f"Report symbol mismatch: expected {expected_symbol}, got {meta['symbol']}")
    if not result.get("equity_curve"):
        raise RuntimeError("Report equity curve is empty.")
    if not result.get("price_data"):
        raise RuntimeError("Report price data is empty.")
    return meta, metrics


def write_report(path: str | None, payload: dict) -> None:
    if not path:
        return
    report_path = Path(path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a QuantSaaS live A-share backtest smoke test.")
    parser.add_argument("--base-url", default="http://127.0.0.1:8001", help="Backend base URL")
    parser.add_argument("--username", default="demo", help="Login username")
    parser.add_argument("--password", default="demo123456", help="Login password")
    parser.add_argument("--symbol", default="000001.SZ", help="A-share symbol")
    parser.add_argument("--start-date", default="2024-01-02", help="Backtest start date")
    parser.add_argument("--end-date", default="2024-01-31", help="Backtest end date")
    parser.add_argument("--initial-capital", type=float, default=100000.0, help="Initial capital")
    parser.add_argument("--strategy-name", default=None, help="Prefer an existing strategy with this name")
    parser.add_argument("--report-out", default=None, help="Optional path to write the full report JSON")
    parser.add_argument("--timeout-seconds", type=int, default=60, help="Polling timeout")
    parser.add_argument("--poll-interval", type=float, default=2.0, help="Polling interval")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    health = ensure_health(base_url)
    templates = ensure_templates(base_url)
    login = request_json(
        "POST",
        f"{base_url}/api/auth/login",
        payload={"username": args.username, "password": args.password},
    )
    token = login["access_token"]

    strategy = ensure_strategy(base_url, token, strategy_name=args.strategy_name)
    submission = request_json(
        "POST",
        f"{base_url}/api/backtest/submit",
        token=token,
        payload={
            "strategy_id": strategy["id"],
            "params": {
                "symbol": args.symbol,
                "start_date": args.start_date,
                "end_date": args.end_date,
                "initial_capital": args.initial_capital,
            },
        },
    )

    final_status = poll_backtest(
        base_url=base_url,
        token=token,
        backtest_id=submission["id"],
        timeout_seconds=args.timeout_seconds,
        poll_interval=args.poll_interval,
    )
    history = ensure_history_contains(base_url, token, submission["id"])
    report = request_json("GET", f"{base_url}/api/backtest/report/{submission['id']}", token=token)
    write_report(args.report_out, report)

    if final_status["status"] != "completed":
        message = report.get("error_message") or final_status.get("error_message") or "unknown error"
        raise RuntimeError(f"Backtest failed: {message}")

    meta, metrics = validate_report(report, expected_symbol=args.symbol)

    summary = {
        "service": health.get("service"),
        "template_count": len(templates),
        "strategy_id": strategy["id"],
        "strategy_name": strategy.get("name"),
        "backtest_id": submission["id"],
        "status": final_status["status"],
        "symbol": meta.get("symbol"),
        "market": meta.get("market"),
        "data_source": meta.get("data_source"),
        "data_points": meta.get("data_points"),
        "date_range": [meta.get("data_start"), meta.get("data_end")],
        "final_equity": metrics.get("final_equity"),
        "total_return": metrics.get("total_return"),
        "history_count": len(history),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        raise SystemExit(1)
