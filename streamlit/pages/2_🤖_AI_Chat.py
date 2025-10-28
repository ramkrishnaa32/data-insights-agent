"""
AI Chat Page
Advanced chat interface with intelligent AI routing and context management
"""

import streamlit as st
import asyncio
import json
from datetime import datetime
from typing import Dict, Any, List
import uuid

# Add parent directory to path for imports
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from ai_chat_engine import AIchatEngine

st.set_page_config(page_title="AI Chat", page_icon="🤖", layout="wide")

# Initialize session state for advanced AI chat
if "chat_engine" not in st.session_state:
    st.session_state.chat_engine = AIchatEngine()
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

@st.cache_resource
def get_chat_engine():
    """Get AI chat engine (cached)"""
    return AIchatEngine()

def get_available_tools():
    """Get list of available AI tools"""
    try:
        engine = st.session_state.chat_engine
        engine.initialize_registry()
        if engine.registry:
            tools_info = engine.registry.list_available_tools()
            return tools_info.get("categories", {})
    except Exception as e:
        st.error(f"Error getting tools: {e}")
    return {}

# Note: execute_ai_tool removed - now using AI chat engine directly

def format_ai_response(response: Dict[str, Any]) -> str:
    """Format enhanced AI response for rich display with comprehensive data extraction"""
    if response.get("error"):
        return f"❌ **Error:** {response['error']}\n\n{response.get('fallback_suggestion', '')}"
    
    formatted = ""
    
    # Extract the result data from the nested structure
    result_data = None
    if response.get("result") and isinstance(response["result"], dict):
        result_data = response["result"]
    elif response.get("data"):
        result_data = response["data"]
    
    # Main answer or insights first
    if response.get("answer"):
        formatted += f"{response['answer']}\n\n"
    elif response.get("insights"):
        formatted += f"{response['insights']}\n\n"
    
    # Handle analytics tool responses
    if result_data and isinstance(result_data, dict):
        
        # Sales analysis specific formatting
        if result_data.get("summary") and result_data.get("trends"):
            summary = result_data["summary"]
            trends = result_data["trends"]
            
            formatted += "## 📊 Sales Performance Summary\n\n"
            formatted += f"**Period:** {result_data.get('analysis_period', 'Last 30 days')}\n\n"
            
            # Key metrics
            formatted += "### 💰 Key Metrics:\n"
            formatted += f"• **Total Revenue:** ${summary.get('total_revenue', 0):,.2f}\n"
            formatted += f"• **Total Orders:** {summary.get('total_orders', 0):,}\n"
            formatted += f"• **Total Customers:** {summary.get('total_customers', 0):,}\n"
            formatted += f"• **Average Order Value:** ${summary.get('average_order_value', 0):,.2f}\n"
            formatted += f"• **Pending Orders:** {summary.get('pending_orders', 0):,}\n"
            formatted += f"• **Shipped Orders:** {summary.get('shipped_orders', 0):,}\n\n"
            
            # Category performance
            if trends.get("category_performance"):
                formatted += "### 🏷️ Category Performance:\n"
                for i, category in enumerate(trends["category_performance"][:5], 1):
                    # Ensure clean category name for markdown
                    category_name = str(category.get('category', 'Unknown')).strip()
                    formatted += f"{i}. **{category_name}:**\n"
                    formatted += f"   • Revenue: ${category.get('revenue', 0):,.2f}\n"
                    formatted += f"   • Orders: {category.get('order_count', 0)}\n"
                    formatted += f"   • Units Sold: {category.get('units_sold', 0)}\n\n"
            
            # Insights
            if result_data.get("insights"):
                formatted += "### 💡 Key Insights:\n"
                for insight in result_data["insights"]:
                    formatted += f"• {insight}\n"
                formatted += "\n"
        
        # Executive summary formatting
        elif result_data.get("key_metrics"):
            formatted += "## 🎯 Executive Summary\n\n"
            formatted += "### 📊 Key Metrics:\n"
            for key, value in result_data["key_metrics"].items():
                formatted += f"• **{key.replace('_', ' ').title()}:** {value}\n"
            formatted += "\n"
            
            if result_data.get("strategic_insights"):
                formatted += "### 💡 Strategic Insights:\n"
                for insight in result_data["strategic_insights"]:
                    formatted += f"• {insight}\n"
                formatted += "\n"
                
            if result_data.get("action_items"):
                formatted += "### 📋 Recommended Actions:\n"
                for i, action in enumerate(result_data["action_items"], 1):
                    formatted += f"{i}. {action}\n"
                formatted += "\n"
        
        # Customer analysis formatting
        elif result_data.get("customer_count") or result_data.get("analysis_type") == "customer_lifetime_value":
            formatted += "## 👥 Customer Analysis\n\n"
            if result_data.get("insights"):
                formatted += f"{result_data['insights']}\n\n"
        
        # Predictive insights formatting
        elif result_data.get("prediction_horizon"):
            formatted += f"## 🔮 Predictive Insights ({result_data['prediction_horizon']})\n\n"
            if result_data.get("insights"):
                formatted += f"{result_data['insights']}\n\n"
        
        # Seasonal patterns formatting
        elif result_data.get("analysis_type") == "seasonal_patterns":
            formatted += f"## 📅 Seasonal Pattern Analysis\n\n"
            if result_data.get("analysis_period"):
                formatted += f"**Analysis Period:** {result_data['analysis_period']}\n\n"
            if result_data.get("insights"):
                formatted += f"### 💡 Key Seasonal Insights:\n{result_data['insights']}\n\n"
        
        # Inventory analysis formatting
        elif result_data.get("inventory_summary"):
            formatted += "## 📦 Inventory Health Analysis\n\n"
            
            summary = result_data["inventory_summary"]
            formatted += "### 📊 Inventory Overview:\n"
            formatted += f"• **Total Products:** {summary.get('total_products', 0):,}\n"
            formatted += f"• **Total Stock Units:** {summary.get('total_stock_units', 0):,}\n"
            formatted += f"• **Out of Stock:** {summary.get('out_of_stock_products', 0):,}\n"
            formatted += f"• **Low Stock:** {summary.get('low_stock_products', 0):,}\n\n"
            
            # Category breakdown
            if result_data.get("category_breakdown"):
                formatted += "### 🏷️ Inventory by Category:\n"
                for category in result_data["category_breakdown"]:
                    cat_name = category.get('category', 'Unknown')
                    formatted += f"**{cat_name}:**\n"
                    formatted += f"   • Products: {category.get('product_count', 0)}\n"
                    formatted += f"   • Stock: {category.get('total_stock', 0):,} units\n"
                    if category.get('low_stock_count', 0) > 0:
                        formatted += f"   • ⚠️ Low Stock: {category['low_stock_count']}\n"
                    if category.get('out_of_stock_count', 0) > 0:
                        formatted += f"   • ❌ Out of Stock: {category['out_of_stock_count']}\n"
                    formatted += "\n"
            
            # Urgent actions
            if result_data.get("urgent_actions"):
                formatted += "### 🚨 Urgent Actions Required:\n"
                for action in result_data["urgent_actions"]:
                    formatted += f"• {action}\n"
                formatted += "\n"
            
            # Insights
            if result_data.get("insights"):
                formatted += "### 💡 Key Insights:\n"
                for insight in result_data["insights"]:
                    formatted += f"• {insight}\n"
                formatted += "\n"
        
        # Market opportunities formatting
        elif result_data.get("analysis_type") == "market_opportunities":
            formatted += "## 🌟 Market Opportunities\n\n"
            if result_data.get("opportunities"):
                formatted += f"{result_data['opportunities']}\n\n"
        
        # Generic insights handling
        elif result_data.get("insights") and isinstance(result_data["insights"], str):
            formatted += f"{result_data['insights']}\n\n"
    
    # Business Q&A response
    elif response.get("answer"):
        formatted += f"{response['answer']}\n\n"
        
        # Supporting data from business questions
        if response.get("supporting_data"):
            data = response["supporting_data"]
            formatted += "### 📈 Supporting Data:\n"
            
            if isinstance(data, dict):
                for key, value in data.items():
                    if isinstance(value, (int, float)):
                        formatted += f"• **{key.replace('_', ' ').title()}:** {value:,.2f}\n"
                    elif isinstance(value, str):
                        formatted += f"• **{key.replace('_', ' ').title()}:** {value}\n"
                    elif isinstance(value, list) and value:
                        formatted += f"• **{key.replace('_', ' ').title()}:** {len(value)} items\n"
            formatted += "\n"
    
    # Report content
    if response.get("report", {}).get("content"):
        formatted += f"## 📄 Report\n\n{response['report']['content']}\n\n"
    
    # Clean up formatting before returning
    if formatted:
        # Ensure proper encoding and remove any problematic characters
        formatted = formatted.encode('utf-8', errors='ignore').decode('utf-8')
        # Clean up any extra whitespace
        formatted = '\n'.join(line.rstrip() for line in formatted.split('\n'))
        return formatted
    else:
        return "I processed your request, but couldn't generate a detailed response. Please try asking a more specific question."

def render_chat_message(message: Dict[str, Any], is_user: bool = True):
    """Render enhanced chat message with rich formatting and metrics visualization"""
    if is_user:
        with st.chat_message("user"):
            st.write(message["content"])
    else:
        with st.chat_message("assistant"):
            # Display main content with enhanced markdown
            st.markdown(message["content"])
            
            # Show visual metrics if available (for sales analysis)
            if message.get("data", {}).get("result", {}).get("summary"):
                summary = message["data"]["result"]["summary"]
                
                # Create metrics columns
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Revenue", f"${summary.get('total_revenue', 0):,.0f}")
                with col2:
                    st.metric("Orders", f"{summary.get('total_orders', 0):,}")
                with col3:
                    st.metric("Customers", f"{summary.get('total_customers', 0):,}")
                with col4:
                    st.metric("Avg Order", f"${summary.get('average_order_value', 0):,.0f}")
            
            # Show smart suggestions if available
            if message.get("data", {}).get("smart_suggestions"):
                st.write("**💭 Follow-up suggestions:**")
                suggestions = message["data"]["smart_suggestions"]
                cols = st.columns(len(suggestions) if len(suggestions) <= 3 else 3)
                for i, suggestion in enumerate(suggestions[:3]):
                    with cols[i]:
                        if st.button(suggestion[:40] + ("..." if len(suggestion) > 40 else ""), 
                                   key=f"followup_{message.get('id', 0)}_{i}", 
                                   use_container_width=True):
                            return suggestion
            
            # Show tool info and confidence
            if message.get("data", {}).get("intent") and message.get("data", {}).get("confidence"):
                intent = message["data"]["intent"].replace('_', ' ').title()
                confidence = message["data"]["confidence"]
                st.caption(f"🎯 Intent: {intent} | Confidence: {confidence:.1%}")
            
            # Show expandable details
            if message.get("data"):
                with st.expander("🔍 View Analysis Details"):
                    # Conversation context
                    if message["data"].get("conversation_context"):
                        context = message["data"]["conversation_context"]
                        st.write("**Conversation Context:**")
                        st.write(f"• Topic: {context.get('current_topic', 'N/A').replace('_', ' ').title()}")
                        if context.get("mentioned_entities"):
                            entities = [e.split(':')[0] for e in context['mentioned_entities'][-3:]]
                            st.write(f"• Entities: {', '.join(entities)}")
                    
                    # Tool execution info
                    if message["data"].get("result", {}).get("tool"):
                        tool_info = message["data"]["result"]
                        st.write(f"**Tool Used:** {tool_info.get('tool', 'unknown')}")
                        st.write(f"**Execution Status:** {tool_info.get('status', 'unknown')}")
                        if tool_info.get("parameters"):
                            st.write(f"**Parameters:** {tool_info['parameters']}")
                    
                    # Raw data (collapsed by default)
                    if st.checkbox("Show Raw JSON", key=f"raw_{message.get('id', 0)}"):
                        st.json(message["data"])
    
    return None

def suggest_questions():
    """Suggest advanced AI-powered questions"""
    suggestions = [
        "Generate predictive insights for next 30 days",
        "Analyze customer lifetime value and retention strategies",
        "What market opportunities should we pursue?",
        "Create competitive analysis and positioning",
        "Analyze seasonal patterns in our sales",
        "Optimize our pricing strategy",
        "Generate executive summary with key recommendations",
        "What actionable insights can you provide?",
        "Analyze inventory health and forecast needs",
        "What are our sales trends and drivers?"
    ]
    
    st.subheader("💡 Suggested Questions")
    cols = st.columns(2)
    
    for i, suggestion in enumerate(suggestions):
        col = cols[i % 2]
        with col:
            if st.button(suggestion, key=f"suggestion_{i}", use_container_width=True):
                return suggestion
    
    return None

def render_tool_selector():
    """Render tool selector in sidebar"""
    with st.sidebar:
        st.subheader("🛠️ Available AI Tools")
        
        tools = get_available_tools()
        
        if tools:
            # Core Analytics Tools (simplified)
            if tools.get("core_analytics"):
                st.write("**📊 Core Business Intelligence:**")
                for tool in tools["core_analytics"]:
                    # Create user-friendly button labels
                    tool_name = tool["name"]
                    if tool_name == "analyze_sales":
                        button_label = "📈 Sales Analysis"
                    elif tool_name == "analyze_inventory":
                        button_label = "📦 Inventory Health"
                    elif tool_name == "analyze_customers":
                        button_label = "👥 Customer Insights"
                    elif tool_name == "analyze_seasonal_patterns":
                        button_label = "📅 Seasonal Patterns"
                    elif tool_name == "generate_insights":
                        button_label = "💡 Business Insights"
                    elif tool_name == "answer_business_question":
                        button_label = "❓ Ask Business Question"
                    else:
                        button_label = tool_name.replace("_", " ").title()
                    
                    if st.button(button_label, key=f"tool_{tool_name}", use_container_width=True):
                        execute_tool_directly(tool_name, tool.get("parameters", []))

def execute_tool_directly(tool_name: str, parameters: List[Dict]):
    """Execute a core business intelligence tool directly from sidebar"""
    # Set up default parameters for core tools
    params = {}
    
    if tool_name == "analyze_sales":
        params = {"days_back": 30}
    elif tool_name == "analyze_seasonal_patterns":
        params = {"analysis_period": 365}
    elif tool_name == "answer_business_question":
        params = {"question": "Show me a business overview"}
    # Other core tools don't need parameters
    
    # Execute the tool
    with st.spinner(f"Executing {tool_name}..."):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            # Use chat engine to execute tool properly
            chat_engine = st.session_state.chat_engine
            session_id = st.session_state.session_id
            response = loop.run_until_complete(
                chat_engine.registry.mcp_server.execute_tool(tool_name, params)
            )
            loop.close()
            
            # Add to chat
            timestamp = datetime.now()
            st.session_state.chat_messages.append({
                "id": len(st.session_state.chat_messages),
                "timestamp": timestamp,
                "type": "user",
                "content": f"Execute tool: {tool_name}"
            })
            
            formatted_response = format_ai_response(response)
            st.session_state.chat_messages.append({
                "id": len(st.session_state.chat_messages),
                "timestamp": timestamp,
                "type": "assistant",
                "content": formatted_response,
                "data": response
            })
            
            st.rerun()
            
        except Exception as e:
            st.error(f"Failed to execute tool: {e}")

def export_chat():
    """Export chat history"""
    if not st.session_state.chat_messages:
        st.warning("No chat history to export")
        return
    
    # Prepare export data
    export_data = {
        "exported_at": datetime.now().isoformat(),
        "message_count": len(st.session_state.chat_messages),
        "messages": []
    }
    
    for msg in st.session_state.chat_messages:
        export_data["messages"].append({
            "timestamp": msg["timestamp"].isoformat(),
            "type": msg["type"],
            "content": msg["content"]
        })
    
    # Download button
    json_data = json.dumps(export_data, indent=2)
    st.download_button(
        "💾 Download Chat History",
        json_data,
        file_name=f"ai_chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json"
    )

def main():
    """Advanced AI chat interface with intelligent routing"""
    st.title("🤖 Advanced AI Assistant")
    st.markdown("**Get intelligent insights with contextual AI analysis and conversation memory**")
    
    # Initialize AI chat engine
    chat_engine = st.session_state.chat_engine
    session_id = st.session_state.session_id
    
    # Test AI initialization
    try:
        chat_engine.initialize_registry()
        if not chat_engine.registry:
            st.error("❌ AI Assistant not available. Please check your configuration.")
            return
    except Exception as e:
        st.error(f"❌ AI initialization failed: {e}")
        return
    
    # Render tool selector in sidebar
    render_tool_selector()
    
    # Sidebar controls
    with st.sidebar:
        st.divider()
        
        # Conversation context
        st.subheader("💭 Conversation Context")
        conv_summary = chat_engine.get_conversation_summary(session_id)
        
        if conv_summary["message_count"] > 0:
            st.write(f"**Messages:** {conv_summary['message_count']}")
            st.write(f"**Duration:** {conv_summary['conversation_duration']}")
            
            if conv_summary["current_topic"]:
                st.write(f"**Current Topic:** {conv_summary['current_topic'].replace('_', ' ').title()}")
            
            if conv_summary["tools_used"]:
                st.write(f"**AI Tools Used:** {len(conv_summary['tools_used'])}")
        else:
            st.write("Start a conversation to see context")
        
        # Chat controls
        st.subheader("💬 Chat Controls")
        
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.chat_messages = []
            # Also clear chat engine context
            if session_id in chat_engine.contexts:
                del chat_engine.contexts[session_id]
            st.rerun()
        
        if st.button("🔄 New Session", use_container_width=True):
            st.session_state.session_id = str(uuid.uuid4())
            st.session_state.chat_messages = []
            st.rerun()
        
        # Export
        st.subheader("📁 Export")
        export_chat()
    
    # Main chat area
    if not st.session_state.chat_messages:
        st.info("👋 Welcome! Ask me anything about your business data.")
        
        # Show suggested questions
        suggested = suggest_questions()
        if suggested:
            # Process the suggested question
            user_input = suggested
        else:
            user_input = None
    else:
        user_input = None
    
    # Display chat history
    for message in st.session_state.chat_messages:
        render_chat_message(message, is_user=(message["type"] == "user"))
    
    # Chat input
    if user_input or (user_input := st.chat_input("Ask me anything about your business...")):
        # Add user message
        timestamp = datetime.now()
        st.session_state.chat_messages.append({
            "id": len(st.session_state.chat_messages),
            "timestamp": timestamp,
            "type": "user",
            "content": user_input
        })
        
        # Process with AI
        with st.chat_message("user"):
            st.write(user_input)
        
        with st.chat_message("assistant"):
            with st.spinner("🧠 Analyzing with AI..."):
                try:
                    # Use the advanced AI chat engine
                    chat_engine = st.session_state.chat_engine
                    session_id = st.session_state.session_id
                    
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    response = loop.run_until_complete(
                        chat_engine.process_query(session_id, user_input)
                    )
                    loop.close()
                    
                    formatted_response = format_ai_response(response)
                    st.markdown(formatted_response)
                    
                    # Add AI response to chat
                    st.session_state.chat_messages.append({
                        "id": len(st.session_state.chat_messages),
                        "timestamp": timestamp,
                        "type": "assistant",
                        "content": formatted_response,
                        "data": response
                    })
                    
                    # Show follow-up suggestions if available
                    if response.get("follow_up_suggestions"):
                        st.write("**🔍 Related questions:**")
                        cols = st.columns(len(response["follow_up_suggestions"][:3]))  # Show max 3
                        for i, suggestion in enumerate(response["follow_up_suggestions"][:3]):
                            with cols[i]:
                                if st.button(suggestion, key=f"followup_{len(st.session_state.chat_messages)}_{i}"):
                                    st.rerun()
                    
                except Exception as e:
                    error_msg = f"❌ Sorry, I encountered an error: {str(e)}"
                    st.write(error_msg)
                    
                    # Add error to chat
                    st.session_state.chat_messages.append({
                        "id": len(st.session_state.chat_messages),
                        "timestamp": timestamp,
                        "type": "assistant",
                        "content": error_msg
                    })

if __name__ == "__main__":
    main()