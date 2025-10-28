from pydantic import BaseModel, EmailStr, condecimal, Field
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal

# Customer Schemas
class CustomerBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: str = "USA"
    postal_code: Optional[str] = None
    date_of_birth: Optional[date] = None
    customer_type: str = "Regular"
    credit_limit: Decimal = Decimal("5000.00")
    is_active: bool = True

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(CustomerBase):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None

class Customer(CustomerBase):
    customer_id: int
    registration_date: date
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Product Schemas
class ProductBase(BaseModel):
    product_name: str
    product_description: Optional[str] = None
    category: str
    subcategory: Optional[str] = None
    unit_price: Decimal = Field(gt=0)
    cost_price: Optional[Decimal] = Field(None, gt=0)
    stock_quantity: int = Field(ge=0, default=0)
    reorder_level: int = 10
    discontinued: bool = False
    weight: Optional[Decimal] = None
    dimensions: Optional[str] = None
    supplier_name: Optional[str] = None

class ProductCreate(ProductBase):
    pass

class ProductUpdate(ProductBase):
    product_name: Optional[str] = None
    category: Optional[str] = None
    unit_price: Optional[Decimal] = Field(None, gt=0)
    stock_quantity: Optional[int] = Field(None, ge=0)

class Product(ProductBase):
    product_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Employee Schemas
class EmployeeBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    department: str = "Sales"
    job_title: Optional[str] = None
    hire_date: date
    salary: Optional[Decimal] = None
    commission_rate: Decimal = Decimal("0.05")
    manager_id: Optional[int] = None
    is_active: bool = True

class EmployeeCreate(EmployeeBase):
    pass

class EmployeeUpdate(EmployeeBase):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    hire_date: Optional[date] = None

class Employee(EmployeeBase):
    employee_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Order Item Schemas
class OrderItemBase(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(ge=0)
    discount_percent: Decimal = Field(ge=0, le=100, default=Decimal("0"))

class OrderItemCreate(OrderItemBase):
    pass

class OrderItem(OrderItemBase):
    order_item_id: int
    order_id: int
    line_total: float
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Order Schemas
class OrderBase(BaseModel):
    customer_id: int
    employee_id: Optional[int] = None
    required_date: Optional[date] = None
    ship_address: Optional[str] = None
    ship_city: Optional[str] = None
    ship_state: Optional[str] = None
    ship_country: str = "USA"
    ship_postal_code: Optional[str] = None
    shipping_fee: Decimal = Decimal("0.00")
    payment_method: Optional[str] = None
    order_status: str = "Pending"
    notes: Optional[str] = None

class OrderCreate(OrderBase):
    order_items: List[OrderItemCreate]

class OrderUpdate(BaseModel):
    order_status: Optional[str] = None
    shipped_date: Optional[date] = None
    notes: Optional[str] = None

class Order(OrderBase):
    order_id: int
    order_date: date
    shipped_date: Optional[date] = None
    order_total: Optional[Decimal] = None
    discount_amount: Decimal = Decimal("0.00")
    tax_amount: Decimal = Decimal("0.00")
    created_at: datetime
    updated_at: datetime
    order_items: List[OrderItem] = []
    
    class Config:
        from_attributes = True

# Analytics Schemas
class SalesSummary(BaseModel):
    total_revenue: float
    total_orders: int
    total_customers: int
    average_order_value: float
    pending_orders: int
    shipped_orders: int

class TopProduct(BaseModel):
    product_id: int
    product_name: str
    category: str
    total_quantity_sold: int
    total_revenue: float

class TopCustomer(BaseModel):
    customer_id: int
    customer_name: str
    total_orders: int
    total_spent: float
    customer_type: str