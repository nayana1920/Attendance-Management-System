import datetime
from functools import wraps

from flask import (Flask, flash, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash

import config
import database as db

app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/")
def index():
    return redirect(url_for("dashboard"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = db.get_user(request.form["username"].strip())
        if user and check_password_hash(user["password_hash"], request.form["password"]):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    today = datetime.date.today().isoformat()
    return render_template("dashboard.html", stats=db.get_stats(today), today=today)


@app.route("/students", methods=["GET", "POST"])
@login_required
def students():
    if request.method == "POST":
        roll_no = request.form["roll_no"].strip()
        name = request.form["name"].strip()
        cls = request.form["class"].strip()
        if not (roll_no and name and cls):
            flash("All fields are required.", "error")
        elif db.add_student(roll_no, name, cls):
            flash("Student added.", "success")
        else:
            flash("Roll number already exists.", "error")
        return redirect(url_for("students"))
    return render_template("students.html", students=db.get_students())


@app.route("/students/delete/<int:student_id>", methods=["POST"])
@login_required
def delete_student(student_id):
    db.delete_student(student_id)
    flash("Student deleted.", "success")
    return redirect(url_for("students"))


@app.route("/mark", methods=["GET", "POST"])
@login_required
def mark():
    if request.method == "POST":
        date = request.form["date"]
        cls = request.form.get("cls", "")
        records = {
            int(k[7:]): v for k, v in request.form.items() if k.startswith("status_")
        }
        db.mark_attendance(date, records)
        flash("Attendance saved.", "success")
        return redirect(url_for("mark", date=date, cls=cls))

    date = request.args.get("date", datetime.date.today().isoformat())
    cls = request.args.get("cls", "")
    return render_template(
        "mark_attendance.html",
        students=db.get_students(cls or None),
        existing=db.get_attendance_for_date(date),
        classes=db.get_classes(),
        date=date,
        cls=cls,
    )


@app.route("/report")
@login_required
def report():
    return render_template("report.html", report=db.get_report())


if __name__ == "__main__":
    db.init_db()
    app.run(debug=config.DEBUG)