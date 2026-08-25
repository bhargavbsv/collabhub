"""Tests for the custom User model."""

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    def test_create_user(self):
        user = User.objects.create_user(
            email="test@example.com",
            password="SecurePass123!",
            first_name="Test",
            last_name="User",
        )
        assert user.pk is not None
        assert user.email == "test@example.com"
        assert user.is_active is True
        assert user.is_staff is False
        assert user.date_joined is not None

    def test_email_normalization(self):
        user = User.objects.create_user(
            email="Test@Example.COM",
            password="SecurePass123!",
            first_name="Test",
            last_name="User",
        )
        assert user.email == "test@example.com"

    def test_required_email(self):
        with pytest.raises(ValueError, match="Email is required"):
            User.objects.create_user(
                email="",
                password="SecurePass123!",
                first_name="Test",
                last_name="User",
            )

    def test_password_is_hashed(self):
        user = User.objects.create_user(
            email="hash@example.com",
            password="SecurePass123!",
            first_name="Test",
            last_name="User",
        )
        assert user.password != "SecurePass123!"
        assert user.check_password("SecurePass123!")

    def test_duplicate_email_rejected(self):
        User.objects.create_user(
            email="dup@example.com",
            password="SecurePass123!",
            first_name="First",
            last_name="User",
        )
        with pytest.raises(IntegrityError):
            User.objects.create_user(
                email="dup@example.com",
                password="SecurePass123!",
                first_name="Second",
                last_name="User",
            )

    def test_create_superuser(self):
        admin = User.objects.create_superuser(
            email="admin@example.com",
            password="SecurePass123!",
            first_name="Admin",
            last_name="User",
        )
        assert admin.is_staff is True
        assert admin.is_superuser is True

    def test_str_returns_email(self):
        user = User.objects.create_user(
            email="str@example.com",
            password="SecurePass123!",
            first_name="Test",
            last_name="User",
        )
        assert str(user) == "str@example.com"

    def test_full_name_property(self):
        user = User.objects.create_user(
            email="name@example.com",
            password="SecurePass123!",
            first_name="Jane",
            last_name="Doe",
        )
        assert user.full_name == "Jane Doe"
