import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

logger = logging.getLogger(__name__)


def workspace_group_name(workspace_id: int) -> str:
    return f"workspace_{workspace_id}"


def user_group_name(user_id: int) -> str:
    return f"user_{user_id}"


def _send_group_message(group: str, message: dict) -> None:
    channel_layer = get_channel_layer()
    if channel_layer is None:
        logger.warning("Channel layer not configured; skipping broadcast to %s", group)
        return
    async_to_sync(channel_layer.group_send)(group, message)


def broadcast_workspace_event(workspace_id: int, event_type: str, payload: dict) -> None:
    """Broadcast a workspace-scoped event to all connected workspace members."""
    _send_group_message(
        workspace_group_name(workspace_id),
        {
            "type": "realtime.event",
            "event": {"type": event_type, "payload": payload},
        },
    )


def broadcast_user_event(user_id: int, event_type: str, payload: dict) -> None:
    """Broadcast a private event to a specific user."""
    _send_group_message(
        user_group_name(user_id),
        {
            "type": "realtime.event",
            "event": {"type": event_type, "payload": payload},
        },
    )
