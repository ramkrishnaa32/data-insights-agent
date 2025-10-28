"""
Analytics Dashboard Page
Dedicated analytics and visualization page
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

# Add parent directory to path for imports
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from assistant_tools.api_client import APIClient

st.set_page_config(page_title="Analytics Dashboard", page_icon="📈", layout="wide")

@st.cache_data(ttl=300)  # Cache for 5 minutes
def fetch_analytics_data():
    """Fetch analytics data from API"""
    try:
        with APIClient() as client:
            # Get all the analytics data
            sales_summary = client.get_sales_summary()
            top_products = client.get_top_products(limit=10)
            top_customers = client.get_top_customers(limit=10)
            sales_by_category = client.get_sales_by_category()
            inventory_status = client.get_inventory_status()
            employee_performance = client.get_employee_performance()
            
            return {
                "sales_summary": sales_summary.get("data") if sales_summary.get("success") else {},
                "top_products": top_products.get("data", []) if top_products.get("success") else [],
                "top_customers": top_customers.get("data", []) if top_customers.get("success") else [],
                "sales_by_category": sales_by_category.get("data", []) if sales_by_category.get("success") else [],
                "inventory_status": inventory_status.get("data", []) if inventory_status.get("success") else [],
                "employee_performance": employee_performance.get("data", []) if employee_performance.get("success") else []
            }
    except Exception as e:
        st.error(f"Failed to fetch data: {e}")
        return {}

def create_kpi_cards(sales_summary):
    """Create KPI cards"""
    if not sales_summary:
        st.warning("No sales data available")
        return
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Revenue",
            f"${sales_summary.get('total_revenue', 0):,.0f}",
            delta=None
        )
    
    with col2:
        st.metric(
            "Total Orders",
            f"{sales_summary.get('total_orders', 0):,}",
            delta=None
        )
    
    with col3:
        st.metric(
            "Avg Order Value",
            f"${sales_summary.get('average_order_value', 0):,.0f}",
            delta=None
        )
    
    with col4:
        pending = sales_summary.get('pending_orders', 0)
        total = sales_summary.get('total_orders', 1)
        pending_rate = (pending / total * 100) if total > 0 else 0
        st.metric(
            "Pending Orders",
            f"{pending}",
            delta=f"{pending_rate:.1f}% of total"
        )

def create_revenue_trend_chart(sales_by_category):
    """Create revenue by category chart"""
    if not sales_by_category:
        return None
    
    df = pd.DataFrame(sales_by_category)
    
    fig = px.bar(
        df,
        x='category',
        y='revenue',
        title='Revenue by Category',
        labels={'revenue': 'Revenue ($)', 'category': 'Category'},
        color='revenue',
        color_continuous_scale='blues'
    )
    
    fig.update_layout(
        height=400,
        showlegend=False,
        xaxis_tickangle=-45
    )
    
    return fig

def create_top_products_chart(top_products):
    """Create top products chart"""
    if not top_products:
        return None
    
    df = pd.DataFrame(top_products[:8])  # Top 8 for better display
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Revenue', 'Quantity Sold'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # Revenue chart
    fig.add_trace(
        go.Bar(
            x=df['product_name'],
            y=df['total_revenue'],
            name='Revenue',
            marker_color='lightblue',
            text=df['total_revenue'].apply(lambda x: f'${x:,.0f}'),
            textposition='auto'
        ),
        row=1, col=1
    )
    
    # Quantity chart
    fig.add_trace(
        go.Bar(
            x=df['product_name'],
            y=df['total_quantity_sold'],
            name='Quantity',
            marker_color='lightgreen',
            text=df['total_quantity_sold'],
            textposition='auto'
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        height=500,
        title_text="Top Products Performance",
        showlegend=False
    )
    
    fig.update_xaxes(tickangle=-45)
    
    return fig

def create_customer_value_chart(top_customers):
    """Create customer value distribution chart"""
    if not top_customers:
        return None
    
    df = pd.DataFrame(top_customers[:10])
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['total_orders'],
        y=df['total_spent'],
        mode='markers+text',
        text=df['customer_name'],
        textposition='top center',
        marker=dict(
            size=df['total_spent'] / 1000,  # Scale marker size
            color=df['total_spent'],
            colorscale='viridis',
            showscale=True,
            colorbar=dict(title="Total Spent ($)")
        ),
        hovertemplate='<b>%{text}</b><br>' +
                      'Orders: %{x}<br>' +
                      'Spent: $%{y:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title='Customer Value Analysis',
        xaxis_title='Total Orders',
        yaxis_title='Total Spent ($)',
        height=500
    )
    
    return fig

def create_employee_performance_chart(employee_performance):
    """Create employee performance chart"""
    if not employee_performance:
        return None
    
    df = pd.DataFrame(employee_performance[:10])  # Top 10 employees
    
    fig = px.bar(
        df,
        x='employee_name',
        y='total_sales',
        color='department',
        title='Employee Sales Performance',
        labels={'total_sales': 'Total Sales ($)', 'employee_name': 'Employee'},
        text='total_sales'
    )
    
    fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
    fig.update_layout(
        height=500,
        xaxis_tickangle=-45
    )
    
    return fig

def create_inventory_status_chart(inventory_status):
    """Create inventory status overview"""
    if not inventory_status:
        return None
    
    df = pd.DataFrame(inventory_status)
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Stock by Category', 'Out of Stock Items', 'Low Stock Items', 'Product Count'),
        specs=[[{"type": "bar"}, {"type": "bar"}],
               [{"type": "bar"}, {"type": "bar"}]]
    )
    
    # Total stock
    fig.add_trace(
        go.Bar(x=df['category'], y=df['total_stock'], name='Total Stock'),
        row=1, col=1
    )
    
    # Out of stock
    fig.add_trace(
        go.Bar(x=df['category'], y=df['out_of_stock_count'], name='Out of Stock', marker_color='red'),
        row=1, col=2
    )
    
    # Low stock
    fig.add_trace(
        go.Bar(x=df['category'], y=df['low_stock_count'], name='Low Stock', marker_color='orange'),
        row=2, col=1
    )
    
    # Product count
    fig.add_trace(
        go.Bar(x=df['category'], y=df['product_count'], name='Product Count', marker_color='green'),
        row=2, col=2
    )
    
    fig.update_layout(
        height=600,
        title_text="Inventory Status Overview",
        showlegend=False
    )
    
    fig.update_xaxes(tickangle=-45)
    
    return fig

def main():
    """Main dashboard page"""
    st.title("📈 Analytics Dashboard")
    st.markdown("**Real-time business analytics and insights**")
    
    # Refresh button
    col1, col2, col3 = st.columns([1, 1, 4])
    with col1:
        if st.button("🔄 Refresh Data"):
            st.cache_data.clear()
            st.rerun()
    
    with col2:
        auto_refresh = st.checkbox("Auto-refresh (30s)")
    
    if auto_refresh:
        st.empty()
        # Note: In production, you'd use st.rerun() with a timer
        
    # Fetch data
    with st.spinner("Loading analytics data..."):
        data = fetch_analytics_data()
    
    if not data:
        st.error("Unable to load data. Please check if the API server is running.")
        st.code("python -m app.main")
        return
    
    # KPI Cards
    st.subheader("📊 Key Performance Indicators")
    create_kpi_cards(data["sales_summary"])
    
    st.divider()
    
    # Charts section
    col1, col2 = st.columns(2)
    
    with col1:
        # Revenue by category
        fig1 = create_revenue_trend_chart(data["sales_by_category"])
        if fig1:
            st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        # Customer value analysis
        fig2 = create_customer_value_chart(data["top_customers"])
        if fig2:
            st.plotly_chart(fig2, use_container_width=True)
    
    # Top products performance
    st.subheader("🏆 Top Products Performance")
    fig3 = create_top_products_chart(data["top_products"])
    if fig3:
        st.plotly_chart(fig3, use_container_width=True)
    
    # Employee performance
    st.subheader("👥 Employee Performance")
    fig4 = create_employee_performance_chart(data["employee_performance"])
    if fig4:
        st.plotly_chart(fig4, use_container_width=True)
    
    # Inventory status
    st.subheader("📦 Inventory Status")
    fig5 = create_inventory_status_chart(data["inventory_status"])
    if fig5:
        st.plotly_chart(fig5, use_container_width=True)
    
    # Data tables
    with st.expander("📋 Detailed Data Tables"):
        tab1, tab2, tab3, tab4 = st.tabs(["Top Products", "Top Customers", "Categories", "Inventory"])
        
        with tab1:
            if data["top_products"]:
                df = pd.DataFrame(data["top_products"])
                st.dataframe(df, use_container_width=True)
        
        with tab2:
            if data["top_customers"]:
                df = pd.DataFrame(data["top_customers"])
                st.dataframe(df, use_container_width=True)
        
        with tab3:
            if data["sales_by_category"]:
                df = pd.DataFrame(data["sales_by_category"])
                st.dataframe(df, use_container_width=True)
        
        with tab4:
            if data["inventory_status"]:
                df = pd.DataFrame(data["inventory_status"])
                st.dataframe(df, use_container_width=True)

if __name__ == "__main__":
    main()