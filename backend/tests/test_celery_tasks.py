"""Celery task tests."""

from unittest.mock import patch

import pytest
from django.contrib.auth import get_user_model

from apps.notifications.models import Notification
from apps.notifications.tasks import cleanup_old_notifications, create_notification_task

User = get_user_model()


@pytest.mark.django_db
class TestCeleryTasks:
    def test_create_notification_task_registered(self):
        assert create_notification_task.name.endswith("create_notification_task")

    def test_create_notification_task_executes(self, user):
        result = create_notification_task(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.updated",
            title="Async",
            message="Created via task",
            dedup_key="celery:test:1",
        )
        assert result is not None
        assert Notification.objects.filter(pk=result.id).exists()

    def test_create_notification_task_idempotent(self, user):
        create_notification_task(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.updated",
            title="Idempotent",
            message="Message",
            dedup_key="celery:idempotent:1",
        )
        create_notification_task(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.updated",
            title="Idempotent",
            message="Message",
            dedup_key="celery:idempotent:1",
        )
        assert Notification.objects.filter(dedup_key="celery:idempotent:1").count() == 1

    def test_create_notification_skips_inactive_recipient(self, user):
        user.is_active = False
        user.save()
        result = create_notification_task(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.updated",
            title="Skip",
            message="Skip",
        )
        assert result is None

    def test_create_notification_skips_missing_recipient(self):
        result = create_notification_task(
            recipient_id=99999,
            actor_id=None,
            notification_type="task.updated",
            title="Missing",
            message="Missing",
        )
        assert result is None

    def test_cleanup_old_notifications(self, user):
        notification = Notification.objects.create(
            recipient=user,
            notification_type="task.updated",
            title="Old",
            message="Old",
            is_read=True,
        )
        Notification.objects.filter(pk=notification.pk).update(
            created_at="2020-01-01T00:00:00Z"
        )
        deleted = cleanup_old_notifications(days=30)
        assert deleted >= 1

    def test_retry_on_transient_failure(self, user):
        with patch(
            "apps.notifications.tasks.create_notification_sync",
            side_effect=[Exception("db unavailable"), None],
        ) as mock_sync:
            with pytest.raises(Exception):
                create_notification_task.apply(
                    args=[],
                    kwargs={
                        "recipient_id": user.id,
                        "actor_id": None,
                        "notification_type": "task.updated",
                        "title": "Retry",
                        "message": "Retry",
                    },
                    throw=True,
                )
            assert mock_sync.call_count >= 1
