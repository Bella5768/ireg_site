from rest_framework import serializers
from .models import Partner, Convention

class PartnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Partner
        fields = ['id', 'name', 'slug', 'category', 'logo', 'website', 'description',
                  'country', 'is_active', 'order', 'created_at', 'updated_at']
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']

class ConventionSerializer(serializers.ModelSerializer):
    partner_name = serializers.CharField(source='partner.name', read_only=True)
    
    class Meta:
        model = Convention
        fields = ['id', 'partner', 'partner_name', 'title', 'reference', 'signed_at',
                  'expires_at', 'pdf', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']