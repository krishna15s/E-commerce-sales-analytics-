"""Customer segmentation: RFM analysis + K-Means clustering."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed"
sales = pd.read_csv(OUT / "sales.csv", parse_dates=["order_date"])
done = sales[sales.order_status == "Delivered"]
today = done.order_date.max() + pd.Timedelta(days=1)

# Recency = days since last order, Frequency = orders, Monetary = money spent
rfm = done.groupby("customer_id").agg(
    recency=("order_date", lambda d: (today - d.max()).days),
    frequency=("order_id", "nunique"),
    monetary=("total_sales", "sum"))

X = StandardScaler().fit_transform(np.log1p(rfm))
rfm["cluster"] = KMeans(n_clusters=4, n_init=10, random_state=42).fit_predict(X)

# Name clusters from best to worst by average spend
order = rfm.groupby("cluster").monetary.mean().sort_values(ascending=False).index
names = dict(zip(order, ["Champions", "Loyal", "Occasional", "Low value"]))
rfm["segment"] = rfm.pop("cluster").map(names)
rfm.to_csv(OUT / "customer_segments.csv")
print(rfm.groupby("segment")[["recency", "frequency", "monetary"]].mean().round(1))
