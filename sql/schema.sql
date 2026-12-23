DROP DATABASE IF EXISTS ecommerce;
CREATE DATABASE ecommerce;
USE ecommerce;

CREATE TABLE categories (category_id INT PRIMARY KEY, category_name VARCHAR(50));
CREATE TABLE products (product_id INT PRIMARY KEY, product_name VARCHAR(100), category_id INT,
  price DECIMAL(10,2), cost_price DECIMAL(10,2),
  FOREIGN KEY (category_id) REFERENCES categories(category_id));
CREATE TABLE customers (customer_id INT PRIMARY KEY, customer_name VARCHAR(100), gender VARCHAR(10),
  age INT, city VARCHAR(50), state VARCHAR(50), signup_date DATE);
CREATE TABLE orders (order_id INT PRIMARY KEY, customer_id INT, order_date DATE,
  order_status VARCHAR(20), shipping_cost DECIMAL(8,2),
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id));
CREATE TABLE order_details (order_detail_id INT PRIMARY KEY, order_id INT, product_id INT,
  quantity INT, discount_pct INT, unit_price DECIMAL(10,2), discount_amount DECIMAL(10,2),
  total_sales DECIMAL(12,2), profit DECIMAL(12,2),
  FOREIGN KEY (order_id) REFERENCES orders(order_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id));
CREATE TABLE payments (payment_id INT PRIMARY KEY, order_id INT, payment_method VARCHAR(30),
  payment_status VARCHAR(20), amount DECIMAL(12,2),
  FOREIGN KEY (order_id) REFERENCES orders(order_id));
