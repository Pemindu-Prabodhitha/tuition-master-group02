from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.lesson_create, name='lesson_create'),
    path('<int:pk>/edit/', views.lesson_edit, name='lesson_edit'),
    path('<int:pk>/delete/', views.lesson_delete, name='lesson_delete'),
]
