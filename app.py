from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
from datetime import date
from functools import wraps

app = Flask(__name__)
app.secret_key = "fitsphere_secret_key_change_me"

# ---------------- MySQL Config ----------------
app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = "Vaish@0920$n"          # <-- set your MySQL password here
app.config["MYSQL_DB"] = "FitSphereDB"
app.config["MYSQL_CURSORCLASS"] = "DictCursor"

mysql = MySQL(app)

# ---------------- Auth helpers ----------------
def admin_required(f):
    @wraps(f)
    def wrap(*a, **kw):
        if not session.get("admin"):
            flash("Admin login required", "error")
            return redirect(url_for("admin_login"))
        return f(*a, **kw)
    return wrap

def member_required(f):
    @wraps(f)
    def wrap(*a, **kw):
        if not session.get("member_id"):
            flash("Please login to continue", "error")
            return redirect(url_for("member_login"))
        return f(*a, **kw)
    return wrap

# ---------------- Public ----------------
@app.route("/")
def home():
    return render_template("home.html")

# ---------------- Member auth ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        f = request.form
        try:
            cur = mysql.connection.cursor()
            cur.execute("""INSERT INTO members
                (name, age, gender, phone, email, password, batch, join_date, status)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'Active')""",
                (f["name"], f["age"], f["gender"], f["phone"], f["email"],
                 f["password"], f["batch"], date.today()))
            mysql.connection.commit()
            cur.close()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("member_login"))
        except Exception as e:
            flash(f"Error: {e}", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def member_login():
    if request.method == "POST":
        email = request.form["email"]; pw = request.form["password"]
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM members WHERE email=%s AND password=%s", (email, pw))
        m = cur.fetchone(); cur.close()
        if m:
            session["member_id"] = m["member_id"]; session["member_name"] = m["name"]
            return redirect(url_for("member_dashboard"))
        flash("Invalid credentials", "error")
    return render_template("login.html")

@app.route("/member/dashboard")
@member_required
def member_dashboard():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM members WHERE member_id=%s", (session["member_id"],))
    m = cur.fetchone()
    cur.execute("""SELECT a.date, a.session, a.status FROM attendance a
                   WHERE a.member_id=%s ORDER BY a.date DESC LIMIT 10""", (session["member_id"],))
    att = cur.fetchall()
    cur.execute("""SELECT t.trainer_name, ta.session_time, ta.batch
                   FROM trainer_assignment ta JOIN trainers t ON t.trainer_id=ta.trainer_id
                   WHERE ta.member_id=%s""", (session["member_id"],))
    assign = cur.fetchall()
    cur.close()
    return render_template("member_dashboard.html", m=m, att=att, assign=assign)

# ---------------- Admin auth ----------------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        u = request.form["username"]; p = request.form["password"]
        if u == "admin" and p == "admin123":
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Invalid admin credentials", "error")
    return render_template("admin_login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# ---------------- Admin dashboard ----------------
@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    cur = mysql.connection.cursor()
    stats = {}
    cur.execute("SELECT COUNT(*) c FROM members"); stats["total"] = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) c FROM members WHERE status='Active'"); stats["active"] = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) c FROM members WHERE batch='Morning'"); stats["morning"] = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) c FROM members WHERE batch='Evening'"); stats["evening"] = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) c FROM trainers"); stats["trainers"] = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) c FROM members WHERE status='Inactive'"); stats["inactive"] = cur.fetchone()["c"]

    cur.execute("SELECT COUNT(*) c FROM attendance"); total_att = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) c FROM attendance WHERE status='Present'"); pres = cur.fetchone()["c"]
    stats["att_pct"] = round((pres / total_att) * 100, 1) if total_att else 0

    # Active vs No-show split (based on attendance %)
    cur.execute("""
        SELECT m.member_id, m.name, m.batch,
          COALESCE(SUM(a.status='Present'),0) AS present,
          COUNT(a.att_id) AS total
        FROM members m LEFT JOIN attendance a ON a.member_id=m.member_id
        GROUP BY m.member_id, m.name, m.batch
    """)
    rows = cur.fetchall()
    attending, noshow = [], []
    for r in rows:
        pct = (r["present"]/r["total"]*100) if r["total"] else 0
        r["pct"] = round(pct, 1)
        (attending if pct >= 30 and r["total"] > 0 else noshow).append(r)
    cur.close()
    return render_template("admin_dashboard.html", stats=stats, attending=attending, noshow=noshow)

# ---------------- Members CRUD ----------------
@app.route("/admin/members")
@admin_required
def members():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM members ORDER BY member_id DESC")
    data = cur.fetchall(); cur.close()
    return render_template("members.html", members=data)

@app.route("/admin/members/add", methods=["GET", "POST"])
@admin_required
def add_member():
    if request.method == "POST":
        f = request.form
        cur = mysql.connection.cursor()
        cur.execute("""INSERT INTO members (name,age,gender,phone,email,password,batch,join_date,status)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (f["name"],f["age"],f["gender"],f["phone"],f["email"],
                     f.get("password","12345"),f["batch"],date.today(),f["status"]))
        mysql.connection.commit(); cur.close()
        flash("Member added", "success")
        return redirect(url_for("members"))
    return render_template("member_form.html", m=None)

@app.route("/admin/members/edit/<int:mid>", methods=["GET","POST"])
@admin_required
def edit_member(mid):
    cur = mysql.connection.cursor()
    if request.method == "POST":
        f = request.form
        cur.execute("""UPDATE members SET name=%s,age=%s,gender=%s,phone=%s,email=%s,
                       batch=%s,status=%s WHERE member_id=%s""",
                    (f["name"],f["age"],f["gender"],f["phone"],f["email"],
                     f["batch"],f["status"],mid))
        mysql.connection.commit(); cur.close()
        flash("Member updated", "success")
        return redirect(url_for("members"))
    cur.execute("SELECT * FROM members WHERE member_id=%s",(mid,))
    m = cur.fetchone(); cur.close()
    return render_template("member_form.html", m=m)

@app.route("/admin/members/delete/<int:mid>")
@admin_required
def delete_member(mid):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM members WHERE member_id=%s",(mid,))
    mysql.connection.commit(); cur.close()
    flash("Member deleted","success")
    return redirect(url_for("members"))

# ---------------- Trainers CRUD ----------------
@app.route("/admin/trainers")
@admin_required
def trainers():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM trainers"); data = cur.fetchall(); cur.close()
    return render_template("trainers.html", trainers=data)

@app.route("/admin/trainers/add", methods=["GET","POST"])
@admin_required
def add_trainer():
    if request.method == "POST":
        f = request.form
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO trainers (trainer_name,specialization,salary,phone) VALUES (%s,%s,%s,%s)",
                    (f["name"],f["specialization"],f["salary"],f["phone"]))
        mysql.connection.commit(); cur.close()
        flash("Trainer added","success")
        return redirect(url_for("trainers"))
    return render_template("trainer_form.html", t=None)

@app.route("/admin/trainers/edit/<int:tid>", methods=["GET","POST"])
@admin_required
def edit_trainer(tid):
    cur = mysql.connection.cursor()
    if request.method == "POST":
        f = request.form
        cur.execute("""UPDATE trainers SET trainer_name=%s,specialization=%s,salary=%s,phone=%s
                       WHERE trainer_id=%s""",
                    (f["name"],f["specialization"],f["salary"],f["phone"],tid))
        mysql.connection.commit(); cur.close()
        flash("Trainer updated","success")
        return redirect(url_for("trainers"))
    cur.execute("SELECT * FROM trainers WHERE trainer_id=%s",(tid,))
    t = cur.fetchone(); cur.close()
    return render_template("trainer_form.html", t=t)

@app.route("/admin/trainers/delete/<int:tid>")
@admin_required
def delete_trainer(tid):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM trainers WHERE trainer_id=%s",(tid,))
    mysql.connection.commit(); cur.close()
    flash("Trainer deleted","success")
    return redirect(url_for("trainers"))

# ---------------- Trainer assignment ----------------
@app.route("/admin/assignments", methods=["GET","POST"])
@admin_required
def assignments():
    cur = mysql.connection.cursor()
    if request.method == "POST":
        f = request.form
        cur.execute("""INSERT INTO trainer_assignment (member_id,trainer_id,batch,session_time)
                       VALUES (%s,%s,%s,%s)""",
                    (f["member_id"],f["trainer_id"],f["batch"],f["session_time"]))
        mysql.connection.commit()
        flash("Assignment created","success")
    cur.execute("""SELECT ta.assign_id, m.name AS member, t.trainer_name AS trainer,
                   ta.batch, ta.session_time
                   FROM trainer_assignment ta
                   JOIN members m ON m.member_id=ta.member_id
                   JOIN trainers t ON t.trainer_id=ta.trainer_id
                   ORDER BY ta.assign_id DESC""")
    rows = cur.fetchall()
    cur.execute("SELECT member_id,name FROM members"); members = cur.fetchall()
    cur.execute("SELECT trainer_id,trainer_name FROM trainers"); trs = cur.fetchall()
    cur.close()
    return render_template("assignments.html", rows=rows, members=members, trainers=trs)

@app.route("/admin/assignments/delete/<int:aid>")
@admin_required
def delete_assignment(aid):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM trainer_assignment WHERE assign_id=%s",(aid,))
    mysql.connection.commit(); cur.close()
    flash("Assignment removed","success")
    return redirect(url_for("assignments"))

# ---------------- Batches ----------------
@app.route("/admin/batches")
@admin_required
def batches():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM members WHERE batch='Morning'"); morning = cur.fetchall()
    cur.execute("SELECT * FROM members WHERE batch='Evening'"); evening = cur.fetchall()
    cur.close()
    return render_template("batches.html", morning=morning, evening=evening)

# ---------------- Attendance ----------------
@app.route("/admin/attendance", methods=["GET","POST"])
@admin_required
def attendance():
    cur = mysql.connection.cursor()
    if request.method == "POST":
        f = request.form
        cur.execute("""INSERT INTO attendance (member_id,date,session,status)
                       VALUES (%s,%s,%s,%s)""",
                    (f["member_id"], f["date"], f["session"], f["status"]))
        mysql.connection.commit()
        flash("Attendance marked","success")
    cur.execute("""SELECT a.att_id,a.date,a.session,a.status,m.name
                   FROM attendance a JOIN members m ON m.member_id=a.member_id
                   ORDER BY a.date DESC, a.att_id DESC LIMIT 100""")
    rows = cur.fetchall()
    cur.execute("SELECT member_id,name FROM members"); members = cur.fetchall()
    cur.close()
    return render_template("attendance.html", rows=rows, members=members, today=date.today().isoformat())

# ---------------- Plans ----------------
@app.route("/admin/plans", methods=["GET","POST"])
@admin_required
def plans():
    cur = mysql.connection.cursor()
    if request.method == "POST":
        f = request.form
        cur.execute("INSERT INTO plans (plan_name,duration,fee) VALUES (%s,%s,%s)",
                    (f["plan_name"], f["duration"], f["fee"]))
        mysql.connection.commit()
        flash("Plan added","success")
    cur.execute("SELECT * FROM plans"); rows = cur.fetchall(); cur.close()
    return render_template("plans.html", rows=rows)

@app.route("/admin/plans/delete/<int:pid>")
@admin_required
def delete_plan(pid):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM plans WHERE plan_id=%s",(pid,))
    mysql.connection.commit(); cur.close()
    flash("Plan deleted","success")
    return redirect(url_for("plans"))

# ---------------- Payments ----------------
@app.route("/admin/payments", methods=["GET","POST"])
@admin_required
def payments():
    cur = mysql.connection.cursor()
    if request.method == "POST":
        f = request.form
        cur.execute("""INSERT INTO payments (member_id,amount,date,payment_mode)
                       VALUES (%s,%s,%s,%s)""",
                    (f["member_id"], f["amount"], f["date"], f["payment_mode"]))
        mysql.connection.commit()
        flash("Payment recorded","success")
    cur.execute("""SELECT p.payment_id,p.amount,p.date,p.payment_mode,m.name
                   FROM payments p JOIN members m ON m.member_id=p.member_id
                   ORDER BY p.date DESC""")
    rows = cur.fetchall()
    cur.execute("SELECT member_id,name FROM members"); members = cur.fetchall()
    cur.close()
    return render_template("payments.html", rows=rows, members=members, today=date.today().isoformat())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)