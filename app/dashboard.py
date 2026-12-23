"""Interactive dashboard:  streamlit run app/dashboard.py"""
from pathlib import Path
import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parents[1] / "data" / "processed"
st.set_page_config(page_title="E-Commerce Sales Analytics", layout="wide")
st.title("E-Commerce Sales Analytics")
st.caption("Synthetic data, for portfolio purposes")

if not (DATA / "forecast.csv").exists():
    st.error("Run `python run_all.py` first.")
    st.stop()

sales = pd.read_csv(DATA / "sales.csv")
sales = sales[sales.order_status == "Delivered"]
cities = st.sidebar.multiselect("City", sorted(sales.city.unique()))
cats = st.sidebar.multiselect("Category", sorted(sales.category_name.unique()))
if cities:
    sales = sales[sales.city.isin(cities)]
if cats:
    sales = sales[sales.category_name.isin(cats)]
if sales.empty:
    st.warning("No data for this selection.")
    st.stop()

revenue, profit, orders = sales.total_sales.sum(), sales.profit.sum(), sales.order_id.nunique()
a, b, c, d = st.columns(4)
a.metric("Sales", f"Rs {revenue:,.0f}")
b.metric("Profit", f"Rs {profit:,.0f}")
c.metric("Orders", f"{orders:,}")
d.metric("Average order value", f"Rs {revenue / orders:,.0f}")

st.subheader("Monthly sales")
st.line_chart(sales.groupby("month").total_sales.sum())
left, right = st.columns(2)
left.subheader("Sales by category")
left.bar_chart(sales.groupby("category_name").total_sales.sum())
right.subheader("Top 10 products")
right.dataframe(sales.groupby("product_name")[["total_sales", "profit"]].sum()
                .nlargest(10, "total_sales").round(0))

st.subheader("Sales forecast (all cities and categories)")
st.bar_chart(pd.read_csv(DATA / "forecast.csv").set_index("month"))
st.dataframe(pd.read_csv(DATA / "model_scores.csv"), hide_index=True)

st.subheader("Customer segments (all data)")
seg = pd.read_csv(DATA / "customer_segments.csv")
st.dataframe(seg.groupby("segment")[["recency", "frequency", "monetary"]].mean().round(1))
