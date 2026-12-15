# **Трекер привычек**

Полное техническое описание проекта, настройка компонентов и учёт проведённых тестов.

## Содержание

1. [Описание проекта](#описание-проекта)
2. [Архитектура](#архитектура)
3. [Модель Habit](#модель-habit)
4. [Валидаторы](#валидаторы)
5. [Эндпоинты API](#эндпоинты-api)
6. [Настройка окружения](#настройка-окружения)
7. [Настройка линтеров](#настройка-линтеров)
8. [Тестирование](#тестирование)
9. [Telegram-бот и Celery](#telegram-бот-и-celery)
10. [Функции и нововведения](#функции-и-нововведения)

---

## Описание проекта

«Трекер привычек» — бэкенд-часть SPA-приложения, реализованная по мотивам книги Джеймса Клира «Атомные привычки». Проект построен на Django 6.1 и Django REST Framework, использует PostgreSQL в качестве основной базы данных, Redis для кэша и брокера задач Celery, а также интегрируется с Telegram Bot API для отправки напоминаний.

Ключевая идея — помочь пользователю формировать привычки по формуле «я буду [ДЕЙСТВИЕ] в [ВРЕМЯ] в [МЕСТО]», соблюдая принцип «атомных» маленьких шагов (не более 2 минут на выполнение).

---

## Архитектура

Проект разделён на три Django-приложения:

| Приложение        | Назначение                                                                            |
|-------------------|---------------------------------------------------------------------------------------|
| `users`           | Кастомная модель пользователя, профиль с `telegram_chat_id`, регистрация, JWT, `/me/` |
| `habits`          | Модель `Habit` (10 полей), 5 валидаторов, CRUD API, пагинация, права доступа          |
| `notifications`   | Telegram-сервис, Celery-задача рассылки, журнал напоминаний `ReminderLog`             |

---

## Модель Habit

Модель содержит ровно 10 полей, как требуется в задании:

| Поле               | Тип                       | Описание                             |
|--------------------|---------------------------|--------------------------------------|
| `owner`            | ForeignKey                | Пользователь-создатель               |
| `place`            | CharField(255)            | Место выполнения                     |
| `time`             | TimeField                 | Время выполнения                     |
| `action`           | CharField(255)            | Действие-привычка                    |
| `is_pleasant`      | BooleanField              | Признак приятной привычки            |
| `related_habit`    | ForeignKey(self)          | Связанная привычка (только приятная) |
| `periodicity`      | PositiveSmallIntegerField | Периодичность в днях (1–7)           |
| `reward`           | CharField(255)            | Вознаграждение                       |
| `execution_time`   | PositiveIntegerField      | Время на выполнение (≤120 сек)       |
| `is_public`        | BooleanField              | Признак публичности                  |

Дополнительные служебные модели:
- `UserProfile` — профиль пользователя с `telegram_chat_id`
- `ReminderLog` — журнал отправленных напоминаний (для соблюдения периодичности)

---

## Валидаторы

Реализованы все 5 валидаторов из задания:

| № | Правило                                                               | Где реализовано                                |
|---|-----------------------------------------------------------------------|------------------------------------------------|
| 1 | Нельзя одновременно заполнить `вознаграждение` и `связанную привычку` | `Habit.clean()`                                |
| 2 | Время выполнения ≤ 120 секунд                                         | `MaxValueValidator(120)` на поле               |
| 3 | В связанные привычки попадают только приятные                         | `Habit.clean()` + `limit_choices_to`           |
| 4 | У приятной привычки нет ни вознаграждения, ни связанной               | `Habit.clean()`                                |
| 5 | Периодичность от 1 до 7 дней                                          | `MinValueValidator(1)`, `MaxValueValidator(7)` |

Валидаторы работают и на уровне модели, и на уровне API (через `HabitSerializer.validate()`).

---

## Эндпоинты API

| Метод     | URL                         | Описание                 | Права доступа       |
|-----------|-----------------------------|--------------------------|---------------------|
| POST      | `/api/users/register/`      | Регистрация              | Публичный           |
| POST      | `/api/users/token/`         | Получение JWT            | Публичный           |
| POST      | `/api/users/token/refresh/` | Обновление access-токена | Публичный           |
| GET       | `/api/users/me/`            | Текущий пользователь     | Аутентифицированный |
| PATCH     | `/api/users/me/`            | Обновить профиль         | Аутентифицированный |
| GET       | `/api/habits/`              | Список своих привычек    | Только свои         |
| POST      | `/api/habits/`              | Создать привычку         | Аутентифицированный |
| GET       | `/api/habits/{id}/`         | Получить привычку        | Только владелец     |
| PUT/PATCH | `/api/habits/{id}/`         | Обновить привычку        | Только владелец     |
| DELETE    | `/api/habits/{id}/`         | Удалить привычку         | Только владелец     |
| GET       | `/api/public/habits/`       | Публичные привычки       | Только чтение       |

Пагинация: `LimitOffsetPagination`, по 5 привычек на страницу.

---

## **Настройка окружения**

Все переменные окружения хранятся в `.env` (не коммитится в git). Пример в `.env.template`:

```

env
**Django**
SECRET_KEY=change-me-to-a-long-random-string
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,testserver

**PostgreSQL**
NAME=habits_tracker_db
DB_USER=postgres
PASSWORD=your_db_password
HOST=localhost
PORT=5432

**Почта (Mail.ru, SMTP через SSL)**
EMAIL_HOST_USER=your_email@mail.ru
EMAIL_HOST_PASSWORD=your_email_app_password
DEFAULT_FROM_EMAIL=your_email@mail.ru

**Redis и Celery**
CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0

**CORS**
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

**Telegram**
TELEGRAM_BOT_TOKEN=your_telegram_bot_token

Настройка линтеров
 
flake8
Файл .flake8:
[flake8]
max-line-length = 119
extend-ignore = E203, W503
exclude = .git,.venv,venv,__pycache__,*/migrations/*,.mypy_cache,.pytest_cache


Black — форматирование кода

[tool.black]
line-length = 119
target-version = ['py312']
extend-exclude = '''
/(
    \.eggs
  | \.git
  | \.hg
  | \.mypy_cache
  | \.tox
  | \.venv
  | venv
  | _build
  | buck-out
  | build
  | dist
  | migrations
)/
'''



isort — сортировка импортов

[tool.isort]
profile = "black"
line_length = 119
known_third_party = ["django", "rest_framework"]
skip = ["venv", ".venv", "migrations"]


mypy — проверка типов

[tool.mypy]
plugins = ["mypy_django_plugin.main"]
python_version = "3.12"
ignore_missing_imports = true
disallow_untyped_defs = false
warn_return_any = false
warn_unused_configs = true
check_untyped_defs = true
exclude = ["venv", ".venv", "migrations"]


Модели наших приложений проверяем строго

[[tool.mypy.overrides]]
module = ["users.models", "habits.models", "notifications.models"]
ignore_errors = false


django-stubs — плагин типизации Django

[tool.django-stubs]
django_settings_module = "config.settings"


pytest — запуск тестов

[tool.pytest.ini_options]
DJANGO_SETTINGS_MODULE = "config.settings"
python_files = ["tests.py", "test_*.py", "*_tests.py"]
 

coverage — измерение покрытия и исключения

[tool.coverage.run]
source = ["users", "habits", "notifications", "config"]
omit = [
    "*/migrations/*",
    "*/tests/*",
    "*/management/commands/*",
    "manage.py",
    "config/wsgi.py",
    "config/asgi.py",
    "config/celery.py",
]


Порог покрытия — не ниже 80 процентов

[tool.coverage.report]
fail_under = 80
show_missing = true
```

## Тестирование
Учёт проведённых тестов

| Тип тестов        | Файл                   | Что проверяется                                          |
|-------------------|------------------------|----------------------------------------------------------|
| Модели            | habits/tests.py        | Создание привычки, все 5 валидаторов                     |
| API привычек      | habits/tests.py        | CRUD, пагинация, права доступа, публичные привычки       |
| API пользователей | users/tests.py         | Регистрация, JWT, /me/, обновление профиля               |
| Celery-задачи     | notifications/tests.py | Отправка напоминаний (с моком Telegram), периодичность   |

Запуск тестов
**Полный цикл с фикстурой, отчётом и самоочисткой**
python manage.py run_tests

**Только тесты с отчётом о покрытии**
pytest --cov=users --cov=habits --cov=notifications --cov=config --cov-report=term-missing

**HTML-отчёт**
pytest --cov=users --cov=habits --cov=notifications --cov=config --cov-report=html


Покрытие
Текущее покрытие: 96.02% (порог 80% в pyproject.toml).

Исключения из покрытия:
* Миграции (*/migrations/*)
* Сами тесты (*/tests/*)
* Management-команды (*/management/commands/*)
* Точка входа (manage.py, wsgi.py, asgi.py, celery.py)

Кастомная команда run_tests 

Автоматизирует процесс:
1. Загружает фикстуру habits/fixtures/test_data.json
2. Запускает pytest с измерением покрытия
3. Генерирует HTML-отчёт в htmlcov/
4. Самоочищается: удаляет все тестовые записи из базы


Telegram-бот и Celery

**Telegram-сервис**
* Файл: notifications/services.py
* Использует requests для отправки сообщений через Bot API
* Обрабатывает сетевые ошибки, не роняя задачу рассылки

**Celery-задача**
* Файл: notifications/tasks.py
* Задача send_habit_reminders запускается каждую минуту через Celery Beat
* Соблюдает периодичность привычки (1–7 дней) через журнал ReminderLog
* Отправляет напоминания только пользователям с заполненным telegram_chat_id

### Запуск на Windows

**Воркер с пулом eventlet (обязательно для Windows)**

celery -A config worker -l info -P eventlet

**Планировщик**

celery -A config beat -l info


## Функции и нововведения

### Функции для пользователей

* Регистрация и авторизация через JWT (access + refresh токены)
* CRUD привычек с полной защитой прав доступа
* Просмотр публичных привычек других пользователей
* Автоматические напоминания в Telegram по расписанию
* Обновление профиля (включая telegram_chat_id) через /api/users/me/
* Интерактивная документация API через Swagger UI и ReDoc

### Технические нововведения

* Кастомная модель User с автоматическим созданием профиля через сигнал
* Кросс-полевые валидаторы в Habit.clean() — бизнес-логика в модели
* Журнал напоминаний ReminderLog — периодичность хранится отдельно от модели Habit
* Пагинация LimitOffsetPagination с жёстким лимитом 5
* Права доступа IsOwner и IsOwnerOrPublicReadOnly
* Мок Telegram в тестах — тесты не зависят от сети
* Кастомная команда run_tests с фикстурой и самоочисткой
* Двухуровневая документация: корневой README + подробный docs/README

### Особенности функций

* Формула привычки: «я буду [ДЕЙСТВИЕ] в [ВРЕМЯ] в [МЕСТО]»
* Атомарность: время выполнения не более 120 секунд
* Приятные привычки не могут иметь вознаграждения или связанной привычки
* Связанная привычка может быть только приятной
* Вознаграждение и связанная привычка — взаимоисключающие поля
* Периодичность от 1 до 7 дней (нельзя реже раза в неделю)

# Заключение

### Проект полностью соответствует требованиям курсовой работы:

* ✅ Все 13 критериев из задания реализованы
* ✅ Покрытие тестами 96%
* ✅ Код соответствует PEP 8
* ✅ Все зависимости включены
* ✅ Документация API через Swagger и ReDoc
* ✅ Telegram-бот с Celery-расписанием
