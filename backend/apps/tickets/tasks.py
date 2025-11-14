from celery import shared_task
from django.utils import timezone
from django.db import models
from datetime import timedelta
from .models import Ticket
from apps.sla.models import SLABreach
import logging

logger = logging.getLogger(__name__)


@shared_task
def check_sla_breaches():
    """
    Check for SLA breaches and send alerts.
    Runs every 5 minutes via Celery beat.
    """
    now = timezone.now()
    
    # Find tickets approaching SLA breach (within 2 hours)
    warning_time = now + timedelta(hours=2)
    tickets_at_risk = Ticket.objects.filter(
        status__in=['NEW', 'OPEN', 'IN_PROGRESS'],
        sla_breach_time__isnull=False,
        sla_breach_time__lte=warning_time,
        is_sla_breached=False
    )
    
    for ticket in tickets_at_risk:
        time_remaining = (ticket.sla_breach_time - now).total_seconds() / 3600
        
        if time_remaining <= 0:
            # SLA breached
            ticket.is_sla_breached = True
            ticket.save()
            
            # Create breach record
            SLABreach.objects.get_or_create(
                ticket=ticket,
                breach_type='RESOLUTION',
                defaults={
                    'expected_time': ticket.sla_breach_time,
                    'actual_time': now
                }
            )
            
            logger.warning(f"SLA BREACH: Ticket {ticket.ticket_number}")
            
            # TODO: Send notifications to managers
            # send_sla_breach_notification(ticket)
        
        elif time_remaining <= 1:
            logger.warning(f"SLA WARNING: Ticket {ticket.ticket_number} - {time_remaining:.1f}h remaining")
            # TODO: Send warning notification
            # send_sla_warning_notification(ticket, time_remaining)
    
    logger.info(f"SLA check completed. {tickets_at_risk.count()} tickets checked.")


@shared_task
def send_ticket_notifications(ticket_id, event_type):
    """
    Send email notifications for ticket events.
    """
    try:
        ticket = Ticket.objects.get(id=ticket_id)
        
        # TODO: Implement email notification logic
        # This would send emails based on event_type:
        # - ticket_created
        # - ticket_assigned
        # - ticket_commented
        # - ticket_resolved
        # - ticket_closed
        
        logger.info(f"Notification sent for ticket {ticket.ticket_number}: {event_type}")
        
    except Ticket.DoesNotExist:
        logger.error(f"Ticket {ticket_id} not found for notification")


@shared_task
def auto_assign_tickets():
    """
    Automatically assign unassigned tickets to available agents.
    """
    from django.contrib.auth import get_user_model
    from apps.shifts.models import AgentAvailability
    
    User = get_user_model()
    
    # Get unassigned tickets
    unassigned_tickets = Ticket.objects.filter(
        assigned_agent__isnull=True,
        status='NEW'
    ).order_by('priority', 'created_at')[:50]
    
    for ticket in unassigned_tickets:
        # Find available agents in the same location
        available_agents = AgentAvailability.objects.filter(
            agent__location=ticket.location,
            agent__is_active=True,
            status='AVAILABLE'
        ).filter(
            current_workload__lt=models.F('max_workload')
        ).order_by('current_workload')
        
        if available_agents.exists():
            agent = available_agents.first().agent
            ticket.assigned_agent = agent
            ticket.status = 'OPEN'
            ticket.save()
            
            # Update agent workload
            availability = available_agents.first()
            availability.current_workload += 1
            availability.save()
            
            logger.info(f"Auto-assigned ticket {ticket.ticket_number} to {agent.username}")
    
    logger.info(f"Auto-assignment completed. Processed {unassigned_tickets.count()} tickets.")
