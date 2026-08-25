"""
Optional PostgreSQL compatibility checks.

Run locally against PostgreSQL (optional):

```bash
set POSTGRES_TEST=1
set DJANGO_SETTINGS_MODULE=config.settings.postgres_test
pytest tests/test_postgresql_compat.py -v
```
"""

import os

import pytest
from django.contrib.auth import get_user_model
from django.db import connection

User = get_user_model()

pytestmark = pytest.mark.skipif(
    os.environ.get("POSTGRES_TEST") != "1",
    reason="Set POSTGRES_TEST=1 to run PostgreSQL compatibility checks.",
)


@pytest.mark.django_db(transaction=True)
class TestPostgreSQLCompatibility:
    def test_database_engine_is_postgresql(self):
        assert connection.vendor == "postgresql"

    def test_migrations_apply_cleanly(self):
        from django.core.management import call_command

        call_command("migrate", interactive=False, verbosity=0)

    def test_user_email_unique_constraint(self):
        User.objects.create_user(
            email="pg-compat@example.com",
            password="securepass123",
            first_name="PG",
            last_name="Test",
        )
        with pytest.raises(Exception):
            User.objects.create_user(
                email="pg-compat@example.com",
                password="securepass123",
                first_name="Dup",
                last_name="User",
            )

    def test_workspace_membership_unique_constraint(self, user):
        from apps.workspaces.models import Workspace, WorkspaceMembership, WorkspaceRole

        workspace = Workspace.objects.create(name="PG Workspace")
        WorkspaceMembership.objects.create(
            workspace=workspace,
            user=user,
            role=WorkspaceRole.OWNER,
        )
        with pytest.raises(Exception):
            WorkspaceMembership.objects.create(
                workspace=workspace,
                user=user,
                role=WorkspaceRole.MEMBER,
            )

    def test_task_crud_and_filtering(self, authenticated_client, workspace, project):
        from tests.conftest import TASKS_URL

        create = authenticated_client.post(
            TASKS_URL,
            {
                "project": project.id,
                "title": "PostgreSQL Task",
                "description": "compat check",
                "status": "TODO",
                "priority": "HIGH",
            },
            format="json",
        )
        assert create.status_code == 201
        task_id = create.data["id"]

        listed = authenticated_client.get(
            f"{TASKS_URL}?workspace={workspace.id}&search=PostgreSQL"
        )
        assert listed.status_code == 200
        assert any(item["id"] == task_id for item in listed.data["results"])

    def test_jwt_auth_flow(self, api_client):
        from tests.conftest import LOGIN_URL, ME_URL, REGISTER_URL

        register = api_client.post(
            REGISTER_URL,
            {
                "first_name": "PG",
                "last_name": "User",
                "email": "jwt-pg@example.com",
                "password": "securepass123",
                "password_confirm": "securepass123",
            },
            format="json",
        )
        assert register.status_code == 201
        access = register.data["tokens"]["access"]

        me = api_client.get(ME_URL, HTTP_AUTHORIZATION=f"Bearer {access}")
        assert me.status_code == 200
        assert me.data["email"] == "jwt-pg@example.com"

        login = api_client.post(
            LOGIN_URL,
            {"email": "jwt-pg@example.com", "password": "securepass123"},
            format="json",
        )
        assert login.status_code == 200
