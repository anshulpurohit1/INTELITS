"""
Analytics Views
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Q, Avg, F, ExpressionWrapper, DurationField
from django.utils import timezone
from datetime import timedelta, datetime
from apps.tickets.models import Ticket, TicketHistory
from apps.users.models import User
from collections import defaultdict


class TicketStatsView(APIView):
    """
    Get overall ticket statistics
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # Get date range from query params (default: last 30 days)
        days = int(request.query_params.get('days', 30))
        start_date = timezone.now() - timedelta(days=days)
        
        tickets = Ticket.objects.filter(created_at__gte=start_date)
        
        # Calculate stats
        total = tickets.count()
        
        stats = {
            'total': total,
            'open': tickets.filter(status='OPEN').count(),
            'in_progress': tickets.filter(status='IN_PROGRESS').count(),
            'resolved': tickets.filter(status='RESOLVED').count(),
            'closed': tickets.filter(status='CLOSED').count(),
            'new': tickets.filter(status='NEW').count(),
            'by_priority': {
                'low': tickets.filter(priority='LOW').count(),
                'medium': tickets.filter(priority='MEDIUM').count(),
                'high': tickets.filter(priority='HIGH').count(),
                'critical': tickets.filter(priority='CRITICAL').count(),
            },
            'by_category': list(
                tickets.values('category').annotate(count=Count('id')).order_by('-count')
            ),
            'sla_breached': tickets.filter(sla_breached=True).count(),
            'avg_resolution_hours': self._calculate_avg_resolution_time(tickets),
        }
        
        return Response(stats)
    
    def _calculate_avg_resolution_time(self, tickets):
        """Calculate average resolution time in hours"""
        resolved = tickets.filter(status__in=['RESOLVED', 'CLOSED'], resolution_time__isnull=False)
        if resolved.count() == 0:
            return None
        
        avg_minutes = resolved.aggregate(avg=Avg('resolution_time'))['avg']
        return round(avg_minutes / 60, 2) if avg_minutes else None


class AgentPerformanceView(APIView):
    """
    Get agent performance metrics
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        days = int(request.query_params.get('days', 30))
        start_date = timezone.now() - timedelta(days=days)
        
        agents = User.objects.filter(role='AGENT')
        performance = []
        
        for agent in agents:
            tickets = Ticket.objects.filter(
                assigned_to=agent,
                created_at__gte=start_date
            )
            
            resolved_tickets = tickets.filter(status__in=['RESOLVED', 'CLOSED'])
            
            total_assigned = tickets.count()
            resolved_count = resolved_tickets.count()
            
            # Calculate average resolution time from tickets with resolution_time field
            avg_resolution = None
            if resolved_count > 0:
                avg_minutes = resolved_tickets.aggregate(avg=Avg('resolution_time'))['avg']
                avg_resolution = round(avg_minutes / 60, 2) if avg_minutes else None
            
            performance.append({
                'agent_id': agent.id,
                'agent_name': agent.get_full_name(),
                'total_assigned': total_assigned,
                'resolved': resolved_count,
                'pending': tickets.filter(status__in=['OPEN', 'IN_PROGRESS', 'NEW']).count(),
                'avg_resolution_time': avg_resolution,
                'resolution_rate': round((resolved_count / total_assigned * 100), 2) if total_assigned > 0 else 0,
            })
        
        return Response(performance)


class SLAComplianceView(APIView):
    """
    Get SLA compliance metrics
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        days = int(request.query_params.get('days', 30))
        start_date = timezone.now() - timedelta(days=days)
        
        tickets = Ticket.objects.filter(created_at__gte=start_date)
        
        compliance = {
            'total': tickets.count(),
            'breached': tickets.filter(sla_breached=True).count(),
            'at_risk': 0,  # TODO: Calculate tickets near SLA breach
            'compliance_rate': 0,
        }
        
        if compliance['total'] > 0:
            compliance['compliance_rate'] = round(
                ((compliance['total'] - compliance['breached']) / compliance['total']) * 100,
                2
            )
        
        return Response(compliance)


class TicketVolumeView(APIView):
    """
    Get ticket volume trends over time
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        days = int(request.query_params.get('days', 30))
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        # Group tickets by date
        volume_data = []
        current_date = start_date.date()
        
        while current_date <= end_date.date():
            next_date = current_date + timedelta(days=1)
            
            # Count tickets created on this day
            count = Ticket.objects.filter(
                created_at__date=current_date
            ).count()
            
            volume_data.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'tickets': count,
            })
            
            current_date = next_date
        
        return Response(volume_data)
