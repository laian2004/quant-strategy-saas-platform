from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class BacktestParams(BaseModel):
    symbol: str = "000001.SZ"
    market: str = "cn_equity"
    data_source: str = "akshare"
    start_date: str = "2023-01-01"
    end_date: str = "2024-01-01"
    initial_capital: float = 100000.0


class PricePoint(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    symbol: str


class BacktestMetrics(BaseModel):
    total_return: float
    annual_return: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    max_drawdown: float
    win_rate: float
    total_trades: int
    final_equity: float


class BacktestMeta(BaseModel):
    symbol: str
    market: str
    data_source: str
    data_points: int
    data_start: str
    data_end: str


class BacktestPayload(BaseModel):
    metrics: BacktestMetrics
    equity_curve: list[float]
    dates: list[str]
    price_data: list[PricePoint]
    meta: BacktestMeta


class BacktestSubmit(BaseModel):
    strategy_id: int
    params: BacktestParams = Field(default_factory=BacktestParams)


class BacktestStatusResponse(BaseModel):
    id: int
    strategy_id: int
    status: str
    params: Optional[BacktestParams] = None
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class BacktestReportResponse(BaseModel):
    id: int
    strategy_id: int
    status: str
    params: Optional[BacktestParams] = None
    result: Optional[BacktestPayload] = None
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
