from rest_framework import viewsets
from .models import Partner, Convention
from .serializers import PartnerSerializer, ConventionSerializer

class PartnerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Partner.objects.filter(is_active=True)
    serializer_class = PartnerSerializer
    lookup_field = 'slug'

class ConventionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Convention.objects.all()
    serializer_class = ConventionSerializer