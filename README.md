# ** Трекер привычек**

## Описание
Веб-приложение для формирования полезных привычек по методике из книги Джеймса Клира «Атомные привычки».

Бэкенд-часть реализована на Django REST Framework. Приложение помогает пользователям создавать привычки по формуле «я буду [ДЕЙСТВИЕ] в [ВРЕМЯ] в [МЕСТО]», получать напоминания в Telegram и отслеживать прогресс.

## Установка

1. Клонируйте репозиторий:
```
git clone https://github.com/lesnicenkodaniil62-hub/Coursework-5
```
2. Установите зависимости:
```
Технологии

- **Backend:** Python 3.12, Django 6.1, Django REST Framework
- **База данных:** PostgreSQL
- **Кэш и очереди:** Redis, Celery (eventlet для Windows)
- **Аутентификация:** SimpleJWT
- **Документация API:** drf-yasg (Swagger, ReDoc)
- **Тестирование:** pytest, pytest-cov (покрытие 96%)
- **Качество кода:** flake8, black, isort, mypy

Проект построен на базе Django и использует PostgreSQL в качестве базы данных. Для обеспечения качества кода настроены строгие правила линтинга, форматирования и статического анализа типов, а также написано покрытие тестами.
Основные компоненты
1. Веб-фреймворк, база данных и окружение:
django — основной веб-фреймворк проекта.
psycopg2 — драйвер для подключения и работы с базой данных PostgreSQL.
python-dotenv — загрузка переменных окружения из файла .env.
Pillow — библиотека для обработки и работы с изображениями.
2. Работа с данными, API и автоматизация:
pandas и openpyxl — анализ данных, а также чтение/запись файлов формата Excel (.xlsx).
schedule — планировщик задач (используется для автоматического почасового обновления данных в БД).
requests — отправка HTTP-запросов к внешним API.
3. Контроль качества кода (Linting & Formatting):
black и isort — автоматическое форматирование кода и сортировка импортов.
flake8 — проверка кода на соответствие стандартам PEP8 и поиск синтаксических ошибок.
mypy, django-stubs, django-stubs-ext — статическая проверка типов (Type Hinting) с полной поддержкой типизации для Django.
4. Тестирование:
pytest — фреймворк для написания и запуска тестов.
pytest-cov — инструмент для измерения покрытия кода тестами (Code Coverage).
5. Стандартные библиотеки Python:
В проекте также активно используются встроенные модули Python, которые не требуют отдельной установки через Poetry:
os — для взаимодействия с операционной системой, работы с путями и переменными окружения.
json — для парсинга, чтения и сериализации данных в формате JSON.
logging — для настройки, форматирования и вывода логов приложения.
unittest.mock — встроенный модуль для мокирования объектов (используются Mock и patch при написании тестов).
IPython — это улучшенная интерактивная оболочка для Python,

1. flake8 
pip install flake8
2. mypy
pip install mypy
3. black
pip install black
4. isort
pip install isort
5. psycopg2
pip install psycopg2
6. schedule
pip install schedule
7. requests
pip install requests
8. pandas
pip install pandas
9. openpyxl
pip install openpyxl
10. python-dotenv
pip install python-dotenv
11. django
pip install django
12. redis
pip install redis
13. django-redis
pip install django-redis
14. pytest
pip install --group dev pytest
Code coverage в
Code coverage в библиотеку pytest
15. pytest-cov
pip install --group dev pytest-cov
16. django-stubs
pip install --group lint django-stubs
17. django-stubs-ext
pip install --group lint django-stubs-ext 
18. python-dotenv
pip install --group lint python-dotenv   
19. pillow
pip install --group lint pillow
20. ipython
pip install --group dev ipython

```
Более подробные настройки линтеров можно узнать тут, а также тесты, которые прошли функции можно узнать тут же [документации](docs/README.md).

## Использование:
Запуск проекта
1. Запуск Redis (в отдельном терминале)
Убедитесь, что Redis запущен локально на порту 6379.
2. Запуск сервера разработки
python manage.py runserver
3. Запуск Celery-воркера (в отдельном терминале)
celery -A config worker -l info -P eventlet
4. Запуск Celery Beat (в отдельном терминале)
celery -A config beat -l info  
Использование
Документация API
После запуска сервера откройте в браузере:
Swagger UI: http://127.0.0.1:8000/swagger/
ReDoc: http://127.0.0.1:8000/redoc/
Основные эндпоинты

| Метод                 | URL                       | Описание                 |
|-----------------------|---------------------------|--------------------------|
| POST                  | /api/users/register/      | Регистрация              |
| POST                  | /api/users/token/         | Получение JWT-токена     |
| POST                  | /api/users/token/refresh/ | Обновление access-токена |
| GET                   | /api/users/me/            | Текущий пользователь     |
| GET/POST              | /api/habits/              | Список/создание привычек |
| GET/PUT/PATCH/DELETE  | /api/habits/{id}/         | CRUD привычки            |
| GET                   | /api/public/habits/       | Публичные привычки       |


## Документация:

Для получения дополнительной информации обратитесь к [документации](docs/README.md).

## Лицензия:

Этот проект лицензирован по [лицензии MIT](LICENSE).