import pytest
from rest_framework.test import APIClient
from qa.models import Question, Answer


@pytest.fixture
def api():
    """DRF APIClient для удобного вызова эндпоинтов."""
    return APIClient()


@pytest.fixture
def question():
    return Question.objects.create(text="Что такое REST?")


@pytest.fixture
def answers(question):
    a1 = Answer.objects.create(
        question=question,
        user_id="11111111-1111-1111-1111-111111111111",
        text="Архитектурный стиль для веб-сервисов.",
    )
    a2 = Answer.objects.create(
        question=question,
        user_id="11111111-1111-1111-1111-111111111111",
        text="Основан на HTTP и ресурсах.",
    )
    return [a1, a2]