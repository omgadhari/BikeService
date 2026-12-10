# Machine Love Garage – bike service website

Stack: **Python (Flask)** website, **MySQL** database, **Power BI** dashboard.

## 1. Install and run
1. Install MySQL 8.0+ (or MariaDB 10.5+) and make sure it is running.
2. Open this folder in VS Code, then in a terminal:
   - `python -m venv venv` and activate it (PowerShell: `venv\Scripts\activate`, Git Bash: `source venv/Scripts/activate`)
   - `python -m pip install -r requirements.txt`
3. **One-time database setup:** `python setup_db.py` (enter your MySQL root password when asked, or put it in `config.py` as `ADMIN_PASSWORD`).
   It creates the database, tables, Power BI views and both database users. If you skip this, `python app.py` offers to run it for you.
4. `python app.py` (or the VS Code Run button) and open http://127.0.0.1:5000

Passwords for the database users are in `config.py`. If you change one, run `python setup_db.py` again.
Staff page: http://127.0.0.1:5000/admin (default `admin123`; set `ADMIN_PASSWORD` and `SECRET_KEY` before going live).

## 3. Power BI
See `powerbi/POWERBI_GUIDE.md` for connection steps, DAX measures and a suggested report layout.
Run `python seed_demo_data.py` to load fake bookings while you design the dashboard.

## Project layout
- `app.py` – Flask routes and MySQL access
- `config.py` – database settings and passwords
- `setup_db.py` – one-time database and user setup
- `sql/schema.sql` – tables and reporting views
- `seed_demo_data.py` – fake data generator
- `powerbi/POWERBI_GUIDE.md` – dashboard guide
- `templates/`, `static/` – pages and styling
