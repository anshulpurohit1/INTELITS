from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .services import GeminiAIService
import logging

logger = logging.getLogger(__name__)


class ClassifyTicketView(APIView):
    """
    API endpoint for AI-powered ticket classification.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """
        Classify a ticket based on title and description.
        
        Request body:
        {
            "title": "Ticket title",
            "description": "Ticket description"
        }
        
        Response:
        {
            "category": "HARDWARE|SOFTWARE|NETWORK|ACCESS|EMAIL|OTHER",
            "priority": "LOW|MEDIUM|HIGH|CRITICAL",
            "confidence": 0.0-1.0,
            "keywords": ["keyword1", "keyword2"],
            "is_security_related": true|false,
            "reasoning": "Brief explanation"
        }
        """
        title = request.data.get('title')
        description = request.data.get('description')
        
        if not title or not description:
            return Response(
                {'error': 'Both title and description are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            ai_service = GeminiAIService()
            
            # Get user context for better classification
            department = getattr(request.user, 'department', None)
            location = getattr(request.user, 'location', None)
            
            result = ai_service.classify_ticket(
                title=title,
                description=description,
                department=department,
                location=location
            )
            
            return Response(result, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"AI classification failed: {str(e)}")
            return Response(
                {'error': f'Classification failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
