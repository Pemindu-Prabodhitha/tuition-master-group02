from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('profile/edit/', views.teacher_profile_edit, name='teacher_profile_edit'),
]
