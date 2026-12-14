import pytest

from src.guardrails.sql_validator import validate_sql


def test_valid_select_query():
    result = validate_sql(
        "SELECT order_id, order_status FROM analytics.orders_clean"
    )
    assert "LIMIT 100" in result


def test_valid_table_alias():
    result = validate_sql(
        "SELECT o.order_id FROM analytics.orders_clean AS o"
    )
    assert "LIMIT 100" in result


def test_valid_join_query():
    result = validate_sql(
        "SELECT o.order_id, i.product_id "
        "FROM analytics.orders_clean AS o "
        "JOIN analytics.order_items_clean AS i "
        "ON o.order_id = i.order_id"
    )
    assert "LIMIT 100" in result


def test_valid_count_function():
    result = validate_sql(
        "SELECT COUNT(*) FROM analytics.orders_clean"
    )
    assert "COUNT" in result.upper()


def test_existing_limit_is_preserved():
    result = validate_sql(
        "SELECT order_id FROM analytics.orders_clean LIMIT 10"
    )
    assert "LIMIT 10" in result


@pytest.mark.parametrize("query", [
    "DELETE FROM analytics.orders_clean",
    "UPDATE analytics.orders_clean SET order_status = 'test'",
    "INSERT INTO analytics.orders_clean (order_id) VALUES ('123')",
    "DROP TABLE analytics.orders_clean",
])
def test_rejects_unsafe_operations(query):
    with pytest.raises(ValueError):
        validate_sql(query)


def test_rejects_unauthorized_table():
    with pytest.raises(ValueError):
        validate_sql("SELECT * FROM analytics.employee_salary")


def test_rejects_unauthorized_schema():
    with pytest.raises(ValueError):
        validate_sql("SELECT * FROM public.orders_clean")


def test_rejects_invalid_column():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT fake_column FROM analytics.orders_clean"
        )


def test_rejects_invalid_column_with_alias():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT o.fake_column FROM analytics.orders_clean AS o"
        )


def test_rejects_invalid_table_alias():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT x.order_id FROM analytics.orders_clean AS o"
        )


def test_rejects_pg_sleep():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT pg_sleep(10) FROM analytics.orders_clean"
        )


def test_rejects_multiple_statements():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT * FROM analytics.orders_clean; "
            "DROP TABLE analytics.orders_clean"
        )


def test_rejects_empty_query():
    with pytest.raises(ValueError):
        validate_sql("")


def test_rejects_non_select_query():
    with pytest.raises(ValueError):
        validate_sql("CREATE TABLE test_table (id INT)")

@pytest.mark.parametrize("query", [
    "WITH recent AS (SELECT order_id FROM analytics.orders_clean) SELECT order_id FROM recent",
    "SELECT * FROM (SELECT order_id FROM analytics.orders_clean) AS recent",
    "SELECT order_id INTO new_table FROM analytics.orders_clean",
    "SELECT * FROM pg_catalog.pg_tables",
    "SELECT pg_sleep(5) FROM analytics.orders_clean",
])
def test_rejects_unsupported_or_unsafe_queries(query):
    with pytest.raises(ValueError):
        validate_sql(query)


def test_rejects_ambiguous_unqualified_join_column():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT order_id "
            "FROM analytics.orders_clean o "
            "JOIN analytics.order_items_clean i "
            "ON o.order_id = i.order_id"
        )


def test_caps_limit_at_100():
    result = validate_sql(
        "SELECT order_id FROM analytics.orders_clean LIMIT 500"
    )
    assert "LIMIT 100" in result


def test_rejects_select_all_wildcard():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT * FROM analytics.orders_clean"
        )


def test_rejects_column_from_unreferenced_table():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT customer_city FROM analytics.orders_clean"
        )


def test_rejects_duplicate_table_aliases():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT o.order_id "
            "FROM analytics.orders_clean AS o "
            "JOIN analytics.order_items_clean AS o "
            "ON o.order_id = o.order_id"
        )


def test_rejects_column_using_wrong_table_alias():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT o.customer_city "
            "FROM analytics.orders_clean AS o "
            "JOIN analytics.customers_clean AS c "
            "ON o.customer_id = c.customer_id"
        )


def test_rejects_qualified_wildcard():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT o.* "
            "FROM analytics.orders_clean AS o"
        )


def test_rejects_non_select_copy_command():
    with pytest.raises(ValueError):
        validate_sql(
            "COPY analytics.orders_clean TO '/tmp/orders.csv'"
        )


def test_rejects_multiple_sql_statements():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT order_id FROM analytics.orders_clean; "
            "DELETE FROM analytics.orders_clean"
        )


def test_caps_limit_at_100():
    result = validate_sql(
        "SELECT order_id "
        "FROM analytics.orders_clean "
        "LIMIT 500"
    )

    assert "LIMIT 100" in result.upper()


def test_adds_limit_when_missing():
    result = validate_sql(
        "SELECT order_id FROM analytics.orders_clean"
    )

    assert "LIMIT 100" in result.upper()


def test_rejects_negative_limit():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT order_id "
            "FROM analytics.orders_clean "
            "LIMIT -5"
        )


def test_rejects_decimal_limit():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT order_id "
            "FROM analytics.orders_clean "
            "LIMIT 5.5"
        )


def test_rejects_string_limit():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT order_id "
            "FROM analytics.orders_clean "
            "LIMIT '10'"
        )


def test_allows_zero_limit():
    result = validate_sql(
        "SELECT order_id "
        "FROM analytics.orders_clean "
        "LIMIT 0"
    )

    assert "LIMIT 0" in result.upper()


def test_rejects_different_schema():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT order_id FROM public.orders_clean"
        )


def test_rejects_database_qualified_table():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT order_id "
            "FROM otherdb.analytics.orders_clean"
        )


def test_rejects_pg_read_file():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT pg_read_file('/etc/passwd') "
            "FROM analytics.orders_clean"
        )


def test_rejects_pg_ls_dir():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT pg_ls_dir('/') "
            "FROM analytics.orders_clean"
        )


def test_rejects_pg_read_binary_file():
    with pytest.raises(ValueError):
        validate_sql(
            "SELECT pg_read_binary_file('/etc/passwd') "
            "FROM analytics.orders_clean"
        )

def test_rejects_original_table_name_when_alias_is_used():
    with pytest.raises(ValueError, match="Invalid table alias"):
        validate_sql(
            "SELECT orders_clean.order_id "
            "FROM analytics.orders_clean AS o"
        )


def test_accepts_case_when_text_result():
    sql = """
        SELECT CASE
            WHEN order_status = 'delivered' THEN 'Completed'
            ELSE 'Pending'
        END AS order_category
        FROM analytics.orders_clean
    """
    result = validate_sql(sql)
    assert "CASE" in result.upper()
    assert "LIMIT 100" in result.upper()


def test_accepts_case_when_numeric_result():
    sql = """
        SELECT CASE
            WHEN order_status = 'delivered' THEN 1
            ELSE 0
        END AS delivered_flag
        FROM analytics.orders_clean
    """
    result = validate_sql(sql)
    assert "CASE" in result.upper()
    assert "LIMIT 100" in result.upper()


def test_rejects_standalone_if_function():
    with pytest.raises(ValueError, match="SQL function not allowed"):
        validate_sql(
            "SELECT IF(order_status = 'delivered', 1, 0) "
            "FROM analytics.orders_clean"
        )


def test_accepts_row_number_window_function():
    sql = """
        SELECT order_id,
               ROW_NUMBER() OVER (
                   ORDER BY order_purchase_timestamp
               ) AS row_num
        FROM analytics.orders_clean
    """
    result = validate_sql(sql)
    assert "ROW_NUMBER" in result.upper()


def test_accepts_rank_window_function():
    sql = """
        SELECT order_id,
               RANK() OVER (
                   ORDER BY order_purchase_timestamp
               ) AS order_rank
        FROM analytics.orders_clean
    """
    result = validate_sql(sql)
    assert "RANK()" in result.upper()


def test_accepts_count_over_window_function():
    sql = """
        SELECT order_id,
               COUNT(*) OVER () AS total_orders
        FROM analytics.orders_clean
    """
    result = validate_sql(sql)
    assert "COUNT(*) OVER" in result.upper()


def test_rejects_row_number_without_over_clause():
    with pytest.raises(ValueError, match="must be used with an OVER"):
        validate_sql(
            "SELECT ROW_NUMBER() FROM analytics.orders_clean"
        )


def test_rejects_rank_without_over_clause():
    with pytest.raises(ValueError, match="must be used with an OVER"):
        validate_sql(
            "SELECT RANK() FROM analytics.orders_clean"
        )
