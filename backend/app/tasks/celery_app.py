"""
Celery application configuration with Redis mock fallback.
When Redis is unavailable, tasks execute synchronously.
"""
import logging

logger = logging.getLogger(__name__)

_celery_app = None
_use_mock = False


def _try_create_celery():
    global _celery_app, _use_mock
    try:
        import redis as redis_lib
        from app.core.config import settings

        r = redis_lib.Redis.from_url(settings.REDIS_URL or "redis://localhost:6379/0", socket_timeout=2)
        r.ping()

        from celery import Celery

        app = Celery("quant_saas")
        app.conf.update(
            broker_url=settings.CELERY_BROKER_URL,
            result_backend=settings.CELERY_RESULT_BACKEND,
            task_serializer="json",
            result_serializer="json",
            accept_content=["json"],
            timezone="UTC",
            task_track_started=True,
        )
        _celery_app = app
        _use_mock = False
        logger.info("Celery connected to Redis successfully")
        return app
    except Exception as e:
        logger.warning(f"Redis unavailable ({e}), using synchronous mock fallback")
        _use_mock = True
        return None


def get_celery_app():
    global _celery_app
    if _celery_app is None and not _use_mock:
        _try_create_celery()
    return _celery_app


def is_mock_mode() -> bool:
    if _celery_app is None and not _use_mock:
        _try_create_celery()
    return _use_mock


class MockAsyncResult:
    """Mock result for synchronous fallback."""
    def __init__(self, task_id: str):
        self.id = task_id


class MockTask:
    """Wraps a function to provide .delay() that runs synchronously."""
    def __init__(self, func):
        self._func = func
        self.name = func.__name__

    def delay(self, *args, **kwargs):
        self._func(*args, **kwargs)
        return MockAsyncResult("sync")

    def __call__(self, *args, **kwargs):
        return self._func(*args, **kwargs)


# Initialize on import
_try_create_celery()
