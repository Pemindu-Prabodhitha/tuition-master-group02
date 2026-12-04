from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.db.models import Count
from django.db.models.functions import TruncMonth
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
        grade = request.POST.get('grade_level', 'G.C.E. A/L').strip() or 'G.C.E. A/L'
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
    overall_total_users = total_teachers + total_students
    verification_rate = round((verified_teachers / total_teachers) * 100) if total_teachers else 0

    # Monthly user growth for Overall Platform Users chart
    monthly_qs = (
        User.objects.filter(role__in=[User.Role.TEACHER, User.Role.STUDENT])
        .annotate(month=TruncMonth('date_joined'))
        .values('month', 'role')
        .annotate(count=Count('id'))
        .order_by('month')
    )
    month_map = {}
    for row in monthly_qs:
        if row['month'] is None:
            continue
        label = row['month'].strftime('%b %Y')
        if label not in month_map:
            month_map[label] = {'TEACHER': 0, 'STUDENT': 0}
        month_map[label][row['role']] += row['count']

    growth_labels = list(month_map.keys()) or ['Current']
    growth_teachers = []
    growth_students = []
    growth_totals = []
    running_t = 0
    running_s = 0
    if month_map:
        for label in growth_labels:
            running_t += month_map[label]['TEACHER']
            running_s += month_map[label]['STUDENT']
            growth_teachers.append(running_t)
            growth_students.append(running_s)
            growth_totals.append(running_t + running_s)
    else:
        growth_teachers = [total_teachers]
        growth_students = [total_students]
        growth_totals = [overall_total_users]

    stats = {
        'total_teachers': total_teachers,
        'verified_teachers': verified_teachers,
        'unverified_teachers': unverified_teachers,
        'total_students': total_students,
        'overall_total_users': overall_total_users,
        'total_lessons': Lesson.objects.count(),
        'verification_rate': verification_rate,
    }

    chart_data = {
        'user_labels': ['Verified Teachers', 'Pending Teachers', 'Students'],
        'user_counts': [verified_teachers, unverified_teachers, total_students],
        'subject_labels': [s.name for s in subjects],
        'subject_counts': [s.lesson_count for s in subjects],
        'overall_labels': growth_labels,
        'overall_totals': growth_totals,
        'overall_teachers': growth_teachers,
        'overall_students': growth_students,
        'overall_total_users': overall_total_users,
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
