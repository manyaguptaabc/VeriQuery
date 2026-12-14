
"""SQL validation and security guardrails for VeriQuery."""

import sqlglot
from sqlglot import exp


ALLOWED_SCHEMA = "analytics"

ALLOWED_TABLES = {
    "orders_clean": {
        "order_id", "customer_id", "order_status",
        "order_purchase_timestamp", "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    },
    "order_items_clean": {
        "order_id", "order_item_id", "product_id",
        "seller_id", "shipping_limit_date", "price",
        "freight_value",
    },
    "order_payments_clean": {
        "order_id", "payment_sequential", "payment_type",
        "payment_installments", "payment_value",
    },
    "products_clean": {
        "product_id", "product_category_name",
        "product_name_lenght", "product_description_lenght",
        "product_photos_qty", "product_weight_g",
        "product_length_cm", "product_height_cm",
        "product_width_cm",
    },
    "sellers_clean": {
        "seller_id", "seller_zip_code_prefix",
        "seller_city", "seller_state",
    },
    "customers_clean": {
        "customer_id", "customer_unique_id",
        "customer_zip_code_prefix", "customer_city",
        "customer_state",
    },
    "order_reviews_clean": {
        "review_id", "order_id", "review_score",
        "review_comment_title", "review_comment_message",
        "review_creation_date", "review_answer_timestamp",
    },
    "category_translation_clean": {
        "product_category_name",
        "product_category_name_english",
    },
    "customer_segments_clean": {
        "customer_unique_id", "recency", "frequency",
        "monetary", "cluster", "segment",
    },
    "geolocation_clean": {
        "geolocation_zip_code_prefix", "geolocation_lat",
        "geolocation_lng", "geolocation_city",
        "geolocation_state",
    },
}

FORBIDDEN_FUNCTIONS = {
    "PG_SLEEP", "PG_READ_FILE", "PG_READ_BINARY_FILE",
    "PG_LS_DIR", "PG_STAT_FILE", "DBLINK",
    "DBLINK_EXEC", "LO_IMPORT", "LO_EXPORT",
}

ALLOWED_FUNCTIONS = {
    "COUNT", "SUM", "AVG", "MIN", "MAX",
    "ROUND", "ABS", "CEIL", "CEILING", "FLOOR",
    "LOWER", "UPPER", "LENGTH", "CHAR_LENGTH",
    "TRIM", "LTRIM", "RTRIM", "CONCAT",
    "COALESCE", "NULLIF", "CAST",
    "EXTRACT", "DATE_TRUNC", "DATE_PART",
    "CURRENT_DATE", "CURRENT_TIMESTAMP",
    "ROW_NUMBER", "RANK", "DENSE_RANK",
    "LAG", "LEAD", "FIRST_VALUE", "LAST_VALUE",
    "NTILE", "PERCENT_RANK", "CUME_DIST",
    "GREATEST", "LEAST",
}


def reject(message):
    raise ValueError(message)


def validate_sql(query: str) -> str:
    """Validate and safely limit a read-only analytics SELECT query."""

    if not isinstance(query, str) or not query.strip():
        reject("SQL query cannot be empty.")

    try:
        statements = sqlglot.parse(query, read="postgres")
    except Exception as exc:
        raise ValueError("Invalid SQL syntax.") from exc

    statements = [s for s in statements if s is not None]

    if len(statements) != 1:
        reject("Multiple SQL statements are not allowed.")

    tree = statements[0]

    if not isinstance(tree, exp.Select):
        reject("Only SELECT queries are allowed.")

    if tree.args.get("with_"):
        reject("CTE queries are not supported.")

    if tree.args.get("into"):
        reject("SELECT INTO is not allowed.")

    # Reject nested SELECT queries.
    for node in tree.walk():
        if isinstance(node, exp.Select) and node is not tree:
            reject("Subqueries are not supported.")

    # Validate authorized tables and aliases.
    aliases = {}
    referenced_tables = []

    for table in tree.find_all(exp.Table):
        name = table.name.lower()
        schema = (table.db or "").lower()
        catalog = (table.catalog or "").lower()

        if catalog:
            reject("Database-qualified tables are not allowed.")

        if schema != ALLOWED_SCHEMA:
            reject("Unauthorized schema.")

        if name not in ALLOWED_TABLES:
            reject("Unauthorized table.")

        alias = table.alias
        effective_alias = alias.lower() if alias else name

        if effective_alias in aliases:
            reject("Duplicate table alias.")

        aliases[effective_alias] = name
        referenced_tables.append(name)

    if not referenced_tables:
        reject("Query must reference an authorized table.")

    # Reject SELECT * and table_alias.* but allow COUNT(*).
    for projection in tree.expressions:
        if isinstance(projection, exp.Star):
            reject("SELECT * is not allowed.")

        if isinstance(projection, exp.Column):
            if isinstance(projection.this, exp.Star):
                reject("Qualified wildcard is not allowed.")

    # Permit selected aliases in ORDER BY.
    selected_aliases = {
        projection.alias.lower()
        for projection in tree.expressions
        if isinstance(projection, exp.Alias) and projection.alias
    }

    # Validate every referenced column.
    for column in tree.find_all(exp.Column):
        name = column.name.lower()
        qualifier = (column.table or "").lower()

        if isinstance(column.this, exp.Star):
            reject("Wildcard selection is not allowed.")

        if qualifier:
            if qualifier not in aliases:
                reject("Invalid table alias.")

            actual_table = aliases[qualifier]

            if name not in ALLOWED_TABLES[actual_table]:
                reject("Invalid column for referenced table.")

        else:
            if name in selected_aliases:
                continue

            matching_tables = [
                table_name
                for table_name in referenced_tables
                if name in ALLOWED_TABLES[table_name]
            ]

            if not matching_tables:
                reject("Invalid column.")

            if len(set(matching_tables)) > 1:
                reject("Ambiguous unqualified column.")


    # Validate SQL functions and conditional expressions.
    for function in tree.find_all(exp.Func):

        # CASE is a conditional expression, not a function.
        if isinstance(function, exp.Case):
            continue

        # Allow IF nodes only when they belong to a CASE expression.
        if isinstance(function, exp.If):
            if isinstance(function.parent, exp.Case):
                continue
            reject('SQL function not allowed.')

        function_name = function.sql_name().upper()

        if isinstance(function, exp.Anonymous):
            function_name = function.name.upper()

        if function_name in FORBIDDEN_FUNCTIONS:
            reject('SQL function not allowed.')

        if function_name not in ALLOWED_FUNCTIONS:
            reject('SQL function not allowed.')

        if function_name in {'ROW_NUMBER', 'RANK', 'DENSE_RANK'}:
            if not isinstance(function.parent, exp.Window):
                reject(
                    f'{function_name} must be used with an OVER clause.'
                )

    # Validate LIMIT.
    limit = tree.args.get("limit")

    if limit is None:
        tree.set(
            "limit",
            exp.Limit(expression=exp.Literal.number(100))
        )
    else:
        value = limit.expression

        if not isinstance(value, exp.Literal):
            reject("LIMIT must be a non-negative integer.")

        if value.is_string:
            reject("String LIMIT values are not allowed.")

        try:
            number = int(value.this)
        except (TypeError, ValueError):
            reject("LIMIT must be an integer.")

        if number < 0:
            reject("Negative LIMIT values are not allowed.")

        if number > 100:
            tree.set(
                "limit",
                exp.Limit(expression=exp.Literal.number(100))
            )

    return tree.sql(dialect="postgres")
