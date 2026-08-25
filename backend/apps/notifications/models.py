from django.conf import settings
from django.db import models


class NotificationType(models.TextChoices):
    TASK_ASSIGNED = "task.assigned", "Task Assigned"
    TASK_REASSIGNED = "task.reassigned", "Task Reassigned"
    COMMENT_ON_TASK = "comment.on_task", "Comment on Task"
    MEMBER_ADDED = "member.added", "Member Added"
    ROLE_CHANGED = "role.changed", "Role Changed"
    TASK_UPDATED = "task.updated", "Task Updated"


class Notification(models.Model):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="triggered_notifications",
    )
    notification_type = models.CharField(max_length=30, choices=NotificationType.choices)
    title = models.CharField(max_length=255)
    message = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    is_read = models.BooleanField(default=False)
    dedup_key = models.CharField(max_length=255, null=True, blank=True, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "is_read"]),
            models.Index(fields=["recipient", "-created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.notification_type} for {self.recipient_id}"
