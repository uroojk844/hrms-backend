from typing import List, Optional, Any
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime, date
from uuid import UUID
from enum import Enum

# Enums
class AttendanceStatus(str, Enum):
    Present = "Present"
    Absent = "Absent"

# Generic Responses
class ValidationErrorMsg(BaseModel):
    loc: List[Any]
    msg: str
    type: str

class HTTPValidationError(BaseModel):
    detail: List[ValidationErrorMsg]

class ListResponse(BaseModel):
    success: bool = True
    count: int
    data: list

class SuccessResponse(BaseModel):
    success: bool = True
    data: Any

# Employee Schemas
class EmployeeCreate(BaseModel):
    employee_id: str = Field(..., min_length=1, max_length=20)
    full_name: str = Field(..., min_length=1, max_length=150)
    email: EmailStr
    department: str = Field(..., min_length=1, max_length=100)

class EmployeeUpdate(BaseModel):
    employee_id: Optional[str] = Field(None, min_length=1, max_length=20)
    full_name: Optional[str] = Field(None, min_length=1, max_length=150)
    email: Optional[EmailStr] = None
    department: Optional[str] = Field(None, min_length=1, max_length=100)

class EmployeeResponse(BaseModel):
    id: UUID
    employee_id: str
    full_name: str
    email: str
    department: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Attendance Schemas
class AttendanceCreate(BaseModel):
    employee_id: str
    date: date
    status: AttendanceStatus

class AttendanceUpdate(BaseModel):
    status: AttendanceStatus

class AttendanceResponse(BaseModel):
    id: UUID
    employee_id: UUID
    date: date
    status: AttendanceStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Report Schemas
class AttendanceSummaryItem(BaseModel):
    employee_id: str  # Note: Actually it is uuid in response
    full_name: str
    total_present: int
    total_absent: int

class AttendanceByRangeItem(BaseModel):
    full_name: str
    date: date
    status: str
