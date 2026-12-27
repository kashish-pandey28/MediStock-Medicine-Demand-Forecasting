"""MediStock analysis and demand forecasting pipeline."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "outputs"
CHARTS = OUT / "charts"
OUT.mkdir(exist_ok=True)
CHARTS.mkdir(exist_ok=True)

def add_features(frame):
    x = frame.copy()
    x["dayofweek"] = x["date"].dt.dayofweek
    x["month"] = x["date"].dt.month
    x["dayofyear"] = x["date"].dt.dayofyear
    x["dayofmonth"] = x["date"].dt.day
    x["lag_1"] = x["units_sold"].shift(1)
    x["lag_7"] = x["units_sold"].shift(7)
    x["lag_14"] = x["units_sold"].shift(14)
    x["rolling_mean_7"] = x["units_sold"].shift(1).rolling(7).mean()
    x["rolling_mean_28"] = x["units_sold"].shift(1).rolling(28).mean()
    return x

def rmse(y_true, y_pred):
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))

def main():
    sales = pd.read_csv(DATA/"daily_medicine_sales.csv", parse_dates=["date"])
    inventory = pd.read_csv(DATA/"daily_inventory_snapshot.csv", parse_dates=["date"])
    master = pd.read_csv(DATA/"medicine_master.csv")
    sales = sales.drop_duplicates(["date","medicine_id"]).sort_values(["medicine_id","date"])
    sales["units_sold"] = sales["units_sold"].clip(lower=0).fillna(0).astype(int)
    sales["sales_value_inr"] = sales["units_sold"] * sales["unit_price_inr"]

    # Summary outputs
    monthly = (sales.assign(month=sales.date.dt.to_period("M").astype(str))
               .groupby(["month","medicine_id","medicine_name","category"], as_index=False)
               .agg(units_sold=("units_sold","sum"), sales_value_inr=("sales_value_inr","sum")))
    monthly.to_csv(OUT/"monthly_demand.csv", index=False)
    category = sales.groupby("category", as_index=False).agg(
        total_units_sold=("units_sold","sum"), total_sales_value_inr=("sales_value_inr","sum"),
        average_daily_units=("units_sold","mean"))
    category.to_csv(OUT/"category_summary.csv", index=False)

    forecasts, metrics = [], []
    for mid, group in sales.groupby("medicine_id"):
        g = group.sort_values("date").reset_index(drop=True)
        feat = add_features(g).dropna().reset_index(drop=True)
        feature_cols = ["dayofweek","month","dayofyear","dayofmonth","lag_1","lag_7","lag_14","rolling_mean_7","rolling_mean_28"]
        if len(feat) < 100:
            continue
        split_date = feat["date"].max() - pd.Timedelta(days=59)
        train, test = feat[feat.date < split_date], feat[feat.date >= split_date]
        model = RandomForestRegressor(n_estimators=180, max_depth=10, min_samples_leaf=2, random_state=42, n_jobs=-1)
        model.fit(train[feature_cols], train["units_sold"])
        pred = np.maximum(0, model.predict(test[feature_cols]))
        baseline = test["lag_7"].to_numpy()
        metrics.append({"medicine_id":mid, "model":"RandomForestRegressor",
                        "MAE":mean_absolute_error(test.units_sold,pred),"RMSE":rmse(test.units_sold,pred),
                        "baseline_MAE":mean_absolute_error(test.units_sold,baseline)})
        # Refit on all available feature rows and recursively forecast 30 days.
        model.fit(feat[feature_cols], feat["units_sold"])
        history = g[["date","units_sold"]].copy()
        last_date = history.date.max()
        for step in range(1,31):
            next_date = last_date + pd.Timedelta(days=step)
            vals = history.units_sold.to_numpy()
            row = pd.DataFrame([{
                "dayofweek":next_date.dayofweek, "month":next_date.month,
                "dayofyear":next_date.dayofyear, "dayofmonth":next_date.day,
                "lag_1":vals[-1], "lag_7":vals[-7], "lag_14":vals[-14],
                "rolling_mean_7":np.mean(vals[-7:]), "rolling_mean_28":np.mean(vals[-28:])
            }])
            estimate = max(0, float(model.predict(row[feature_cols])[0]))
            forecasts.append({"date":next_date.date(),"medicine_id":mid,"forecast_units":round(estimate,2)})
            history.loc[len(history)] = [next_date, estimate]
    forecast = pd.DataFrame(forecasts)
    forecast.to_csv(OUT/"medicine_forecast_30d.csv", index=False)
    metric_df = pd.DataFrame(metrics)
    metric_df.to_csv(OUT/"model_metrics.csv", index=False)

    # Current stock from latest snapshot and inventory decision-support calculations.
    latest = inventory.sort_values("date").groupby("medicine_id").tail(1)
    avg = sales.groupby("medicine_id", as_index=False).agg(avg_daily_demand=("units_sold","mean"), demand_std=("units_sold","std"))
    reorder = master.merge(latest[["medicine_id","closing_stock_units"]],on="medicine_id",how="left").merge(avg,on="medicine_id",how="left")
    reorder["safety_stock_units"] = np.ceil(1.65 * reorder["demand_std"].fillna(0) * np.sqrt(reorder["lead_time_days"]))
    reorder["lead_time_demand_units"] = np.ceil(reorder["avg_daily_demand"] * reorder["lead_time_days"])
    reorder["reorder_point_units"] = reorder["lead_time_demand_units"] + reorder["safety_stock_units"]
    reorder["suggested_reorder_units"] = np.maximum(0, np.ceil(
        reorder["avg_daily_demand"] * 30 + reorder["safety_stock_units"] - reorder["closing_stock_units"]))
    reorder["stock_status"] = np.where(reorder["closing_stock_units"] <= reorder["reorder_point_units"],"REORDER","SUFFICIENT")
    reorder.to_csv(OUT/"reorder_recommendations.csv",index=False)

    # Charts
    daily_total = sales.groupby("date",as_index=False).units_sold.sum()
    plt.figure(figsize=(12,5))
    plt.plot(daily_total.date,daily_total.units_sold)
    plt.title("Daily Medicine Demand — All Products"); plt.xlabel("Date"); plt.ylabel("Units Sold")
    plt.tight_layout(); plt.savefig(CHARTS/"daily_demand_trend.png",dpi=150); plt.close()
    top = sales.groupby("medicine_name").units_sold.sum().sort_values(ascending=False).head(10).sort_values()
    plt.figure(figsize=(9,6)); top.plot(kind="barh")
    plt.title("Top 10 Medicines by Units Sold"); plt.xlabel("Units Sold")
    plt.tight_layout(); plt.savefig(CHARTS/"top_medicines.png",dpi=150); plt.close()

    print("Analysis complete. Review outputs/ for CSVs and charts.")
    if not metric_df.empty:
        print(metric_df[["MAE","RMSE","baseline_MAE"]].mean().round(2).to_string())

if __name__ == "__main__":
    main()
