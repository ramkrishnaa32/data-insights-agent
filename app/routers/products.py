from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from app import models, schemas
from app.database import get_db

router = APIRouter(
    prefix="/products",
    tags=["products"]
)

@router.get("/", response_model=List[schemas.Product])
def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[str] = None,
    subcategory: Optional[str] = None,
    in_stock: Optional[bool] = None,
    discontinued: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Get list of products with optional filtering"""
    query = db.query(models.Product)
    
    if category:
        query = query.filter(models.Product.category == category)
    if subcategory:
        query = query.filter(models.Product.subcategory == subcategory)
    if in_stock is True:
        query = query.filter(models.Product.stock_quantity > 0)
    elif in_stock is False:
        query = query.filter(models.Product.stock_quantity == 0)
    if discontinued is not None:
        query = query.filter(models.Product.discontinued == discontinued)
    
    return query.offset(skip).limit(limit).all()

@router.get("/categories", response_model=List[str])
def get_categories(db: Session = Depends(get_db)):
    """Get all unique product categories"""
    categories = db.query(models.Product.category).distinct().all()
    return [cat[0] for cat in categories]

@router.get("/low-stock", response_model=List[schemas.Product])
def get_low_stock_products(db: Session = Depends(get_db)):
    """Get products that are below reorder level"""
    return db.query(models.Product).filter(
        models.Product.stock_quantity <= models.Product.reorder_level,
        models.Product.discontinued == False
    ).all()

@router.get("/{product_id}", response_model=schemas.Product)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get a specific product by ID"""
    product = db.query(models.Product).filter(models.Product.product_id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.post("/", response_model=schemas.Product, status_code=201)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    """Create a new product"""
    db_product = models.Product(**product.dict())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

@router.put("/{product_id}", response_model=schemas.Product)
def update_product(
    product_id: int,
    product: schemas.ProductUpdate,
    db: Session = Depends(get_db)
):
    """Update a product"""
    db_product = db.query(models.Product).filter(models.Product.product_id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_product, field, value)
    
    db.commit()
    db.refresh(db_product)
    return db_product

@router.patch("/{product_id}/stock", response_model=schemas.Product)
def update_product_stock(
    product_id: int,
    quantity: int,
    db: Session = Depends(get_db)
):
    """Update product stock quantity"""
    db_product = db.query(models.Product).filter(models.Product.product_id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db_product.stock_quantity = quantity
    db.commit()
    db.refresh(db_product)
    return db_product

@router.delete("/{product_id}", status_code=204)
def discontinue_product(product_id: int, db: Session = Depends(get_db)):
    """Discontinue a product (soft delete)"""
    db_product = db.query(models.Product).filter(models.Product.product_id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db_product.discontinued = True
    db.commit()
    return None