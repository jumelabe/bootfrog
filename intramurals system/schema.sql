-- UC Main Intramurals System Database Schema

-- Drop tables if they exist (for clean initialization)
DROP TABLE IF EXISTS AthletesProfile;
DROP TABLE IF EXISTS Event;
DROP TABLE IF EXISTS Coach;
DROP TABLE IF EXISTS Dean;
DROP TABLE IF EXISTS TournamentManager;
DROP TABLE IF EXISTS Department;
DROP TABLE IF EXISTS Registration;

-- Registration Table (Main user authentication table)
CREATE TABLE Registration (
    userName TEXT PRIMARY KEY,
    password TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin', 'athlete', 'tournament manager', 'coach', 'dean'))
);

-- Department Table
CREATE TABLE Department (
    deptID INTEGER PRIMARY KEY AUTOINCREMENT,
    deptName TEXT NOT NULL UNIQUE
);

-- Tournament Manager Table
CREATE TABLE TournamentManager (
    userName TEXT PRIMARY KEY,
    fName TEXT NOT NULL,
    lName TEXT NOT NULL,
    mobile TEXT NOT NULL,
    deptID INTEGER,
    FOREIGN KEY (userName) REFERENCES Registration(userName),
    FOREIGN KEY (deptID) REFERENCES Department(deptID)
);

-- Dean Table
CREATE TABLE Dean (
    userName TEXT PRIMARY KEY,
    fName TEXT NOT NULL,
    lName TEXT NOT NULL,
    mobile TEXT NOT NULL,
    deptID INTEGER,
    FOREIGN KEY (userName) REFERENCES Registration(userName),
    FOREIGN KEY (deptID) REFERENCES Department(deptID)
);

-- Coach Table
CREATE TABLE Coach (
    userName TEXT PRIMARY KEY,
    fName TEXT NOT NULL,
    lName TEXT NOT NULL,
    mobile TEXT NOT NULL,
    deptID INTEGER,
    FOREIGN KEY (userName) REFERENCES Registration(userName),
    FOREIGN KEY (deptID) REFERENCES Department(deptID)
);

-- Event Table
CREATE TABLE Event (
    eventID INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL CHECK(category IN ('Athletic', 'Cultural', 'Academic')),
    eventName TEXT NOT NULL,
    noOfParticipant INTEGER NOT NULL,
    tournamentManager TEXT,
    FOREIGN KEY (tournamentManager) REFERENCES TournamentManager(userName)
);

-- Athletes Profile Table
CREATE TABLE AthletesProfile (
    idNum TEXT PRIMARY KEY,
    eventID INTEGER,
    deptID INTEGER,
    lastName TEXT NOT NULL,
    firstName TEXT NOT NULL,
    middleInit TEXT,
    course TEXT NOT NULL,
    year INTEGER NOT NULL,
    civilStatus TEXT,
    gender TEXT NOT NULL CHECK(gender IN ('Male', 'Female')),
    birthdate DATE NOT NULL,
    contactNo TEXT NOT NULL,
    address TEXT NOT NULL,
    coachID TEXT,
    deanID TEXT,
    FOREIGN KEY (idNum) REFERENCES Registration(userName),
    FOREIGN KEY (eventID) REFERENCES Event(eventID),
    FOREIGN KEY (deptID) REFERENCES Department(deptID),
    FOREIGN KEY (coachID) REFERENCES Coach(userName),
    FOREIGN KEY (deanID) REFERENCES Dean(userName)
);

-- Insert sample data

-- Sample Admin Account
INSERT INTO Registration (userName, password, role) VALUES
('admin', 'admin123', 'admin');

-- Sample Departments
INSERT INTO Department (deptName) VALUES
('College of Engineering'),
('College of Business'),
('College of Arts and Sciences'),
('College of Education'),
('College of Nursing');
