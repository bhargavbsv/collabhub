import logging

from django.db import transaction

from apps.realtime.scheduling import run_after_commit
from apps.realtime.broadcast import broadcast_workspace_event

from .models import Activity, ActivityEventType, ActivityTargetType
from .serializers import ActivitySerializer

logger = logging.getLogger(__name__)


def record_activity(
    *,
    workspace,
    actor,
    event_type: str,
    target_type: str,
    target_id: int | None = None,
    metadata: dict | None = None,
) -> Activity:
    """Create an immutable activity record and schedule a post-commit broadcast."""
    activity = Activity.objects.create(
        workspace=workspace,
        actor=actor,
        event_type=event_type,
        target_type=target_type,
        target_id=target_id,
        metadata=metadata or {},
    )

    def _broadcast():
        payload = ActivitySerializer(activity).data
        broadcast_workspace_event(workspace.id, "activity.created", payload)

    run_after_commit(_broadcast)
    logger.debug("Recorded activity %s for workspace %s", event_type, workspace.id)
    return activity


# Re-export enums for convenience
__all__ = [
    "record_activity",
    "ActivityEventType",
    "ActivityTargetType",
]
