from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q, Count
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from .models import Ticket, TicketComment, TicketHistory
from .serializers import (
    TicketListSerializer, TicketDetailSerializer, TicketCreateSerializer,
    TicketUpdateSerializer, TicketCommentSerializer, TicketHistorySerializer,
    TicketAssignSerializer, BulkAssignSerializer
)
from apps.users.permissions import IsAgentOrAbove
from apps.ai_service.services import GeminiAIService
import logging

logger = logging.getLogger(__name__)


class TicketViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Ticket CRUD operations and actions.
    """
    queryset = Ticket.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'priority', 'category', 'location', 'assigned_agent']
    search_fields = ['ticket_number', 'title', 'description']
    ordering_fields = ['created_at', 'updated_at', 'priority', 'sla_breach_time']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return TicketListSerializer
        elif self.action == 'create':
            return TicketCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return TicketUpdateSerializer
        return TicketDetailSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = Ticket.objects.select_related('requester', 'assigned_agent').prefetch_related('comments')
        
        # Filter based on role
        if user.role == 'END_USER':
            # End users see only their own tickets
            queryset = queryset.filter(requester=user)
        elif user.role == 'AGENT':
            # Agents see tickets in their location or assigned to them
            queryset = queryset.filter(
                Q(location=user.location) | Q(assigned_agent=user)
            )
        elif user.role == 'MANAGER':
            # Managers see all tickets in their location
            queryset = queryset.filter(location=user.location)
        # Admins see all tickets (no filter)
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save()
    
    def create(self, request, *args, **kwargs):
        logger.info(f"Ticket creation request data: {request.data}")
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            logger.error(f"Ticket creation validation failed: {serializer.errors}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAgentOrAbove])
    def assign(self, request, pk=None):
        """Assign ticket to an agent."""
        ticket = self.get_object()
        serializer = TicketAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        agent = User.objects.get(id=serializer.validated_data['agent_id'])
        old_agent = ticket.assigned_agent
        
        ticket.assigned_agent = agent
        if ticket.status == 'NEW':
            ticket.status = 'OPEN'
        ticket.save()
        
        # Create history entry
        TicketHistory.objects.create(
            ticket=ticket,
            changed_by=request.user,
            field_changed='assigned_agent',
            old_value=old_agent.username if old_agent else 'Unassigned',
            new_value=agent.username
        )
        
        # Create comment if notes provided
        if serializer.validated_data.get('notes'):
            TicketComment.objects.create(
                ticket=ticket,
                author=request.user,
                comment_text=serializer.validated_data['notes'],
                is_internal=True
            )
        
        return Response({'message': 'Ticket assigned successfully'}, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAgentOrAbove])
    def bulk_assign(self, request):
        """Bulk assign tickets to an agent."""
        serializer = BulkAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        agent = User.objects.get(id=serializer.validated_data['agent_id'])
        ticket_ids = serializer.validated_data['ticket_ids']
        
        tickets = Ticket.objects.filter(id__in=ticket_ids)
        updated_count = tickets.update(assigned_agent=agent, status='OPEN')
        
        return Response({
            'message': f'{updated_count} tickets assigned successfully',
            'updated_count': updated_count
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'])
    def comments(self, request, pk=None):
        """Add comment to ticket."""
        ticket = self.get_object()
        serializer = TicketCommentSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save(ticket=ticket, author=request.user)
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        """Get ticket history."""
        ticket = self.get_object()
        history = ticket.history.all()
        serializer = TicketHistorySerializer(history, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAgentOrAbove])
    def escalate(self, request, pk=None):
        """Escalate ticket priority."""
        ticket = self.get_object()
        reason = request.data.get('reason', 'No reason provided')
        
        priority_order = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
        current_index = priority_order.index(ticket.priority)
        
        if current_index < len(priority_order) - 1:
            old_priority = ticket.priority
            ticket.priority = priority_order[current_index + 1]
            ticket.save()
            
            # Create history entry
            TicketHistory.objects.create(
                ticket=ticket,
                changed_by=request.user,
                field_changed='priority',
                old_value=old_priority,
                new_value=ticket.priority
            )
            
            # Add comment
            TicketComment.objects.create(
                ticket=ticket,
                author=request.user,
                comment_text=f"Ticket escalated from {old_priority} to {ticket.priority}. Reason: {reason}",
                is_internal=True
            )
            
            return Response({'message': 'Ticket escalated successfully'}, status=status.HTTP_200_OK)
        else:
            return Response(
                {'message': 'Ticket is already at highest priority'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'], permission_classes=[IsAgentOrAbove])
    def ai_suggest(self, request, pk=None):
        """Get AI-powered suggestions for ticket resolution."""
        ticket = self.get_object()
        
        try:
            ai_service = GeminiAIService()
            
            # Get auto-response suggestion
            auto_response = ai_service.generate_auto_response(ticket)
            
            # Get resolution steps
            resolution_steps = ai_service.suggest_resolution(ticket)
            
            # Check if should escalate
            escalation = ai_service.should_escalate(ticket)
            
            return Response({
                'auto_response': auto_response,
                'resolution_steps': resolution_steps,
                'escalation': escalation
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response(
                {'error': f'AI suggestion failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def my_tickets(self, request):
        """Get current user's tickets."""
        user = request.user
        
        if user.role == 'AGENT':
            tickets = self.get_queryset().filter(assigned_agent=user)
        else:
            tickets = self.get_queryset().filter(requester=user)
        
        serializer = self.get_serializer(tickets, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAgentOrAbove])
    def queue(self, request):
        """Get unassigned tickets queue."""
        location = request.query_params.get('location', request.user.location)
        
        tickets = Ticket.objects.filter(
            location=location,
            assigned_agent__isnull=True,
            status='NEW'
        ).order_by('-priority', 'created_at')
        
        serializer = TicketListSerializer(tickets, many=True)
        return Response(serializer.data)


class TicketCommentViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for ticket comments (read-only, creation handled via TicketViewSet)."""
    
    queryset = TicketComment.objects.all()
    serializer_class = TicketCommentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        queryset = TicketComment.objects.select_related('ticket', 'author')
        
        # End users can't see internal comments
        if user.role == 'END_USER':
            queryset = queryset.filter(is_internal=False)
        
        return queryset
