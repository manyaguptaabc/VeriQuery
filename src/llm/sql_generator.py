
from src.llm.gemini_client import generate_response


def generate_sql(user_question: str) -> str:
    """
    Convert a business question into a PostgreSQL SELECT query
    using Gemini.
    """

    if not user_question or not user_question.strip():
        raise ValueError("User question cannot be empty.")

    prompt = f"""
You are a PostgreSQL expert working with the VeriQuery database.

Convert the user's business question into exactly one PostgreSQL SELECT query.

Available schema: analytics

Available tables and columns:

1. orders_clean:
order_id, customer_id, order_status, order_purchase_timestamp,
order_approved_at, order_delivered_carrier_date,
order_delivered_customer_date, order_estimated_delivery_date

2. order_items_clean:
order_id, order_item_id, product_id, seller_id,
shipping_limit_date, price, freight_value

3. customers_clean:
customer_id, customer_unique_id, customer_zip_code_prefix,
customer_city, customer_state

4. products_clean:
product_id, product_category_name, product_name_lenght,
product_description_lenght, product_photos_qty,
product_weight_g, product_length_cm, product_height_cm,
product_width_cm

5. category_translation_clean:
product_category_name, product_category_name_english

6. customer_segments_clean:
customer_unique_id, Recency, Frequency, Monetary, Cluster, Segment

7. order_payments_clean:
order_id, payment_sequential, payment_type,
payment_installments, payment_value

8. order_reviews_clean:
review_id, order_id, review_score,
review_comment_title, review_comment_message,
review_creation_date, review_answer_timestamp

9. sellers_clean:
seller_id, seller_zip_code_prefix, seller_city, seller_state

10. geolocation_clean:
geolocation_zip_code_prefix, geolocation_lat, geolocation_lng,
geolocation_city, geolocation_state

Rules:
- Generate exactly one SELECT query.
- Use only the listed analytics tables and columns.
- Prefix every table with analytics.
- Do not use SELECT *.
- Do not use CTEs or nested subqueries.
- Use explicit table aliases for columns in joins.
- Use only approved SQL functions.
- Never generate INSERT, UPDATE, DELETE, DROP, ALTER,
  CREATE, TRUNCATE, or other modification statements.
- Never access system tables or database metadata.
- For revenue calculations, use delivered orders
  (orders_clean.order_status = 'delivered').
- Add LIMIT 100 to queries returning individual records.
- Return only SQL, without Markdown or explanations.

User question: {user_question}
"""

    sql = generate_response(prompt)

    if not sql or not sql.strip():
        raise ValueError("Gemini returned an empty SQL query.")

    sql = sql.strip()

    # Remove Markdown code fences if Gemini adds them.
    if sql.startswith("```") and sql.endswith("```"):
        lines = sql.splitlines()
        sql = "\n".join(lines[1:-1]).strip()

    if not sql:
        raise ValueError("Gemini returned an empty SQL query.")

    return sql
