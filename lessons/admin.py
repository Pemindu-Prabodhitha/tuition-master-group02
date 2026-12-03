from django.contrib import admin
from .models import Lesson


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'teacher', 'topic', 'duration_minutes', 'created_at')
    list_filter = ('subject', 'created_at')
