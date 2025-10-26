from flask import render_template, request, redirect, url_for, session, flash
from utils.decorators import role_required
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
from models.prescription import Prescription
from datetime import datetime

def register_patient_routes(app):
    
    @app.route('/patient/dashboard')
    @role_required('patient')
    def patient_dashboard():
        # Get current patient
        patient = Patient.objects(user=session['user_id']).first()
        
        # Get statistics
        total_appointments = Appointment.objects(patient=patient).count()
        pending_appointments = Appointment.objects(patient=patient, status='pending').count()
        total_prescriptions = Prescription.objects(patient=patient).count()
        
        # Get recent appointments
        recent_appointments = Appointment.objects(patient=patient).order_by('-appointment_date').limit(5)
        
        return render_template('patient/dashboard.html', 
                             name=session.get('name'),
                             total_appointments=total_appointments,
                             pending_appointments=pending_appointments,
                             total_prescriptions=total_prescriptions,
                             recent_appointments=recent_appointments)
    
    
    @app.route('/patient/appointments')
    @role_required('patient')
    def patient_appointments():
        patient = Patient.objects(user=session['user_id']).first()
        appointments = Appointment.objects(patient=patient).order_by('-appointment_date')
        
        return render_template('patient/appointments.html', 
                             appointments=appointments,
                             name=session.get('name'))
    
    
    @app.route('/patient/book-appointment', methods=['GET', 'POST'])
    @role_required('patient')
    def book_appointment():
        if request.method == 'POST':
            patient = Patient.objects(user=session['user_id']).first()
            doctor_id = request.form.get('doctor_id')
            appointment_date = datetime.strptime(request.form.get('appointment_date'), '%Y-%m-%dT%H:%M')
            reason = request.form.get('reason')
            
            # Create appointment
            appointment = Appointment(
                patient=patient,
                doctor=doctor_id,
                appointment_date=appointment_date,
                reason=reason,
                status='pending'
            )
            appointment.save()
            
            flash('Appointment booked successfully!', 'success')
            return redirect(url_for('patient_appointments'))
        
        # GET request - show form
        doctors = Doctor.objects.all()
        return render_template('patient/book_appointment.html', 
                             doctors=doctors,
                             name=session.get('name'))
    
    
    @app.route('/patient/cancel-appointment/<appointment_id>')
    @role_required('patient')
    def cancel_appointment(appointment_id):
        appointment = Appointment.objects(id=appointment_id).first()
        
        if appointment:
            appointment.status = 'cancelled'
            appointment.save()
            flash('Appointment cancelled successfully.', 'info')
        else:
            flash('Appointment not found.', 'error')
        
        return redirect(url_for('patient_appointments'))
    
    
    @app.route('/patient/prescriptions')
    @role_required('patient')
    def patient_prescriptions():
        patient = Patient.objects(user=session['user_id']).first()
        prescriptions = Prescription.objects(patient=patient).order_by('-created_at')
        
        return render_template('patient/prescriptions.html', 
                             prescriptions=prescriptions,
                             name=session.get('name'))
    
    
    @app.route('/patient/prescription/<prescription_id>')
    @role_required('patient')
    def view_prescription(prescription_id):
        prescription = Prescription.objects(id=prescription_id).first()
        
        return render_template('patient/view_prescription.html', 
                             prescription=prescription,
                             name=session.get('name'))
    
    
    @app.route('/patient/profile', methods=['GET', 'POST'])
    @role_required('patient')
    def patient_profile():
        patient = Patient.objects(user=session['user_id']).first()
        
        if request.method == 'POST':
            # Update profile
            patient.user.name = request.form.get('name')
            patient.user.phone = request.form.get('phone')
            patient.address = request.form.get('address')
            patient.blood_group = request.form.get('blood_group')
            
            # Update medical history and allergies
            medical_history = request.form.get('medical_history', '').split(',')
            allergies = request.form.get('allergies', '').split(',')
            
            patient.medical_history = [item.strip() for item in medical_history if item.strip()]
            patient.allergies = [item.strip() for item in allergies if item.strip()]
            
            patient.user.save()
            patient.save()
            
            # Update session name
            session['name'] = patient.user.name
            
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('patient_profile'))
        
        return render_template('patient/profile.html', 
                             patient=patient,
                             name=session.get('name'))
