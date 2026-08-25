"""Comment API tests."""

import pytest

from apps.comments.models import Comment
from tests.conftest import TASKS_URL


def comments_url(task_id):
    return f"/api/v1/tasks/{task_id}/comments/"


@pytest.mark.django_db
class TestComments:
    def test_create_comment(self, authenticated_client, task):
        response = authenticated_client.post(
            comments_url(task.id),
            {"content": "Great progress!"},
            format="json",
        )
        assert response.status_code == 201
        assert response.data["content"] == "Great progress!"

    def test_list_comments(self, authenticated_client, task, user):
        Comment.objects.create(task=task, author=user, content="First")
        response = authenticated_client.get(comments_url(task.id))
        assert response.status_code == 200
        assert response.data["count"] >= 1

    def test_update_own_comment(self, authenticated_client, task, user):
        comment = Comment.objects.create(task=task, author=user, content="Original")
        response = authenticated_client.patch(
            f"{comments_url(task.id)}{comment.id}/",
            {"content": "Updated"},
            format="json",
        )
        assert response.status_code == 200
        assert response.data["content"] == "Updated"

    def test_cannot_update_other_users_comment(
        self, authenticated_client_b, workspace_with_member, task, user
    ):
        comment = Comment.objects.create(task=task, author=user, content="Mine")
        response = authenticated_client_b.patch(
            f"{comments_url(task.id)}{comment.id}/",
            {"content": "Hacked"},
            format="json",
        )
        assert response.status_code == 403

    def test_admin_can_moderate_comment(
        self, authenticated_client_b, workspace_with_admin, task, user
    ):
        comment = Comment.objects.create(task=task, author=user, content="Needs edit")
        response = authenticated_client_b.patch(
            f"{comments_url(task.id)}{comment.id}/",
            {"content": "Moderated"},
            format="json",
        )
        assert response.status_code == 200

    def test_delete_own_comment(self, authenticated_client, task, user):
        comment = Comment.objects.create(task=task, author=user, content="Delete me")
        response = authenticated_client.delete(f"{comments_url(task.id)}{comment.id}/")
        assert response.status_code == 204

    def test_cannot_delete_other_users_comment(
        self, authenticated_client_b, workspace_with_member, task, user
    ):
        comment = Comment.objects.create(task=task, author=user, content="Protected")
        response = authenticated_client_b.delete(f"{comments_url(task.id)}{comment.id}/")
        assert response.status_code == 403

    def test_empty_content_rejected(self, authenticated_client, task):
        response = authenticated_client.post(
            comments_url(task.id),
            {"content": "   "},
            format="json",
        )
        assert response.status_code == 400

    def test_inaccessible_task(self, authenticated_client, task_b):
        response = authenticated_client.get(comments_url(task_b.id))
        assert response.status_code == 404

    def test_cross_workspace_comment_access(
        self, authenticated_client_b, task, user
    ):
        comment = Comment.objects.create(task=task, author=user, content="Secret")
        response = authenticated_client_b.get(f"{comments_url(task.id)}{comment.id}/")
        assert response.status_code == 404
