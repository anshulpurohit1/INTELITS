"""
Knowledge Base Views
"""

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import KnowledgeBase
from .serializers import KnowledgeBaseSerializer


class KnowledgeBaseViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing Knowledge Base articles.
    """
    queryset = KnowledgeBase.objects.all()
    serializer_class = KnowledgeBaseSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = KnowledgeBase.objects.filter(is_published=True)
        
        # Search functionality
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(content__icontains=search) |
                Q(tags__icontains=search)
            )
        
        # Filter by category
        category = self.request.query_params.get('category', None)
        if category:
            queryset = queryset.filter(category=category)
        
        return queryset.order_by('-created_at')
    
    @action(detail=True, methods=['post'])
    def mark_helpful(self, request, pk=None):
        """Mark an article as helpful"""
        article = self.get_object()
        article.helpful_count += 1
        article.save()
        return Response({'status': 'marked as helpful'})
    
    @action(detail=True, methods=['post'])
    def mark_not_helpful(self, request, pk=None):
        """Mark an article as not helpful"""
        article = self.get_object()
        article.not_helpful_count += 1
        article.save()
        return Response({'status': 'marked as not helpful'})
