"""IDOR and cross-workspace security tests."""

import pytest

from apps.comments.models import Comment
from tests.conftest import TASKS_URL, WORKSPACES_URL


def projects_url(workspace_id):
    return f"{WORKSPACES_URL}{workspace_id}/projects/"


def members_url(workspace_id):
    return f"{WORKSPACES_URL}{workspace_id}/members/"


def comments_url(task_id):
    return f"/api/v1/tasks/{task_id}/comments/"


@pytest.mark.django_db
class TestIDOR:
    """User A (workspace A) must not access User B's workspace B resources."""

    def test_cannot_access_other_workspace(self, authenticated_client, workspace_b):
        response = authenticated_client.get(f"{WORKSPACES_URL}{workspace_b.id}/")
        assert response.status_code == 404

    def test_cannot_update_other_workspace(self, authenticated_client, workspace_b):
        response = authenticated_client.patch(
            f"{WORKSPACES_URL}{workspace_b.id}/",
            {"name": "Hacked"},
            format="json",
        )
        assert response.status_code == 404

    def test_cannot_archive_other_workspace(self, authenticated_client, workspace_b):
        response = authenticated_client.post(f"{WORKSPACES_URL}{workspace_b.id}/archive/")
        assert response.status_code == 404

    def test_cannot_list_other_workspace_members(
        self, authenticated_client, workspace_b
    ):
        response = authenticated_client.get(members_url(workspace_b.id))
        assert response.status_code == 404

    def test_cannot_add_member_to_other_workspace(
        self, authenticated_client, workspace_b, user
    ):
        response = authenticated_client.post(
            members_url(workspace_b.id),
            {"email": user.email, "role": "MEMBER"},
            format="json",
        )
        assert response.status_code == 404

    def test_cannot_access_other_workspace_projects(
        self, authenticated_client, workspace_b, project_b
    ):
        response = authenticated_client.get(
            f"{projects_url(workspace_b.id)}{project_b.id}/"
        )
        assert response.status_code == 404

    def test_cannot_create_project_in_other_workspace(
        self, authenticated_client, workspace_b
    ):
        response = authenticated_client.post(
            projects_url(workspace_b.id),
            {"name": "Intrusion", "key": "HAX"},
            format="json",
        )
        assert response.status_code == 404

    def test_cannot_access_other_workspace_task(
        self, authenticated_client, task_b
    ):
        response = authenticated_client.get(f"{TASKS_URL}{task_b.id}/")
        assert response.status_code == 404

    def test_cannot_update_other_workspace_task(
        self, authenticated_client, task_b
    ):
        response = authenticated_client.patch(
            f"{TASKS_URL}{task_b.id}/",
            {"title": "Hacked"},
            format="json",
        )
        assert response.status_code == 404

    def test_cannot_delete_other_workspace_task(
        self, authenticated_client, task_b
    ):
        response = authenticated_client.delete(f"{TASKS_URL}{task_b.id}/")
        assert response.status_code == 404

    def test_task_list_filtered_to_own_workspaces(
        self, authenticated_client, task, task_b, project
    ):
        response = authenticated_client.get(
            f"{TASKS_URL}?workspace={task_b.project.workspace_id}"
        )
        ids = [t["id"] for t in response.data["results"]]
        assert task_b.id not in ids
        assert task.id not in ids or task.project.workspace_id == project.workspace_id

    def test_cannot_access_other_workspace_comments(
        self, authenticated_client, task_b, user_b
    ):
        comment = Comment.objects.create(
            task=task_b, author=user_b, content="Private"
        )
        response = authenticated_client.get(f"{comments_url(task_b.id)}{comment.id}/")
        assert response.status_code == 404

    def test_cannot_create_comment_on_other_workspace_task(
        self, authenticated_client, task_b
    ):
        response = authenticated_client.post(
            comments_url(task_b.id),
            {"content": "Intrusion"},
            format="json",
        )
        assert response.status_code == 404

    def test_manipulated_project_filter_returns_no_foreign_tasks(
        self, authenticated_client, task_b, project
    ):
        response = authenticated_client.get(
            f"{TASKS_URL}?project={task_b.project_id}&workspace={project.workspace_id}"
        )
        ids = [t["id"] for t in response.data["results"]]
        assert task_b.id not in ids
