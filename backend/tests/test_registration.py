"""Tests for user registration."""

import pytest
from django.contrib.auth import get_user_model

from tests.conftest import REGISTER_URL

User = get_user_model()


@pytest.mark.django_db
class TestRegistration:
    def test_successful_registration(self, api_client, user_data):
        response = api_client.post(REGISTER_URL, user_data, format="json")

        assert response.status_code == 201
        assert User.objects.filter(email=user_data["email"]).exists()
        assert "user" in response.data
        assert "tokens" in response.data
        assert "access" in response.data["tokens"]
        assert "refresh" in response.data["tokens"]
        assert response.data["user"]["email"] == user_data["email"]

    def test_missing_fields(self, api_client):
        response = api_client.post(REGISTER_URL, {}, format="json")

        assert response.status_code == 400
        assert response.data["error"]["code"] == "validation_error"
        assert "details" in response.data["error"]

    def test_invalid_email(self, api_client, user_data):
        user_data["email"] = "not-an-email"
        response = api_client.post(REGISTER_URL, user_data, format="json")

        assert response.status_code == 400
        assert "email" in response.data["error"]["details"]

    def test_duplicate_email(self, api_client, user, user_data):
        response = api_client.post(REGISTER_URL, user_data, format="json")

        assert response.status_code == 400
        assert "email" in response.data["error"]["details"]

    def test_weak_password(self, api_client, user_data):
        user_data["password"] = "123"
        user_data["password_confirm"] = "123"
        response = api_client.post(REGISTER_URL, user_data, format="json")

        assert response.status_code == 400
        assert "password" in response.data["error"]["details"]

    def test_mismatched_passwords(self, api_client, user_data):
        user_data["password_confirm"] = "DifferentPass123!"
        response = api_client.post(REGISTER_URL, user_data, format="json")

        assert response.status_code == 400
        assert "password_confirm" in response.data["error"]["details"]

    def test_password_never_returned(self, api_client, user_data):
        response = api_client.post(REGISTER_URL, user_data, format="json")

        assert response.status_code == 201
        response_text = str(response.data)
        assert user_data["password"] not in response_text
        assert "password" not in response.data.get("user", {})

    def test_password_is_hashed(self, api_client, user_data):
        api_client.post(REGISTER_URL, user_data, format="json")
        user = User.objects.get(email=user_data["email"])
        assert user.password != user_data["password"]
        assert user.check_password(user_data["password"])

    def test_email_normalized_on_register(self, api_client, user_data):
        user_data["email"] = "  NEWUSER@Example.COM  "
        user_data["password_confirm"] = user_data["password"]
        response = api_client.post(REGISTER_URL, user_data, format="json")

        assert response.status_code == 201
        user = User.objects.get(email__iexact="newuser@example.com")
        assert user.email == "newuser@example.com"
