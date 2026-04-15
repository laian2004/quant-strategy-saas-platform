"""
Celery backtest task with synchronous mock fallback.
"""
import logging
from datetime import datetime, timezone

from app.tasks.celery_app import get_celery_app, is_mock_mode, MockTask
from app.services.backtest_engine import run_backtest

logger = logging.getLogger(__name__)


def _execute_backtest(backtest_id: int, strategy_code: str, params: dict):
    """Core backtest execution logic shared by Celery and mock mode."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.core.config import settings
    from app.models.backtest import BacktestResult

    # Use a sync engine in the worker/mock task context.
    sync_url = settings.sync_database_url
    engine = create_engine(sync_url)

    with Session(engine) as session:
        bt = session.get(BacktestResult, backtest_id)
        if not bt:
            logger.error(f"Backtest {backtest_id} not found")
            return

        bt.status = "running"
        session.commit()

        try:
            result = run_backtest(strategy_code, params or {}, session=session)
            if "error" in result:
                bt.status = "failed"
                bt.error_message = result["error"]
            else:
                bt.status = "completed"
                bt.result = result
            bt.completed_at = datetime.now(timezone.utc)
            session.commit()
        except Exception as e:
            bt.status = "failed"
            bt.error_message = str(e)
            bt.completed_at = datetime.now(timezone.utc)
            session.commit()
            logger.exception(f"Backtest {backtest_id} failed")


# Register as Celery task or mock
celery_app = get_celery_app()

if celery_app and not is_mock_mode():
    @celery_app.task(name="run_backtest_task", bind=True, max_retries=2)
    def run_backtest_task(self, backtest_id: int, strategy_code: str, params: dict):
        _execute_backtest(backtest_id, strategy_code, params)
else:
    run_backtest_task = MockTask(_execute_backtest)
    logger.info("Backtest task using synchronous mock mode")
