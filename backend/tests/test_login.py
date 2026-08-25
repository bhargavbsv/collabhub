"""Tests for user login."""

import pytest

from tests.conftest import LOGIN_URL


@pytest.mark.django_db
class TestLogin:
    def test_valid_credentials(self, api_client, user, user_data):
        response = api_client.post(
            LOGIN_URL,
            {"email": user_data["email"], "password": user_data["password"]},
            format="json",
        )

        assert response.status_code == 200
        assert "access" in response.data["tokens"]
        assert "refresh" in response.data["tokens"]
        assert response.data["user"]["email"] == user.email

    def test_invalid_password(self, api_client, user, user_data):
        response = api_client.post(
            LOGIN_URL,
            {"email": user_data["email"], "password": "WrongPassword123!"},
            format="json",
        )

        assert response.status_code == 400
        assert response.data["error"]["code"] == "validation_error"

    def test_nonexistent_user(self, api_client):
        response = api_client.post(
            LOGIN_URL,
            {"email": "nobody@example.com", "password": "SecurePass123!"},
            format="json",
        )

        assert response.status_code == 400
        assert response.data["error"]["code"] == "validation_error"

    def test_inactive_user(self, api_client, inactive_user, user_data):
        response = api_client.post(
            LOGIN_URL,
            {"email": inactive_user.email, "password": user_data["password"]},
            format="json",
        )

        assert response.status_code == 400

    def test_access_token_returned(self, api_client, user, user_data):
        response = api_client.post(
            LOGIN_URL,
            {"email": user_data["email"], "password": user_data["password"]},
            format="json",
        )
        assert len(response.data["tokens"]["access"]) > 0

    def test_refresh_token_returned(self, api_client, user, user_data):
        response = api_client.post(
            LOGIN_URL,
            {"email": user_data["email"], "password": user_data["password"]},
            format="json",
        )
        assert len(response.data["tokens"]["refresh"]) > 0

    def test_missing_fields(self, api_client):
        response = api_client.post(LOGIN_URL, {}, format="json")
        assert response.status_code == 400
