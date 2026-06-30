from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from database import get_connection, init_db, DB_PATH
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "ccs-capstone-2026-attendance-system"


def round2(val):
    try:
        return round(float(val), 2)
    except (TypeError, ValueError):
        return 0.0


def hours_between(attDate, timeIn, timeOut):
    """Compute hours worked between time in and time out on the same date."""
    try:
        t_in = datetime.strptime(f"{attDate} {timeIn}", "%Y-%m-%d %H:%M")
        t_out = datetime.strptime(f"{attDate} {timeOut}", "%Y-%m-%d %H:%M")
        delta = (t_out - t_in).total_seconds() / 3600
        return round2(delta) if delta > 0 else 0.0
    except (ValueError, TypeError):
        return 0.0


# ---------------------------------------------------------------------------
# Home / Index (Menu)
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    conn = get_connection()
    stats = {
        "departments": conn.execute("SELECT COUNT(*) c FROM Departments").fetchone()["c"],
        "employees": conn.execute("SELECT COUNT(*) c FROM Employees").fetchone()["c"],
        "attendance": conn.execute("SELECT COUNT(*) c FROM Attendance").fetchone()["c"],
    }
    conn.close()
    return render_template("index.html", stats=stats)


# ---------------------------------------------------------------------------
# DEPARTMENTS MANAGEMENT
# ---------------------------------------------------------------------------
@app.route("/departments")
def departments_list():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM Departments ORDER BY depCode").fetchall()
    conn.close()
    return render_template("departments.html", departments=rows)


@app.route("/departments/add", methods=["POST"])
def departments_add():
    depName = request.form.get("depName", "").strip()
    depHead = request.form.get("depHead", "").strip()
    depTelNo = request.form.get("depTelNo", "").strip()

    if not depName or not depHead or not depTelNo:
        flash("Department name, head, and telephone number are required.", "error")
        return redirect(url_for("departments_list"))

    conn = get_connection()
    conn.execute(
        "INSERT INTO Departments (depName, depHead, depTelNo) VALUES (?,?,?)",
        (depName, depHead, depTelNo),
    )
    conn.commit()
    conn.close()
    flash(f'Department "{depName}" added.', "success")
    return redirect(url_for("departments_list"))


@app.route("/departments/update/<int:depCode>", methods=["POST"])
def departments_update(depCode):
    depName = request.form.get("depName", "").strip()
    depHead = request.form.get("depHead", "").strip()
    depTelNo = request.form.get("depTelNo", "").strip()

    conn = get_connection()
    conn.execute(
        "UPDATE Departments SET depName=?, depHead=?, depTelNo=? WHERE depCode=?",
        (depName, depHead, depTelNo, depCode),
    )
    conn.commit()
    conn.close()
    flash("Department updated.", "success")
    return redirect(url_for("departments_list"))


@app.route("/departments/delete/<int:depCode>", methods=["POST"])
def departments_delete(depCode):
    conn = get_connection()
    conn.execute("DELETE FROM Departments WHERE depCode=?", (depCode,))
    conn.commit()
    conn.close()
    flash("Department deleted.", "success")
    return redirect(url_for("departments_list"))


# ---------------------------------------------------------------------------
# EMPLOYEES MANAGEMENT
# ---------------------------------------------------------------------------
@app.route("/employees")
def employees_list():
    conn = get_connection()
    rows = conn.execute(
        """SELECT e.*, d.depName
           FROM Employees e JOIN Departments d ON d.depCode = e.depCode
           ORDER BY e.empID"""
    ).fetchall()
    departments = conn.execute("SELECT * FROM Departments ORDER BY depName").fetchall()
    conn.close()
    return render_template("employees.html", employees=rows, departments=departments)


@app.route("/employees/add", methods=["POST"])
def employees_add():
    depCode = request.form.get("depCode")
    empFName = request.form.get("empFName", "").strip()
    empLName = request.form.get("empLName", "").strip()
    empRPH = round2(request.form.get("empRPH", 0))

    if not depCode or not empFName or not empLName:
        flash("Department, first name, and last name are required.", "error")
        return redirect(url_for("employees_list"))

    conn = get_connection()
    conn.execute(
        "INSERT INTO Employees (depCode, empFName, empLName, empRPH) VALUES (?,?,?,?)",
        (depCode, empFName, empLName, empRPH),
    )
    conn.commit()
    conn.close()
    flash(f"Employee {empFName} {empLName} added.", "success")
    return redirect(url_for("employees_list"))


@app.route("/employees/update/<int:empID>", methods=["POST"])
def employees_update(empID):
    depCode = request.form.get("depCode")
    empFName = request.form.get("empFName", "").strip()
    empLName = request.form.get("empLName", "").strip()
    empRPH = round2(request.form.get("empRPH", 0))

    conn = get_connection()
    conn.execute(
        "UPDATE Employees SET depCode=?, empFName=?, empLName=?, empRPH=? WHERE empID=?",
        (depCode, empFName, empLName, empRPH, empID),
    )
    conn.commit()
    conn.close()
    flash("Employee updated.", "success")
    return redirect(url_for("employees_list"))


@app.route("/employees/delete/<int:empID>", methods=["POST"])
def employees_delete(empID):
    conn = get_connection()
    conn.execute("DELETE FROM Employees WHERE empID=?", (empID,))
    conn.commit()
    conn.close()
    flash("Employee deleted.", "success")
    return redirect(url_for("employees_list"))


# ---------------------------------------------------------------------------
# ATTENDANCE RECORDING
# ---------------------------------------------------------------------------
@app.route("/attendance")
def attendance_recording():
    conn = get_connection()
    employees = conn.execute(
        """SELECT e.*, d.depName FROM Employees e
           JOIN Departments d ON d.depCode = e.depCode
           ORDER BY e.empLName"""
    ).fetchall()
    rows = conn.execute(
        """SELECT a.*, e.empFName, e.empLName
           FROM Attendance a JOIN Employees e ON e.empID = a.empID
           ORDER BY a.attRN DESC"""
    ).fetchall()
    conn.close()
    return render_template("attendance_recording.html", employees=employees, records=rows)


@app.route("/attendance/add", methods=["POST"])
def attendance_add():
    empID = request.form.get("empID")
    attDate = request.form.get("attDate", "").strip()
    attTimeIn = request.form.get("attTimeIn", "").strip()
    attTimeOut = request.form.get("attTimeOut", "").strip()

    if not empID or not attDate or not attTimeIn or not attTimeOut:
        flash("Employee, date, time in, and time out are all required.", "error")
        return redirect(url_for("attendance_recording"))

    conn = get_connection()
    conn.execute(
        "INSERT INTO Attendance (empID, attDate, attTimeIn, attTimeOut, attStat) VALUES (?,?,?,?,?)",
        (empID, attDate, attTimeIn, attTimeOut, "Active"),
    )
    conn.commit()
    conn.close()
    flash("Attendance recorded.", "success")
    return redirect(url_for("attendance_recording"))


@app.route("/attendance/cancel/<int:attRN>", methods=["POST"])
def attendance_cancel(attRN):
    conn = get_connection()
    row = conn.execute("SELECT attStat FROM Attendance WHERE attRN=?", (attRN,)).fetchone()
    new_status = "Active" if row and row["attStat"] == "Cancelled" else "Cancelled"
    conn.execute("UPDATE Attendance SET attStat=? WHERE attRN=?", (new_status, attRN))
    conn.commit()
    conn.close()
    flash(f"Record marked as {new_status}.", "success")
    return redirect(url_for("attendance_recording"))


# ---------------------------------------------------------------------------
# ATTENDANCE MONITORING — BY EMPLOYEE
# ---------------------------------------------------------------------------
@app.route("/monitoring/employee")
def monitoring_employee():
    empID = request.args.get("empID", "").strip()

    conn = get_connection()
    emp = None
    rows = []
    totalHours = 0.0
    salary = 0.0

    if empID:
        emp = conn.execute(
            """SELECT e.*, d.depName FROM Employees e
               JOIN Departments d ON d.depCode = e.depCode
               WHERE e.empID = ?""",
            (empID,),
        ).fetchone()

        if emp:
            recs = conn.execute(
                """SELECT * FROM Attendance
                   WHERE empID = ? AND attStat != 'Cancelled'
                   ORDER BY attDate, attTimeIn""",
                (empID,),
            ).fetchall()
            for r in recs:
                hrs = hours_between(r["attDate"], r["attTimeIn"], r["attTimeOut"])
                totalHours += hrs
                rows.append({
                    "attRN": r["attRN"], "attDate": r["attDate"],
                    "attTimeIn": r["attTimeIn"], "attTimeOut": r["attTimeOut"],
                    "hours": hrs,
                })
            totalHours = round2(totalHours)
            salary = round2(totalHours * float(emp["empRPH"]))
        else:
            flash("No employee found with that ID.", "error")

    conn.close()
    return render_template(
        "attendance_monitoring_employee.html",
        emp=emp, rows=rows, empID=empID,
        totalHours=totalHours, salary=salary,
        today=datetime.now().strftime("%Y-%m-%d"),
    )


# ---------------------------------------------------------------------------
# ATTENDANCE MONITORING — DATE RANGE
# ---------------------------------------------------------------------------
@app.route("/monitoring/daterange")
def monitoring_daterange():
    dateFrom = request.args.get("dateFrom", "").strip()
    dateTo = request.args.get("dateTo", "").strip()

    conn = get_connection()
    rows = []
    grandTotal = 0.0

    if dateFrom and dateTo:
        recs = conn.execute(
            """SELECT a.*, e.empFName, e.empLName
               FROM Attendance a JOIN Employees e ON e.empID = a.empID
               WHERE a.attDate BETWEEN ? AND ? AND a.attStat != 'Cancelled'
               ORDER BY a.attDate, a.attTimeIn""",
            (dateFrom, dateTo),
        ).fetchall()
        for r in recs:
            hrs = hours_between(r["attDate"], r["attTimeIn"], r["attTimeOut"])
            grandTotal += hrs
            rows.append({
                "attRN": r["attRN"], "empID": r["empID"],
                "empName": f"{r['empFName']} {r['empLName']}",
                "attDate": r["attDate"], "attTimeIn": r["attTimeIn"],
                "attTimeOut": r["attTimeOut"], "hours": hrs,
            })
        grandTotal = round2(grandTotal)

    conn.close()
    return render_template(
        "attendance_monitoring_daterange.html",
        rows=rows, dateFrom=dateFrom, dateTo=dateTo, grandTotal=grandTotal,
        today=datetime.now().strftime("%Y-%m-%d"),
    )


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        init_db(seed=True)
    else:
        init_db(seed=False)
    app.run(host="0.0.0.0", port=5000, debug=True)
