-- EventSpace legacy booking database (Access/SQL Server upsized, 2014). Export provided by the customer 2026-10-12.
CREATE TABLE tbl_bookings (
  bk_id        INT PRIMARY KEY,
  venue_code   VARCHAR(10),      -- e.g. RVS = Riverside Hall
  room         VARCHAR(50),      -- free text room name
  cust_name    VARCHAR(100),     -- "Last, First"
  cust_email   VARCHAR(100),
  cust_phone   VARCHAR(30),
  bk_date      VARCHAR(10),      -- first day, DD/MM/YY
  num_days     INT,
  guests       INT,
  status       CHAR(1),
  dep_paid     CHAR(1),          -- Y / N
  total_amt    VARCHAR(12),      -- pounds, e.g. "1250.00"
  created      VARCHAR(19),      -- "DD/MM/YYYY HH:MM:SS", local time
  notes        TEXT
);
