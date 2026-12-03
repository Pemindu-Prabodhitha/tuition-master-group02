from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.db.models import Count
from django.contrib import messages
from accounts.decorators import role_required
from accounts.models import User
from teachers.models import Subject
from lessons.models import Lesson


@role_required([User.Role.ADMIN])
def admin_dashboard(request):
    """Custom Admin control panel for verifying teachers, managing users, and adding subjects."""
    if request.method == 'POST' and 'subject_name' in request.POST:
        name = request.POST.get('subject_name', '').strip()
        grade = request.POST.get('grade_level', 'A/L & O/L').strip() or 'A/L & O/L'
        if name:
            Subject.objects.get_or_create(name=name, defaults={'grade_level': grade})
            messages.success(request, f"Subject '{name}' added.")
        return redirect('admin_dashboard')

    teachers = User.objects.filter(role=User.Role.TEACHER).select_related('teacher_profile')
    students = User.objects.filter(role=User.Role.STUDENT)
    subjects = Subject.objects.annotate(lesson_count=Count('lessons')).order_by('name')

    total_teachers = teachers.count()
    verified_teachers = teachers.filter(is_verified=True).count()
    unverified_teachers = total_teachers - verified_teachers
    total_students = students.count()
    verification_rate = round((verified_teachers / total_teachers) * 100) if total_teachers else 0

    stats = {
        'total_teachers': total_teachers,
        'verified_teachers': verified_teachers,
        'unverified_teachers': unverified_teachers,
        'total_students': total_students,
        'total_lessons': Lesson.objects.count(),
        'verification_rate': verification_rate,
    }

    chart_data = {
        'user_labels': ['Verified Teachers', 'Pending Teachers', 'Students'],
        'user_counts': [verified_teachers, unverified_teachers, total_students],
        'subject_labels': [s.name for s in subjects],
        'subject_counts': [s.lesson_count for s in subjects],
    }

    context = {
        'stats': stats,
        'teachers': teachers,
        'students': students,
        'subjects': subjects,
        'chart_data': chart_data,
    }
    return render(request, 'adminpanel/dashboard.html', context)


@require_POST
@role_required([User.Role.ADMIN])
def admin_verify_teacher(request, user_id):
    """Toggles the is_verified badge on a Teacher account."""
    teacher = get_object_or_404(User, pk=user_id, role=User.Role.TEACHER)
    teacher.is_verified = not teacher.is_verified
    teacher.save()
    status_text = "verified" if teacher.is_verified else "unverified"
    messages.success(request, f"Teacher '{teacher.username}' is now {status_text}.")
    return redirect('admin_dashboard')


@require_POST
@role_required([User.Role.ADMIN])
def admin_toggle_user(request, user_id):
    """Activates or suspends a Student or Teacher user account."""
    target_user = get_object_or_404(User, pk=user_id)
    if target_user == request.user:
        messages.error(request, "You cannot deactivate your own admin account.")
        return redirect('admin_dashboard')
    target_user.is_active = not target_user.is_active
    target_user.save()
    state = "activated" if target_user.is_active else "suspended"
    messages.info(request, f"Account '{target_user.username}' has been {state}.")
    return redirect('admin_dashboard')
