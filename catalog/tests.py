from django.test import TestCase
from django.urls import reverse
from accounts.models import User
from teachers.models import Subject, TeacherProfile
from lessons.models import Lesson


class CatalogTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username='kasun',
            first_name='Kasun',
            last_name='Perera',
            phone='+94771234567',
            password='Password123!',
            role=User.Role.TEACHER,
            is_verified=True,
        )
        TeacherProfile.objects.create(
            user=self.teacher,
            qualifications='B.Sc. Physics',
            bio='Experienced tutor',
            city='Kelaniya',
            hourly_rate_lkr=2000,
        )
        self.subject = Subject.objects.create(name='Combined Maths', grade_level='A/L')
        self.lesson = Lesson.objects.create(
            teacher=self.teacher,
            subject=self.subject,
            title='Integration Basics',
            topic='Calculus',
            description='Clear introduction to integration.',
            video_url='https://www.youtube.com/watch?v=dQw4w9WgXcQ',
            duration_minutes=30,
        )

    def test_home_catalog_search_and_detail(self):
        home_resp = self.client.get(reverse('home'))
        self.assertEqual(home_resp.status_code, 200)
        self.assertContains(home_resp, 'Integration Basics')

        search_resp = self.client.get(reverse('lesson_catalog'), {'q': 'Calculus', 'verified': '1'})
        self.assertEqual(search_resp.status_code, 200)
        self.assertContains(search_resp, 'Integration Basics')

        # Unauthenticated visitors are prompted to sign in before watching demo video
        anon_detail_resp = self.client.get(reverse('lesson_detail', args=[self.lesson.pk]))
        self.assertEqual(anon_detail_resp.status_code, 302)
        self.assertIn('/accounts/login/?next=', anon_detail_resp.url)

        # Authenticated student can watch demo and see WhatsApp link
        student = User.objects.create_user(username='stu_demo', password='Password123!', role=User.Role.STUDENT)
        login_resp = self.client.post(
            reverse('login'),
            {'username': 'stu_demo', 'password': 'Password123!', 'next': reverse('lesson_detail', args=[self.lesson.pk])},
        )
        self.assertRedirects(login_resp, reverse('lesson_detail', args=[self.lesson.pk]))

        detail_resp = self.client.get(reverse('lesson_detail', args=[self.lesson.pk]))
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, 'https://www.youtube.com/embed/dQw4w9WgXcQ')
        self.assertContains(detail_resp, 'https://wa.me/94771234567')

    def test_catalog_city_fee_and_sort_filters(self):
        match_resp = self.client.get(reverse('lesson_catalog'), {'city': 'Kelaniya', 'max_fee': '2000', 'grade': 'A/L', 'sort': 'fee_low'})
        self.assertEqual(match_resp.status_code, 200)
        self.assertContains(match_resp, 'Integration Basics')

        miss_resp = self.client.get(reverse('lesson_catalog'), {'city': 'Galle'})
        self.assertEqual(miss_resp.status_code, 200)
        self.assertNotContains(miss_resp, 'Integration Basics')

    def test_about_and_contact_pages(self):
        about_resp = self.client.get(reverse('about'))
        self.assertEqual(about_resp.status_code, 200)
        self.assertContains(about_resp, 'About Tuition Master')

        contact_get = self.client.get(reverse('contact'))
        self.assertEqual(contact_get.status_code, 200)

        contact_post = self.client.post(reverse('contact'), {
            'name': 'Nimal Perera',
            'email': 'nimal@example.com',
            'subject': 'A/L Physics Inquiry',
            'message': 'Looking for verified A/L Physics demo lessons in Colombo.',
        })
        self.assertRedirects(contact_post, reverse('contact'))
