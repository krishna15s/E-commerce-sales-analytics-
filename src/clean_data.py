"""Clean the raw CSVs and build one flat table for analysis."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)
read = lambda name, **kw: pd.read_csv(RAW / f"{name}.csv", **kw)

customers = read("customers", parse_dates=["signup_date"])
# Fix messy text: "PUNE" and "Pune " both become "Pune"
customers["city"] = customers["city"].str.strip().str.title()
# Fill missing ages with the median (not affected by extreme values)
customers["age"] = customers["age"].fillna(customers["age"].median()).astype(int)
customers.to_csv(OUT / "customers_clean.csv", index=False)

sales = (read("order_details")
         .merge(read("orders", parse_dates=["order_date"]), on="order_id")
         .merge(customers, on="customer_id")
         .merge(read("products")[["product_id", "product_name", "category_id"]], on="product_id")
         .merge(read("categories"), on="category_id")
         .merge(read("payments")[["order_id", "payment_method"]], on="order_id"))
sales["month"] = sales["order_date"].dt.strftime("%Y-%m")
sales["age_group"] = pd.cut(sales["age"], [17, 25, 35, 45, 65], labels=["18-25", "26-35", "36-45", "46-65"])
sales.to_csv(OUT / "sales.csv", index=False)
print(f"Cleaned data saved: {len(sales):,} rows")
