"""Forecast monthly sales. Models must beat a simple baseline to be useful."""
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error

ROOT = Path(__file__).resolve().parents[1]
OUT, MODELS = ROOT / "data" / "processed", ROOT / "models"
MODELS.mkdir(exist_ok=True)
sales = pd.read_csv(OUT / "sales.csv", parse_dates=["order_date"])
done = sales[sales.order_status == "Delivered"]
monthly = done.groupby(done.order_date.dt.to_period("M")).total_sales.sum()

def features(months):
    """Time trend + one column per calendar month (captures festive seasons)."""
    X = pd.DataFrame({"trend": [(m.year - 2024) * 12 + m.month for m in months]})
    for i in range(1, 13):
        X[f"month_{i}"] = [int(m.month == i) for m in months]
    return X

# Time series: train on the past, test on the last 6 months (never shuffle)
X, y = features(monthly.index), monthly.values
X_train, X_test, y_train, y_test = X[:-6], X[-6:], y[:-6], y[-6:]
models = {"Ridge regression": Ridge(alpha=0.5),
          "Random forest": RandomForestRegressor(n_estimators=300, random_state=42)}
preds = {"Baseline (same month last year)": y[-18:-12]}
for name, model in models.items():
    preds[name] = model.fit(X_train, y_train).predict(X_test)

scores = pd.DataFrame([{"model": n,
                        "MAE": mean_absolute_error(y_test, p),
                        "MAPE_%": mean_absolute_percentage_error(y_test, p) * 100}
                       for n, p in preds.items()]).round(1)
scores.to_csv(OUT / "model_scores.csv", index=False)
print(scores.to_string(index=False))

best = scores.sort_values("MAE").model.iloc[0]
future = pd.period_range(monthly.index[-1] + 1, periods=6, freq="M")
if best in models:
    model = models[best].fit(X, y)          # retrain on all data
    forecast = model.predict(features(future))
    joblib.dump(model, MODELS / "sales_model.pkl")
else:
    forecast = y[-12:-6]                    # baseline won
pd.DataFrame({"month": future.astype(str), "forecast_sales": np.round(forecast, 0)}
             ).to_csv(OUT / "forecast.csv", index=False)
print("Best model:", best)
