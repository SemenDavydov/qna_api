import logging

from rest_framework import generics
from rest_framework.pagination import PageNumberPagination
from rest_framework.exceptions import NotFound

from .models import Question, Answer
from .serializers import (
    QuestionListSerializer,
    QuestionCreateSerializer,
    QuestionDetailSerializer,
    AnswerCreateSerializer,
    AnswerReadSerializer,
)

logger = logging.getLogger("qa")


class DefaultPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class QuestionListCreateAPIView(generics.ListCreateAPIView):
    """
    GET /questions/  -> список вопросов (пагинация, свежие первыми)
    POST /questions/ -> создать вопрос (валидация текста)
    """
    queryset = Question.objects.all().order_by("-created_at")
    pagination_class = DefaultPagination

    def get_serializer_class(self):
        if self.request.method == "POST":
            return QuestionCreateSerializer
        return QuestionListSerializer

    def perform_create(self, serializer):
        obj = serializer.save()
        try:
            logger.info("Question created id=%s text=%r", obj.id, obj.text[:50])
        except Exception:
            pass


class QuestionRetrieveDestroyAPIView(generics.RetrieveDestroyAPIView):
    """
    GET /questions/{id}     -> один вопрос + все его ответы
    DELETE /questions/{id}  -> удалить вопрос (каскадно удалит ответы)
    """
    queryset = Question.objects.all()
    serializer_class = QuestionDetailSerializer

    def retrieve(self, request, *args, **kwargs):
        try:
            logger.debug("Retrieve question id=%s", kwargs.get("pk"))
        except Exception:
            pass
        return super().retrieve(request, *args, **kwargs)

    def perform_destroy(self, instance):
        qid = instance.id
        answers_count = instance.answers.count()
        super().perform_destroy(instance)
        try:
            logger.warning("Question deleted id=%s (with %s answers)", qid, answers_count)
        except Exception:
            pass


class AnswerCreateAPIView(generics.CreateAPIView):
    """
    POST /questions/{question_id}/answers/ -> создать ответ к вопросу
    """
    serializer_class = AnswerCreateSerializer

    def get_question(self) -> Question:
        qid = self.kwargs.get("question_id")
        try:
            return Question.objects.get(pk=qid)
        except Question.DoesNotExist:
            try:
                logger.error("Tried to add answer to non-existing question id=%s", qid)
            except Exception:
                pass
            raise NotFound(detail="Question not found.")

    def perform_create(self, serializer):
        question = self.get_question()
        obj = serializer.save(question=question)
        try:
            logger.info("Answer created id=%s q_id=%s user=%s text=%r",
                        obj.id, question.id, obj.user_id, obj.text[:50])
        except Exception:
            pass


class AnswerRetrieveDestroyAPIView(generics.RetrieveDestroyAPIView):
    """
    GET /answers/{id}    -> получить ответ
    DELETE /answers/{id} -> удалить ответ
    """
    queryset = Answer.objects.all()
    serializer_class = AnswerReadSerializer

    def retrieve(self, request, *args, **kwargs):
        try:
            logger.debug("Retrieve answer id=%s", kwargs.get("pk"))
        except Exception:
            pass
        return super().retrieve(request, *args, **kwargs)

    def perform_destroy(self, instance):
        aid, qid, user_id = instance.id, instance.question_id, instance.user_id
        super().perform_destroy(instance)
        try:
            logger.warning("Answer deleted id=%s q_id=%s user=%s", aid, qid, user_id)
        except Exception:
            pass
