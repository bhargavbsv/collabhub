"""Emit activity records, notifications, and WebSocket events for business actions."""

from apps.activity.models import ActivityEventType, ActivityTargetType
from apps.activity.services import record_activity
from apps.notifications.services import queue_notification
from apps.realtime.broadcast import broadcast_workspace_event
from apps.realtime.scheduling import run_after_commit


def _task_payload(task) -> dict:
    return {
        "id": task.id,
        "title": task.title,
        "project_id": task.project_id,
        "workspace_id": task.project.workspace_id,
        "status": task.status,
        "priority": task.priority,
        "assignee_id": task.assignee_id,
        "position": task.position,
    }


def emit_workspace_created(workspace, actor):
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.WORKSPACE_CREATED,
        target_type=ActivityTargetType.WORKSPACE,
        target_id=workspace.id,
        metadata={"name": workspace.name},
    )


def emit_member_joined(workspace, actor, membership):
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.MEMBER_JOINED,
        target_type=ActivityTargetType.MEMBER,
        target_id=membership.user_id,
        metadata={"email": membership.user.email, "role": membership.role},
    )
    if membership.user_id != actor.id:
        queue_notification(
            recipient_id=membership.user_id,
            actor_id=actor.id,
            notification_type="member.added",
            title="Added to workspace",
            message=f"You were added to {workspace.name}.",
            metadata={"workspace_id": workspace.id},
            dedup_key=f"member.added:{workspace.id}:{membership.user_id}",
        )
    payload = {"user_id": membership.user_id, "role": membership.role}
    run_after_commit(
        lambda: broadcast_workspace_event(workspace.id, "member.joined", payload)
    )


def emit_member_removed(workspace, actor, user_id, email):
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.MEMBER_REMOVED,
        target_type=ActivityTargetType.MEMBER,
        target_id=user_id,
        metadata={"email": email},
    )
    run_after_commit(
        lambda: broadcast_workspace_event(
            workspace.id, "member.removed", {"user_id": user_id}
        )
    )


def emit_member_role_changed(workspace, actor, membership, old_role):
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.MEMBER_ROLE_CHANGED,
        target_type=ActivityTargetType.MEMBER,
        target_id=membership.user_id,
        metadata={"email": membership.user.email, "old_role": old_role, "new_role": membership.role},
    )
    if membership.user_id != actor.id:
        queue_notification(
            recipient_id=membership.user_id,
            actor_id=actor.id,
            notification_type="role.changed",
            title="Role updated",
            message=f"Your role in {workspace.name} changed to {membership.role}.",
            metadata={"workspace_id": workspace.id, "role": membership.role},
            dedup_key=f"role.changed:{workspace.id}:{membership.user_id}:{membership.role}",
        )
    run_after_commit(
        lambda: broadcast_workspace_event(
            workspace.id,
            "member.role_changed",
            {"user_id": membership.user_id, "role": membership.role},
        )
    )


def emit_project_created(project, actor):
    workspace = project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.PROJECT_CREATED,
        target_type=ActivityTargetType.PROJECT,
        target_id=project.id,
        metadata={"name": project.name, "key": project.key},
    )
    run_after_commit(
        lambda: broadcast_workspace_event(
            workspace.id,
            "project.created",
            {"id": project.id, "name": project.name, "key": project.key},
        )
    )


def emit_project_updated(project, actor):
    workspace = project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.PROJECT_UPDATED,
        target_type=ActivityTargetType.PROJECT,
        target_id=project.id,
        metadata={"name": project.name},
    )
    run_after_commit(
        lambda: broadcast_workspace_event(
            workspace.id,
            "project.updated",
            {"id": project.id, "name": project.name, "key": project.key},
        )
    )


def emit_project_archived(project, actor):
    workspace = project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.PROJECT_ARCHIVED,
        target_type=ActivityTargetType.PROJECT,
        target_id=project.id,
        metadata={"name": project.name},
    )
    run_after_commit(
        lambda: broadcast_workspace_event(
            workspace.id,
            "project.archived",
            {"id": project.id, "name": project.name},
        )
    )


def emit_task_created(task, actor):
    workspace = task.project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.TASK_CREATED,
        target_type=ActivityTargetType.TASK,
        target_id=task.id,
        metadata={"title": task.title, "project_id": task.project_id},
    )
    run_after_commit(
        lambda: broadcast_workspace_event(workspace.id, "task.created", _task_payload(task))
    )


def emit_task_updated(task, actor):
    workspace = task.project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.TASK_UPDATED,
        target_type=ActivityTargetType.TASK,
        target_id=task.id,
        metadata={"title": task.title},
    )
    run_after_commit(
        lambda: broadcast_workspace_event(workspace.id, "task.updated", _task_payload(task))
    )


def emit_task_status_changed(task, actor, old_status):
    workspace = task.project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.TASK_STATUS_CHANGED,
        target_type=ActivityTargetType.TASK,
        target_id=task.id,
        metadata={"title": task.title, "old_status": old_status, "new_status": task.status},
    )
    run_after_commit(
        lambda: broadcast_workspace_event(
            workspace.id,
            "task.status_changed",
            {**_task_payload(task), "old_status": old_status},
        )
    )


def emit_task_priority_changed(task, actor, old_priority):
    workspace = task.project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.TASK_PRIORITY_CHANGED,
        target_type=ActivityTargetType.TASK,
        target_id=task.id,
        metadata={"title": task.title, "old_priority": old_priority, "new_priority": task.priority},
    )
    run_after_commit(
        lambda: broadcast_workspace_event(
            workspace.id,
            "task.priority_changed",
            {**_task_payload(task), "old_priority": old_priority},
        )
    )


def emit_task_assigned(task, actor, assignee_id):
    workspace = task.project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.TASK_ASSIGNED,
        target_type=ActivityTargetType.TASK,
        target_id=task.id,
        metadata={"title": task.title, "assignee_id": assignee_id},
    )
    if assignee_id and assignee_id != actor.id:
        queue_notification(
            recipient_id=assignee_id,
            actor_id=actor.id,
            notification_type="task.assigned",
            title="Task assigned to you",
            message=f'You were assigned to "{task.title}".',
            metadata={"task_id": task.id, "workspace_id": workspace.id},
            dedup_key=f"task.assigned:{task.id}:{assignee_id}",
        )
    run_after_commit(
        lambda: broadcast_workspace_event(workspace.id, "task.assigned", _task_payload(task))
    )


def emit_task_unassigned(task, actor, old_assignee_id):
    workspace = task.project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.TASK_UNASSIGNED,
        target_type=ActivityTargetType.TASK,
        target_id=task.id,
        metadata={"title": task.title, "old_assignee_id": old_assignee_id},
    )
    run_after_commit(
        lambda: broadcast_workspace_event(workspace.id, "task.unassigned", _task_payload(task))
    )


def emit_task_reordered(task, actor, position):
    workspace = task.project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.TASK_REORDERED,
        target_type=ActivityTargetType.TASK,
        target_id=task.id,
        metadata={"title": task.title, "position": position},
    )
    run_after_commit(
        lambda: broadcast_workspace_event(
            workspace.id,
            "task.reordered",
            {**_task_payload(task), "position": position},
        )
    )


def emit_task_archived(task, actor):
    workspace = task.project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.TASK_ARCHIVED,
        target_type=ActivityTargetType.TASK,
        target_id=task.id,
        metadata={"title": task.title},
    )
    run_after_commit(
        lambda: broadcast_workspace_event(workspace.id, "task.deleted", _task_payload(task))
    )


def emit_comment_created(comment, actor):
    task = comment.task
    workspace = task.project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.COMMENT_CREATED,
        target_type=ActivityTargetType.COMMENT,
        target_id=comment.id,
        metadata={"task_id": task.id, "task_title": task.title},
    )
    if task.assignee_id and task.assignee_id != actor.id:
        queue_notification(
            recipient_id=task.assignee_id,
            actor_id=actor.id,
            notification_type="comment.on_task",
            title="New comment on your task",
            message=f'New comment on "{task.title}".',
            metadata={"task_id": task.id, "comment_id": comment.id, "workspace_id": workspace.id},
            dedup_key=f"comment.on_task:{comment.id}:{task.assignee_id}",
        )
    payload = {
        "id": comment.id,
        "task_id": task.id,
        "author_id": actor.id,
        "content": comment.content,
    }
    run_after_commit(
        lambda: broadcast_workspace_event(workspace.id, "comment.created", payload)
    )


def emit_comment_updated(comment, actor):
    task = comment.task
    workspace = task.project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.COMMENT_UPDATED,
        target_type=ActivityTargetType.COMMENT,
        target_id=comment.id,
        metadata={"task_id": task.id},
    )
    payload = {"id": comment.id, "task_id": task.id, "content": comment.content}
    run_after_commit(
        lambda: broadcast_workspace_event(workspace.id, "comment.updated", payload)
    )


def emit_comment_deleted(comment_id, task, actor):
    workspace = task.project.workspace
    record_activity(
        workspace=workspace,
        actor=actor,
        event_type=ActivityEventType.COMMENT_DELETED,
        target_type=ActivityTargetType.COMMENT,
        target_id=comment_id,
        metadata={"task_id": task.id},
    )
    run_after_commit(
        lambda: broadcast_workspace_event(
            workspace.id,
            "comment.deleted",
            {"id": comment_id, "task_id": task.id},
        )
    )
