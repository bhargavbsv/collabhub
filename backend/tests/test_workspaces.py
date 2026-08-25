"""Workspace API tests."""

import pytest

from apps.workspaces.models import WorkspaceMembership, WorkspaceRole
from tests.conftest import WORKSPACES_URL


@pytest.mark.django_db
class TestWorkspaces:
    def test_authenticated_creation(self, authenticated_client):
        response = authenticated_client.post(
            WORKSPACES_URL,
            {"name": "New Workspace", "description": "Test"},
            format="json",
        )
        assert response.status_code == 201
        assert response.data["name"] == "New Workspace"
        assert response.data["current_user_role"] == WorkspaceRole.OWNER
        assert WorkspaceMembership.objects.filter(
            workspace_id=response.data["id"],
            role=WorkspaceRole.OWNER,
        ).exists()

    def test_unauthenticated_creation(self, api_client):
        response = api_client.post(WORKSPACES_URL, {"name": "Fail"}, format="json")
        assert response.status_code == 401

    def test_workspace_listing(self, authenticated_client, workspace):
        response = authenticated_client.get(WORKSPACES_URL)
        assert response.status_code == 200
        assert response.data["count"] >= 1
        ids = [w["id"] for w in response.data["results"]]
        assert workspace.id in ids

    def test_workspace_list_excludes_non_member(self, authenticated_client_b, workspace):
        response = authenticated_client_b.get(WORKSPACES_URL)
        ids = [w["id"] for w in response.data["results"]]
        assert workspace.id not in ids

    def test_workspace_retrieval(self, authenticated_client, workspace):
        response = authenticated_client.get(f"{WORKSPACES_URL}{workspace.id}/")
        assert response.status_code == 200
        assert response.data["name"] == workspace.name

    def test_workspace_retrieval_non_member(self, authenticated_client_b, workspace):
        response = authenticated_client_b.get(f"{WORKSPACES_URL}{workspace.id}/")
        assert response.status_code == 404

    def test_workspace_update_by_admin(self, authenticated_client, workspace_with_admin):
        response = authenticated_client.patch(
            f"{WORKSPACES_URL}{workspace_with_admin.id}/",
            {"name": "Updated Name"},
            format="json",
        )
        assert response.status_code == 200
        assert response.data["name"] == "Updated Name"

    def test_workspace_update_by_member_denied(
        self, authenticated_client_b, workspace_with_member
    ):
        response = authenticated_client_b.patch(
            f"{WORKSPACES_URL}{workspace_with_member.id}/",
            {"name": "Hacked"},
            format="json",
        )
        assert response.status_code == 403

    def test_workspace_archive_by_owner(self, authenticated_client, workspace):
        response = authenticated_client.post(f"{WORKSPACES_URL}{workspace.id}/archive/")
        assert response.status_code == 200
        assert response.data["is_archived"] is True

    def test_workspace_archive_by_admin_denied(
        self, authenticated_client_b, workspace_with_admin
    ):
        response = authenticated_client_b.post(
            f"{WORKSPACES_URL}{workspace_with_admin.id}/archive/"
        )
        assert response.status_code == 403

    def test_archived_workspace_blocks_updates(self, authenticated_client, workspace):
        workspace.is_archived = True
        workspace.save()
        response = authenticated_client.patch(
            f"{WORKSPACES_URL}{workspace.id}/",
            {"name": "Should Fail"},
            format="json",
        )
        assert response.status_code == 403
