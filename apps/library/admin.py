from django.contrib import admin
from .models import Document

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'doc_type', 'category', 'year', 'is_public')
    list_filter = ('doc_type', 'category', 'year', 'is_public')
    search_fields = ('title', 'author', 'keywords')