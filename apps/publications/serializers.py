from rest_framework import serializers
from .models import Publication

class PublicationSerializer(serializers.ModelSerializer):
    department_code = serializers.CharField(source='department.code', read_only=True)
    lab_code = serializers.CharField(source='laboratory.code', read_only=True)
    
    class Meta:
        model = Publication
        fields = ['id', 'title', 'slug', 'pub_type', 'authors', 'journal', 'year', 'doi',
                  'department', 'department_code', 'laboratory', 'lab_code', 'abstract',
                  'keywords', 'status', 'citation', 'created_at', 'updated_at']
        read_only_fields = ['id', 'slug', 'citation', 'created_at', 'updated_at']