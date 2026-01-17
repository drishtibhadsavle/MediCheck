import sqlite3
import json

conn = sqlite3.connect('medical_app.db')
cursor = conn.cursor()

print("=" * 80)
print("DATABASE DEBUG - Consultations and Doctors")
print("=" * 80)

# Check consultations
print("\n1. ALL CONSULTATIONS:")
print("-" * 80)
cursor.execute('''
    SELECT c.id, c.user_id, c.symptoms, c.doctor_id, c.status, c.is_satisfactory, c.consultation_date
    FROM consultations c
    ORDER BY c.consultation_date DESC
    LIMIT 10
''')
consultations = cursor.fetchall()
if consultations:
    for c in consultations:
        symptoms = json.loads(c[2]) if c[2] else []
        print(f"ID: {c[0]}, User ID: {c[1]}, Doctor ID: {c[3]}, Status: {c[4]}, Satisfactory: {c[5]}")
        print(f"  Symptoms: {symptoms[:3] if symptoms else 'None'}...")
        print(f"  Date: {c[6]}")
        print()
else:
    print("No consultations found")

# Check consultations assigned to doctors
print("\n2. CONSULTATIONS ASSIGNED TO DOCTORS (status='assigned_to_doctor'):")
print("-" * 80)
cursor.execute('''
    SELECT c.id, c.user_id, c.doctor_id, c.status, c.consultation_date
    FROM consultations c
    WHERE c.status = 'assigned_to_doctor'
    ORDER BY c.consultation_date DESC
''')
assigned = cursor.fetchall()
if assigned:
    for a in assigned:
        print(f"ID: {a[0]}, User ID: {a[1]}, Doctor ID: {a[2]}, Status: {a[3]}, Date: {a[4]}")
else:
    print("No consultations assigned to doctors")

# Check doctors
print("\n3. ALL DOCTORS:")
print("-" * 80)
cursor.execute('''
    SELECT d.id, d.user_id, d.name, u.username
    FROM doctors d
    JOIN users u ON d.user_id = u.id
''')
doctors = cursor.fetchall()
if doctors:
    for d in doctors:
        print(f"Doctor ID: {d[0]}, User ID: {d[1]}, Name: {d[2]}, Username: {d[3]}")
else:
    print("No doctors found")

# Check what consultations would be returned for each doctor
print("\n4. WHAT DOCTORS WOULD SEE:")
print("-" * 80)
for doctor in doctors:
    doctor_id = doctor[0]
    doctor_name = doctor[2]
    
    cursor.execute('''
        SELECT c.id, c.symptoms, c.status
        FROM consultations c
        WHERE c.doctor_id = ? AND c.status = 'assigned_to_doctor'
    ''', (doctor_id,))
    doctor_consultations = cursor.fetchall()
    
    print(f"\n{doctor_name} (Doctor ID: {doctor_id}):")
    if doctor_consultations:
        for c in doctor_consultations:
            symptoms = json.loads(c[1]) if c[1] else []
            print(f"  - Consultation ID: {c[0]}, Status: {c[2]}, Symptoms: {symptoms[:3]}")
    else:
        print(f"  - No consultations assigned")

conn.close()
print("\n" + "=" * 80)
print("DEBUG COMPLETE")
print("=" * 80)
