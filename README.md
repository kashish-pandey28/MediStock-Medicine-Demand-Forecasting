# MediStock — Medicine Demand Forecasting & Smart Inventory Analytics

A portfolio-ready end-to-end healthcare supply-chain analytics project. It forecasts medicine demand and converts forecasts into practical inventory signals: estimated stockout risk, reorder quantity, and expiry monitoring.

> **Important data note:** The included dataset is fully synthetic and generated for demonstration/portfolio use. It is not real patient, pharmacy, hospital, or supplier data. Do not use the forecasts or reorder suggestions for real clinical or procurement decisions.

## Business problem
Pharmacies and healthcare distributors need to balance availability with inventory cost. Under-stocking can interrupt supply; over-stocking can tie up cash and increase expiry waste. MediStock demonstrates how historical daily sales and inventory data can support demand planning.

## What is included
- `data/daily_medicine_sales.csv` — daily units sold and sales value for 15 medicines (2024-01-01 to 2026-06-30).
- `data/daily_inventory_snapshot.csv` — daily closing stock snapshots and illustrative expiry dates.
- `data/medicine_master.csv` — medicine categories, prices, supplier and lead-time reference data.
- `src/generate_data.py` — regenerate the synthetic dataset.
- `src/run_analysis.py` — cleaning, EDA summaries, 30-day demand forecasts, reorder recommendations and evaluation.
- `sql/schema.sql` and `sql/analysis_queries.sql` — MySQL schema and example business queries.
- `outputs/` — generated analysis files after running the pipeline.

## Tech stack
Python, pandas, NumPy, scikit-learn, matplotlib, MySQL, Power BI.

## Quick start
1. Create and activate a Python virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the analysis:
   ```bash
   python src/run_analysis.py
   ```
4. Open `outputs/` for:
   - `monthly_demand.csv`
   - `category_summary.csv`
   - `medicine_forecast_30d.csv`
   - `reorder_recommendations.csv`
   - `model_metrics.csv`
   - charts in `outputs/charts/`

## Forecasting approach
The pipeline builds a separate supervised regression model for each medicine using calendar features and lag/rolling demand features. It uses a chronological holdout (last 60 days) rather than a random split to reduce time leakage. A `RandomForestRegressor` is compared with a simple seasonal-naive baseline. Metrics include MAE and RMSE. The next 30 days are forecast iteratively using the latest available lag features.

This is a demonstration baseline, not a production-grade forecasting system. Real deployment would require validated real data, stock movement records, purchase orders, supplier constraints, batch-level expiry, and robust monitoring.

## Power BI dashboard
Import these output/data files into Power BI:
- `data/medicine_master.csv`
- `data/daily_medicine_sales.csv`
- `data/daily_inventory_snapshot.csv`
- `outputs/medicine_forecast_30d.csv`
- `outputs/reorder_recommendations.csv`

Suggested report pages:
1. **Executive Overview:** total units sold, sales value, medicine count, low-stock medicines.
2. **Demand Trends:** daily/monthly demand, category mix, top medicines.
3. **Forecast:** historical demand vs 30-day forecast by medicine.
4. **Inventory & Reorder:** current stock, lead-time demand, safety stock, suggested reorder.
5. **Supplier Analysis:** demand and lead time by supplier.

Create relationships:
- `medicine_master[medicine_id]` 1:* `daily_medicine_sales[medicine_id]`
- `medicine_master[medicine_id]` 1:* `daily_inventory_snapshot[medicine_id]`
- `medicine_master[medicine_id]` 1:* `medicine_forecast_30d[medicine_id]`
- `medicine_master[medicine_id]` 1:* `reorder_recommendations[medicine_id]`

## Example business questions
- Which medicines have the highest average daily demand?
- Which categories show seasonal demand patterns?
- Which items have stock below lead-time demand plus safety stock?
- What is the suggested replenishment quantity?
- How does forecast error vary by medicine?

## Limitations and responsible use
- Data is synthetic; patterns are illustrative and not evidence about actual medicine consumption.
- Expiry dates are illustrative and not batch-level inventory records.
- Stock snapshots are simulated and should not be treated as a physically reconciled ledger.
- Forecasts are decision-support examples only. Validate on representative operational data before any real-world use.
- This project does not provide medical advice, prescribe medicines, or recommend treatment.

## Repository structure
```text
MediStock_Project/
├── data/
├── outputs/
├── sql/
├── src/
├── README.md
└── requirements.txt
```

## Author
Add your name, LinkedIn profile, and contact details here.
