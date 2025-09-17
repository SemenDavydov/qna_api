from django.contrib import admin
from .models import Question, Answer


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'short_text', 'created_at')
    search_fields = ('text',)
    list_filter = ('created_at',)

    def short_text(self, obj):
        return (obj.text[:60] + '…') if len(obj.text) > 60 else obj.text

    short_text.short_description = "Text"


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('id', 'question_id', 'user_id', 'short_text', 'created_at')
    search_fields = ('text', 'user_id')
    list_filter = ('created_at', 'user_id')

    def short_text(self, obj):
        return (obj.text[:60] + '…') if len(obj.text) > 60 else obj.text

    short_text.short_description = 'Text'
