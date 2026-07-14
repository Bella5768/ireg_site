from rest_framework import viewsets
from .models import Department, Laboratory
from .serializers import DepartmentSerializer, LaboratorySerializer

class DepartmentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Department.objects.filter(is_active=True)
    serializer_class = DepartmentSerializer
    lookup_field = 'slug'

class LaboratoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Laboratory.objects.filter(is_active=True)
    serializer_class = LaboratorySerializer
    lookup_field = 'slug'