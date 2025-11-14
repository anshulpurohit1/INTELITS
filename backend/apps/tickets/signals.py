from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.conf import settings
from .models import Ticket, TicketComment
from apps.ai_service.services import GeminiAIService
from .email_service import EmailService
import logging

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Ticket)
def ticket_created_handler(sender, instance, created, **kwargs):
    """
    Handler for ticket creation.
    Triggers AI classification and auto-assignment.
    """
    if created:
        logger.info(f"New ticket created: {instance.ticket_number}")
        
        # Send email notification to agents
        if settings.ENABLE_EMAIL_NOTIFICATIONS:
            try:
                # Get agents from same location
                from apps.users.models import User
                agents = User.objects.filter(
                    role='AGENT',
                    location=instance.location,
                    is_active=True
                )
                agent_emails = [agent.email for agent in agents if agent.email]
                
                if agent_emails:
                    EmailService.send_ticket_created_notification(instance, agent_emails)
                    logger.info(f"Email notification sent for ticket {instance.ticket_number}")
            except Exception as e:
                logger.error(f"Failed to send email notification: {str(e)}")
        
        # Trigger AI auto-response if applicable
        try:
            ai_service = GeminiAIService()
            auto_response = ai_service.generate_auto_response(instance)
            
            if auto_response.get('should_send') and auto_response.get('confidence', 0) >= 0.85:
                # Add AI response as comment
                TicketComment.objects.create(
                    ticket=instance,
                    author=instance.requester,  # System comment
                    comment_text=f"[Automated Response]\n\n{auto_response['response']}",
                    is_internal=False
                )
                
                # Update ticket status
                instance.status = 'PENDING'
                instance.save(update_fields=['status'])
                
                logger.info(f"Auto-response sent for ticket {instance.ticket_number}")
        except Exception as e:
            logger.error(f"Error in auto-response: {str(e)}")


@receiver(post_save, sender=TicketComment)
def comment_added_handler(sender, instance, created, **kwargs):
    """
    Handler for new comments.
    Send notifications to relevant parties.
    """
    if created:
        logger.info(f"New comment added to ticket {instance.ticket.ticket_number}")
        # TODO: Implement notification logic
        # This can trigger email notifications, WebSocket events, etc.
