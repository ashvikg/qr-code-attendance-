from flask import Flask, render_template, request, redirect, session, Response
import sqlite3
import qrcode
import os
import datetime
import csv
import cv2
import face_recognition

app = Flask(__name__)
app.secret_key = "secret123"

DB = "attendance.db"


# ================= DATABASE =================

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        password TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS attendance(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        session_id TEXT,
        date TEXT,
        time TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS sessions(
        session_id TEXT,
        expiry TEXT
    )
    """)

    # Default student
    c.execute("SELECT * FROM users WHERE student_id=?", ("STU001",))
    if not c.fetchone():
        c.execute(
            "INSERT INTO users(student_id,password) VALUES (?,?)",
            ("STU001","123")
        )

    conn.commit()
    conn.close()

init_db()


# ================= AUTO REDIRECT INDEX =================

@app.route("/")
def index():
    if "admin" in session:
        return redirect("/admin_dashboard")
    if "student" in session:
        return redirect("/dashboard")
    return render_template("index.html")

# ================= ADD STUDENT  =================

@app.route("/add_student", methods=["GET","POST"])
def add_student():

    if "admin" not in session:
        return redirect("/admin_login")

    if request.method=="POST":

        student_id=request.form["student_id"]
        password=request.form["password"]

        conn=sqlite3.connect(DB)
        c=conn.cursor()

        c.execute(
            "INSERT INTO users(student_id,password) VALUES(?,?)",
            (student_id,password)
        )

        conn.commit()
        conn.close()

        return redirect("/manage_students")

    return render_template("add_student.html")

@app.route("/manage_students")
def manage_students():

    if "admin" not in session:
        return redirect("/admin_login")

    conn=sqlite3.connect(DB)
    c=conn.cursor()
    c.execute("SELECT id,student_id FROM users")
    students=c.fetchall()
    conn.close()

    return render_template("manage_students.html",students=students)

@app.route("/delete_student/<int:id>")
def delete_student(id):

    if "admin" not in session:
        return redirect("/admin_login")

    conn=sqlite3.connect(DB)
    c=conn.cursor()

    c.execute("DELETE FROM users WHERE id=?",(id,))
    conn.commit()
    conn.close()

    return redirect("/manage_students")

# ================= STUDENT LOGIN =================

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        student_id = request.form["student_id"]
        password = request.form["password"]

        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE student_id=? AND password=?",
                  (student_id,password))
        user = c.fetchone()
        conn.close()

        if user:
            session.clear()
            session["student"] = student_id
            return redirect("/dashboard")

        return "Invalid Login"

    return render_template("login.html")


# ================= STUDENT DASHBOARD =================

@app.route("/dashboard")
def dashboard():

    if "student" not in session:
        return redirect("/login")

    student_id = session["student"]

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM sessions")
    total_sessions = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM attendance WHERE student_id=?",
              (student_id,))
    attended = c.fetchone()[0]

    conn.close()

    percent = 0
    if total_sessions>0:
        percent = round((attended/total_sessions)*100,2)

    return render_template(
        "dashboard.html",
        student=student_id,
        attended=attended,
        total=total_sessions,
        percent=percent
    )


# ================= QR SCAN =================

@app.route("/scan")
def scan():
    if "student" not in session:
        return redirect("/login")
    return render_template("scan.html")


# ================= QR API =================

@app.route("/scan_api", methods=["POST"])
def scan_api():

    if "student" not in session:
        return "Login Required"

    data = request.get_json()

    student_id = session["student"]
    session_id = data["session"]

    now = datetime.datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("SELECT expiry FROM sessions WHERE session_id=?",(session_id,))
    result = c.fetchone()

    if not result:
        return "Invalid QR"

    expiry_time = datetime.datetime.strptime(result[0], "%Y-%m-%d %H:%M:%S")

    if now > expiry_time:
        return "QR Expired"

    # ⭐ DUPLICATE PROTECTION
    c.execute("""
    SELECT * FROM attendance
    WHERE student_id=? AND session_id=?
    """,(student_id,session_id))

    if c.fetchone():
        return "Already Marked"

    c.execute("""
    INSERT INTO attendance(student_id,session_id,date,time)
    VALUES(?,?,?,?)
    """,(student_id,session_id,date_str,time_str))

    conn.commit()
    conn.close()

    return "Attendance Marked!"


# ================= ADMIN LOGIN =================

@app.route("/admin_login", methods=["GET","POST"])
def admin_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username=="admin" and password=="admin123":
            session.clear()
            session["admin"]="admin"
            return redirect("/admin_dashboard")

        return "Invalid Admin Login"

    return render_template("admin_login.html")


# ================= ADMIN DASHBOARD =================

@app.route("/admin_dashboard")
def admin_dashboard():

    if "admin" not in session:
        return redirect("/admin_login")

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT * FROM attendance ORDER BY id DESC")
    data = c.fetchall()
    conn.close()

    return render_template("admin_dashboard.html",data=data)


# ================= ADMIN QR =================

@app.route("/admin_generate_qr")
def admin_generate_qr():

    if "admin" not in session:
        return redirect("/admin_login")

    now = datetime.datetime.now()
    expiry = now + datetime.timedelta(minutes=2)
    session_id = now.strftime("%Y%m%d%H%M%S")

    img = qrcode.make(session_id)

    folder="static/qr_codes"
    os.makedirs(folder,exist_ok=True)

    path=f"{folder}/{session_id}.png"
    img.save(path)

    conn=sqlite3.connect(DB)
    c=conn.cursor()
    c.execute("INSERT INTO sessions VALUES (?,?)",
              (session_id,expiry.strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

    return render_template("admin_qr.html",qr=path)


# ================= AI FACE SCAN =================

@app.route("/ai_scan")
def ai_scan():

    if "student" not in session:
        return redirect("/login")

    if not os.path.exists("faces"):
        return "Faces folder missing"

    video=cv2.VideoCapture(0)

    known_encodings=[]
    known_names=[]

    for file in os.listdir("faces"):
        img=face_recognition.load_image_file(f"faces/{file}")
        enc=face_recognition.face_encodings(img)
        if enc:
            known_encodings.append(enc[0])
            known_names.append(file.split(".")[0])

    while True:

        ret,frame=video.read()
        rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)

        faces=face_recognition.face_locations(rgb)
        encodings=face_recognition.face_encodings(rgb,faces)

        for encoding in encodings:

            matches=face_recognition.compare_faces(
                known_encodings,encoding)

            if True in matches:

                # ⭐ CLEAN NAME FIX
                name=known_names[matches.index(True)].replace("faces","")

                now=datetime.datetime.now()
                date_str=now.strftime("%Y-%m-%d")
                time_str=now.strftime("%H:%M:%S")

                conn=sqlite3.connect(DB)
                c=conn.cursor()

                # ⭐ DUPLICATE PROTECTION
                c.execute("""
                SELECT * FROM attendance
                WHERE student_id=? AND session_id=? AND date=?
                """,(name,"AI_FACE",date_str))

                duplicate=c.fetchone()

                if duplicate:
                    video.release()
                    cv2.destroyAllWindows()
                    return f"❌ Already Marked Today for {name}"

                c.execute("""
                INSERT INTO attendance(student_id,session_id,date,time)
                VALUES(?,?,?,?)
                """,(name,"AI_FACE",date_str,time_str))

                conn.commit()
                conn.close()

                video.release()
                cv2.destroyAllWindows()

                return f"AI Attendance Marked for {name}"

        cv2.imshow("AI Scan",frame)

        if cv2.waitKey(1)&0xFF==ord("q"):
            break

    video.release()
    cv2.destroyAllWindows()

    return "Scan Ended"


# ================= LOGOUT =================

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ================= RUN =================

if __name__ == "__main__":
    app.run(debug=True)