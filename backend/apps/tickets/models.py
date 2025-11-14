from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import datetime, timedelta
import uuid


class Ticket(models.Model):
    """
    Main Ticket model for IT support requests.
    """
    
    class Category(models.TextChoices):
        HARDWARE = 'HARDWARE', 'Hardware'
        SOFTWARE = 'SOFTWARE', 'Software'
        NETWORK = 'NETWORK', 'Network'
        ACCESS = 'ACCESS', 'Access'
        EMAIL = 'EMAIL', 'Email'
        OTHER = 'OTHER', 'Other'
    
    class Priority(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        CRITICAL = 'CRITICAL', 'Critical'
    
    class Status(models.TextChoices):
        NEW = 'NEW', 'New'
        OPEN = 'OPEN', 'Open'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        PENDING = 'PENDING', 'Pending'
        RESOLVED = 'RESOLVED', 'Resolved'
        CLOSED = 'CLOSED', 'Closed'
    
    class Location(models.TextChoices):
        CTP = 'CTP', 'CTP'
        MOHALI = 'MOHALI', 'Mohali'
    
    # Auto-generated ticket number
    ticket_number = models.CharField(max_length=50, unique=True, editable=False, db_index=True)
    
    title = models.CharField(max_length=255)
    description = models.TextField()
    
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        db_index=True
    )
    
    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM,
        db_index=True
    )
    
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        db_index=True
    )
    
    location = models.CharField(
        max_length=20,
        choices=Location.choices,
        db_index=True
    )
    
    # Relationships
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='requested_tickets'
    )
    
    assigned_agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tickets'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    
    # SLA
    sla_breach_time = models.DateTimeField(null=True, blank=True, db_index=True)
    is_sla_breached = models.BooleanField(default=False)
    
    # Attachments stored as JSONField
    attachments = models.JSONField(default=list, blank=True)
    
    # AI assistance
    ai_categorized = models.BooleanField(default=False)
    ai_confidence = models.FloatField(null=True, blank=True)
    
    class Meta:
        db_table = 'tickets'
        verbose_name = 'Ticket'
        verbose_name_plural = 'Tickets'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'location']),
            models.Index(fields=['assigned_agent', 'status']),
            models.Index(fields=['priority', 'status']),
            models.Index(fields=['created_at', 'status']),
            models.Index(fields=['-sla_breach_time']),
        ]
    
    def __str__(self):
        return f"{self.ticket_number} - {self.title}"
    
    def save(self, *args, **kwargs):
        if not self.ticket_number:
            self.ticket_number = self.generate_ticket_number()
        super().save(*args, **kwargs)
    
    def generate_ticket_number(self):
        """Generate unique ticket number in format TKT-YYYY-MM-XXXXX"""
        now = timezone.now()
        prefix = f"TKT-{now.year}-{now.month:02d}"
        
        # Get the latest ticket for this month
        latest_ticket = Ticket.objects.filter(
            ticket_number__startswith=prefix
        ).order_by('-ticket_number').first()
        
        if latest_ticket:
            last_number = int(latest_ticket.ticket_number.split('-')[-1])
            new_number = last_number + 1
        else:
            new_number = 1
        
        return f"{prefix}-{new_number:05d}"
    
    def calculate_sla_breach_time(self, sla_policy):
        """Calculate SLA breach time based on policy."""
        if not sla_policy:
            return None
        
        resolution_minutes = sla_policy.resolution_time_minutes
        
        if sla_policy.business_hours_only:
            # Calculate based on business hours
            breach_time = self.add_business_hours(self.created_at, resolution_minutes)
        else:
            # Calculate based on calendar time
            breach_time = self.created_at + timedelta(minutes=resolution_minutes)
        
        return breach_time
    
    def add_business_hours(self, start_time, minutes):
        """Add business hours to start time."""
        from django.conf import settings
        
        business_start = settings.BUSINESS_HOURS_START
        business_end = settings.BUSINESS_HOURS_END
        hours_per_day = business_end - business_start
        
        current_time = start_time
        remaining_minutes = minutes
        
        while remaining_minutes > 0:
            if current_time.hour < business_start:
                current_time = current_time.replace(hour=business_start, minute=0)
            
            if current_time.hour >= business_end:
                current_time = current_time.replace(hour=business_start, minute=0)
                current_time += timedelta(days=1)
                continue
            
            minutes_until_end = (business_end - current_time.hour) * 60 - current_time.minute
            
            if remaining_minutes <= minutes_until_end:
                current_time += timedelta(minutes=remaining_minutes)
                remaining_minutes = 0
            else:
                remaining_minutes -= minutes_until_end
                current_time = current_time.replace(hour=business_start, minute=0)
                current_time += timedelta(days=1)
        
        return current_time


class TicketComment(models.Model):
    """
    Comments on tickets - can be internal (agent notes) or external (user-visible).
    """
    
    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ticket_comments'
    )
    
    comment_text = models.TextField()
    
    is_internal = models.BooleanField(
        default=False,
        help_text="Internal notes only visible to agents"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Attachments for comments
    attachments = models.JSONField(default=list, blank=True)
    
    class Meta:
        db_table = 'ticket_comments'
        verbose_name = 'Ticket Comment'
        verbose_name_plural = 'Ticket Comments'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['ticket', 'created_at']),
        ]
    
    def __str__(self):
        return f"Comment on {self.ticket.ticket_number} by {self.author.username}"


class TicketHistory(models.Model):
    """
    Track all changes made to tickets for audit trail.
    """
    
    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name='history'
    )
    
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='ticket_changes'
    )
    
    field_changed = models.CharField(max_length=100)
    old_value = models.TextField(blank=True)
    new_value = models.TextField(blank=True)
    
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'ticket_history'
        verbose_name = 'Ticket History'
        verbose_name_plural = 'Ticket Histories'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['ticket', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.ticket.ticket_number} - {self.field_changed} changed at {self.timestamp}"


class TicketAttachment(models.Model):
    """
    File attachments for tickets.
    """
    
    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name='file_attachments'
    )
    
    file = models.FileField(upload_to='ticket_attachments/%Y/%m/%d/')
    filename = models.CharField(max_length=255)
    file_size = models.IntegerField()  # Size in bytes
    content_type = models.CharField(max_length=100)
    
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'ticket_attachments'
        verbose_name = 'Ticket Attachment'
        verbose_name_plural = 'Ticket Attachments'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.filename} on {self.ticket.ticket_number}"
