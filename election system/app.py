from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here_change_in_production'

DATABASE = 'election.db'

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

# ==================== HOME ROUTE ====================

@app.route('/')
def index():
    return render_template('index.html')

# ==================== ADMIN - POSITIONS MANAGEMENT ====================

@app.route('/admin')
def admin_dashboard():
    return render_template('admin_dashboard.html')

@app.route('/admin/positions')
def admin_positions():
    conn = get_db_connection()
    positions = conn.execute('SELECT * FROM Positions ORDER BY posID').fetchall()
    conn.close()
    return render_template('admin_positions.html', positions=positions)

@app.route('/admin/positions/add', methods=['POST'])
def add_position():
    posName = request.form['posName']
    numOfPositions = request.form['numOfPositions']
    posStat = request.form['posStat']

    conn = get_db_connection()
    conn.execute('INSERT INTO Positions (posName, numOfPositions, posStat) VALUES (?, ?, ?)',
                 (posName, numOfPositions, posStat))
    conn.commit()
    conn.close()

    flash('Position added successfully!', 'success')
    return redirect(url_for('admin_positions'))


@app.route('/admin/positions/update/<int:position_id>', methods=['POST'])
def update_position(position_id):
    posName = request.form['posName']
    numOfPositions = request.form['numOfPositions']
    posStat = request.form['posStat']

    conn = get_db_connection()
    conn.execute('UPDATE Positions SET posName = ?, numOfPositions = ?, posStat = ? WHERE posID = ?',
                 (posName, numOfPositions, posStat, position_id))
    conn.commit()
    conn.close()

    flash('Position updated successfully!', 'success')
    return redirect(url_for('admin_positions'))

@app.route('/admin/positions/deactivate/<int:position_id>', methods=['POST'])
def deactivate_position(position_id):
    conn = get_db_connection()
    conn.execute('UPDATE Positions SET posStat = ? WHERE posID = ?', ('closed', position_id))
    conn.commit()
    conn.close()

    flash('Position deactivated (closed) successfully!', 'warning')
    return redirect(url_for('admin_positions'))

# ==================== ADMIN - CANDIDATES MANAGEMENT ====================

@app.route('/admin/candidates')
def admin_candidates():
    conn = get_db_connection()
    candidates = conn.execute('''
        SELECT c.*, p.posName
        FROM Candidates c
        JOIN Positions p ON c.posID = p.posID
        ORDER BY c.posID, c.candLName
    ''').fetchall()
    positions = conn.execute('SELECT * FROM Positions ORDER BY posName').fetchall()
    conn.close()
    return render_template('admin_candidates.html', candidates=candidates, positions=positions)

@app.route('/admin/candidates/add', methods=['POST'])
def add_candidate():
    candFName = request.form['candFName']
    candMName = request.form.get('candMName', '')
    candLName = request.form['candLName']
    posID = request.form['posID']
    candStat = request.form['candStat']

    conn = get_db_connection()
    conn.execute('INSERT INTO Candidates (candFName, candMName, candLName, posID, candStat) VALUES (?, ?, ?, ?, ?)',
                 (candFName, candMName, candLName, posID, candStat))
    conn.commit()
    conn.close()

    flash('Candidate added successfully!', 'success')
    return redirect(url_for('admin_candidates'))


@app.route('/admin/candidates/update/<int:candidate_id>', methods=['POST'])
def update_candidate(candidate_id):
    candFName = request.form['candFName']
    candMName = request.form.get('candMName', '')
    candLName = request.form['candLName']
    posID = request.form['posID']
    candStat = request.form['candStat']

    conn = get_db_connection()
    conn.execute('UPDATE Candidates SET candFName = ?, candMName = ?, candLName = ?, posID = ?, candStat = ? WHERE candID = ?',
                 (candFName, candMName, candLName, posID, candStat, candidate_id))
    conn.commit()
    conn.close()

    flash('Candidate updated successfully!', 'success')
    return redirect(url_for('admin_candidates'))

@app.route('/admin/candidates/deactivate/<int:candidate_id>', methods=['POST'])
def deactivate_candidate(candidate_id):
    conn = get_db_connection()
    conn.execute('UPDATE Candidates SET candStat = ? WHERE candID = ?', ('inactive', candidate_id))
    conn.commit()
    conn.close()

    flash('Candidate deactivated successfully!', 'warning')
    return redirect(url_for('admin_candidates'))

# ==================== ADMIN - VOTERS MANAGEMENT ====================

@app.route('/admin/voters')
def admin_voters():
    conn = get_db_connection()
    voters = conn.execute('SELECT * FROM Voters ORDER BY voterLName, voterFName').fetchall()
    conn.close()
    return render_template('admin_voters.html', voters=voters)

@app.route('/admin/voters/add', methods=['POST'])
def add_voter():
    voterPass = request.form['voterPass']
    voterFName = request.form['voterFName']
    voterMName = request.form.get('voterMName', '')
    voterLName = request.form['voterLName']
    voterStat = request.form['voterStat']

    conn = get_db_connection()
    conn.execute('INSERT INTO Voters (voterPass, voterFName, voterMName, voterLName, voterStat, voted) VALUES (?, ?, ?, ?, ?, ?)',
                 (voterPass, voterFName, voterMName, voterLName, voterStat, 'N'))
    conn.commit()
    conn.close()

    flash('Voter added successfully!', 'success')
    return redirect(url_for('admin_voters'))


@app.route('/admin/voters/update/<int:voter_id>', methods=['POST'])
def update_voter(voter_id):
    voterPass = request.form['voterPass']
    voterFName = request.form['voterFName']
    voterMName = request.form.get('voterMName', '')
    voterLName = request.form['voterLName']
    voterStat = request.form['voterStat']

    conn = get_db_connection()
    conn.execute('UPDATE Voters SET voterPass = ?, voterFName = ?, voterMName = ?, voterLName = ?, voterStat = ? WHERE voterID = ?',
                 (voterPass, voterFName, voterMName, voterLName, voterStat, voter_id))
    conn.commit()
    conn.close()

    flash('Voter updated successfully!', 'success')
    return redirect(url_for('admin_voters'))

@app.route('/admin/voters/deactivate/<int:voter_id>', methods=['POST'])
def deactivate_voter(voter_id):
    conn = get_db_connection()
    conn.execute('UPDATE Voters SET voterStat = ? WHERE voterID = ?', ('inactive', voter_id))
    conn.commit()
    conn.close()

    flash('Voter deactivated successfully!', 'warning')
    return redirect(url_for('admin_voters'))

# ==================== VOTER LOGIN & VOTING ====================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        voterID = request.form['voterID']
        voterPass = request.form['voterPass']

        conn = get_db_connection()
        voter = conn.execute('SELECT * FROM Voters WHERE voterID = ? AND voterPass = ?',
                           (voterID, voterPass)).fetchone()
        conn.close()

        if voter is None:
            flash('Invalid Voter ID or Password!', 'error')
            return redirect(url_for('login'))

        if voter['voterStat'] != 'active':
            flash('Your voter account is not active!', 'error')
            return redirect(url_for('login'))

        if voter['voted'] == 'Y':
            flash('You have already voted!', 'error')
            return redirect(url_for('login'))

        # Login successful, create session
        session['voter_id'] = voter['voterID']
        session['voter_name'] = f"{voter['voterFName']} {voter['voterLName']}"
        flash(f'Welcome, {session["voter_name"]}!', 'success')
        return redirect(url_for('vote'))

    return render_template('login.html')

@app.route('/vote', methods=['GET', 'POST'])
def vote():
    # Check if user is logged in
    if 'voter_id' not in session:
        flash('Please login first to vote!', 'error')
        return redirect(url_for('login'))

    conn = get_db_connection()

    if request.method == 'POST':
        # Get all selected candidate IDs from the form
        selected_candidates = request.form.getlist('candidates')

        if not selected_candidates:
            flash('Please select at least one candidate!', 'error')
            return redirect(url_for('vote'))

        # Insert votes into Votes table
        for candID in selected_candidates:
            # Get the position ID for this candidate
            candidate = conn.execute('SELECT posID FROM Candidates WHERE candID = ?', (candID,)).fetchone()
            if candidate:
                conn.execute('INSERT INTO Votes (posID, voterID, candID) VALUES (?, ?, ?)',
                            (candidate['posID'], session['voter_id'], candID))

        # Mark voter as voted
        conn.execute('UPDATE Voters SET voted = ? WHERE voterID = ?',
                    ('Y', session['voter_id']))
        conn.commit()
        conn.close()

        # Clear session and redirect to thank you page
        voter_name = session.get('voter_name')
        session.clear()
        flash(f'Thank you for voting, {voter_name}!', 'success')
        return redirect(url_for('thank_you'))

    # GET request - show voting form
    positions = conn.execute('SELECT * FROM Positions WHERE posStat = ? ORDER BY posID', ('open',)).fetchall()

    # Get candidates grouped by position
    voting_data = []
    for position in positions:
        candidates = conn.execute('''
            SELECT * FROM Candidates
            WHERE posID = ? AND candStat = ?
            ORDER BY candLName, candFName
        ''', (position['posID'], 'active')).fetchall()

        voting_data.append({
            'position': position,
            'candidates': candidates
        })

    conn.close()
    return render_template('vote.html', voting_data=voting_data)

@app.route('/thank-you')
def thank_you():
    return render_template('thank_you.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

# ==================== PUBLIC PAGES ====================

@app.route('/tally')
def tally():
    conn = get_db_connection()

    positions = conn.execute('SELECT * FROM Positions ORDER BY posID').fetchall()

    tally_data = []
    for position in positions:
        # Get candidates with vote counts from Votes table
        candidates = conn.execute('''
            SELECT c.candID, c.candFName, c.candMName, c.candLName,
                   COUNT(v.candID) as candVotes
            FROM Candidates c
            LEFT JOIN Votes v ON c.candID = v.candID
            WHERE c.posID = ?
            GROUP BY c.candID
            ORDER BY candVotes DESC, c.candLName
        ''', (position['posID'],)).fetchall()

        # Calculate total votes for this position
        total_votes = sum(c['candVotes'] for c in candidates)

        # Calculate percentages
        candidates_with_percent = []
        for candidate in candidates:
            percentage = (candidate['candVotes'] / total_votes * 100) if total_votes > 0 else 0
            candidates_with_percent.append({
                'candID': candidate['candID'],
                'candFName': candidate['candFName'],
                'candMName': candidate['candMName'],
                'candLName': candidate['candLName'],
                'candVotes': candidate['candVotes'],
                'percentage': percentage
            })

        tally_data.append({
            'position': position,
            'candidates': candidates_with_percent,
            'total_votes': total_votes
        })

    conn.close()
    return render_template('tally.html', tally_data=tally_data)

@app.route('/winners')
def winners():
    conn = get_db_connection()

    positions = conn.execute('SELECT * FROM Positions ORDER BY posID').fetchall()

    winners_data = []
    for position in positions:
        # Get top candidates based on numOfPositions with vote counts from Votes table
        winners = conn.execute('''
            SELECT c.candFName, c.candMName, c.candLName, COUNT(v.candID) as candVotes
            FROM Candidates c
            LEFT JOIN Votes v ON c.candID = v.candID
            WHERE c.posID = ?
            GROUP BY c.candID
            ORDER BY candVotes DESC, c.candLName
            LIMIT ?
        ''', (position['posID'], position['numOfPositions'])).fetchall()

        winners_data.append({
            'position': position,
            'winners': winners
        })

    conn.close()
    return render_template('winners.html', winners_data=winners_data)

if __name__ == '__main__':
    # Initialize database on first run
    if not os.path.exists(DATABASE):
        init_db()

    app.run(debug=True)
