"""Create an Excel summary report with live margin formulas."""
from pathlib import Path
import pandas as pd
from openpyxl.styles import Font

ROOT = Path(__file__).resolve().parents[1]
sales = pd.read_csv(ROOT / "data" / "processed" / "sales.csv")
done = sales[sales.order_status == "Delivered"]
path = ROOT / "excel" / "sales_report.xlsx"
path.parent.mkdir(exist_ok=True)

with pd.ExcelWriter(path, engine="openpyxl") as writer:
    for sheet, column in [("Monthly", "month"), ("Category", "category_name"),
                          ("City", "city"), ("Product", "product_name")]:
        table = done.groupby(column)[["total_sales", "profit"]].sum().round(2).reset_index()
        table.to_excel(writer, sheet_name=sheet, index=False)
        ws = writer.sheets[sheet]
        ws["D1"] = "margin"
        for row in range(2, len(table) + 2):
            ws[f"D{row}"] = f"=IF(B{row}=0,0,C{row}/B{row})"
            ws[f"D{row}"].number_format = "0.0%"
            ws[f"B{row}"].number_format = ws[f"C{row}"].number_format = "#,##0"
        for cell in ws[1]:
            cell.font = Font(bold=True)
        for letter, width in zip("ABCD", (30, 16, 16, 10)):
            ws.column_dimensions[letter].width = width
        ws.freeze_panes = "A2"
print("Excel report saved: excel/sales_report.xlsx")
