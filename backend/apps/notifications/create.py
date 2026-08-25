import logging

from .models import Notification
from .serializers import NotificationSerializer
from apps.realtime.broadcast import broadcast_user_event

logger = logging.getLogger(__name__)


def create_notification_sync(
    *,
    recipient_id: int,
    actor_id: int | None,
    notification_type: str,
    title: str,
    message: str,
    metadata: dict | None = None,
    dedup_key: str | None = None,
):
    """Synchronous notification creation (used by Celery task and tests)."""
    if dedup_key and Notification.objects.filter(dedup_key=dedup_key).exists():
        logger.debug("Skipping duplicate notification: %s", dedup_key)
        return None

    notification = Notification.objects.create(
        recipient_id=recipient_id,
        actor_id=actor_id,
        notification_type=notification_type,
        title=title,
        message=message,
        metadata=metadata or {},
        dedup_key=dedup_key,
    )
    payload = NotificationSerializer(notification).data
    broadcast_user_event(recipient_id, "notification.created", payload)
    return notification
