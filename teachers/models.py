from django.db import models
from django.conf import settings


class Subject(models.Model):
    """Academic subjects offered on the platform (e.g., Combined Maths, Physics, ICT)."""
    name = models.CharField(max_length=100, unique=True)
    grade_level = models.CharField(max_length=50, default="A/L & O/L", help_text="e.g., Grade 6-11, A/L")

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.grade_level})"


class TeacherProfile(models.Model):
    """Extended profile linked 1-to-1 with a Teacher User account."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='teacher_profile'
    )
    qualifications = models.CharField(max_length=255, help_text="e.g., B.Sc. (Hons) in Physical Science, UOK")
    bio = models.TextField(help_text="Describe your teaching style and experience")
    experience_years = models.PositiveIntegerField(default=1)
    city = models.CharField(max_length=100, default="Colombo")
    hourly_rate_lkr = models.PositiveIntegerField(default=1500, help_text="Indicative fee in LKR")
    subjects = models.ManyToManyField(Subject, related_name='teachers', blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Prof. {self.user.get_full_name() or self.user.username}"
