from django.core.management.base import BaseCommand
from accounts.models import User
from teachers.models import Subject, TeacherProfile
from lessons.models import Lesson


class Command(BaseCommand):
    help = "Populates sample Admin, Teachers, Students, Subjects, and Demo Lessons for Viva Demo"

    def handle(self, *args, **kwargs):
        admin_user, _ = User.objects.get_or_create(
            username='admin_uok',
            defaults={
                'email': 'admin@tuitionmaster.lk',
                'role': User.Role.ADMIN,
                'is_staff': True,
                'is_superuser': True,
            }
        )
        admin_user.set_password('Admin@1234')
        admin_user.save()

        Subject.objects.get_or_create(name='Mathematics (Grade 6-9)', defaults={'grade_level': 'Grade 6-9'})
        Subject.objects.get_or_create(name='Science (Grade 6-9)', defaults={'grade_level': 'Grade 6-9'})
        Subject.objects.get_or_create(name='Mathematics (O/L)', defaults={'grade_level': 'G.C.E. O/L (Grade 10-11)'})
        Subject.objects.get_or_create(name='English', defaults={'grade_level': 'Grade 6-13 (O/L & A/L)'})
        maths, _ = Subject.objects.get_or_create(name='Combined Mathematics', defaults={'grade_level': 'G.C.E. A/L (Grade 12-13)'})
        physics, _ = Subject.objects.get_or_create(name='Physics', defaults={'grade_level': 'G.C.E. A/L (Grade 12-13)'})
        ict, _ = Subject.objects.get_or_create(name='ICT & Python', defaults={'grade_level': 'Grade 6-13 (O/L & A/L)'})

        t1, _ = User.objects.get_or_create(
            username='kasun_maths',
            defaults={
                'first_name': 'Kasun',
                'last_name': 'Perera',
                'email': 'kasun@demo.lk',
                'role': User.Role.TEACHER,
                'phone': '+94771234567',
                'is_verified': True,
            }
        )
        t1.set_password('Teacher@1234')
        t1.save()

        p1, _ = TeacherProfile.objects.get_or_create(
            user=t1,
            defaults={
                'qualifications': 'B.Sc. (Hons) Mathematics, University of Kelaniya',
                'bio': '8 years of A/L Combined Maths teaching experience.',
                'experience_years': 8,
                'city': 'Kelaniya',
                'hourly_rate_lkr': 2000,
            }
        )
        p1.subjects.set([maths, physics])

        Lesson.objects.get_or_create(
            teacher=t1,
            subject=maths,
            title='Integration by Parts - Exam Techniques',
            defaults={
                'topic': 'Integral Calculus',
                'description': 'Step-by-step past paper walkthrough for A/L students.',
                'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
                'duration_minutes': 25,
            }
        )

        s1, _ = User.objects.get_or_create(
            username='nimali_student',
            defaults={
                'first_name': 'Nimali',
                'last_name': 'Silva',
                'email': 'nimali@demo.lk',
                'role': User.Role.STUDENT,
            }
        )
        s1.set_password('Student@1234')
        s1.save()

        self.stdout.write(self.style.SUCCESS("Demo data seeded! Logins: admin_uok / kasun_maths / nimali_student"))
