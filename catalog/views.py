import urllib.parse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib import messages
from lessons.models import Lesson
from teachers.models import Subject, TeacherProfile
from .forms import ContactForm


def home_view(request):
    """Renders the public landing page with featured demo lessons and subjects."""
    featured_lessons = Lesson.objects.select_related('teacher', 'subject')[:6]
    subjects = Subject.objects.all()
    context = {
        'featured_lessons': featured_lessons,
        'subjects': subjects,
    }
    return render(request, 'catalog/home.html', context)


def lesson_catalog(request):
    """Filters lessons by keyword, subject, grade level, city, max fee, verification, and sort order."""
    query = request.GET.get('q', '').strip()
    subject_id = request.GET.get('subject', '').strip()
    grade = request.GET.get('grade', '').strip()
    city = request.GET.get('city', '').strip()
    max_fee = request.GET.get('max_fee', '').strip()
    verified_only = request.GET.get('verified', '') == '1'
    sort_by = request.GET.get('sort', 'newest').strip()

    lessons = Lesson.objects.select_related('teacher', 'subject', 'teacher__teacher_profile').all()

    if query:
        lessons = lessons.filter(
            Q(title__icontains=query) |
            Q(topic__icontains=query) |
            Q(description__icontains=query) |
            Q(teacher__first_name__icontains=query) |
            Q(teacher__last_name__icontains=query) |
            Q(teacher__username__icontains=query)
        )
    if subject_id.isdigit():
        lessons = lessons.filter(subject_id=int(subject_id))
    if grade:
        lessons = lessons.filter(subject__grade_level__icontains=grade)
    if city:
        lessons = lessons.filter(teacher__teacher_profile__city__iexact=city)
    if max_fee.isdigit():
        lessons = lessons.filter(teacher__teacher_profile__hourly_rate_lkr__lte=int(max_fee))
    if verified_only:
        lessons = lessons.filter(teacher__is_verified=True)

    sort_map = {
        'newest': '-created_at',
        'duration': 'duration_minutes',
        'fee_low': 'teacher__teacher_profile__hourly_rate_lkr',
    }
    lessons = lessons.order_by(sort_map.get(sort_by, '-created_at'))

    subjects = Subject.objects.all()
    cities = TeacherProfile.objects.exclude(city='').values_list('city', flat=True).distinct().order_by('city')
    context = {
        'lessons': lessons,
        'subjects': subjects,
        'cities': cities,
        'query': query,
        'selected_subject': subject_id,
        'selected_grade': grade,
        'selected_city': city,
        'selected_max_fee': max_fee,
        'verified_only': verified_only,
        'sort_by': sort_by,
    }
    return render(request, 'catalog/lesson_catalog.html', context)


def lesson_detail(request, pk):
    """Displays embedded video player, teacher profile, and dynamic WhatsApp contact link (requires sign-in)."""
    if not request.user.is_authenticated:
        messages.info(request, "Please sign in or create a free student account to watch this demo lesson.")
        return redirect(f"/accounts/login/?next={request.path}")

    lesson = get_object_or_404(
        Lesson.objects.select_related('teacher', 'subject', 'teacher__teacher_profile'),
        pk=pk
    )
    raw_phone = lesson.teacher.phone or ""
    digits_only = ''.join(ch for ch in raw_phone if ch.isdigit())
    whatsapp_url = ""
    if digits_only:
        msg = urllib.parse.quote(
            f"Hello {lesson.teacher.get_full_name() or lesson.teacher.username}, "
            f"I watched your '{lesson.title}' demo on Tuition Master and would like to inquire about classes."
        )
        whatsapp_url = f"https://wa.me/{digits_only}?text={msg}"

    context = {
        'lesson': lesson,
        'whatsapp_url': whatsapp_url,
    }
    return render(request, 'catalog/lesson_detail.html', context)


def about_view(request):
    """Renders the About Tuition Master page."""
    return render(request, 'catalog/about.html')


def contact_view(request):
    """Handles public contact inquiries with validation and confirmation feedback."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            sender_name = form.cleaned_data['name']
            messages.success(request, f"Thank you, {sender_name}! Your message has been received. Our team will reply shortly.")
            return redirect('contact')
        messages.error(request, "Please correct the highlighted fields below.")
    else:
        form = ContactForm()
    return render(request, 'catalog/contact.html', {'form': form})
