from extensions import db, bcrypt  # Changed from 'from app import...'
from datetime import datetime

class User(db.Document):
    email = db.StringField(required=True, unique=True, max_length=100)
    password = db.StringField(required=True)
    name = db.StringField(required=True, max_length=100)
    phone = db.StringField(required=True, max_length=15)
    role = db.StringField(required=True, choices=['patient', 'doctor'])
    created_at = db.DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'users',
        'indexes': ['email', 'role']
    }
    
    def set_password(self, password):
        self.password = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        return bcrypt.check_password_hash(self.password, password)
    
    def __repr__(self):
        return f'<User {self.email}>'
