from rest_framework import serializers
from .models import Document

class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ['id', 'title', 'slug', 'doc_type', 'category', 'description',
                  'author', 'year', 'file', 'file_size', 'keywords', 'is_public',
                  'download_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'slug', 'file_size', 'download_count', 'created_at', 'updated_at']