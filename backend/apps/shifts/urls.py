"""
Shifts URLs
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AgentShiftViewSet

router = DefaultRouter()
router.register(r'', AgentShiftViewSet, basename='agentshift')

urlpatterns = [
    path('', include(router.urls)),
]
