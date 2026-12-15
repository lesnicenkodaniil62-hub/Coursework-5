"""
Тесты приложения habits.
Tests of the habits app.
"""

from datetime import time

import pytest
from django.core.exceptions import ValidationError

from habits.models import Habit


@pytest.mark.django_db
class TestHabitModel:
    def test_create_habit(self, user):
        habit = Habit.objects.create(
            owner=user, place="Дом", time=time(8, 0), action="Зарядка", execution_time=60, reward="Кофе"
        )
        assert habit.action == "Зарядка"

    def test_validator_execution_time(self, user):
        habit = Habit(owner=user, place="Дом", time=time(8, 0), action="Тест", execution_time=150)
        with pytest.raises(ValidationError) as exc_info:
            habit.clean_fields()
        assert "execution_time" in exc_info.value.message_dict

    def test_validator_periodicity(self, user):
        habit = Habit(owner=user, place="Дом", time=time(8, 0), action="Тест", execution_time=60, periodicity=8)
        with pytest.raises(ValidationError) as exc_info:
            habit.clean_fields()
        assert "periodicity" in exc_info.value.message_dict

    def test_validator_pleasant_has_no_reward(self, user):
        habit = Habit(
            owner=user, place="Дом", time=time(8, 0), action="Тест", execution_time=60, is_pleasant=True, reward="Кофе"
        )
        with pytest.raises(ValidationError) as exc_info:
            habit.clean()
        assert "reward" in exc_info.value.message_dict

    def test_validator_reward_and_related(self, user):
        pleasant = Habit.objects.create(
            owner=user, place="Дом", time=time(21, 0), action="Ванна", is_pleasant=True, execution_time=60
        )
        habit = Habit(
            owner=user,
            place="Дом",
            time=time(8, 0),
            action="Тест",
            execution_time=60,
            reward="Кофе",
            related_habit=pleasant,
        )
        with pytest.raises(ValidationError) as exc_info:
            habit.clean()
        assert "related_habit" in exc_info.value.message_dict

    def test_validator_related_not_pleasant(self, user):
        not_pleasant = Habit.objects.create(
            owner=user, place="Парк", time=time(7, 0), action="Бег", execution_time=60, is_pleasant=False
        )
        habit = Habit(
            owner=user, place="Дом", time=time(8, 0), action="Тест", execution_time=60, related_habit=not_pleasant
        )
        with pytest.raises(ValidationError) as exc_info:
            habit.clean()
        assert "related_habit" in exc_info.value.message_dict


@pytest.mark.django_db
class TestHabitAPI:
    def test_create_habit(self, api_client):
        data = {"place": "Дом", "time": "08:00:00", "action": "Зарядка", "execution_time": 60, "reward": "Кофе"}
        response = api_client.post("/api/habits/", data, format="json")
        assert response.status_code == 201
        assert response.data["action"] == "Зарядка"

    def test_list_habits_pagination(self, api_client, user):
        for i in range(7):
            Habit.objects.create(owner=user, place="Дом", time=time(8, 0), action=f"Привычка {i}", execution_time=60)
        response = api_client.get("/api/habits/?limit=5&offset=0")
        assert response.status_code == 200
        assert "count" in response.data
        assert "results" in response.data
        assert len(response.data["results"]) == 5

    def test_update_own_habit(self, api_client, user):
        habit = Habit.objects.create(owner=user, place="Дом", time=time(8, 0), action="Старая", execution_time=60)
        response = api_client.patch(f"/api/habits/{habit.id}/", {"action": "Новая"}, format="json")
        assert response.status_code == 200
        assert response.data["action"] == "Новая"

    def test_cannot_update_other_habit(self, api_client, other_user):
        habit = Habit.objects.create(owner=other_user, place="Дом", time=time(8, 0), action="Чужая", execution_time=60)
        response = api_client.patch(f"/api/habits/{habit.id}/", {"action": "Взлом"}, format="json")
        assert response.status_code in (403, 404)

    def test_public_habits_read_only(self, api_client, other_user):
        habit = Habit.objects.create(
            owner=other_user, place="Офис", time=time(12, 0), action="Вода", execution_time=60, is_public=True
        )
        response = api_client.get("/api/public/habits/")
        assert response.status_code == 200
        assert any(h["id"] == habit.id for h in response.data["results"])

        delete_response = api_client.delete(f"/api/public/habits/{habit.id}/")
        assert delete_response.status_code in (403, 404, 405)
