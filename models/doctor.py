from extensions import db  # Changed from 'from app import...'
from datetime import datetime

class Doctor(db.Document):
    user = db.ReferenceField('User', required=True)
    specialization = db.StringField(required=True, max_length=100)
    qualification = db.StringField(required=True, max_length=200)
    experience = db.IntField(default=0)
    available_days = db.ListField(db.StringField())
    created_at = db.DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'doctors'
    }
    
    def __repr__(self):
        return f'<Doctor {self.user.name} - {self.specialization}>'
