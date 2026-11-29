"""
Тесты приложения users.
Tests of the users app.
"""

import pytest
from rest_framework.test import APIClient

from users.models import User


@pytest.mark.django_db
class TestUserAPI:
    def test_register_success(self):
        client = APIClient()
        data = {
            "username": "newuser",
            "email": "new@example.com",
            "password": "StrongPass123",
            "password2": "StrongPass123",
        }
        response = client.post("/api/users/register/", data, format="json")
        assert response.status_code == 201
        assert "password" not in response.data
        assert User.objects.filter(username="newuser").exists()

    def test_register_password_mismatch(self):
        client = APIClient()
        data = {
            "username": "newuser2",
            "email": "new2@example.com",
            "password": "StrongPass123",
            "password2": "WrongPass",
        }
        response = client.post("/api/users/register/", data, format="json")
        assert response.status_code == 400
        assert "password2" in response.data

    def test_jwt_obtain(self, user):
        client = APIClient()
        data = {"username": "testuser", "password": "StrongPass123"}
        response = client.post("/api/users/token/", data, format="json")
        assert response.status_code == 200
        assert "access" in response.data
        assert "refresh" in response.data

    def test_me_view(self, api_client, user):
        response = api_client.get("/api/users/me/")
        assert response.status_code == 200
        assert response.data["username"] == "testuser"

    def test_me_patch_profile(self, api_client, user):
        response = api_client.patch("/api/users/me/", {"profile": {"telegram_chat_id": "123456"}}, format="json")
        assert response.status_code == 200
        user.profile.refresh_from_db()
        assert user.profile.telegram_chat_id == "123456"
