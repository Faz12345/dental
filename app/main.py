from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from database import init_db, get_db
from crud import (
    create_patient, get_patients, create_appointment, get_appointments,
    get_patient_history, create_patient_history, get_patient_by_phone
)
from models import (
    PatientCreate, AppointmentCreate, PatientHistoryCreate
)
import os
import sqlite3
from datetime import datetime

app = FastAPI(title="Dr. Shahzad Khan Dental Clinic")

# Mount static files and templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/template")

# Initialize database on startup
init_db()

# 🔒 SECURE CONFIGURATION (Safe for GitHub)
DOCTOR_NAME = "Dr. Shahzad Khan"
DOCTOR_SPECIALITY = "Dental Surgeon & Implantologist"
DOCTOR_PHONE = os.getenv("DOCTOR_PHONE", "+91XXXXXXXXXX")  # Set in Vercel
CLINIC_PHONE = os.getenv("CLINIC_PHONE", "+91XXXXXXXXXX")

def is_production():
    """Check if running on Vercel production"""
    return os.getenv("VERCEL_ENV") in ["production", "preview"]

def send_sms(to_phone: str, message: str, is_doctor: bool = True):
    """
    Secure SMS function:
    - Production: Twilio (env vars only)
    - Local: Console demo
    """
    
    if not is_production():
        # 🌈 LOCAL DEMO MODE
        print("\n" + "="*60)
        print("📱 SMS DEMO MODE (Local Development)")
        print(f"👨‍⚕️  TO: {to_phone}")
        print(f"📨  MESSAGE:")
        print(message)
        print("="*60 + "\n")
        return {"sent": True, "mode": "demo", "phone": to_phone}
    
    # 🚀 PRODUCTION: Twilio (secure env vars only)
    twilio_sid = os.getenv("TWILIO_SID")
    twilio_token = os.getenv("TWILIO_AUTH_TOKEN")
    twilio_phone = os.getenv("TWILIO_PHONE")
    
    if not all([twilio_sid, twilio_token, twilio_phone]):
        print(f"⚠️  [SMS] Twilio not configured. Add env vars to Vercel.")
        return {"sent": False, "error": "Missing Twilio env vars"}
    
    try:
        from twilio.rest import Client
        client = Client(twilio_sid, twilio_token)
        
        # Format phone numbers
        if not to_phone.startswith('+'):
            to_phone = '+92' + to_phone[2:] if to_phone.startswith('03') else '+92' + to_phone
        
        message_obj = client.messages.create(
            body=message,
            from_=twilio_phone,
            to=to_phone
        )
        print(f"✅ SMS sent! SID: {message_obj.sid}")
        return {"sent": True, "sid": message_obj.sid, "phone": to_phone}
        
    except Exception as e:
        print(f"❌ SMS Error: {e}")
        return {"sent": False, "error": str(e)}

# 🏠 HOME PAGE - Appointment Booking
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    appointments = get_appointments()
    return templates.TemplateResponse("index.html", {
        "request": request,
        "doctor_name": DOCTOR_NAME,
        "doctor_phone": DOCTOR_PHONE,
        "clinic_phone": CLINIC_PHONE,
        "appointments": appointments[:5]
    })

# 📅 APPOINTMENTS DASHBOARD
@app.get("/appointments", response_class=HTMLResponse)
async def appointments_page(request: Request):
    appointments = get_appointments()
    return templates.TemplateResponse("appointments.html", {
        "request": request,
        "doctor_name": DOCTOR_NAME,
        "appointments": appointments
    })

# 📝 BOOK APPOINTMENT (With SMS!)
@app.post("/book-appointment")
async def book_appointment(
    patient_name: str = Form(...),
    phone: str = Form(...),
    appointment_date: str = Form(...),
    appointment_time: str = Form(...),
    reason: str = Form(None)
):
    try:
        # 1. Create/Update Patient
        patient = get_patient_by_phone(phone)
        if not patient:
            patient_data = PatientCreate(
                name=patient_name,
                phone=phone.strip(),
                email=None,
                date_of_birth=None,
                address=None
            )
            patient_id = create_patient(patient_data)
        else:
            patient_id = patient['id']
        
        # 2. Create Appointment
        appointment_data = AppointmentCreate(
            patient_name=patient_name,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            reason=reason
        )
        appointment_id = create_appointment(appointment_data)
        
        # 3. 🚀 SEND SMS TO DOCTOR (Instant notification!)
        doctor_sms_msg = f"""🦷 NEW APPOINTMENT BOOKED!

👤 Patient: {patient_name}
📞 Phone: {phone}
📅 Date: {appointment_date}
🕒 Time: {appointment_time}
💬 Reason: {reason or 'General Checkup'}
🆔 ID: #{appointment_id}

Dr. Shahzad Khan Dental Clinic"""
        
        doctor_sms_result = send_sms(DOCTOR_PHONE, doctor_sms_msg, is_doctor=True)
        
        # 4. 📱 SEND CONFIRMATION TO PATIENT
        patient_sms_msg = f"""✅ APPOINTMENT CONFIRMED!

👨‍⚕️  Dr. {DOCTOR_NAME}
📅 {appointment_date} | {appointment_time}
📞 {CLINIC_PHONE}

Thank you for choosing us! 😊"""
        
        patient_sms_result = None
        if phone.strip().startswith(('03', '+')):
            patient_sms_result = send_sms(phone.strip(), patient_sms_msg, is_doctor=False)
        
        return {
            "success": True,
            "message": "🎉 Appointment booked successfully!",
            "appointment_id": appointment_id,
            "doctor_sms": doctor_sms_result,
            "patient_sms": patient_sms_result
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}

# 👥 PATIENTS & HISTORY
@app.get("/patients", response_class=HTMLResponse)
async def patients_page(request: Request):
    patients = get_patients()
    return templates.TemplateResponse("patient_history.html", {
        "request": request,
        "doctor_name": DOCTOR_NAME,
        "patients": patients,
        "patient": None,
        "history": []
    })

@app.get("/patient-history/{patient_id}", response_class=HTMLResponse)
async def patient_history_page(request: Request, patient_id: int):
    history = get_patient_history(patient_id)
    patients = get_patients()
    patient = next((p for p in patients if p['id'] == patient_id), None)
    
    return templates.TemplateResponse("patient_history.html", {
        "request": request,
        "doctor_name": DOCTOR_NAME,
        "patients": patients,
        "patient": patient,
        "history": history
    })

# 📋 ADD PATIENT HISTORY
@app.post("/add-history")
async def add_history(
    patient_id: int = Form(...),
    visit_date: str = Form(...),
    diagnosis: str = Form(None),
    treatment: str = Form(None),
    notes: str = Form(None),
    next_visit: str = Form(None)
):
    try:
        history_data = PatientHistoryCreate(
            patient_id=patient_id,
            visit_date=visit_date,
            diagnosis=diagnosis,
            treatment=treatment,
            notes=notes,
            next_visit=next_visit
        )
        create_patient_history(history_data)
        return {"success": True, "message": "✅ History saved!"}
    except Exception as e:
        return {"success": False, "error": str(e)}

# 🔧 HEALTH CHECK
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "doctor": DOCTOR_NAME,
        "sms_enabled": is_production(),
        "env": os.getenv("VERCEL_ENV", "development")
    }

# 📊 STATS (Doctor Dashboard)
@app.get("/stats")
async def get_stats():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM patients")
        total_patients = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM appointments WHERE status='scheduled'")
        total_appointments = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM patient_history")
        total_history = cursor.fetchone()[0]
    
    return {
        "total_patients": total_patients,
        "total_appointments": total_appointments,
        "total_history": total_history,
        "doctor": DOCTOR_NAME
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, port=8000)
