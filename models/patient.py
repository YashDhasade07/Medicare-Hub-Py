from extensions import db  # Changed from 'from app import...'
from datetime import datetime

class Patient(db.Document):
    user = db.ReferenceField('User', required=True)
    date_of_birth = db.DateTimeField(required=True)
    blood_group = db.StringField(max_length=5, choices=['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'])
    address = db.StringField(max_length=200)
    medical_history = db.ListField(db.StringField())
    allergies = db.ListField(db.StringField())
    created_at = db.DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'patients'
    }
    
    def __repr__(self):
        return f'<Patient {self.user.name}>'
