"""Generate reproducible synthetic MediStock demonstration data."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
rng = np.random.default_rng(42)
dates = pd.date_range("2024-01-01", "2026-06-30", freq="D")
medicines = [
("MED001","Paracetamol 500mg","Pain Relief",5.0,420,"ABC Pharma",4),
("MED002","Cetirizine 10mg","Allergy",3.5,180,"HealthFirst",5),
("MED003","Amoxicillin 500mg","Antibiotic",12.0,150,"ABC Pharma",7),
("MED004","ORS Sachet","Rehydration",18.0,260,"CareMed",3),
("MED005","Pantoprazole 40mg","Gastrointestinal",8.0,210,"HealthFirst",5),
("MED006","Azithromycin 500mg","Antibiotic",22.0,100,"CareMed",8),
("MED007","Vitamin C 500mg","Vitamins",4.0,300,"Wellness Ltd",6),
("MED008","Cough Syrup 100ml","Respiratory",35.0,140,"Wellness Ltd",5),
("MED009","Ibuprofen 400mg","Pain Relief",6.0,190,"ABC Pharma",4),
("MED010","Metformin 500mg","Diabetes",2.5,500,"HealthFirst",6),
("MED011","Amlodipine 5mg","Cardiovascular",3.0,350,"CareMed",7),
("MED012","Loratadine 10mg","Allergy",4.5,160,"Wellness Ltd",5),
("MED013","Omeprazole 20mg","Gastrointestinal",5.5,220,"ABC Pharma",4),
("MED014","Salbutamol Inhaler","Respiratory",85.0,90,"CareMed",9),
("MED015","Multivitamin Tablets","Vitamins",9.0,240,"Wellness Ltd",6),
]
sales_rows, stock_rows = [], []
for mid, name, category, price, reference_stock, supplier, lead in medicines:
    stock = reference_stock
    for day in dates:
        trend = 1 + (day - dates[0]).days / len(dates) * 0.12
        annual = 1 + 0.22 * np.sin(2 * np.pi * (day.dayofyear - 30) / 365.25)
        seasonal = 1.0
        if category == "Respiratory" and day.month in [6, 7, 8, 12, 1]:
            seasonal += 0.35
        if category == "Allergy" and day.month in [2, 3, 4]:
            seasonal += 0.25
        weekend = 0.88 if day.dayofweek >= 5 else 1.0
        sold = max(0, int(round(reference_stock * 0.10 * trend * annual * seasonal * weekend * rng.normal(1, 0.18))))
        if rng.random() < 0.025:
            sold = int(round(sold * 1.6))
        sales_rows.append((day, mid, name, category, sold, price, round(sold * price, 2), supplier, lead))
        stock = max(0, stock - sold)
        if stock < reference_stock * 0.32 and rng.random() < 0.30:
            stock += int(reference_stock * rng.uniform(0.45, 0.85))
        expiry = pd.Timestamp(day.year + 1, int(rng.integers(1, 13)), 1) + pd.Timedelta(days=20)
        stock_rows.append((day, mid, stock, expiry.date()))
pd.DataFrame(sales_rows, columns=["date","medicine_id","medicine_name","category","units_sold","unit_price_inr","sales_value_inr","supplier","lead_time_days"]).to_csv(DATA/"daily_medicine_sales.csv", index=False)
pd.DataFrame(stock_rows, columns=["date","medicine_id","closing_stock_units","sample_expiry_date"]).to_csv(DATA/"daily_inventory_snapshot.csv", index=False)
pd.DataFrame(medicines, columns=["medicine_id","medicine_name","category","unit_price_inr","reference_stock_units","supplier","lead_time_days"]).to_csv(DATA/"medicine_master.csv", index=False)
print("Synthetic data regenerated in", DATA)
