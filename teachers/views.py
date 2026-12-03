from django.shortcuts import render, redirect
from django.contrib import messages
from accounts.decorators import role_required
from accounts.models import User
from .models import TeacherProfile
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
