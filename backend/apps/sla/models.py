from django.db import models
from django.conf import settings


class SLAPolicy(models.Model):
    """
    Service Level Agreement policies for different ticket types.
    """
    
    class Priority(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        CRITICAL = 'CRITICAL', 'Critical'
    
    class Location(models.TextChoices):
        CTP = 'CTP', 'CTP'
        MOHALI = 'MOHALI', 'Mohali'
        ALL = 'ALL', 'All Locations'
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    location = models.CharField(
        max_length=20,
        choices=Location.choices,
        default=Location.ALL
    )
    
    priority_level = models.CharField(
        max_length=20,
        choices=Priority.choices
    )
    
    # Time in minutes
    response_time_minutes = models.IntegerField(
        help_text="Time to first response in minutes"
    )
    resolution_time_minutes = models.IntegerField(
        help_text="Time to resolution in minutes"
    )
    
    business_hours_only = models.BooleanField(
        default=True,
        help_text="Calculate SLA based on business hours only"
    )
    
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'sla_policies'
        verbose_name = 'SLA Policy'
        verbose_name_plural = 'SLA Policies'
        ordering = ['priority_level', 'location']
        unique_together = ['location', 'priority_level']
        indexes = [
            models.Index(fields=['location', 'priority_level', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.priority_level} ({self.location})"


class SLABreach(models.Model):
    """
    Track SLA breaches for reporting and analytics.
    """
    
    ticket = models.ForeignKey(
        'tickets.Ticket',
        on_delete=models.CASCADE,
        related_name='sla_breaches'
    )
    
    sla_policy = models.ForeignKey(
        SLAPolicy,
        on_delete=models.SET_NULL,
        null=True
    )
    
    breach_type = models.CharField(
        max_length=20,
        choices=[
            ('RESPONSE', 'Response Time'),
            ('RESOLUTION', 'Resolution Time')
        ]
    )
    
    expected_time = models.DateTimeField()
    actual_time = models.DateTimeField(null=True, blank=True)
    breach_duration_minutes = models.IntegerField(null=True, blank=True)
    
    notified = models.BooleanField(default=False)
    notified_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'sla_breaches'
        verbose_name = 'SLA Breach'
        verbose_name_plural = 'SLA Breaches'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['ticket', 'breach_type']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"SLA Breach - {self.ticket.ticket_number} ({self.breach_type})"
