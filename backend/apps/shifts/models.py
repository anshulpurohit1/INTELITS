from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from datetime import datetime, time


class AgentShift(models.Model):
    """
    Agent shift scheduling and roster management.
    """
    
    class Location(models.TextChoices):
        CTP = 'CTP', 'CTP'
        MOHALI = 'MOHALI', 'Mohali'
    
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='shifts',
        limit_choices_to={'role': 'AGENT'}
    )
    
    shift_date = models.DateField(db_index=True)
    
    shift_start_time = models.TimeField()
    shift_end_time = models.TimeField()
    
    location = models.CharField(
        max_length=20,
        choices=Location.choices
    )
    
    is_available = models.BooleanField(
        default=True,
        help_text="Agent is available for ticket assignment"
    )
    
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'agent_shifts'
        verbose_name = 'Agent Shift'
        verbose_name_plural = 'Agent Shifts'
        ordering = ['shift_date', 'shift_start_time']
        unique_together = ['agent', 'shift_date', 'shift_start_time']
        indexes = [
            models.Index(fields=['shift_date', 'location']),
            models.Index(fields=['agent', 'shift_date']),
            models.Index(fields=['shift_date', 'is_available']),
        ]
    
    def __str__(self):
        return f"{self.agent.username} - {self.shift_date} ({self.shift_start_time}-{self.shift_end_time})"
    
    def clean(self):
        if self.shift_start_time >= self.shift_end_time:
            raise ValidationError("Shift end time must be after start time")
        
        # Check for overlapping shifts
        overlapping = AgentShift.objects.filter(
            agent=self.agent,
            shift_date=self.shift_date
        ).exclude(pk=self.pk)
        
        for shift in overlapping:
            if (self.shift_start_time < shift.shift_end_time and 
                self.shift_end_time > shift.shift_start_time):
                raise ValidationError(
                    f"Shift overlaps with existing shift: {shift.shift_start_time}-{shift.shift_end_time}"
                )
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
    
    @property
    def is_current_shift(self):
        """Check if shift is currently active."""
        now = datetime.now()
        today = now.date()
        current_time = now.time()
        
        return (
            self.shift_date == today and
            self.shift_start_time <= current_time <= self.shift_end_time and
            self.is_available
        )


class ShiftTemplate(models.Model):
    """
    Reusable shift templates for quick roster creation.
    """
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    shift_start_time = models.TimeField()
    shift_end_time = models.TimeField()
    
    location = models.CharField(
        max_length=20,
        choices=AgentShift.Location.choices
    )
    
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'shift_templates'
        verbose_name = 'Shift Template'
        verbose_name_plural = 'Shift Templates'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.shift_start_time}-{self.shift_end_time})"


class AgentAvailability(models.Model):
    """
    Track agent availability and workload in real-time.
    """
    
    class Status(models.TextChoices):
        AVAILABLE = 'AVAILABLE', 'Available'
        BUSY = 'BUSY', 'Busy'
        BREAK = 'BREAK', 'On Break'
        OFFLINE = 'OFFLINE', 'Offline'
    
    agent = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='availability',
        limit_choices_to={'role': 'AGENT'}
    )
    
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OFFLINE
    )
    
    current_workload = models.IntegerField(
        default=0,
        help_text="Number of currently assigned open tickets"
    )
    
    max_workload = models.IntegerField(
        default=10,
        help_text="Maximum number of tickets agent can handle"
    )
    
    last_activity = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'agent_availability'
        verbose_name = 'Agent Availability'
        verbose_name_plural = 'Agent Availabilities'
    
    def __str__(self):
        return f"{self.agent.username} - {self.status} ({self.current_workload}/{self.max_workload})"
    
    @property
    def is_available_for_assignment(self):
        """Check if agent can take more tickets."""
        return (
            self.status == self.Status.AVAILABLE and
            self.current_workload < self.max_workload
        )
