"""
Кастомная команда для запуска тестов с фикстурой, отчётом и самоочисткой.
Custom command to run tests with fixtures, reporting, and self-cleanup.
"""

import subprocess
import sys

from django.core.management import call_command
from django.core.management.base import BaseCommand

from habits.models import Habit
from users.models import User, UserProfile


class Command(BaseCommand):
    """
    Запускает тесты, генерирует отчёт о покрытии и очищает тестовые данные.
    Runs tests, generates a coverage report, and cleans up test data.
    """

    help = "Run tests with fixtures, generate coverage report, and self-cleanup"

    def handle(self, *args, **options):
        self.stdout.write(self.style.HTTP_INFO("=" * 60))
        self.stdout.write(self.style.HTTP_INFO(" ЗАПУСК ТЕСТИРОВАНИЯ С ФИКСТУРОЙ И ОЧИСТКОЙ"))
        self.stdout.write(self.style.HTTP_INFO(" RUNNING TESTS WITH FIXTURE AND CLEANUP"))
        self.stdout.write(self.style.HTTP_INFO("=" * 60))

        # ============================================
        # Шаг 1: Загрузка фикстуры
        # ============================================
        self.stdout.write("\n[1/4] Загрузка тестовой фикстуры...")
        try:
            call_command("loaddata", "test_data.json", verbosity=0)
            self.stdout.write(self.style.SUCCESS("      Фикстура успешно загружена."))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"      Ошибка загрузки фикстуры: {e}"))
            return

        # ============================================
        # Шаг 2: Запуск pytest с покрытием и HTML-отчётом
        # ============================================
        self.stdout.write("\n[2/4] Запуск pytest (это может занять некоторое время)...")
        pytest_args = [
            sys.executable,
            "-m",
            "pytest",
            "--cov=users",
            "--cov=habits",
            "--cov=notifications",
            "--cov=config",
            "--cov-report=term-missing",
            "--cov-report=html",
        ]

        result = subprocess.run(pytest_args)

        if result.returncode != 0:
            self.stdout.write(self.style.ERROR("\n[!] Тесты завершились с ошибками. Проверьте вывод выше."))
        else:
            self.stdout.write(self.style.SUCCESS("\n[OK] Все тесты прошли успешно!"))
            self.stdout.write(self.style.SUCCESS("    HTML-отчёт доступен по пути: htmlcov/index.html"))

        # ============================================
        # Шаг 3: Самоочистка тестовых данных
        # ============================================
        self.stdout.write("\n[3/4] Очистка тестовых данных...")
        try:
            # Удаляем данные, созданные фикстурой
            Habit.objects.filter(pk=900).delete()
            UserProfile.objects.filter(pk=900).delete()
            User.objects.filter(pk=900).delete()

            # Дополнительная очистка любых тестовых пользователей, созданных pytest
            User.objects.filter(username__startswith="testuser").delete()
            User.objects.filter(username__startswith="otheruser").delete()
            User.objects.filter(username__startswith="feature5_").delete()
            User.objects.filter(username__startswith="newuser").delete()

            self.stdout.write(self.style.SUCCESS("      База данных очищена от тестовых записей."))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"      Предупреждение при очистке: {e}"))

        # ============================================
        # Шаг 4: Итог
        # ============================================
        self.stdout.write(self.style.HTTP_INFO("\n" + "=" * 60))
        self.stdout.write(self.style.SUCCESS(" ПРОЦЕСС ЗАВЕРШЁН УСПЕШНО"))
        self.stdout.write(self.style.HTTP_INFO("=" * 60))
