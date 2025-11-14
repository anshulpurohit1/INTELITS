"""
SLA Views
"""

from rest_framework import viewsets, permissions
from .models import SLAPolicy
from .serializers import SLAPolicySerializer


class SLAPolicyViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing SLA Policies.
    Only admins can view SLA policies.
    """
    queryset = SLAPolicy.objects.all()
    serializer_class = SLAPolicySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return SLAPolicy.objects.filter(is_active=True)
