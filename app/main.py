from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from database import init_db
from crud import (
    create_patient, get_patients, create_appointment, get_appointments,
    get_patient_history, create_patient_history, get_patient_by_phone
)
from models import (
    PatientCreate, AppointmentCreate, PatientHistoryCreate
)
from pydantic import BaseModel
from datetime import datetime
import os
import uvicorn
app = FastAPI(title="Dr. Shahzad Khan Dental Clinic")

# Mount static files and templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/template")

# Initialize database
init_db()

DOCTOR_NAME = "Dr. Shahzad Khan"
DOCTOR_SPECIALITY = "Dental Surgeon & Implantologist"

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    appointments = get_appointments()
    return templates.TemplateResponse("index.html", {
        "request": request,
        "doctor_name": DOCTOR_NAME,
        "appointments": appointments[:5]
    })

@app.get("/appointments", response_class=HTMLResponse)
async def appointments_page(request: Request):
    appointments = get_appointments()
    return templates.TemplateResponse("appointments.html", {
        "request": request,
        "doctor_name": DOCTOR_NAME,
        "appointments": appointments
    })

@app.post("/book-appointment")
async def book_appointment(
    patient_name: str = Form(...),
    phone: str = Form(...),
    appointment_date: str = Form(...),
    appointment_time: str = Form(...),
    reason: str = Form(None)
):
    # Check if patient exists, create if not
    patient = get_patient_by_phone(phone)
    if not patient:
        patient_data = PatientCreate(
            name=patient_name,
            phone=phone,
            email=None,
            date_of_birth=None,
            address=None
        )
        create_patient(patient_data)
    
    appointment_data = AppointmentCreate(
        patient_name=patient_name,
        appointment_date=appointment_date,
        appointment_time=appointment_time,
        reason=reason
    )
    create_appointment(appointment_data)
    
    return {"message": "Appointment booked successfully!"}

@app.get("/patients", response_class=HTMLResponse)
async def patients_page(request: Request):
    patients = get_patients()
    return templates.TemplateResponse("patient_history.html", {
        "request": request,
        "doctor_name": DOCTOR_NAME,
        "patients": patients
    })

@app.post("/add-history")
async def add_history(
    patient_id: int = Form(...),
    visit_date: str = Form(...),
    diagnosis: str = Form(None),
    treatment: str = Form(None),
    notes: str = Form(None),
    next_visit: str = Form(None)
):
    history_data = PatientHistoryCreate(
        patient_id=patient_id,
        visit_date=visit_date,
        diagnosis=diagnosis,
        treatment=treatment,
        notes=notes,
        next_visit=next_visit
    )
    create_patient_history(history_data)
    return {"message": "Patient history added successfully!"}

@app.get("/patient-history/{patient_id}")
async def patient_history_page(request: Request, patient_id: int):
    history = get_patient_history(patient_id)
    patients = get_patients()
    patient = next((p for p in patients if p['id'] == patient_id), None)
    
    return templates.TemplateResponse("patient_history.html", {
        "request": request,
        "doctor_name": DOCTOR_NAME,
        "history": history,
        "patient": patient,
        "patients": patients
    })
if __name__ == "__main__":
    uvicorn.run("main:app",port=8000)
