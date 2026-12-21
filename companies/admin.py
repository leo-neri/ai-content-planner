# companies/admin.py

from django.contrib import admin
from .models import Company, CompanySocialMediaAccount

class CompanySocialMediaAccountInline(admin.TabularInline):
    model = CompanySocialMediaAccount
    extra = 1
    readonly_fields = ('last_updated',)
    autocomplete_fields = ('platform',)
    show_change_link = True

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'sector', 'size', 'founded_year')
    search_fields = ('name', 'owner__username', 'sector', 'size')
    list_filter = ('sector', 'size', 'founded_year')
    inlines = [CompanySocialMediaAccountInline]
    readonly_fields = ('additional_info',)
