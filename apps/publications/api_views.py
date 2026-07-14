from rest_framework import viewsets
from .models import Publication
from .serializers import PublicationSerializer

class PublicationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Publication.objects.filter(status='published')
    serializer_class = PublicationSerializer
    lookup_field = 'slug'