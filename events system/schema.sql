-- Simple Events Registration System Database Schema

-- Drop tables if they exist (for clean initialization)
DROP TABLE IF EXISTS Registration;
DROP TABLE IF EXISTS Participants;
DROP TABLE IF EXISTS Events;

-- Events Table
CREATE TABLE Events (
    evCode INTEGER PRIMARY KEY AUTOINCREMENT,
    evName TEXT NOT NULL,
    evDate DATE NOT NULL,
    evVenue TEXT NOT NULL,
    evRFee DECIMAL(10, 2) NOT NULL
);

-- Participants Table
CREATE TABLE Participants (
    partID INTEGER PRIMARY KEY AUTOINCREMENT,
    partFName TEXT NOT NULL,
    partLName TEXT NOT NULL,
    partDiscRate DECIMAL(5, 2) NOT NULL
);

-- Registration Table
CREATE TABLE Registration (
    regCode INTEGER PRIMARY KEY AUTOINCREMENT,
    regDate DATE NOT NULL,
    regTotFee DECIMAL(10, 2) NOT NULL,
    regPMode TEXT NOT NULL,
    partID INTEGER NOT NULL,
    evCode INTEGER NOT NULL,
    FOREIGN KEY (partID) REFERENCES Participants(partID),
    FOREIGN KEY (evCode) REFERENCES Events(evCode)
);

-- Insert sample data for testing

-- Sample Events
INSERT INTO Events (evName, evDate, evVenue, evRFee) VALUES
('Tech Conference 2025', '2025-03-15', 'Convention Center Hall A', 1500.00),
('Web Development Workshop', '2025-04-20', 'Innovation Hub Room 201', 800.00),
('Data Science Summit', '2025-05-10', 'Grand Hotel Ballroom', 2000.00);

-- Sample Participants
INSERT INTO Participants (partFName, partLName, partDiscRate) VALUES
('John', 'Doe', 0.10),
('Jane', 'Smith', 0.15),
('Michael', 'Johnson', 0.20),
('Emily', 'Davis', 0.05);
