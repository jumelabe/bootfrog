from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'helpmepls'

DATABASE = 'attendance.db'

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

def calculate_hours(time_in, time_out):
    """Calculate hours between two datetime strings"""
    try:
        dt_in = datetime.strptime(time_in, '%Y-%m-%d %H:%M:%S')
        dt_out = datetime.strptime(time_out, '%Y-%m-%d %H:%M:%S')
        diff = dt_out - dt_in
        hours = diff.total_seconds() / 3600
        return round(hours, 2)
    except:
        return 0.0

# ==================== HOME/MENU ====================

@app.route('/')
def index():
    return render_template('index.html')

# ==================== DEPARTMENTS MANAGEMENT ====================

@app.route('/departments')
def departments():
    conn = get_db_connection()
    departments = conn.execute('SELECT * FROM Departments ORDER BY depCode').fetchall()
    conn.close()
    return render_template('departments.html', departments=departments)

@app.route('/departments/add', methods=['POST'])
def add_department():
    depCode = request.form['depCode']
    depName = request.form['depName']
    depHead = request.form['depHead']
    depTelNo = request.form['depTelNo']

    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO Departments (depCode, depName, depHead, depTelNo) VALUES (?, ?, ?, ?)',
                    (depCode, depName, depHead, depTelNo))
        conn.commit()
        flash('Department added successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Department code already exists!', 'error')
    conn.close()

    return redirect(url_for('departments'))

@app.route('/departments/update/<int:dep_code>', methods=['POST'])
def update_department(dep_code):
    depName = request.form['depName']
    depHead = request.form['depHead']
    depTelNo = request.form['depTelNo']

    conn = get_db_connection()
    conn.execute('UPDATE Departments SET depName = ?, depHead = ?, depTelNo = ? WHERE depCode = ?',
                (depName, depHead, depTelNo, dep_code))
    conn.commit()
    conn.close()

    flash('Department updated successfully!', 'success')
    return redirect(url_for('departments'))

@app.route('/departments/delete/<int:dep_code>', methods=['POST'])
def delete_department(dep_code):
    conn = get_db_connection()
    conn.execute('DELETE FROM Departments WHERE depCode = ?', (dep_code,))
    conn.commit()
    conn.close()

    flash('Department deleted successfully!', 'success')
    return redirect(url_for('departments'))

# ==================== EMPLOYEES MANAGEMENT ====================

@app.route('/employees')
def employees():
    conn = get_db_connection()
    employees = conn.execute('''
        SELECT e.*, d.depName
        FROM Employees e
        LEFT JOIN Departments d ON e.depCode = d.depCode
        ORDER BY e.empID
    ''').fetchall()
    departments = conn.execute('SELECT * FROM Departments ORDER BY depName').fetchall()
    conn.close()
    return render_template('employees.html', employees=employees, departments=departments)

@app.route('/employees/add', methods=['POST'])
def add_employee():
    empID = request.form['empID']
    depCode = request.form['depCode']
    empFName = request.form['empFName']
    empLName = request.form['empLName']
    empRPH = request.form['empRPH']

    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO Employees (empID, depCode, empFName, empLName, empRPH) VALUES (?, ?, ?, ?, ?)',
                    (empID, depCode, empFName, empLName, empRPH))
        conn.commit()
        flash('Employee added successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Employee ID already exists!', 'error')
    conn.close()

    return redirect(url_for('employees'))

@app.route('/employees/update/<int:emp_id>', methods=['POST'])
def update_employee(emp_id):
    depCode = request.form['depCode']
    empFName = request.form['empFName']
    empLName = request.form['empLName']
    empRPH = request.form['empRPH']

    conn = get_db_connection()
    conn.execute('UPDATE Employees SET depCode = ?, empFName = ?, empLName = ?, empRPH = ? WHERE empID = ?',
                (depCode, empFName, empLName, empRPH, emp_id))
    conn.commit()
    conn.close()

    flash('Employee updated successfully!', 'success')
    return redirect(url_for('employees'))

@app.route('/employees/delete/<int:emp_id>', methods=['POST'])
def delete_employee(emp_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Employees WHERE empID = ?', (emp_id,))
    conn.commit()
    conn.close()

    flash('Employee deleted successfully!', 'success')
    return redirect(url_for('employees'))

# ==================== ATTENDANCE RECORDING ====================

@app.route('/attendance')
def attendance():
    conn = get_db_connection()
    attendance_records = conn.execute('''
        SELECT a.*, e.empFName, e.empLName
        FROM Attendance a
        JOIN Employees e ON a.empID = e.empID
        ORDER BY a.attRN DESC
    ''').fetchall()
    employees = conn.execute('SELECT * FROM Employees ORDER BY empLName').fetchall()
    conn.close()
    return render_template('attendance.html', attendance_records=attendance_records, employees=employees)

@app.route('/attendance/add', methods=['POST'])
def add_attendance():
    empID = request.form['empID']
    attDate = request.form['attDate']
    attTimeIn = request.form['attTimeIn']
    attTimeOut = request.form['attTimeOut']

    # Combine date with times
    time_in = f"{attDate} {attTimeIn}:00"
    time_out = f"{attDate} {attTimeOut}:00"

    conn = get_db_connection()
    conn.execute('INSERT INTO Attendance (empID, attDate, attTimeIn, attTimeOut, attStat) VALUES (?, ?, ?, ?, ?)',
                (empID, attDate, time_in, time_out, 'Active'))
    conn.commit()
    conn.close()

    flash('Attendance recorded successfully!', 'success')
    return redirect(url_for('attendance'))

@app.route('/attendance/cancel/<int:att_rn>', methods=['POST'])
def cancel_attendance(att_rn):
    conn = get_db_connection()
    conn.execute('UPDATE Attendance SET attStat = ? WHERE attRN = ?',
                ('Cancelled', att_rn))
    conn.commit()
    conn.close()

    flash('Attendance record cancelled!', 'warning')
    return redirect(url_for('attendance'))

# ==================== ATTENDANCE MONITORING ====================

@app.route('/monitoring')
def monitoring():
    return render_template('monitoring.html')

@app.route('/monitoring/employee', methods=['GET', 'POST'])
def monitoring_employee():
    if request.method == 'POST' or request.args.get('empID'):
        empID = request.form.get('empID') or request.args.get('empID')

        conn = get_db_connection()

        # Get employee info
        employee = conn.execute('''
            SELECT e.*, d.depName
            FROM Employees e
            LEFT JOIN Departments d ON e.depCode = d.depCode
            WHERE e.empID = ?
        ''', (empID,)).fetchone()

        if not employee:
            flash('Employee not found!', 'error')
            conn.close()
            return redirect(url_for('monitoring'))

        # Get attendance records for this employee
        records = conn.execute('''
            SELECT * FROM Attendance
            WHERE empID = ? AND attStat = 'Active'
            ORDER BY attDate DESC
        ''', (empID,)).fetchall()

        conn.close()

        # Calculate total hours and salary
        total_hours = 0
        records_with_hours = []
        for record in records:
            hours = calculate_hours(record['attTimeIn'], record['attTimeOut'])
            total_hours += hours
            records_with_hours.append({
                'attRN': record['attRN'],
                'empID': record['empID'],
                'attTimeIn': record['attTimeIn'],
                'attTimeOut': record['attTimeOut'],
                'hours': hours
            })

        salary = total_hours * employee['empRPH']
        date_generated = datetime.now().strftime('%m/%d/%Y')

        return render_template('monitoring_employee.html',
                             employee=employee,
                             records=records_with_hours,
                             total_hours=total_hours,
                             salary=salary,
                             date_generated=date_generated)

    return render_template('monitoring_employee.html')

@app.route('/monitoring/daterange', methods=['GET', 'POST'])
def monitoring_daterange():
    if request.method == 'POST' or (request.args.get('date_from') and request.args.get('date_to')):
        date_from = request.form.get('date_from') or request.args.get('date_from')
        date_to = request.form.get('date_to') or request.args.get('date_to')

        conn = get_db_connection()

        # Get attendance records in date range
        records = conn.execute('''
            SELECT a.*, e.empFName, e.empLName
            FROM Attendance a
            JOIN Employees e ON a.empID = e.empID
            WHERE a.attDate BETWEEN ? AND ? AND a.attStat = 'Active'
            ORDER BY a.attDate DESC
        ''', (date_from, date_to)).fetchall()

        conn.close()

        # Calculate hours for each record
        total_hours = 0
        records_with_hours = []
        for record in records:
            hours = calculate_hours(record['attTimeIn'], record['attTimeOut'])
            total_hours += hours
            records_with_hours.append({
                'attRN': record['attRN'],
                'empID': record['empID'],
                'empName': f"{record['empLName']}, {record['empFName']}",
                'attTimeIn': record['attTimeIn'],
                'attTimeOut': record['attTimeOut'],
                'hours': hours
            })

        date_generated = datetime.now().strftime('%m/%d/%Y')

        return render_template('monitoring_daterange.html',
                             records=records_with_hours,
                             total_hours=total_hours,
                             date_generated=date_generated,
                             date_from=date_from,
                             date_to=date_to)

    return render_template('monitoring_daterange.html')

if __name__ == '__main__':
    # Initialize database on first run
    import os
    if not os.path.exists(DATABASE):
        init_db()

    app.run(debug=True)
