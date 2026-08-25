"""Notification API tests."""

import pytest

from apps.notifications.models import Notification
from apps.notifications.create import create_notification_sync
from tests.conftest import NOTIFICATIONS_URL, TASKS_URL


@pytest.mark.django_db
class TestNotifications:
    def test_notification_created_on_task_assignment(
        self, authenticated_client, task, user_b, workspace_with_member
    ):
        response = authenticated_client.patch(
            f"{TASKS_URL}{task.id}/",
            {"assignee": user_b.id},
            format="json",
        )
        assert response.status_code == 200
        notifications = Notification.objects.filter(recipient=user_b, notification_type="task.assigned")
        assert notifications.exists()

    def test_list_notifications(self, authenticated_client, user):
        create_notification_sync(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.updated",
            title="Test",
            message="Test message",
        )
        response = authenticated_client.get(NOTIFICATIONS_URL)
        assert response.status_code == 200
        assert response.data["count"] >= 1

    def test_unread_count(self, authenticated_client, user):
        create_notification_sync(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.updated",
            title="Unread",
            message="Unread message",
        )
        response = authenticated_client.get(f"{NOTIFICATIONS_URL}unread-count/")
        assert response.status_code == 200
        assert response.data["count"] >= 1

    def test_mark_read(self, authenticated_client, user):
        notification = create_notification_sync(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.updated",
            title="Mark me",
            message="Message",
        )
        response = authenticated_client.post(f"{NOTIFICATIONS_URL}{notification.id}/read/")
        assert response.status_code == 200
        notification.refresh_from_db()
        assert notification.is_read is True

    def test_mark_all_read(self, authenticated_client, user):
        create_notification_sync(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.updated",
            title="One",
            message="One",
        )
        response = authenticated_client.post(f"{NOTIFICATIONS_URL}read-all/")
        assert response.status_code == 200
        assert response.data["count"] == 0
        assert Notification.objects.filter(recipient=user, is_read=False).count() == 0

    def test_user_isolation(self, authenticated_client_b, user):
        notification = create_notification_sync(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.updated",
            title="Private",
            message="Private",
        )
        response = authenticated_client_b.post(f"{NOTIFICATIONS_URL}{notification.id}/read/")
        assert response.status_code == 404

    def test_list_only_own_notifications(self, authenticated_client_b, user):
        create_notification_sync(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.updated",
            title="Private",
            message="Private",
        )
        response = authenticated_client_b.get(NOTIFICATIONS_URL)
        ids = [n["title"] for n in response.data["results"]]
        assert "Private" not in ids

    def test_dedup_key_prevents_duplicates(self, user):
        create_notification_sync(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.assigned",
            title="Once",
            message="Once",
            dedup_key="test:dedup:1",
        )
        create_notification_sync(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.assigned",
            title="Once",
            message="Once",
            dedup_key="test:dedup:1",
        )
        assert Notification.objects.filter(dedup_key="test:dedup:1").count() == 1

    def test_filter_unread_notifications(self, authenticated_client, user):
        n = create_notification_sync(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.updated",
            title="Unread filter",
            message="Msg",
        )
        create_notification_sync(
            recipient_id=user.id,
            actor_id=None,
            notification_type="task.updated",
            title="Read one",
            message="Msg",
            dedup_key="read:1",
        )
        Notification.objects.filter(pk=n.pk).update(is_read=True)
        response = authenticated_client.get(f"{NOTIFICATIONS_URL}?unread=true")
        titles = [item["title"] for item in response.data["results"]]
        assert "Unread filter" not in titles
