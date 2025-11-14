from django.contrib import admin
from .models import KnowledgeBase, KBAttachment, KBFeedback


@admin.register(KnowledgeBase)
class KnowledgeBaseAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'view_count', 'helpful_count', 
                    'is_published', 'is_featured', 'created_at']
    list_filter = ['category', 'is_published', 'is_featured', 'created_at']
    search_fields = ['title', 'content', 'tags']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['view_count', 'helpful_count', 'not_helpful_count', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Article Information', {
            'fields': ('title', 'slug', 'category', 'content', 'tags')
        }),
        ('SEO & Search', {
            'fields': ('search_vector',)
        }),
        ('Status', {
            'fields': ('is_published', 'is_featured', 'published_at')
        }),
        ('Authorship', {
            'fields': ('created_by', 'updated_by')
        }),
        ('Statistics', {
            'fields': ('view_count', 'helpful_count', 'not_helpful_count')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(KBAttachment)
class KBAttachmentAdmin(admin.ModelAdmin):
    list_display = ['article', 'filename', 'file_size', 'uploaded_by', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['article__title', 'filename']
    readonly_fields = ['uploaded_at']


@admin.register(KBFeedback)
class KBFeedbackAdmin(admin.ModelAdmin):
    list_display = ['article', 'user', 'is_helpful', 'created_at']
    list_filter = ['is_helpful', 'created_at']
    search_fields = ['article__title', 'user__username', 'comment']
    readonly_fields = ['created_at']
