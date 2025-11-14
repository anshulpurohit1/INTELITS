from django.contrib import admin
from .models import AgentShift, ShiftTemplate, AgentAvailability


@admin.register(AgentShift)
class AgentShiftAdmin(admin.ModelAdmin):
    list_display = ['agent', 'shift_date', 'shift_start_time', 'shift_end_time', 
                    'location', 'is_available']
    list_filter = ['location', 'is_available', 'shift_date']
    search_fields = ['agent__username', 'agent__first_name', 'agent__last_name']
    date_hierarchy = 'shift_date'
    ordering = ['-shift_date', 'shift_start_time']
    
    fieldsets = (
        ('Agent Information', {
            'fields': ('agent', 'location')
        }),
        ('Shift Details', {
            'fields': ('shift_date', 'shift_start_time', 'shift_end_time', 'is_available')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
    )


@admin.register(ShiftTemplate)
class ShiftTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'shift_start_time', 'shift_end_time', 'location', 'is_active']
    list_filter = ['location', 'is_active']
    search_fields = ['name', 'description']


@admin.register(AgentAvailability)
class AgentAvailabilityAdmin(admin.ModelAdmin):
    list_display = ['agent', 'status', 'current_workload', 'max_workload', 
                    'is_available_for_assignment', 'last_activity']
    list_filter = ['status']
    search_fields = ['agent__username', 'agent__first_name', 'agent__last_name']
    readonly_fields = ['last_activity']
