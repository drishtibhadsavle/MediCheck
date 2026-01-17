import sqlite3
import json

conn = sqlite3.connect('medical_app.db')
cursor = conn.cursor()

print("=" * 80)
print("CHECKING CONSULTATION DATA")
print("=" * 80)

# Get all consultations with patient names
cursor.execute('''
    SELECT c.id, c.user_id, c.symptoms, c.doctor_id, c.status, u.username as patient_name
    FROM consultations c
    JOIN users u ON c.user_id = u.id
''')
consultations = cursor.fetchall()

print("\nALL CONSULTATIONS:")
print("-" * 80)
if consultations:
    for c in consultations:
        symptoms = json.loads(c[2]) if c[2] else []
        print(f"Consultation ID: {c[0]}")
        print(f"  Patient: {c[5]} (ID: {c[1]})")
        print(f"  Doctor ID: {c[3]}")
        print(f"  Status: {c[4]}")
        print(f"  Symptoms: {symptoms}")
        print()
else:
    print("No consultations found")

# Check what sujal's consultations should show
print("\nCHECKING SUJAL'S CONSULTATIONS:")
print("-" * 80)
cursor.execute('''
    SELECT c.id, c.user_id, c.symptoms, c.doctor_id, c.status
    FROM consultations c
    WHERE c.user_id = 7  -- sujal's user ID
''')
sujal_consultations = cursor.fetchall()
if sujal_consultations:
    for c in sujal_consultations:
        symptoms = json.loads(c[2]) if c[2] else []
        print(f"Consultation ID: {c[0]}, Doctor ID: {c[3]}, Status: {c[4]}")
        print(f"  Symptoms: {symptoms}")
else:
    print("No consultations found for sujal (user ID: 7)")

conn.close()
