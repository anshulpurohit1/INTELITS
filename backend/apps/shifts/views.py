"""
Shifts Views
"""

from rest_framework import viewsets, permissions
from django.utils import timezone
from .models import AgentShift
from .serializers import AgentShiftSerializer


class AgentShiftViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing Agent Shifts.
    Managers and Admins can manage shifts.
    """
    queryset = AgentShift.objects.all()
    serializer_class = AgentShiftSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        queryset = AgentShift.objects.all()
        
        # Filter by agent if specified
        agent_id = self.request.query_params.get('agent', None)
        if agent_id:
            queryset = queryset.filter(agent_id=agent_id)
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)
        
        if start_date:
            queryset = queryset.filter(shift_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(shift_date__lte=end_date)
        
        return queryset.select_related('agent').order_by('-shift_date')
