# Employee Attendance Recording System

A Python (Flask) + SQLite3 web app for the CCS Capstone Project 2 skills test.

## Setup

```bash
pip install flask
python database.py     # creates attendance.db with sample data
python app.py           # runs at http://localhost:5000
```

## Structure

- `database.py` — SQLite3 schema (Departments, Employees, Attendance) and seed data
- `app.py` — Flask routes for all modules
- `templates/` — Jinja2 HTML pages (Menu + 5 modules)
- `static/style.css` — styling

## Modules (presented as a Menu/index page)

1. **Departments Management** — add / edit / delete departments
2. **Employees Management** — add / edit / delete employees, linked to a department
3. **Attendance Recording** — log Date/Time In and Time Out per employee; Cancel (or Restore) a record
4. **Attendance Monitoring (By Employee)** — input an employee #, view their full attendance log, Total Hours Worked, and Salary (rate × hours)
5. **Attendance Monitoring (Date Range)** — pick a Date From / Date To, view all attendance records in that range with a grand total of hours

Cancelled attendance records are excluded from hours/salary totals in both monitoring modules, but remain visible (marked "Cancelled") in Attendance Recording.

## Database dictionary

**Departments**: depCode (PK), depName, depHead, depTelNo
**Employees**: empID (PK), depCode (FK), empFName, empLName, empRPH
**Attendance**: attRN (PK), empID (FK), attDate, attTimeIn, attTimeOut, attStat (Active/Cancelled)
