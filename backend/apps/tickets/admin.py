from django.contrib import admin
from .models import Ticket, TicketComment, TicketHistory, TicketAttachment


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['ticket_number', 'title', 'category', 'priority', 'status', 
                    'location', 'requester', 'assigned_agent', 'created_at']
    list_filter = ['status', 'priority', 'category', 'location', 'created_at']
    search_fields = ['ticket_number', 'title', 'description', 'requester__username']
    readonly_fields = ['ticket_number', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Ticket Information', {
            'fields': ('ticket_number', 'title', 'description', 'category', 'priority', 'status')
        }),
        ('Assignment', {
            'fields': ('location', 'requester', 'assigned_agent')
        }),
        ('SLA', {
            'fields': ('sla_breach_time', 'is_sla_breached')
        }),
        ('AI', {
            'fields': ('ai_categorized', 'ai_confidence')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'resolved_at', 'closed_at')
        }),
    )


@admin.register(TicketComment)
class TicketCommentAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'author', 'is_internal', 'created_at']
    list_filter = ['is_internal', 'created_at']
    search_fields = ['ticket__ticket_number', 'comment_text', 'author__username']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(TicketHistory)
class TicketHistoryAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'field_changed', 'changed_by', 'timestamp']
    list_filter = ['field_changed', 'timestamp']
    search_fields = ['ticket__ticket_number']
    readonly_fields = ['timestamp']


@admin.register(TicketAttachment)
class TicketAttachmentAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'filename', 'uploaded_by', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['ticket__ticket_number', 'filename']
    readonly_fields = ['uploaded_at']
