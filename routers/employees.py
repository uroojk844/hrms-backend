from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from uuid import UUID
import models
import schemas
from database import get_db

router = APIRouter(
    prefix="/api/employees",
    tags=["Employee"]
)

@router.get("", response_model=schemas.ListResponse)
def list_employees(department: Optional[str] = Query(None), db: Session = Depends(get_db)):
    query = db.query(models.Employee)
    if department:
        query = query.filter(models.Employee.department == department)
    
    employees = query.all()
    # Serialize to response model format manually or rely on mapping
    response_data = [schemas.EmployeeResponse.model_validate(e) for e in employees]
    
    return schemas.ListResponse(
        success=True,
        count=len(response_data),
        data=response_data
    )

@router.post("", response_model=schemas.SuccessResponse, status_code=status.HTTP_201_CREATED)
def create_employee(employee: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    # Check if employee_id already exists
    db_emp = db.query(models.Employee).filter(models.Employee.employee_id == employee.employee_id).first()
    if db_emp:
        raise HTTPException(status_code=400, detail="Employee ID already registered")
    
    # Check if email exists
    db_email = db.query(models.Employee).filter(models.Employee.email == employee.email).first()
    if db_email:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_employee = models.Employee(
        employee_id=employee.employee_id,
        full_name=employee.full_name,
        email=employee.email,
        department=employee.department
    )
    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)
    
    return schemas.SuccessResponse(data=schemas.EmployeeResponse.model_validate(new_employee))

@router.get("/{employee_id}", response_model=schemas.SuccessResponse)
def get_employee(employee_id: UUID, db: Session = Depends(get_db)):
    db_emp = db.query(models.Employee).filter(models.Employee.id == str(employee_id)).first()
    if not db_emp:
        raise HTTPException(status_code=404, detail="Employee not found")
        
    return schemas.SuccessResponse(data=schemas.EmployeeResponse.model_validate(db_emp))

@router.put("/{employee_id}", response_model=schemas.SuccessResponse)
def update_employee(employee_id: UUID, employee: schemas.EmployeeUpdate, db: Session = Depends(get_db)):
    db_emp = db.query(models.Employee).filter(models.Employee.id == str(employee_id)).first()
    if not db_emp:
        raise HTTPException(status_code=404, detail="Employee not found")

    if employee.employee_id is not None:
        db_emp.employee_id = employee.employee_id
    if employee.full_name is not None:
        db_emp.full_name = employee.full_name
    if employee.email is not None:
        db_emp.email = employee.email
    if employee.department is not None:
        db_emp.department = employee.department
        
    db.commit()
    db.refresh(db_emp)
    
    return schemas.SuccessResponse(data=schemas.EmployeeResponse.model_validate(db_emp))

@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: UUID, db: Session = Depends(get_db)):
    db_emp = db.query(models.Employee).filter(models.Employee.id == str(employee_id)).first()
    if not db_emp:
        raise HTTPException(status_code=404, detail="Employee not found")
        
    db.delete(db_emp)
    db.commit()
    return None
