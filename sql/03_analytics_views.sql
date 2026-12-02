CREATE OR REPLACE VIEW analytics.category_translation_clean AS
 SELECT product_category_name,
    product_category_name_english
   FROM raw.category_translation;

CREATE OR REPLACE VIEW analytics.customer_segments_clean AS
 SELECT customer_unique_id,
    "Recency",
    "Frequency",
    "Monetary",
    "Cluster",
    "Segment"
   FROM raw.customer_segments;

CREATE OR REPLACE VIEW analytics.customers_clean AS
 SELECT customer_id,
    customer_unique_id,
    customer_zip_code_prefix,
    customer_city,
    customer_state
   FROM raw.customers;

CREATE OR REPLACE VIEW analytics.geolocation_clean AS
 SELECT geolocation_zip_code_prefix,
    geolocation_lat,
    geolocation_lng,
    geolocation_city,
    geolocation_state
   FROM raw.geolocation;

CREATE OR REPLACE VIEW analytics.order_items_clean AS
 SELECT order_id,
    order_item_id,
    product_id,
    seller_id,
    (NULLIF(shipping_limit_date, ''::text))::timestamp without time zone AS shipping_limit_date,
    price,
    freight_value
   FROM raw.order_items;

CREATE OR REPLACE VIEW analytics.order_payments_clean AS
 SELECT order_id,
    payment_sequential,
    payment_type,
    payment_installments,
    payment_value
   FROM raw.order_payments;

CREATE OR REPLACE VIEW analytics.order_reviews_clean AS
 SELECT review_id,
    order_id,
    review_score,
    review_comment_title,
    review_comment_message,
    (NULLIF(review_creation_date, ''::text))::timestamp without time zone AS review_creation_date,
    (NULLIF(review_answer_timestamp, ''::text))::timestamp without time zone AS review_answer_timestamp
   FROM raw.order_reviews;

CREATE OR REPLACE VIEW analytics.orders_clean AS
 SELECT order_id,
    customer_id,
    order_status,
    (NULLIF(order_purchase_timestamp, ''::text))::timestamp without time zone AS order_purchase_timestamp,
    (NULLIF(order_approved_at, ''::text))::timestamp without time zone AS order_approved_at,
    (NULLIF(order_delivered_carrier_date, ''::text))::timestamp without time zone AS order_delivered_carrier_date,
    (NULLIF(order_delivered_customer_date, ''::text))::timestamp without time zone AS order_delivered_customer_date,
    (NULLIF(order_estimated_delivery_date, ''::text))::timestamp without time zone AS order_estimated_delivery_date
   FROM raw.orders;

CREATE OR REPLACE VIEW analytics.products_clean AS
 SELECT product_id,
    product_category_name,
    product_name_lenght,
    product_description_lenght,
    product_photos_qty,
    product_weight_g,
    product_length_cm,
    product_height_cm,
    product_width_cm
   FROM raw.products;

CREATE OR REPLACE VIEW analytics.sellers_clean AS
 SELECT seller_id,
    seller_zip_code_prefix,
    seller_city,
    seller_state
   FROM raw.sellers;
