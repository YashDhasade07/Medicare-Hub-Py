from extensions import db  # Changed from 'from app import...'
from datetime import datetime

class Prescription(db.Document):
    patient = db.ReferenceField('Patient', required=True)
    doctor = db.ReferenceField('Doctor', required=True)
    appointment = db.ReferenceField('Appointment')
    medicines = db.ListField(db.DictField())
    diagnosis = db.StringField(required=True, max_length=500)
    notes = db.StringField(max_length=1000)
    created_at = db.DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'prescriptions',
        'ordering': ['-created_at']
    }
    
    def __repr__(self):
        return f'<Prescription for {self.patient.user.name} by Dr. {self.doctor.user.name}>'
