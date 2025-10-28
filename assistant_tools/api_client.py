"""
API Client for FastAPI endpoints
Provides structured access to the Sales API for AI assistant tools
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, date
import httpx
from httpx import Response, HTTPError

logger = logging.getLogger(__name__)

class APIClient:
    """Client for interacting with the FastAPI sales API"""
    
    def __init__(self, base_url: Optional[str] = None, timeout: int = 30):
        """
        Initialize API client
        
        Args:
            base_url: Base URL for the API (default: http://localhost:8000)
            timeout: Request timeout in seconds
        """
        self.base_url = base_url or os.getenv("API_BASE_URL", "http://localhost:8000")
        self.api_prefix = "/api"
        self.timeout = timeout
        self.client = httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            headers={"Content-Type": "application/json"}
        )
        logger.info(f"API Client initialized with base URL: {self.base_url}")
        
    def __enter__(self):
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        
    def close(self):
        """Close the HTTP client"""
        self.client.close()
        
    def _handle_response(self, response: Response) -> Dict[str, Any]:
        """
        Handle API response and errors
        
        Args:
            response: HTTP response object
            
        Returns:
            Parsed response data or error dict
        """
        try:
            response.raise_for_status()
            return {
                "success": True,
                "data": response.json() if response.text else None,
                "status_code": response.status_code
            }
        except HTTPError as e:
            logger.error(f"API request failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "status_code": response.status_code,
                "detail": response.text
            }
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse response: {e}")
            return {
                "success": False,
                "error": "Invalid JSON response",
                "raw_response": response.text
            }
            
    # Customer endpoints
    
    def get_customers(
        self,
        skip: int = 0,
        limit: int = 100,
        city: Optional[str] = None,
        state: Optional[str] = None,
        customer_type: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> Dict[str, Any]:
        """Get list of customers with optional filtering"""
        params = {"skip": skip, "limit": limit}
        if city:
            params["city"] = city
        if state:
            params["state"] = state
        if customer_type:
            params["customer_type"] = customer_type
        if is_active is not None:
            params["is_active"] = is_active
            
        response = self.client.get(f"{self.api_prefix}/customers", params=params)
        return self._handle_response(response)
        
    def get_customer(self, customer_id: int) -> Dict[str, Any]:
        """Get specific customer by ID"""
        response = self.client.get(f"{self.api_prefix}/customers/{customer_id}")
        return self._handle_response(response)
        
    def get_customer_orders(self, customer_id: int) -> Dict[str, Any]:
        """Get all orders for a specific customer"""
        response = self.client.get(f"{self.api_prefix}/customers/{customer_id}/orders")
        return self._handle_response(response)
        
    # Product endpoints
    
    def get_products(
        self,
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        in_stock: Optional[bool] = None
    ) -> Dict[str, Any]:
        """Get list of products with optional filtering"""
        params = {"skip": skip, "limit": limit}
        if category:
            params["category"] = category
        if min_price is not None:
            params["min_price"] = min_price
        if max_price is not None:
            params["max_price"] = max_price
        if in_stock is not None:
            params["in_stock"] = in_stock
            
        response = self.client.get(f"{self.api_prefix}/products", params=params)
        return self._handle_response(response)
        
    def get_product(self, product_id: int) -> Dict[str, Any]:
        """Get specific product by ID"""
        response = self.client.get(f"{self.api_prefix}/products/{product_id}")
        return self._handle_response(response)
        
    def get_product_categories(self) -> Dict[str, Any]:
        """Get list of all product categories"""
        response = self.client.get(f"{self.api_prefix}/products/categories")
        return self._handle_response(response)
        
    def get_low_stock_products(self) -> Dict[str, Any]:
        """Get products with low stock levels"""
        response = self.client.get(f"{self.api_prefix}/products/low-stock")
        return self._handle_response(response)
        
    # Order endpoints
    
    def get_orders(
        self,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        customer_id: Optional[int] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get list of orders with optional filtering"""
        params = {"skip": skip, "limit": limit}
        if status:
            params["status"] = status
        if customer_id:
            params["customer_id"] = customer_id
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
            
        response = self.client.get(f"{self.api_prefix}/orders", params=params)
        return self._handle_response(response)
        
    def get_order(self, order_id: int) -> Dict[str, Any]:
        """Get specific order by ID"""
        response = self.client.get(f"{self.api_prefix}/orders/{order_id}")
        return self._handle_response(response)
        
    # Employee endpoints
    
    def get_employees(
        self,
        skip: int = 0,
        limit: int = 100,
        department: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> Dict[str, Any]:
        """Get list of employees with optional filtering"""
        params = {"skip": skip, "limit": limit}
        if department:
            params["department"] = department
        if is_active is not None:
            params["is_active"] = is_active
            
        response = self.client.get(f"{self.api_prefix}/employees", params=params)
        return self._handle_response(response)
        
    def get_employee(self, employee_id: int) -> Dict[str, Any]:
        """Get specific employee by ID"""
        response = self.client.get(f"{self.api_prefix}/employees/{employee_id}")
        return self._handle_response(response)
        
    def get_employee_orders(self, employee_id: int) -> Dict[str, Any]:
        """Get all orders handled by a specific employee"""
        response = self.client.get(f"{self.api_prefix}/employees/{employee_id}/orders")
        return self._handle_response(response)
        
    def get_employee_subordinates(self, employee_id: int) -> Dict[str, Any]:
        """Get subordinates of a specific employee"""
        response = self.client.get(f"{self.api_prefix}/employees/{employee_id}/subordinates")
        return self._handle_response(response)
        
    # Analytics endpoints
    
    def get_sales_summary(self) -> Dict[str, Any]:
        """Get overall sales summary statistics"""
        response = self.client.get(f"{self.api_prefix}/analytics/sales-summary")
        return self._handle_response(response)
        
    def get_top_products(self, limit: int = 10, days: Optional[int] = None) -> Dict[str, Any]:
        """Get top selling products"""
        params = {"limit": limit}
        if days:
            params["days"] = days
        response = self.client.get(f"{self.api_prefix}/analytics/top-products", params=params)
        return self._handle_response(response)
        
    def get_top_customers(self, limit: int = 10) -> Dict[str, Any]:
        """Get top customers by spending"""
        params = {"limit": limit}
        response = self.client.get(f"{self.api_prefix}/analytics/top-customers", params=params)
        return self._handle_response(response)
        
    def get_sales_by_category(self) -> Dict[str, Any]:
        """Get sales breakdown by product category"""
        response = self.client.get(f"{self.api_prefix}/analytics/sales-by-category")
        return self._handle_response(response)
        
    def get_employee_performance(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get sales performance by employee"""
        params = {}
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
        response = self.client.get(f"{self.api_prefix}/analytics/employee-performance", params=params)
        return self._handle_response(response)
        
    def get_inventory_status(self) -> Dict[str, Any]:
        """Get current inventory status by category"""
        response = self.client.get(f"{self.api_prefix}/analytics/inventory-status")
        return self._handle_response(response)
        
    # Utility methods
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health status"""
        response = self.client.get("/health")
        return self._handle_response(response)
        
    def batch_request(self, requests: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Execute multiple API requests
        
        Args:
            requests: List of request definitions with 'method', 'endpoint', 'params'
            
        Returns:
            List of responses
        """
        results = []
        for req in requests:
            method = req.get("method", "GET")
            endpoint = req.get("endpoint")
            params = req.get("params", {})
            
            if method.upper() == "GET":
                response = self.client.get(f"{self.api_prefix}{endpoint}", params=params)
            elif method.upper() == "POST":
                response = self.client.post(f"{self.api_prefix}{endpoint}", json=params)
            else:
                results.append({"success": False, "error": f"Unsupported method: {method}"})
                continue
                
            results.append(self._handle_response(response))
            
        return results


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    with APIClient() as client:
        # Test health check
        health = client.health_check()
        print("API Health:", health)
        
        # Get sales summary
        summary = client.get_sales_summary()
        print("Sales Summary:", summary)
        
        # Get top products
        top_products = client.get_top_products(limit=5)
        print("Top Products:", top_products)