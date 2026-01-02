from django.contrib import admin
from .models import QuestionBank, AdvisorSession, Answer
 # استيراد الموقع المخصص

@admin.register(QuestionBank)
class QuestionBankAdmin(admin.ModelAdmin):
    list_display = ('id', 'feature_key', 'question_type', 'is_active', 'order')
    list_filter = ('question_type', 'is_active')
    search_fields = ('text', 'feature_key')
    ordering = ('order', 'id')

@admin.register(AdvisorSession)
class AdvisorSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'gpa', 'status', 'recommended_major', 'confidence', 'created_at')
    list_filter = ('status', 'recommended_major')
    search_fields = ('student__username',)
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('id', 'session', 'question', 'created_at')
    search_fields = ('session__student__username', 'question__feature_key')
    readonly_fields = ('created_at',)
