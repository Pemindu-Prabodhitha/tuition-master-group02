from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from accounts.decorators import role_required
from accounts.models import User
from .models import Lesson
from .forms import LessonForm


@role_required([User.Role.TEACHER])
def lesson_create(request):
    """Allows an authenticated teacher to publish a new demo video lesson."""
    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.teacher = request.user
            lesson.save()
            messages.success(request, f"Lesson '{lesson.title}' published successfully!")
            return redirect('teacher_dashboard')
    else:
        form = LessonForm()
    return render(request, 'lessons/lesson_form.html', {'form': form, 'page_heading': 'Upload New Demo Lesson'})


@role_required([User.Role.TEACHER])
def lesson_edit(request, pk):
    """Allows a teacher to edit ONLY their own lesson (enforces teacher=request.user)."""
    lesson = get_object_or_404(Lesson, pk=pk, teacher=request.user)
    if request.method == 'POST':
        form = LessonForm(request.POST, instance=lesson)
        if form.is_valid():
            form.save()
            messages.success(request, "Lesson updated successfully.")
            return redirect('teacher_dashboard')
    else:
        form = LessonForm(instance=lesson)
    return render(request, 'lessons/lesson_form.html', {'form': form, 'page_heading': 'Edit Demo Lesson'})


@role_required([User.Role.TEACHER])
def lesson_delete(request, pk):
    """Confirms and deletes a lesson owned by the logged-in teacher."""
    lesson = get_object_or_404(Lesson, pk=pk, teacher=request.user)
    if request.method == 'POST':
        title = lesson.title
        lesson.delete()
        messages.info(request, f"Lesson '{title}' has been deleted.")
        return redirect('teacher_dashboard')
    return render(request, 'lessons/lesson_confirm_delete.html', {'lesson': lesson})
