"""Workspace membership API tests."""

import pytest

from apps.workspaces.models import WorkspaceMembership, WorkspaceRole
from tests.conftest import WORKSPACES_URL


def members_url(workspace_id):
    return f"{WORKSPACES_URL}{workspace_id}/members/"


@pytest.mark.django_db
class TestMembers:
    def test_add_member(self, authenticated_client, workspace, user_b):
        response = authenticated_client.post(
            members_url(workspace.id),
            {"email": user_b.email, "role": WorkspaceRole.MEMBER},
            format="json",
        )
        assert response.status_code == 201
        assert WorkspaceMembership.objects.filter(workspace=workspace, user=user_b).exists()

    def test_duplicate_member(self, authenticated_client, workspace_with_member, user_b):
        response = authenticated_client.post(
            members_url(workspace_with_member.id),
            {"email": user_b.email, "role": WorkspaceRole.MEMBER},
            format="json",
        )
        assert response.status_code == 400

    def test_list_members(self, authenticated_client, workspace_with_member):
        response = authenticated_client.get(members_url(workspace_with_member.id))
        assert response.status_code == 200
        assert response.data["count"] >= 2

    def test_role_change_by_owner(self, authenticated_client, workspace_with_member, user_b):
        membership = WorkspaceMembership.objects.get(workspace=workspace_with_member, user=user_b)
        response = authenticated_client.patch(
            f"{members_url(workspace_with_member.id)}{membership.id}/",
            {"role": WorkspaceRole.ADMIN},
            format="json",
        )
        assert response.status_code == 200
        membership.refresh_from_db()
        assert membership.role == WorkspaceRole.ADMIN

    def test_unauthorized_role_change_by_member(
        self, authenticated_client_b, workspace_with_member, user
    ):
        membership = WorkspaceMembership.objects.get(workspace=workspace_with_member, user=user)
        response = authenticated_client_b.patch(
            f"{members_url(workspace_with_member.id)}{membership.id}/",
            {"role": WorkspaceRole.ADMIN},
            format="json",
        )
        assert response.status_code == 403

    def test_remove_member(self, authenticated_client, workspace_with_member, user_b):
        membership = WorkspaceMembership.objects.get(workspace=workspace_with_member, user=user_b)
        response = authenticated_client.delete(
            f"{members_url(workspace_with_member.id)}{membership.id}/"
        )
        assert response.status_code == 204

    def test_cannot_remove_owner(self, authenticated_client, workspace, user):
        membership = WorkspaceMembership.objects.get(workspace=workspace, user=user)
        response = authenticated_client.delete(
            f"{members_url(workspace.id)}{membership.id}/"
        )
        assert response.status_code == 400

    def test_leave_workspace(self, authenticated_client_b, workspace_with_member):
        response = authenticated_client_b.post(
            f"{members_url(workspace_with_member.id)}leave/"
        )
        assert response.status_code == 204
        assert not WorkspaceMembership.objects.filter(
            workspace=workspace_with_member, user__email="john@example.com"
        ).exists()

    def test_owner_cannot_leave(self, authenticated_client, workspace):
        response = authenticated_client.post(f"{members_url(workspace.id)}leave/")
        assert response.status_code == 400

    def test_cross_workspace_member_list_denied(
        self, authenticated_client_b, workspace
    ):
        response = authenticated_client_b.get(members_url(workspace.id))
        assert response.status_code == 404
