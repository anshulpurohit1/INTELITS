from django.urls import path
from . import views

urlpatterns = [
    path('classify/', views.ClassifyTicketView.as_view(), name='ai-classify'),
]
