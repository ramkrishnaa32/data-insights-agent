from sqlalchemy import Column, Integer, String, Float, Boolean, Date, DateTime, ForeignKey, Text, DECIMAL, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Customer(Base):
    __tablename__ = "customers"
    
    customer_id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(20))
    address = Column(String(200))
    city = Column(String(50))
    state = Column(String(50))
    country = Column(String(50), default="USA")
    postal_code = Column(String(10))
    date_of_birth = Column(Date)
    registration_date = Column(Date, default=func.current_date())
    customer_type = Column(String(20), default="Regular")
    credit_limit = Column(DECIMAL(10, 2), default=5000.00)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    orders = relationship("Order", back_populates="customer")

class Employee(Base):
    __tablename__ = "employees"
    
    employee_id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(20))
    department = Column(String(50), default="Sales")
    job_title = Column(String(50))
    hire_date = Column(Date, nullable=False)
    salary = Column(DECIMAL(10, 2))
    commission_rate = Column(DECIMAL(4, 2), default=0.05)
    manager_id = Column(Integer, ForeignKey("employees.employee_id"))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    orders = relationship("Order", back_populates="employee")
    subordinates = relationship("Employee", backref="manager", remote_side=[employee_id])

class Product(Base):
    __tablename__ = "products"
    
    product_id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String(100), nullable=False)
    product_description = Column(Text)
    category = Column(String(50), nullable=False, index=True)
    subcategory = Column(String(50))
    unit_price = Column(DECIMAL(10, 2), nullable=False)
    cost_price = Column(DECIMAL(10, 2))
    stock_quantity = Column(Integer, default=0)
    reorder_level = Column(Integer, default=10)
    discontinued = Column(Boolean, default=False)
    weight = Column(DECIMAL(8, 3))
    dimensions = Column(String(50))
    supplier_name = Column(String(100))
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    order_items = relationship("OrderItem", back_populates="product")
    
    __table_args__ = (
        CheckConstraint('unit_price > 0', name='check_unit_price_positive'),
        CheckConstraint('cost_price > 0', name='check_cost_price_positive'),
        CheckConstraint('stock_quantity >= 0', name='check_stock_quantity_non_negative'),
    )

class Order(Base):
    __tablename__ = "orders"
    
    order_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"), nullable=False)
    employee_id = Column(Integer, ForeignKey("employees.employee_id"))
    order_date = Column(Date, nullable=False, default=func.current_date())
    required_date = Column(Date)
    shipped_date = Column(Date)
    ship_address = Column(String(200))
    ship_city = Column(String(50))
    ship_state = Column(String(50))
    ship_country = Column(String(50), default="USA")
    ship_postal_code = Column(String(10))
    shipping_fee = Column(DECIMAL(10, 2), default=0.00)
    payment_method = Column(String(30))
    order_status = Column(String(20), default="Pending")
    order_total = Column(DECIMAL(12, 2))
    discount_amount = Column(DECIMAL(10, 2), default=0.00)
    tax_amount = Column(DECIMAL(10, 2), default=0.00)
    notes = Column(Text)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    customer = relationship("Customer", back_populates="orders")
    employee = relationship("Employee", back_populates="orders")
    order_items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    
    __table_args__ = (
        CheckConstraint(
            "order_status IN ('Pending', 'Processing', 'Shipped', 'Delivered', 'Cancelled', 'Returned')",
            name='chk_order_status'
        ),
    )

class OrderItem(Base):
    __tablename__ = "order_items"
    
    order_item_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.order_id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(DECIMAL(10, 2), nullable=False)
    discount_percent = Column(DECIMAL(5, 2), default=0.00)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    order = relationship("Order", back_populates="order_items")
    product = relationship("Product", back_populates="order_items")
    
    @property
    def line_total(self):
        return float(self.quantity * self.unit_price * (1 - self.discount_percent / 100))
    
    __table_args__ = (
        CheckConstraint('quantity > 0', name='check_quantity_positive'),
        CheckConstraint('unit_price >= 0', name='check_unit_price_non_negative'),
        CheckConstraint('discount_percent >= 0 AND discount_percent <= 100', name='check_discount_percent_valid'),
    )