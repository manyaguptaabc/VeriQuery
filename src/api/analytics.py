
from fastapi import APIRouter
from sqlalchemy import text

from src.database.connection import engine

router = APIRouter(
    prefix="/analytics",
    tags=["Business Analytics"]
)


@router.get("/overview")
def get_business_overview():

    query = text("""
        SELECT
            COUNT(DISTINCT o.order_id) AS delivered_orders,
            COUNT(DISTINCT c.customer_unique_id) AS unique_customers,
            ROUND(SUM(i.price + i.freight_value)::numeric, 2)
                AS total_revenue_brl,
            ROUND(
                (
                    SUM(i.price + i.freight_value)
                    / COUNT(DISTINCT o.order_id)
                )::numeric,
                2
            ) AS average_order_value_brl

        FROM analytics.orders_clean o

        JOIN analytics.order_items_clean i
            ON o.order_id = i.order_id

        JOIN analytics.customers_clean c
            ON o.customer_id = c.customer_id

        WHERE o.order_status = 'delivered';
    """)

    with engine.connect() as connection:
        result = connection.execute(query).mappings().first()

    return dict(result)


@router.get("/categories")
def get_top_categories():

    query = text("""
        SELECT
            COALESCE(
                ct.product_category_name_english,
                p.product_category_name,
                'Unknown'
            ) AS category,
            ROUND(SUM(i.price)::numeric, 2) AS revenue_brl

        FROM analytics.order_items_clean i

        JOIN analytics.orders_clean o
            ON i.order_id = o.order_id

        LEFT JOIN analytics.products_clean p
            ON i.product_id = p.product_id

        LEFT JOIN analytics.category_translation_clean ct
            ON p.product_category_name = ct.product_category_name

        WHERE o.order_status = 'delivered'

        GROUP BY 1
        ORDER BY revenue_brl DESC
        LIMIT 10;
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return [dict(row) for row in results]


@router.get("/monthly-revenue")
def get_monthly_revenue():

    query = text("""
        SELECT
            TO_CHAR(
                DATE_TRUNC('month', o.order_purchase_timestamp),
                'YYYY-MM'
            ) AS month,
            ROUND(SUM(i.price)::numeric, 2) AS revenue_brl,
            COUNT(DISTINCT o.order_id) AS total_orders

        FROM analytics.orders_clean o

        JOIN analytics.order_items_clean i
            ON o.order_id = i.order_id

        WHERE o.order_status = 'delivered'
          AND o.order_purchase_timestamp IS NOT NULL

        GROUP BY DATE_TRUNC('month', o.order_purchase_timestamp)
        ORDER BY DATE_TRUNC('month', o.order_purchase_timestamp);
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return [dict(row) for row in results]


@router.get("/customer-segments")
def get_customer_segments():

    query = text("""
        SELECT
            "Segment" AS segment,
            COUNT(*) AS total_customers,
            ROUND(AVG("Recency")::numeric, 2) AS average_recency_days,
            ROUND(AVG("Frequency")::numeric, 2) AS average_frequency,
            ROUND(AVG("Monetary")::numeric, 2) AS average_monetary_brl

        FROM analytics.customer_segments_clean

        GROUP BY "Segment"
        ORDER BY total_customers DESC;
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return [dict(row) for row in results]


@router.get("/segment-revenue")
def get_segment_revenue():

    query = text("""
        SELECT
            cs."Segment" AS segment,
            ROUND(SUM(i.price + i.freight_value)::numeric, 2)
                AS revenue_brl,
            COUNT(DISTINCT o.order_id) AS total_orders

        FROM analytics.customer_segments_clean cs

        JOIN analytics.customers_clean c
            ON cs.customer_unique_id = c.customer_unique_id

        JOIN analytics.orders_clean o
            ON c.customer_id = o.customer_id

        JOIN analytics.order_items_clean i
            ON o.order_id = i.order_id

        WHERE o.order_status = 'delivered'

        GROUP BY cs."Segment"
        ORDER BY revenue_brl DESC;
    """)

    with engine.begin() as connection:
        connection.execute(
            text("SET LOCAL max_parallel_workers_per_gather = 0")
        )
        results = connection.execute(query).mappings().all()

    return [dict(row) for row in results]
