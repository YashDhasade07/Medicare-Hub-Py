from extensions import db  # Changed from 'from app import...'
from datetime import datetime

class Appointment(db.Document):
    patient = db.ReferenceField('Patient', required=True)
    doctor = db.ReferenceField('Doctor', required=True)
    appointment_date = db.DateTimeField(required=True)
    status = db.StringField(required=True, default='pending', 
                           choices=['pending', 'completed', 'cancelled'])
    reason = db.StringField(max_length=500)
    created_at = db.DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'appointments',
        'ordering': ['-appointment_date']
    }
    
    def __repr__(self):
        return f'<Appointment {self.patient.user.name} with {self.doctor.user.name}>'
