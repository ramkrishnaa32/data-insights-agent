"""
OpenAI Client for AI-powered insights and natural language processing
"""

import os
import logging
from typing import Dict, Any, List, Optional, Union
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class OpenAIClient:
    """OpenAI client for generating business insights and processing natural language"""
    
    def __init__(self):
        """Initialize OpenAI client with API credentials"""
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.project_id = os.getenv("OPENAI_PROJECT_ID")
        self.org_id = os.getenv("OPENAI_ORG_ID")
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
            
        self.client = OpenAI(
            api_key=self.api_key,
            organization=self.org_id,
            project=self.project_id
        )
        
        logger.info("OpenAI client initialized successfully")
    
    def generate_business_insights(self, data: Dict[str, Any], question: Optional[str] = None) -> str:
        """Generate business insights from data using GPT-4"""
        try:
            # Prepare context from data
            context = self._prepare_data_context(data)
            
            # Create prompt based on whether there's a specific question
            if question:
                prompt = f"""
                As a business analyst, analyze the following data and answer the specific question.
                
                Question: {question}
                
                Data Context:
                {context}
                
                Please provide a clear, actionable answer with relevant insights and recommendations.
                """
            else:
                prompt = f"""
                As a business analyst, analyze the following business data and provide key insights, trends, and actionable recommendations.
                
                Data:
                {context}
                
                Please provide:
                1. Key insights and trends
                2. Areas of concern or opportunity
                3. Actionable recommendations
                4. Potential next steps
                
                Keep the analysis concise but comprehensive.
                """
            
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert business analyst with deep knowledge of sales, inventory, and customer analytics. Provide clear, actionable insights based on data."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error generating business insights: {e}")
            return f"Error generating insights: {str(e)}"
    
    def explain_metrics(self, metrics: Dict[str, Any]) -> str:
        """Convert business metrics into natural language explanations"""
        try:
            metrics_text = self._format_metrics_for_prompt(metrics)
            
            prompt = f"""
            Explain the following business metrics in clear, natural language. Provide context about what these numbers mean for the business and highlight any significant trends or patterns.
            
            Metrics:
            {metrics_text}
            
            Please provide:
            1. Clear explanations of what each metric means
            2. Business impact and significance
            3. Trends or patterns to note
            4. Areas that may need attention
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a business metrics expert who explains complex data in simple, actionable terms for business stakeholders."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error explaining metrics: {e}")
            return f"Error explaining metrics: {str(e)}"
    
    def generate_report(self, data: Dict[str, Any], report_type: str = "executive", format_type: str = "detailed") -> str:
        """Generate formatted business reports"""
        try:
            context = self._prepare_data_context(data)
            
            format_instructions = {
                "summary": "Provide a concise 3-4 bullet point summary",
                "detailed": "Provide a comprehensive analysis with sections and subsections", 
                "bullets": "Present all information in bullet point format"
            }
            
            report_focus = {
                "executive": "high-level strategic insights for executives",
                "sales": "detailed sales performance analysis",
                "inventory": "inventory management and optimization insights",
                "customer": "customer behavior and segmentation analysis"
            }
            
            prompt = f"""
            Generate a {report_type} business report focusing on {report_focus.get(report_type, 'general business analysis')}.
            
            Format: {format_instructions.get(format_type, 'detailed analysis')}
            
            Data Context:
            {context}
            
            Please structure the report appropriately for a {report_type} audience with {format_type} formatting.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": f"You are a professional business report writer specializing in {report_type} reports. Write clear, actionable reports that provide value to business stakeholders."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1200,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            return f"Error generating report: {str(e)}"
    
    def answer_business_question(self, question: str, context_data: Optional[Dict[str, Any]] = None) -> str:
        """Answer specific business questions using available data"""
        try:
            context = ""
            if context_data:
                context = f"Available Data Context:\n{self._prepare_data_context(context_data)}\n\n"
            
            prompt = f"""
            {context}Question: {question}
            
            Please provide a clear, data-driven answer to this business question. If specific data is not available, explain what information would be needed to provide a complete answer.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a knowledgeable business advisor who provides clear, practical answers to business questions based on available data and business best practices."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error answering business question: {e}")
            return f"Error processing question: {str(e)}"
    
    def _prepare_data_context(self, data: Dict[str, Any]) -> str:
        """Prepare data context for AI prompts"""
        if not data:
            return "No data available"
        
        context_parts = []
        
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                context_parts.append(f"{key}: {str(value)[:500]}...")  # Truncate long data
            else:
                context_parts.append(f"{key}: {value}")
        
        return "\n".join(context_parts)
    
    def _format_metrics_for_prompt(self, metrics: Dict[str, Any]) -> str:
        """Format metrics dictionary for AI prompt"""
        formatted = []
        
        for key, value in metrics.items():
            if isinstance(value, dict):
                sub_metrics = [f"  {k}: {v}" for k, v in value.items()]
                formatted.append(f"{key}:\n" + "\n".join(sub_metrics))
            else:
                formatted.append(f"{key}: {value}")
        
        return "\n".join(formatted)
    
    def test_connection(self) -> Dict[str, Any]:
        """Test OpenAI API connection"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=10
            )
            
            return {
                "success": True,
                "message": "OpenAI API connection successful",
                "model_used": "gpt-3.5-turbo"
            }
            
        except Exception as e:
            logger.error(f"OpenAI connection test failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }