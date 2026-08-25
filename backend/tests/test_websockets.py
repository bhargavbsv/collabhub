"""WebSocket consumer tests."""

import asyncio

import pytest
from channels.layers import get_channel_layer
from channels.testing import WebsocketCommunicator

from config.asgi import application


def ws_url(workspace_id, token):
    return f"/ws/workspaces/{workspace_id}/?token={token}"


@pytest.mark.django_db(transaction=True)
class TestWebSockets:
    @pytest.mark.asyncio
    async def test_valid_authenticated_connection(self, user, workspace, auth_tokens):
        communicator = WebsocketCommunicator(
            application,
            ws_url(workspace.id, auth_tokens["access"]),
        )
        connected, _ = await communicator.connect()
        assert connected
        response = await communicator.receive_json_from()
        assert response["type"] == "connection.established"
        assert response["payload"]["workspace_id"] == workspace.id
        await communicator.disconnect()

    @pytest.mark.asyncio
    async def test_missing_token_rejected(self, workspace):
        communicator = WebsocketCommunicator(
            application,
            f"/ws/workspaces/{workspace.id}/",
        )
        connected, _ = await communicator.connect()
        assert not connected

    @pytest.mark.asyncio
    async def test_invalid_token_rejected(self, workspace):
        communicator = WebsocketCommunicator(
            application,
            ws_url(workspace.id, "invalid.token.here"),
        )
        connected, _ = await communicator.connect()
        assert not connected

    @pytest.mark.asyncio
    async def test_non_member_rejected(self, workspace, auth_tokens_b):
        communicator = WebsocketCommunicator(
            application,
            ws_url(workspace.id, auth_tokens_b["access"]),
        )
        connected, _ = await communicator.connect()
        assert not connected

    @pytest.mark.asyncio
    async def test_workspace_event_broadcast(self, user, workspace, auth_tokens):
        communicator = WebsocketCommunicator(
            application,
            ws_url(workspace.id, auth_tokens["access"]),
        )
        connected, _ = await communicator.connect()
        assert connected
        await communicator.receive_json_from()

        channel_layer = get_channel_layer()
        await channel_layer.group_send(
            f"workspace_{workspace.id}",
            {
                "type": "realtime.event",
                "event": {"type": "task.updated", "payload": {"id": 1, "title": "Test"}},
            },
        )
        event = await communicator.receive_json_from()
        assert event["type"] == "task.updated"
        assert event["payload"]["id"] == 1
        await communicator.disconnect()

    @pytest.mark.asyncio
    async def test_private_notification_event(self, user, workspace, auth_tokens):
        communicator = WebsocketCommunicator(
            application,
            ws_url(workspace.id, auth_tokens["access"]),
        )
        connected, _ = await communicator.connect()
        assert connected
        await communicator.receive_json_from()

        channel_layer = get_channel_layer()
        await channel_layer.group_send(
            f"user_{user.id}",
            {
                "type": "realtime.event",
                "event": {"type": "notification.created", "payload": {"id": 99, "title": "Hi"}},
            },
        )
        event = await communicator.receive_json_from()
        assert event["type"] == "notification.created"
        assert event["payload"]["id"] == 99
        await communicator.disconnect()

    @pytest.mark.asyncio
    async def test_workspace_isolation(
        self, user, user_b, workspace, workspace_b, auth_tokens, auth_tokens_b
    ):
        comm_a = WebsocketCommunicator(
            application,
            ws_url(workspace.id, auth_tokens["access"]),
        )
        comm_b = WebsocketCommunicator(
            application,
            ws_url(workspace_b.id, auth_tokens_b["access"]),
        )
        connected_a, _ = await comm_a.connect()
        connected_b, _ = await comm_b.connect()
        assert connected_a and connected_b
        await comm_a.receive_json_from()
        await comm_b.receive_json_from()

        channel_layer = get_channel_layer()
        await channel_layer.group_send(
            f"workspace_{workspace.id}",
            {
                "type": "realtime.event",
                "event": {"type": "task.created", "payload": {"id": 1}},
            },
        )
        event_a = await comm_a.receive_json_from()
        assert event_a["type"] == "task.created"

        with pytest.raises(asyncio.TimeoutError):
            await asyncio.wait_for(comm_b.receive_json_from(), timeout=0.2)

        await comm_a.disconnect()
        await comm_b.disconnect()

    @pytest.mark.asyncio
    async def test_inactive_user_rejected(self, workspace, inactive_user_tokens):
        communicator = WebsocketCommunicator(
            application,
            ws_url(workspace.id, inactive_user_tokens["access"]),
        )
        connected, _ = await communicator.connect()
        assert not connected


@pytest.mark.django_db
class TestBroadcastSync:
    def test_broadcast_workspace_event_sync(self, workspace):
        from apps.realtime.broadcast import broadcast_workspace_event

        broadcast_workspace_event(workspace.id, "task.updated", {"id": 1})

    def test_broadcast_user_event_sync(self, user):
        from apps.realtime.broadcast import broadcast_user_event

        broadcast_user_event(user.id, "notification.created", {"id": 1})
