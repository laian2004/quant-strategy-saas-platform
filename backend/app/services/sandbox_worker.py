from __future__ import annotations

import json
import math
import sys
from typing import Any

try:
    import resource
except ImportError:  # pragma: no cover - non-POSIX fallback
    resource = None

SAFE_BUILTINS = {
    "range": range,
    "len": len,
    "max": max,
    "min": min,
    "abs": abs,
    "sum": sum,
    "round": round,
    "float": float,
    "int": int,
    "bool": bool,
    "list": list,
    "dict": dict,
    "tuple": tuple,
    "set": set,
    "enumerate": enumerate,
    "zip": zip,
    "map": map,
    "filter": filter,
    "sorted": sorted,
    "all": all,
    "any": any,
    "reversed": reversed,
    "print": lambda *args, **kwargs: None,
    "True": True,
    "False": False,
    "None": None,
}


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        _set_memory_limit(int(payload.get("memory_limit_mb", 256)))
        code = payload["code"]
        prices = payload["prices"]
        capital = float(payload["capital"])

        sandbox_globals: dict[str, Any] = {"__builtins__": SAFE_BUILTINS}
        sandbox_locals: dict[str, Any] = {}
        exec(compile(code, "<strategy>", "exec"), sandbox_globals, sandbox_locals)

        strategy_fn = sandbox_locals.get("strategy") or sandbox_globals.get("strategy")
        if not callable(strategy_fn):
            return _emit_error("invalid_output", "策略必须定义 strategy(prices, capital) 函数。")

        equity_curve = strategy_fn(prices, capital)
        if not isinstance(equity_curve, list) or len(equity_curve) < 2:
            return _emit_error("invalid_output", "策略必须返回至少包含两个点的权益曲线列表。")
        if len(equity_curve) > len(prices):
            return _emit_error("invalid_output", "权益曲线长度不能超过价格序列长度。")

        normalized = []
        for value in equity_curve:
            numeric = float(value)
            if not math.isfinite(numeric):
                return _emit_error("invalid_output", "权益曲线中包含非有限数值。")
            normalized.append(numeric)

        sys.stdout.write(json.dumps({"status": "ok", "equity_curve": normalized}))
        return 0
    except MemoryError:
        return _emit_error("memory_limit", "策略执行超出内存限制。")
    except SyntaxError as exc:
        return _emit_error("compile_error", f"策略编译失败：{exc.msg}（第 {exc.lineno} 行）。")
    except Exception as exc:
        return _emit_error("runtime_error", str(exc))


def _set_memory_limit(memory_limit_mb: int) -> None:
    if resource is None or memory_limit_mb <= 0:
        return
    limit_bytes = int(memory_limit_mb) * 1024 * 1024
    try:
        _, hard_limit = resource.getrlimit(resource.RLIMIT_AS)
        if hard_limit in (-1, resource.RLIM_INFINITY):
            resource.setrlimit(resource.RLIMIT_AS, (limit_bytes, hard_limit))
            return

        soft_limit = min(limit_bytes, hard_limit)
        resource.setrlimit(resource.RLIMIT_AS, (soft_limit, hard_limit))
    except (OSError, ValueError):
        # Some macOS / sandboxed environments do not allow lowering RLIMIT_AS.
        # In that case we continue without an address-space limit and rely on
        # timeout, AST validation, and output caps as fallback controls.
        return


def _emit_error(error_code: str, error: str) -> int:
    sys.stdout.write(json.dumps({"status": "error", "error_code": error_code, "error": error}))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
