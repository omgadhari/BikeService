"""One-time database setup. Run:  python setup_db.py

Asks for your MySQL admin (root) password, then:
  1. creates the bike_service database, tables and Power BI views (sql/schema.sql)
  2. creates/resets the website user and the read-only Power BI user using the
     passwords in config.py
Safe to run again at any time.
"""
import getpass
import os
import re
import sys

import mysql.connector

import config


def split_sql(text):
    lines = [l for l in text.splitlines() if not l.strip().startswith("--")]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


def main():
    if not re.fullmatch(r"\w+", config.DB_NAME):
        sys.exit("DB_NAME may only contain letters, digits and underscore.")
    print("MySQL setup for database '%s' on %s:%s" % (config.DB_NAME, config.DB_HOST, config.DB_PORT))
    admin = config.ADMIN_USER
    pw = config.ADMIN_PASSWORD
    if not pw:
        try:
            if sys.stdin.isatty():
                pw = getpass.getpass("Password for MySQL user '%s' (Enter if none): " % admin)
            else:  # Git Bash / MSYS2 terminals: typing will be visible
                pw = input("Password for MySQL user '%s' (Enter if none; typing is visible): " % admin)
        except EOFError:
            sys.exit("Cannot ask for a password here. Put your MySQL root password in "
                     "config.py (ADMIN_PASSWORD) and run  python setup_db.py  again.")
    try:
        db = mysql.connector.connect(host=config.DB_HOST, port=config.DB_PORT,
                                     user=admin, password=pw)
    except mysql.connector.Error as e:
        sys.exit("\nCould not log in to MySQL: %s\nCheck that MySQL is running and the admin password is right." % e)
    cur = db.cursor()

    schema = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sql", "schema.sql")
    with open(schema, encoding="utf-8") as f:
        for stmt in split_sql(f.read()):
            cur.execute(stmt)
    print("Database, tables and views are ready.")

    name = config.DB_NAME
    users = [
        (config.DB_USER, config.DB_PASSWORD, [
            "GRANT SELECT, INSERT, UPDATE ON `%s`.bookings TO %%s@'localhost'" % name,
            "GRANT SELECT, INSERT, UPDATE ON `%s`.services TO %%s@'localhost'" % name]),
        (config.POWERBI_USER, config.POWERBI_PASSWORD, [
            "GRANT SELECT ON `%s`.%s TO %%s@'localhost'" % (name, obj)
            for obj in ("vw_bookings", "vw_daily_summary", "vw_service_summary", "services")]),
    ]
    for user, password, grants in users:
        cur.execute("CREATE USER IF NOT EXISTS %s@'localhost' IDENTIFIED BY %s", (user, password))
        cur.execute("ALTER USER %s@'localhost' IDENTIFIED BY %s", (user, password))
        for g in grants:
            cur.execute(g, (user,))
        print("User '%s' is ready." % user)
    cur.execute("FLUSH PRIVILEGES")
    db.commit()
    cur.close()
    db.close()
    print("\nDone. Now run:  python app.py")


if __name__ == "__main__":
    main()
