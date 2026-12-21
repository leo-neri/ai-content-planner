"""
URL configuration for automarketing project.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('', include('generator.urls')),  # Calendar will be the main page
    path('admin/', admin.site.urls),
    path('accounts/', include('users.urls')),  # Our custom account views
    path('services/', include('services.urls')),  # Readded for post creation functionality
]
