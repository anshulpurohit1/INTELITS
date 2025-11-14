from django.contrib import admin
from .models import SLAPolicy, SLABreach


@admin.register(SLAPolicy)
class SLAPolicyAdmin(admin.ModelAdmin):
    list_display = ['name', 'priority_level', 'location', 'response_time_minutes', 
                    'resolution_time_minutes', 'business_hours_only', 'is_active']
    list_filter = ['priority_level', 'location', 'is_active', 'business_hours_only']
    search_fields = ['name', 'description']
    ordering = ['priority_level', 'location']
    
    fieldsets = (
        ('Policy Information', {
            'fields': ('name', 'description', 'location', 'priority_level')
        }),
        ('SLA Times', {
            'fields': ('response_time_minutes', 'resolution_time_minutes', 'business_hours_only')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(SLABreach)
class SLABreachAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'breach_type', 'expected_time', 'actual_time', 
                    'breach_duration_minutes', 'notified', 'created_at']
    list_filter = ['breach_type', 'notified', 'created_at']
    search_fields = ['ticket__ticket_number']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
