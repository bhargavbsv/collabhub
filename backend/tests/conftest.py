"""Shared pytest fixtures."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.projects.models import Project
from apps.tasks.models import Task, TaskPriority, TaskStatus
from apps.workspaces.models import Workspace, WorkspaceMembership, WorkspaceRole

User = get_user_model()

REGISTER_URL = "/api/v1/auth/register/"
LOGIN_URL = "/api/v1/auth/login/"
REFRESH_URL = "/api/v1/auth/refresh/"
LOGOUT_URL = "/api/v1/auth/logout/"
ME_URL = "/api/v1/auth/me/"

WORKSPACES_URL = "/api/v1/workspaces/"
TASKS_URL = "/api/v1/tasks/"
NOTIFICATIONS_URL = "/api/v1/notifications/"


def activity_url(workspace_id):
    return f"{WORKSPACES_URL}{workspace_id}/activity/"


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user_data():
    return {
        "first_name": "Jane",
        "last_name": "Doe",
        "email": "jane@example.com",
        "password": "SecurePass123!",
        "password_confirm": "SecurePass123!",
    }


@pytest.fixture
def user_b_data():
    return {
        "first_name": "John",
        "last_name": "Smith",
        "email": "john@example.com",
        "password": "SecurePass123!",
        "password_confirm": "SecurePass123!",
    }


@pytest.fixture
def user(db, user_data):
    return User.objects.create_user(
        email=user_data["email"],
        password=user_data["password"],
        first_name=user_data["first_name"],
        last_name=user_data["last_name"],
    )


@pytest.fixture
def user_b(db, user_b_data):
    return User.objects.create_user(
        email=user_b_data["email"],
        password=user_b_data["password"],
        first_name=user_b_data["first_name"],
        last_name=user_b_data["last_name"],
    )


@pytest.fixture
def inactive_user(db, user_data):
    return User.objects.create_user(
        email="inactive@example.com",
        password=user_data["password"],
        first_name="Inactive",
        last_name="User",
        is_active=False,
    )


@pytest.fixture
def auth_tokens(user):
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }


@pytest.fixture
def inactive_user_tokens(inactive_user):
    refresh = RefreshToken.for_user(inactive_user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }


@pytest.fixture
def auth_tokens_b(user_b):
    refresh = RefreshToken.for_user(user_b)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }


@pytest.fixture
def authenticated_client(api_client, auth_tokens):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {auth_tokens['access']}")
    return api_client


@pytest.fixture
def authenticated_client_b(api_client, auth_tokens_b):
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {auth_tokens_b['access']}")
    return client


@pytest.fixture
def workspace(db, user):
    ws = Workspace.objects.create(name="Team Alpha", description="Main workspace")
    WorkspaceMembership.objects.create(workspace=ws, user=user, role=WorkspaceRole.OWNER)
    return ws


@pytest.fixture
def workspace_b(db, user_b):
    ws = Workspace.objects.create(name="Team Beta", description="Other workspace")
    WorkspaceMembership.objects.create(workspace=ws, user=user_b, role=WorkspaceRole.OWNER)
    return ws


@pytest.fixture
def workspace_with_admin(db, workspace, user_b):
    WorkspaceMembership.objects.create(workspace=workspace, user=user_b, role=WorkspaceRole.ADMIN)
    return workspace


@pytest.fixture
def workspace_with_member(db, workspace, user_b):
    WorkspaceMembership.objects.create(workspace=workspace, user=user_b, role=WorkspaceRole.MEMBER)
    return workspace


@pytest.fixture
def project(db, workspace):
    return Project.objects.create(
        workspace=workspace,
        name="Backend API",
        key="API",
        description="API project",
    )


@pytest.fixture
def project_b(db, workspace_b):
    return Project.objects.create(
        workspace=workspace_b,
        name="Frontend",
        key="FE",
    )


@pytest.fixture
def task(db, project, user):
    return Task.objects.create(
        project=project,
        title="Implement auth",
        description="JWT authentication",
        status=TaskStatus.TODO,
        priority=TaskPriority.HIGH,
        reporter=user,
        assignee=user,
        position=1,
    )


@pytest.fixture
def task_b(db, project_b, user_b):
    return Task.objects.create(
        project=project_b,
        title="Build UI",
        reporter=user_b,
        position=1,
    )
