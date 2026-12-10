"""Database settings. Edit the passwords here (or set environment variables).

After changing a password, run  python setup_db.py  again so MySQL matches.
"""
import os

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = int(os.environ.get("DB_PORT", "3306"))
DB_NAME = os.environ.get("DB_NAME", "bike_service")

# User the website uses (can read/write bookings).
DB_USER = os.environ.get("DB_USER", "bike_app")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "BikeApp@2026")

# Read-only user for Power BI.
POWERBI_USER = os.environ.get("POWERBI_USER", "powerbi")
POWERBI_PASSWORD = os.environ.get("POWERBI_PASSWORD", "PowerBI@2026")

# MySQL admin login, used ONLY by setup_db.py to create the database and users.
# Put your MySQL root password here to skip the prompt (or leave "" to be asked).
ADMIN_USER = os.environ.get("MYSQL_ADMIN_USER", "root")
ADMIN_PASSWORD = os.environ.get("MYSQL_ADMIN_PASSWORD", "")
