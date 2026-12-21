from django.contrib import admin
from .models import ContentGoal, ContentPillar, ContentStrategy

@admin.register(ContentGoal)
class ContentGoalAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)

@admin.register(ContentPillar)
class ContentPillarAdmin(admin.ModelAdmin):
    list_display = ('name', 'priority')
    list_editable = ('priority',)
    search_fields = ('name',)
    ordering = ('priority',)

@admin.register(ContentStrategy)
class ContentStrategyAdmin(admin.ModelAdmin):
    list_display = ('company', 'posting_frequency', 'duration')
    search_fields = ('company__name',)
    list_filter = ('posting_frequency', 'duration', 'platforms')
    filter_horizontal = ('content_goals', 'content_pillars', 'platforms')
    readonly_fields = ('additional_notes',)
