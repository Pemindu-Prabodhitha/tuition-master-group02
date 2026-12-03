from django.test import TestCase, RequestFactory
from django.urls import reverse
from django.http import HttpResponse
from django.contrib.messages.storage.fallback import FallbackStorage

from .models import User
from .decorators import role_required


class AccountsAuthTests(TestCase):
    def test_user_role_helpers(self):
        student = User.objects.create_user(username='stu1', password='Password123!', role=User.Role.STUDENT)
        teacher = User.objects.create_user(username='tch1', password='Password123!', role=User.Role.TEACHER)
        admin = User.objects.create_user(username='adm1', password='Password123!', role=User.Role.ADMIN)

        self.assertTrue(student.is_student_user())
        self.assertFalse(student.is_teacher_user())
        self.assertTrue(teacher.is_teacher_user())
        self.assertTrue(admin.is_admin_user())
        self.assertEqual(str(student), 'stu1 (Student)')

    def test_login_and_register_pages_render(self):
        login_resp = self.client.get(reverse('login'))
        register_resp = self.client.get(reverse('register'))
        self.assertEqual(login_resp.status_code, 200)
        self.assertEqual(register_resp.status_code, 200)
        self.assertContains(login_resp, 'Sign In')
        self.assertContains(register_resp, 'Create Account')

    def test_student_registration_and_dashboard_redirect(self):
        resp = self.client.post(reverse('register'), {
            'username': 'newstudent',
            'first_name': 'Nimal',
            'last_name': 'Perera',
            'email': 'nimal@example.com',
            'phone': '+94771234567',
            'role': User.Role.STUDENT,
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertRedirects(resp, reverse('dashboard_redirect'), fetch_redirect_response=False)
        user = User.objects.get(username='newstudent')
        self.assertTrue(user.is_student_user())

        dash_resp = self.client.get(reverse('dashboard_redirect'))
        self.assertRedirects(dash_resp, reverse('lesson_catalog'))

    def test_registration_rejects_duplicate_email_and_bad_phone(self):
        User.objects.create_user(username='existing', email='taken@example.com', password='StrongPass123!')
        resp = self.client.post(reverse('register'), {
            'username': 'anotheruser',
            'first_name': 'Kamal',
            'last_name': 'Silva',
            'email': 'taken@example.com',
            'phone': 'abc',
            'role': User.Role.STUDENT,
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'An account with this email address already exists.')
        self.assertContains(resp, 'Enter a valid phone number')

    def test_account_settings_updates_profile(self):
        user = User.objects.create_user(username='setuser', email='old@example.com', password='StrongPass123!', role=User.Role.STUDENT)
        self.client.login(username='setuser', password='StrongPass123!')
        resp = self.client.post(reverse('account_settings'), {
            'action': 'profile',
            'first_name': 'Updated',
            'last_name': 'Name',
            'email': 'new@example.com',
            'phone': '+94771234567',
        })
        self.assertRedirects(resp, reverse('account_settings'))
        user.refresh_from_db()
        self.assertEqual(user.first_name, 'Updated')
        self.assertEqual(user.email, 'new@example.com')

    def test_login_and_logout_flow(self):
        User.objects.create_user(username='stu2', password='StrongPass123!', role=User.Role.STUDENT)
        login_resp = self.client.post(reverse('login'), {
            'username': 'stu2',
            'password': 'StrongPass123!',
        })
        self.assertRedirects(login_resp, reverse('dashboard_redirect'), fetch_redirect_response=False)

        logout_resp = self.client.get(reverse('logout'))
        self.assertRedirects(logout_resp, reverse('home'))

    def test_role_required_decorator(self):
        @role_required([User.Role.TEACHER])
        def teacher_only_view(request):
            return HttpResponse('ok')

        factory = RequestFactory()
        student = User.objects.create_user(username='stu3', password='StrongPass123!', role=User.Role.STUDENT)
        teacher = User.objects.create_user(username='tch3', password='StrongPass123!', role=User.Role.TEACHER)

        req_student = factory.get('/dummy/')
        req_student.user = student
        req_student.session = 'session'
        req_student._messages = FallbackStorage(req_student)
        resp_student = teacher_only_view(req_student)
        self.assertEqual(resp_student.status_code, 302)
        self.assertEqual(resp_student.url, reverse('home'))

        req_teacher = factory.get('/dummy/')
        req_teacher.user = teacher
        resp_teacher = teacher_only_view(req_teacher)
        self.assertEqual(resp_teacher.status_code, 200)
        self.assertEqual(resp_teacher.content, b'ok')
