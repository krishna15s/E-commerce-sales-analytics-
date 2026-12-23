"""Generate a synthetic (but realistic) Indian e-commerce dataset.

Run from the project root:  python src/generate_data.py
The fixed random seed means you get the same data on every run
(with the same NumPy version).
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
OUT = Path(__file__).resolve().parents[1] / "data" / "raw"
OUT.mkdir(parents=True, exist_ok=True)

N_CUSTOMERS, N_ORDERS = 2000, 8000
START, END = pd.Timestamp("2024-01-01"), pd.Timestamp("2026-11-30")

# ---------- 1. Categories and products ----------
# category: (price low, price high, margin, popularity, product names)
CATALOG = {
    "Electronics": (499, 24999, 0.18, 0.16, ["Bluetooth Earbuds", "Smart Watch", "Power Bank", "Wireless Mouse", "Speaker"]),
    "Fashion": (299, 3999, 0.42, 0.24, ["Cotton T-Shirt", "Denim Jeans", "Kurta", "Running Shoes", "Saree"]),
    "Home & Kitchen": (199, 7999, 0.30, 0.17, ["Mixer Grinder", "Bedsheet Set", "Water Bottle", "Cookware Set", "Table Lamp"]),
    "Beauty": (99, 1999, 0.45, 0.13, ["Face Wash", "Sunscreen", "Hair Oil", "Lipstick", "Perfume"]),
    "Books": (149, 999, 0.22, 0.09, ["Python Guide", "Novel", "Exam Prep Book", "Biography", "Comic Set"]),
    "Sports": (249, 5999, 0.33, 0.08, ["Yoga Mat", "Cricket Bat", "Dumbbell Set", "Football", "Badminton Racket"]),
    "Grocery": (79, 1499, 0.12, 0.09, ["Basmati Rice", "Dry Fruits Pack", "Green Tea", "Honey", "Spice Box"]),
    "Toys": (199, 2999, 0.35, 0.04, ["Building Blocks", "Board Game", "Remote Car", "Puzzle", "Soft Toy"]),
}
BRANDS = ["Aarav", "Nova", "Zenith", "Indus"]

categories, products = [], []
for cid, (cat, (low, high, margin, _, names)) in enumerate(CATALOG.items(), start=1):
    categories.append((cid, cat))
    for name in names:
        for brand in BRANDS:
            price = int(np.exp(rng.uniform(np.log(low), np.log(high))))
            cost = round(price * (1 - margin * rng.uniform(0.8, 1.2)), 2)
            products.append((len(products) + 1, f"{brand} {name}", cid, price, cost))

categories = pd.DataFrame(categories, columns=["category_id", "category_name"])
products = pd.DataFrame(products, columns=["product_id", "product_name", "category_id", "price", "cost_price"])

# ---------- 2. Customers ----------
CITIES = {  # city: (state, share of customers)
    "Mumbai": ("Maharashtra", .15), "Pune": ("Maharashtra", .11), "Nagpur": ("Maharashtra", .05),
    "Nanded": ("Maharashtra", .03), "Bengaluru": ("Karnataka", .17), "Hyderabad": ("Telangana", .12),
    "Delhi": ("Delhi", .16), "Chennai": ("Tamil Nadu", .09), "Kolkata": ("West Bengal", .07),
    "Ahmedabad": ("Gujarat", .05),
}
FIRST = {
    "Male": ["Aarav", "Rohit", "Amit", "Sagar", "Vikram", "Arjun", "Imran", "Karan", "Nikhil", "Suresh", "Rahul", "Joseph"],
    "Female": ["Priya", "Sneha", "Anjali", "Pooja", "Neha", "Ayesha", "Divya", "Kavya", "Shruti", "Meera", "Riya", "Mary"],
}
LAST = ["Sharma", "Patil", "Deshmukh", "Reddy", "Iyer", "Khan", "Das", "Patel", "Nair", "Gupta", "Joshi", "Singh", "Fernandes", "Kulkarni"]

gender = rng.choice(["Male", "Female"], N_CUSTOMERS, p=[0.54, 0.46])
city = rng.choice(list(CITIES), N_CUSTOMERS, p=[v[1] for v in CITIES.values()])
customers = pd.DataFrame({
    "customer_id": np.arange(1, N_CUSTOMERS + 1),
    "customer_name": [f"{rng.choice(FIRST[g])} {rng.choice(LAST)}" for g in gender],
    "gender": gender,
    "age": np.clip(rng.normal(31, 9, N_CUSTOMERS), 18, 65).astype(int),
    "city": city,
    "state": [CITIES[c][0] for c in city],
})

# ---------- 3. Orders ----------
days = pd.date_range(START, END)
# Sales grow over time, with festive-season and weekend peaks
month_boost = days.month.map({1: 1.1, 8: 1.15, 10: 1.7, 11: 1.55, 12: 1.2}).fillna(1.0).to_numpy()
growth = np.linspace(1.0, 1.8, len(days))
weekend = np.where(days.dayofweek >= 5, 1.2, 1.0)
weight = month_boost * growth * weekend
order_dates = np.sort(rng.choice(days, N_ORDERS, p=weight / weight.sum()))

# Some customers buy far more often than others (useful for RFM analysis)
loyalty = rng.gamma(0.7, 1.0, N_CUSTOMERS)
cust_ids = rng.choice(customers.customer_id, N_ORDERS, p=loyalty / loyalty.sum())

orders = pd.DataFrame({
    "order_id": np.arange(100001, 100001 + N_ORDERS),
    "customer_id": cust_ids,
    "order_date": order_dates,
})

status = rng.choice(["Delivered", "Cancelled", "Returned"], N_ORDERS, p=[0.88, 0.07, 0.05]).astype(object)
age_days = (END - orders.order_date).dt.days.to_numpy()
open_order = status == "Delivered"
status[open_order & (age_days < 7)] = "Shipped"
status[open_order & (age_days < 2)] = "Processing"
orders["order_status"] = status

# Customers sign up before their first order
first_order = orders.groupby("customer_id").order_date.min()
signup = customers.customer_id.map(first_order).fillna(END)
customers["signup_date"] = signup - pd.to_timedelta(rng.integers(0, 180, N_CUSTOMERS), unit="D")

# ---------- 4. Order details ----------
popularity = np.repeat([v[3] / 20 for v in CATALOG.values()], 20)
popularity = popularity * rng.lognormal(0, 0.6, len(products))
popularity /= popularity.sum()

lines = []
for order_id, date in zip(orders.order_id, orders.order_date):
    n_items = rng.choice([1, 2, 3, 4], p=[0.50, 0.28, 0.15, 0.07])
    for pid in rng.choice(products.product_id, n_items, replace=False, p=popularity):
        festive = date.month in (10, 11)
        discount = rng.choice([0, 5, 10, 15, 20, 30],
                              p=[.10, .10, .20, .25, .20, .15] if festive else [.35, .20, .20, .12, .09, .04])
        lines.append((order_id, pid, rng.choice([1, 2, 3, 4], p=[.68, .20, .08, .04]), discount))

details = pd.DataFrame(lines, columns=["order_id", "product_id", "quantity", "discount_pct"])
details.insert(0, "order_detail_id", np.arange(1, len(details) + 1))
details = details.merge(products[["product_id", "price", "cost_price"]], on="product_id", how="left")
details = details.rename(columns={"price": "unit_price"})
gross = details.unit_price * details.quantity
details["discount_amount"] = (gross * details.discount_pct / 100).round(2)
details["total_sales"] = (gross - details.discount_amount).round(2)
details["profit"] = (details.total_sales - details.cost_price * details.quantity).round(2)
details = details.drop(columns="cost_price")

# Shipping is free above Rs 999; the business still pays it on smaller orders
order_value = orders.order_id.map(details.groupby("order_id").total_sales.sum())
orders["shipping_cost"] = np.where(order_value >= 999, 0, rng.choice([40, 60, 80], N_ORDERS))

# ---------- 5. Payments ----------
method = rng.choice(["UPI", "Credit Card", "Debit Card", "Cash on Delivery", "Net Banking"],
                    N_ORDERS, p=[.45, .18, .14, .18, .05])
pay_status = np.select(
    [orders.order_status == "Returned",
     (orders.order_status == "Cancelled") & (method == "Cash on Delivery"),
     orders.order_status == "Cancelled",
     (method == "Cash on Delivery") & (orders.order_status != "Delivered")],
    ["Refunded", "Not Collected", "Refunded", "Pending"],
    default="Paid")
payments = pd.DataFrame({
    "payment_id": np.arange(500001, 500001 + N_ORDERS),
    "order_id": orders.order_id,
    "payment_method": method,
    "payment_status": pay_status,
    "amount": (order_value + orders.shipping_cost).round(2),  # customer pays shipping
})

# ---------- 6. Small, deliberate data-quality problems (to clean in Pandas) ----------
customers["age"] = customers["age"].astype("Int64")
customers.loc[rng.choice(N_CUSTOMERS, 60, replace=False), "age"] = pd.NA
messy = rng.choice(N_CUSTOMERS, 80, replace=False)
customers.loc[messy[:40], "city"] = customers.loc[messy[:40], "city"].str.upper()
customers.loc[messy[40:], "city"] = customers.loc[messy[40:], "city"] + " "

for name, df in {"categories": categories, "products": products, "customers": customers,
                 "orders": orders, "order_details": details, "payments": payments}.items():
    df.to_csv(OUT / f"{name}.csv", index=False, date_format="%Y-%m-%d")
    print(f"{name:14s} {len(df):>6,} rows")
