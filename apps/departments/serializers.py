"""Serializers DRF pour departments et laboratories."""
from rest_framework import serializers

from .models import Department, Laboratory


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ["id", "code", "name", "domain", "description", "is_active", "order"]
        read_only_fields = ["id"]


class LaboratorySerializer(serializers.ModelSerializer):
    department_code = serializers.CharField(source="department.code", read_only=True)

    class Meta:
        model = Laboratory
        fields = ["id", "code", "name", "description", "department", "department_code", "is_active", "order"]
        read_only_fields = ["id"]
