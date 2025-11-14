from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class User(AbstractUser):
    """
    Custom User model with role-based access control.
    Extends Django's AbstractUser with additional fields.
    """
    
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Admin'
        MANAGER = 'MANAGER', 'Manager'
        AGENT = 'AGENT', 'Agent'
        END_USER = 'END_USER', 'End User'
    
    class Location(models.TextChoices):
        CTP = 'CTP', 'CTP'
        MOHALI = 'MOHALI', 'Mohali'
    
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.END_USER,
        db_index=True
    )
    
    location = models.CharField(
        max_length=20,
        choices=Location.choices,
        db_index=True
    )
    
    department = models.CharField(max_length=100, blank=True)
    
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    phone = models.CharField(validators=[phone_regex], max_length=17, blank=True)
    
    employee_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['role', 'location']),
            models.Index(fields=['is_active', 'role']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.employee_id})"
    
    @property
    def full_name(self):
        return self.get_full_name() or self.username
    
    def is_admin(self):
        return self.role == self.Role.ADMIN
    
    def is_manager(self):
        return self.role == self.Role.MANAGER
    
    def is_agent(self):
        return self.role == self.Role.AGENT
    
    def is_end_user(self):
        return self.role == self.Role.END_USER
