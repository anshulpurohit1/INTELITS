import json
import logging
from typing import Dict, List, Optional, Tuple
from django.conf import settings
import google.generativeai as genai
from apps.tickets.models import Ticket
from apps.knowledge.models import KnowledgeBase
from .models import AIResponse, AIPerformanceMetrics
from datetime import datetime

logger = logging.getLogger(__name__)


class GeminiAIService:
    """
    Service class for Google Gemini AI integration.
    Handles ticket classification, auto-responses, and intelligent suggestions.
    """
    
    def __init__( self):
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
        self.confidence_threshold = settings.AI_CONFIDENCE_THRESHOLD
    
    def classify_ticket(self, title: str, description: str, department: str = None, location: str = None) -> Dict:
        """
        Classify ticket category and priority using Claude AI.
        
        Args:
            title: Ticket title
            description: Ticket description
            department: User department (optional)
            location: User location (optional)
        
        Returns:
            Dict with category, priority, confidence, and extracted keywords
        """
        
        prompt = f"""Analyze this IT support ticket and classify it:

Title: {title}
Description: {description}
{f"Department: {department}" if department else ""}
{f"Location: {location}" if location else ""}

Tasks:
1. Categorize the ticket into ONE of these categories:
   - HARDWARE: Physical device issues (printer, mouse, keyboard, monitor, laptop, etc.)
   - SOFTWARE: Application issues, software installation, bugs
   - NETWORK: Internet, WiFi, VPN, connectivity issues
   - ACCESS: Login, password, permissions, account access
   - EMAIL: Email issues, Outlook, email configuration
   - OTHER: Issues that don't fit above categories

2. Assign priority (LOW, MEDIUM, HIGH, CRITICAL) based on:
   - CRITICAL: Complete system down, affects multiple users, security breach
   - HIGH: Important functionality broken, affects work productivity
   - MEDIUM: Some functionality affected, has workaround
   - LOW: Minor issue, cosmetic, feature request

3. Extract key technical terms and keywords
4. Assess if this looks like an urgent security issue
5. Provide confidence score (0.0 to 1.0)

Respond ONLY in this JSON format:
{{
    "category": "CATEGORY_NAME",
    "priority": "PRIORITY_LEVEL",
    "confidence": 0.0-1.0,
    "keywords": ["keyword1", "keyword2"],
    "is_security_related": true/false,
    "reasoning": "Brief explanation"
}}"""
        
        try:
            response = self.model.generate_content(prompt)
            
            result = self._parse_json_response(response.text)
            
            # Log AI response
            logger.info(f"Ticket classified: {result.get('category')} - {result.get('priority')} (confidence: {result.get('confidence')})")
            
            return result
            
        except Exception as e:
            logger.error(f"Error in ticket classification: {str(e)}")
            return {
                "category": "OTHER",
                "priority": "MEDIUM",
                "confidence": 0.0,
                "keywords": [],
                "is_security_related": False,
                "reasoning": "Classification failed, using defaults",
                "error": str(e)
            }
    
    def generate_auto_response(self, ticket: Ticket) -> Dict:
        """
        Generate automated response for common issues.
        Only returns high-confidence responses.
        
        Args:
            ticket: Ticket object
        
        Returns:
            Dict with response text, confidence, and metadata
        """
        
        # Check if category is in auto-response categories
        if ticket.category not in settings.AUTO_RESPONSE_CATEGORIES:
            return {
                "response": None,
                "confidence": 0.0,
                "should_send": False,
                "reason": f"Category {ticket.category} not in auto-response list"
            }
        
        # Search knowledge base for similar issues
        kb_articles = self._search_knowledge_base_sync(ticket.title, ticket.description)
        kb_context = "\n\n".join([
            f"KB Article: {article.title}\n{article.content[:500]}"
            for article in kb_articles[:3]
        ]) if kb_articles else "No related knowledge base articles found."
        
        prompt = f"""You are an IT support assistant. Generate a helpful response to this support ticket.

Ticket Details:
- Title: {ticket.title}
- Description: {ticket.description}
- Category: {ticket.category}
- Priority: {ticket.priority}
- User Department: {ticket.requester.department}

Related Knowledge Base Articles:
{kb_context}

Requirements:
1. Provide a clear, professional, and helpful response
2. Include step-by-step troubleshooting if applicable
3. Be specific and actionable
4. If you're not confident about the solution, indicate that an agent will review
5. Keep the tone friendly and professional
6. Include confidence score (0.0 to 1.0) based on how certain you are about the solution

Respond ONLY in this JSON format:
{{
    "response": "Your detailed response here with numbered steps if applicable",
    "confidence": 0.0-1.0,
    "resolution_steps": ["step1", "step2", "step3"],
    "requires_agent_review": true/false,
    "estimated_resolution_time": "time estimate",
    "additional_notes": "any important notes"
}}"""
        
        try:
            response = self.model.generate_content(prompt)
            
            result = self._parse_json_response(response.text)
            result['should_send'] = result.get('confidence', 0) >= self.confidence_threshold
            
            # Save AI response to database
            AIResponse.objects.create(
                ticket=ticket,
                response_type=AIResponse.ResponseType.AUTO_RESPONSE,
                prompt_sent=prompt,
                response_received=json.dumps(result),
                confidence_score=result.get('confidence', 0),
                model_used=settings.GEMINI_MODEL,
                was_sent_to_user=result['should_send']
            )
            
            logger.info(f"Auto-response generated for ticket {ticket.ticket_number} (confidence: {result.get('confidence')})")
            
            return result
            
        except Exception as e:
            logger.error(f"Error generating auto-response: {str(e)}")
            return {
                "response": None,
                "confidence": 0.0,
                "should_send": False,
                "reason": f"Error: {str(e)}"
            }
    
    def search_knowledge_base(self, query: str, category: str = None) -> List[Dict]:
        """
        Semantic search in knowledge base using Claude AI.
        
        Args:
            query: Search query
            category: Optional category filter
        
        Returns:
            List of relevant KB articles with relevance scores
        """
        
        # Get KB articles
        kb_queryset = KnowledgeBase.objects.filter(is_published=True)
        if category:
            kb_queryset = kb_queryset.filter(category=category)
        
        articles = list(kb_queryset[:50])  # Limit to recent 50 articles
        
        if not articles:
            return []
        
        articles_text = "\n\n".join([
            f"ID: {article.id}\nTitle: {article.title}\nCategory: {article.category}\nContent: {article.content[:300]}..."
            for article in articles
        ])
        
        prompt = f"""Find the most relevant knowledge base articles for this query:

Query: {query}

Available Articles:
{articles_text}

Rank the top 5 most relevant articles and explain why they're relevant.

Respond ONLY in this JSON format:
{{
    "results": [
        {{
            "article_id": 123,
            "relevance_score": 0.0-1.0,
            "relevance_reason": "why it's relevant"
        }}
    ]
}}"""
        
        try:
            response = self.model.generate_content(prompt)
            
            result = self._parse_json_response(response.text)
            
            # Get full article objects
            article_ids = [r['article_id'] for r in result.get('results', [])]
            articles_map = {article.id: article for article in articles if article.id in article_ids}
            
            # Combine with relevance scores
            final_results = []
            for r in result.get('results', []):
                if r['article_id'] in articles_map:
                    article = articles_map[r['article_id']]
                    final_results.append({
                        'article': article,
                        'relevance_score': r['relevance_score'],
                        'relevance_reason': r['relevance_reason']
                    })
            
            return final_results
            
        except Exception as e:
            logger.error(f"Error in KB search: {str(e)}")
            return []
    
    def suggest_resolution(self, ticket: Ticket, agent_notes: str = None) -> Dict:
        """
        Suggest resolution steps for agents based on ticket history and KB.
        
        Args:
            ticket: Ticket object
            agent_notes: Optional agent notes/observations
        
        Returns:
            Dict with suggested resolution steps and confidence
        """
        
        # Get ticket history
        comments = ticket.comments.all()[:10]
        comments_text = "\n".join([
            f"[{comment.author.username}]: {comment.comment_text}"
            for comment in comments
        ])
        
        # Search KB
        kb_articles = self._search_knowledge_base_sync(ticket.title, ticket.description)
        kb_text = "\n\n".join([
            f"{article.title}:\n{article.content[:400]}"
            for article in kb_articles[:2]
        ]) if kb_articles else "No related KB articles."
        
        prompt = f"""As a senior IT support agent, suggest detailed resolution steps for this ticket.

Ticket Information:
- Number: {ticket.ticket_number}
- Title: {ticket.title}
- Description: {ticket.description}
- Category: {ticket.category}
- Priority: {ticket.priority}
- Status: {ticket.status}
- Created: {ticket.created_at}

Previous Comments:
{comments_text if comments_text else "No comments yet"}

{f"Agent Notes: {agent_notes}" if agent_notes else ""}

Related Knowledge Base:
{kb_text}

Provide:
1. Detailed step-by-step resolution procedure
2. Expected outcome for each step
3. Alternative approaches if main solution fails
4. Estimated time to resolve
5. Any risks or precautions

Respond ONLY in this JSON format:
{{
    "resolution_steps": [
        {{"step": 1, "action": "description", "expected_outcome": "what should happen"}},
        {{"step": 2, "action": "description", "expected_outcome": "what should happen"}}
    ],
    "alternative_approaches": ["approach1", "approach2"],
    "estimated_time_minutes": 30,
    "precautions": ["precaution1", "precaution2"],
    "confidence": 0.0-1.0,
    "requires_escalation": true/false,
    "escalation_reason": "reason if escalation needed"
}}"""
        
        try:
            response = self.model.generate_content(prompt)
            
            result = self._parse_json_response(response.text)
            
            # Save suggestion
            AIResponse.objects.create(
                ticket=ticket,
                response_type=AIResponse.ResponseType.RESOLUTION_SUGGESTION,
                prompt_sent=prompt,
                response_received=json.dumps(result),
                confidence_score=result.get('confidence', 0),
                model_used=settings.GEMINI_MODEL
            )
            
            logger.info(f"Resolution suggestion generated for ticket {ticket.ticket_number}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error suggesting resolution: {str(e)}")
            return {
                "resolution_steps": [],
                "confidence": 0.0,
                "error": str(e)
            }
    
    def should_escalate(self, ticket: Ticket) -> Dict:
        """
        Predict if ticket should be escalated based on various factors.
        
        Args:
            ticket: Ticket object
        
        Returns:
            Dict with escalation recommendation and reasoning
        """
        
        # Calculate ticket age
        age_hours = (datetime.now().astimezone() - ticket.created_at).total_seconds() / 3600
        
        # Get comments count
        comments_count = ticket.comments.count()
        
        # Check SLA breach
        is_near_breach = False
        if ticket.sla_breach_time:
            time_until_breach = (ticket.sla_breach_time - datetime.now().astimezone()).total_seconds() / 3600
            is_near_breach = time_until_breach < 2  # Less than 2 hours until breach
        
        prompt = f"""Analyze if this support ticket should be escalated to a senior agent or manager.

Ticket Details:
- Number: {ticket.ticket_number}
- Title: {ticket.title}
- Description: {ticket.description}
- Category: {ticket.category}
- Priority: {ticket.priority}
- Status: {ticket.status}
- Age: {age_hours:.1f} hours
- Comments Count: {comments_count}
- Near SLA Breach: {is_near_breach}
- Current Agent: {ticket.assigned_agent.username if ticket.assigned_agent else "Unassigned"}

Escalation Criteria:
- Priority: CRITICAL or HIGH with slow progress
- Age: Open for > 24 hours without resolution
- Complexity: Multiple failed resolution attempts
- User Impact: Affects multiple users or critical systems
- SLA: Approaching or breached SLA
- Scope: Requires elevated permissions or expertise

Respond ONLY in this JSON format:
{{
    "should_escalate": true/false,
    "escalation_urgency": "LOW/MEDIUM/HIGH",
    "reasons": ["reason1", "reason2"],
    "recommended_action": "what should be done",
    "escalate_to": "SENIOR_AGENT/MANAGER/TECHNICAL_LEAD",
    "confidence": 0.0-1.0
}}"""
        
        try:
            response = self.model.generate_content(prompt)
            
            result = self._parse_json_response(response.text)
            
            # Save prediction
            AIResponse.objects.create(
                ticket=ticket,
                response_type=AIResponse.ResponseType.ESCALATION_PREDICTION,
                prompt_sent=prompt,
                response_received=json.dumps(result),
                confidence_score=result.get('confidence', 0),
                model_used=settings.GEMINI_MODEL
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error in escalation prediction: {str(e)}")
            return {
                "should_escalate": False,
                "confidence": 0.0,
                "error": str(e)
            }
    
    def _search_knowledge_base_sync(self, title: str, description: str) -> List:
        """Synchronous KB search helper."""
        from django.contrib.postgres.search import SearchQuery, SearchRank
        from django.db.models import Q
        
        search_text = f"{title} {description}"
        
        # Try full-text search first
        try:
            kb_articles = KnowledgeBase.objects.filter(
                Q(title__icontains=title) |
                Q(content__icontains=title) |
                Q(tags__contains=[title])
            ).filter(is_published=True)[:5]
            
            return list(kb_articles)
        except:
            return []
    
    def _parse_json_response(self, text: str) -> Dict:
        """Parse JSON from Claude response, handling markdown code blocks."""
        try:
            # Remove markdown code blocks if present
            text = text.strip()
            if text.startswith('```json'):
                text = text[7:]
            if text.startswith('```'):
                text = text[3:]
            if text.endswith('```'):
                text = text[:-3]
            text = text.strip()
            
            return json.loads(text)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {text[:200]}")
            raise
