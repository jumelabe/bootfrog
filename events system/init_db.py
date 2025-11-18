import sqlite3

conn = sqlite3.connect('registration.db')

# Read the schema and execute it
with open('schema.sql') as f:
    conn.executescript(f.read())

print("Database 'registration.db' created successfully with all tables.")

conn.commit()
conn.close()    