from pydantic import BaseModel, Field
from typing import Optional
from datetime import date

class PatientBase(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None
    date_of_birth: Optional[str] = None
    address: Optional[str] = None

class PatientCreate(PatientBase):
    pass

class Patient(PatientBase):
    id: int
    created_at: str
    
    class Config:
        from_attributes = True

class AppointmentBase(BaseModel):
    patient_name: str
    appointment_date: str
    appointment_time: str
    reason: Optional[str] = None

class AppointmentCreate(AppointmentBase):
    pass

class Appointment(AppointmentBase):
    id: int
    status: str
    created_at: str
    
    class Config:
        from_attributes = True

class PatientHistoryBase(BaseModel):
    patient_id: int
    visit_date: str
    diagnosis: Optional[str] = None
    treatment: Optional[str] = None
    notes: Optional[str] = None
    next_visit: Optional[str] = None

class PatientHistoryCreate(PatientHistoryBase):
    pass

class PatientHistory(PatientHistoryBase):
    id: int
    patient_name: str
    created_at: str
    
    class Config:
        from_attributes = True
