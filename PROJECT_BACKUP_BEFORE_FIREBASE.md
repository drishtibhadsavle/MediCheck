# MediCheck Project Backup
**Date:** January 17, 2026
**Status:** Before Firebase Integration

---

## Project Overview
AI-powered medical symptom checker with specialized health assessments for obesity and diabetes.

---

## Project Structure

```
medical_disease_prediction/
├── enhanced_medical_app.py          # Main Flask application
├── enhanced_symptoms.py             # Medical symptoms dictionary
├── medical_app.db                   # SQLite database
├── setup_doctors.py                 # Doctor setup script
├── templates/
│   ├── enhanced_home.html          # Main home page with symptom checker
│   ├── doctor_dashboard.html       # Doctor dashboard for consultations
│   ├── welcome.html                # Welcome/landing page
│   ├── specialized_tests.html      # Landing page for specialized tests
│   ├── obesity_test.html           # Obesity risk assessment page
│   └── diabetes_test.html          # Diabetes risk assessment page
└── (other helper scripts)
```

---

## Key Features

### 1. Symptom Checker
- Interactive symptom wheel with 12 categories
- AI-powered prediction using EnhancedMedicalSymptomAnalyzer
- Multiple condition predictions with confidence scores
- Rule-based boosting for accuracy

### 2. Specialized Health Tests
- **Obesity Risk Assessment:** 6 sections, BMI calculation, lifestyle evaluation
- **Diabetes Risk Assessment:** 8 sections, symptom-based evaluation
- Personalized risk scores and recommendations

### 3. User System
- User registration and login (email/password)
- Role-based access (patient/doctor)
- Session management

### 4. Doctor Consultation System
- Patients can request doctor review
- Doctors can view assigned consultations
- Doctor feedback and corrections
- Model feedback integration

### 5. Google Translate Integration
- Multi-language support (16 languages)
- Language selector in header
- Persistent language preference

---

## Database Schema

### Tables:
1. **users** - User accounts (id, username, email, password, user_type)
2. **doctors** - Doctor profiles (id, user_id, specialization, etc.)
3. **consultations** - Patient consultations (id, user_id, symptoms, predicted_conditions, confidence_scores, status, doctor_id, is_satisfactory)
4. **conditions** - Medical conditions (id, name, severity)
5. **symptoms** - Symptom data
6. **model_feedback** - Doctor feedback for model improvement

---

## Flask Routes

### Main Routes:
- `/` - Home page (enhanced_home.html)
- `/welcome` - Welcome page (welcome.html)
- `/doctor` - Doctor dashboard (doctor_dashboard.html)
- `/specialized-tests` - Specialized tests landing page
- `/obesity-test` - Obesity risk assessment
- `/diabetes-test` - Diabetes risk assessment

### API Routes:
- `/api/register` - User registration
- `/api/login` - User login
- `/api/predict` - Symptom prediction
- `/api/consultation/feedback` - Submit consultation feedback
- `/api/doctor/review` - Submit doctor review
- `/api/doctor/assigned-consultations/<doctor_id>` - Get assigned consultations

---

## Authentication System (Current)
- Email/password based
- bcrypt password hashing
- Session-based authentication
- Role detection (patient/doctor)

---

## Key Classes

### EnhancedMedicalSymptomAnalyzer
```python
- get_training_data()
- train_model()
- predict_condition(symptoms)
- generate_explanation(condition, symptoms)
- update_training_data(consultation_id, correct_condition)
- apply_rule_based_boosting(symptoms, probabilities)
```

---

## Frontend Features

### enhanced_home.html
- Symptom wheel with 12 categories
- Quick access cards for diabetes and obesity tests
- Login/Register modals
- Language selector
- Results display with multiple predictions

### doctor_dashboard.html
- Assigned consultations list
- Review modal for feedback
- Statistics display
- Doctor profile management

### specialized_tests.html
- Landing page with two test cards
- Links to obesity and diabetes tests
- Information about each test

### obesity_test.html
- 6 assessment sections
- BMI calculation
- Risk scoring
- Recommendations

### diabetes_test.html
- 8 assessment sections
- Symptom evaluation
- Risk scoring
- Recommendations

---

## Current Dependencies
- Flask
- scikit-learn
- numpy
- bcrypt
- sqlite3
- Tailwind CSS (CDN)
- Lucide Icons (CDN)
- Google Translate (CDN)

---

## Pending Features (Before Firebase)
- None - current system is fully functional

---

## Next Steps: Firebase Integration

### To Add:
1. Firebase Authentication (replace/enhance current auth)
2. Firebase Cloud Messaging (push notifications)
3. Device token management
4. Notification system for:
   - User notifications when doctor responds
   - Doctor notifications for new consultations

### Files to Create:
- `firebase_config.py` - Firebase configuration
- `firebase_auth.py` - Firebase authentication helpers
- `firebase_messaging.py` - FCM notification helpers

### Files to Modify:
- `enhanced_medical_app.py` - Add Firebase integration
- `templates/enhanced_home.html` - Add Firebase SDK, notification permission
- `templates/doctor_dashboard.html` - Add notification support
- Database - Add `device_tokens` table

---

## Notes
- All routes are working
- Database is initialized
- Symptom prediction is functional
- Specialized tests are separated and working
- Google Translate is integrated
- Quick access cards added to home page

---

**Backup Complete.** Ready to proceed with Firebase integration.
