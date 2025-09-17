QnA API
Простой сервис вопросов и ответов (Q&A), реализованный на Django REST Framework. Проект поддерживает CRUD-операции с вопросами и ответами, хранение данных в PostgreSQL, запуск через Docker Compose, а также юнит-тесты.
Функционал
- Вопросы (Questions)
  - GET /questions/ — список всех вопросов (пагинация, свежие первыми)
  - POST /questions/ — создать новый вопрос
  - GET /questions/{id} — получить вопрос и все его ответы
  - DELETE /questions/{id} — удалить вопрос (каскадно удалит ответы)

- Ответы (Answers)
  - POST /questions/{question_id}/answers/ — создать ответ
  - GET /answers/{id} — получить ответ
  - DELETE /answers/{id} — удалить ответ

Стек технологий
• Python 3.13
• Django 5.1.1
• Django REST Framework 3.15.2
• PostgreSQL 16
• Gunicorn 22.0.0
• Docker + Docker Compose
• pytest + pytest-django

Установка и запуск
1. Клонируем проект
git clone https://github.com/username/qna_api.git
cd qna_api

2. Локальный запуск (через venv + PyCharm)
Создаем виртуальное окружение:
python -m venv .venv
.venv\Scripts\activate   # Windows
source .venv/bin/activate  # Linux/Mac

Устанавливаем зависимости:
pip install -r requirements.txt

Создаем базу и пользователя в PostgreSQL:
DROP DATABASE IF EXISTS qna_db;
DROP USER IF EXISTS qna_user;
CREATE USER qna_user WITH PASSWORD 'qna_password';
CREATE DATABASE qna_db OWNER qna_user ENCODING 'UTF8';
GRANT ALL PRIVILEGES ON DATABASE qna_db TO qna_user;

Применяем миграции:
python manage.py migrate

Запускаем dev-сервер:
python manage.py runserver

API будет доступно по адресу: http://127.0.0.1:8000/api/

3. Запуск через Docker Compose
docker compose build --no-cache
docker compose up
API будет доступно по адресу: http://localhost:8000/api/

4. Тесты
Запуск тестов локально:
pytest

Запуск тестов в контейнере:
docker compose run --rm web pytest
Структура проекта
qna_api/
│── qa/                   # Приложение с моделями, сериализаторами, вьюхами
│── qna_api/              # Основные настройки Django
│── docker/               # Docker entrypoint
│── manage.py
│── requirements.txt
│── Dockerfile
│── docker-compose.yml
│── README.md
Примеры запросов
Создание вопроса:
curl -X POST http://localhost:8000/api/questions/ \
  -H "Content-Type: application/json" \
  -d '{"text": "Что такое REST?"}'

Получение списка вопросов:
curl http://localhost:8000/api/questions/

Добавление ответа:
curl -X POST http://localhost:8000/api/questions/1/answers/ \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user-123", "text": "Это архитектурный стиль API."}'
