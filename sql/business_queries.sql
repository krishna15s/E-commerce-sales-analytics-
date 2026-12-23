USE ecommerce;

-- Q1. Total sales, profit and orders
SELECT ROUND(SUM(d.total_sales),2) AS sales, ROUND(SUM(d.profit),2) AS profit,
       COUNT(DISTINCT o.order_id) AS orders
FROM orders o JOIN order_details d USING (order_id)
WHERE o.order_status = 'Delivered';

-- Q2. Monthly sales and month-over-month growth (window function)
WITH m AS (
  SELECT DATE_FORMAT(o.order_date,'%Y-%m') AS order_month, SUM(d.total_sales) AS sales
  FROM orders o JOIN order_details d USING (order_id)
  WHERE o.order_status = 'Delivered' GROUP BY order_month)
SELECT order_month, sales,
       ROUND(100*(sales - LAG(sales) OVER (ORDER BY order_month))
             / LAG(sales) OVER (ORDER BY order_month), 1) AS growth_pct
FROM m ORDER BY order_month;

-- Q3. Top 3 products in each category
WITH r AS (
  SELECT c.category_name, p.product_name, SUM(d.total_sales) AS sales,
         RANK() OVER (PARTITION BY c.category_name ORDER BY SUM(d.total_sales) DESC) AS rnk
  FROM order_details d
  JOIN orders o USING (order_id) JOIN products p USING (product_id)
  JOIN categories c USING (category_id)
  WHERE o.order_status = 'Delivered'
  GROUP BY c.category_name, p.product_name)
SELECT * FROM r WHERE rnk <= 3 ORDER BY category_name, rnk;

-- Q4. Top 10 customers
SELECT c.customer_id, c.customer_name, SUM(d.total_sales) AS spent
FROM customers c JOIN orders o USING (customer_id) JOIN order_details d USING (order_id)
WHERE o.order_status = 'Delivered'
GROUP BY c.customer_id, c.customer_name ORDER BY spent DESC LIMIT 10;

-- Q5. Repeat customer rate
SELECT ROUND(100*AVG(n > 1),1) AS repeat_customer_pct
FROM (SELECT customer_id, COUNT(*) AS n FROM orders
      WHERE order_status = 'Delivered' GROUP BY customer_id) t;

-- Q6. Cancellation and return rate by payment method
SELECT p.payment_method,
       ROUND(100*AVG(o.order_status='Cancelled'),1) AS cancelled_pct,
       ROUND(100*AVG(o.order_status='Returned'),1) AS returned_pct
FROM orders o JOIN payments p USING (order_id)
GROUP BY p.payment_method;
