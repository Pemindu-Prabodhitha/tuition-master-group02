from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('verify-teacher/<int:user_id>/', views.admin_verify_teacher, name='admin_verify_teacher'),
    path('toggle-user/<int:user_id>/', views.admin_toggle_user, name='admin_toggle_user'),
]
