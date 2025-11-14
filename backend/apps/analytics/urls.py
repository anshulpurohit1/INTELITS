"""
Analytics URLs
"""

from django.urls import path
from .views import TicketStatsView, AgentPerformanceView, SLAComplianceView, TicketVolumeView

urlpatterns = [
    path('stats/', TicketStatsView.as_view(), name='ticket-stats'),
    path('ticket-stats/', TicketStatsView.as_view(), name='ticket-stats-alt'),  # Alias
    path('agent-performance/', AgentPerformanceView.as_view(), name='agent-performance'),
    path('sla-compliance/', SLAComplianceView.as_view(), name='sla-compliance'),
    path('ticket-volume/', TicketVolumeView.as_view(), name='ticket-volume'),
]
