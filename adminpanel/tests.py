from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from accounts.models import User
from teachers.models import Subject


class AdminPanelTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username='adm', password='Password123!', role=User.Role.ADMIN)
        self.teacher = User.objects.create_user(username='tch', password='Password123!', role=User.Role.TEACHER)
        self.student = User.objects.create_user(username='stu', password='Password123!', role=User.Role.STUDENT)

    def test_admin_verify_toggle_and_add_subject(self):
        self.client.login(username='adm', password='Password123!')

        dash_resp = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertIn('chart_data', dash_resp.context)
        self.assertContains(dash_resp, 'userDistributionChart')
        self.assertContains(dash_resp, 'lessonsBySubjectChart')
        self.assertContains(dash_resp, 'overallUsersChart')

        self.client.post(reverse('admin_verify_teacher', args=[self.teacher.pk]))
        self.teacher.refresh_from_db()
        self.assertTrue(self.teacher.is_verified)

        self.client.post(reverse('admin_toggle_user', args=[self.student.pk]))
        self.student.refresh_from_db()
        self.assertFalse(self.student.is_active)

        self.client.post(reverse('admin_dashboard'), {'subject_name': 'Chemistry', 'grade_level': 'G.C.E. A/L'})
        self.assertTrue(Subject.objects.filter(name='Chemistry').exists())

    def test_seed_data_command_is_idempotent(self):
        call_command('seed_data')
        call_command('seed_data')
        self.assertEqual(User.objects.filter(username='kasun_maths').count(), 1)
