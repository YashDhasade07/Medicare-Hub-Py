from flask import Flask
from config import Config
from extensions import db, bcrypt

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
bcrypt.init_app(app)

# Import models
from models.user import User
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
from models.prescription import Prescription

# Import and register routes
from routes.auth import register_auth_routes
from routes.patient import register_patient_routes
from routes.doctor import register_doctor_routes

register_auth_routes(app)
register_patient_routes(app)
register_doctor_routes(app)

@app.route('/')
def index():
    return "Hospital Management System - <a href='/login'>Login</a> | <a href='/register'>Register</a>"

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
