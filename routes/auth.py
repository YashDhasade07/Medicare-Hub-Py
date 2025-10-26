from flask import render_template, request, redirect, url_for, session, flash
from models.user import User
from models.patient import Patient
from models.doctor import Doctor
from datetime import datetime

def register_auth_routes(app):
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            
            # Find user by email
            user = User.objects(email=email).first()
            
            if user and user.check_password(password):
                # Store user info in session
                session['user_id'] = str(user.id)
                session['email'] = user.email
                session['name'] = user.name
                session['role'] = user.role
                
                flash(f'Welcome back, {user.name}!', 'success')
                
                # Redirect based on role
                if user.role == 'patient':
                    return redirect(url_for('patient_dashboard'))
                else:
                    return redirect(url_for('doctor_dashboard'))
            else:
                flash('Invalid email or password.', 'error')
        
        return render_template('login.html')
    
    
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            name = request.form.get('name')
            phone = request.form.get('phone')
            role = request.form.get('role')
            
            # Check if user already exists
            if User.objects(email=email).first():
                flash('Email already registered. Please login.', 'error')
                return redirect(url_for('login'))
            
            # Create new user
            user = User(email=email, name=name, phone=phone, role=role)
            user.set_password(password)
            user.save()
            
            # Create Patient or Doctor profile
            if role == 'patient':
                patient = Patient(
                    user=user,
                    date_of_birth=datetime.strptime(request.form.get('dob'), '%Y-%m-%d'),
                    blood_group=request.form.get('blood_group'),
                    address=request.form.get('address', '')
                )
                patient.save()
            else:  # doctor
                doctor = Doctor(
                    user=user,
                    specialization=request.form.get('specialization'),
                    qualification=request.form.get('qualification'),
                    experience=int(request.form.get('experience', 0))
                )
                doctor.save()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        
        return render_template('register.html')
    
    
    @app.route('/logout')
    def logout():
        session.clear()
        flash('You have been logged out.', 'info')
        return redirect(url_for('login'))
