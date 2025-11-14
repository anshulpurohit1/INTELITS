from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Ticket, TicketComment, TicketHistory, TicketAttachment

User = get_user_model()


class TicketAttachmentSerializer(serializers.ModelSerializer):
    """Serializer for ticket attachments."""
    
    uploaded_by_name = serializers.CharField(source='uploaded_by.get_full_name', read_only=True)
    
    class Meta:
        model = TicketAttachment
        fields = ['id', 'filename', 'file', 'file_size', 'content_type', 
                  'uploaded_by', 'uploaded_by_name', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_at', 'file_size', 'content_type']


class TicketCommentSerializer(serializers.ModelSerializer):
    """Serializer for ticket comments."""
    
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    author_role = serializers.CharField(source='author.role', read_only=True)
    
    class Meta:
        model = TicketComment
        fields = ['id', 'ticket', 'author', 'author_name', 'author_role',
                  'comment_text', 'is_internal', 'attachments', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate(self, attrs):
        # Only agents and above can create internal comments
        user = self.context['request'].user
        if attrs.get('is_internal') and user.role == 'END_USER':
            raise serializers.ValidationError({
                "is_internal": "End users cannot create internal comments"
            })
        return attrs


class TicketHistorySerializer(serializers.ModelSerializer):
    """Serializer for ticket history."""
    
    changed_by_name = serializers.CharField(source='changed_by.get_full_name', read_only=True)
    
    class Meta:
        model = TicketHistory
        fields = ['id', 'field_changed', 'old_value', 'new_value', 
                  'changed_by', 'changed_by_name', 'timestamp']
        read_only_fields = ['id', 'timestamp']


class TicketListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for ticket lists."""
    
    requester_name = serializers.CharField(source='requester.get_full_name', read_only=True)
    assigned_agent_name = serializers.CharField(source='assigned_agent.get_full_name', read_only=True)
    comments_count = serializers.SerializerMethodField()
    time_since_creation = serializers.SerializerMethodField()
    sla_status = serializers.SerializerMethodField()
    
    class Meta:
        model = Ticket
        fields = ['id', 'ticket_number', 'title', 'category', 'priority', 'status',
                  'location', 'requester', 'requester_name', 'assigned_agent', 
                  'assigned_agent_name', 'created_at', 'updated_at', 'comments_count',
                  'time_since_creation', 'sla_breach_time', 'is_sla_breached', 'sla_status']
    
    def get_comments_count(self, obj):
        return obj.comments.count()
    
    def get_time_since_creation(self, obj):
        from django.utils import timezone
        delta = timezone.now() - obj.created_at
        hours = delta.total_seconds() / 3600
        if hours < 1:
            return f"{int(delta.total_seconds() / 60)}m"
        elif hours < 24:
            return f"{int(hours)}h"
        else:
            return f"{int(hours / 24)}d"
    
    def get_sla_status(self, obj):
        if not obj.sla_breach_time:
            return None
        
        from django.utils import timezone
        now = timezone.now()
        
        if obj.is_sla_breached:
            return "BREACHED"
        
        time_remaining = (obj.sla_breach_time - now).total_seconds() / 3600
        if time_remaining < 1:
            return "CRITICAL"
        elif time_remaining < 2:
            return "WARNING"
        else:
            return "OK"


class TicketDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for ticket detail view."""
    
    requester_name = serializers.CharField(source='requester.get_full_name', read_only=True)
    requester_email = serializers.CharField(source='requester.email', read_only=True)
    requester_department = serializers.CharField(source='requester.department', read_only=True)
    assigned_agent_name = serializers.CharField(source='assigned_agent.get_full_name', read_only=True)
    comments = TicketCommentSerializer(many=True, read_only=True)
    file_attachments = TicketAttachmentSerializer(many=True, read_only=True)
    
    class Meta:
        model = Ticket
        fields = ['id', 'ticket_number', 'title', 'description', 'category', 
                  'priority', 'status', 'location', 'requester', 'requester_name',
                  'requester_email', 'requester_department', 'assigned_agent', 
                  'assigned_agent_name', 'created_at', 'updated_at', 'resolved_at',
                  'closed_at', 'sla_breach_time', 'is_sla_breached', 'attachments',
                  'ai_categorized', 'ai_confidence', 'comments', 'file_attachments']
        read_only_fields = ['id', 'ticket_number', 'created_at', 'updated_at', 
                           'resolved_at', 'closed_at']


class TicketCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new tickets."""
    
    # Make category and priority optional for input (AI will fill if missing)
    category = serializers.ChoiceField(
        choices=Ticket.Category.choices,
        required=False,
        allow_blank=True
    )
    priority = serializers.ChoiceField(
        choices=Ticket.Priority.choices,
        required=False,
        allow_blank=True
    )
    
    class Meta:
        model = Ticket
        fields = ['id', 'ticket_number', 'title', 'description', 'category', 'priority', 'location', 'created_at']
        read_only_fields = ['id', 'ticket_number', 'created_at']
    
    def validate(self, attrs):
        # Auto-set requester to current user
        attrs['requester'] = self.context['request'].user
        
        # If location not provided or empty, use user's location
        if not attrs.get('location'):
            attrs['location'] = self.context['request'].user.location
        
        # Remove empty string values for category/priority (let AI fill them)
        if attrs.get('category') == '':
            attrs.pop('category', None)
        if attrs.get('priority') == '':
            attrs.pop('priority', None)
        
        # If no category/priority, set defaults that AI will override
        if 'category' not in attrs or not attrs['category']:
            attrs['category'] = 'OTHER'
        if 'priority' not in attrs or not attrs['priority']:
            attrs['priority'] = 'MEDIUM'
        
        return attrs
    
    def create(self, validated_data):
        from apps.ai_service.services import GeminiAIService
        from apps.sla.models import SLAPolicy
        
        # Create ticket
        ticket = Ticket.objects.create(**validated_data)
        
        # Use AI to classify if category/priority not provided or low confidence
        if not validated_data.get('category') or not validated_data.get('priority'):
            try:
                ai_service = GeminiAIService()
                classification = ai_service.classify_ticket(
                    title=ticket.title,
                    description=ticket.description,
                    department=ticket.requester.department,
                    location=ticket.location
                )
                
                if classification.get('confidence', 0) > 0.7:
                    ticket.category = classification.get('category', ticket.category)
                    ticket.priority = classification.get('priority', ticket.priority)
                    ticket.ai_categorized = True
                    ticket.ai_confidence = classification.get('confidence')
                    ticket.save()
            except Exception as e:
                # Log error but don't fail ticket creation
                import logging
                logging.error(f"AI classification failed: {str(e)}")
        
        # Calculate SLA breach time
        try:
            sla_policy = SLAPolicy.objects.filter(
                location__in=[ticket.location, 'ALL'],
                priority_level=ticket.priority,
                is_active=True
            ).first()
            
            if sla_policy:
                ticket.sla_breach_time = ticket.calculate_sla_breach_time(sla_policy)
                ticket.save()
        except Exception as e:
            import logging
            logging.error(f"SLA calculation failed: {str(e)}")
        
        return ticket


class TicketUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating tickets."""
    
    class Meta:
        model = Ticket
        fields = ['title', 'description', 'category', 'priority', 'status', 
                  'assigned_agent', 'location']
    
    def update(self, instance, validated_data):
        # Track changes for history
        changes = []
        for field, new_value in validated_data.items():
            old_value = getattr(instance, field)
            if old_value != new_value:
                changes.append({
                    'field': field,
                    'old': str(old_value) if old_value else '',
                    'new': str(new_value) if new_value else ''
                })
        
        # Update ticket
        ticket = super().update(instance, validated_data)
        
        # Create history entries
        for change in changes:
            TicketHistory.objects.create(
                ticket=ticket,
                changed_by=self.context['request'].user,
                field_changed=change['field'],
                old_value=change['old'],
                new_value=change['new']
            )
        
        # Update timestamps based on status
        from django.utils import timezone
        if validated_data.get('status') == 'RESOLVED' and not ticket.resolved_at:
            ticket.resolved_at = timezone.now()
            ticket.save()
        elif validated_data.get('status') == 'CLOSED' and not ticket.closed_at:
            ticket.closed_at = timezone.now()
            ticket.save()
        
        return ticket


class TicketAssignSerializer(serializers.Serializer):
    """Serializer for assigning tickets to agents."""
    
    agent_id = serializers.IntegerField()
    notes = serializers.CharField(required=False, allow_blank=True)
    
    def validate_agent_id(self, value):
        try:
            agent = User.objects.get(id=value, role='AGENT', is_active=True)
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid agent ID or agent not active")
        return value


class BulkAssignSerializer(serializers.Serializer):
    """Serializer for bulk ticket assignment."""
    
    ticket_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1
    )
    agent_id = serializers.IntegerField()
    
    def validate_agent_id(self, value):
        try:
            agent = User.objects.get(id=value, role='AGENT', is_active=True)
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid agent ID or agent not active")
        return value
