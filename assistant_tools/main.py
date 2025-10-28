"""
Main entry point for AI Assistant Tools
Registers all tools with the MCP server and provides the interface for AI assistants
"""

import asyncio
import logging
import json
from typing import Dict, Any, Optional
from assistant_tools.mcp_server import MCPServer, Tool, ToolParameter
from assistant_tools.tools.analytics_tools import AnalyticsTools
from assistant_tools.tools.ai_analytics_tools import AIAnalyticsTools
from assistant_tools.api_client import APIClient

logger = logging.getLogger(__name__)

class AssistantToolsRegistry:
    """Registry for all AI assistant tools"""
    
    def __init__(self):
        """Initialize the simplified tools registry"""
        self.mcp_server = MCPServer()
        self.api_client = APIClient()
        self.analytics_tools = AnalyticsTools(self.api_client)
        self.ai_analytics_tools = AIAnalyticsTools(self.api_client)
        
        # Register all tools
        self._register_tools()
        
    def _register_tools(self):
        """Register core business intelligence tools"""
        
        # Core Tool 1: Sales Analysis (combines sales trends + summaries + top performers)
        sales_analysis_tool = Tool(
            name="analyze_sales",
            description="Comprehensive sales analysis including trends, summaries, and top performers",
            parameters=[
                ToolParameter(
                    name="days_back",
                    type="integer",
                    description="Number of days to analyze (default: 30)",
                    required=False,
                    default=30
                )
            ],
            handler=self._handle_sales_analysis
        )
        self.mcp_server.register_tool(sales_analysis_tool)
        
        # Core Tool 2: Inventory Analysis  
        inventory_analysis_tool = Tool(
            name="analyze_inventory",
            description="Comprehensive inventory analysis including health status and recommendations",
            parameters=[],
            handler=self._handle_inventory_analysis
        )
        self.mcp_server.register_tool(inventory_analysis_tool)
        
        # Core Tool 3: Customer Analysis (combines CLV + segmentation)
        customer_analysis_tool = Tool(
            name="analyze_customers",
            description="Comprehensive customer analysis including segmentation and lifetime value",
            parameters=[],
            handler=self._handle_customer_analysis
        )
        self.mcp_server.register_tool(customer_analysis_tool)
        
        # Core Tool 4: Seasonal Patterns (already working well)
        seasonal_patterns_tool = Tool(
            name="analyze_seasonal_patterns",
            description="AI-powered seasonal pattern analysis and forecasting",
            parameters=[
                ToolParameter(
                    name="analysis_period",
                    type="integer",
                    description="Number of days to analyze for patterns (default: 365)",
                    required=False,
                    default=365
                )
            ],
            handler=self._handle_seasonal_patterns
        )
        self.mcp_server.register_tool(seasonal_patterns_tool)
        
        # Core Tool 5: Business Insights (combines executive summary + actionable insights)
        business_insights_tool = Tool(
            name="generate_insights",
            description="Generate comprehensive business insights with executive summary and actionable recommendations",
            parameters=[],
            handler=self._handle_business_insights
        )
        self.mcp_server.register_tool(business_insights_tool)
        
        # Core Tool 6: Business Q&A (simplified NLP)
        business_qa_tool = Tool(
            name="answer_business_question",
            description="Answer natural language business questions using real company data",
            parameters=[
                ToolParameter(
                    name="question",
                    type="string",
                    description="Natural language business question to answer",
                    required=True
                )
            ],
            handler=self._handle_business_question
        )
        self.mcp_server.register_tool(business_qa_tool)
        
        logger.info(f"Registered {len(self.mcp_server.tools)} tools with MCP server")
        
    # Core Tool Handlers (6 simplified tools)
    
    async def _handle_sales_analysis(self, days_back: int = 30) -> Dict[str, Any]:
        """Handle comprehensive sales analysis (combines trends + summaries + top performers)"""
        return self.analytics_tools.analyze_sales_trends(days_back)
        
    async def _handle_inventory_analysis(self) -> Dict[str, Any]:
        """Handle comprehensive inventory analysis"""
        return self.analytics_tools.analyze_inventory_health()
        
    async def _handle_customer_analysis(self) -> Dict[str, Any]:
        """Handle comprehensive customer analysis (combines CLV + segmentation)"""
        return self.analytics_tools.customer_segmentation_analysis()
        
    async def _handle_seasonal_patterns(self, analysis_period: int = 365) -> Dict[str, Any]:
        """Handle seasonal patterns analysis (already working well)"""
        return self.ai_analytics_tools.analyze_seasonal_patterns(analysis_period)
        
    async def _handle_business_insights(self) -> Dict[str, Any]:
        """Handle business insights generation (combines executive summary + actionable insights)"""
        return self.analytics_tools.generate_executive_summary()
        
    async def _handle_business_question(self, question: str) -> Dict[str, Any]:
        """Handle business question answering (simplified)"""
        try:
            # Simple business question routing based on keywords
            question_lower = question.lower()
            
            if any(word in question_lower for word in ["sales", "revenue", "trends"]):
                return self.analytics_tools.analyze_sales_trends(30)
            elif any(word in question_lower for word in ["inventory", "stock"]):
                return self.analytics_tools.analyze_inventory_health()
            elif any(word in question_lower for word in ["customer", "segment"]):
                return self.analytics_tools.customer_segmentation_analysis()
            elif any(word in question_lower for word in ["seasonal", "pattern"]):
                return self.ai_analytics_tools.analyze_seasonal_patterns(365)
            else:
                # Default to executive summary for general questions
                return self.analytics_tools.generate_executive_summary()
                
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to process business question: {str(e)}",
                "fallback_suggestion": "Try asking about sales, inventory, customers, or seasonal patterns."
            }
        
    # Server management
    
    async def start_server(self, host: str = "0.0.0.0", port: int = 8080):
        """Start the MCP server"""
        logger.info(f"Starting AI Assistant Tools MCP Server on {host}:{port}")
        await self.mcp_server.start_server(host, port)
        
    def stop_server(self):
        """Stop the MCP server"""
        self.mcp_server.stop_server()
        self.api_client.close()
        
    def list_available_tools(self) -> Dict[str, Any]:
        """Get list of core business intelligence tools"""
        tools = self.mcp_server.list_tools()
        
        # Simple categorization for 6 core tools
        categorized_tools = {
            "core_analytics": []
        }
        
        # All tools are now core analytics tools
        for tool in tools:
            categorized_tools["core_analytics"].append(tool)
                
        return {
            "total_tools": len(tools),
            "categories": categorized_tools,
            "server_status": "running" if self.mcp_server._running else "stopped"
        }
        
    async def test_tools(self) -> Dict[str, Any]:
        """Test all tools to ensure they're working correctly"""
        results = {}
        
        test_cases = [
            ("get_sales_summary", {}),
            ("analyze_sales_trends", {"days_back": 7}),
            ("answer_business_question", {"question": "What is our total revenue?"}),
            ("get_top_products", {"limit": 3}),
            ("generate_predictive_insights", {"time_horizon": 7}),
        ]
        
        for tool_name, params in test_cases:
            try:
                result = await self.mcp_server.execute_tool(tool_name, params)
                results[tool_name] = {
                    "status": result.get("status"),
                    "success": result.get("result", {}).get("success", False),
                    "has_data": bool(result.get("result", {}).get("data"))
                }
            except Exception as e:
                results[tool_name] = {
                    "status": "error",
                    "error": str(e)
                }
                
        return {
            "test_results": results,
            "tools_tested": len(test_cases),
            "successful_tests": sum(1 for r in results.values() if r.get("success"))
        }


async def main():
    """Main entry point"""
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create and start the assistant tools registry
    registry = AssistantToolsRegistry()
    
    try:
        # List available tools
        tools_info = registry.list_available_tools()
        logger.info(f"Available tools: {json.dumps(tools_info, indent=2)}")
        
        # Test tools
        test_results = await registry.test_tools()
        logger.info(f"Tool test results: {json.dumps(test_results, indent=2)}")
        
        # Start the server
        await registry.start_server()
        
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        registry.stop_server()
    except Exception as e:
        logger.error(f"Error starting server: {e}")
        registry.stop_server()


if __name__ == "__main__":
    asyncio.run(main())