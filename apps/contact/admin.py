from django.contrib import admin
from .models import ContactRequest

@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'request_type', 'created_at', 'is_read')
    list_filter = ('request_type', 'is_read', 'created_at')
    search_fields = ('full_name', 'email', 'message')