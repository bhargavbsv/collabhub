"""Tests for the current user endpoint."""

import pytest

from tests.conftest import ME_URL


@pytest.mark.django_db
class TestCurrentUser:
    def test_authenticated_user(self, authenticated_client, user):
        response = authenticated_client.get(ME_URL)

        assert response.status_code == 200
        assert response.data["email"] == user.email
        assert response.data["first_name"] == user.first_name
        assert response.data["last_name"] == user.last_name
        assert "id" in response.data
        assert "date_joined" in response.data

    def test_unauthenticated_request(self, api_client):
        response = api_client.get(ME_URL)

        assert response.status_code == 401
        assert response.data["error"]["code"] == "authentication_failed"

    def test_safe_response_fields(self, authenticated_client):
        response = authenticated_client.get(ME_URL)

        assert response.status_code == 200
        forbidden_fields = {"password", "is_superuser", "is_staff", "groups", "user_permissions"}
        assert forbidden_fields.isdisjoint(response.data.keys())
