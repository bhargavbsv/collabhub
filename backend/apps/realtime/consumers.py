import logging

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from apps.workspaces.models import WorkspaceMembership

from .auth import WebSocketAuthError, authenticate_token
from .broadcast import user_group_name, workspace_group_name

logger = logging.getLogger(__name__)


class WorkspaceConsumer(AsyncJsonWebsocketConsumer):
    """
    WebSocket endpoint: ws/workspaces/{workspace_id}/?token=<jwt>

    Authenticates via JWT, verifies workspace membership, and joins:
    - workspace_{workspace_id} group for workspace events
    - user_{user_id} group for private notifications
    """

    async def connect(self):
        self.workspace_id = int(self.scope["url_route"]["kwargs"]["workspace_id"])
        query_string = self.scope.get("query_string", b"").decode()
        token = None
        for part in query_string.split("&"):
            if part.startswith("token="):
                token = part.split("=", 1)[1]
                break

        try:
            self.user = await database_sync_to_async(authenticate_token)(token)
            is_member = await database_sync_to_async(
                WorkspaceMembership.objects.filter(
                    workspace_id=self.workspace_id,
                    user_id=self.user.id,
                ).exists
            )()
            if not is_member:
                logger.warning(
                    "WebSocket rejected: user %s is not a member of workspace %s",
                    self.user.id,
                    self.workspace_id,
                )
                await self.close(code=4403)
                return
        except (WebSocketAuthError, ValueError) as exc:
            logger.warning("WebSocket auth failed: %s", exc)
            await self.close(code=4401)
            return

        self.workspace_group = workspace_group_name(self.workspace_id)
        self.user_group = user_group_name(self.user.id)

        await self.channel_layer.group_add(self.workspace_group, self.channel_name)
        await self.channel_layer.group_add(self.user_group, self.channel_name)
        await self.accept()
        await self.send_json(
            {
                "type": "connection.established",
                "payload": {
                    "workspace_id": self.workspace_id,
                    "user_id": self.user.id,
                },
            }
        )

    async def disconnect(self, close_code):
        if hasattr(self, "workspace_group"):
            await self.channel_layer.group_discard(self.workspace_group, self.channel_name)
        if hasattr(self, "user_group"):
            await self.channel_layer.group_discard(self.user_group, self.channel_name)

    async def realtime_event(self, event):
        await self.send_json(event["event"])
