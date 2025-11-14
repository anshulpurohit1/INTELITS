from django.db import models
from django.conf import settings
from django.contrib.postgres.search import SearchVectorField
from django.contrib.postgres.indexes import GinIndex


class KnowledgeBase(models.Model):
    """
    Knowledge base articles for common issues and solutions.
    """
    
    class Category(models.TextChoices):
        HARDWARE = 'HARDWARE', 'Hardware'
        SOFTWARE = 'SOFTWARE', 'Software'
        NETWORK = 'NETWORK', 'Network'
        ACCESS = 'ACCESS', 'Access'
        EMAIL = 'EMAIL', 'Email'
        TROUBLESHOOTING = 'TROUBLESHOOTING', 'Troubleshooting'
        HOW_TO = 'HOW_TO', 'How-To Guide'
        FAQ = 'FAQ', 'FAQ'
        OTHER = 'OTHER', 'Other'
    
    title = models.CharField(max_length=255, db_index=True)
    content = models.TextField()
    
    category = models.CharField(
        max_length=50,
        choices=Category.choices,
        db_index=True
    )
    
    tags = models.JSONField(
        default=list,
        help_text="Tags for easier search and categorization"
    )
    
    # SEO and Search
    slug = models.SlugField(max_length=255, unique=True)
    search_vector = SearchVectorField(null=True, blank=True)
    
    # Author and metadata
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='kb_articles_created'
    )
    
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='kb_articles_updated'
    )
    
    # Engagement metrics
    view_count = models.IntegerField(default=0)
    helpful_count = models.IntegerField(default=0)
    not_helpful_count = models.IntegerField(default=0)
    
    # Status
    is_published = models.BooleanField(default=True, db_index=True)
    is_featured = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'knowledge_base'
        verbose_name = 'Knowledge Base Article'
        verbose_name_plural = 'Knowledge Base Articles'
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['category', 'is_published']),
            models.Index(fields=['-view_count']),
            models.Index(fields=['-helpful_count']),
            GinIndex(fields=['search_vector']),
        ]
    
    def __str__(self):
        return self.title
    
    @property
    def helpfulness_ratio(self):
        """Calculate helpfulness ratio."""
        total_votes = self.helpful_count + self.not_helpful_count
        if total_votes == 0:
            return 0
        return (self.helpful_count / total_votes) * 100


class KBAttachment(models.Model):
    """
    Attachments for knowledge base articles (images, PDFs, etc.).
    """
    
    article = models.ForeignKey(
        KnowledgeBase,
        on_delete=models.CASCADE,
        related_name='attachments'
    )
    
    file = models.FileField(upload_to='kb_attachments/%Y/%m/%d/')
    filename = models.CharField(max_length=255)
    file_size = models.IntegerField()
    content_type = models.CharField(max_length=100)
    
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'kb_attachments'
        verbose_name = 'KB Attachment'
        verbose_name_plural = 'KB Attachments'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.filename} - {self.article.title}"


class KBFeedback(models.Model):
    """
    User feedback on knowledge base articles.
    """
    
    article = models.ForeignKey(
        KnowledgeBase,
        on_delete=models.CASCADE,
        related_name='feedback'
    )
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='kb_feedback'
    )
    
    is_helpful = models.BooleanField()
    comment = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'kb_feedback'
        verbose_name = 'KB Feedback'
        verbose_name_plural = 'KB Feedbacks'
        unique_together = ['article', 'user']
        ordering = ['-created_at']
    
    def __str__(self):
        helpful = "Helpful" if self.is_helpful else "Not Helpful"
        return f"{helpful} - {self.article.title} by {self.user.username}"
