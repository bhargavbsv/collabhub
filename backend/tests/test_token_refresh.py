"""Tests for JWT token refresh."""

import time

import pytest

from tests.conftest import REFRESH_URL


@pytest.mark.django_db
class TestTokenRefresh:
    def test_valid_refresh_token(self, api_client, auth_tokens):
        response = api_client.post(
            REFRESH_URL,
            {"refresh": auth_tokens["refresh"]},
            format="json",
        )

        assert response.status_code == 200
        assert "access" in response.data

    def test_invalid_refresh_token(self, api_client):
        response = api_client.post(
            REFRESH_URL,
            {"refresh": "invalid.token.value"},
            format="json",
        )

        assert response.status_code == 400
        assert response.data["error"]["code"] == "validation_error"

    def test_missing_refresh_token(self, api_client):
        response = api_client.post(REFRESH_URL, {}, format="json")

        assert response.status_code == 400

    def test_expired_refresh_token(self, api_client, auth_tokens):
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken(auth_tokens["refresh"])
        refresh.payload["exp"] = int(time.time()) - 3600

        response = api_client.post(
            REFRESH_URL,
            {"refresh": str(refresh)},
            format="json",
        )

        assert response.status_code == 400
        assert "refresh" in response.data["error"]["details"]
