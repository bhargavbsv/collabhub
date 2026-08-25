"""Phase 3 integration tests."""

import pytest

from apps.activity.models import Activity, ActivityEventType
from apps.notifications.models import Notification
from tests.conftest import TASKS_URL


@pytest.mark.django_db
class TestPhase3Integration:
    def test_task_status_change_creates_activity(
        self, authenticated_client, task, workspace
    ):
        response = authenticated_client.patch(
            f"{TASKS_URL}{task.id}/",
            {"status": "IN_PROGRESS"},
            format="json",
        )
        assert response.status_code == 200
        assert Activity.objects.filter(
            workspace=workspace,
            event_type=ActivityEventType.TASK_STATUS_CHANGED,
        ).exists()

    def test_task_assignment_creates_notification(
        self, authenticated_client, task, user_b, workspace_with_member
    ):
        response = authenticated_client.patch(
            f"{TASKS_URL}{task.id}/",
            {"assignee": user_b.id},
            format="json",
        )
        assert response.status_code == 200
        assert Notification.objects.filter(
            recipient=user_b,
            notification_type="task.assigned",
        ).exists()

    def test_task_update_triggers_broadcast(self, authenticated_client, task):
        from unittest.mock import patch

        with patch("apps.realtime.broadcast.async_to_sync") as mock_a2s:
            response = authenticated_client.patch(
                f"{TASKS_URL}{task.id}/",
                {"status": "IN_PROGRESS"},
                format="json",
            )
            assert response.status_code == 200
            assert mock_a2s.called

    def test_assignment_triggers_notification_pipeline(
        self, authenticated_client, task, user_b, workspace_with_member
    ):
        from unittest.mock import patch

        with patch("apps.notifications.tasks.create_notification_task.delay") as mock_delay:
            response = authenticated_client.patch(
                f"{TASKS_URL}{task.id}/",
                {"assignee": user_b.id},
                format="json",
            )
            assert response.status_code == 200
            assert mock_delay.called

    def test_failed_mutation_creates_no_activity(
        self, authenticated_client, task
    ):
        count_before = Activity.objects.count()
        authenticated_client.patch(
            f"{TASKS_URL}{task.id}/",
            {"status": "DONE"},
            format="json",
        )
        assert Activity.objects.count() == count_before
