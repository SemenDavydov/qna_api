from django.db import models
from django.utils import timezone


class Question(models.Model):
    """
    Вопрос.
    - text: сам текст вопроса (обязателен, пустая строка запрещена CheckConstraint-ом)
    - created_at: когда создан (UTC, auto_now_add)
    """

    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(text=""),
                name="question_text_not_empty",
                violation_error_message="Question text cannot be empty",
            ),
        ]

    def __str__(self) -> str:
        return f"Question(id={self.id}, text={self.text[:30]!r})"


class Answer(models.Model):
    """
    Ответ на вопрос.
    - question: ссылка на Question, при удалении вопроса — все ответы удаляются CASCADE
    - user_id: произвольный идентификатор пользователя (строкой, обычно UUID). Индекс для быстрых выборок.
    - text: текст ответа (обязателен, пустая строка запрещена)
    - created_at: когда создан (UTC, auto_now_add)
    """

    question = models.ForeignKey(
        Question,
        related_name='answers',
        on_delete=models.CASCADE,
    )
    user_id = models.CharField(max_length=36, db_index=True)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['created_at']
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(text=""),
                name="answer_text_not_empty",
                violation_error_message="Answer text cannot be empty",
            ),
        ]

    def __str__(self) -> str:
        return f"Answer(id={self.id}, q_id={self.question_id}, user={self.user_id}, text={self.text[:30]!r})"
