import os
import sys
from datetime import date
from functools import wraps

import mysql.connector

import config
import os

ADMIN_PASSWORD = os.environ.get("MYSQL_ADMIN_PASSWORD", "Root@12345")
from flask import (Flask, flash, g, redirect, render_template, request,
                   session, url_for)


app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret")
DB_CONFIG = {
    "host": config.DB_HOST,
    "port": config.DB_PORT,
    "user": config.DB_USER,
    "password": config.DB_PASSWORD,
    "database": config.DB_NAME,
}
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")  # change it!

SERVICES = [
    {"id": "general", "name": "General service", "price": 899,
     "time": "3 hours",
     "desc": "Oil and filter change, chain clean and lube, brake and clutch check, tyre pressure, 20-point inspection."},
    {"id": "full", "name": "Full service", "price": 1999,
     "time": "6 hours",
     "desc": "Everything in General service plus carburettor/throttle body cleaning, spark plug, air filter and cable adjustment."},
    {"id": "brakes", "name": "Brake service", "price": 599,
     "time": "1.5 hours",
     "desc": "Pad inspection and replacement, disc check, brake fluid top-up and bleeding."},
    {"id": "tyres", "name": "Tyre and wheel care", "price": 499,
     "time": "1 hour",
     "desc": "Puncture repair, wheel balancing, alignment check and tyre swap."},
    {"id": "engine", "name": "Engine diagnostics", "price": 749,
     "time": "2 hours",
     "desc": "Scanner and compression check, noise and smoke diagnosis with a written report."},
    {"id": "wash", "name": "Wash and polish", "price": 399,
     "time": "1 hour",
     "desc": "Foam wash, chain degrease, tank and body polish."},
]
SERVICE_NAMES = {s["id"]: s["name"] for s in SERVICES}
SERVICE_PRICES = {s["id"]: s["price"] for s in SERVICES}


# ---------- database (MySQL) ----------
def get_db():
    if "db" not in g:
        g.db = mysql.connector.connect(**DB_CONFIG)
    return g.db


def query(sql, params=(), one=False):
    """Run a SELECT and return dict rows (or one row / None)."""
    cur = get_db().cursor(dictionary=True)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    return (rows[0] if rows else None) if one else rows


def execute(sql, params=()):
    """Run an INSERT/UPDATE, commit, and return the new row id."""
    db = get_db()
    cur = db.cursor()
    cur.execute(sql, params)
    db.commit()
    last_id = cur.lastrowid
    cur.close()
    return last_id


@app.teardown_appcontext
def close_db(_):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def sync_services():
    """Keep the services table in step with the SERVICES list above."""
    try:
        db = mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as e:
        if e.errno not in (1044, 1045, 1049, 1130):  # login/database problems
            raise SystemExit("\nCould not connect to MySQL: %s\n"
                             "Is MySQL running? Check the settings in config.py.\n" % e)
        print("\nMySQL login for '%s' failed (%s)." % (DB_CONFIG["user"], e))
        print("Running first-time database setup...\n")
        import setup_db
        setup_db.main()  # asks for the MySQL admin password, fixes users and tables
        try:
            db = mysql.connector.connect(**DB_CONFIG)
        except mysql.connector.Error as e2:
            raise SystemExit("\nStill cannot connect: %s\n" % e2)
    print("Connected to MySQL database '%s'." % DB_CONFIG["database"])
    cur = db.cursor()
    for s in SERVICES:
        cur.execute(
            "INSERT INTO services (id, name, price, duration, description) "
            "VALUES (%s,%s,%s,%s,%s) "
            "ON DUPLICATE KEY UPDATE name=VALUES(name), price=VALUES(price), "
            "duration=VALUES(duration), description=VALUES(description)",
            (s["id"], s["name"], s["price"], s["time"], s["desc"]))
    db.commit()
    cur.close()
    db.close()


# ---------- public pages ----------
@app.route("/")
def home():
    return render_template("index.html", services=SERVICES)


@app.route("/book", methods=["GET", "POST"])
def book():
    if request.method == "POST":
        f = request.form
        name, phone = f.get("name", "").strip(), f.get("phone", "").strip()
        bike, reg = f.get("bike_model", "").strip(), f.get("reg_no", "").strip().upper()
        service, day = f.get("service", ""), f.get("service_date", "")
        notes = f.get("notes", "").strip()

        errors = []
        if len(name) < 2:
            errors.append("Enter your name.")
        if not (phone.isdigit() and len(phone) == 10):
            errors.append("Enter a 10-digit mobile number.")
        if not bike:
            errors.append("Enter your bike model.")
        if service not in SERVICE_NAMES:
            errors.append("Choose a service.")
        if not day or day < date.today().isoformat():
            errors.append("Choose today or a future date.")

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("book.html", services=SERVICES, form=f,
                                   today=date.today().isoformat())

        new_id = execute(
            "INSERT INTO bookings (name, phone, bike_model, reg_no, service_id,"
            " price_charged, service_date, notes) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
            (name, phone, bike, reg, service, SERVICE_PRICES[service], day, notes))
        return redirect(url_for("confirmation", booking_id=new_id))

    return render_template("book.html", services=SERVICES, form={},
                           today=date.today().isoformat(),
                           selected=request.args.get("service", ""))


@app.route("/confirmation/<int:booking_id>")
def confirmation(booking_id):
    row = query("SELECT * FROM bookings WHERE id=%s", (booking_id,), one=True)
    if not row:
        return redirect(url_for("home"))
    return render_template("confirmation.html", b=row, names=SERVICE_NAMES)


@app.route("/track", methods=["GET", "POST"])
def track():
    rows = None
    if request.method == "POST":
        phone = request.form.get("phone", "").strip()
        rows = query("SELECT * FROM bookings WHERE phone=%s ORDER BY id DESC", (phone,))
    return render_template("track.html", rows=rows, names=SERVICE_NAMES)


# ---------- admin ----------
def admin_required(fn):
    @wraps(fn)
    def wrapper(*a, **kw):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return fn(*a, **kw)
    return wrapper


@app.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("Wrong password.", "error")
    return render_template("login.html")


@app.route("/admin/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/admin")
@admin_required
def admin():
    rows = query("SELECT * FROM bookings ORDER BY service_date, id DESC")
    return render_template("admin.html", rows=rows, names=SERVICE_NAMES)


@app.route("/admin/status/<int:booking_id>", methods=["POST"])
@admin_required
def set_status(booking_id):
    status = request.form.get("status")
    if status in ("Pending", "In progress", "Ready", "Delivered", "Cancelled"):
        execute("UPDATE bookings SET status=%s WHERE id=%s", (status, booking_id))
    return redirect(url_for("admin"))


sync_services()

if __name__ == "__main__":
    app.run(debug=True)
