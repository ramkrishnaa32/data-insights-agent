"""
Natural Language Processing Tools for AI Assistant
Provides NLP capabilities for understanding queries and generating reports
"""

import logging
import json
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, date, timedelta
from assistant_tools.tools.analytics_tools import AnalyticsTools
from assistant_tools.api_client import APIClient
from assistant_tools.openai_client import OpenAIClient

logger = logging.getLogger(__name__)

class NLPTools:
    """Natural language processing and report generation tools"""
    
    def __init__(self, api_client: Optional[APIClient] = None):
        """Initialize NLP tools"""
        self.client = api_client or APIClient()
        self.analytics = AnalyticsTools(self.client)
        self.ai_client = OpenAIClient()
        
    def answer_business_question(self, question: str) -> Dict[str, Any]:
        """
        Interpret natural language business questions and provide data-driven answers
        
        Args:
            question: Natural language question about the business
            
        Returns:
            Dictionary with answer and supporting data
        """
        try:
            question_lower = question.lower()
            answer = None
            supporting_data = {}
            data_source = None
            
            # Revenue and sales questions
            if any(word in question_lower for word in ["revenue", "sales", "income", "earnings"]):
                summary = self.client.get_sales_summary()
                if summary["success"]:
                    data = summary["data"]
                    supporting_data = data
                    data_source = "sales_summary"
                    
                    if "total" in question_lower or "much" in question_lower:
                        answer = f"Total revenue is ${data.get('total_revenue', 0):,.2f}"
                    elif "average" in question_lower:
                        answer = f"Average order value is ${data.get('average_order_value', 0):,.2f}"
                    else:
                        answer = self._format_sales_summary(data)
                        
            # Customer questions
            elif any(word in question_lower for word in ["customer", "client", "buyer"]):
                if "top" in question_lower or "best" in question_lower:
                    result = self.client.get_top_customers(limit=5)
                    if result["success"]:
                        customers = result["data"]
                        supporting_data = {"top_customers": customers}
                        data_source = "top_customers"
                        if customers:
                            answer = f"Top customer is {customers[0].get('customer_name')} with ${customers[0].get('total_spent', 0):,.2f} in purchases"
                            
                elif "how many" in question_lower or "count" in question_lower:
                    summary = self.client.get_sales_summary()
                    if summary["success"]:
                        total = summary["data"].get("total_customers", 0)
                        answer = f"There are {total} total customers"
                        supporting_data = {"total_customers": total}
                        data_source = "customer_count"
                        
            # Product questions  
            elif any(word in question_lower for word in ["product", "item", "inventory"]):
                if "top" in question_lower or "best" in question_lower or "selling" in question_lower:
                    result = self.client.get_top_products(limit=5)
                    if result["success"]:
                        products = result["data"]
                        supporting_data = {"top_products": products}
                        data_source = "top_products"
                        if products:
                            answer = f"Best selling product is {products[0].get('product_name')} with {products[0].get('total_quantity_sold')} units sold"
                            
                elif "low stock" in question_lower or "out of stock" in question_lower:
                    result = self.client.get_low_stock_products()
                    if result["success"]:
                        products = result["data"]
                        supporting_data = {"low_stock_products": products[:10]}
                        data_source = "low_stock"
                        answer = f"There are {len(products)} products with low stock levels"
                        
            # Employee questions
            elif any(word in question_lower for word in ["employee", "staff", "worker", "salesperson"]):
                if "performance" in question_lower or "top" in question_lower or "best" in question_lower:
                    result = self.client.get_employee_performance()
                    if result["success"]:
                        employees = result["data"]
                        if employees:
                            top_emp = max(employees, key=lambda x: x.get("total_sales", 0))
                            supporting_data = {"top_performer": top_emp, "all_employees": employees[:5]}
                            data_source = "employee_performance"
                            answer = f"Top performer is {top_emp.get('employee_name')} with ${top_emp.get('total_sales', 0):,.2f} in sales"
                            
            # Order questions
            elif any(word in question_lower for word in ["order", "purchase", "transaction"]):
                summary = self.client.get_sales_summary()
                if summary["success"]:
                    data = summary["data"]
                    supporting_data = data
                    data_source = "order_summary"
                    
                    if "pending" in question_lower:
                        answer = f"There are {data.get('pending_orders', 0)} pending orders"
                    elif "total" in question_lower or "how many" in question_lower:
                        answer = f"Total orders: {data.get('total_orders', 0)}"
                    elif "shipped" in question_lower:
                        answer = f"There are {data.get('shipped_orders', 0)} shipped orders"
                        
            # Category questions
            elif "category" in question_lower or "categories" in question_lower:
                result = self.client.get_sales_by_category()
                if result["success"]:
                    categories = result["data"]
                    supporting_data = {"categories": categories}
                    data_source = "category_sales"
                    if categories:
                        top_cat = max(categories, key=lambda x: x.get("revenue", 0))
                        answer = f"Top category is {top_cat.get('category')} with ${top_cat.get('revenue', 0):,.2f} in revenue"
                        
            # Use AI for complex questions that don't match patterns
            if answer is None:
                # Try to get relevant data first
                exec_summary = self.analytics.generate_executive_summary()
                context_data = {}
                if exec_summary["success"]:
                    context_data = exec_summary["executive_summary"]
                    
                # Use AI to answer the question
                ai_answer = self.ai_client.answer_business_question(question, context_data)
                answer = ai_answer
                supporting_data = context_data
                data_source = "ai_generated"
                    
            return {
                "success": True if answer else False,
                "question": question,
                "answer": answer or "I couldn't find specific data to answer that question",
                "supporting_data": supporting_data,
                "data_source": data_source,
                "follow_up_suggestions": self._suggest_follow_ups(question_lower)
            }
            
        except Exception as e:
            logger.error(f"Error answering business question: {e}")
            return {
                "success": False,
                "error": str(e),
                "question": question
            }
            
    def generate_report(
        self,
        report_type: str = "executive",
        format_type: str = "detailed"
    ) -> Dict[str, Any]:
        """
        Generate formatted business reports using AI
        
        Args:
            report_type: Type of report (executive, sales, inventory, customer)
            format_type: Format style (summary, detailed, bullets)
            
        Returns:
            Dictionary with AI-generated formatted report
        """
        try:
            # Gather relevant data based on report type
            data = {}
            
            if report_type == "executive":
                summary = self.analytics.generate_executive_summary()
                if summary["success"]:
                    data = summary["executive_summary"]
                    
            elif report_type == "sales":
                trends = self.analytics.analyze_sales_trends()
                performers = self.analytics.identify_top_performers()
                data = {
                    "sales_trends": trends.get("data") if trends["success"] else {},
                    "top_performers": performers.get("data") if performers["success"] else {}
                }
                
            elif report_type == "inventory":
                inventory = self.analytics.analyze_inventory_health()
                predictions = self.analytics.predict_inventory_needs()
                data = {
                    "inventory_health": inventory.get("data") if inventory["success"] else {},
                    "inventory_predictions": predictions.get("data") if predictions["success"] else {}
                }
                
            elif report_type == "customer":
                segments = self.analytics.customer_segmentation_analysis()
                data = segments.get("data") if segments["success"] else {}
            
            # Use AI to generate the report
            ai_report = self.ai_client.generate_report(data, report_type, format_type)
            
            return {
                "success": True,
                "report": {
                    "title": f"{report_type.title()} Business Report",
                    "content": ai_report,
                    "generated_at": datetime.now().isoformat(),
                    "format": format_type,
                    "report_type": report_type
                },
                "data_sources": list(data.keys()) if data else []
            }
            
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            return {
                "success": False,
                "error": str(e),
                "report_type": report_type
            }
            
    def explain_metrics(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert metrics into natural language explanations using AI
        
        Args:
            metrics: Dictionary of metrics to explain
            
        Returns:
            Dictionary with AI-generated explanations
        """
        try:
            # Use AI to explain metrics
            ai_explanation = self.ai_client.explain_metrics(metrics)
            
            return {
                "success": True,
                "metrics": metrics,
                "explanation": ai_explanation,
                "generated_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error explaining metrics: {e}")
            return {
                "success": False,
                "error": str(e)
            }
            
    def generate_insights(self, data_type: str, data: Any) -> List[str]:
        """
        Generate insights from various data types
        
        Args:
            data_type: Type of data (sales, customers, products, etc.)
            data: The data to analyze
            
        Returns:
            List of insights
        """
        insights = []
        
        try:
            if data_type == "sales" and isinstance(data, dict):
                revenue = data.get("total_revenue", 0)
                orders = data.get("total_orders", 0)
                avg_value = data.get("average_order_value", 0)
                
                if revenue > 0 and orders > 0:
                    insights.append(f"Generated ${revenue:,.2f} from {orders} orders")
                    
                if avg_value > 300:
                    insights.append("High-value transactions dominate sales")
                elif avg_value < 50:
                    insights.append("Focus on increasing average transaction value")
                    
            elif data_type == "customers" and isinstance(data, list):
                if len(data) > 0:
                    total_value = sum(c.get("total_spent", 0) for c in data)
                    avg_value = total_value / len(data) if len(data) > 0 else 0
                    
                    insights.append(f"Top {len(data)} customers generate ${total_value:,.2f}")
                    
                    if avg_value > 10000:
                        insights.append("High-value customer segment identified")
                        
            elif data_type == "products" and isinstance(data, list):
                if len(data) > 0:
                    total_sold = sum(p.get("total_quantity_sold", 0) for p in data)
                    insights.append(f"Top products account for {total_sold} units sold")
                    
                    # Check category concentration
                    categories = set(p.get("category") for p in data)
                    if len(categories) == 1:
                        insights.append(f"Sales concentrated in {categories.pop()} category")
                        
            elif data_type == "inventory" and isinstance(data, dict):
                out_of_stock = data.get("out_of_stock_products", 0)
                low_stock = data.get("low_stock_products", 0)
                
                if out_of_stock > 0:
                    insights.append(f"{out_of_stock} products need immediate restocking")
                    
                if low_stock > 10:
                    insights.append(f"{low_stock} products approaching reorder point")
                    
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            insights.append("Unable to generate insights from provided data")
            
        return insights if insights else ["No significant patterns identified"]
        
    # Helper methods for formatting
    
    def _format_sales_summary(self, data: Dict[str, Any]) -> str:
        """Format sales summary data"""
        parts = []
        if "total_revenue" in data:
            parts.append(f"Revenue: ${data['total_revenue']:,.2f}")
        if "total_orders" in data:
            parts.append(f"Orders: {data['total_orders']}")
        if "average_order_value" in data:
            parts.append(f"AOV: ${data['average_order_value']:,.2f}")
        return " | ".join(parts) if parts else "No sales data available"
        
    def _format_kpis(self, kpis: Dict[str, Any]) -> str:
        """Format KPIs for report"""
        lines = []
        for key, value in kpis.items():
            formatted_key = key.replace("_", " ").title()
            lines.append(f"• {formatted_key}: {value}")
        return "\n".join(lines)
        
    def _format_list(self, items: List[str], numbered: bool = False) -> str:
        """Format list items"""
        if numbered:
            return "\n".join([f"{i+1}. {item}" for i, item in enumerate(items)])
        else:
            return "\n".join([f"• {item}" for item in items])
            
    def _format_top_performers(self, data: Dict[str, Any]) -> str:
        """Format top performers data"""
        lines = []
        
        if data.get("top_employees"):
            lines.append("Top Employees:")
            for emp in data["top_employees"][:3]:
                lines.append(f"  • {emp.get('employee_name')}: ${emp.get('total_sales', 0):,.2f}")
                
        if data.get("top_customers"):
            lines.append("\nTop Customers:")
            for cust in data["top_customers"][:3]:
                lines.append(f"  • {cust.get('customer_name')}: ${cust.get('total_spent', 0):,.2f}")
                
        return "\n".join(lines)
        
    def _format_inventory_summary(self, data: Dict[str, Any]) -> str:
        """Format inventory summary"""
        lines = [
            f"Total Products: {data.get('total_products', 0)}",
            f"Total Stock: {data.get('total_stock_units', 0):,} units",
            f"Out of Stock: {data.get('out_of_stock_products', 0)} products",
            f"Low Stock: {data.get('low_stock_products', 0)} products"
        ]
        return "\n".join(lines)
        
    def _format_predictions(self, data: Dict[str, Any]) -> str:
        """Format inventory predictions"""
        lines = [f"Forecast Period: {data.get('forecast_period', 'N/A')}"]
        
        if data.get("summary"):
            summary = data["summary"]
            lines.append(f"Critical Items: {summary.get('critical_items', 0)}")
            lines.append(f"Low Stock Items: {summary.get('low_stock_items', 0)}")
            
        return "\n".join(lines)
        
    def _format_customer_segments(self, data: Dict[str, Any]) -> str:
        """Format customer segmentation data"""
        lines = [f"Total Customers: {data.get('total_customers', 0)}"]
        
        if data.get("segments"):
            segments = data["segments"]
            
            if segments.get("customer_type"):
                lines.append("\nBy Type:")
                for ctype, count in segments["customer_type"].items():
                    lines.append(f"  • {ctype}: {count}")
                    
            if segments.get("activity"):
                lines.append("\nBy Activity:")
                lines.append(f"  • Active: {segments['activity'].get('active', 0)}")
                lines.append(f"  • Inactive: {segments['activity'].get('inactive', 0)}")
                
        return "\n".join(lines)
        
    def _suggest_follow_ups(self, original_question: str) -> List[str]:
        """Suggest follow-up questions based on the original question"""
        suggestions = []
        
        if "revenue" in original_question or "sales" in original_question:
            suggestions.extend([
                "What are the top selling products?",
                "Which customers generate the most revenue?",
                "How is sales performance by category?"
            ])
        elif "customer" in original_question:
            suggestions.extend([
                "What is the customer retention rate?",
                "Which regions have the most customers?",
                "What are the customer segments?"
            ])
        elif "product" in original_question:
            suggestions.extend([
                "Which products need restocking?",
                "What are the sales trends by category?",
                "Which products have the highest margin?"
            ])
        elif "employee" in original_question:
            suggestions.extend([
                "Who are the top performing salespeople?",
                "What is the average sales per employee?",
                "How does performance vary by department?"
            ])
            
        return suggestions[:3]  # Return top 3 suggestions


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    nlp = NLPTools()
    
    # Test answering questions
    questions = [
        "What is our total revenue?",
        "Who is our best customer?",
        "Which products are low on stock?",
        "How many pending orders do we have?"
    ]
    
    for q in questions:
        answer = nlp.answer_business_question(q)
        print(f"\nQ: {q}")
        print(f"A: {answer.get('answer', 'No answer')}")
        
    # Test report generation
    report = nlp.generate_report(report_type="executive", format_type="summary")
    print("\n\nExecutive Report:", json.dumps(report, indent=2))