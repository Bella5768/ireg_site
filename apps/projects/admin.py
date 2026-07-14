from django.contrib import admin
from .models import Project

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'department', 'start_date', 'end_date')
    list_filter = ('status', 'department')
    search_fields = ('title', 'location_description')