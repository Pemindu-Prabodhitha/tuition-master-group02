from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from .models import Subject, TeacherProfile
from .forms import TeacherProfileForm


class TeacherModelsAndViewsTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            username='teacher1',
            first_name='Kamal',
            last_name='Silva',
            password='StrongPassword123!',
            role=User.Role.TEACHER,
        )
        self.student = User.objects.create_user(
            username='student1',
            password='StrongPassword123!',
            role=User.Role.STUDENT,
        )
        self.physics = Subject.objects.create(name='Physics', grade_level='A/L')
        self.maths = Subject.objects.create(name='Combined Maths', grade_level='A/L')
        self.ict = Subject.objects.create(name='ICT', grade_level='A/L & O/L')

    def test_subject_str_and_ordering(self):
        self.assertEqual(str(self.physics), 'Physics (A/L)')
        names = list(Subject.objects.values_list('name', flat=True))
        self.assertEqual(names, ['Combined Maths', 'ICT', 'Physics'])

    def test_teacher_profile_str_and_relations(self):
        profile = TeacherProfile.objects.create(
            user=self.teacher,
            qualifications='B.Sc. (Hons) in Physical Science, UOK',
            bio='Experienced A/L tutor.',
            experience_years=5,
            city='Kelaniya',
            hourly_rate_lkr=2000,
        )
        profile.subjects.add(self.physics, self.maths)
        self.assertEqual(str(profile), 'Prof. Kamal Silva')
        self.assertEqual(profile.subjects.count(), 2)
        self.assertIn(profile, self.physics.teachers.all())

        minimal_teacher = User.objects.create_user(
            username='teacher2',
            password='StrongPassword123!',
            role=User.Role.TEACHER,
        )
        minimal_profile = TeacherProfile.objects.create(
            user=minimal_teacher,
            qualifications='B.Sc.',
            bio='Tutor',
        )
        self.assertEqual(str(minimal_profile), 'Prof. teacher2')

    def test_dashboard_requires_teacher_role(self):
        unauth_resp = self.client.get(reverse('teacher_dashboard'))
        self.assertRedirects(unauth_resp, reverse('login'))

        self.client.force_login(self.student)
        student_resp = self.client.get(reverse('teacher_dashboard'))
        self.assertRedirects(student_resp, reverse('home'))

        edit_student_resp = self.client.get(reverse('teacher_profile_edit'))
        self.assertRedirects(edit_student_resp, reverse('home'))

    def test_teacher_dashboard_redirect_from_accounts(self):
        self.client.force_login(self.teacher)
        resp = self.client.get(reverse('dashboard_redirect'))
        self.assertRedirects(resp, reverse('teacher_dashboard'))

    def test_teacher_dashboard_creates_profile_and_shows_verification_status(self):
        self.client.force_login(self.teacher)
        resp = self.client.get(reverse('teacher_dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(TeacherProfile.objects.filter(user=self.teacher).exists())
        self.assertContains(resp, 'Pending Admin Verification')
        self.assertContains(resp, 'No subjects selected yet.')

        self.teacher.is_verified = True
        self.teacher.save()
        verified_resp = self.client.get(reverse('teacher_dashboard'))
        self.assertEqual(verified_resp.status_code, 200)
        self.assertContains(verified_resp, 'Verified Teacher')

    def test_teacher_profile_edit_updates_fields_and_subjects(self):
        self.client.force_login(self.teacher)
        get_resp = self.client.get(reverse('teacher_profile_edit'))
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, 'Edit Teacher Profile')

        post_resp = self.client.post(reverse('teacher_profile_edit'), {
            'qualifications': 'B.Sc. Special, University of Kelaniya',
            'bio': '10 years of A/L Physics and Combined Maths experience.',
            'experience_years': 10,
            'city': 'Gampaha',
            'hourly_rate_lkr': 2500,
            'subjects': [self.physics.pk, self.ict.pk],
        })
        self.assertRedirects(post_resp, reverse('teacher_dashboard'))

        profile = TeacherProfile.objects.get(user=self.teacher)
        self.assertEqual(profile.qualifications, 'B.Sc. Special, University of Kelaniya')
        self.assertEqual(profile.experience_years, 10)
        self.assertEqual(profile.city, 'Gampaha')
        self.assertEqual(profile.hourly_rate_lkr, 2500)
        self.assertCountEqual(
            list(profile.subjects.values_list('name', flat=True)),
            ['Physics', 'ICT'],
        )

        dash_resp = self.client.get(reverse('teacher_dashboard'))
        self.assertContains(dash_resp, 'Physics')
        self.assertContains(dash_resp, 'ICT')

    def test_teacher_profile_form_allows_empty_subjects(self):
        form = TeacherProfileForm(data={
            'qualifications': 'B.Sc. IT',
            'bio': 'Teaching ICT for O/L and A/L.',
            'experience_years': 3,
            'city': 'Colombo',
            'hourly_rate_lkr': 1800,
        })
        self.assertTrue(form.is_valid())

    def test_teacher_can_add_new_subject(self):
        self.client.login(username='teacher1', password='StrongPassword123!')
        resp = self.client.post(reverse('teacher_add_subject'), {
            'subject_name': 'Biology',
            'grade_level': 'G.C.E. A/L',
        })
        self.assertRedirects(resp, reverse('teacher_dashboard'))
        self.assertTrue(Subject.objects.filter(name='Biology').exists())
        profile = TeacherProfile.objects.get(user=self.teacher)
        self.assertTrue(profile.subjects.filter(name='Biology').exists())
