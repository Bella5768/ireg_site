from django.contrib import admin
from .models import Publication

@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ('title', 'pub_type', 'year', 'department', 'status')
    list_filter = ('pub_type', 'year', 'department', 'status')
    search_fields = ('title', 'authors', 'doi')