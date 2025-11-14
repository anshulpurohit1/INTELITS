"""
Email Notification Service
"""

from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from typing import List, Optional


class EmailService:
    """
    Service for sending email notifications
    """
    
    @staticmethod
    def send_ticket_created_notification(ticket, to_emails: List[str]):
        """
        Send notification when a new ticket is created
        """
        subject = f'New Ticket Created: {ticket.ticket_number}'
        
        context = {
            'ticket': ticket,
            'ticket_url': f'{settings.FRONTEND_URL}/tickets/{ticket.id}',
        }
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px;">
                <h2 style="color: #4F46E5;">New Support Ticket Created</h2>
                
                <div style="background: #F3F4F6; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p style="margin: 5px 0;"><strong>Ticket #:</strong> {ticket.ticket_number}</p>
                    <p style="margin: 5px 0;"><strong>Title:</strong> {ticket.title}</p>
                    <p style="margin: 5px 0;"><strong>Priority:</strong> <span style="color: {'#EF4444' if ticket.priority == 'CRITICAL' else '#F97316' if ticket.priority == 'HIGH' else '#EAB308' if ticket.priority == 'MEDIUM' else '#10B981'};">{ticket.priority}</span></p>
                    <p style="margin: 5px 0;"><strong>Category:</strong> {ticket.category}</p>
                    <p style="margin: 5px 0;"><strong>Requester:</strong> {ticket.requester.get_full_name()}</p>
                </div>
                
                <div style="margin: 20px 0;">
                    <h3>Description:</h3>
                    <p>{ticket.description}</p>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{settings.FRONTEND_URL}/tickets/{ticket.id}" 
                       style="background: #4F46E5; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        View Ticket
                    </a>
                </div>
                
                <p style="color: #6B7280; font-size: 12px; margin-top: 30px;">
                    This is an automated notification from IT Support System.
                </p>
            </div>
        </body>
        </html>
        """
        
        plain_content = f"""
        New Support Ticket Created
        
        Ticket #: {ticket.ticket_number}
        Title: {ticket.title}
        Priority: {ticket.priority}
        Category: {ticket.category}
        Requester: {ticket.requester.get_full_name()}
        
        Description:
        {ticket.description}
        
        View ticket: {settings.FRONTEND_URL}/tickets/{ticket.id}
        
        This is an automated notification from IT Support System.
        """
        
        try:
            msg = EmailMultiAlternatives(subject, plain_content, settings.DEFAULT_FROM_EMAIL, to_emails)
            msg.attach_alternative(html_content, "text/html")
            msg.send()
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
    
    @staticmethod
    def send_ticket_assigned_notification(ticket, agent):
        """
        Send notification when a ticket is assigned to an agent
        """
        subject = f'Ticket Assigned: {ticket.ticket_number}'
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px;">
                <h2 style="color: #4F46E5;">Ticket Assigned to You</h2>
                
                <p>Hi {agent.get_full_name()},</p>
                <p>A ticket has been assigned to you.</p>
                
                <div style="background: #F3F4F6; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p style="margin: 5px 0;"><strong>Ticket #:</strong> {ticket.ticket_number}</p>
                    <p style="margin: 5px 0;"><strong>Title:</strong> {ticket.title}</p>
                    <p style="margin: 5px 0;"><strong>Priority:</strong> <span style="color: {'#EF4444' if ticket.priority == 'CRITICAL' else '#F97316' if ticket.priority == 'HIGH' else '#EAB308' if ticket.priority == 'MEDIUM' else '#10B981'};">{ticket.priority}</span></p>
                    <p style="margin: 5px 0;"><strong>Category:</strong> {ticket.category}</p>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{settings.FRONTEND_URL}/tickets/{ticket.id}" 
                       style="background: #4F46E5; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        View Ticket
                    </a>
                </div>
                
                <p style="color: #6B7280; font-size: 12px; margin-top: 30px;">
                    This is an automated notification from IT Support System.
                </p>
            </div>
        </body>
        </html>
        """
        
        plain_content = f"""
        Ticket Assigned to You
        
        Hi {agent.get_full_name()},
        
        A ticket has been assigned to you.
        
        Ticket #: {ticket.ticket_number}
        Title: {ticket.title}
        Priority: {ticket.priority}
        Category: {ticket.category}
        
        View ticket: {settings.FRONTEND_URL}/tickets/{ticket.id}
        
        This is an automated notification from IT Support System.
        """
        
        try:
            msg = EmailMultiAlternatives(subject, plain_content, settings.DEFAULT_FROM_EMAIL, [agent.email])
            msg.attach_alternative(html_content, "text/html")
            msg.send()
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
    
    @staticmethod
    def send_sla_breach_warning(ticket, to_emails: List[str]):
        """
        Send warning when a ticket is approaching SLA breach
        """
        subject = f'SLA WARNING: {ticket.ticket_number}'
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #DC2626; border-radius: 8px; background: #FEF2F2;">
                <h2 style="color: #DC2626;">⚠️ SLA Breach Warning</h2>
                
                <p style="color: #991B1B; font-weight: bold;">This ticket is approaching SLA breach!</p>
                
                <div style="background: white; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #DC2626;">
                    <p style="margin: 5px 0;"><strong>Ticket #:</strong> {ticket.ticket_number}</p>
                    <p style="margin: 5px 0;"><strong>Title:</strong> {ticket.title}</p>
                    <p style="margin: 5px 0;"><strong>Priority:</strong> {ticket.priority}</p>
                    <p style="margin: 5px 0;"><strong>Assigned To:</strong> {ticket.assigned_to.get_full_name() if ticket.assigned_to else 'Unassigned'}</p>
                    {f'<p style="margin: 5px 0;"><strong>SLA Breach Time:</strong> {ticket.sla_breach_time}</p>' if ticket.sla_breach_time else ''}
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{settings.FRONTEND_URL}/tickets/{ticket.id}" 
                       style="background: #DC2626; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        Take Action Now
                    </a>
                </div>
                
                <p style="color: #6B7280; font-size: 12px; margin-top: 30px;">
                    This is an automated SLA alert from IT Support System.
                </p>
            </div>
        </body>
        </html>
        """
        
        plain_content = f"""
        ⚠️ SLA BREACH WARNING
        
        This ticket is approaching SLA breach!
        
        Ticket #: {ticket.ticket_number}
        Title: {ticket.title}
        Priority: {ticket.priority}
        Assigned To: {ticket.assigned_to.get_full_name() if ticket.assigned_to else 'Unassigned'}
        
        Take action immediately: {settings.FRONTEND_URL}/tickets/{ticket.id}
        
        This is an automated SLA alert from IT Support System.
        """
        
        try:
            msg = EmailMultiAlternatives(subject, plain_content, settings.DEFAULT_FROM_EMAIL, to_emails)
            msg.attach_alternative(html_content, "text/html")
            msg.send()
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
    
    @staticmethod
    def send_ticket_resolved_notification(ticket):
        """
        Send notification when a ticket is resolved
        """
        subject = f'Ticket Resolved: {ticket.ticket_number}'
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #10B981; border-radius: 8px; background: #ECFDF5;">
                <h2 style="color: #10B981;">✅ Ticket Resolved</h2>
                
                <p>Hi {ticket.requester.get_full_name()},</p>
                <p>Your support ticket has been resolved.</p>
                
                <div style="background: white; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p style="margin: 5px 0;"><strong>Ticket #:</strong> {ticket.ticket_number}</p>
                    <p style="margin: 5px 0;"><strong>Title:</strong> {ticket.title}</p>
                    <p style="margin: 5px 0;"><strong>Resolved By:</strong> {ticket.assigned_to.get_full_name() if ticket.assigned_to else 'Support Team'}</p>
                </div>
                
                <p>If your issue is not fully resolved, please reopen the ticket or create a new one.</p>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{settings.FRONTEND_URL}/tickets/{ticket.id}" 
                       style="background: #10B981; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        View Resolution
                    </a>
                </div>
                
                <p style="color: #6B7280; font-size: 12px; margin-top: 30px;">
                    This is an automated notification from IT Support System.
                </p>
            </div>
        </body>
        </html>
        """
        
        plain_content = f"""
        ✅ Ticket Resolved
        
        Hi {ticket.requester.get_full_name()},
        
        Your support ticket has been resolved.
        
        Ticket #: {ticket.ticket_number}
        Title: {ticket.title}
        Resolved By: {ticket.assigned_to.get_full_name() if ticket.assigned_to else 'Support Team'}
        
        If your issue is not fully resolved, please reopen the ticket or create a new one.
        
        View resolution: {settings.FRONTEND_URL}/tickets/{ticket.id}
        
        This is an automated notification from IT Support System.
        """
        
        try:
            msg = EmailMultiAlternatives(subject, plain_content, settings.DEFAULT_FROM_EMAIL, [ticket.requester.email])
            msg.attach_alternative(html_content, "text/html")
            msg.send()
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
