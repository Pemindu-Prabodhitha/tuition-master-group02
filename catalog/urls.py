from django.http import HttpResponse
from django.urls import path


def _placeholder_home(request):
    return HttpResponse("Tuition Master — Home (Member 4 Catalog pending)")


def _placeholder_catalog(request):
    return HttpResponse("Tuition Master — Lesson Catalog (Member 4 Catalog pending)")


# Minimal placeholder routes so base.html {% url 'home' %} and {% url 'lesson_catalog' %} resolve
urlpatterns = [
    path('', _placeholder_home, name='home'),
    path('catalog/', _placeholder_catalog, name='lesson_catalog'),
]
