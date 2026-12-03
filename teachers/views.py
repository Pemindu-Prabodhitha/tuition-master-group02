from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from django.contrib import messages
from accounts.decorators import role_required
from accounts.models import User
from .models import TeacherProfile, Subject
from .forms import TeacherProfileForm


@role_required([User.Role.TEACHER])
def teacher_dashboard(request):
    """Displays the teacher's profile summary, verification badge, and lessons."""
    profile, created = TeacherProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'qualifications': 'Update your qualifications',
            'bio': 'Introduce yourself to prospective students.',
        }
    )
    # Safely fetch lessons once Member 3's lessons app is migrated
    lessons = getattr(request.user, 'lessons', None)
    lesson_list = lessons.all() if lessons is not None else []

    context = {
        'profile': profile,
        'lessons': lesson_list,
    }
    return render(request, 'teachers/dashboard.html', context)


@role_required([User.Role.TEACHER])
def teacher_profile_edit(request):
    """Allows a teacher to create or update their qualifications, bio, and subjects."""
    profile, _ = TeacherProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = TeacherProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your teacher profile has been updated!")
            return redirect('teacher_dashboard')
    else:
        form = TeacherProfileForm(instance=profile)
    return render(request, 'teachers/profile_form.html', {'form': form, 'profile': profile})


@require_POST
@role_required([User.Role.TEACHER])
def teacher_add_subject(request):
    """Allows a teacher to add a new Subject and attach it to their profile."""
    name = request.POST.get('subject_name', '').strip()
    grade_level = request.POST.get('grade_level', 'A/L & O/L').strip() or 'A/L & O/L'
    if not name or len(name) < 2:
        messages.error(request, "Please enter a valid subject name (at least 2 characters).")
        return redirect('teacher_dashboard')

    subject = Subject.objects.filter(name__iexact=name).first()
    if subject is None:
        subject = Subject.objects.create(name=name, grade_level=grade_level)
        messages.success(request, f"Subject '{subject.name}' created and added to your profile.")
    else:
        messages.info(request, f"Subject '{subject.name}' added to your profile.")

    profile, _ = TeacherProfile.objects.get_or_create(user=request.user)
    profile.subjects.add(subject)
    return redirect('teacher_dashboard')
