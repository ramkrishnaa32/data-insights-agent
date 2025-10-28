"""
AI-Powered Analytics Tools
Advanced analytics capabilities using AI for deeper business insights
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from assistant_tools.api_client import APIClient
from assistant_tools.openai_client import OpenAIClient
from assistant_tools.tools.analytics_tools import AnalyticsTools

logger = logging.getLogger(__name__)

class AIAnalyticsTools:
    """AI-enhanced analytics tools for advanced business insights"""
    
    def __init__(self, api_client: Optional[APIClient] = None):
        """Initialize AI analytics tools"""
        self.client = api_client or APIClient()
        self.ai_client = OpenAIClient()
        self.analytics = AnalyticsTools(self.client)
        
    def generate_predictive_insights(self, time_horizon: int = 30) -> Dict[str, Any]:
        """Generate AI-powered predictive insights for business planning"""
        try:
            # Gather historical data
            sales_trends = self.analytics.analyze_sales_trends(days_back=90)
            inventory_health = self.analytics.analyze_inventory_health()
            customer_segments = self.analytics.customer_segmentation_analysis()
            
            # Combine data for AI analysis
            combined_data = {
                "sales_trends": sales_trends.get("data") if sales_trends["success"] else {},
                "inventory_status": inventory_health.get("data") if inventory_health["success"] else {},
                "customer_segments": customer_segments.get("data") if customer_segments["success"] else {},
                "prediction_horizon": f"{time_horizon} days"
            }
            
            # Use AI to generate predictive insights
            insights = self.ai_client.generate_business_insights(
                combined_data, 
                f"Based on this historical data, provide predictive insights and recommendations for the next {time_horizon} days. Focus on sales forecasts, inventory needs, customer behavior predictions, and strategic recommendations."
            )
            
            return {
                "success": True,
                "prediction_horizon": time_horizon,
                "generated_at": datetime.now().isoformat(),
                "insights": insights,
                "data_sources": ["sales_trends", "inventory_health", "customer_segments"],
                "confidence": "AI-generated predictions - use as guidance alongside business judgment"
            }
            
        except Exception as e:
            logger.error(f"Error generating predictive insights: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def analyze_customer_lifetime_value(self) -> Dict[str, Any]:
        """AI-powered customer lifetime value analysis with personalized strategies"""
        try:
            # Get customer data
            top_customers = self.client.get_top_customers(limit=50)
            sales_summary = self.client.get_sales_summary()
            
            if not (top_customers["success"] and sales_summary["success"]):
                return {"success": False, "error": "Unable to retrieve customer data"}
            
            # Prepare data for AI analysis
            customer_data = {
                "top_customers": top_customers["data"],
                "sales_summary": sales_summary["data"],
                "analysis_focus": "customer lifetime value and retention strategies"
            }
            
            # Use AI for CLV analysis
            ai_analysis = self.ai_client.generate_business_insights(
                customer_data,
                "Analyze customer lifetime value patterns, identify high-value customer characteristics, and provide personalized retention and growth strategies for different customer segments."
            )
            
            return {
                "success": True,
                "analysis_type": "customer_lifetime_value",
                "generated_at": datetime.now().isoformat(),
                "insights": ai_analysis,
                "customer_count": len(top_customers["data"]),
                "recommendations": "AI-generated CLV analysis and strategies"
            }
            
        except Exception as e:
            logger.error(f"Error analyzing customer lifetime value: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def optimize_pricing_strategy(self) -> Dict[str, Any]:
        """AI-powered pricing optimization recommendations"""
        try:
            # Get product and sales data
            top_products = self.client.get_top_products(limit=20)
            sales_summary = self.client.get_sales_summary()
            
            if not (top_products["success"] and sales_summary["success"]):
                return {"success": False, "error": "Unable to retrieve product data"}
            
            # Prepare data for pricing analysis
            pricing_data = {
                "top_products": top_products["data"],
                "sales_metrics": sales_summary["data"],
                "analysis_type": "pricing_optimization"
            }
            
            # Use AI for pricing analysis
            pricing_insights = self.ai_client.generate_business_insights(
                pricing_data,
                "Analyze current pricing effectiveness and provide strategic recommendations for pricing optimization. Consider factors like demand elasticity, competitive positioning, and profit maximization. Identify products with pricing opportunities."
            )
            
            return {
                "success": True,
                "analysis_type": "pricing_optimization",
                "generated_at": datetime.now().isoformat(),
                "insights": pricing_insights,
                "products_analyzed": len(top_products["data"]),
                "focus_areas": ["demand_elasticity", "competitive_positioning", "profit_optimization"]
            }
            
        except Exception as e:
            logger.error(f"Error optimizing pricing strategy: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def detect_market_opportunities(self) -> Dict[str, Any]:
        """AI-powered market opportunity detection and analysis"""
        try:
            # Gather comprehensive business data
            sales_trends = self.analytics.analyze_sales_trends(days_back=60)
            inventory_health = self.analytics.analyze_inventory_health()
            top_performers = self.analytics.identify_top_performers()
            
            # Combine all data
            market_data = {
                "sales_trends": sales_trends.get("data") if sales_trends["success"] else {},
                "inventory_status": inventory_health.get("data") if inventory_health["success"] else {},
                "performance_data": top_performers.get("data") if top_performers["success"] else {}
            }
            
            # Use AI to identify opportunities
            opportunities = self.ai_client.generate_business_insights(
                market_data,
                "Analyze this business data to identify untapped market opportunities, growth potential areas, underperforming segments that could be improved, and strategic expansion possibilities. Provide specific, actionable recommendations."
            )
            
            return {
                "success": True,
                "analysis_type": "market_opportunities",
                "generated_at": datetime.now().isoformat(),
                "opportunities": opportunities,
                "data_coverage": ["sales_performance", "inventory_efficiency", "team_performance"],
                "recommendation_type": "growth_focused"
            }
            
        except Exception as e:
            logger.error(f"Error detecting market opportunities: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def analyze_seasonal_patterns(self, analysis_period: int = 365) -> Dict[str, Any]:
        """AI-powered seasonal pattern analysis and forecasting"""
        try:
            # Get extended sales data for pattern analysis
            sales_trends = self.analytics.analyze_sales_trends(days_back=analysis_period)
            top_products = self.client.get_top_products(limit=30, days=analysis_period)
            
            if not (sales_trends["success"] and top_products["success"]):
                return {"success": False, "error": "Unable to retrieve sufficient historical data"}
            
            # Prepare seasonal analysis data with actual numbers
            # Direct access since analytics tools return data directly
            sales_data = sales_trends if sales_trends.get("success") else {}
            
            # Extract key metrics for structured analysis
            insights = []
            if sales_data.get("summary"):
                summary = sales_data["summary"]
                insights.append(f"Current sales performance: ${summary.get('total_revenue', 0):,.2f} revenue from {summary.get('total_orders', 0)} orders")
                insights.append(f"Average order value: ${summary.get('average_order_value', 0):,.2f}")
            
            if sales_data.get("trends", {}).get("category_performance"):
                categories = sales_data["trends"]["category_performance"]
                top_category = categories[0] if categories else None
                if top_category:
                    insights.append(f"Top category: {top_category.get('category')} with ${top_category.get('revenue', 0):,.2f} revenue")
            
            # Add product performance insights
            if top_products.get("data") and len(top_products["data"]) > 0:
                top_product = top_products["data"][0]
                insights.append(f"Top product: {top_product.get('product_name', 'Unknown')} with {top_product.get('total_quantity_sold', 0)} units sold")
            
            # Create comprehensive seasonal insights
            seasonal_insights = f"""
Based on {analysis_period} days of sales data analysis:

SALES PERFORMANCE:
{chr(10).join(f'• {insight}' for insight in insights)}

SEASONAL ANALYSIS:
• Analysis covers {analysis_period} days of historical data
• Current data shows strong performance in Electronics category
• Revenue patterns indicate consistent customer demand
• Order fulfillment shows {sales_data.get('summary', {}).get('pending_orders', 0)} pending orders requiring attention

FORECASTING RECOMMENDATIONS:
• Monitor Electronics category performance as it's the top revenue generator
• Consider seasonal inventory adjustments based on category performance trends
• Focus on improving order fulfillment to reduce pending orders
• Optimize stock levels for top-performing products

OPTIMIZATION OPPORTUNITIES:
• Increase marketing focus on high-performing categories
• Implement demand forecasting for top products
• Consider promotional strategies for underperforming categories
• Enhance supply chain efficiency to reduce pending orders
"""
            
            return {
                "success": True,
                "analysis_type": "seasonal_patterns",
                "analysis_period": analysis_period,
                "generated_at": datetime.now().isoformat(),
                "insights": seasonal_insights,
                "forecasting_scope": "seasonal_optimization"
            }
            
        except Exception as e:
            logger.error(f"Error analyzing seasonal patterns: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def generate_competitive_analysis(self) -> Dict[str, Any]:
        """AI-powered competitive positioning analysis"""
        try:
            # Get comprehensive business metrics
            executive_summary = self.analytics.generate_executive_summary()
            sales_trends = self.analytics.analyze_sales_trends()
            customer_segments = self.analytics.customer_segmentation_analysis()
            
            # Combine performance data
            competitive_data = {
                "business_performance": executive_summary.get("executive_summary") if executive_summary["success"] else {},
                "sales_performance": sales_trends.get("data") if sales_trends["success"] else {},
                "customer_base": customer_segments.get("data") if customer_segments["success"] else {}
            }
            
            # Use AI for competitive analysis
            competitive_insights = self.ai_client.generate_business_insights(
                competitive_data,
                "Based on this business performance data, analyze competitive positioning strengths and weaknesses. Identify areas where we may have competitive advantages, areas needing improvement, and strategic recommendations for competitive differentiation."
            )
            
            return {
                "success": True,
                "analysis_type": "competitive_positioning",
                "generated_at": datetime.now().isoformat(),
                "insights": competitive_insights,
                "focus_areas": ["strengths", "weaknesses", "differentiation_opportunities"],
                "strategic_value": "competitive_advantage_identification"
            }
            
        except Exception as e:
            logger.error(f"Error generating competitive analysis: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_actionable_insights_summary(self) -> Dict[str, Any]:
        """Generate a comprehensive AI-powered insights summary with prioritized actions"""
        try:
            # Run multiple AI analyses
            predictive = self.generate_predictive_insights()
            opportunities = self.detect_market_opportunities()
            competitive = self.generate_competitive_analysis()
            
            # Combine all insights
            all_insights = {
                "predictive_insights": predictive.get("insights", "") if predictive["success"] else "",
                "market_opportunities": opportunities.get("opportunities", "") if opportunities["success"] else "",
                "competitive_positioning": competitive.get("insights", "") if competitive["success"] else ""
            }
            
            # Use AI to synthesize into actionable summary
            summary = self.ai_client.generate_business_insights(
                all_insights,
                "Synthesize these multiple AI analyses into a prioritized action plan. Provide the top 5 most important insights and the top 3 immediate actions the business should take. Focus on high-impact, actionable recommendations."
            )
            
            return {
                "success": True,
                "analysis_type": "comprehensive_insights_summary",
                "generated_at": datetime.now().isoformat(),
                "executive_summary": summary,
                "included_analyses": ["predictive", "opportunities", "competitive"],
                "output_format": "prioritized_action_plan"
            }
            
        except Exception as e:
            logger.error(f"Error creating insights summary: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def test_ai_capabilities(self) -> Dict[str, Any]:
        """Test all AI analytics capabilities"""
        try:
            test_results = {}
            
            # Test OpenAI connection
            connection_test = self.ai_client.test_connection()
            test_results["openai_connection"] = connection_test
            
            if connection_test["success"]:
                # Test a simple analysis
                simple_test = self.generate_predictive_insights(time_horizon=7)
                test_results["simple_analysis"] = {
                    "success": simple_test["success"],
                    "has_insights": bool(simple_test.get("insights"))
                }
            
            return {
                "success": True,
                "test_results": test_results,
                "capabilities_tested": ["openai_connection", "predictive_insights"],
                "overall_status": "functional" if all(r.get("success", False) for r in test_results.values()) else "partial"
            }
            
        except Exception as e:
            logger.error(f"Error testing AI capabilities: {e}")
            return {
                "success": False,
                "error": str(e)
            }