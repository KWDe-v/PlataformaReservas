import pytest

pytest.importorskip("celery")

from booking.worker import celery_app


def test_celery_configured() -> None:
    assert celery_app.main == "booking"
    assert celery_app.conf.task_acks_late is True
