import logging

from django.conf import settings
from django.db import transaction

from apps.realtime.scheduling import run_after_commit

logger = logging.getLogger(__name__)


def queue_notification(
    *,
    recipient_id: int,
    actor_id: int | None,
    notification_type: str,
    title: str,
    message: str,
    metadata: dict | None = None,
    dedup_key: str | None = None,
) -> None:
    """Queue notification creation via Celery after the current transaction commits."""

    def _dispatch():
        from .tasks import create_notification_task

        create_notification_task.delay(
            recipient_id=recipient_id,
            actor_id=actor_id,
            notification_type=notification_type,
            title=title,
            message=message,
            metadata=metadata or {},
            dedup_key=dedup_key,
        )

    if getattr(settings, "NOTIFICATIONS_EAGER_DISPATCH", False):
        _dispatch()
    else:
        transaction.on_commit(_dispatch)
