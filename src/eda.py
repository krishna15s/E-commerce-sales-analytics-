"""Answer business questions with charts (saved in reports/figures)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")          # save charts without opening windows
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
sales = pd.read_csv(ROOT / "data" / "processed" / "sales.csv")
done = sales[sales.order_status == "Delivered"]
sns.set_theme(style="whitegrid")

def save(name, title):
    plt.title(title)
    plt.tight_layout()
    plt.savefig(FIG / f"{name}.png", dpi=150)
    plt.close()

plt.figure(figsize=(12, 4))
done.groupby("month").total_sales.sum().plot(marker="o")
plt.ylabel("Sales (Rs)")
save("1_monthly_sales", "How are sales changing over time?")

for column, name, title in [
    ("category_name", "2_category_sales", "Which categories earn the most?"),
    ("product_name", "3_top_products", "Top 10 products by sales"),
    ("city", "4_city_sales", "Which cities buy the most?"),
    ("payment_method", "5_payment_sales", "How do customers pay?"),
    ("age_group", "6_age_sales", "Which age group spends the most?"),
]:
    top = done.groupby(column).total_sales.sum().nlargest(10)
    plt.figure(figsize=(9, 5))
    sns.barplot(x=top.values, y=top.index.astype(str))
    plt.xlabel("Sales (Rs)")
    plt.ylabel("")
    save(name, title)

margin = done.groupby("category_name")[["profit", "total_sales"]].sum()
margin = (margin.profit / margin.total_sales * 100).sort_values(ascending=False)
plt.figure(figsize=(9, 5))
sns.barplot(x=margin.values, y=margin.index)
plt.xlabel("Profit margin (%)")
plt.ylabel("")
save("7_category_margin", "Which categories are most profitable?")

by_discount = done.groupby("discount_pct")[["profit", "total_sales"]].sum()
plt.figure(figsize=(8, 4))
(by_discount.profit / by_discount.total_sales * 100).plot(kind="bar")
plt.ylabel("Profit margin (%)")
save("8_discount_margin", "What do discounts do to profit?")
print("8 charts saved in reports/figures")
