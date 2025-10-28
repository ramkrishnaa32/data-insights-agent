from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import date, timedelta
from app import models, schemas
from app.database import get_db

router = APIRouter(
    prefix="/analytics",
    tags=["analytics"]
)

@router.get("/sales-summary", response_model=schemas.SalesSummary)
def get_sales_summary(db: Session = Depends(get_db)):
    """Get overall sales summary statistics"""
    total_revenue = db.query(func.sum(models.Order.order_total)).scalar() or 0
    total_orders = db.query(func.count(models.Order.order_id)).scalar()
    total_customers = db.query(func.count(models.Customer.customer_id)).scalar()
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    
    pending_orders = db.query(func.count(models.Order.order_id)).filter(
        models.Order.order_status == 'Pending'
    ).scalar()
    
    shipped_orders = db.query(func.count(models.Order.order_id)).filter(
        models.Order.order_status.in_(['Shipped', 'Delivered'])
    ).scalar()
    
    return schemas.SalesSummary(
        total_revenue=float(total_revenue),
        total_orders=total_orders,
        total_customers=total_customers,
        average_order_value=float(avg_order_value),
        pending_orders=pending_orders,
        shipped_orders=shipped_orders
    )

@router.get("/top-products", response_model=List[schemas.TopProduct])
def get_top_products(
    limit: int = Query(10, ge=1, le=50),
    days: Optional[int] = Query(None, description="Number of days to look back"),
    db: Session = Depends(get_db)
):
    """Get top selling products by quantity and revenue"""
    query = db.query(
        models.Product.product_id,
        models.Product.product_name,
        models.Product.category,
        func.sum(models.OrderItem.quantity).label('total_quantity_sold'),
        func.sum(
            models.OrderItem.quantity * models.OrderItem.unit_price * 
            (1 - models.OrderItem.discount_percent / 100)
        ).label('total_revenue')
    ).join(
        models.OrderItem, models.Product.product_id == models.OrderItem.product_id
    ).join(
        models.Order, models.OrderItem.order_id == models.Order.order_id
    )
    
    # Filter by date range if specified
    if days:
        start_date = date.today() - timedelta(days=days)
        query = query.filter(models.Order.order_date >= start_date)
    
    # Exclude cancelled orders
    query = query.filter(
        models.Order.order_status.notin_(['Cancelled', 'Returned'])
    )
    
    results = query.group_by(
        models.Product.product_id,
        models.Product.product_name,
        models.Product.category
    ).order_by(
        desc('total_revenue')
    ).limit(limit).all()
    
    return [
        schemas.TopProduct(
            product_id=r.product_id,
            product_name=r.product_name,
            category=r.category,
            total_quantity_sold=r.total_quantity_sold,
            total_revenue=float(r.total_revenue)
        ) for r in results
    ]

@router.get("/top-customers", response_model=List[schemas.TopCustomer])
def get_top_customers(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get top customers by total spending"""
    results = db.query(
        models.Customer.customer_id,
        (models.Customer.first_name + ' ' + models.Customer.last_name).label('customer_name'),
        models.Customer.customer_type,
        func.count(models.Order.order_id).label('total_orders'),
        func.sum(models.Order.order_total).label('total_spent')
    ).join(
        models.Order, models.Customer.customer_id == models.Order.customer_id
    ).filter(
        models.Order.order_status.notin_(['Cancelled', 'Returned'])
    ).group_by(
        models.Customer.customer_id,
        models.Customer.first_name,
        models.Customer.last_name,
        models.Customer.customer_type
    ).order_by(
        desc('total_spent')
    ).limit(limit).all()
    
    return [
        schemas.TopCustomer(
            customer_id=r.customer_id,
            customer_name=r.customer_name,
            customer_type=r.customer_type,
            total_orders=r.total_orders,
            total_spent=float(r.total_spent) if r.total_spent else 0
        ) for r in results
    ]

@router.get("/sales-by-category")
def get_sales_by_category(db: Session = Depends(get_db)):
    """Get sales breakdown by product category"""
    results = db.query(
        models.Product.category,
        func.count(func.distinct(models.Order.order_id)).label('order_count'),
        func.sum(models.OrderItem.quantity).label('units_sold'),
        func.sum(
            models.OrderItem.quantity * models.OrderItem.unit_price * 
            (1 - models.OrderItem.discount_percent / 100)
        ).label('revenue')
    ).join(
        models.OrderItem, models.Product.product_id == models.OrderItem.product_id
    ).join(
        models.Order, models.OrderItem.order_id == models.Order.order_id
    ).filter(
        models.Order.order_status.notin_(['Cancelled', 'Returned'])
    ).group_by(
        models.Product.category
    ).order_by(
        desc('revenue')
    ).all()
    
    return [
        {
            "category": r.category,
            "order_count": r.order_count,
            "units_sold": r.units_sold,
            "revenue": float(r.revenue) if r.revenue else 0
        } for r in results
    ]

@router.get("/employee-performance")
def get_employee_performance(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """Get sales performance by employee"""
    query = db.query(
        models.Employee.employee_id,
        (models.Employee.first_name + ' ' + models.Employee.last_name).label('employee_name'),
        models.Employee.department,
        func.count(models.Order.order_id).label('orders_handled'),
        func.sum(models.Order.order_total).label('total_sales'),
        func.avg(models.Order.order_total).label('avg_order_value')
    ).join(
        models.Order, models.Employee.employee_id == models.Order.employee_id
    ).filter(
        models.Order.order_status.notin_(['Cancelled', 'Returned'])
    )
    
    if start_date:
        query = query.filter(models.Order.order_date >= start_date)
    if end_date:
        query = query.filter(models.Order.order_date <= end_date)
    
    results = query.group_by(
        models.Employee.employee_id,
        models.Employee.first_name,
        models.Employee.last_name,
        models.Employee.department
    ).order_by(
        desc('total_sales')
    ).all()
    
    return [
        {
            "employee_id": r.employee_id,
            "employee_name": r.employee_name,
            "department": r.department,
            "orders_handled": r.orders_handled,
            "total_sales": float(r.total_sales) if r.total_sales else 0,
            "avg_order_value": float(r.avg_order_value) if r.avg_order_value else 0
        } for r in results
    ]

@router.get("/inventory-status")
def get_inventory_status(db: Session = Depends(get_db)):
    """Get current inventory status by category"""
    results = db.query(
        models.Product.category,
        func.count(models.Product.product_id).label('product_count'),
        func.sum(models.Product.stock_quantity).label('total_stock'),
        func.sum(
            func.case(
                (models.Product.stock_quantity <= models.Product.reorder_level, 1),
                else_=0
            )
        ).label('low_stock_count'),
        func.sum(
            func.case(
                (models.Product.stock_quantity == 0, 1),
                else_=0
            )
        ).label('out_of_stock_count')
    ).filter(
        models.Product.discontinued == False
    ).group_by(
        models.Product.category
    ).all()
    
    return [
        {
            "category": r.category,
            "product_count": r.product_count,
            "total_stock": r.total_stock,
            "low_stock_count": r.low_stock_count,
            "out_of_stock_count": r.out_of_stock_count
        } for r in results
    ]