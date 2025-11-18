from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your_secret_key_change_in_production'

DATABASE = 'intramurals.db'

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

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'userName' not in session:
            flash('Please login first!', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(allowed_roles):
    """Decorator to require specific role"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'userName' not in session:
                flash('Please login first!', 'error')
                return redirect(url_for('login'))
            if session.get('role') not in allowed_roles:
                flash('You do not have permission to access this page!', 'error')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ==================== HOME & AUTH ROUTES ====================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        userName = request.form['userName']
        password = request.form['password']
        confirmPassword = request.form['confirmPassword']
        role = request.form['role']

        if password != confirmPassword:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('register'))

        conn = get_db_connection()

        # Check if username already exists
        existing_user = conn.execute('SELECT userName FROM Registration WHERE userName = ?',
                                    (userName,)).fetchone()
        if existing_user:
            flash('Username already exists!', 'error')
            conn.close()
            return redirect(url_for('register'))

        # Insert into Registration table
        conn.execute('INSERT INTO Registration (userName, password, role) VALUES (?, ?, ?)',
                    (userName, password, role))
        conn.commit()
        conn.close()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        userName = request.form['userName']
        password = request.form['password']

        conn = get_db_connection()
        user = conn.execute('SELECT * FROM Registration WHERE userName = ? AND password = ?',
                          (userName, password)).fetchone()
        conn.close()

        if user:
            session['userName'] = user['userName']
            session['role'] = user['role']
            flash(f'Welcome, {userName}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!', 'error')
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    role = session.get('role')
    userName = session.get('userName')

    conn = get_db_connection()

    # Get user details based on role
    user_details = None
    if role in ['tournament manager', 'coach', 'dean']:
        table_map = {
            'tournament manager': 'TournamentManager',
            'coach': 'Coach',
            'dean': 'Dean'
        }
        table = table_map.get(role)
        user_details = conn.execute(f'SELECT * FROM {table} WHERE userName = ?',
                                   (userName,)).fetchone()
    elif role == 'athlete':
        user_details = conn.execute('SELECT * FROM AthletesProfile WHERE idNum = ?',
                                   (userName,)).fetchone()

    conn.close()

    return render_template('dashboard.html', role=role, user_details=user_details)

# ==================== ADMIN - DEPARTMENT MANAGEMENT ====================

@app.route('/admin/departments')
@role_required(['admin'])
def admin_departments():
    conn = get_db_connection()
    departments = conn.execute('SELECT * FROM Department ORDER BY deptName').fetchall()
    conn.close()
    return render_template('admin_departments.html', departments=departments)

@app.route('/admin/departments/add', methods=['POST'])
@role_required(['admin'])
def add_department():
    deptName = request.form['deptName']

    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO Department (deptName) VALUES (?)', (deptName,))
        conn.commit()
        flash('Department added successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Department already exists!', 'error')
    conn.close()

    return redirect(url_for('admin_departments'))

@app.route('/admin/departments/update/<int:dept_id>', methods=['POST'])
@role_required(['admin'])
def update_department(dept_id):
    deptName = request.form['deptName']

    conn = get_db_connection()
    conn.execute('UPDATE Department SET deptName = ? WHERE deptID = ?',
                (deptName, dept_id))
    conn.commit()
    conn.close()

    flash('Department updated successfully!', 'success')
    return redirect(url_for('admin_departments'))

@app.route('/admin/departments/delete/<int:dept_id>', methods=['POST'])
@role_required(['admin'])
def delete_department(dept_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Department WHERE deptID = ?', (dept_id,))
    conn.commit()
    conn.close()

    flash('Department deleted successfully!', 'success')
    return redirect(url_for('admin_departments'))

# ==================== TOURNAMENT MANAGER - EVENT MANAGEMENT ====================

@app.route('/tournament/events')
@role_required(['tournament manager'])
def tournament_events():
    conn = get_db_connection()
    events = conn.execute('''
        SELECT e.*, tm.fName || ' ' || tm.lName as managerName
        FROM Event e
        LEFT JOIN TournamentManager tm ON e.tournamentManager = tm.userName
        ORDER BY e.eventID DESC
    ''').fetchall()

    # Get all tournament managers for dropdown
    managers = conn.execute('SELECT userName, fName, lName FROM TournamentManager').fetchall()
    conn.close()

    return render_template('tournament_events.html', events=events, managers=managers)

@app.route('/tournament/events/add', methods=['POST'])
@role_required(['tournament manager'])
def add_event():
    category = request.form['category']
    eventName = request.form['eventName']
    noOfParticipant = request.form['noOfParticipant']
    tournamentManager = request.form.get('tournamentManager', session.get('userName'))

    conn = get_db_connection()
    conn.execute('INSERT INTO Event (category, eventName, noOfParticipant, tournamentManager) VALUES (?, ?, ?, ?)',
                (category, eventName, noOfParticipant, tournamentManager))
    conn.commit()
    conn.close()

    flash('Event added successfully!', 'success')
    return redirect(url_for('tournament_events'))

@app.route('/tournament/events/update/<int:event_id>', methods=['POST'])
@role_required(['tournament manager'])
def update_event(event_id):
    category = request.form['category']
    eventName = request.form['eventName']
    noOfParticipant = request.form['noOfParticipant']
    tournamentManager = request.form.get('tournamentManager')

    conn = get_db_connection()
    conn.execute('UPDATE Event SET category = ?, eventName = ?, noOfParticipant = ?, tournamentManager = ? WHERE eventID = ?',
                (category, eventName, noOfParticipant, tournamentManager, event_id))
    conn.commit()
    conn.close()

    flash('Event updated successfully!', 'success')
    return redirect(url_for('tournament_events'))

@app.route('/tournament/events/delete/<int:event_id>', methods=['POST'])
@role_required(['tournament manager'])
def delete_event(event_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Event WHERE eventID = ?', (event_id,))
    conn.commit()
    conn.close()

    flash('Event deleted successfully!', 'success')
    return redirect(url_for('tournament_events'))

# ==================== PROFILE MANAGEMENT (FOR ROLE-SPECIFIC USERS) ====================

@app.route('/profile/complete', methods=['GET', 'POST'])
@login_required
def complete_profile():
    role = session.get('role')
    userName = session.get('userName')

    if request.method == 'POST':
        conn = get_db_connection()

        if role == 'tournament manager':
            fName = request.form['fName']
            lName = request.form['lName']
            mobile = request.form['mobile']
            deptID = request.form.get('deptID')

            # Check if profile already exists
            existing = conn.execute('SELECT userName FROM TournamentManager WHERE userName = ?',
                                  (userName,)).fetchone()
            if existing:
                conn.execute('UPDATE TournamentManager SET fName = ?, lName = ?, mobile = ?, deptID = ? WHERE userName = ?',
                            (fName, lName, mobile, deptID, userName))
            else:
                conn.execute('INSERT INTO TournamentManager (userName, fName, lName, mobile, deptID) VALUES (?, ?, ?, ?, ?)',
                            (userName, fName, lName, mobile, deptID))

        elif role == 'coach':
            fName = request.form['fName']
            lName = request.form['lName']
            mobile = request.form['mobile']
            deptID = request.form.get('deptID')

            existing = conn.execute('SELECT userName FROM Coach WHERE userName = ?',
                                  (userName,)).fetchone()
            if existing:
                conn.execute('UPDATE Coach SET fName = ?, lName = ?, mobile = ?, deptID = ? WHERE userName = ?',
                            (fName, lName, mobile, deptID, userName))
            else:
                conn.execute('INSERT INTO Coach (userName, fName, lName, mobile, deptID) VALUES (?, ?, ?, ?, ?)',
                            (userName, fName, lName, mobile, deptID))

        elif role == 'dean':
            fName = request.form['fName']
            lName = request.form['lName']
            mobile = request.form['mobile']
            deptID = request.form.get('deptID')

            existing = conn.execute('SELECT userName FROM Dean WHERE userName = ?',
                                  (userName,)).fetchone()
            if existing:
                conn.execute('UPDATE Dean SET fName = ?, lName = ?, mobile = ?, deptID = ? WHERE userName = ?',
                            (fName, lName, mobile, deptID, userName))
            else:
                conn.execute('INSERT INTO Dean (userName, fName, lName, mobile, deptID) VALUES (?, ?, ?, ?, ?)',
                            (userName, fName, lName, mobile, deptID))

        conn.commit()
        conn.close()
        flash('Profile completed successfully!', 'success')
        return redirect(url_for('dashboard'))

    # GET request - show form
    conn = get_db_connection()
    departments = conn.execute('SELECT * FROM Department ORDER BY deptName').fetchall()

    # Get existing profile if any
    profile = None
    if role in ['tournament manager', 'coach', 'dean']:
        table_map = {
            'tournament manager': 'TournamentManager',
            'coach': 'Coach',
            'dean': 'Dean'
        }
        table = table_map.get(role)
        profile = conn.execute(f'SELECT * FROM {table} WHERE userName = ?',
                             (userName,)).fetchone()

    conn.close()
    return render_template('complete_profile.html', role=role, departments=departments, profile=profile)

if __name__ == '__main__':
    # Initialize database on first run
    if not os.path.exists(DATABASE):
        init_db()

    app.run(debug=True)
