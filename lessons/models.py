import re
from django.db import models
from django.conf import settings
from teachers.models import Subject


class Lesson(models.Model):
    """Stores demo video lessons created by teachers for specific subjects."""
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='lessons'
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='lessons'
    )
    title = models.CharField(max_length=200)
    topic = models.CharField(max_length=150, help_text="e.g., Differentiation, Organic Chemistry, SQL Joins")
    description = models.TextField()
    video_url = models.URLField(help_text="Paste YouTube link (e.g., https://www.youtube.com/watch?v=...)")
    duration_minutes = models.PositiveIntegerField(default=15)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def get_video_id(self):
        """Extracts the 11-character YouTube video ID if present."""
        pattern = r'(?:v=|\/)([0-9A-Za-z_-]{11}).*'
        match = re.search(pattern, self.video_url)
        return match.group(1) if match else None

    def get_embed_url(self):
        """Returns an iframe-safe YouTube embed URL."""
        video_id = self.get_video_id()
        if video_id:
            return f"https://www.youtube.com/embed/{video_id}"
        return self.video_url

    def get_thumbnail_url(self):
        """Returns the YouTube thumbnail URL when available."""
        video_id = self.get_video_id()
        if video_id:
            return f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"
        return ""

    def __str__(self):
        return f"{self.title} - {self.subject.name}"
