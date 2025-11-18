-- Philippine National Election System Database Schema

-- Drop tables if they exist (for clean initialization)
DROP TABLE IF EXISTS Votes;
DROP TABLE IF EXISTS Candidates;
DROP TABLE IF EXISTS Voters;
DROP TABLE IF EXISTS Positions;

-- Positions Table
CREATE TABLE Positions (
    posID INTEGER PRIMARY KEY AUTOINCREMENT,
    posName TEXT NOT NULL,
    numOfPositions INTEGER NOT NULL,
    posStat TEXT NOT NULL DEFAULT 'open'
);

-- Voters Table
CREATE TABLE Voters (
    voterID INTEGER PRIMARY KEY AUTOINCREMENT,
    voterPass TEXT NOT NULL,
    voterFName TEXT NOT NULL,
    voterMName TEXT,
    voterLName TEXT NOT NULL,
    voterStat TEXT NOT NULL DEFAULT 'active',
    voted TEXT NOT NULL DEFAULT 'N'
);

-- Candidates Table
CREATE TABLE Candidates (
    candID INTEGER PRIMARY KEY AUTOINCREMENT,
    candFName TEXT NOT NULL,
    candMName TEXT,
    candLName TEXT NOT NULL,
    posID INTEGER NOT NULL,
    candStat TEXT NOT NULL DEFAULT 'active',
    FOREIGN KEY (posID) REFERENCES Positions(posID)
);

-- Votes Table
CREATE TABLE Votes (
    posID INTEGER NOT NULL,
    voterID INTEGER NOT NULL,
    candID INTEGER NOT NULL,
    FOREIGN KEY (posID) REFERENCES Positions(posID),
    FOREIGN KEY (voterID) REFERENCES Voters(voterID),
    FOREIGN KEY (candID) REFERENCES Candidates(candID)
);

-- Insert sample data for testing

-- Sample Positions
INSERT INTO Positions (posName, numOfPositions, posStat) VALUES
('President', 1, 'open'),
('Vice President', 1, 'open'),
('Senator', 12, 'open'),
('House Representative', 1, 'open');

-- Sample Voters (password is 'password' for all)
INSERT INTO Voters (voterPass, voterFName, voterMName, voterLName, voterStat, voted) VALUES
('password', 'Juan', 'Miguel', 'Dela Cruz', 'active', 'N'),
('password', 'Maria', 'Clara', 'Santos', 'active', 'N'),
('password', 'Pedro', 'Jose', 'Reyes', 'active', 'N'),
('password', 'Ana', 'Marie', 'Garcia', 'active', 'N');

-- Sample Candidates
-- President Candidates
INSERT INTO Candidates (candFName, candMName, candLName, posID, candStat) VALUES
('Ferdinand', 'Romualdez', 'Marcos', 1, 'active'),
('Leni', 'Gerona', 'Robredo', 1, 'active'),
('Manny', 'Dapidran', 'Pacquiao', 1, 'active');

-- Vice President Candidates
INSERT INTO Candidates (candFName, candMName, candLName, posID, candStat) VALUES
('Sara', 'Zimmerman', 'Duterte', 2, 'active'),
('Kiko', 'Gerona', 'Pangilinan', 2, 'active');

-- Senator Candidates
INSERT INTO Candidates (candFName, candMName, candLName, posID, candStat) VALUES
('Risa', 'Navarro', 'Hontiveros', 3, 'active'),
('Robin', 'Cariño', 'Padilla', 3, 'active'),
('Raffy', 'Teshiba', 'Tulfo', 3, 'active'),
('Joel', 'Teves', 'Villanueva', 3, 'active'),
('Jinggoy', 'Pimentel', 'Estrada', 3, 'active'),
('Loren', 'Batumbacal', 'Legarda', 3, 'active'),
('Mark', 'Andrew', 'Villar', 3, 'active'),
('Sonny', 'Ejercito', 'Angara', 3, 'active'),
('Grace', 'Noe', 'Poe', 3, 'active'),
('Pia', 'Sophia', 'Cayetano', 3, 'active'),
('Bong', 'Christopher', 'Go', 3, 'active'),
('Cynthia', 'Aguilar', 'Villar', 3, 'active'),
('Migz', 'Juan', 'Zubiri', 3, 'active'),
('Win', 'Chung', 'Gatchalian', 3, 'active'),
('Ramon', 'Bong', 'Revilla', 3, 'active');

-- House Representative Candidates
INSERT INTO Candidates (candFName, candMName, candLName, posID, candStat) VALUES
('Jose', 'Mari', 'Manalo', 4, 'active'),
('Rita', 'Imelda', 'Santos', 4, 'active');
