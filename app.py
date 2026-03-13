from flask import Flask, render_template, request, jsonify, redirect, session, send_file
import sqlite3
from datetime import datetime
import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import cv2
import numpy as np
import base64

app = Flask(__name__)
app.secret_key = "exam_secret_key"

DB = "database.db"


# -----------------------------
# DATABASE INITIALIZATION
# -----------------------------

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS violations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        branch TEXT,
        college TEXT,
        violation TEXT,
        duration TEXT,
        time TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


# -----------------------------
# GET STUDENT LOGS
# -----------------------------

def get_student_logs(name):

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT violation, duration, time
        FROM violations
        WHERE name = ?
    """, (name,))

    rows = cursor.fetchall()

    conn.close()

    return rows


# -----------------------------
# EXAM PAGE
# -----------------------------

@app.route("/")
def exam():
    return render_template("index.html")


# -----------------------------
# LOG VIOLATION
# -----------------------------

@app.route("/log", methods=["POST"])
def log_violation():

    data = request.json

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    c.execute("""
    INSERT INTO violations (name, branch, college, violation, duration, time)
    VALUES (?, ?, ?, ?, ?, ?)
    """,(
        data["name"],
        data["branch"],
        data["college"],
        data["violation"],
        data["duration"],
        current_time
    ))

    conn.commit()
    conn.close()

    return jsonify({"status":"logged"})


# -----------------------------
# ADMIN DASHBOARD
# -----------------------------

@app.route("/dashboard")
def dashboard():

    if not session.get("admin"):
        return redirect("/admin")

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    logs = c.execute("SELECT * FROM violations").fetchall()

    conn.close()

    return render_template("dashboard.html", logs=logs)


# -----------------------------
# ADMIN LOGIN
# -----------------------------

@app.route("/admin", methods=["GET","POST"])
def admin():

    error = None

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":

            session["admin"] = True
            return redirect("/dashboard")

        else:
            error = "Enter correct username and password"

    return render_template("login.html", error=error)


# -----------------------------
# LOGOUT
# -----------------------------

@app.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect("/admin")


# -----------------------------
# REPORT PAGE
# -----------------------------

@app.route("/report")
def report():

    if not session.get("admin"):
        return redirect("/admin")

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    students = c.execute("""
        SELECT name, COUNT(*) as violations
        FROM violations
        GROUP BY name
    """).fetchall()

    conn.close()

    return render_template("report.html", students=students)


# -----------------------------
# DELETE SELECTED RECORDS
# -----------------------------

@app.route("/delete_selected", methods=["POST"])
def delete_selected():

    if not session.get("admin"):
        return redirect("/admin")

    ids = request.form.getlist("delete_ids")

    if len(ids) == 0:
        return redirect("/dashboard")

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    for i in ids:
        c.execute("DELETE FROM violations WHERE id=?", (i,))

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# -----------------------------
# DELETE ALL RECORDS
# -----------------------------

@app.route("/delete_all")
def delete_all():

    if not session.get("admin"):
        return redirect("/admin")

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("DELETE FROM violations")

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# -----------------------------
# STUDENT REPORT
# -----------------------------

@app.route("/student/<name>")
def student_report(name):

    if not session.get("admin"):
        return redirect("/admin")

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    details = c.execute("""
        SELECT name, branch, college, violation, duration, time
        FROM violations
        WHERE name = ?
    """, (name,)).fetchall()

    total = len(details)
    score = max(0, 100 - (total * 10))

    conn.close()

    return render_template(
        "student_report.html",
        name=name,
        logs=details,
        score=score,
        total=total
    )


# -----------------------------
# CHATBOT
# -----------------------------

@app.route("/chatbot", methods=["POST"])
def chatbot():

    data = request.json
    msg = data["message"].lower()

    if "time" in msg:
        reply = "The exam duration is 30 minutes."

    elif "submit" in msg:
        reply = "Click the submit button at the bottom of the exam."

    elif "tab" in msg:
        reply = "Switching tabs will be recorded as a violation."

    else:
        reply = "Please focus on the exam."

    return jsonify({"reply": reply})


# -----------------------------
# FACE DETECTION
# -----------------------------

@app.route("/detect_faces", methods=["POST"])
def detect_faces():

    data = request.data

    img_data = data.split(b',')[1]
    img_bytes = base64.b64decode(img_data)

    np_arr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(gray,1.3,5)

    if len(faces) > 1:
        return jsonify({"multiple":True})
    else:
        return jsonify({"multiple":False})


# -----------------------------
# DOWNLOAD PDF REPORT
# -----------------------------

@app.route("/download_report/<name>")
def download_report(name):

    logs = get_student_logs(name)

    buffer = io.BytesIO()

    pdf = canvas.Canvas(buffer, pagesize=letter)

    y = 750

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, y, f"{name} - Credibility Report")

    y -= 40

    total = len(logs)
    score = max(0, 100 - total * 10)

    pdf.setFont("Helvetica", 12)

    pdf.drawString(50, y, f"Total Violations: {total}")
    y -= 20
    pdf.drawString(50, y, f"Trust Score: {score}")

    y -= 40

    pdf.drawString(50, y, "Violation")
    pdf.drawString(200, y, "Duration")
    pdf.drawString(350, y, "Time")

    y -= 20

    for log in logs:
        pdf.drawString(50, y, str(log[0]))
        pdf.drawString(200, y, str(log[1]))
        pdf.drawString(350, y, str(log[2]))
        y -= 20

    pdf.save()

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"{name}_credibility_report.pdf",
        mimetype="application/pdf"
    )


# -----------------------------
# RUN SERVER
# -----------------------------

if __name__ == "__main__":
    app.run()