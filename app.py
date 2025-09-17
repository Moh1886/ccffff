import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, send_from_directory

# إنشاء التطبيق
app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

DB_NAME = "study.db"

# === إنشاء قاعدة البيانات والجداول مع تحديث الأعمدة ===
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # جدول الحصص
    c.execute("""CREATE TABLE IF NOT EXISTS schedule (
                id INTEGER PRIMARY KEY,
                day TEXT,
                time TEXT,
                subject TEXT)""")

    # جدول الدروس
    c.execute("""CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY,
                day TEXT,
                subject TEXT)""")

    # جدول المهام
    c.execute("""CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                subject TEXT,
                description TEXT
    )""")

    # جدول الواجب
    c.execute("""CREATE TABLE IF NOT EXISTS homework (
                id INTEGER PRIMARY KEY,
                subject TEXT,
                details TEXT,
                image TEXT
    )""")

    # جدول الامتحانات
    c.execute("""CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY,
                subject TEXT,
                details TEXT
    )""")

    conn.commit()

    # إضافة الأعمدة الناقصة (date, time) لو مش موجودة
    columns = {
        "tasks": ["date TEXT", "time TEXT"],
        "homework": ["date TEXT", "time TEXT"],
        "exams": ["date TEXT", "time TEXT"]
    }

    for table, cols in columns.items():
        for col in cols:
            try:
                c.execute(f"ALTER TABLE {table} ADD COLUMN {col}")
            except sqlite3.OperationalError:
                pass  # العمود موجود بالفعل

    conn.commit()
    conn.close()

init_db()

# === الرئيسية ===
@app.route("/")
def index():
    return render_template("index.html")

# === جدول الحصص (8 حصص) ===
@app.route("/schedule", methods=["GET", "POST"])
def schedule():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    if request.method == "POST":
        day = request.form["day"]
        subjects = [
            request.form.get("p1"),
            request.form.get("p2"),
            request.form.get("p3"),
            request.form.get("p4"),
            request.form.get("p5"),
            request.form.get("p6"),
            request.form.get("p7"),
            request.form.get("p8"),
        ]
        # امسح القديم لليوم ده
        c.execute("DELETE FROM schedule WHERE day=?", (day,))
        # ضيف الجديد
        for i, subject in enumerate(subjects, start=1):
            if subject:
                c.execute("INSERT INTO schedule (day,time,subject) VALUES (?,?,?)",
                          (day, f"الحصة {i}", subject))
        conn.commit()

    c.execute("""SELECT day, time, subject FROM schedule 
        ORDER BY 
            CASE day
                WHEN 'الأحد' THEN 1
                WHEN 'الاثنين' THEN 2
                WHEN 'الثلاثاء' THEN 3
                WHEN 'الأربعاء' THEN 4
                WHEN 'الخميس' THEN 5
            END, time
    """)
    data = c.fetchall()
    conn.close()

    table = {}
    for day, time, subject in data:
        table.setdefault(day, []).append(subject)

    return render_template("schedule.html", table=table)

# === الدروس ===
@app.route("/lessons", methods=["GET", "POST"])
def lessons():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    if request.method == "POST":
        day = request.form["day"]
        subject = request.form["subject"]
        c.execute("INSERT INTO lessons (day,subject) VALUES (?,?)", (day, subject))
        conn.commit()
    c.execute("SELECT * FROM lessons ORDER BY day")
    data = c.fetchall()
    conn.close()
    return render_template("lessons.html", lessons=data)

# === المهام ===
@app.route("/tasks", methods=["GET", "POST"])
def tasks():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    if request.method == "POST":
        subject = request.form["subject"]
        desc = request.form["description"]
        date_ = request.form["date"]
        time_ = request.form["time"]
        c.execute("INSERT INTO tasks (subject,description,date,time) VALUES (?,?,?,?)",
                  (subject, desc, date_, time_))
        conn.commit()
    c.execute("SELECT * FROM tasks")
    data = c.fetchall()
    conn.close()
    return render_template("tasks.html", tasks=data)

# === الواجب ===
@app.route("/homework", methods=["GET", "POST"])
def homework():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    if request.method == "POST":
        subject = request.form["subject"]
        details = request.form["details"]
        date_ = request.form["date"]
        time_ = request.form["time"]
        file = request.files["image"]
        filename = None
        if file and file.filename:
            filename = file.filename
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
        c.execute("INSERT INTO homework (subject,details,image,date,time) VALUES (?,?,?,?,?)",
                  (subject, details, filename, date_, time_))
        conn.commit()
    c.execute("SELECT * FROM homework")
    data = c.fetchall()
    conn.close()
    return render_template("homework.html", homework=data)

@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

# === الامتحانات ===
@app.route("/exams", methods=["GET", "POST"])
def exams():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    if request.method == "POST":
        subject = request.form["subject"]
        details = request.form["details"]
        date_ = request.form["date"]
        time_ = request.form["time"]
        c.execute("INSERT INTO exams (subject,details,date,time) VALUES (?,?,?,?)",
                  (subject, details, date_, time_))
        conn.commit()
    c.execute("SELECT * FROM exams")
    data = c.fetchall()
    conn.close()
    return render_template("exams.html", exams=data)

# === تشغيل التطبيق ===
if __name__ == "__main__":
    app.run(debug=True)
