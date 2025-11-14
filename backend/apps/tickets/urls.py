from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TicketViewSet, TicketCommentViewSet

router = DefaultRouter()
router.register(r'', TicketViewSet, basename='ticket')
router.register(r'comments', TicketCommentViewSet, basename='ticket-comment')

urlpatterns = [
    path('', include(router.urls)),
]
