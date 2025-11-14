"""
SLA Serializers
"""

from rest_framework import serializers
from .models import SLAPolicy


class SLAPolicySerializer(serializers.ModelSerializer):
    """Serializer for SLA Policy"""
    
    class Meta:
        model = SLAPolicy
        fields = [
            'id',
            'name',
            'description',
            'priority',
            'response_time_hours',
            'resolution_time_hours',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
