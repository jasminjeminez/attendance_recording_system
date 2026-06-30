"""
Database layer for the Employee Attendance Recording System.
Implements the three tables from the data dictionary:
  - Departments (depCode PK)
  - Employees   (empID PK, depCode FK)
  - Attendance  (attRN PK, empID FK)
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "attendance.db")

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Departments (
    depCode     INTEGER PRIMARY KEY AUTOINCREMENT,
    depName     TEXT NOT NULL,
    depHead     TEXT NOT NULL,
    depTelNo    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Employees (
    empID       INTEGER PRIMARY KEY AUTOINCREMENT,
    depCode     INTEGER NOT NULL,
    empFName    TEXT NOT NULL,
    empLName    TEXT NOT NULL,
    empRPH      DECIMAL NOT NULL DEFAULT 0,
    FOREIGN KEY (depCode) REFERENCES Departments(depCode) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Attendance (
    attRN       INTEGER PRIMARY KEY AUTOINCREMENT,
    empID       INTEGER NOT NULL,
    attDate     TEXT NOT NULL,
    attTimeIn   TEXT NOT NULL,
    attTimeOut  TEXT NOT NULL,
    attStat     TEXT NOT NULL DEFAULT 'Active',
    FOREIGN KEY (empID) REFERENCES Employees(empID) ON DELETE CASCADE
);
"""


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn


def init_db(seed=False):
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()

    if seed:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS c FROM Departments")
        if cur.fetchone()["c"] == 0:
            departments = [
                ("Accounting", "Julius", "2557777"),
                ("Warehouse", "Caesar", "2551111"),
                ("HR", "Gretchen", "2552222"),
                ("IT", "Gilbert", "2553333"),
                ("Production", "Troy", "2554444"),
                ("QA", "Evangeline", "2550000"),
                ("Marketing", "Jessica", "2558888"),
            ]
            cur.executemany(
                "INSERT INTO Departments (depName, depHead, depTelNo) VALUES (?,?,?)",
                departments,
            )
            conn.commit()

            cur.execute("SELECT COUNT(*) AS c FROM Employees")
            if cur.fetchone()["c"] == 0:
                employees = [
                    (1, "Neil", "Basabe", 500.00),
                    (1, "Heubert", "Ferolino", 300.00),
                    (2, "Denis", "Durano", 200.00),
                    (4, "Jennifer", "Amores", 500.00),
                    (6, "Catherine", "Carumba", 350.00),
                    (6, "Leah", "Ybanez", 345.00),
                    (5, "Leo", "Bermudez", 290.00),
                ]
                cur.executemany(
                    "INSERT INTO Employees (depCode, empFName, empLName, empRPH) VALUES (?,?,?,?)",
                    employees,
                )
                conn.commit()

                cur.execute("SELECT COUNT(*) AS c FROM Attendance")
                if cur.fetchone()["c"] == 0:
                    attendance = [
                        (1, "2026-04-15", "08:20", "17:20", "Active"),
                        (1, "2026-04-16", "08:15", "17:05", "Active"),
                        (1, "2026-04-17", "08:30", "17:30", "Active"),
                        (2, "2026-04-15", "08:00", "17:00", "Active"),
                        (2, "2026-04-16", "08:05", "12:00", "Cancelled"),
                    ]
                    cur.executemany(
                        "INSERT INTO Attendance (empID, attDate, attTimeIn, attTimeOut, attStat) VALUES (?,?,?,?,?)",
                        attendance,
                    )
                    conn.commit()

    conn.close()


if __name__ == "__main__":
    init_db(seed=True)
    print(f"Database initialized at {DB_PATH}")
