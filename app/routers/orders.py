from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from decimal import Decimal
from app import models, schemas
from app.database import get_db

router = APIRouter(
    prefix="/orders",
    tags=["orders"]
)

@router.get("/", response_model=List[schemas.Order])
def list_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    customer_id: Optional[int] = None,
    employee_id: Optional[int] = None,
    order_status: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """Get list of orders with optional filtering"""
    query = db.query(models.Order)
    
    if customer_id:
        query = query.filter(models.Order.customer_id == customer_id)
    if employee_id:
        query = query.filter(models.Order.employee_id == employee_id)
    if order_status:
        query = query.filter(models.Order.order_status == order_status)
    if start_date:
        query = query.filter(models.Order.order_date >= start_date)
    if end_date:
        query = query.filter(models.Order.order_date <= end_date)
    
    return query.offset(skip).limit(limit).all()

@router.get("/{order_id}", response_model=schemas.Order)
def get_order(order_id: int, db: Session = Depends(get_db)):
    """Get a specific order with its items"""
    order = db.query(models.Order).filter(models.Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.post("/", response_model=schemas.Order, status_code=201)
def create_order(order: schemas.OrderCreate, db: Session = Depends(get_db)):
    """Create a new order with order items"""
    # Validate customer exists
    customer = db.query(models.Customer).filter(
        models.Customer.customer_id == order.customer_id
    ).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Validate employee exists if provided
    if order.employee_id:
        employee = db.query(models.Employee).filter(
            models.Employee.employee_id == order.employee_id
        ).first()
        if not employee:
            raise HTTPException(status_code=404, detail="Employee not found")
    
    # Create order
    order_data = order.dict(exclude={'order_items'})
    db_order = models.Order(**order_data)
    
    # Calculate order total
    order_total = Decimal("0")
    
    # Add order items
    for item in order.order_items:
        # Validate product exists and has enough stock
        product = db.query(models.Product).filter(
            models.Product.product_id == item.product_id
        ).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        if product.stock_quantity < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for product {product.product_name}"
            )
        
        # Create order item
        db_item = models.OrderItem(
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.unit_price or product.unit_price,
            discount_percent=item.discount_percent
        )
        db_order.order_items.append(db_item)
        
        # Update stock
        product.stock_quantity -= item.quantity
        
        # Calculate line total
        line_total = item.quantity * (item.unit_price or product.unit_price) * (1 - item.discount_percent / 100)
        order_total += line_total
    
    # Set order total
    db_order.order_total = order_total
    
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order

@router.patch("/{order_id}/status", response_model=schemas.Order)
def update_order_status(
    order_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    """Update order status"""
    valid_statuses = ['Pending', 'Processing', 'Shipped', 'Delivered', 'Cancelled', 'Returned']
    if status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
        )
    
    db_order = db.query(models.Order).filter(models.Order.order_id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # If cancelling or returning, restore stock
    if status in ['Cancelled', 'Returned'] and db_order.order_status not in ['Cancelled', 'Returned']:
        for item in db_order.order_items:
            product = db.query(models.Product).filter(
                models.Product.product_id == item.product_id
            ).first()
            if product:
                product.stock_quantity += item.quantity
    
    db_order.order_status = status
    if status == 'Shipped':
        db_order.shipped_date = date.today()
    
    db.commit()
    db.refresh(db_order)
    return db_order

@router.delete("/{order_id}", status_code=204)
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    """Cancel an order"""
    db_order = db.query(models.Order).filter(models.Order.order_id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if db_order.order_status in ['Shipped', 'Delivered']:
        raise HTTPException(status_code=400, detail="Cannot cancel shipped or delivered orders")
    
    # Restore stock
    for item in db_order.order_items:
        product = db.query(models.Product).filter(
            models.Product.product_id == item.product_id
        ).first()
        if product:
            product.stock_quantity += item.quantity
    
    db_order.order_status = 'Cancelled'
    db.commit()
    return None