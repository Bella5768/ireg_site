from rest_framework import serializers
from .models import Project

class ProjectSerializer(serializers.ModelSerializer):
    department_code = serializers.CharField(source='department.code', read_only=True)
    
    class Meta:
        model = Project
        fields = ['id', 'title', 'slug', 'status', 'description', 'objectives', 'results',
                  'latitude', 'longitude', 'location_description', 'department', 'department_code',
                  'start_date', 'end_date', 'budget', 'is_featured', 'order', 'created_at', 'updated_at']
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']