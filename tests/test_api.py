import pytest
from django.urls import reverse
from qa.models import Question, Answer


@pytest.mark.django_db
def test_questions_list_empty(api):
    url = "/api/questions/"
    resp = api.get(url)
    assert resp.status_code == 200
    assert resp.data["count"] == 0
    assert resp.data["results"] == []


@pytest.mark.django_db
def test_create_question_and_list(api):
    # POST создание
    url = "/api/questions/"
    payload = {"text": "Что такое REST?"}
    resp = api.post(url, payload, format="json")
    assert resp.status_code == 201
    q_id = resp.data["id"]

    # GET список
    resp2 = api.get(url)
    assert resp2.status_code == 200
    assert resp2.data["count"] == 1
    assert resp2.data["results"][0]["id"] == q_id
    assert resp2.data["results"][0]["text"] == "Что такое REST?"


@pytest.mark.django_db
def test_question_detail_with_answers(api, question, answers):
    url = f"/api/questions/{question.id}/"
    resp = api.get(url)
    assert resp.status_code == 200
    body = resp.json()
    assert body["id"] == question.id
    assert body["text"] == question.text
    assert len(body["answers"]) == 2
    # проверим состав полей ответа
    a = body["answers"][0]
    assert {"id", "user_id", "text", "created_at"} <= set(a.keys())


@pytest.mark.django_db
def test_delete_question_cascade_answers(api, question, answers):
    # убедимся, что ответы существуют
    assert Answer.objects.filter(question=question).count() == 2

    # удаляем вопрос
    url = f"/api/questions/{question.id}/"
    resp = api.delete(url)
    assert resp.status_code == 204

    # проверяем каскад
    assert Question.objects.count() == 0
    assert Answer.objects.count() == 0


@pytest.mark.django_db
def test_create_answer_for_existing_question(api, question):
    url = f"/api/questions/{question.id}/answers/"
    payload = {
        "user_id": "22222222-2222-2222-2222-222222222222",
        "text": "Ответ к существующему вопросу.",
    }
    resp = api.post(url, payload, format="json")
    assert resp.status_code == 201
    data = resp.json()
    assert data["text"] == payload["text"]
    assert data["user_id"] == payload["user_id"]
    assert Answer.objects.filter(question=question).count() == 1


@pytest.mark.django_db
def test_create_answer_for_missing_question_returns_404(api):
    url = "/api/questions/999999/answers/"
    payload = {"user_id": "u1", "text": "Неважно"}
    resp = api.post(url, payload, format="json")
    assert resp.status_code == 404
    body = resp.json()
    # если включён наш кастомный exception handler:
    assert "error" in body


@pytest.mark.django_db
def test_get_and_delete_answer(api, question):
    # создадим ответ
    a = Answer.objects.create(question=question, user_id="u1", text="Тестовый ответ")
    # GET
    url_get = f"/api/answers/{a.id}/"
    r1 = api.get(url_get)
    assert r1.status_code == 200
    assert r1.json()["id"] == a.id
    # DELETE
    url_del = url_get
    r2 = api.delete(url_del)
    assert r2.status_code == 204
    assert not Answer.objects.filter(id=a.id).exists()


@pytest.mark.django_db
def test_validation_empty_text_for_question(api):
    url = "/api/questions/"
    resp = api.post(url, {"text": "   "}, format="json")
    assert resp.status_code == 400
    body = resp.json()
    # Если включен кастомный handler, структура {error: {code, detail}}
    assert "error" in body or "text" in body


@pytest.mark.django_db
def test_validation_empty_text_for_answer(api, question):
    url = f"/api/questions/{question.id}/answers/"
    resp = api.post(url, {"user_id": "u1", "text": "   "}, format="json")
    assert resp.status_code == 400
    body = resp.json()
    assert "error" in body or "text" in body