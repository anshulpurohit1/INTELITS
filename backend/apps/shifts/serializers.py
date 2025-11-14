"""
Shifts Serializers
"""

from rest_framework import serializers
from .models import AgentShift
from apps.users.serializers import UserSerializer


class AgentShiftSerializer(serializers.ModelSerializer):
    """Serializer for Agent Shift"""
    agent_name = serializers.CharField(source='agent.get_full_name', read_only=True)
    
    class Meta:
        model = AgentShift
        fields = [
            'id',
            'agent',
            'agent_name',
            'shift_date',
            'start_time',
            'end_time',
            'is_available',
            'notes',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
