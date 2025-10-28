"""
Business Intelligence and Analytics Tools for AI Assistant
Provides intelligent analysis and insights using the Sales API
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, date, timedelta
from assistant_tools.api_client import APIClient

logger = logging.getLogger(__name__)

class AnalyticsTools:
    """Analytics and business intelligence tools"""
    
    def __init__(self, api_client: Optional[APIClient] = None):
        """Initialize analytics tools with API client"""
        self.client = api_client or APIClient()
        
    def analyze_sales_trends(self, days_back: int = 30) -> Dict[str, Any]:
        """
        Analyze sales trends and provide insights
        
        Args:
            days_back: Number of days to analyze
            
        Returns:
            Dictionary with trend analysis and insights
        """
        try:
            # Get overall sales summary
            summary_result = self.client.get_sales_summary()
            if not summary_result["success"]:
                return {"success": False, "error": "Failed to fetch sales summary"}
                
            summary = summary_result["data"]
            
            # Get top products for the period
            top_products_result = self.client.get_top_products(limit=10, days=days_back)
            if not top_products_result["success"]:
                top_products = []
            else:
                top_products = top_products_result["data"]
                
            # Get sales by category
            category_result = self.client.get_sales_by_category()
            if not category_result["success"]:
                category_sales = []
            else:
                category_sales = category_result["data"]
                
            # Generate insights
            insights = []
            
            # Revenue insights
            avg_order_value = summary.get("average_order_value", 0)
            total_revenue = summary.get("total_revenue", 0)
            
            if avg_order_value > 0:
                if avg_order_value > 500:
                    insights.append(f"High average order value of ${avg_order_value:.2f} indicates strong customer purchasing power")
                elif avg_order_value < 100:
                    insights.append(f"Low average order value of ${avg_order_value:.2f} suggests opportunity for upselling")
                    
            # Order status insights
            pending_orders = summary.get("pending_orders", 0)
            total_orders = summary.get("total_orders", 1)
            pending_ratio = pending_orders / total_orders if total_orders > 0 else 0
            
            if pending_ratio > 0.2:
                insights.append(f"High pending order ratio ({pending_ratio:.1%}) - consider reviewing fulfillment process")
                
            # Top products insights
            if top_products:
                best_seller = top_products[0]
                insights.append(f"Best selling product: {best_seller.get('product_name')} with {best_seller.get('total_quantity_sold')} units sold")
                
                # Check for concentration risk
                if len(top_products) >= 3:
                    top_3_revenue = sum(p.get("total_revenue", 0) for p in top_products[:3])
                    if total_revenue > 0:
                        concentration = top_3_revenue / total_revenue
                        if concentration > 0.5:
                            insights.append(f"Revenue highly concentrated in top 3 products ({concentration:.1%}) - consider diversification")
                            
            # Category insights
            if category_sales:
                top_category = max(category_sales, key=lambda x: x.get("revenue", 0))
                insights.append(f"Top performing category: {top_category.get('category')} with ${top_category.get('revenue', 0):,.2f} in revenue")
                
            return {
                "success": True,
                "summary": summary,
                "trends": {
                    "top_products": top_products[:5],
                    "category_performance": category_sales,
                    "pending_order_ratio": pending_ratio
                },
                "insights": insights,
                "analysis_period": f"Last {days_back} days"
            }
            
        except Exception as e:
            logger.error(f"Error analyzing sales trends: {e}")
            return {"success": False, "error": str(e)}
            
    def identify_top_performers(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Identify top performing employees and customers
        
        Args:
            start_date: Start date for analysis (YYYY-MM-DD)
            end_date: End date for analysis (YYYY-MM-DD)
            
        Returns:
            Dictionary with top performers and insights
        """
        try:
            # Get employee performance
            emp_result = self.client.get_employee_performance(start_date, end_date)
            if not emp_result["success"]:
                employees = []
            else:
                employees = emp_result["data"]
                
            # Get top customers
            cust_result = self.client.get_top_customers(limit=10)
            if not cust_result["success"]:
                customers = []
            else:
                customers = cust_result["data"]
                
            insights = []
            recommendations = []
            
            # Analyze employee performance
            if employees:
                top_employee = max(employees, key=lambda x: x.get("total_sales", 0))
                avg_sales = sum(e.get("total_sales", 0) for e in employees) / len(employees)
                
                insights.append(f"Top performer: {top_employee.get('employee_name')} with ${top_employee.get('total_sales', 0):,.2f} in sales")
                
                # Find underperformers
                underperformers = [e for e in employees if e.get("total_sales", 0) < avg_sales * 0.5]
                if underperformers:
                    recommendations.append(f"Consider additional training for {len(underperformers)} underperforming employees")
                    
                # Department analysis
                dept_sales = {}
                for emp in employees:
                    dept = emp.get("department", "Unknown")
                    dept_sales[dept] = dept_sales.get(dept, 0) + emp.get("total_sales", 0)
                    
                if dept_sales:
                    top_dept = max(dept_sales.items(), key=lambda x: x[1])
                    insights.append(f"Top performing department: {top_dept[0]} with ${top_dept[1]:,.2f} in sales")
                    
            # Analyze customer performance
            if customers:
                top_customer = customers[0]
                insights.append(f"Top customer: {top_customer.get('customer_name')} with ${top_customer.get('total_spent', 0):,.2f} spent")
                
                # Customer type analysis
                business_customers = [c for c in customers if c.get("customer_type") == "Business"]
                individual_customers = [c for c in customers if c.get("customer_type") == "Individual"]
                
                if business_customers and individual_customers:
                    business_avg = sum(c.get("total_spent", 0) for c in business_customers) / len(business_customers)
                    individual_avg = sum(c.get("total_spent", 0) for c in individual_customers) / len(individual_customers)
                    
                    if business_avg > individual_avg * 2:
                        recommendations.append("Focus on B2B sales - business customers spend significantly more")
                    elif individual_avg > business_avg:
                        recommendations.append("Strong B2C performance - consider expanding consumer marketing")
                        
                # Retention insights
                high_value_customers = [c for c in customers if c.get("total_spent", 0) > 10000]
                if high_value_customers:
                    recommendations.append(f"Implement VIP program for {len(high_value_customers)} high-value customers")
                    
            return {
                "success": True,
                "top_employees": employees[:5] if employees else [],
                "top_customers": customers[:5] if customers else [],
                "insights": insights,
                "recommendations": recommendations,
                "analysis_period": f"{start_date or 'all time'} to {end_date or 'present'}"
            }
            
        except Exception as e:
            logger.error(f"Error identifying top performers: {e}")
            return {"success": False, "error": str(e)}
            
    def analyze_inventory_health(self) -> Dict[str, Any]:
        """
        Analyze inventory status and provide recommendations
        
        Returns:
            Dictionary with inventory analysis and recommendations
        """
        try:
            # Get inventory status
            inv_result = self.client.get_inventory_status()
            if not inv_result["success"]:
                return {"success": False, "error": "Failed to fetch inventory status"}
                
            inventory = inv_result["data"]
            
            # Get low stock products
            low_stock_result = self.client.get_low_stock_products()
            if not low_stock_result["success"]:
                low_stock = []
            else:
                low_stock = low_stock_result["data"]
                
            insights = []
            urgent_actions = []
            recommendations = []
            
            # Overall inventory health
            total_products = sum(cat.get("product_count", 0) for cat in inventory)
            total_stock = sum(cat.get("total_stock", 0) for cat in inventory)
            out_of_stock = sum(cat.get("out_of_stock_count", 0) for cat in inventory)
            low_stock_count = sum(cat.get("low_stock_count", 0) for cat in inventory)
            
            # Stock level insights
            if total_products > 0:
                out_of_stock_ratio = out_of_stock / total_products
                low_stock_ratio = low_stock_count / total_products
                
                if out_of_stock_ratio > 0.1:
                    urgent_actions.append(f"Critical: {out_of_stock} products ({out_of_stock_ratio:.1%}) are out of stock")
                    
                if low_stock_ratio > 0.2:
                    urgent_actions.append(f"Warning: {low_stock_count} products ({low_stock_ratio:.1%}) have low stock levels")
                    
                insights.append(f"Total inventory: {total_stock:,} units across {total_products} products")
                
            # Category-specific insights
            if inventory:
                # Find problematic categories
                for cat in inventory:
                    category = cat.get("category")
                    cat_out_of_stock = cat.get("out_of_stock_count", 0)
                    cat_products = cat.get("product_count", 1)
                    
                    if cat_products > 0:
                        cat_out_ratio = cat_out_of_stock / cat_products
                        if cat_out_ratio > 0.2:
                            urgent_actions.append(f"{category} category needs attention - {cat_out_ratio:.1%} products out of stock")
                            
                # Find overstocked categories
                avg_stock_per_product = total_stock / total_products if total_products > 0 else 0
                for cat in inventory:
                    category = cat.get("category")
                    cat_stock = cat.get("total_stock", 0)
                    cat_products = cat.get("product_count", 1)
                    
                    if cat_products > 0:
                        cat_avg = cat_stock / cat_products
                        if cat_avg > avg_stock_per_product * 2:
                            recommendations.append(f"Consider promotions for {category} - potentially overstocked")
                            
            # Specific product recommendations
            if low_stock:
                urgent_reorders = low_stock[:5]
                for product in urgent_reorders:
                    urgent_actions.append(f"Reorder {product.get('product_name')} - only {product.get('stock_quantity')} units left")
                    
            # Generate strategic recommendations
            if out_of_stock > 5:
                recommendations.append("Implement automated reordering system to prevent stockouts")
                
            if low_stock_count > 10:
                recommendations.append("Review and adjust reorder points for better inventory management")
                
            return {
                "success": True,
                "inventory_summary": {
                    "total_products": total_products,
                    "total_stock_units": total_stock,
                    "out_of_stock_products": out_of_stock,
                    "low_stock_products": low_stock_count
                },
                "category_breakdown": inventory,
                "urgent_actions": urgent_actions,
                "insights": insights,
                "recommendations": recommendations,
                "critical_products": low_stock[:10] if low_stock else []
            }
            
        except Exception as e:
            logger.error(f"Error analyzing inventory health: {e}")
            return {"success": False, "error": str(e)}
            
    def customer_segmentation_analysis(self) -> Dict[str, Any]:
        """
        Analyze customer segments and provide targeted recommendations
        
        Returns:
            Dictionary with customer segmentation and insights
        """
        try:
            # Get all customers
            cust_result = self.client.get_customers(limit=1000)
            if not cust_result["success"]:
                return {"success": False, "error": "Failed to fetch customers"}
                
            customers = cust_result["data"]
            
            # Get top customers for value analysis
            top_cust_result = self.client.get_top_customers(limit=100)
            if not top_cust_result["success"]:
                top_customers = []
            else:
                top_customers = top_cust_result["data"]
                
            segments = {
                "geographic": {},
                "customer_type": {},
                "value_tiers": {
                    "vip": [],
                    "high_value": [],
                    "medium_value": [],
                    "low_value": []
                },
                "activity": {
                    "active": 0,
                    "inactive": 0
                }
            }
            
            insights = []
            recommendations = []
            
            # Geographic segmentation
            for customer in customers:
                state = customer.get("state", "Unknown")
                segments["geographic"][state] = segments["geographic"].get(state, 0) + 1
                
                # Customer type segmentation
                ctype = customer.get("customer_type", "Unknown")
                segments["customer_type"][ctype] = segments["customer_type"].get(ctype, 0) + 1
                
                # Activity segmentation
                if customer.get("is_active", False):
                    segments["activity"]["active"] += 1
                else:
                    segments["activity"]["inactive"] += 1
                    
            # Value-based segmentation
            if top_customers:
                for customer in top_customers:
                    total_spent = customer.get("total_spent", 0)
                    if total_spent > 50000:
                        segments["value_tiers"]["vip"].append(customer)
                    elif total_spent > 20000:
                        segments["value_tiers"]["high_value"].append(customer)
                    elif total_spent > 5000:
                        segments["value_tiers"]["medium_value"].append(customer)
                    else:
                        segments["value_tiers"]["low_value"].append(customer)
                        
            # Generate insights
            total_customers = len(customers)
            if total_customers > 0:
                # Geographic insights
                top_states = sorted(segments["geographic"].items(), key=lambda x: x[1], reverse=True)[:3]
                insights.append(f"Top markets: {', '.join([f'{state} ({count} customers)' for state, count in top_states])}")
                
                # Customer type insights
                business_count = segments["customer_type"].get("Business", 0)
                individual_count = segments["customer_type"].get("Individual", 0)
                
                if business_count > 0 and individual_count > 0:
                    b2b_ratio = business_count / total_customers
                    if b2b_ratio > 0.3:
                        insights.append(f"Strong B2B presence: {b2b_ratio:.1%} of customers are businesses")
                    else:
                        insights.append(f"B2C focused: {(1-b2b_ratio):.1%} of customers are individuals")
                        
                # Activity insights
                inactive_ratio = segments["activity"]["inactive"] / total_customers
                if inactive_ratio > 0.3:
                    recommendations.append(f"Re-engagement campaign needed: {inactive_ratio:.1%} of customers are inactive")
                    
                # Value tier insights
                vip_count = len(segments["value_tiers"]["vip"])
                if vip_count > 0:
                    insights.append(f"{vip_count} VIP customers generate significant revenue")
                    recommendations.append(f"Implement VIP loyalty program for top {vip_count} customers")
                    
                # Geographic recommendations
                if len(segments["geographic"]) > 10:
                    underserved = [state for state, count in segments["geographic"].items() if count < 5]
                    if len(underserved) > 5:
                        recommendations.append(f"Consider targeted marketing in underserved states")
                        
            # Retention recommendations
            if segments["activity"]["inactive"] > 50:
                recommendations.append("Implement win-back campaign for inactive customers")
                
            return {
                "success": True,
                "total_customers": total_customers,
                "segments": {
                    "geographic": dict(sorted(segments["geographic"].items(), key=lambda x: x[1], reverse=True)[:10]),
                    "customer_type": segments["customer_type"],
                    "value_distribution": {
                        "vip": len(segments["value_tiers"]["vip"]),
                        "high_value": len(segments["value_tiers"]["high_value"]),
                        "medium_value": len(segments["value_tiers"]["medium_value"]),
                        "low_value": len(segments["value_tiers"]["low_value"])
                    },
                    "activity": segments["activity"]
                },
                "insights": insights,
                "recommendations": recommendations,
                "top_vip_customers": [
                    {
                        "name": c.get("customer_name"),
                        "total_spent": c.get("total_spent"),
                        "total_orders": c.get("total_orders")
                    }
                    for c in segments["value_tiers"]["vip"][:5]
                ]
            }
            
        except Exception as e:
            logger.error(f"Error in customer segmentation: {e}")
            return {"success": False, "error": str(e)}
            
    def predict_inventory_needs(self, days_ahead: int = 30) -> Dict[str, Any]:
        """
        Predict inventory needs based on sales patterns
        
        Args:
            days_ahead: Number of days to predict ahead
            
        Returns:
            Dictionary with inventory predictions and recommendations
        """
        try:
            # Get recent top products to understand velocity
            top_products_result = self.client.get_top_products(limit=20, days=30)
            if not top_products_result["success"]:
                return {"success": False, "error": "Failed to fetch product sales data"}
                
            top_products = top_products_result["data"]
            
            # Get current inventory status
            low_stock_result = self.client.get_low_stock_products()
            if not low_stock_result["success"]:
                low_stock = []
            else:
                low_stock = low_stock_result["data"]
                
            predictions = []
            urgent_orders = []
            recommendations = []
            
            # Calculate daily velocity for top products
            for product in top_products:
                product_name = product.get("product_name")
                units_sold_30d = product.get("total_quantity_sold", 0)
                daily_velocity = units_sold_30d / 30 if units_sold_30d > 0 else 0
                
                # Predict needs for the period
                predicted_demand = daily_velocity * days_ahead
                
                # Find current stock if in low stock list
                current_stock = None
                for ls_product in low_stock:
                    if ls_product.get("product_name") == product_name:
                        current_stock = ls_product.get("stock_quantity", 0)
                        break
                        
                prediction = {
                    "product": product_name,
                    "category": product.get("category"),
                    "daily_velocity": round(daily_velocity, 2),
                    "predicted_demand": round(predicted_demand),
                    "current_stock": current_stock
                }
                
                if current_stock is not None:
                    days_of_stock = current_stock / daily_velocity if daily_velocity > 0 else float('inf')
                    prediction["days_of_stock_remaining"] = round(days_of_stock, 1)
                    
                    if days_of_stock < 7:
                        urgent_orders.append(f"{product_name}: Only {days_of_stock:.1f} days of stock left")
                        prediction["status"] = "CRITICAL"
                    elif days_of_stock < 14:
                        prediction["status"] = "LOW"
                    else:
                        prediction["status"] = "OK"
                        
                    # Calculate reorder quantity
                    if days_of_stock < days_ahead:
                        reorder_qty = predicted_demand - current_stock
                        # Add 20% safety stock
                        reorder_qty = int(reorder_qty * 1.2)
                        prediction["recommended_reorder_qty"] = reorder_qty
                        
                predictions.append(prediction)
                
            # Generate insights and recommendations
            critical_items = [p for p in predictions if p.get("status") == "CRITICAL"]
            low_items = [p for p in predictions if p.get("status") == "LOW"]
            
            if critical_items:
                recommendations.append(f"Immediate action required for {len(critical_items)} products")
                
            if low_items:
                recommendations.append(f"Plan reorders for {len(low_items)} products within 2 weeks")
                
            # Category-level recommendations
            category_velocity = {}
            for product in top_products:
                cat = product.get("category")
                if cat:
                    category_velocity[cat] = category_velocity.get(cat, 0) + product.get("total_quantity_sold", 0)
                    
            if category_velocity:
                fastest_moving = max(category_velocity.items(), key=lambda x: x[1])
                recommendations.append(f"Increase safety stock for {fastest_moving[0]} category (highest velocity)")
                
            return {
                "success": True,
                "forecast_period": f"Next {days_ahead} days",
                "predictions": predictions[:15],  # Top 15 products
                "urgent_reorders": urgent_orders,
                "summary": {
                    "critical_items": len(critical_items),
                    "low_stock_items": len(low_items),
                    "total_predicted_demand": sum(p.get("predicted_demand", 0) for p in predictions)
                },
                "recommendations": recommendations
            }
            
        except Exception as e:
            logger.error(f"Error predicting inventory needs: {e}")
            return {"success": False, "error": str(e)}
            
    def generate_executive_summary(self) -> Dict[str, Any]:
        """
        Generate comprehensive executive summary combining all analytics
        
        Returns:
            Dictionary with executive-level insights and KPIs
        """
        try:
            summary = {}
            key_metrics = {}
            strategic_insights = []
            action_items = []
            
            # Get sales summary
            sales_result = self.client.get_sales_summary()
            if sales_result["success"]:
                sales_data = sales_result["data"]
                key_metrics["total_revenue"] = f"${sales_data.get('total_revenue', 0):,.2f}"
                key_metrics["total_orders"] = sales_data.get("total_orders", 0)
                key_metrics["avg_order_value"] = f"${sales_data.get('average_order_value', 0):,.2f}"
                key_metrics["pending_orders"] = sales_data.get("pending_orders", 0)
                
            # Get top products
            products_result = self.client.get_top_products(limit=5)
            if products_result["success"]:
                top_products = products_result["data"]
                if top_products:
                    summary["top_product"] = top_products[0].get("product_name")
                    
            # Get top customers
            customers_result = self.client.get_top_customers(limit=5)
            if customers_result["success"]:
                top_customers = customers_result["data"]
                if top_customers:
                    summary["top_customer"] = top_customers[0].get("customer_name")
                    
            # Get inventory status
            inventory_result = self.client.get_inventory_status()
            if inventory_result["success"]:
                inventory = inventory_result["data"]
                total_out_of_stock = sum(cat.get("out_of_stock_count", 0) for cat in inventory)
                if total_out_of_stock > 0:
                    action_items.append(f"Address {total_out_of_stock} out-of-stock products")
                    
            # Get employee performance
            emp_result = self.client.get_employee_performance()
            if emp_result["success"]:
                employees = emp_result["data"]
                if employees:
                    top_performer = max(employees, key=lambda x: x.get("total_sales", 0))
                    summary["top_employee"] = top_performer.get("employee_name")
                    
            # Generate strategic insights
            if "total_revenue" in key_metrics:
                strategic_insights.append("Revenue performance tracking on target")
                
            if key_metrics.get("pending_orders", 0) > 20:
                strategic_insights.append("High pending order volume requires attention")
                action_items.append("Review and optimize order fulfillment process")
                
            # Risk assessment
            risks = []
            if total_out_of_stock > 10:
                risks.append("Inventory stockouts affecting customer satisfaction")
                
            opportunities = []
            if top_products:
                opportunities.append("Expand successful product lines")
                
            if top_customers:
                opportunities.append("Develop VIP customer program")
                
            return {
                "success": True,
                "executive_summary": {
                    "key_metrics": key_metrics,
                    "highlights": summary,
                    "strategic_insights": strategic_insights,
                    "action_items": action_items,
                    "risks": risks,
                    "opportunities": opportunities
                },
                "generated_at": datetime.now().isoformat(),
                "recommendation": "Focus on inventory optimization and customer retention for maximum growth"
            }
            
        except Exception as e:
            logger.error(f"Error generating executive summary: {e}")
            return {"success": False, "error": str(e)}


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    tools = AnalyticsTools()
    
    # Test sales trend analysis
    trends = tools.analyze_sales_trends(days_back=30)
    print("Sales Trends:", trends)
    
    # Test inventory health
    inventory = tools.analyze_inventory_health()
    print("\nInventory Health:", inventory)
    
    # Test executive summary
    summary = tools.generate_executive_summary()
    print("\nExecutive Summary:", summary)