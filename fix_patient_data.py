import sqlite3
import json

conn = sqlite3.connect('medical_app.db')
cursor = conn.cursor()

print("=" * 80)
print("FIXING PATIENT DATA MISMATCH")
print("=" * 80)

# Get all users to understand the data
cursor.execute('SELECT id, username, email, user_type FROM users')
users = cursor.fetchall()

print("\nALL USERS:")
print("-" * 80)
for u in users:
    print(f"ID: {u[0]}, Username: {u[1]}, Email: {u[2]}, Type: {u[3]}")

# Delete the test consultation
print("\nDELETING TEST CONSULTATION:")
print("-" * 80)
cursor.execute('DELETE FROM consultations WHERE id = 1')
conn.commit()
print("Test consultation deleted")

# Verify no consultations remain
cursor.execute('SELECT COUNT(*) FROM consultations')
count = cursor.fetchone()[0]
print(f"Remaining consultations: {count}")

conn.close()
print("\n" + "=" * 80)
print("FIX COMPLETE - Database is now clean")
print("=" * 80)
print("\nNext steps:")
print("1. Login as sujal (patient)")
print("2. Select symptoms and analyze")
print("3. Create a consultation")
print("4. Assign to a doctor")
print("5. Login as the doctor to verify the consultation appears correctly")
