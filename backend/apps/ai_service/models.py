from django.db import models
from django.conf import settings


class AIResponse(models.Model):
    """
    Store AI-generated responses and analysis for tickets.
    """
    
    class ResponseType(models.TextChoices):
        CATEGORIZATION = 'CATEGORIZATION', 'Ticket Categorization'
        AUTO_RESPONSE = 'AUTO_RESPONSE', 'Auto Response'
        RESOLUTION_SUGGESTION = 'RESOLUTION_SUGGESTION', 'Resolution Suggestion'
        ESCALATION_PREDICTION = 'ESCALATION_PREDICTION', 'Escalation Prediction'
        KB_SEARCH = 'KB_SEARCH', 'Knowledge Base Search'
    
    ticket = models.ForeignKey(
        'tickets.Ticket',
        on_delete=models.CASCADE,
        related_name='ai_responses'
    )
    
    response_type = models.CharField(
        max_length=50,
        choices=ResponseType.choices,
        db_index=True
    )
    
    # AI interaction data
    prompt_sent = models.TextField()
    response_received = models.TextField()
    
    # Confidence and metadata
    confidence_score = models.FloatField(
        help_text="AI confidence score (0.0 to 1.0)"
    )
    
    model_used = models.CharField(max_length=100)
    tokens_used = models.IntegerField(null=True, blank=True)
    
    # Action taken
    was_sent_to_user = models.BooleanField(
        default=False,
        help_text="Whether the response was automatically sent to user"
    )
    
    was_helpful = models.BooleanField(
        null=True,
        blank=True,
        help_text="Agent feedback on AI suggestion"
    )
    
    # Additional data
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional AI response metadata"
    )
    
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'ai_responses'
        verbose_name = 'AI Response'
        verbose_name_plural = 'AI Responses'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['ticket', 'response_type']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['confidence_score']),
        ]
    
    def __str__(self):
        return f"AI {self.response_type} for {self.ticket.ticket_number} (conf: {self.confidence_score:.2f})"


class AITrainingData(models.Model):
    """
    Store successful ticket resolutions for AI training and improvement.
    """
    
    ticket = models.OneToOneField(
        'tickets.Ticket',
        on_delete=models.CASCADE,
        related_name='ai_training_data'
    )
    
    # Input data
    original_title = models.CharField(max_length=255)
    original_description = models.TextField()
    category = models.CharField(max_length=50)
    priority = models.CharField(max_length=20)
    
    # Resolution data
    resolution_steps = models.TextField()
    resolution_time_minutes = models.IntegerField()
    
    # Success metrics
    user_satisfaction_score = models.IntegerField(
        null=True,
        blank=True,
        help_text="User rating (1-5)"
    )
    
    was_reopened = models.BooleanField(default=False)
    similar_tickets_count = models.IntegerField(default=0)
    
    # AI learning flags
    is_used_for_training = models.BooleanField(default=True)
    training_quality_score = models.FloatField(
        null=True,
        blank=True,
        help_text="Quality score for training data"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ai_training_data'
        verbose_name = 'AI Training Data'
        verbose_name_plural = 'AI Training Data'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category', 'is_used_for_training']),
            models.Index(fields=['-user_satisfaction_score']),
        ]
    
    def __str__(self):
        return f"Training data from {self.ticket.ticket_number}"


class AIPerformanceMetrics(models.Model):
    """
    Track AI performance metrics over time.
    """
    
    date = models.DateField(unique=True, db_index=True)
    
    # Categorization metrics
    total_categorizations = models.IntegerField(default=0)
    correct_categorizations = models.IntegerField(default=0)
    
    # Auto-response metrics
    total_auto_responses = models.IntegerField(default=0)
    successful_auto_responses = models.IntegerField(default=0)
    
    # Average metrics
    avg_confidence_score = models.FloatField(null=True, blank=True)
    avg_response_time_seconds = models.FloatField(null=True, blank=True)
    
    # Cost tracking
    total_tokens_used = models.IntegerField(default=0)
    estimated_cost_usd = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        default=0
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ai_performance_metrics'
        verbose_name = 'AI Performance Metrics'
        verbose_name_plural = 'AI Performance Metrics'
        ordering = ['-date']
    
    def __str__(self):
        return f"AI Metrics for {self.date}"
    
    @property
    def categorization_accuracy(self):
        """Calculate categorization accuracy percentage."""
        if self.total_categorizations == 0:
            return 0
        return (self.correct_categorizations / self.total_categorizations) * 100
    
    @property
    def auto_response_success_rate(self):
        """Calculate auto-response success rate."""
        if self.total_auto_responses == 0:
            return 0
        return (self.successful_auto_responses / self.total_auto_responses) * 100
