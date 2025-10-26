from flask import render_template, request, redirect, url_for, session, flash
from utils.decorators import role_required
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
from models.prescription import Prescription
from datetime import datetime, timedelta

def register_doctor_routes(app):
    
    @app.route('/doctor/dashboard')
    @role_required('doctor')
    def doctor_dashboard():
        # Get current doctor
        doctor = Doctor.objects(user=session['user_id']).first()
        
        # Get statistics
        total_patients = Appointment.objects(doctor=doctor).distinct('patient')
        total_appointments = Appointment.objects(doctor=doctor).count()
        today_appointments = Appointment.objects(
            doctor=doctor,
            appointment_date__gte=datetime.now().replace(hour=0, minute=0, second=0),
            appointment_date__lte=datetime.now().replace(hour=23, minute=59, second=59)
        ).count()
        
        # Get today's appointments
        today_schedule = Appointment.objects(
            doctor=doctor,
            appointment_date__gte=datetime.now().replace(hour=0, minute=0, second=0),
            appointment_date__lte=datetime.now().replace(hour=23, minute=59, second=59)
        ).order_by('appointment_date')
        
        # Get medication alerts (medicines expiring in next 3 days)
        alerts = []
        all_prescriptions = Prescription.objects(doctor=doctor)
        current_date = datetime.now()
        
        for rx in all_prescriptions:
            for med in rx.medicines:
                if 'start_date' in med and 'duration_days' in med:
                    start_date = datetime.strptime(med['start_date'], '%Y-%m-%d')
                    end_date = start_date + timedelta(days=int(med['duration_days']))
                    days_left = (end_date - current_date).days
                    
                    if 0 <= days_left <= 3:
                        alerts.append({
                            'patient_name': rx.patient.user.name,
                            'medicine': med['name'],
                            'days_left': days_left,
                            'end_date': end_date
                        })
        
        return render_template('doctor/dashboard.html',
                             name=session.get('name'),
                             total_patients=len(total_patients),
                             total_appointments=total_appointments,
                             today_appointments=today_appointments,
                             today_schedule=today_schedule,
                             alerts_count=len(alerts))
    
    
    @app.route('/doctor/patients')
    @role_required('doctor')
    def doctor_patients():
        doctor = Doctor.objects(user=session['user_id']).first()
        
        # Get all unique patients who have appointments with this doctor
        appointments = Appointment.objects(doctor=doctor)
        patient_ids = set([apt.patient.id for apt in appointments])
        patients = [Patient.objects(id=pid).first() for pid in patient_ids]
        
        # Get search query
        search = request.args.get('search', '')
        if search:
            patients = [p for p in patients if search.lower() in p.user.name.lower()]
        
        return render_template('doctor/patients.html',
                             patients=patients,
                             name=session.get('name'))
    
    
    @app.route('/doctor/patient/<patient_id>')
    @role_required('doctor')
    def view_patient(patient_id):
        patient = Patient.objects(id=patient_id).first()
        doctor = Doctor.objects(user=session['user_id']).first()
        
        # Get patient's appointments with this doctor
        appointments = Appointment.objects(patient=patient, doctor=doctor).order_by('-appointment_date')
        
        # Get patient's prescriptions from this doctor
        prescriptions = Prescription.objects(patient=patient, doctor=doctor).order_by('-created_at')
        
        return render_template('doctor/view_patient.html',
                             patient=patient,
                             appointments=appointments,
                             prescriptions=prescriptions,
                             name=session.get('name'))
    
    
    @app.route('/doctor/add-prescription/<patient_id>', methods=['GET', 'POST'])
    @role_required('doctor')
    def add_prescription(patient_id):
        patient = Patient.objects(id=patient_id).first()
        doctor = Doctor.objects(user=session['user_id']).first()
        
        if request.method == 'POST':
            diagnosis = request.form.get('diagnosis')
            notes = request.form.get('notes', '')
            
            # Get medicines data
            medicine_names = request.form.getlist('medicine_name[]')
            dosages = request.form.getlist('dosage[]')
            frequencies = request.form.getlist('frequency[]')
            durations = request.form.getlist('duration[]')
            start_dates = request.form.getlist('start_date[]')
            
            # Build medicines list
            medicines = []
            for i in range(len(medicine_names)):
                if medicine_names[i]:  # Only add if medicine name exists
                    medicines.append({
                        'name': medicine_names[i],
                        'dosage': dosages[i],
                        'frequency': frequencies[i],
                        'duration_days': int(durations[i]),
                        'start_date': start_dates[i]
                    })
            
            # Get appointment if exists
            appointment_id = request.form.get('appointment_id')
            appointment = Appointment.objects(id=appointment_id).first() if appointment_id else None
            
            # Create prescription
            prescription = Prescription(
                patient=patient,
                doctor=doctor,
                appointment=appointment,
                medicines=medicines,
                diagnosis=diagnosis,
                notes=notes
            )
            prescription.save()
            
            # Update appointment status if linked
            if appointment:
                appointment.status = 'completed'
                appointment.save()
            
            flash('Prescription added successfully!', 'success')
            return redirect(url_for('view_patient', patient_id=patient_id))
        
        # GET request - show form
        # Get pending appointments for this patient with this doctor
        pending_appointments = Appointment.objects(patient=patient, doctor=doctor, status='pending')
        
        return render_template('doctor/add_prescription.html',
                             patient=patient,
                             pending_appointments=pending_appointments,
                             name=session.get('name'))
    
    
    @app.route('/doctor/alerts')
    @role_required('doctor')
    def doctor_alerts():
        doctor = Doctor.objects(user=session['user_id']).first()
        
        # Calculate medication alerts
        alerts = []
        all_prescriptions = Prescription.objects(doctor=doctor)
        current_date = datetime.now()
        
        for rx in all_prescriptions:
            for med in rx.medicines:
                if 'start_date' in med and 'duration_days' in med:
                    start_date = datetime.strptime(med['start_date'], '%Y-%m-%d')
                    end_date = start_date + timedelta(days=int(med['duration_days']))
                    days_left = (end_date - current_date).days
                    
                    if 0 <= days_left <= 3:
                        alerts.append({
                            'patient': rx.patient,
                            'medicine': med['name'],
                            'dosage': med['dosage'],
                            'days_left': days_left,
                            'end_date': end_date,
                            'prescription_id': str(rx.id)
                        })
        
        # Sort by days left (most urgent first)
        alerts.sort(key=lambda x: x['days_left'])
        
        return render_template('doctor/alerts.html',
                             alerts=alerts,
                             name=session.get('name'))
    
    
    @app.route('/doctor/profile', methods=['GET', 'POST'])
    @role_required('doctor')
    def doctor_profile():
        doctor = Doctor.objects(user=session['user_id']).first()
        
        if request.method == 'POST':
            # Update profile
            doctor.user.name = request.form.get('name')
            doctor.user.phone = request.form.get('phone')
            doctor.specialization = request.form.get('specialization')
            doctor.qualification = request.form.get('qualification')
            doctor.experience = int(request.form.get('experience', 0))
            
            # Update available days
            available_days = request.form.getlist('available_days')
            doctor.available_days = available_days
            
            doctor.user.save()
            doctor.save()
            
            # Update session name
            session['name'] = doctor.user.name
            
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('doctor_profile'))
        
        return render_template('doctor/profile.html',
                             doctor=doctor,
                             name=session.get('name'))

    @app.route('/doctor/appointments')
    @role_required('doctor')
    def doctor_appointments():
        doctor = Doctor.objects(user=session['user_id']).first()
        appointments = Appointment.objects(doctor=doctor).order_by('-appointment_date')
        
        return render_template('doctor/appointments.html',
                            appointments=appointments,
                            name=session.get('name'))
                         
