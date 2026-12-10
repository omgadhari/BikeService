-- Machine Love Garage: MySQL schema (MySQL 8.0+)
-- Run once:  mysql -u root -p < sql/schema.sql

CREATE DATABASE IF NOT EXISTS bike_service
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bike_service;

-- ---------- tables ----------
CREATE TABLE IF NOT EXISTS services (
  id            VARCHAR(20)  PRIMARY KEY,
  name          VARCHAR(100) NOT NULL,
  price         INT          NOT NULL,
  duration      VARCHAR(30)  NOT NULL,
  description   VARCHAR(400) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS bookings (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  name           VARCHAR(100) NOT NULL,
  phone          CHAR(10)     NOT NULL,
  bike_model     VARCHAR(100) NOT NULL,
  reg_no         VARCHAR(20),
  service_id     VARCHAR(20)  NOT NULL,
  price_charged  INT          NOT NULL,          -- price at the time of booking
  service_date   DATE         NOT NULL,
  notes          TEXT,
  status         ENUM('Pending','In progress','Ready','Delivered','Cancelled')
                 NOT NULL DEFAULT 'Pending',
  created_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
                 ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_phone (phone),
  INDEX idx_service_date (service_date),
  CONSTRAINT fk_booking_service FOREIGN KEY (service_id) REFERENCES services(id)
) ENGINE=InnoDB;

-- ---------- Power BI reporting views ----------
-- One row per booking, with service details. Main fact table for Power BI.
CREATE OR REPLACE VIEW vw_bookings AS
SELECT
  b.id                              AS booking_id,
  b.created_at                      AS booked_on,
  DATE(b.created_at)                AS booked_date,
  b.service_date,
  b.status,
  b.name                            AS customer_name,
  b.phone                           AS customer_phone,
  b.bike_model,
  b.reg_no,
  s.id                              AS service_id,
  s.name                            AS service_name,
  b.price_charged,
  CASE WHEN b.status = 'Delivered' THEN b.price_charged ELSE 0 END AS revenue,
  DATEDIFF(b.service_date, DATE(b.created_at)) AS days_booked_ahead
FROM bookings b
JOIN services s ON s.id = b.service_id;

-- Daily summary (useful for trend lines).
CREATE OR REPLACE VIEW vw_daily_summary AS
SELECT
  service_date,
  COUNT(*)                                          AS bookings,
  SUM(status = 'Delivered')                         AS delivered,
  SUM(status = 'Cancelled')                         AS cancelled,
  SUM(CASE WHEN status = 'Delivered' THEN price_charged ELSE 0 END) AS revenue
FROM bookings
GROUP BY service_date;

-- Revenue and volume by service.
CREATE OR REPLACE VIEW vw_service_summary AS
SELECT
  s.id                                              AS service_id,
  s.name                                            AS service_name,
  COUNT(b.id)                                       AS bookings,
  COALESCE(SUM(b.status = 'Delivered'), 0)          AS delivered,
  COALESCE(SUM(CASE WHEN b.status = 'Delivered' THEN b.price_charged END), 0) AS revenue
FROM services s
LEFT JOIN bookings b ON b.service_id = s.id
GROUP BY s.id, s.name;
