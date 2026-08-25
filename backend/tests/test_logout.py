"""Tests for logout and token blacklisting."""

import pytest
from rest_framework_simplejwt.tokens import RefreshToken

from tests.conftest import LOGOUT_URL, REFRESH_URL


@pytest.mark.django_db
class TestLogout:
    def test_valid_logout(self, authenticated_client, auth_tokens):
        response = authenticated_client.post(
            LOGOUT_URL,
            {"refresh": auth_tokens["refresh"]},
            format="json",
        )

        assert response.status_code == 200
        assert "detail" in response.data

    def test_blacklisted_token_cannot_refresh(self, authenticated_client, auth_tokens, api_client):
        authenticated_client.post(
            LOGOUT_URL,
            {"refresh": auth_tokens["refresh"]},
            format="json",
        )

        response = api_client.post(
            REFRESH_URL,
            {"refresh": auth_tokens["refresh"]},
            format="json",
        )

        assert response.status_code == 400

    def test_logout_requires_authentication(self, api_client, auth_tokens):
        response = api_client.post(
            LOGOUT_URL,
            {"refresh": auth_tokens["refresh"]},
            format="json",
        )

        assert response.status_code == 401

    def test_logout_invalid_refresh_token(self, authenticated_client):
        response = authenticated_client.post(
            LOGOUT_URL,
            {"refresh": "invalid.token.value"},
            format="json",
        )

        assert response.status_code == 400

    def test_logout_missing_refresh_token(self, authenticated_client):
        response = authenticated_client.post(LOGOUT_URL, {}, format="json")

        assert response.status_code == 400
