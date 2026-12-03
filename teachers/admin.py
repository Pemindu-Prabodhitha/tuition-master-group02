from django.contrib import admin
from .models import Subject, TeacherProfile


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'grade_level')


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'qualifications', 'city', 'experience_years', 'hourly_rate_lkr')
