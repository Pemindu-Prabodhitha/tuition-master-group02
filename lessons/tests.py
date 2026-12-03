from django.test import TestCase
from django.urls import reverse
from accounts.models import User
from teachers.models import Subject
from .models import Lesson


class LessonTests(TestCase):
    def setUp(self):
        self.teacher_a = User.objects.create_user(username='ta', password='Password123!', role=User.Role.TEACHER)
        self.teacher_b = User.objects.create_user(username='tb', password='Password123!', role=User.Role.TEACHER)
        self.subject = Subject.objects.create(name='Physics', grade_level='A/L')

    def test_youtube_embed_url_parser(self):
        lesson_watch = Lesson(video_url='https://www.youtube.com/watch?v=dQw4w9WgXcQ')
        lesson_short = Lesson(video_url='https://youtu.be/dQw4w9WgXcQ')
        self.assertEqual(lesson_watch.get_embed_url(), 'https://www.youtube.com/embed/dQw4w9WgXcQ')
        self.assertEqual(lesson_short.get_embed_url(), 'https://www.youtube.com/embed/dQw4w9WgXcQ')

    def test_lesson_crud_and_ownership_protection(self):
        self.client.login(username='ta', password='Password123!')
        resp = self.client.post(reverse('lesson_create'), {
            'subject': self.subject.pk,
            'title': 'Kinematics Intro',
            'topic': 'Motion',
            'description': 'Basics of velocity and acceleration.',
            'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
            'duration_minutes': 20,
        })
        self.assertRedirects(resp, reverse('teacher_dashboard'))
        lesson = Lesson.objects.get(title='Kinematics Intro')
        self.assertEqual(lesson.teacher, self.teacher_a)

        # Teacher B cannot edit or delete Teacher A's lesson
        self.client.login(username='tb', password='Password123!')
        edit_resp = self.client.get(reverse('lesson_edit', args=[lesson.pk]))
        del_resp = self.client.post(reverse('lesson_delete', args=[lesson.pk]))
        self.assertEqual(edit_resp.status_code, 404)
        self.assertEqual(del_resp.status_code, 404)
        self.assertTrue(Lesson.objects.filter(pk=lesson.pk).exists())

    def test_lesson_rejects_non_youtube_url(self):
        self.client.login(username='ta', password='Password123!')
        resp = self.client.post(reverse('lesson_create'), {
            'subject': self.subject.pk,
            'title': 'Bad Video',
            'topic': 'Test',
            'description': 'Testing non-YouTube URL validation.',
            'video_url': 'https://example.com/not-youtube',
            'duration_minutes': 15,
        })
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Please enter a valid YouTube video URL')
