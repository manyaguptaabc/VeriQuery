-- ============================================
-- VeriQuery: Business Analytics
-- Database: PostgreSQL
-- Dataset: Brazilian E-Commerce (Olist)
-- ============================================


-- 1. Overall Business KPIs

SELECT
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    COUNT(DISTINCT c.customer_unique_id) AS unique_customers,
    ROUND(SUM(i.price + i.freight_value)::numeric, 2) AS total_revenue_brl,
    ROUND(
        SUM(i.price + i.freight_value)::numeric
        / COUNT(DISTINCT o.order_id),
        2
    ) AS average_order_value_brl

FROM analytics.orders_clean o
JOIN analytics.order_items_clean i
    ON o.order_id = i.order_id
JOIN analytics.customers_clean c
    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered';


-- 2. Top 10 Product Categories by Revenue

SELECT
    COALESCE(
        ct.product_category_name_english,
        p.product_category_name,
        'Unknown'
    ) AS category,
    ROUND(SUM(oi.price)::numeric, 2) AS product_revenue,
    COUNT(DISTINCT oi.order_id) AS total_orders

FROM analytics.order_items_clean oi
JOIN analytics.orders_clean o
    ON oi.order_id = o.order_id
JOIN analytics.products_clean p
    ON oi.product_id = p.product_id
LEFT JOIN analytics.category_translation_clean ct
    ON p.product_category_name = ct.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY 1
ORDER BY product_revenue DESC
LIMIT 10;


-- 3. Monthly Product Revenue

SELECT
    DATE_TRUNC('month', o.order_purchase_timestamp)::date
        AS sales_month,
    ROUND(SUM(oi.price)::numeric, 2) AS monthly_revenue,
    COUNT(DISTINCT o.order_id) AS total_orders

FROM analytics.orders_clean o
JOIN analytics.order_items_clean oi
    ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
  AND o.order_purchase_timestamp IS NOT NULL
GROUP BY 1
ORDER BY 1;


-- 4. Top 5 Months by Product Revenue

SELECT
    DATE_TRUNC('month', o.order_purchase_timestamp)::date
        AS sales_month,
    ROUND(SUM(oi.price)::numeric, 2) AS monthly_revenue,
    COUNT(DISTINCT o.order_id) AS total_orders

FROM analytics.orders_clean o
JOIN analytics.order_items_clean oi
    ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
  AND o.order_purchase_timestamp IS NOT NULL
GROUP BY 1
ORDER BY monthly_revenue DESC
LIMIT 5;


-- 5. One-Time vs Repeat Customers

SELECT
    CASE
        WHEN order_count = 1 THEN 'One-time Customer'
        ELSE 'Repeat Customer'
    END AS customer_type,
    COUNT(*) AS total_customers

FROM (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS order_count
    FROM analytics.orders_clean o
    JOIN analytics.customers_clean c
        ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
) customer_orders

GROUP BY customer_type
ORDER BY total_customers DESC;


-- 6. RFM Customer Segment Analysis

SELECT
    "Segment",
    COUNT(*) AS total_customers,
    ROUND(AVG("Recency")::numeric, 2) AS avg_recency_days,
    ROUND(AVG("Frequency")::numeric, 2) AS avg_frequency,
    ROUND(AVG("Monetary")::numeric, 2) AS avg_monetary_value

FROM analytics.customer_segments_clean
GROUP BY "Segment"
ORDER BY avg_monetary_value DESC;


-- 7. Total Revenue by Customer Segment

SELECT
    "Segment",
    COUNT(*) AS total_customers,
    ROUND(SUM("Monetary")::numeric, 2) AS total_segment_revenue,
    ROUND(AVG("Monetary")::numeric, 2) AS avg_customer_spending

FROM analytics.customer_segments_clean
GROUP BY "Segment"
ORDER BY total_segment_revenue DESC;


-- 8. Revenue Contribution Percentage by Segment

SELECT
    "Segment",
    ROUND(SUM("Monetary")::numeric, 2) AS segment_revenue,
    ROUND(
        (
            100.0 * SUM("Monetary")
            / SUM(SUM("Monetary")) OVER ()
        )::numeric,
        2
    ) AS revenue_percentage

FROM analytics.customer_segments_clean
GROUP BY "Segment"
ORDER BY revenue_percentage DESC;


-- 9. Customer Purchase Frequency Distribution

SELECT
    "Frequency" AS number_of_orders,
    COUNT(*) AS total_customers

FROM analytics.customer_segments_clean
GROUP BY "Frequency"
ORDER BY "Frequency";


-- 10. One-Time vs Repeat Customer Percentage

SELECT
    CASE
        WHEN "Frequency" = 1 THEN 'One-Time Customers'
        ELSE 'Repeat Customers'
    END AS customer_type,
    COUNT(*) AS total_customers,
    ROUND(
        (
            COUNT(*) * 100.0
            / SUM(COUNT(*)) OVER ()
        )::numeric,
        2
    ) AS customer_percentage

FROM analytics.customer_segments_clean

GROUP BY
    CASE
        WHEN "Frequency" = 1 THEN 'One-Time Customers'
        ELSE 'Repeat Customers'
    END

ORDER BY total_customers DESC;
