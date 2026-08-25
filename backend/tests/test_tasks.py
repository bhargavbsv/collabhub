"""Task API tests."""

import pytest

from apps.tasks.models import Task, TaskPriority, TaskStatus
from tests.conftest import TASKS_URL


@pytest.mark.django_db
class TestTasks:
    def test_create_task(self, authenticated_client, project):
        response = authenticated_client.post(
            TASKS_URL,
            {
                "project": project.id,
                "title": "New Task",
                "status": TaskStatus.TODO,
                "priority": TaskPriority.MEDIUM,
            },
            format="json",
        )
        assert response.status_code == 201
        assert response.data["title"] == "New Task"
        assert response.data["reporter"]["email"] == "jane@example.com"

    def test_reporter_derived_from_authenticated_user(
        self, authenticated_client, project, user
    ):
        response = authenticated_client.post(
            TASKS_URL,
            {"project": project.id, "title": "Reporter Test"},
            format="json",
        )
        task = Task.objects.get(pk=response.data["id"])
        assert task.reporter_id == user.id

    def test_retrieve_task(self, authenticated_client, task):
        response = authenticated_client.get(f"{TASKS_URL}{task.id}/")
        assert response.status_code == 200
        assert response.data["title"] == task.title

    def test_update_task(self, authenticated_client, task):
        response = authenticated_client.patch(
            f"{TASKS_URL}{task.id}/",
            {"status": TaskStatus.IN_PROGRESS},
            format="json",
        )
        assert response.status_code == 200
        assert response.data["status"] == TaskStatus.IN_PROGRESS

    def test_invalid_status_transition(self, authenticated_client, task):
        response = authenticated_client.patch(
            f"{TASKS_URL}{task.id}/",
            {"status": TaskStatus.DONE},
            format="json",
        )
        assert response.status_code == 400

    def test_archive_task(self, authenticated_client, task):
        response = authenticated_client.delete(f"{TASKS_URL}{task.id}/")
        assert response.status_code == 204
        task.refresh_from_db()
        assert task.is_archived is True

    def test_assignment_to_member(self, authenticated_client, task, user_b, workspace_with_member):
        response = authenticated_client.patch(
            f"{TASKS_URL}{task.id}/",
            {"assignee": user_b.id},
            format="json",
        )
        assert response.status_code == 200
        assert response.data["assignee"]["id"] == user_b.id

    def test_invalid_assignee(self, authenticated_client, task, user_b):
        response = authenticated_client.patch(
            f"{TASKS_URL}{task.id}/",
            {"assignee": user_b.id},
            format="json",
        )
        assert response.status_code == 400

    def test_unassignment(self, authenticated_client, task):
        response = authenticated_client.patch(
            f"{TASKS_URL}{task.id}/",
            {"assignee": None},
            format="json",
        )
        assert response.status_code == 200
        assert response.data["assignee"] is None

    def test_filter_by_status(self, authenticated_client, task, project):
        response = authenticated_client.get(
            f"{TASKS_URL}?workspace={project.workspace_id}&status={TaskStatus.TODO}"
        )
        assert response.status_code == 200
        assert all(t["status"] == TaskStatus.TODO for t in response.data["results"])

    def test_filter_by_priority(self, authenticated_client, task, project):
        response = authenticated_client.get(
            f"{TASKS_URL}?workspace={project.workspace_id}&priority={TaskPriority.HIGH}"
        )
        assert response.status_code == 200
        assert len(response.data["results"]) >= 1

    def test_search(self, authenticated_client, task, project):
        response = authenticated_client.get(
            f"{TASKS_URL}?workspace={project.workspace_id}&search=auth"
        )
        assert response.status_code == 200
        assert len(response.data["results"]) >= 1

    def test_ordering(self, authenticated_client, project, user):
        Task.objects.create(project=project, title="Second", reporter=user, position=2)
        response = authenticated_client.get(
            f"{TASKS_URL}?workspace={project.workspace_id}&ordering=position"
        )
        assert response.status_code == 200

    def test_reorder(self, authenticated_client, task, project, user):
        other = Task.objects.create(
            project=project, title="Other", reporter=user, position=2
        )
        response = authenticated_client.post(
            f"{TASKS_URL}{other.id}/reorder/",
            {"position": 1},
            format="json",
        )
        assert response.status_code == 200
        assert response.data["position"] == 1

    def test_pagination(self, authenticated_client, project, user):
        for i in range(3):
            Task.objects.create(project=project, title=f"Task {i}", reporter=user, position=i + 10)
        response = authenticated_client.get(
            f"{TASKS_URL}?workspace={project.workspace_id}&page_size=2"
        )
        assert response.status_code == 200
        assert "results" in response.data

    def test_cross_workspace_access(self, authenticated_client_b, task):
        response = authenticated_client_b.get(f"{TASKS_URL}{task.id}/")
        assert response.status_code == 404

    def test_non_member_cannot_update(self, authenticated_client_b, task):
        response = authenticated_client_b.patch(
            f"{TASKS_URL}{task.id}/",
            {"title": "Hacked"},
            format="json",
        )
        assert response.status_code == 404

    def test_invalid_project_on_create(self, authenticated_client, project_b):
        response = authenticated_client.post(
            TASKS_URL,
            {"project": project_b.id, "title": "Bad"},
            format="json",
        )
        assert response.status_code == 404
