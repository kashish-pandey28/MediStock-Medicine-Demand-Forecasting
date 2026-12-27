CREATE DATABASE IF NOT EXISTS medistock;
USE medistock;

CREATE TABLE medicine_master (
  medicine_id VARCHAR(10) PRIMARY KEY,
  medicine_name VARCHAR(120) NOT NULL,
  category VARCHAR(60),
  unit_price_inr DECIMAL(10,2),
  reference_stock_units INT,
  supplier VARCHAR(100),
  lead_time_days INT
);

CREATE TABLE daily_medicine_sales (
  sale_date DATE NOT NULL,
  medicine_id VARCHAR(10) NOT NULL,
  medicine_name VARCHAR(120),
  category VARCHAR(60),
  units_sold INT NOT NULL,
  unit_price_inr DECIMAL(10,2),
  sales_value_inr DECIMAL(12,2),
  supplier VARCHAR(100),
  lead_time_days INT,
  PRIMARY KEY (sale_date, medicine_id),
  FOREIGN KEY (medicine_id) REFERENCES medicine_master(medicine_id)
);

CREATE TABLE daily_inventory_snapshot (
  snapshot_date DATE NOT NULL,
  medicine_id VARCHAR(10) NOT NULL,
  closing_stock_units INT,
  sample_expiry_date DATE,
  PRIMARY KEY (snapshot_date, medicine_id),
  FOREIGN KEY (medicine_id) REFERENCES medicine_master(medicine_id)
);
