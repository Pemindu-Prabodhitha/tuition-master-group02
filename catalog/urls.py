from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('browse/', views.lesson_catalog, name='lesson_catalog'),
    path('browse/<int:pk>/', views.lesson_detail, name='lesson_detail'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
]
