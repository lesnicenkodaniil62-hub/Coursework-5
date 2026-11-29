"""
Тесты приложения notifications.
Tests of the notifications app.
"""

from datetime import time
from unittest.mock import patch

import pytest

from habits.models import Habit
from notifications.models import ReminderLog
from notifications.tasks import send_habit_reminders


@pytest.mark.django_db
class TestNotificationsTask:
    @patch("notifications.services.requests.post")
    def test_send_reminder_success(self, mock_post, user):
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {"ok": True}

        user.profile.telegram_chat_id = "987654321"
        user.profile.save()

        habit = Habit.objects.create(
            owner=user, place="Дом", time=time(8, 0), action="Тестовая привычка", execution_time=60, reward="Кофе"
        )

        with patch("notifications.tasks.timezone.localtime") as mock_now:
            from django.utils import timezone

            mock_dt = timezone.now().replace(hour=8, minute=0, second=0, microsecond=0)
            mock_now.return_value = mock_dt

            sent = send_habit_reminders()

            assert sent == 1
            mock_post.assert_called_once()
            assert ReminderLog.objects.filter(habit=habit, sent_date=mock_dt.date()).exists()

    @patch("notifications.services.requests.post")
    def test_send_reminder_respects_periodicity(self, mock_post, user):
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {"ok": True}

        user.profile.telegram_chat_id = "987654321"
        user.profile.save()

        habit = Habit.objects.create(
            owner=user, place="Дом", time=time(8, 0), action="Редкая привычка", execution_time=60, periodicity=3
        )

        from django.utils import timezone

        today = timezone.localtime().date()
        ReminderLog.objects.create(habit=habit, sent_date=today)

        with patch("notifications.tasks.timezone.localtime") as mock_now:
            mock_dt = timezone.now().replace(hour=8, minute=0, second=0, microsecond=0)
            mock_now.return_value = mock_dt

            sent = send_habit_reminders()

            assert sent == 0
            mock_post.assert_not_called()
