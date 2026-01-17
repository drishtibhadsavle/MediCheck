import sqlite3

conn = sqlite3.connect('medical_app.db')
cursor = conn.cursor()

print("=" * 80)
print("CHECKING CONDITIONS IN DATABASE")
print("=" * 80)

# Get all conditions
cursor.execute('SELECT id, name, severity FROM conditions ORDER BY name')
conditions = cursor.fetchall()

print(f"\nTotal Conditions: {len(conditions)}")
print("-" * 80)
for c in conditions:
    print(f"{c[0]:<3} {c[1]:<40} {c[2]}")

conn.close()
print("\n" + "=" * 80)
