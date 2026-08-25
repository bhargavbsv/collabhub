import logging

from celery import shared_task
from django.contrib.auth import get_user_model

from .create import create_notification_sync

logger = logging.getLogger(__name__)
User = get_user_model()


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=600,
    retry_jitter=True,
    max_retries=3,
    dont_autoretry_for=(ValueError,),
)
def create_notification_task(
    self,
    recipient_id: int,
    actor_id: int | None,
    notification_type: str,
    title: str,
    message: str,
    metadata: dict | None = None,
    dedup_key: str | None = None,
):
    """
    Purpose: Create a notification asynchronously after a business event.
    Trigger: transaction.on_commit from queue_notification().
    Idempotency: dedup_key prevents duplicate notifications on retry.
    """
    if not User.objects.filter(pk=recipient_id, is_active=True).exists():
        logger.warning("Notification recipient %s not found or inactive; skipping.", recipient_id)
        return None

    if actor_id and not User.objects.filter(pk=actor_id).exists():
        actor_id = None

    try:
        return create_notification_sync(
            recipient_id=recipient_id,
            actor_id=actor_id,
            notification_type=notification_type,
            title=title,
            message=message,
            metadata=metadata,
            dedup_key=dedup_key,
        )
    except Exception as exc:
        logger.exception("Failed to create notification for recipient %s", recipient_id)
        raise self.retry(exc=exc) from exc


@shared_task
def cleanup_old_notifications(days: int = 90):
    """
    Purpose: Remove read notifications older than the retention period.
    Trigger: Periodic Celery beat schedule (manual invocation in development).
    """
    from datetime import timedelta

    from django.utils import timezone

    from .models import Notification

    cutoff = timezone.now() - timedelta(days=days)
    deleted, _ = Notification.objects.filter(is_read=True, created_at__lt=cutoff).delete()
    logger.info("Cleaned up %s old notifications", deleted)
    return deleted
