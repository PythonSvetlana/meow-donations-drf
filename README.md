# Сервис групповых денежных сборов

Веб-сервис на базе Django REST Framework для организации групповых пожертвований в пользу приютов и бездомных животных.

## Стек технологий
- Python 3.11, Django 5.0, Django REST Framework
- PostgreSQL 15 (основная база данных)
- Redis 7 (кэширование GET-запросов с автоматической инвалидацией)
- drf-yasg (документация Swagger / OpenAPI)
- Docker и Docker Compose

## Порядок запуска проекта

1. Клонируйте репозиторий или перейдите в корневую директорию проекта `meow_fund` (где расположен файл `docker-compose.yml`).

2. Запустите сборку и контейнеры командой:
   ```bash
   docker compose up --build -d
   ```
   При запуске автоматически выполнятся миграции базы данных, наполнение БД тестовыми данными (`fill_db` — 5 сборов и 3000 платежей) и запуск сервера.


3. Для запуска автоматических тестов выполните:
   ```bash
   docker compose exec web python manage.py test collects
   ```

## Доступные эндпоинты и интерфейсы
- **Главная страница (веб-интерфейс сбора пожертвований):** `http://localhost:8001/`
- **Документация API (Swagger UI):** `http://localhost:8001/swagger/`
- **REST API сборов:** `http://localhost:8001/api/collects/`
- **REST API платежей:** `http://localhost:8001/api/payments/`
