from __future__ import annotations

import os

from celery import Celery


def make_celery(app=None):
    broker_url = os.getenv("TASK_QUEUE_BROKER_URL")
    result_backend = os.getenv("TASK_QUEUE_RESULT_BACKEND")
    celery = Celery(
        app.import_name if app else __name__,
        broker=broker_url,
        backend=result_backend,
    )

    if app:
        celery.conf.update(app.config)

        class ContextTask(celery.Task):
            def __call__(self, *args, **kwargs):
                with app.app_context():
                    return super().__call__(*args, **kwargs)

        celery.Task = ContextTask
    return celery
