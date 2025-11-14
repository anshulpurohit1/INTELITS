"""
Knowledge Base URLs
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import KnowledgeBaseViewSet

router = DefaultRouter()
router.register(r'', KnowledgeBaseViewSet, basename='knowledgebase')

urlpatterns = [
    path('', include(router.urls)),
]
