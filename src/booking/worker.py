"""Celery application for Plataforma de Reservas."""
from __future__ import annotations

import os

from celery import Celery


def make_celery() -> Celery:
    """Create the configured Celery app from the environment."""
    broker = os.getenv("RABBITMQ_URL") or os.getenv("REDIS_URL", "redis://localhost:6379/0")
    backend = os.getenv("REDIS_URL", "redis://localhost:6379/1")
    app = Celery("booking", broker=broker, backend=backend)
    app.conf.update(task_acks_late=True, worker_prefetch_multiplier=1,
                    task_reject_on_worker_lost=True)
    # Execução síncrona em testes/ambientes sem broker (CELERY_TASK_ALWAYS_EAGER).
    # O backend em memória permite recuperar o resultado sem Redis/RabbitMQ.
    if os.getenv("CELERY_TASK_ALWAYS_EAGER", "false").lower() in {"1", "true", "yes"}:
        app.conf.update(
            task_always_eager=True,
            task_eager_propagates=True,
            task_store_eager_result=True,
            broker_url="memory://",
            result_backend="cache+memory://",
        )
    app.autodiscover_tasks(["booking"])
    return app


celery_app = make_celery()
