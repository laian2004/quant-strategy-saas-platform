from __future__ import annotations

import ast
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from app.core.config import settings


class StrategySandboxError(RuntimeError):
    pass


class StrategyValidationError(StrategySandboxError):
    pass


class StrategyTimeoutError(StrategySandboxError):
    pass


class StrategyMemoryError(StrategySandboxError):
    pass


DISALLOWED_CALLS = {
    "exec",
    "eval",
    "open",
    "compile",
    "input",
    "__import__",
    "globals",
    "locals",
    "vars",
    "getattr",
    "setattr",
    "delattr",
    "dir",
    "help",
    "breakpoint",
}
DISALLOWED_NAMES = {
    "os",
    "sys",
    "subprocess",
    "socket",
    "pathlib",
    "inspect",
    "builtins",
    "__builtins__",
}
WORKER_PATH = Path(__file__).with_name("sandbox_worker.py")


def validate_strategy_code(code: str) -> None:
    if not code.strip():
        raise StrategyValidationError("策略代码不能为空。")
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        raise StrategyValidationError(f"策略编译失败：{exc.msg}（第 {exc.lineno} 行）。") from exc

    strategy_found = False
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            raise StrategyValidationError("策略中禁止使用 import 语句。")
        if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            raise StrategyValidationError("策略中禁止访问双下划线属性。")
        if isinstance(node, ast.Name) and node.id in DISALLOWED_NAMES:
            raise StrategyValidationError(f"策略中禁止访问 `{node.id}`。")
        if isinstance(node, ast.Call):
            func_name = _call_name(node.func)
            if func_name in DISALLOWED_CALLS:
                raise StrategyValidationError(f"策略中禁止调用 `{func_name}`。")
        if isinstance(node, ast.FunctionDef) and node.name == "strategy":
            strategy_found = True
            if len(node.args.args) < 2:
                raise StrategyValidationError("strategy 函数必须接收 prices 和 capital 两个参数。")

    if not strategy_found:
        raise StrategyValidationError("策略必须定义 `strategy(prices, capital)` 函数。")


def execute_strategy_subprocess(code: str, prices: list[dict[str, Any]], capital: float) -> list[float]:
    validate_strategy_code(code)
    payload = {
        "code": code,
        "prices": prices,
        "capital": capital,
        "memory_limit_mb": settings.EXECUTION_MEMORY_MB,
        "output_limit_chars": settings.EXECUTION_OUTPUT_LIMIT_CHARS,
    }
    try:
        proc = subprocess.run(
            [sys.executable, str(WORKER_PATH)],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            timeout=settings.EXECUTION_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise StrategyTimeoutError("策略执行超时，请缩短回测区间或简化逻辑。") from exc

    stdout = (proc.stdout or "").strip()
    stderr = (proc.stderr or "").strip()
    if len(stdout) > settings.EXECUTION_OUTPUT_LIMIT_CHARS or len(stderr) > settings.EXECUTION_OUTPUT_LIMIT_CHARS:
        raise StrategySandboxError("策略执行输出过大，已被系统拦截。")

    try:
        response = json.loads(stdout or "{}")
    except json.JSONDecodeError as exc:
        raise StrategySandboxError("策略执行返回了无法解析的结果。") from exc

    if proc.returncode != 0 or response.get("status") == "error":
        error_code = response.get("error_code")
        error_message = response.get("error") or stderr or "策略执行失败。"
        if error_code == "memory_limit":
            raise StrategyMemoryError("策略执行超出内存限制。")
        if error_code == "compile_error":
            raise StrategyValidationError(error_message)
        if error_code == "runtime_error":
            raise StrategySandboxError(f"策略运行失败：{error_message}")
        if error_code == "invalid_output":
            raise StrategySandboxError(error_message)
        raise StrategySandboxError(error_message)

    equity_curve = response.get("equity_curve")
    if not isinstance(equity_curve, list):
        raise StrategySandboxError("策略必须返回权益曲线列表。")
    return [float(value) for value in equity_curve]


def _call_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    return None
