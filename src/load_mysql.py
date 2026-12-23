"""Load data into MySQL. Run sql/schema.sql first.
Set your password first:  set MYSQL_PASSWORD=...   (Windows CMD)
                          $env:MYSQL_PASSWORD="..."  (PowerShell)
                          export MYSQL_PASSWORD=...  (macOS/Linux)
"""
import os
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

ROOT = Path(__file__).resolve().parents[1]
engine = create_engine(URL.create(
    "mysql+mysqlconnector", username=os.getenv("MYSQL_USER", "root"),
    password=os.getenv("MYSQL_PASSWORD", ""), host=os.getenv("MYSQL_HOST", "localhost"),
    database="ecommerce"))

# Parent tables first, because of foreign keys
for table in ["categories", "products", "customers", "orders", "order_details", "payments"]:
    path = ROOT / "data" / "raw" / f"{table}.csv"
    if table == "customers":
        path = ROOT / "data" / "processed" / "customers_clean.csv"
    pd.read_csv(path).to_sql(table, engine, if_exists="append", index=False)
    print("Loaded", table)
