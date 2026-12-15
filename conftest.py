"""
Общие фикстуры для тестов.
Common fixtures for tests.
"""

import pytest

from users.models import User, UserProfile


@pytest.fixture
def user(db):
    """Создаёт тестового пользователя с профилем."""
    user = User.objects.create_user(username="testuser", password="StrongPass123")
    UserProfile.objects.get_or_create(user=user)
    return user


@pytest.fixture
def other_user(db):
    """Создаёт второго тестового пользователя."""
    user = User.objects.create_user(username="otheruser", password="StrongPass123")
    UserProfile.objects.get_or_create(user=user)
    return user


@pytest.fixture
def api_client(user: User):
    """Авторизованный API-клиент."""
    from rest_framework.test import APIClient

    client = APIClient()
    client.force_authenticate(user=user)
    return client
