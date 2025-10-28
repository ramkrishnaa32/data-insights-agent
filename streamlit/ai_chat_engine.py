"""
Advanced AI Chat Engine for Streamlit
Intelligent routing, context management, and enhanced AI interactions
"""

import re
import asyncio
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
import streamlit as st

# Add parent directory to path for imports
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from assistant_tools.main import AssistantToolsRegistry

logger = logging.getLogger(__name__)

@dataclass
class ChatContext:
    """Manages conversation context and history"""
    conversation_id: str
    messages: List[Dict[str, Any]]
    current_topic: Optional[str] = None
    mentioned_entities: List[str] = None
    last_tool_used: Optional[str] = None
    context_data: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.mentioned_entities is None:
            self.mentioned_entities = []
        if self.context_data is None:
            self.context_data = {}

class IntelligentToolRouter:
    """Routes user queries to the most appropriate AI tool based on intent"""
    
    def __init__(self):
        self.intent_patterns = {
            # Sales Analysis
            'sales_analysis': [
                r'sales?\s+(trends?|analysis|performance|data)',
                r'revenue\s+(trends?|analysis|growth)',
                r'sales?\s+(over\s+time|last\s+\d+\s+days)',
                r'analyze\s+sales',
                r'sales?\s+report'
            ],
            
            # Predictive Analytics
            'predictive_insights': [
                r'predict(ion)?s?',
                r'forecast(ing)?',
                r'future\s+(trends?|outlook|expectations)',
                r'what\s+(will|might)\s+happen',
                r'next\s+\d+\s+(days?|weeks?|months?)',
                r'upcoming\s+(trends?|challenges)'
            ],
            
            # Customer Analysis
            'customer_analysis': [
                r'customer\s+(lifetime\s+value|CLV|analysis|segments?)',
                r'top\s+customers?',
                r'customer\s+(behavior|retention|churn)',
                r'best\s+customers?',
                r'customer\s+insights'
            ],
            
            # Competitive Analysis
            'competitive_analysis': [
                r'competit(ive|or)s?\s+(analysis|position|advantage)',
                r'vs\s+competitors?',
                r'market\s+position',
                r'competitive\s+edge',
                r'how\s+do\s+we\s+compare'
            ],
            
            # Market Opportunities
            'market_opportunities': [
                r'opportunit(y|ies)',
                r'market\s+(gaps?|opportunities)',
                r'growth\s+(opportunities|potential)',
                r'untapped\s+markets?',
                r'new\s+(markets?|segments?)'
            ],
            
            # Seasonal Analysis
            'seasonal_patterns': [
                r'seasonal\s+(patterns?|trends?|analysis)',
                r'any\s+seasonal\s+patterns?',
                r'seasonal(ity)?',
                r'time\s+of\s+year',
                r'monthly\s+(patterns?|trends?)',
                r'quarterly\s+(analysis|trends?)',
                r'seasonal\s+pattern\s+in\s+(our\s+)?sales?',
                r'sales?\s+(seasonal|cyclic|pattern)',
                r'patterns?\s+in\s+(our\s+)?sales?'
            ],
            
            # Pricing Analysis
            'pricing_optimization': [
                r'pric(e|ing)\s+(optimization|strategy|analysis)',
                r'price\s+points?',
                r'pricing\s+model',
                r'optimal\s+pric(e|ing)',
                r'price\s+elasticity'
            ],
            
            # Executive Summary
            'executive_summary': [
                r'executive\s+(summary|overview)',
                r'high.level\s+(summary|overview)',
                r'business\s+(summary|overview)',
                r'key\s+(metrics|insights)',
                r'overall\s+performance'
            ],
            
            # Comprehensive Insights
            'actionable_insights': [
                r'actionable\s+insights?',
                r'what\s+should\s+(I|we)\s+do',
                r'recommendations?',
                r'action\s+(plan|items?)',
                r'next\s+steps?',
                r'priority\s+(actions?|tasks?)'
            ],
            
            # Inventory Management
            'inventory_analysis': [
                r'inventory\s+(health|status|analysis)',
                r'stock\s+(levels?|analysis)',
                r'restock(ing)?',
                r'inventory\s+needs',
                r'out\s+of\s+stock'
            ],
            
            # Product Analysis
            'product_analysis': [
                r'top\s+(products?|sellers?)',
                r'best\s+selling\s+products?',
                r'product\s+(performance|analysis)',
                r'product\s+insights'
            ],
            
            # General Business Questions
            'business_question': [
                r'what\s+is\s+our',
                r'how\s+(much|many)',
                r'show\s+me',
                r'tell\s+me\s+about',
                r'explain'
            ]
        }
        
        self.tool_mapping = {
            'sales_analysis': 'analyze_sales',
            'customer_analysis': 'analyze_customers', 
            'inventory_analysis': 'analyze_inventory',
            'seasonal_patterns': 'analyze_seasonal_patterns',
            'executive_summary': 'generate_insights',
            'actionable_insights': 'generate_insights',
            'predictive_insights': 'analyze_seasonal_patterns',  # Map to seasonal for predictions
            'business_question': 'answer_business_question'
        }
    
    def analyze_intent(self, query: str) -> Tuple[str, float]:
        """Analyze user query and determine intent with confidence score"""
        query_lower = query.lower()
        best_intent = 'business_question'  # default
        best_score = 0.0
        
        for intent, patterns in self.intent_patterns.items():
            score = 0.0
            pattern_count = len(patterns)
            
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    score += 1.0 / pattern_count
                    
            # Boost score for exact keyword matches
            intent_keywords = intent.split('_')
            for keyword in intent_keywords:
                if keyword in query_lower:
                    score += 0.1
                    
            if score > best_score:
                best_score = score
                best_intent = intent
                
        return best_intent, min(best_score, 1.0)
    
    def get_tool_for_intent(self, intent: str) -> str:
        """Get the appropriate tool for the identified intent"""
        return self.tool_mapping.get(intent, 'answer_business_question')
    
    def extract_parameters(self, query: str, intent: str) -> Dict[str, Any]:
        """Extract relevant parameters from the query based on intent"""
        params = {}
        
        # Extract time-related parameters
        time_patterns = {
            r'last\s+(\d+)\s+days?': 'days_back',
            r'past\s+(\d+)\s+days?': 'days_back',
            r'(\d+)\s+days?\s+back': 'days_back',
            r'next\s+(\d+)\s+days?': 'time_horizon',
            r'(\d+)\s+days?\s+ahead': 'time_horizon'
        }
        
        for pattern, param_name in time_patterns.items():
            match = re.search(pattern, query.lower())
            if match:
                params[param_name] = int(match.group(1))
                break
        
        # Extract limit parameters
        limit_patterns = [
            r'top\s+(\d+)',
            r'best\s+(\d+)',
            r'first\s+(\d+)'
        ]
        
        for pattern in limit_patterns:
            match = re.search(pattern, query.lower())
            if match:
                params['limit'] = int(match.group(1))
                break
                
        # Add query for business questions
        if intent == 'business_question':
            params['question'] = query
            
        return params

class AIchatEngine:
    """Advanced AI Chat Engine with context management and intelligent routing"""
    
    def __init__(self):
        self.router = IntelligentToolRouter()
        self.contexts: Dict[str, ChatContext] = {}
        self.registry = None
        
    def initialize_registry(self):
        """Initialize the AI tools registry"""
        if not self.registry:
            try:
                self.registry = AssistantToolsRegistry()
                logger.info("AI tools registry initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize AI registry: {e}")
                
    def get_or_create_context(self, session_id: str) -> ChatContext:
        """Get or create chat context for a session"""
        if session_id not in self.contexts:
            self.contexts[session_id] = ChatContext(
                conversation_id=session_id,
                messages=[]
            )
        return self.contexts[session_id]
    
    def add_message_to_context(self, session_id: str, message: Dict[str, Any]):
        """Add a message to the conversation context"""
        context = self.get_or_create_context(session_id)
        context.messages.append(message)
        
        # Update context based on message content
        if message["type"] == "user":
            self._update_context_from_message(context, message["content"])
    
    def _update_context_from_message(self, context: ChatContext, message: str):
        """Update context information based on user message"""
        # Extract and store mentioned entities
        entities = self._extract_entities(message)
        context.mentioned_entities.extend(entities)
        context.mentioned_entities = list(set(context.mentioned_entities))  # Remove duplicates
        
        # Update current topic
        intent, _ = self.router.analyze_intent(message)
        context.current_topic = intent
    
    def _extract_entities(self, text: str) -> List[str]:
        """Extract business entities from text"""
        entities = []
        entity_patterns = {
            'products': r'\b(product|item|SKU)\s+[\w\-]+',
            'customers': r'\b(customer|client)\s+[\w\-]+',
            'time_periods': r'\b(last|past|next)\s+\d+\s+(days?|weeks?|months?|years?)',
            'metrics': r'\b(revenue|sales|profit|margin|growth)s?\b'
        }
        
        for entity_type, pattern in entity_patterns.items():
            matches = re.findall(pattern, text.lower())
            entities.extend([f"{entity_type}:{match}" for match in matches])
            
        return entities
    
    async def process_query(self, session_id: str, query: str) -> Dict[str, Any]:
        """Process user query with intelligent routing and context awareness"""
        try:
            # Initialize registry if needed
            self.initialize_registry()
            if not self.registry:
                return {"error": "AI tools not available", "success": False}
            
            # Get context
            context = self.get_or_create_context(session_id)
            
            # Add user message to context
            user_message = {
                "type": "user",
                "content": query,
                "timestamp": datetime.now()
            }
            self.add_message_to_context(session_id, user_message)
            
            # Analyze intent and route to appropriate tool
            intent, confidence = self.router.analyze_intent(query)
            tool_name = self.router.get_tool_for_intent(intent)
            parameters = self.router.extract_parameters(query, intent)
            
            # Add context information to parameters if relevant
            if context.context_data and intent != 'business_question':
                parameters.update(context.context_data)
            
            # Execute the appropriate tool
            result = await self.registry.mcp_server.execute_tool(tool_name, parameters)
            
            # Update context with tool used
            context.last_tool_used = tool_name
            
            # Enhance result with context information
            enhanced_result = self._enhance_result_with_context(result, intent, confidence, context)
            
            # Add AI response to context
            ai_message = {
                "type": "assistant",
                "content": enhanced_result.get("answer", ""),
                "data": enhanced_result,
                "timestamp": datetime.now(),
                "tool_used": tool_name,
                "intent": intent,
                "confidence": confidence
            }
            self.add_message_to_context(session_id, ai_message)
            
            return enhanced_result
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "error": f"Failed to process query: {str(e)}",
                "success": False,
                "fallback_suggestion": "Try asking a simpler question about your business data."
            }
    
    def _enhance_result_with_context(self, result: Dict[str, Any], intent: str, confidence: float, context: ChatContext) -> Dict[str, Any]:
        """Enhance AI result with context and conversation information"""
        enhanced = result.copy()
        
        # Add metadata
        enhanced["intent"] = intent
        enhanced["confidence"] = confidence
        enhanced["conversation_context"] = {
            "current_topic": context.current_topic,
            "mentioned_entities": context.mentioned_entities[-5:],  # Last 5 entities
            "last_tool_used": context.last_tool_used
        }
        
        # Generate contextual follow-up suggestions
        enhanced["smart_suggestions"] = self._generate_smart_suggestions(intent, context, result)
        
        # Add explanation of tool selection
        enhanced["tool_explanation"] = f"I used {intent.replace('_', ' ').title()} analysis (confidence: {confidence:.1%})"
        
        return enhanced
    
    def _generate_smart_suggestions(self, intent: str, context: ChatContext, result: Dict[str, Any]) -> List[str]:
        """Generate smart follow-up suggestions based on context and results"""
        suggestions = []
        
        # Intent-based suggestions
        intent_suggestions = {
            'sales_analysis': [
                "What are the key factors driving these sales trends?",
                "How do these trends compare to last year?",
                "What products are contributing most to sales growth?"
            ],
            'predictive_insights': [
                "What actions should we take based on these predictions?",
                "What are the key risks to these forecasts?",
                "How can we improve our predicted performance?"
            ],
            'customer_analysis': [
                "How can we improve customer retention?",
                "What marketing strategies work best for high-value customers?",
                "Which customer segments should we prioritize?"
            ],
            'competitive_analysis': [
                "What specific actions can improve our competitive position?",
                "Where are our biggest competitive advantages?",
                "What market opportunities should we pursue?"
            ]
        }
        
        suggestions.extend(intent_suggestions.get(intent, []))
        
        # Context-based suggestions
        if context.mentioned_entities:
            suggestions.append("Tell me more about the specific products/customers we discussed")
            
        # Result-based suggestions
        if result.get("success") and result.get("data"):
            suggestions.append("Can you explain what this data means for our business strategy?")
            suggestions.append("What are the next steps based on this analysis?")
        
        return suggestions[:3]  # Return top 3 suggestions
    
    def get_conversation_summary(self, session_id: str) -> Dict[str, Any]:
        """Get a summary of the conversation"""
        context = self.get_or_create_context(session_id)
        
        return {
            "message_count": len(context.messages),
            "current_topic": context.current_topic,
            "mentioned_entities": context.mentioned_entities,
            "tools_used": list(set([msg.get("tool_used") for msg in context.messages if msg.get("tool_used")])),
            "conversation_duration": self._calculate_conversation_duration(context)
        }
    
    def _calculate_conversation_duration(self, context: ChatContext) -> str:
        """Calculate how long the conversation has been going"""
        if not context.messages:
            return "0 minutes"
            
        start_time = context.messages[0]["timestamp"]
        end_time = context.messages[-1]["timestamp"]
        duration = end_time - start_time
        
        if duration.total_seconds() < 60:
            return f"{int(duration.total_seconds())} seconds"
        elif duration.total_seconds() < 3600:
            return f"{int(duration.total_seconds() // 60)} minutes"
        else:
            hours = int(duration.total_seconds() // 3600)
            minutes = int((duration.total_seconds() % 3600) // 60)
            return f"{hours}h {minutes}m"