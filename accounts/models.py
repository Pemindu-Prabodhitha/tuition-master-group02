from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom User model supporting Admin, Teacher, and Student roles."""

    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Admin'
        TEACHER = 'TEACHER', 'Teacher'
        STUDENT = 'STUDENT', 'Student'

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)
    phone = models.CharField(max_length=20, blank=True, help_text="WhatsApp/Phone e.g. +94771234567")
    is_verified = models.BooleanField(default=False, help_text="Admin approval status for teachers")

    def is_admin_user(self):
        return self.role == self.Role.ADMIN or self.is_superuser

    def is_teacher_user(self):
        return self.role == self.Role.TEACHER

    def is_student_user(self):
        return self.role == self.Role.STUDENT

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
