"""Project API tests."""

import pytest

from tests.conftest import WORKSPACES_URL


def projects_url(workspace_id):
    return f"{WORKSPACES_URL}{workspace_id}/projects/"


@pytest.mark.django_db
class TestProjects:
    def test_create_project(self, authenticated_client, workspace):
        response = authenticated_client.post(
            projects_url(workspace.id),
            {"name": "Mobile App", "key": "MOB", "description": "Mobile"},
            format="json",
        )
        assert response.status_code == 201
        assert response.data["key"] == "MOB"

    def test_list_projects(self, authenticated_client, workspace, project):
        response = authenticated_client.get(projects_url(workspace.id))
        assert response.status_code == 200
        assert response.data["count"] >= 1

    def test_retrieve_project(self, authenticated_client, workspace, project):
        response = authenticated_client.get(f"{projects_url(workspace.id)}{project.id}/")
        assert response.status_code == 200
        assert response.data["name"] == project.name

    def test_update_project(self, authenticated_client, workspace, project):
        response = authenticated_client.patch(
            f"{projects_url(workspace.id)}{project.id}/",
            {"name": "Updated Project"},
            format="json",
        )
        assert response.status_code == 200
        assert response.data["name"] == "Updated Project"

    def test_archive_project(self, authenticated_client, workspace, project):
        response = authenticated_client.post(
            f"{projects_url(workspace.id)}{project.id}/archive/"
        )
        assert response.status_code == 200
        assert response.data["is_archived"] is True

    def test_member_can_create_project(
        self, authenticated_client_b, workspace_with_member
    ):
        response = authenticated_client_b.post(
            projects_url(workspace_with_member.id),
            {"name": "Member Project", "key": "MEM"},
            format="json",
        )
        assert response.status_code == 201

    def test_duplicate_project_key(self, authenticated_client, workspace, project):
        response = authenticated_client.post(
            projects_url(workspace.id),
            {"name": "Duplicate", "key": project.key},
            format="json",
        )
        assert response.status_code == 400

    def test_cross_workspace_project_access(
        self, authenticated_client_b, workspace, project
    ):
        response = authenticated_client_b.get(f"{projects_url(workspace.id)}{project.id}/")
        assert response.status_code == 404

    def test_invalid_workspace(self, authenticated_client):
        response = authenticated_client.get(projects_url(99999))
        assert response.status_code == 404
