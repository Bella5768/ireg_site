from django.contrib import admin
from .models import Event

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_type', 'start_at', 'location', 'is_published')
    list_filter = ('event_type', 'start_at', 'is_published')
    search_fields = ('title', 'location')