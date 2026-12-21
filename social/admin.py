from django.contrib import admin
from .models import SocialMediaPlatform

@admin.register(SocialMediaPlatform)
class SocialMediaPlatformAdmin(admin.ModelAdmin):
    list_display = ('name', 'url')
    search_fields = ('name',)
