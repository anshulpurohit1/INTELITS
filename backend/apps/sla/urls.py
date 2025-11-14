"""
SLA URLs
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SLAPolicyViewSet

router = DefaultRouter()
router.register(r'policies', SLAPolicyViewSet, basename='slapolicy')

urlpatterns = [
    path('', include(router.urls)),
]
