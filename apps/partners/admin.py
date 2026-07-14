from django.contrib import admin
from .models import Partner, Convention

@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'country', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'country')

@admin.register(Convention)
class ConventionAdmin(admin.ModelAdmin):
    list_display = ('partner', 'title', 'signed_at', 'expires_at')
    list_filter = ('signed_at',)
    search_fields = ('title', 'reference')