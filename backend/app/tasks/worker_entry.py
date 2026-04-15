"""Entry point for running the Celery worker in production."""
from __future__ import annotations

from app.tasks.backtest_task import celery_app


def main() -> None:
    if celery_app is None:
        raise RuntimeError("Celery app is unavailable. Check REDIS_URL / CELERY_BROKER_URL.")
    celery_app.worker_main(["worker", "--loglevel=info"])


if __name__ == "__main__":
    main()
