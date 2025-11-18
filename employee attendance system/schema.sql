-- Employee Attendance Recording System Database Schema

-- Drop tables if they exist (for clean initialization)
DROP TABLE IF EXISTS Attendance;
DROP TABLE IF EXISTS Employees;
DROP TABLE IF EXISTS Departments;

-- Departments Table
CREATE TABLE Departments (
    depCode INTEGER PRIMARY KEY,
    depName TEXT NOT NULL,
    depHead TEXT NOT NULL,
    depTelNo TEXT NOT NULL
);

-- Employees Table
CREATE TABLE Employees (
    empID INTEGER PRIMARY KEY,
    depCode INTEGER NOT NULL,
    empFName TEXT NOT NULL,
    empLName TEXT NOT NULL,
    empRPH REAL NOT NULL,
    FOREIGN KEY (depCode) REFERENCES Departments(depCode)
);

-- Attendance Table
CREATE TABLE Attendance (
    attRN INTEGER PRIMARY KEY AUTOINCREMENT,
    empID INTEGER NOT NULL,
    attDate DATE NOT NULL,
    attTimeIn DATETIME NOT NULL,
    attTimeOut DATETIME NOT NULL,
    attStat TEXT NOT NULL DEFAULT 'Active',
    FOREIGN KEY (empID) REFERENCES Employees(empID)
);

-- Insert sample data for testing

-- Sample Departments
INSERT INTO Departments (depCode, depName, depHead, depTelNo) VALUES
(10, 'Accounting', 'Julius', '2557777'),
(11, 'Warehouse', 'Caesar', '2551111'),
(12, 'HR', 'Gretchen', '2552222'),
(13, 'IT', 'Gilbert', '2553333'),
(14, 'Production', 'Troy', '2554444'),
(15, 'QA', 'Evangeline', '2550000'),
(16, 'Marketing', 'Jessica', '2558888');

-- Sample Employees
INSERT INTO Employees (empID, depCode, empFName, empLName, empRPH) VALUES
(234, 10, 'Neil', 'Basabe', 500.00),
(235, 10, 'Heubert', 'Ferolino', 300.00),
(236, 11, 'Denis', 'Durano', 200.00),
(237, 13, 'Jennifer', 'Amores', 500.00),
(238, 15, 'Catherine', 'Carumba', 350.00),
(239, 15, 'Leah', 'Ybanez', 345.00),
(240, 14, 'Leo', 'Bermudez', 290.00);

-- Sample Attendance Records
INSERT INTO Attendance (empID, attDate, attTimeIn, attTimeOut, attStat) VALUES
(234, '2024-04-15', '2024-04-15 08:20:00', '2024-04-15 17:20:00', 'Active'),
(234, '2024-04-16', '2024-04-16 08:20:00', '2024-04-16 17:20:00', 'Active'),
(234, '2024-04-17', '2024-04-17 08:20:00', '2024-04-17 17:20:00', 'Active'),
(234, '2024-04-18', '2024-04-18 08:20:00', '2024-04-18 17:20:00', 'Active'),
(234, '2024-04-19', '2024-04-19 08:20:00', '2024-04-19 17:20:00', 'Active'),
(234, '2024-04-20', '2024-04-20 08:20:00', '2024-04-20 17:20:00', 'Active'),
(235, '2024-04-15', '2024-04-15 08:30:00', '2024-04-15 17:30:00', 'Active'),
(236, '2024-04-15', '2024-04-15 08:15:00', '2024-04-15 17:15:00', 'Active');
