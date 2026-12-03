from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('teacher/', include('teachers.urls')),
    path('lessons/', include('lessons.urls')),
    path('admin-panel/', include('adminpanel.urls')),
    path('', include('catalog.urls')),
]
