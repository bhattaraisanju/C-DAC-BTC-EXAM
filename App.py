from flask import Flask, render_template, request, jsonify, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "secret_key_change_this"

DB_NAME = "database.db"

print("Running from:", os.getcwd())

# ---------------- DB INIT ----------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # ---------------- ADMINS ----------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    # ---------------- USERS ----------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        password TEXT,
        system_no TEXT,
        student_name TEXT
    )
    """)

    # ---------------- QUESTIONS ----------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT,
        option1 TEXT,
        option2 TEXT,
        option3 TEXT,
        option4 TEXT,
        answer INTEGER
    )
    """)

    # ---------------- RESULTS ----------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        score INTEGER
    )
    """)

    # ✅ CREATE DEFAULT ADMIN (IMPORTANT)
    cursor.execute("SELECT * FROM admins WHERE username=?", ("admin",))
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO admins (username, password) VALUES (?, ?)",
            ("admin", "admin123")
        )
        print("✅ Admin Created: admin / admin123")

    conn.commit()
    conn.close()


init_db()

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("login.html")


# ---------------- ADMIN LOGIN PAGE ----------------
@app.route("/admin")
def admin_login_page():
    return render_template("admin_login.html")


# ---------------- ADMIN LOGIN ----------------
@app.route("/admin_login", methods=["POST"])
def admin_login():
    data = request.json

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM admins WHERE username=? AND password=?",
        (data.get("username"), data.get("password"))
    )

    admin = cursor.fetchone()
    conn.close()

    if admin:
        session["admin"] = data["username"]
        return jsonify({"status": "success"})
    else:
        return jsonify({"status": "fail"})


# ---------------- ADMIN DASHBOARD ----------------
@app.route("/admin_dashboard")
def admin_dashboard():
    if "admin" not in session:
        return "Unauthorized"
    return render_template("admin.html")


# ---------------- ADMIN LOGOUT ----------------
@app.route("/admin_logout")
def admin_logout():
    session.pop("admin", None)
    return jsonify({"status": "logged_out"})


# ---------------- ADD USER ----------------
@app.route("/add_user", methods=["POST"])
def add_user():
    if "admin" not in session:
        return jsonify({"status": "unauthorized"})

    data = request.json

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO users (name, password, system_no, student_name) VALUES (?, ?, ?, ?)",
        (
            data["username"],
            data["password"],
            data["system_no"],
            data["student_name"]
        )
    )

    conn.commit()
    conn.close()

    return jsonify({"status": "ok"})


# ---------------- USER LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():
    data = request.json

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name, system_no, student_name FROM users WHERE name=? AND password=?",
        (data.get("name"), data.get("password"))
    )

    user = cursor.fetchone()
    conn.close()

    if user:
        session["user"] = user[0]
        session["system_no"] = user[1]
        session["student_name"] = user[2]

        return jsonify({"status": "success"})
    else:
        return jsonify({"status": "fail"})


# ---------------- USER LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return jsonify({"status": "logged_out"})


# ---------------- ADD QUESTION ----------------
@app.route("/add_question", methods=["POST"])
def add_question():
    data = request.json

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO questions (question, option1, option2, option3, option4, answer)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        data["question"],
        data["op1"],
        data["op2"],
        data["op3"],
        data["op4"],
        int(data["answer"])
    ))

    conn.commit()
    conn.close()

    return jsonify({"status": "ok"})


# ---------------- GET QUESTIONS ----------------
@app.route("/get_questions")
def get_questions():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT id, question, option1, option2, option3, option4 FROM questions")
    rows = cursor.fetchall()
    conn.close()

    return jsonify([
        {
            "id": r[0],
            "text": r[1],
            "options": [r[2], r[3], r[4], r[5]]
        }
        for r in rows
    ])


# ---------------- GET USERS ----------------
@app.route("/get_users")
def get_users():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT id, name, system_no, student_name FROM users")
    data = cursor.fetchall()
    conn.close()

    return jsonify([
        {
            "id": d[0],
            "name": d[1],
            "system_no": d[2],
            "student_name": d[3]
        }
        for d in data
    ])


# ---------------- DELETE USER ----------------
@app.route("/delete_user/<int:id>")
def delete_user(id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM users WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return jsonify({"status": "ok"})


# ---------------- GET RESULTS ----------------
@app.route("/get_results")
def get_results():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT id, username, score FROM results")
    data = cursor.fetchall()
    conn.close()

    return jsonify([
        {"id": d[0], "username": d[1], "score": d[2]}
        for d in data
    ])


# ---------------- EXAM PAGE ----------------
@app.route("/exam")
def exam():
    if "user" not in session:
        return "Unauthorized"

    return render_template(
        "exam.html",
        system_no=session.get("system_no"),
        student_name=session.get("student_name")
    )


# ---------------- GET ALL QUESTIONS (ADMIN) ----------------
@app.route("/get_all_questions")
def get_all_questions():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT id, question FROM questions")
    data = cursor.fetchall()
    conn.close()

    return jsonify([
        {"id": d[0], "question": d[1]}
        for d in data
    ])
# ---------------- SUBMIT EXAM ----------------
@app.route("/submit", methods=["POST"])
def submit():
    data = request.json
    answers = data["answers"]

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT answer FROM questions")
    correct_answers = [row[0] for row in cursor.fetchall()]

    score = sum(
        1 for i in range(min(len(answers), len(correct_answers)))
        if answers[i] == correct_answers[i]
    )

    cursor.execute(
        "INSERT INTO results (username, score) VALUES (?, ?)",
        (session["user"], score)
    )

    conn.commit()
    conn.close()

    session["score"] = score

    return jsonify({"redirect": "/result"})


# ---------------- RESULT PAGE ----------------
@app.route("/result")
def result():
    if "user" not in session:
        return "Unauthorized"

    score = session.get("score", 0)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM questions")
    total = cursor.fetchone()[0]
    conn.close()

    return render_template(
        "result.html",
        name=session.get("student_name"),
        score=score,
        total=total
    )


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)