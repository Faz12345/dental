from database import get_db
from models import PatientCreate, AppointmentCreate, PatientHistoryCreate

def create_patient(patient: PatientCreate):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO patients (name, phone, email, date_of_birth, address)
            VALUES (?, ?, ?, ?, ?)
        ''', (patient.name, patient.phone, patient.email, patient.date_of_birth, patient.address))
        return cursor.lastrowid

def get_patients():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM patients ORDER BY created_at DESC')
        return [dict(row) for row in cursor.fetchall()]

def create_appointment(appointment: AppointmentCreate):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO appointments (patient_name, appointment_date, appointment_time, reason)
            VALUES (?, ?, ?, ?)
        ''', (appointment.patient_name, appointment.appointment_date, appointment.appointment_time, appointment.reason))
        return cursor.lastrowid

def get_appointments():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM appointments ORDER BY appointment_date, appointment_time')
        return [dict(row) for row in cursor.fetchall()]

def get_patient_history(patient_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT ph.*, p.name as patient_name 
            FROM patient_history ph 
            JOIN patients p ON ph.patient_id = p.id 
            WHERE ph.patient_id = ? 
            ORDER BY ph.visit_date DESC
        ''', (patient_id,))
        return [dict(row) for row in cursor.fetchall()]

def create_patient_history(history: PatientHistoryCreate):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO patient_history (patient_id, visit_date, diagnosis, treatment, notes, next_visit)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (history.patient_id, history.visit_date, history.diagnosis, 
              history.treatment, history.notes, history.next_visit))
        return cursor.lastrowid

def get_patient_by_phone(phone: str):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM patients WHERE phone = ?', (phone,))
        row = cursor.fetchone()
        return dict(row) if row else None
