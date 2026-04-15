from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class BacktestSubmit(BaseModel):
    strategy_id: int
    params: Optional[dict] = {
        "start_date": "2023-01-01",
        "end_date": "2024-01-01",
        "initial_capital": 100000.0,
    }


class BacktestStatusResponse(BaseModel):
    id: int
    strategy_id: int
    status: str
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class BacktestReportResponse(BaseModel):
    id: int
    strategy_id: int
    status: str
    params: Optional[dict] = None
    result: Optional[Any] = None
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
