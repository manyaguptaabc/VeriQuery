-- ============================================
-- VeriQuery: Data Exploration
-- Database: PostgreSQL
-- Dataset: Brazilian E-Commerce (Olist)
-- ============================================

-- 1. Check total number of orders
SELECT COUNT(*) AS total_orders
FROM raw.orders;


-- 2. Check order status distribution
SELECT
    order_status,
    COUNT(*) AS total_orders
FROM raw.orders
GROUP BY order_status
ORDER BY total_orders DESC;


-- 3. Check missing purchase dates
SELECT
    COUNT(*) AS total_orders,
    COUNT(order_purchase_timestamp) AS valid_purchase_dates,
    COUNT(*) - COUNT(order_purchase_timestamp) AS missing_purchase_dates
FROM raw.orders;


-- 4. Check payment records
SELECT
    COUNT(*) AS total_payment_records,
    COUNT(DISTINCT order_id) AS unique_orders,
    ROUND(SUM(payment_value)::numeric, 2) AS total_payment_value
FROM raw.order_payments;


-- 5. Check total customers
SELECT
    COUNT(*) AS total_customer_records,
    COUNT(DISTINCT customer_unique_id) AS unique_customers
FROM raw.customers;
