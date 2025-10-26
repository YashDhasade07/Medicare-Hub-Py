import os

class Config:
    # Secret key for session management
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here-change-in-production'
    
    # MongoDB settings
    MONGODB_SETTINGS = {
        'db': 'hospital_management',
        'host': 'localhost',
        'port': 27017
    }
