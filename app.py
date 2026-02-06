from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date
from functools import wraps
from sqlalchemy import func
import os

app = Flask(__name__)
app.secret_key = 'super-secret-key-123456789-change-this-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cardiology_his.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


# ==================== Models ====================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # admin, doctor, nurse, receptionist, patient
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    history = db.Column(db.Text)
    medications = db.Column(db.Text)
    diagnostics = db.Column(db.Text)
    vitals = db.Column(db.Text)  # "BP:120/80,HR:70,Chol:180"
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default='Scheduled')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Billing(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text)
    paid = db.Column(db.Boolean, default=False)
    payment_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text)
    date = db.Column(db.DateTime, default=datetime.utcnow)


class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    message = db.Column(db.Text)
    severity = db.Column(db.String(20))  # high, medium, low
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved = db.Column(db.Boolean, default=False)


class MedicalRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    diagnosis = db.Column(db.Text)
    treatment = db.Column(db.Text)
    prescription = db.Column(db.Text)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ==================== Database Initialization ====================

def init_db():
    with app.app_context():
        # Create tables
        db.create_all()
        
        # Add default users if they don't exist
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', password='admin123', role='admin')
            db.session.add(admin)
            
        if not User.query.filter_by(username='doctor').first():
            doctor = User(username='doctor', password='doctor123', role='doctor')
            db.session.add(doctor)
            
        if not User.query.filter_by(username='receptionist').first():
            receptionist = User(username='receptionist', password='receptionist123', role='receptionist')
            db.session.add(receptionist)
            
        if not User.query.filter_by(username='patient').first():
            patient_user = User(username='patient', password='patient123', role='patient')
            db.session.add(patient_user)
            
        db.session.commit()
        
        print("Database initialized successfully!")


# ==================== Login Decorator ====================

def login_required(role=None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please login first.', 'danger')
                return redirect(url_for('login'))
            
            user = db.session.get(User, session['user_id'])
            if not user:
                flash('Invalid session.', 'danger')
                return redirect(url_for('login'))
            
            # Check role if specified
            if role and user.role not in role.split(','):
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('dashboard'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


# ==================== Helper Functions ====================

def calculate_financial_summary():
    """Calculate financial summary"""
    revenue = db.session.query(func.sum(Billing.amount)).filter(Billing.paid == True).scalar() or 0
    expenses = db.session.query(func.sum(Expense.amount)).scalar() or 0
    unpaid = db.session.query(func.sum(Billing.amount)).filter(Billing.paid == False).scalar() or 0
    profit = revenue - expenses
    
    return {
        'revenue': revenue,
        'expenses': expenses,
        'profit': profit,
        'unpaid': unpaid
    }


def generate_medical_alerts(patient_id):
    """Generate automatic medical alerts based on patient data"""
    alerts = []
    patient = db.session.get(Patient, patient_id)
    
    if patient and patient.vitals:
        vitals = patient.vitals
        
        # Check blood pressure
        if 'BP:' in vitals:
            try:
                bp_part = vitals.split('BP:')[1].split(',')[0].strip()
                systolic, diastolic = map(int, bp_part.split('/'))
                
                if systolic > 140 or diastolic > 90:
                    alerts.append({
                        'message': f'High blood pressure: {systolic}/{diastolic}',
                        'severity': 'high'
                    })
                elif systolic < 90 or diastolic < 60:
                    alerts.append({
                        'message': f'Low blood pressure: {systolic}/{diastolic}',
                        'severity': 'medium'
                    })
            except:
                pass
        
        # Check heart rate
        if 'HR:' in vitals:
            try:
                hr_part = vitals.split('HR:')[1].split(',')[0].strip()
                heart_rate = int(hr_part)
                
                if heart_rate > 100:
                    alerts.append({
                        'message': f'High heart rate: {heart_rate}',
                        'severity': 'high'
                    })
                elif heart_rate < 60:
                    alerts.append({
                        'message': f'Low heart rate: {heart_rate}',
                        'severity': 'medium'
                    })
            except:
                pass
        
        # Check cholesterol
        if 'Chol:' in vitals:
            try:
                chol_part = vitals.split('Chol:')[1].split(',')[0].strip()
                cholesterol = int(chol_part)
                
                if cholesterol > 200:
                    alerts.append({
                        'message': f'High cholesterol: {cholesterol}',
                        'severity': 'medium'
                    })
            except:
                pass
    
    return alerts


# ==================== Routes ====================

@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user_id'] = user.id
            session['role'] = user.role
            session['username'] = user.username
            
            flash(f'Welcome {user.username}! Login successful', 'success')
            return redirect(url_for('dashboard'))
        
        flash('Invalid username or password', 'danger')
    
    return render_template('login.html')


@app.route('/logout')
@login_required()
def logout():
    username = session.get('username', '')
    session.clear()
    flash(f'Goodbye {username}! Logout successful', 'info')
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required()
def dashboard():
    user = db.session.get(User, session['user_id'])
    
    # Calculate statistics
    patients_count = Patient.query.count()
    appointments_count = Appointment.query.count()
    
    financial = calculate_financial_summary()
    
    # Get alerts count
    alerts_count = Alert.query.filter_by(resolved=False).count()
    
    # Get last login (simulation)
    last_login = datetime.now().strftime('%Y-%m-%d %H:%M')
    
    return render_template('dashboard.html',
                           user=user,
                           patients=patients_count,
                           appointments=appointments_count,
                           unpaid=financial['unpaid'],
                           revenue=financial['revenue'],
                           expenses=financial['expenses'],
                           alerts=alerts_count,
                           last_login=last_login)


@app.route('/patients', methods=['GET', 'POST'])
@login_required(role='doctor,admin')
def patients():
    if request.method == 'POST':
        name = request.form.get('name')
        age = request.form.get('age')
        gender = request.form.get('gender')
        phone = request.form.get('phone')
        address = request.form.get('address')
        history = request.form.get('history')
        medications = request.form.get('medications')
        vitals = request.form.get('vitals')
        diagnostics = request.form.get('diagnostics')
        
        # Validate data
        if not name:
            flash('Please enter patient name', 'danger')
            return redirect(url_for('patients'))
        
        try:
            patient = Patient(
                name=name,
                age=int(age) if age else None,
                gender=gender,
                phone=phone,
                address=address,
                history=history,
                medications=medications,
                vitals=vitals,
                diagnostics=diagnostics,
                doctor_id=session['user_id']
            )
            
            db.session.add(patient)
            db.session.commit()
            
            # Generate automatic alerts based on vitals
            auto_alerts = generate_medical_alerts(patient.id)
            for alert_data in auto_alerts:
                alert = Alert(
                    patient_id=patient.id,
                    message=alert_data['message'],
                    severity=alert_data['severity']
                )
                db.session.add(alert)
            
            db.session.commit()
            
            flash(f'Patient {name} added successfully', 'success')
            if auto_alerts:
                flash(f'{len(auto_alerts)} medical alert(s) generated automatically', 'warning')
                
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding patient: {str(e)}', 'danger')
        
        return redirect(url_for('patients'))
    
    # GET request
    patients_list = Patient.query.order_by(Patient.created_at.desc()).all()
    return render_template('patients.html', patients=patients_list)


@app.route('/patient/<int:id>', methods=['GET', 'POST'])
@login_required()
def patient_detail(id):
    patient = db.session.get(Patient, id)
    if not patient:
        flash('Patient not found', 'danger')
        return redirect(url_for('patients'))
    
    if request.method == 'POST':
        # Update patient diagnostics
        diagnostics = request.form.get('diagnostics')
        if diagnostics:
            patient.diagnostics = diagnostics
            db.session.commit()
            flash('Diagnostics updated', 'success')
    
    # Get patient alerts
    alerts = Alert.query.filter_by(patient_id=id, resolved=False).order_by(Alert.created_at.desc()).all()
    
    # Get medical records
    medical_records = MedicalRecord.query.filter_by(patient_id=id).order_by(MedicalRecord.created_at.desc()).all()
    
    # Get bills
    bills = Billing.query.filter_by(patient_id=id).order_by(Billing.created_at.desc()).all()
    
    # Get appointments
    appointments = Appointment.query.filter_by(patient_id=id).order_by(Appointment.date.desc()).all()
    
    return render_template('patient_detail.html', 
                          patient=patient, 
                          alerts=alerts,
                          medical_records=medical_records,
                          bills=bills,
                          appointments=appointments)


@app.route('/generate_report/<int:patient_id>')
@login_required(role='doctor,admin')
def generate_report(patient_id):
    patient = db.session.get(Patient, patient_id)
    if not patient:
        flash('Patient not found', 'danger')
        return redirect(url_for('patients'))
    
    # Generate text report
    report = f"""
    ========================================
    Medical Report - Cardiology Clinic
    ========================================
    Patient Name: {patient.name}
    Age: {patient.age}
    Gender: {patient.gender}
    
    Medical History:
    {patient.history if patient.history else 'None'}
    
    Current Medications:
    {patient.medications if patient.medications else 'None'}
    
    Vital Signs:
    {patient.vitals if patient.vitals else 'None'}
    
    Diagnostics:
    {patient.diagnostics if patient.diagnostics else 'None'}
    
    ========================================
    Report generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    """
    
    return render_template('report.html', report=report, patient=patient)


@app.route('/appointments', methods=['GET', 'POST'])
@login_required()
def appointments():
    if request.method == 'POST':
        patient_id = request.form.get('patient_id')
        date_str = request.form.get('date')
        doctor_id = request.form.get('doctor_id')
        notes = request.form.get('notes')
        
        if not patient_id or not date_str:
            flash('Please fill all required fields', 'danger')
            return redirect(url_for('appointments'))
        
        try:
            appointment_date = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
            
            appointment = Appointment(
                patient_id=int(patient_id),
                doctor_id=int(doctor_id) if doctor_id else session['user_id'],
                date=appointment_date,
                notes=notes
            )
            
            db.session.add(appointment)
            db.session.commit()
            
            flash('Appointment booked successfully', 'success')
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error booking appointment: {str(e)}', 'danger')
        
        return redirect(url_for('appointments'))
    
    # GET request
    appointments_list = Appointment.query.order_by(Appointment.date).all()
    patients_list = Patient.query.all()
    doctors = User.query.filter_by(role='doctor').all()
    
    return render_template('appointments.html', 
                          appointments=appointments_list, 
                          patients=patients_list,
                          doctors=doctors)


@app.route('/billing', methods=['GET', 'POST'])
@login_required(role='receptionist,admin')
def billing():
    if request.method == 'POST':
        patient_id = request.form.get('patient_id')
        amount = request.form.get('amount')
        description = request.form.get('description')
        
        if not patient_id or not amount:
            flash('Please fill all required fields', 'danger')
            return redirect(url_for('billing'))
        
        try:
            bill = Billing(
                patient_id=int(patient_id),
                amount=float(amount),
                description=description
            )
            
            db.session.add(bill)
            db.session.commit()
            
            flash('Invoice created successfully', 'success')
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating invoice: {str(e)}', 'danger')
        
        return redirect(url_for('billing'))
    
    # GET request
    bills = Billing.query.order_by(Billing.created_at.desc()).all()
    patients = Patient.query.all()
    
    return render_template('billing.html', bills=bills, patients=patients)


@app.route('/payments/<int:bill_id>', methods=['POST'])
@login_required(role='receptionist,admin')
def payments(bill_id):
    bill = db.session.get(Billing, bill_id)
    if not bill:
        flash('Invoice not found', 'danger')
        return redirect(url_for('billing'))
    
    if bill.paid:
        flash('This invoice is already paid', 'warning')
        return redirect(url_for('billing'))
    
    try:
        bill.paid = True
        bill.payment_date = datetime.now()
        db.session.commit()
        
        flash(f'Invoice of ${bill.amount} paid successfully', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error processing payment: {str(e)}', 'danger')
    
    return redirect(url_for('billing'))


@app.route('/expenses', methods=['GET', 'POST'])
@login_required(role='admin')
def expenses():
    if request.method == 'POST':
        amount = request.form.get('amount')
        description = request.form.get('description')
        
        if not amount:
            flash('Please enter amount', 'danger')
            return redirect(url_for('expenses'))
        
        try:
            expense = Expense(
                amount=float(amount),
                description=description
            )
            
            db.session.add(expense)
            db.session.commit()
            
            flash('Expense added successfully', 'success')
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding expense: {str(e)}', 'danger')
        
        return redirect(url_for('expenses'))
    
    # GET request
    expenses_list = Expense.query.order_by(Expense.date.desc()).all()
    return render_template('expenses.html', expenses=expenses_list)


@app.route('/financial_reports')
@login_required(role='admin')
def financial_reports():
    financial = calculate_financial_summary()
    
    # Get monthly statistics
    monthly_data = []
    current_year = datetime.now().year
    
    for month in range(1, 13):
        month_revenue = db.session.query(func.sum(Billing.amount)).filter(
            Billing.paid == True,
            func.strftime('%Y', Billing.created_at) == str(current_year),
            func.strftime('%m', Billing.created_at) == f'{month:02d}'
        ).scalar() or 0
        
        month_expenses = db.session.query(func.sum(Expense.amount)).filter(
            func.strftime('%Y', Expense.date) == str(current_year),
            func.strftime('%m', Expense.date) == f'{month:02d}'
        ).scalar() or 0
        
        monthly_data.append({
            'month': month,
            'revenue': month_revenue,
            'expenses': month_expenses,
            'profit': month_revenue - month_expenses
        })
    
    return render_template('financial_reports.html', 
                          revenue=financial['revenue'],
                          expenses=financial['expenses'],
                          profit=financial['profit'],
                          unpaid=financial['unpaid'],
                          monthly_data=monthly_data)


@app.route('/alerts')
@login_required(role='doctor,admin')
def alerts():
    alerts_list = Alert.query.filter_by(resolved=False).order_by(
        Alert.severity.desc(), 
        Alert.created_at.desc()
    ).all()
    
    return render_template('alerts.html', alerts=alerts_list)


@app.route('/resolve_alert/<int:alert_id>')
@login_required(role='doctor,admin')
def resolve_alert(alert_id):
    alert = db.session.get(Alert, alert_id)
    if alert:
        alert.resolved = True
        db.session.commit()
        flash('Alert resolved', 'success')
    
    return redirect(url_for('alerts'))


@app.route('/diagnostics')
@login_required(role='doctor,admin')
def diagnostics():
    patients = Patient.query.filter(Patient.diagnostics.isnot(None)).all()
    return render_template('diagnostics.html', patients=patients)


@app.route('/reports')
@login_required()
def reports():
    patient_count = Patient.query.count()
    appointment_count = Appointment.query.count()
    unpaid_count = Billing.query.filter_by(paid=False).count()
    paid_count = Billing.query.filter_by(paid=True).count()
    
    # Payment rate
    payment_rate = (paid_count / (paid_count + unpaid_count) * 100) if (paid_count + unpaid_count) > 0 else 0
    
    return render_template('reports.html',
                          patient_count=patient_count,
                          appointment_count=appointment_count,
                          unpaid_count=unpaid_count,
                          paid_count=paid_count,
                          payment_rate=payment_rate)


@app.route('/admin', methods=['GET', 'POST'])
@login_required(role='admin')
def admin():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        
        if not username or not password or not role:
            flash('Please fill all fields', 'danger')
            return redirect(url_for('admin'))
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
        else:
            try:
                new_user = User(username=username, password=password, role=role)
                db.session.add(new_user)
                db.session.commit()
                flash(f'User {username} added successfully', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error adding user: {str(e)}', 'danger')
        
        return redirect(url_for('admin'))
    
    # GET request
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin.html', users=users)


@app.route('/patient_portal')
@login_required(role='patient')
def patient_portal():
    user = db.session.get(User, session['user_id'])
    
    # Find patient associated with this user (assume username is same as patient name)
    patient = Patient.query.filter_by(name=user.username).first()
    
    if not patient:
        flash('No medical record linked to your account', 'warning')
        return render_template('patient_portal.html', patient=None, appointments=[], bills=[])
    
    # Get patient appointments
    appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.date.desc()).all()
    
    # Get patient bills
    bills = Billing.query.filter_by(patient_id=patient.id).order_by(Billing.created_at.desc()).all()
    
    return render_template('patient_portal.html', 
                          patient=patient, 
                          appointments=appointments, 
                          bills=bills)


# ==================== Run Application ====================

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    print("\n" + "="*50)
    print("Cardiology Clinic HIS - Hospital Information System")
    print("="*50)
    print("\nDefault Login Credentials:")
    print("   Admin: admin / admin123")
    print("   Doctor: doctor / doctor123")
    print("   Receptionist: receptionist / receptionist123")
    print("   Patient: patient / patient123")
    print("\nServer running on: http://localhost:5000")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
