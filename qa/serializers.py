from rest_framework import serializers
from .models import Question, Answer


class QuestionCreateSerializer(serializers.ModelSerializer):
    """
    Для POST /questions/ — создаём только текст вопроса.
    """

    text = serializers.CharField(allow_blank=False, trim_whitespace=True)

    class Meta:
        model = Question
        fields = ("id", "text", "created_at")
        read_only_fields = ("id", "created_at")

    def validate_text(self, value: str) -> str:
        # Защита от пустых/пробельных значений на уровне API
        if not value or not value.strip():
            raise serializers.ValidationError("Text must not be empty.")
        return value.strip()


class QuestionListSerializer(serializers.ModelSerializer):
    """
    Для GET /questions/ — показываем базовые поля.
    """

    class Meta:
        model = Question
        fields = ("id", "text", "created_at")


class AnswerReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ("id", "user_id", "text", "created_at")


class QuestionDetailSerializer(serializers.ModelSerializer):
    # related_name='answers' в модели даёт нам поле answers
    answers = AnswerReadSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ("id", "text", "created_at", "answers")


class AnswerCreateSerializer(serializers.ModelSerializer):
    """
    Для POST /questions/{id}/answers/
    question берём из URL, поэтому поле не показываем и не принимаем.
    """
    user_id = serializers.CharField(max_length=36, allow_blank=False, trim_whitespace=True)
    text = serializers.CharField(allow_blank=False, trim_whitespace=True)

    class Meta:
        model = Answer
        fields = ("id", "user_id", "text", "created_at")
        read_only_fields = ("id", "created_at")

    def validate_user_id(self, value: str) -> str:
        v = value.strip()
        if not v:
            raise serializers.ValidationError("user_id must not be empty.")
        # Если хочешь строго UUID, можно добавить строгую проверку тут.
        return v

    def validate_text(self, value: str) -> str:
        v = value.strip()
        if not v:
            raise serializers.ValidationError("Text must not be empty.")
        return v
