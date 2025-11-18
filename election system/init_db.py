import sqlite3

conn = sqlite3.connect('election.db')

# Read the schema and execute it
with open('schema.sql') as f:
    conn.executescript(f.read())

print("Database 'election.db' created successfully with all tables.")

conn.commit()
conn.close()    