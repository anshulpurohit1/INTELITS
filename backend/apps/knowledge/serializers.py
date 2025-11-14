"""
Knowledge Base Serializers
"""

from rest_framework import serializers
from .models import KnowledgeBase


class KnowledgeBaseSerializer(serializers.ModelSerializer):
    """Serializer for Knowledge Base articles"""
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    
    class Meta:
        model = KnowledgeBase
        fields = [
            'id',
            'title',
            'content',
            'category',
            'tags',
            'author',
            'author_name',
            'is_published',
            'helpful_count',
            'not_helpful_count',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'author', 'helpful_count', 'not_helpful_count', 'created_at', 'updated_at']
