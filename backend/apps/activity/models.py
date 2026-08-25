from django.conf import settings
from django.db import models

from apps.workspaces.models import Workspace


class ActivityEventType(models.TextChoices):
    WORKSPACE_CREATED = "workspace.created", "Workspace Created"
    MEMBER_JOINED = "member.joined", "Member Joined"
    MEMBER_REMOVED = "member.removed", "Member Removed"
    MEMBER_ROLE_CHANGED = "member.role_changed", "Member Role Changed"
    PROJECT_CREATED = "project.created", "Project Created"
    PROJECT_UPDATED = "project.updated", "Project Updated"
    PROJECT_ARCHIVED = "project.archived", "Project Archived"
    TASK_CREATED = "task.created", "Task Created"
    TASK_UPDATED = "task.updated", "Task Updated"
    TASK_ASSIGNED = "task.assigned", "Task Assigned"
    TASK_UNASSIGNED = "task.unassigned", "Task Unassigned"
    TASK_STATUS_CHANGED = "task.status_changed", "Task Status Changed"
    TASK_PRIORITY_CHANGED = "task.priority_changed", "Task Priority Changed"
    TASK_REORDERED = "task.reordered", "Task Reordered"
    TASK_ARCHIVED = "task.archived", "Task Archived"
    COMMENT_CREATED = "comment.created", "Comment Created"
    COMMENT_UPDATED = "comment.updated", "Comment Updated"
    COMMENT_DELETED = "comment.deleted", "Comment Deleted"


class ActivityTargetType(models.TextChoices):
    WORKSPACE = "workspace", "Workspace"
    MEMBER = "member", "Member"
    PROJECT = "project", "Project"
    TASK = "task", "Task"
    COMMENT = "comment", "Comment"


class Activity(models.Model):
    """Immutable workspace activity record for the timeline UI."""

    workspace = models.ForeignKey(
        Workspace,
        on_delete=models.CASCADE,
        related_name="activities",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="activities",
    )
    event_type = models.CharField(max_length=50, choices=ActivityEventType.choices)
    target_type = models.CharField(max_length=20, choices=ActivityTargetType.choices)
    target_id = models.PositiveIntegerField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "activities"
        indexes = [
            models.Index(fields=["workspace", "-created_at"]),
            models.Index(fields=["actor"]),
            models.Index(fields=["event_type"]),
        ]

    def __str__(self) -> str:
        return f"{self.event_type} in {self.workspace_id} by {self.actor_id}"
