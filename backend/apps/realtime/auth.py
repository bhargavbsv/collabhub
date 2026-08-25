import logging

from django.contrib.auth import get_user_model
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken

logger = logging.getLogger(__name__)
User = get_user_model()


class WebSocketAuthError(Exception):
    """Raised when WebSocket authentication fails."""


def authenticate_token(token: str | None):
    """Validate JWT access token and return the authenticated user."""
    if not token:
        raise WebSocketAuthError("Authentication token is required.")

    try:
        validated = AccessToken(token)
        user_id = validated.get("user_id")
        if not user_id:
            raise WebSocketAuthError("Invalid authentication token.")
        user = User.objects.get(pk=user_id, is_active=True)
        return user
    except User.DoesNotExist as exc:
        raise WebSocketAuthError("Invalid authentication token.") from exc
    except TokenError as exc:
        raise WebSocketAuthError("Invalid or expired authentication token.") from exc
