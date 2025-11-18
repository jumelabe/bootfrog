from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a random secret key

DATABASE = 'registration.db'

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database using schema.sql"""
    conn = get_db_connection()
    with open('schema.sql', 'r') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()

# Home route
@app.route('/')
def index():
    return render_template('index.html')

# ==================== EVENTS MANAGEMENT ====================

@app.route('/events')
def events():
    conn = get_db_connection()
    events = conn.execute('SELECT * FROM Events ORDER BY evDate DESC').fetchall()
    conn.close()
    return render_template('events.html', events=events)

@app.route('/events/add', methods=['POST'])
def add_event():
    evName = request.form['evName']
    evDate = request.form['evDate']
    evVenue = request.form['evVenue']
    evRFee = request.form['evRFee']

    conn = get_db_connection()
    conn.execute('INSERT INTO Events (evName, evDate, evVenue, evRFee) VALUES (?, ?, ?, ?)',
                 (evName, evDate, evVenue, evRFee))
    conn.commit()
    conn.close()

    flash('Event added successfully!', 'success')
    return redirect(url_for('events'))

@app.route('/events/search', methods=['GET'])
def search_event():
    search_query = request.args.get('search', '')
    conn = get_db_connection()

    if search_query.isdigit():
        # Search by ID
        events = conn.execute('SELECT * FROM Events WHERE evCode = ?',
                            (search_query,)).fetchall()
    else:
        # Search by name
        events = conn.execute('SELECT * FROM Events WHERE evName LIKE ?',
                            (f'%{search_query}%',)).fetchall()

    all_events = conn.execute('SELECT * FROM Events ORDER BY evDate DESC').fetchall()
    conn.close()

    return render_template('events.html', events=all_events, search_results=events,
                         search_mode=True, search_query=search_query)

@app.route('/events/update/<int:event_id>', methods=['POST'])
def update_event(event_id):
    evName = request.form['evName']
    evDate = request.form['evDate']
    evVenue = request.form['evVenue']
    evRFee = request.form['evRFee']

    conn = get_db_connection()
    conn.execute('UPDATE Events SET evName = ?, evDate = ?, evVenue = ?, evRFee = ? WHERE evCode = ?',
                 (evName, evDate, evVenue, evRFee, event_id))
    conn.commit()
    conn.close()

    flash('Event updated successfully!', 'success')
    return redirect(url_for('events'))

@app.route('/events/delete/<int:event_id>', methods=['POST'])
def delete_event(event_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Events WHERE evCode = ?', (event_id,))
    conn.commit()
    conn.close()

    flash('Event deleted successfully!', 'success')
    return redirect(url_for('events'))

# ==================== PARTICIPANTS MANAGEMENT ====================

@app.route('/participants')
def participants():
    conn = get_db_connection()
    participants = conn.execute('SELECT * FROM Participants ORDER BY partLName, partFName').fetchall()
    conn.close()
    return render_template('participants.html', participants=participants)

@app.route('/participants/add', methods=['POST'])
def add_participant():
    partFName = request.form['partFName']
    partLName = request.form['partLName']
    partDiscRate = request.form['partDiscRate']

    conn = get_db_connection()
    conn.execute('INSERT INTO Participants (partFName, partLName, partDiscRate) VALUES (?, ?, ?)',
                 (partFName, partLName, partDiscRate))
    conn.commit()
    conn.close()

    flash('Participant added successfully!', 'success')
    return redirect(url_for('participants'))

@app.route('/participants/search', methods=['GET'])
def search_participant():
    search_query = request.args.get('search', '')
    conn = get_db_connection()

    if search_query.isdigit():
        # Search by ID
        participants_search = conn.execute('SELECT * FROM Participants WHERE partID = ?',
                                         (search_query,)).fetchall()
    else:
        # Search by name
        participants_search = conn.execute(
            'SELECT * FROM Participants WHERE partFName LIKE ? OR partLName LIKE ?',
            (f'%{search_query}%', f'%{search_query}%')).fetchall()

    all_participants = conn.execute('SELECT * FROM Participants ORDER BY partLName, partFName').fetchall()
    conn.close()

    return render_template('participants.html', participants=all_participants,
                         search_results=participants_search, search_mode=True,
                         search_query=search_query)

@app.route('/participants/update/<int:participant_id>', methods=['POST'])
def update_participant(participant_id):
    partFName = request.form['partFName']
    partLName = request.form['partLName']
    partDiscRate = request.form['partDiscRate']

    conn = get_db_connection()
    conn.execute('UPDATE Participants SET partFName = ?, partLName = ?, partDiscRate = ? WHERE partID = ?',
                 (partFName, partLName, partDiscRate, participant_id))
    conn.commit()
    conn.close()

    flash('Participant updated successfully!', 'success')
    return redirect(url_for('participants'))

@app.route('/participants/delete/<int:participant_id>', methods=['POST'])
def delete_participant(participant_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Participants WHERE partID = ?', (participant_id,))
    conn.commit()
    conn.close()

    flash('Participant deleted successfully!', 'success')
    return redirect(url_for('participants'))

# ==================== REGISTRATION ====================

@app.route('/register', methods=['GET', 'POST'])
def register():
    conn = get_db_connection()

    if request.method == 'POST':
        partID = request.form['partID']
        evCode = request.form['evCode']
        regPMode = request.form['regPMode']
        regDate = datetime.now().strftime('%Y-%m-%d')

        # Get event fee and participant discount rate
        event = conn.execute('SELECT evRFee FROM Events WHERE evCode = ?', (evCode,)).fetchone()
        participant = conn.execute('SELECT partDiscRate FROM Participants WHERE partID = ?',
                                  (partID,)).fetchone()

        # Calculate total fee: regTotFee = evRFee - (evRFee * partDiscRate)
        evRFee = event['evRFee']
        partDiscRate = participant['partDiscRate']
        regTotFee = evRFee - (evRFee * partDiscRate)

        # Insert registration
        conn.execute('INSERT INTO Registration (regDate, regTotFee, regPMode, partID, evCode) VALUES (?, ?, ?, ?, ?)',
                     (regDate, regTotFee, regPMode, partID, evCode))
        conn.commit()

        flash('Registration completed successfully!', 'success')
        return redirect(url_for('register'))

    # GET request - show form and registrations
    participants = conn.execute('SELECT * FROM Participants ORDER BY partLName, partFName').fetchall()
    events = conn.execute('SELECT * FROM Events ORDER BY evName').fetchall()

    # Get all registrations with JOIN to show details (ordered by latest first)
    registrations = conn.execute('''
        SELECT r.regCode, r.regDate, r.regTotFee, r.regPMode,
               p.partFName || ' ' || p.partLName as participantName,
               e.evName
        FROM Registration r
        JOIN Participants p ON r.partID = p.partID
        JOIN Events e ON r.evCode = e.evCode
        ORDER BY r.regDate DESC, r.regCode DESC
    ''').fetchall()

    conn.close()

    return render_template('register.html', participants=participants,
                         events=events, registrations=registrations)

# ==================== MONITORING ====================

@app.route('/monitoring', methods=['GET'])
def monitoring():
    conn = get_db_connection()

    # Get all events for the dropdown
    events = conn.execute('SELECT * FROM Events ORDER BY evName').fetchall()

    selected_event_id = request.args.get('event_id', type=int)

    if selected_event_id:
        # Get event details
        event = conn.execute('SELECT * FROM Events WHERE evCode = ?',
                           (selected_event_id,)).fetchone()

        # Get all registrations for this event
        registrations = conn.execute('''
            SELECT r.regDate, r.regTotFee,
                   p.partFName || ' ' || p.partLName as participantName,
                   e.evName,
                   e.evRFee
            FROM Registration r
            JOIN Participants p ON r.partID = p.partID
            JOIN Events e ON r.evCode = e.evCode
            WHERE r.evCode = ?
            ORDER BY r.regDate DESC
        ''', (selected_event_id,)).fetchall()

        # Calculate aggregate functions
        total_records = len(registrations)
        total_fees_paid = sum(reg['regTotFee'] for reg in registrations)

        # Total amount of discounts = (Total Records * evRFee) - Total Fees Paid
        if total_records > 0 and event:
            total_discounts = (total_records * event['evRFee']) - total_fees_paid
        else:
            total_discounts = 0

        conn.close()

        return render_template('monitoring.html', events=events,
                             registrations=registrations,
                             selected_event_id=selected_event_id,
                             total_records=total_records,
                             total_fees_paid=total_fees_paid,
                             total_discounts=total_discounts,
                             event=event)

    conn.close()
    return render_template('monitoring.html', events=events)

if __name__ == '__main__':
    # Initialize database on first run
    import os
    if not os.path.exists(DATABASE):
        init_db()

    app.run(debug=True)
