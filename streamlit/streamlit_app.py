"""
Data Insights Agent - Streamlit UI
Interactive dashboard for AI-powered business insights
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import asyncio
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import logging

# Add parent directory to path for imports
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Import our AI tools
from assistant_tools.main import AssistantToolsRegistry
from assistant_tools.api_client import APIClient

# Page configuration
st.set_page_config(
    page_title="Data Insights Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "tools_registry" not in st.session_state:
    st.session_state.tools_registry = None
if "api_client" not in st.session_state:
    st.session_state.api_client = None

@st.cache_resource
def initialize_ai_tools():
    """Initialize AI tools registry (cached)"""
    try:
        return AssistantToolsRegistry()
    except Exception as e:
        st.error(f"Failed to initialize AI tools: {e}")
        return None

@st.cache_resource
def initialize_api_client():
    """Initialize API client (cached)"""
    try:
        return APIClient()
    except Exception as e:
        st.error(f"Failed to initialize API client: {e}")
        return None

def render_sidebar():
    """Render sidebar with controls and quick actions"""
    with st.sidebar:
        st.title("🤖 AI Assistant")
        
        # Quick actions
        st.subheader("Quick Insights")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("💰 Sales Summary", use_container_width=True):
                process_predefined_query("sales_summary")
                
            if st.button("📦 Inventory Status", use_container_width=True):
                process_predefined_query("inventory_status")
                
        with col2:
            if st.button("👥 Top Customers", use_container_width=True):
                process_predefined_query("top_customers")
                
            if st.button("📈 Sales Trends", use_container_width=True):
                process_predefined_query("sales_trends")
        
        st.divider()
        
        # Settings
        st.subheader("⚙️ Settings")
        
        # Chart preferences
        chart_theme = st.selectbox(
            "Chart Theme",
            ["plotly", "plotly_white", "plotly_dark", "ggplot2", "seaborn"],
            index=1
        )
        st.session_state.chart_theme = chart_theme
        
        # Data refresh
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
            
        # Export options
        st.subheader("📁 Export")
        export_format = st.selectbox("Format", ["JSON", "CSV", "PDF"])
        
        if st.button("💾 Export Chat", use_container_width=True):
            export_chat_history(export_format)

def process_predefined_query(query_type: str):
    """Process predefined quick action queries"""
    query_map = {
        "sales_summary": "What is our current sales summary?",
        "inventory_status": "Show me our inventory status",
        "top_customers": "Who are our top 5 customers?", 
        "sales_trends": "Analyze our sales trends for the last 30 days"
    }
    
    if query_type in query_map:
        process_user_input(query_map[query_type])

async def process_ai_query(query: str) -> Dict[str, Any]:
    """Process user query using AI tools"""
    registry = st.session_state.tools_registry
    if not registry:
        return {"error": "AI tools not initialized"}
    
    try:
        # Try to answer as a business question first
        result = await registry.mcp_server.execute_tool(
            "answer_business_question",
            {"question": query}
        )
        
        if result.get("status") == "success" and result.get("result", {}).get("success"):
            return result["result"]
        
        # If business Q&A doesn't work, try sales trends
        if any(word in query.lower() for word in ["trend", "performance", "analysis", "sales"]):
            result = await registry.mcp_server.execute_tool("analyze_sales_trends", {"days_back": 30})
            if result.get("status") == "success":
                return result["result"]
        
        # Try inventory if related
        if any(word in query.lower() for word in ["inventory", "stock", "product"]):
            result = await registry.mcp_server.execute_tool("analyze_inventory_health", {})
            if result.get("status") == "success":
                return result["result"]
        
        # Try customer analysis
        if any(word in query.lower() for word in ["customer", "client", "segment"]):
            result = await registry.mcp_server.execute_tool("analyze_customer_segments", {})
            if result.get("status") == "success":
                return result["result"]
        
        # Fallback to executive summary
        result = await registry.mcp_server.execute_tool("generate_executive_summary", {})
        if result.get("status") == "success":
            return result["result"]
        
        return {"error": "Unable to process query"}
        
    except Exception as e:
        return {"error": f"AI processing failed: {str(e)}"}

def create_sales_chart(data: Dict[str, Any]) -> go.Figure:
    """Create sales visualization"""
    if "summary" in data:
        summary = data["summary"]
        
        # Create metrics chart
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=("Revenue", "Orders", "Average Order Value", "Order Status"),
            specs=[[{"type": "indicator"}, {"type": "indicator"}],
                   [{"type": "indicator"}, {"type": "pie"}]]
        )
        
        # Revenue indicator
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=summary.get("total_revenue", 0),
                title={"text": "Total Revenue ($)"},
                number={"valueformat": ",.0f"},
                domain={"row": 0, "column": 0}
            ),
            row=1, col=1
        )
        
        # Orders indicator
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=summary.get("total_orders", 0),
                title={"text": "Total Orders"},
                number={"valueformat": ","},
                domain={"row": 0, "column": 1}
            ),
            row=1, col=2
        )
        
        # AOV indicator
        fig.add_trace(
            go.Indicator(
                mode="number",
                value=summary.get("average_order_value", 0),
                title={"text": "Avg Order Value ($)"},
                number={"valueformat": ",.0f"},
                domain={"row": 1, "column": 0}
            ),
            row=2, col=1
        )
        
        # Order status pie
        pending = summary.get("pending_orders", 0)
        shipped = summary.get("shipped_orders", 0)
        total = summary.get("total_orders", 1)
        completed = max(0, total - pending - shipped)
        
        fig.add_trace(
            go.Pie(
                labels=["Completed", "Pending", "Shipped"],
                values=[completed, pending, shipped],
                domain={"row": 1, "column": 1}
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            height=600,
            showlegend=True,
            title="Sales Dashboard",
            template=st.session_state.get("chart_theme", "plotly_white")
        )
        
        return fig
    
    return None

def create_top_products_chart(data: List[Dict]) -> go.Figure:
    """Create top products chart"""
    if not data:
        return None
        
    df = pd.DataFrame(data)
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("Revenue by Product", "Quantity Sold"),
        specs=[[{"type": "bar"}, {"type": "bar"}]]
    )
    
    # Revenue chart
    fig.add_trace(
        go.Bar(
            x=df["product_name"],
            y=df["total_revenue"],
            name="Revenue",
            marker_color="lightblue"
        ),
        row=1, col=1
    )
    
    # Quantity chart
    fig.add_trace(
        go.Bar(
            x=df["product_name"],
            y=df["total_quantity_sold"],
            name="Quantity",
            marker_color="lightgreen"
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        height=400,
        title="Top Products Performance",
        template=st.session_state.get("chart_theme", "plotly_white")
    )
    
    return fig

def create_customer_segments_chart(data: Dict[str, Any]) -> go.Figure:
    """Create customer segmentation chart"""
    if not data.get("segments"):
        return None
        
    segments = data["segments"]
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=("Customer Types", "Geographic Distribution", "Activity Status", "Value Tiers"),
        specs=[[{"type": "pie"}, {"type": "bar"}],
               [{"type": "pie"}, {"type": "bar"}]]
    )
    
    # Customer types
    if segments.get("customer_type"):
        types = segments["customer_type"]
        fig.add_trace(
            go.Pie(
                labels=list(types.keys()),
                values=list(types.values()),
                name="Customer Types"
            ),
            row=1, col=1
        )
    
    # Geographic (top 5)
    if segments.get("geographic"):
        geo = segments["geographic"]
        top_geo = dict(sorted(geo.items(), key=lambda x: x[1], reverse=True)[:5])
        fig.add_trace(
            go.Bar(
                x=list(top_geo.keys()),
                y=list(top_geo.values()),
                name="Geographic",
                marker_color="orange"
            ),
            row=1, col=2
        )
    
    # Activity status
    if segments.get("activity"):
        activity = segments["activity"]
        fig.add_trace(
            go.Pie(
                labels=list(activity.keys()),
                values=list(activity.values()),
                name="Activity"
            ),
            row=2, col=1
        )
    
    # Value distribution
    if segments.get("value_distribution"):
        values = segments["value_distribution"]
        fig.add_trace(
            go.Bar(
                x=list(values.keys()),
                y=list(values.values()),
                name="Value Tiers",
                marker_color="purple"
            ),
            row=2, col=2
        )
    
    fig.update_layout(
        height=600,
        title="Customer Segmentation Analysis",
        template=st.session_state.get("chart_theme", "plotly_white")
    )
    
    return fig

def render_ai_response(response: Dict[str, Any]):
    """Render AI response with visualizations"""
    if response.get("error"):
        st.error(f"❌ {response['error']}")
        return
    
    # Display main answer
    if response.get("answer"):
        st.success(f"🤖 **AI Response:** {response['answer']}")
    
    # Display insights
    if response.get("insights"):
        with st.expander("💡 Key Insights", expanded=True):
            for insight in response["insights"]:
                st.write(f"• {insight}")
    
    # Display recommendations
    if response.get("recommendations"):
        with st.expander("📋 Recommendations"):
            for rec in response["recommendations"]:
                st.write(f"• {rec}")
    
    # Create visualizations based on data type
    supporting_data = response.get("supporting_data", {})
    
    # Sales summary visualization
    if "total_revenue" in supporting_data:
        fig = create_sales_chart({"summary": supporting_data})
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    
    # Top products visualization
    if response.get("trends", {}).get("top_products"):
        fig = create_top_products_chart(response["trends"]["top_products"])
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    
    # Customer segments visualization
    if response.get("segments"):
        fig = create_customer_segments_chart(response)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    
    # Display raw data if available
    if supporting_data and st.checkbox("Show Raw Data"):
        st.json(supporting_data)
    
    # Follow-up suggestions
    if response.get("follow_up_suggestions"):
        st.subheader("🔍 Related Questions")
        cols = st.columns(len(response["follow_up_suggestions"]))
        for i, suggestion in enumerate(response["follow_up_suggestions"]):
            with cols[i]:
                if st.button(suggestion, key=f"followup_{i}"):
                    process_user_input(suggestion)

def process_user_input(user_input: str):
    """Process user input and generate response"""
    if not user_input.strip():
        return
    
    # Add to chat history
    st.session_state.chat_history.append({
        "timestamp": datetime.now(),
        "user": user_input,
        "response": None
    })
    
    # Process with AI
    with st.spinner("🧠 AI is thinking..."):
        try:
            # Run async function
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            response = loop.run_until_complete(process_ai_query(user_input))
            loop.close()
            
            # Update chat history
            st.session_state.chat_history[-1]["response"] = response
            
        except Exception as e:
            st.error(f"Failed to process query: {e}")
            st.session_state.chat_history[-1]["response"] = {"error": str(e)}

def export_chat_history(format_type: str):
    """Export chat history"""
    if not st.session_state.chat_history:
        st.warning("No chat history to export")
        return
    
    if format_type == "JSON":
        data = json.dumps(st.session_state.chat_history, indent=2, default=str)
        st.download_button(
            "📥 Download JSON",
            data,
            file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )

def render_main_content():
    """Render main content area"""
    st.title("📊 Data Insights Agent")
    st.markdown("**AI-Powered Business Intelligence Dashboard**")
    
    # Check if tools are initialized
    if not st.session_state.tools_registry:
        st.session_state.tools_registry = initialize_ai_tools()
    
    if not st.session_state.api_client:
        st.session_state.api_client = initialize_api_client()
    
    if not st.session_state.tools_registry:
        st.error("⚠️ AI tools not available. Please ensure the FastAPI server is running.")
        st.code("python -m app.main")
        return
    
    # Main input area
    st.subheader("💬 Ask me anything about your business")
    
    # Sample questions
    with st.expander("💡 Sample Questions"):
        st.markdown("""
        - What is our total revenue this month?
        - Who are our top 5 customers?
        - Which products are running low on stock?
        - Analyze our sales trends for the last 30 days
        - Show me customer segmentation analysis
        - What are our best performing products?
        - Generate an executive summary
        """)
    
    # Chat input
    user_input = st.text_input(
        "Your question:",
        placeholder="e.g., What is our total revenue?",
        key="user_input"
    )
    
    col1, col2, col3 = st.columns([1, 1, 4])
    with col1:
        if st.button("🚀 Ask AI", type="primary"):
            if user_input:
                process_user_input(user_input)
                st.rerun()
    
    with col2:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()
    
    # Display chat history
    if st.session_state.chat_history:
        st.divider()
        st.subheader("💬 Conversation History")
        
        for i, chat in enumerate(reversed(st.session_state.chat_history)):
            with st.container():
                st.write(f"**You:** {chat['user']}")
                
                if chat['response']:
                    render_ai_response(chat['response'])
                else:
                    st.write("⏳ Processing...")
                
                st.divider()

def main():
    """Main application"""
    # Render sidebar
    render_sidebar()
    
    # Render main content
    render_main_content()
    
    # Footer
    st.markdown("---")
    st.markdown("🚀 **Data Insights Agent** - Powered by AI | Built with Streamlit")

if __name__ == "__main__":
    main()