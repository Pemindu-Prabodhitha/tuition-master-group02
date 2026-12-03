import re
from django import forms
from .models import Lesson


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['subject', 'title', 'topic', 'description', 'video_url', 'duration_minutes']
        widgets = {
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Introduction to Calculus'}),
            'topic': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Limits & Derivatives'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'video_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.youtube.com/watch?v=...'}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 300}),
        }

    def clean_video_url(self):
        url = self.cleaned_data.get('video_url', '').strip()
        pattern = r'(?:youtube\.com\/(?:watch\?v=|embed\/|shorts\/)|youtu\.be\/)([0-9A-Za-z_-]{11})'
        if not re.search(pattern, url):
            raise forms.ValidationError("Please enter a valid YouTube video URL (youtube.com or youtu.be).")
        return url

    def clean_duration_minutes(self):
        duration = self.cleaned_data.get('duration_minutes')
        if duration is not None and (duration < 1 or duration > 300):
            raise forms.ValidationError("Duration must be between 1 and 300 minutes.")
        return duration
