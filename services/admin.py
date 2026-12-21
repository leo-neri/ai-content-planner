from django.contrib import admin
from .models import PostIdea

@admin.register(PostIdea)
class PostIdeaAdmin(admin.ModelAdmin):
    list_display = ('short_description', 'company', 'date', 'content_type', 'platform')
    list_filter = ('content_type', 'platform', 'date')
    search_fields = ('company__name', 'description')