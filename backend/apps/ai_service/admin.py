from django.contrib import admin
from .models import AIResponse, AITrainingData, AIPerformanceMetrics


@admin.register(AIResponse)
class AIResponseAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'response_type', 'confidence_score', 'was_sent_to_user', 
                    'was_helpful', 'created_at']
    list_filter = ['response_type', 'was_sent_to_user', 'was_helpful', 'created_at']
    search_fields = ['ticket__ticket_number', 'response_received']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Ticket Information', {
            'fields': ('ticket', 'response_type')
        }),
        ('AI Data', {
            'fields': ('prompt_sent', 'response_received', 'confidence_score', 'model_used', 'tokens_used')
        }),
        ('Action Taken', {
            'fields': ('was_sent_to_user', 'was_helpful')
        }),
        ('Metadata', {
            'fields': ('metadata', 'created_at')
        }),
    )


@admin.register(AITrainingData)
class AITrainingDataAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'category', 'resolution_time_minutes', 
                    'user_satisfaction_score', 'is_used_for_training', 'created_at']
    list_filter = ['category', 'is_used_for_training', 'was_reopened', 'created_at']
    search_fields = ['ticket__ticket_number', 'original_title']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(AIPerformanceMetrics)
class AIPerformanceMetricsAdmin(admin.ModelAdmin):
    list_display = ['date', 'categorization_accuracy', 'auto_response_success_rate', 
                    'avg_confidence_score', 'total_tokens_used', 'estimated_cost_usd']
    list_filter = ['date']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-date']
