"""Tests for API error structure and general API behavior."""

import pytest

from tests.conftest import LOGIN_URL, ME_URL, REGISTER_URL


@pytest.mark.django_db
class TestAPIErrors:
    def test_validation_error_structure(self, api_client):
        response = api_client.post(REGISTER_URL, {}, format="json")

        assert response.status_code == 400
        assert "error" in response.data
        assert "code" in response.data["error"]
        assert "message" in response.data["error"]
        assert response.data["error"]["code"] == "validation_error"

    def test_authentication_error_structure(self, api_client):
        response = api_client.get(ME_URL)

        assert response.status_code == 401
        assert response.data["error"]["code"] == "authentication_failed"
        assert "message" in response.data["error"]

    def test_login_validation_error(self, api_client, user):
        response = api_client.post(
            LOGIN_URL,
            {"email": user.email, "password": "wrong"},
            format="json",
        )

        assert response.status_code == 400
        assert "error" in response.data

    def test_method_not_allowed(self, api_client):
        response = api_client.get(REGISTER_URL)

        assert response.status_code == 405
        assert response.data["error"]["code"] == "method_not_allowed"

    def test_trailing_slash_required(self, api_client):
        response = api_client.post("/api/v1/auth/register", {}, format="json")

        # Django APPEND_SLASH redirects POST to slash URL or returns 404
        assert response.status_code in (301, 404, 400)
