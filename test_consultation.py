import sqlite3
import json

conn = sqlite3.connect('medical_app.db')
cursor = conn.cursor()

print("=" * 80)
print("COMPREHENSIVE DATABASE DEBUG")
print("=" * 80)

# Check users
print("\n1. USERS TABLE:")
print("-" * 80)
cursor.execute('SELECT id, username, email, user_type FROM users')
users = cursor.fetchall()
if users:
    for u in users:
        print(f"ID: {u[0]}, Username: {u[1]}, Email: {u[2]}, Type: {u[3]}")
else:
    print("No users found")

# Check consultations
print("\n2. CONSULTATIONS TABLE:")
print("-" * 80)
cursor.execute('SELECT id, user_id, symptoms, doctor_id, status, is_satisfactory FROM consultations')
consultations = cursor.fetchall()
if consultations:
    for c in consultations:
        symptoms = json.loads(c[2]) if c[2] else []
        print(f"ID: {c[0]}, User ID: {c[1]}, Doctor ID: {c[3]}, Status: {c[4]}, Satisfactory: {c[5]}")
        print(f"  Symptoms: {symptoms}")
else:
    print("No consultations found")

# Check model_feedback
print("\n3. MODEL FEEDBACK TABLE:")
print("-" * 80)
cursor.execute('SELECT id, consultation_id, doctor_id, original_prediction, doctor_correction, is_approved FROM model_feedback')
feedback = cursor.fetchall()
if feedback:
    for f in feedback:
        print(f"ID: {f[0]}, Consultation ID: {f[1]}, Doctor ID: {f[2]}, Approved: {f[5]}")
else:
    print("No feedback found")

# Check doctors
print("\n4. DOCTORS TABLE:")
print("-" * 80)
cursor.execute('SELECT d.id, d.user_id, d.name, u.username FROM doctors d JOIN users u ON d.user_id = u.id')
doctors = cursor.fetchall()
if doctors:
    for d in doctors:
        print(f"Doctor ID: {d[0]}, User ID: {d[1]}, Name: {d[2]}, Username: {d[3]}")
else:
    print("No doctors found")

# Test consultation creation
print("\n5. TESTING CONSULTATION CREATION:")
print("-" * 80)
if users:
    # Find a patient user
    patient = next((u for u in users if u[3] == 'patient'), None)
    if patient:
        print(f"Found patient: {patient[1]} (ID: {patient[0]})")
        
        # Create a test consultation
        test_symptoms = ['fever', 'cough', 'headache']
        test_predictions = [{'condition': 'Flu', 'confidence': 0.8}]
        
        cursor.execute('''
            INSERT INTO consultations (user_id, symptoms, predicted_conditions, confidence_scores, explanations)
            VALUES (?, ?, ?, ?, ?)
        ''', (patient[0], json.dumps(test_symptoms), 
              json.dumps(test_predictions), 
              json.dumps([0.8]),
              json.dumps([{'primary_reason': 'Test explanation'}])))
        
        consultation_id = cursor.lastrowid
        print(f"Created test consultation ID: {consultation_id}")
        
        # Assign to a doctor
        if doctors:
            doctor = doctors[0]
            cursor.execute('''
                UPDATE consultations 
                SET doctor_id = ?, status = 'assigned_to_doctor'
                WHERE id = ?
            ''', (doctor[0], consultation_id))
            print(f"Assigned to doctor: {doctor[2]} (Doctor ID: {doctor[0]})")
        
        conn.commit()
        print("Test consultation created and assigned successfully!")
    else:
        print("No patient users found")
else:
    print("No users found")

# Verify the consultation
print("\n6. VERIFYING TEST CONSULTATION:")
print("-" * 80)
cursor.execute('''
    SELECT c.id, c.user_id, c.doctor_id, c.status, u.username, d.name
    FROM consultations c
    LEFT JOIN users u ON c.user_id = u.id
    LEFT JOIN doctors d ON c.doctor_id = d.id
    WHERE c.status = 'assigned_to_doctor'
''')
assigned = cursor.fetchall()
if assigned:
    for a in assigned:
        print(f"Consultation ID: {a[0]}, User: {a[4]}, Doctor: {a[5]}, Status: {a[3]}")
else:
    print("No consultations with status 'assigned_to_doctor'")

conn.close()
print("\n" + "=" * 80)
print("DEBUG COMPLETE")
print("=" * 80)
