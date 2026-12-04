import os
from datetime import datetime
from functools import wraps

import mysql.connector
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "job_portal"),
}


def get_db():
    return mysql.connector.connect(**DB_CONFIG)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


@app.context_processor
def inject_user():
    return {"current_user": session.get("user_name")}


@app.route("/")
def index():
    search = request.args.get("q", "").strip()
    location = request.args.get("location", "").strip()
    category = request.args.get("category", "").strip()

    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    sql = """SELECT j.*, c.name AS company_name
             FROM jobs j JOIN companies c ON c.id = j.company_id
             WHERE j.is_active = 1"""
    params = []
    if search:
        sql += " AND (j.title LIKE %s OR c.name LIKE %s OR j.description LIKE %s)"
        like = f"%{search}%"
        params.extend([like, like, like])
    if location:
        sql += " AND j.location LIKE %s"
        params.append(f"%{location}%")
    if category:
        sql += " AND j.category = %s"
        params.append(category)
    sql += " ORDER BY j.created_at DESC"
    cursor.execute(sql, params)
    jobs = cursor.fetchall()
    cursor.execute(
        "SELECT DISTINCT category FROM jobs WHERE is_active = 1 ORDER BY category"
    )
    categories = [row["category"] for row in cursor.fetchall()]
    cursor.execute("SELECT COUNT(*) AS total FROM jobs WHERE is_active = 1")
    total_jobs = cursor.fetchone()["total"]
    cursor.close()
    conn.close()
    return render_template(
        "index.html",
        jobs=jobs,
        categories=categories,
        total_jobs=total_jobs,
        q=search,
        location=location,
        selected_category=category,
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash(
                "Enter your name, a valid email, and a password with at least 8 characters.",
                "danger",
            )
            return render_template("register.html")
        conn = get_db()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                (name, email, generate_password_hash(password)),
            )
            conn.commit()
            flash("Account created. You can now log in.", "success")
            return redirect(url_for("login"))
        except mysql.connector.IntegrityError:
            flash("An account with that email already exists.", "warning")
        finally:
            cursor.close()
            conn.close()
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            flash(f"Welcome back, {user['name'].split()[0]}!", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT a.id, a.status, a.applied_at, j.title, j.location,
               c.name AS company_name
        FROM applications a
        JOIN jobs j ON j.id = a.job_id
        JOIN companies c ON c.id = j.company_id
        WHERE a.user_id = %s
        ORDER BY a.applied_at DESC
    """,
        (session["user_id"],),
    )
    applications = cursor.fetchall()
    cursor.execute(
        """
        SELECT COUNT(*) AS total,
               SUM(status = 'Interview') AS interviews,
               SUM(status = 'Rejected') AS rejected
        FROM applications WHERE user_id = %s
    """,
        (session["user_id"],),
    )
    stats = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template("dashboard.html", applications=applications, stats=stats)


@app.route("/jobs/<int:job_id>")
def job_detail(job_id):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT j.*, c.name AS company_name, c.website
                      FROM jobs j JOIN companies c ON c.id = j.company_id
                      WHERE j.id = %s AND j.is_active = 1""",
        (job_id,),
    )
    job = cursor.fetchone()
    cursor.close()
    conn.close()
    if not job:
        flash("That job could not be found.", "warning")
        return redirect(url_for("index"))
    return render_template("job_detail.html", job=job)


@app.route("/apply/<int:job_id>", methods=["POST"])
@login_required
def apply(job_id):
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO applications (user_id, job_id) VALUES (%s, %s)",
            (session["user_id"], job_id),
        )
        conn.commit()
        flash("Application saved to your tracker.", "success")
    except mysql.connector.IntegrityError:
        flash("You have already applied to this job.", "info")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
