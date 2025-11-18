import sqlite3

conn = sqlite3.connect('intramurals.db')

# Read the schema and execute it
with open('schema.sql') as f:
    conn.executescript(f.read())

print("Database 'intramurals.db' created successfully with all tables.")

conn.commit()
conn.close()    