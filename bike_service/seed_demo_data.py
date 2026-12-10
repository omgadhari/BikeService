"""Fill the database with fake bookings so you can build the Power BI dashboard.

Run:  python seed_demo_data.py          (adds 300 bookings)
      python seed_demo_data.py 1000     (adds 1000 bookings)
Needs the same DB_* environment variables as app.py.
Delete fake rows later with:  DELETE FROM bookings WHERE name LIKE 'Demo %';
"""
import random
import sys
from datetime import date, timedelta

import mysql.connector

from app import DB_CONFIG, SERVICES, sync_services

BIKES = ["Hunter 350", "Classic 350", "Pulsar 150", "Apache RTR 160", "Splendor Plus",
         "Duke 200", "FZ-S", "Himalayan", "Activa 6G", "Jupiter", "R15 V4", "Meteor 350"]
STATUS_WEIGHTS = [("Delivered", 60), ("Ready", 8), ("In progress", 8),
                  ("Pending", 14), ("Cancelled", 10)]
SERVICE_WEIGHTS = [30, 8, 18, 14, 10, 20]  # same order as SERVICES


def main(n):
    sync_services()
    db = mysql.connector.connect(**DB_CONFIG)
    cur = db.cursor()
    statuses = [s for s, w in STATUS_WEIGHTS for _ in range(w)]
    for i in range(n):
        svc = random.choices(SERVICES, weights=SERVICE_WEIGHTS)[0]
        service_day = date.today() - timedelta(days=random.randint(0, 180))
        booked_on = service_day - timedelta(days=random.randint(0, 6))
        reg = "MH12 %s %04d" % ("".join(random.choices("ABCDEFGH", k=2)), random.randint(1, 9999))
        cur.execute(
            "INSERT INTO bookings (name, phone, bike_model, reg_no, service_id,"
            " price_charged, service_date, notes, status, created_at)"
            " VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            ("Demo %d" % (i + 1), "9%09d" % random.randint(0, 999999999),
             random.choice(BIKES), reg, svc["id"], svc["price"], service_day, "",
             random.choice(statuses), booked_on))
    db.commit()
    cur.close()
    db.close()
    print("Added %d demo bookings." % n)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 300)
