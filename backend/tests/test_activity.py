"""Activity timeline tests."""

import pytest

from apps.activity.models import Activity, ActivityEventType
from tests.conftest import TASKS_URL, WORKSPACES_URL, activity_url


@pytest.mark.django_db
class TestActivity:
    def test_activity_created_on_workspace_create(self, authenticated_client, user):
        response = authenticated_client.post(
            WORKSPACES_URL,
            {"name": "Activity WS", "description": "Test"},
            format="json",
        )
        assert response.status_code == 201
        ws_id = response.data["id"]
        activities = Activity.objects.filter(workspace_id=ws_id)
        assert activities.count() == 1
        assert activities.first().event_type == ActivityEventType.WORKSPACE_CREATED
        assert activities.first().actor_id == user.id

    def test_activity_created_on_task_status_change(self, authenticated_client, task):
        response = authenticated_client.patch(
            f"{TASKS_URL}{task.id}/",
            {"status": "IN_PROGRESS"},
            format="json",
        )
        assert response.status_code == 200
        assert Activity.objects.filter(
            event_type=ActivityEventType.TASK_STATUS_CHANGED,
            target_id=task.id,
        ).exists()

    def test_activity_list_paginated(self, authenticated_client, workspace, user):
        authenticated_client.post(
            WORKSPACES_URL,
            {"name": "Another WS"},
            format="json",
        )
        response = authenticated_client.get(activity_url(workspace.id))
        assert response.status_code == 200
        assert "results" in response.data

    def test_activity_ordered_newest_first(self, authenticated_client, workspace, task):
        authenticated_client.patch(
            f"{TASKS_URL}{task.id}/",
            {"status": "IN_PROGRESS"},
            format="json",
        )
        response = authenticated_client.get(activity_url(workspace.id))
        timestamps = [a["created_at"] for a in response.data["results"]]
        assert timestamps == sorted(timestamps, reverse=True)

    def test_activity_workspace_isolation(
        self, authenticated_client_b, workspace, workspace_b
    ):
        response = authenticated_client_b.get(activity_url(workspace.id))
        assert response.status_code == 404

    def test_no_activity_on_get_request(self, authenticated_client, workspace, task):
        count_before = Activity.objects.count()
        authenticated_client.get(f"{TASKS_URL}{task.id}/")
        assert Activity.objects.count() == count_before

    def test_activity_filter_by_event_type(self, authenticated_client, workspace, task):
        authenticated_client.patch(
            f"{TASKS_URL}{task.id}/",
            {"status": "IN_PROGRESS"},
            format="json",
        )
        response = authenticated_client.get(
            f"{activity_url(workspace.id)}?event_type=task.status_changed"
        )
        assert response.status_code == 200
        assert all(
            a["event_type"] == "task.status_changed" for a in response.data["results"]
        )

    def test_activity_is_immutable_via_api(self, authenticated_client, workspace):
        activity = Activity.objects.filter(workspace=workspace).first()
        if activity is None:
            pytest.skip("No activity yet")
        response = authenticated_client.patch(
            f"{activity_url(workspace.id)}{activity.id}/",
            {"event_type": "hacked"},
            format="json",
        )
        assert response.status_code == 404
