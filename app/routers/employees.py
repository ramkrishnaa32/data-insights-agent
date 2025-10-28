from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app import models, schemas
from app.database import get_db

router = APIRouter(
    prefix="/employees",
    tags=["employees"]
)

@router.get("/", response_model=List[schemas.Employee])
def list_employees(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    department: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Get list of employees with optional filtering"""
    query = db.query(models.Employee)
    
    if department:
        query = query.filter(models.Employee.department == department)
    if is_active is not None:
        query = query.filter(models.Employee.is_active == is_active)
    
    return query.offset(skip).limit(limit).all()

@router.get("/{employee_id}", response_model=schemas.Employee)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    """Get a specific employee by ID"""
    employee = db.query(models.Employee).filter(models.Employee.employee_id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee

@router.post("/", response_model=schemas.Employee, status_code=201)
def create_employee(employee: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    """Create a new employee"""
    # Check if email already exists
    db_employee = db.query(models.Employee).filter(models.Employee.email == employee.email).first()
    if db_employee:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Validate manager exists if provided
    if employee.manager_id:
        manager = db.query(models.Employee).filter(
            models.Employee.employee_id == employee.manager_id
        ).first()
        if not manager:
            raise HTTPException(status_code=404, detail="Manager not found")
    
    db_employee = models.Employee(**employee.dict())
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)
    return db_employee

@router.put("/{employee_id}", response_model=schemas.Employee)
def update_employee(
    employee_id: int,
    employee: schemas.EmployeeUpdate,
    db: Session = Depends(get_db)
):
    """Update an employee"""
    db_employee = db.query(models.Employee).filter(models.Employee.employee_id == employee_id).first()
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    update_data = employee.dict(exclude_unset=True)
    
    # If updating manager, validate manager exists
    if 'manager_id' in update_data and update_data['manager_id']:
        manager = db.query(models.Employee).filter(
            models.Employee.employee_id == update_data['manager_id']
        ).first()
        if not manager:
            raise HTTPException(status_code=404, detail="Manager not found")
        # Prevent circular reference
        if update_data['manager_id'] == employee_id:
            raise HTTPException(status_code=400, detail="Employee cannot be their own manager")
    
    for field, value in update_data.items():
        setattr(db_employee, field, value)
    
    db.commit()
    db.refresh(db_employee)
    return db_employee

@router.delete("/{employee_id}", status_code=204)
def deactivate_employee(employee_id: int, db: Session = Depends(get_db)):
    """Deactivate an employee (soft delete)"""
    db_employee = db.query(models.Employee).filter(models.Employee.employee_id == employee_id).first()
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    # Check if employee has subordinates
    subordinates = db.query(models.Employee).filter(models.Employee.manager_id == employee_id).first()
    if subordinates:
        raise HTTPException(
            status_code=400,
            detail="Cannot deactivate employee with active subordinates"
        )
    
    db_employee.is_active = False
    db.commit()
    return None

@router.get("/{employee_id}/orders", response_model=List[schemas.Order])
def get_employee_orders(employee_id: int, db: Session = Depends(get_db)):
    """Get all orders handled by a specific employee"""
    employee = db.query(models.Employee).filter(models.Employee.employee_id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee.orders

@router.get("/{employee_id}/subordinates", response_model=List[schemas.Employee])
def get_employee_subordinates(employee_id: int, db: Session = Depends(get_db)):
    """Get all subordinates of a specific employee"""
    employee = db.query(models.Employee).filter(models.Employee.employee_id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee.subordinates