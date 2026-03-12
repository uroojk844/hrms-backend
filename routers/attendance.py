from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime, timedelta
import models
import schemas
from database import get_db

router = APIRouter(
    prefix="/api/attendance",
    tags=["Attendance"]
)

def _date_filter(query, column, target_date: date):
    """Filter a DateTime column by a specific date (day range comparison)."""
    day_start = datetime(target_date.year, target_date.month, target_date.day, 0, 0, 0)
    day_end = day_start + timedelta(days=1)
    return query.filter(column >= day_start, column < day_end)

@router.get("", response_model=schemas.ListResponse)
def list_attendance(
    employee_id: Optional[str] = Query(None),
    q_date: Optional[date] = Query(None, alias="date"),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db)
):
    query = db.query(models.Attendance)
    if employee_id:
        query = query.filter(models.Attendance.employee_id == employee_id)
    if q_date:
        query = _date_filter(query, models.Attendance.date, q_date)
    if start_date:
        query = query.filter(models.Attendance.date >= datetime(start_date.year, start_date.month, start_date.day))
    if end_date:
        end_dt = datetime(end_date.year, end_date.month, end_date.day) + timedelta(days=1)
        query = query.filter(models.Attendance.date < end_dt)
    if status_filter:
        query = query.filter(models.Attendance.status == status_filter)
        
    records = query.all()
    response_data = [schemas.AttendanceResponse.model_validate(r) for r in records]
    
    return schemas.ListResponse(
        success=True,
        count=len(response_data),
        data=response_data
    )

@router.post("", response_model=schemas.SuccessResponse, status_code=status.HTTP_201_CREATED)
def create_attendance(attendance: schemas.AttendanceCreate, db: Session = Depends(get_db)):
    db_emp = db.query(models.Employee).filter(models.Employee.id == attendance.employee_id).first()
    if not db_emp:
        raise HTTPException(status_code=400, detail=f"Employee not found: {attendance.employee_id}")

    # Upsert: if record already exists for this employee+date, update it instead
    target_date = attendance.date
    existing_query = db.query(models.Attendance).filter(
        models.Attendance.employee_id == attendance.employee_id
    )
    existing_query = _date_filter(existing_query, models.Attendance.date, target_date)
    existing = existing_query.first()

    if existing:
        existing.status = attendance.status
        db.commit()
        db.refresh(existing)
        return schemas.SuccessResponse(data=schemas.AttendanceResponse.model_validate(existing))

    new_attendance = models.Attendance(
        employee_id=attendance.employee_id,
        date=datetime(target_date.year, target_date.month, target_date.day),
        status=attendance.status
    )
    db.add(new_attendance)
    db.commit()
    db.refresh(new_attendance)
    
    return schemas.SuccessResponse(data=schemas.AttendanceResponse.model_validate(new_attendance))

@router.get("/{attendance_id}", response_model=schemas.SuccessResponse)
def get_attendance(attendance_id: str, db: Session = Depends(get_db)):
    db_att = db.query(models.Attendance).filter(models.Attendance.id == attendance_id).first()
    if not db_att:
        raise HTTPException(status_code=404, detail="Attendance record not found")
        
    return schemas.SuccessResponse(data=schemas.AttendanceResponse.model_validate(db_att))

@router.put("/{attendance_id}", response_model=schemas.SuccessResponse)
def update_attendance(attendance_id: str, attendance: schemas.AttendanceUpdate, db: Session = Depends(get_db)):
    db_att = db.query(models.Attendance).filter(models.Attendance.id == attendance_id).first()
    if not db_att:
        raise HTTPException(status_code=404, detail="Attendance record not found")

    db_att.status = attendance.status
    db.commit()
    db.refresh(db_att)
    
    return schemas.SuccessResponse(data=schemas.AttendanceResponse.model_validate(db_att))

@router.delete("/{attendance_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_attendance(attendance_id: str, db: Session = Depends(get_db)):
    db_att = db.query(models.Attendance).filter(models.Attendance.id == attendance_id).first()
    if not db_att:
        raise HTTPException(status_code=404, detail="Attendance record not found")
        
    db.delete(db_att)
    db.commit()
    return None
