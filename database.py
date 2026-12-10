import os
import sqlite3
from werkzeug.security import generate_password_hash

import config


def get_db():
    conn = sqlite3.connect(config.DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    with open(os.path.join(config.BASE_DIR, "schema.sql")) as f:
        conn.executescript(f.read())
    if not conn.execute("SELECT 1 FROM users LIMIT 1").fetchone():
        conn.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ("admin", generate_password_hash("admin123"), "admin"),
        )
    conn.commit()
    conn.close()


def get_user(username):
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return user


def get_students(cls=None):
    conn = get_db()
    if cls:
        rows = conn.execute(
            "SELECT * FROM students WHERE class = ? ORDER BY roll_no", (cls,)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM students ORDER BY class, roll_no"
        ).fetchall()
    conn.close()
    return rows


def get_classes():
    conn = get_db()
    rows = conn.execute(
        "SELECT DISTINCT class FROM students ORDER BY class"
    ).fetchall()
    conn.close()
    return [r["class"] for r in rows]


def add_student(roll_no, name, cls):
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO students (roll_no, name, class) VALUES (?, ?, ?)",
            (roll_no, name, cls),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def delete_student(student_id):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()


def get_attendance_for_date(date):
    conn = get_db()
    rows = conn.execute(
        "SELECT student_id, status FROM attendance WHERE date = ?", (date,)
    ).fetchall()
    conn.close()
    return {r["student_id"]: r["status"] for r in rows}


def mark_attendance(date, records):
    """records = {student_id: 'Present' or 'Absent'}"""
    conn = get_db()
    for student_id, status in records.items():
        conn.execute(
            """INSERT INTO attendance (student_id, date, status)
               VALUES (?, ?, ?)
               ON CONFLICT(student_id, date)
               DO UPDATE SET status = excluded.status""",
            (student_id, date, status),
        )
    conn.commit()
    conn.close()


def get_report():
    conn = get_db()
    rows = conn.execute(
        """SELECT s.roll_no, s.name, s.class,
                  COALESCE(SUM(a.status = 'Present'), 0) AS present,
                  COUNT(a.id) AS total
           FROM students s
           LEFT JOIN attendance a ON a.student_id = s.id
           GROUP BY s.id
           ORDER BY s.class, s.roll_no"""
    ).fetchall()
    conn.close()
    report = []
    for r in rows:
        pct = round(r["present"] * 100 / r["total"], 1) if r["total"] else 0
        report.append({**dict(r), "percentage": pct})
    return report


def get_stats(date):
    conn = get_db()
    total = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    present = conn.execute(
        "SELECT COUNT(*) FROM attendance WHERE date = ? AND status = 'Present'",
        (date,),
    ).fetchone()[0]
    absent = conn.execute(
        "SELECT COUNT(*) FROM attendance WHERE date = ? AND status = 'Absent'",
        (date,),
    ).fetchone()[0]
    conn.close()
    return {"total": total, "present": present, "absent": absent}