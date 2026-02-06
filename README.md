# Cardiology Clinic HIS - Hospital Information System

A comprehensive web-based Hospital Information System for managing a cardiology clinic. Built with Flask and SQLAlchemy.

## Features

### Core Modules
- **Patient Management**: Register, view, and manage patient records
- **Appointments**: Schedule and manage patient appointments
- **Billing & Invoicing**: Create invoices and track payments
- **Expenses**: Record and monitor clinic expenses
- **Medical Alerts**: Automatic alerts based on patient vital signs
- **Financial Reports**: Monthly and annual financial summaries
- **User Management**: Role-based access control (Admin, Doctor, Receptionist, Patient)
- **Patient Portal**: Patients can view their own records, appointments, and bills

### Key Features
- Role-based authentication and authorization
- Automatic medical alerts for abnormal vital signs (BP, Heart Rate, Cholesterol)
- Financial tracking with revenue, expenses, and profit calculations
- Responsive design with Bootstrap 5
- Print-friendly medical reports

## Default Login Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Doctor | doctor | doctor123 |
| Receptionist | receptionist | receptionist123 |
| Patient | patient | patient123 |

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. Navigate to the project directory:
```bash
cd clinic_his
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

4. Open your browser and navigate to:
```
http://localhost:5000
```

## Project Structure

```
clinic_his/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── cardiology_his.db     # SQLite database (created on first run)
├── templates/            # HTML templates
│   ├── login.html
│   ├── dashboard.html
│   ├── patients.html
│   ├── patient_detail.html
│   ├── appointments.html
│   ├── billing.html
│   ├── expenses.html
│   ├── alerts.html
│   ├── financial_reports.html
│   ├── reports.html
│   ├── admin.html
│   ├── patient_portal.html
│   ├── diagnostics.html
│   └── report.html
└── static/               # Static files (CSS, JS, images)
    ├── css/
    └── js/
```

## User Roles & Permissions

### Admin
- Full access to all features
- User management
- Financial reports
- Expense tracking
- All patient and appointment management

### Doctor
- View and add patients
- View appointments
- Update patient diagnostics
- View and resolve medical alerts
- Generate patient reports

### Receptionist
- View patients
- Create invoices
- Process payments
- View appointments

### Patient
- View own medical records
- View appointments
- View billing history

## Medical Alert System

The system automatically generates alerts based on patient vital signs:

### Blood Pressure
- **High**: Systolic > 140 or Diastolic > 90 (High severity)
- **Low**: Systolic < 90 or Diastolic < 60 (Medium severity)

### Heart Rate
- **High**: > 100 bpm (High severity)
- **Low**: < 60 bpm (Medium severity)

### Cholesterol
- **High**: > 200 mg/dL (Medium severity)

### Vitals Format
Enter vitals in this format:
```
BP:120/80, HR:72, Chol:190
```

## Database Models

### User
- id, username, password, role, created_at

### Patient
- id, name, age, gender, phone, address
- history, medications, diagnostics, vitals
- doctor_id, created_at

### Appointment
- id, patient_id, doctor_id, date, status, notes

### Billing
- id, patient_id, amount, description, paid, payment_date

### Expense
- id, amount, description, date

### Alert
- id, patient_id, message, severity, created_at, resolved

### MedicalRecord
- id, patient_id, doctor_id, diagnosis, treatment, prescription, notes

## API Endpoints

| Endpoint | Method | Description | Access |
|----------|--------|-------------|--------|
| / | GET | Redirect to login | All |
| /login | GET/POST | Login page | All |
| /logout | GET | Logout | Authenticated |
| /dashboard | GET | Main dashboard | Authenticated |
| /patients | GET/POST | Patient list/Add | Doctor, Admin |
| /patient/<id> | GET/POST | Patient details | Authenticated |
| /appointments | GET/POST | Appointments | Authenticated |
| /billing | GET/POST | Billing | Receptionist, Admin |
| /payments/<bill_id> | POST | Process payment | Receptionist, Admin |
| /expenses | GET/POST | Expenses | Admin |
| /financial_reports | GET | Financial reports | Admin |
| /alerts | GET | Medical alerts | Doctor, Admin |
| /resolve_alert/<id> | GET | Resolve alert | Doctor, Admin |
| /diagnostics | GET | Diagnostics list | Doctor, Admin |
| /reports | GET | General reports | Authenticated |
| /admin | GET/POST | User management | Admin |
| /patient_portal | GET | Patient portal | Patient |
| /generate_report/<id> | GET | Generate report | Doctor, Admin |

## Security Notes

- Change the default `secret_key` in production
- Use strong passwords for production deployment
- Consider using environment variables for sensitive configuration
- The default password storage is plaintext - consider using password hashing (e.g., bcrypt) for production

## Development

### Adding New Features
1. Define models in `app.py`
2. Create routes with appropriate decorators
3. Create HTML templates in `templates/`
4. Add navigation links in base templates

### Database Migrations
For production, consider using Flask-Migrate for database migrations:
```bash
pip install Flask-Migrate
```

## Troubleshooting

### Database Issues
If you encounter database errors, you can reset the database:
```bash
rm cardiology_his.db
python app.py  # This will recreate the database
```

### Port Already in Use
If port 5000 is in use, modify the last line in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Use different port
```

## License

This project is open source and available for educational and commercial use.

## Support

For issues or questions, please contact the system administrator.

---

**Cardiology Clinic HIS** - Built with ❤️ using Flask & Bootstrap
