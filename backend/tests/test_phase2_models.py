"""Phase 2 model tests."""

import pytest
from django.db import IntegrityError

from apps.comments.models import Comment
from apps.projects.models import Project
from apps.tasks.models import Task, TaskPriority, TaskStatus
from apps.workspaces.models import Workspace, WorkspaceMembership, WorkspaceRole


@pytest.mark.django_db
class TestPhase2Models:
    def test_workspace_creation(self):
        ws = Workspace.objects.create(name="Test WS", description="Desc")
        assert ws.pk is not None
        assert ws.is_archived is False

    def test_membership_creation(self, workspace, user):
        membership = WorkspaceMembership.objects.get(workspace=workspace, user=user)
        assert membership.role == WorkspaceRole.OWNER

    def test_duplicate_membership_rejected(self, workspace, user):
        with pytest.raises(IntegrityError):
            WorkspaceMembership.objects.create(
                workspace=workspace,
                user=user,
                role=WorkspaceRole.MEMBER,
            )

    def test_role_values(self):
        assert WorkspaceRole.OWNER == "OWNER"
        assert WorkspaceRole.ADMIN == "ADMIN"
        assert WorkspaceRole.MEMBER == "MEMBER"

    def test_project_relationship(self, project, workspace):
        assert project.workspace_id == workspace.id

    def test_project_key_uniqueness_per_workspace(self, workspace, project):
        with pytest.raises(IntegrityError):
            Project.objects.create(workspace=workspace, name="Other", key=project.key)

    def test_project_key_unique_across_workspaces(self, workspace, workspace_b, project):
        other = Project.objects.create(workspace=workspace_b, name="Same Key", key=project.key)
        assert other.key == project.key

    def test_task_relationships(self, task, project, user):
        assert task.project_id == project.id
        assert task.reporter_id == user.id
        assert task.status == TaskStatus.TODO
        assert task.priority == TaskPriority.HIGH

    def test_task_assignment(self, task, user_b, workspace_with_member):
        task.assignee = user_b
        task.save()
        assert task.assignee_id == user_b.id

    def test_comment_relationship(self, task, user):
        comment = Comment.objects.create(task=task, author=user, content="Looks good")
        assert comment.task_id == task.id
        assert comment.author_id == user.id
