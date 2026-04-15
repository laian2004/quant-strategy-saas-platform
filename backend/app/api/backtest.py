from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from fastapi import APIRouter, Depends, HTTPException

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.models.backtest import BacktestResult
from app.models.strategy import Strategy
from app.schemas.backtest import BacktestReportResponse, BacktestStatusResponse, BacktestSubmit
from app.services.market_data import MarketDataError, normalize_backtest_params
from app.tasks.backtest_task import run_backtest_task

router = APIRouter(prefix="/api/backtest", tags=["backtest"])


@router.post("/submit", response_model=BacktestStatusResponse, status_code=201)
async def submit_backtest(
    data: BacktestSubmit,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Strategy).where(Strategy.id == data.strategy_id, Strategy.user_id == user_id)
    )
    strategy = result.scalar_one_or_none()
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")

    try:
        normalized_params = normalize_backtest_params(data.params.model_dump())
    except MarketDataError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    bt = BacktestResult(
        strategy_id=data.strategy_id,
        user_id=user_id,
        status="pending",
        params=normalized_params,
    )
    db.add(bt)
    await db.flush()
    await db.commit()
    await db.refresh(bt)

    # Dispatch Celery task (with mock fallback)
    run_backtest_task.delay(bt.id, strategy.code, normalized_params)

    return bt


@router.get("/status/{backtest_id}", response_model=BacktestStatusResponse)
async def get_backtest_status(
    backtest_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(BacktestResult).where(
            BacktestResult.id == backtest_id, BacktestResult.user_id == user_id
        )
    )
    bt = result.scalar_one_or_none()
    if not bt:
        raise HTTPException(status_code=404, detail="Backtest not found")
    return bt


@router.get("/report/{backtest_id}", response_model=BacktestReportResponse)
async def get_backtest_report(
    backtest_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(BacktestResult).where(
            BacktestResult.id == backtest_id, BacktestResult.user_id == user_id
        )
    )
    bt = result.scalar_one_or_none()
    if not bt:
        raise HTTPException(status_code=404, detail="Backtest not found")
    return bt


@router.get("/history", response_model=List[BacktestReportResponse])
async def list_backtests(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(BacktestResult)
        .where(BacktestResult.user_id == user_id)
        .order_by(BacktestResult.created_at.desc())
    )
    return result.scalars().all()
