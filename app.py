from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# ---------- DB ----------
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        attendance INTEGER,
        assignment INTEGER,
        internal INTEGER,
        previous INTEGER,
        result TEXT
    )""")

    cur.execute("""CREATE TABLE IF NOT EXISTS chat (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        message TEXT,
        reply TEXT
    )""")

    conn.commit()
    conn.close()

init_db()

# ---------- AI PREDICTION (BASED ONLY ON MARKS) ----------
def predict(assign, internal, prev):
    total = assign + internal + prev
    avg = total / 3

    if avg >= 75:
        return "Excellent 🎯"
    elif avg >= 50:
        return "Average 👍"
    else:
        return "Poor ⚠️"

# ---------- CHATBOT ----------
def chatbot(msg):
    msg = msg.lower()

    # ---------------- BCA ----------------
    if "bca" in msg and "fee" in msg:
        return "BCA Fees ₹60,000 per year"

    elif "bca" in msg and "document" in msg:
        return """BCA Admission Required Documents:
1. 10th Marksheet
2. 12th Marksheet
3. Leaving Certificate
4. Aadhaar Card Copy
5. Passport Size Photos"""

    # ---------------- BBA ----------------
    elif "bba" in msg and "fee" in msg:
        return "BBA Fees ₹55,000 per year"

    elif "bba" in msg and "document" in msg:
        return """BBA Admission Required Documents:
1. 10th Marksheet
2. 12th Marksheet
3. Leaving Certificate
4. Aadhaar Card Copy
5. Passport Size Photos"""

    # ---------------- Engineering ----------------
    elif "engineering" in msg and "fee" in msg:
        return "Engineering Fees ₹1,20,000 per year"

    elif "engineering" in msg and "document" in msg:
        return """Engineering Admission Required Documents:
1. 10th Marksheet
2. 12th Marksheet (PCM)
3. CET / JEE Scorecard
4. Leaving Certificate
5. Aadhaar Card Copy
6. Passport Size Photos"""

    # ---------------- General Queries ----------------
    elif "course" in msg:
        return "Available Courses: BCA, BBA, Engineering"

    elif "fee" in msg:
        return "Please specify course: BCA, BBA, or Engineering"

    elif "document" in msg:
        return "Please specify course: BCA documents, BBA documents, or Engineering documents"

    elif "admission" in msg:
        return "Admission starts in June"

    else:
        return "Ask about BCA, BBA, Engineering fees or documents"
# ---------- HOME ----------
@app.route("/")
def home():
    return render_template("home.html")

# ---------- PREDICT ----------
@app.route("/predict", methods=["GET", "POST"])
def predict_page():
    if request.method == "POST":
        name = request.form["name"]
        att = int(request.form["attendance"])
        assign = int(request.form["assignment"])
        internal = int(request.form["internal"])
        prev = int(request.form["previous"])

        # ✅ Correct prediction call (NO attendance used)
        result = predict(assign, internal, prev)

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("""INSERT INTO students 
        (name,attendance,assignment,internal,previous,result)
        VALUES (?,?,?,?,?,?)""",
        (name, att, assign, internal, prev, result))

        conn.commit()
        conn.close()

        return render_template("result.html",
                               name=name,
                               att=att,
                               assign=assign,
                               internal=internal,
                               prev=prev,
                               result=result)

    return render_template("predict.html")

# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM students")
    data = cur.fetchall()
    conn.close()
    return render_template("dashboard.html", data=data)

# ---------- DELETE ----------
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/dashboard")

# ---------- CHATBOT PAGE ----------
@app.route("/chatbot", methods=["GET", "POST"])
def chatbot_page():
    reply = ""
    if request.method == "POST":
        msg = request.form["message"]
        reply = chatbot(msg)

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO chat(message,reply) VALUES (?,?)",
                    (msg, reply))
        conn.commit()
        conn.close()

    return render_template("chatbot.html", reply=reply)

# ---------- CHAT DASHBOARD ----------
@app.route("/chatdash")
def chatdash():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM chat")
    data = cur.fetchall()
    conn.close()
    return render_template("chatdash.html", data=data)

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)