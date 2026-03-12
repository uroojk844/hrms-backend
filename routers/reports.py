from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from uuid import UUID
from datetime import date
import models
import schemas
from database import get_db

router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"]
)

@router.get("/attendance-summary", response_model=schemas.ListResponse)
def attendance_summary(department: Optional[str] = Query(None), db: Session = Depends(get_db)):
    query = db.query(models.Employee)
    if department:
        query = query.filter(models.Employee.department == department)
        
    employees = query.all()
    
    summary_data = []
    for emp in employees:
        present = db.query(func.count(models.Attendance.id)).filter(
            models.Attendance.employee_id == emp.id,
            models.Attendance.status == models.AttendanceStatusEnum.Present
        ).scalar()
        
        absent = db.query(func.count(models.Attendance.id)).filter(
            models.Attendance.employee_id == emp.id,
            models.Attendance.status == models.AttendanceStatusEnum.Absent
        ).scalar()
        
        summary_data.append(
            schemas.AttendanceSummaryItem(
                employee_id=emp.id,
                full_name=emp.full_name,
                total_present=present,
                total_absent=absent
            )
        )
        
    return schemas.ListResponse(
        success=True,
        count=len(summary_data),
        data=summary_data
    )

@router.get("/attendance-by-range", response_model=schemas.ListResponse)
def attendance_by_range(
    start_date: date = Query(...),
    end_date: date = Query(...),
    employee_id: Optional[str] = Query(None),
    department: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    from datetime import datetime, timedelta
    start_dt = datetime(start_date.year, start_date.month, start_date.day, 0, 0, 0)
    end_dt = datetime(end_date.year, end_date.month, end_date.day, 23, 59, 59)

    query = db.query(models.Attendance, models.Employee).join(
        models.Employee, models.Attendance.employee_id == models.Employee.id
    ).filter(
        models.Attendance.date >= start_dt,
        models.Attendance.date <= end_dt
    )
    
    if employee_id:
        query = query.filter(models.Attendance.employee_id == employee_id)
    if department:
        query = query.filter(models.Employee.department == department)
        
    results = query.all()
    
    range_data = []
    for att, emp in results:
        # Pydantic validates using AttendanceByRangeItem
        range_data.append(
            schemas.AttendanceByRangeItem(
                full_name=emp.full_name,
                date=att.date,
                status=att.status.value
            )
        )
        
    return schemas.ListResponse(
        success=True,
        count=len(range_data),
        data=range_data
    )
