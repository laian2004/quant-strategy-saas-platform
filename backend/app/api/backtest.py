from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.models.strategy import Strategy
from app.models.backtest import BacktestResult
from app.schemas.backtest import BacktestSubmit, BacktestStatusResponse, BacktestReportResponse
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

    bt = BacktestResult(
        strategy_id=data.strategy_id,
        user_id=user_id,
        status="pending",
        params=data.params,
    )
    db.add(bt)
    await db.flush()
    await db.refresh(bt)

    # Dispatch Celery task (with mock fallback)
    run_backtest_task.delay(bt.id, strategy.code, data.params)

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
