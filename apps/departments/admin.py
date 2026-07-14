from django.contrib import admin
from .models import Department, Laboratory

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'head', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('code', 'name', 'head_name_override')

@admin.register(Laboratory)
class LaboratoryAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'department', 'head', 'is_active')
    list_filter = ('department', 'is_active')
    search_fields = ('code', 'name')