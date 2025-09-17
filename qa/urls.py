from django.urls import path
from .views import (
    QuestionListCreateAPIView,
    QuestionRetrieveDestroyAPIView,
    AnswerCreateAPIView,
    AnswerRetrieveDestroyAPIView,
)

urlpatterns = [
    path("questions/", QuestionListCreateAPIView.as_view(), name="questions-list-create"),
    path("questions/<int:pk>/", QuestionRetrieveDestroyAPIView.as_view(), name="questions-detail-destroy"),
    path("questions/<int:question_id>/answers/", AnswerCreateAPIView.as_view(), name="answers-create"),
    path("answers/<int:pk>/", AnswerRetrieveDestroyAPIView.as_view(), name="answers-detail-destroy"),
]