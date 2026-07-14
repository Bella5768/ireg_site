from rest_framework import serializers
from .models import Event

class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ['id', 'title', 'slug', 'event_type', 'description', 'location',
                  'start_at', 'end_at', 'is_all_day', 'registration_url', 'max_participants',
                  'is_registration_open', 'image', 'is_published', 'order', 'created_at', 'updated_at']
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']