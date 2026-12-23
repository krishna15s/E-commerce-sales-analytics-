# Power BI dashboard (build it yourself, on Windows)
1. Run `python run_all.py`.
2. Get data > Text/CSV > `data/processed/sales.csv` > Transform Data: set `order_date` to Date > Close & Apply.
3. Add these measures (New measure), one at a time:

       Sales = CALCULATE(SUM(sales[total_sales]), sales[order_status] = "Delivered")
       Profit = CALCULATE(SUM(sales[profit]), sales[order_status] = "Delivered")
       Orders = CALCULATE(DISTINCTCOUNT(sales[order_id]), sales[order_status] = "Delivered")
       Margin % = DIVIDE([Profit], [Sales])
       AOV = DIVIDE([Sales], [Orders])

   Format `Margin %` as a percentage.
4. Visuals: cards for the five measures; line chart (month, Sales); bar chart (category_name, Sales);
   map or bar (city, Sales); donut (payment_method, Orders); table (product_name, Sales, Margin %).
5. Add slicers for category_name, city and order_date.
6. Save as `powerbi/dashboard.pbix` and add a screenshot to the README.
