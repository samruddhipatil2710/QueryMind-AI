
from app.services.sql_validator import validate_sql


def test_valid_select_query():
    result = validate_sql(
        "SELECT name FROM customers"
    )
    assert result["is_valid"] is True
    assert "LIMIT" in result["validated_sql"].upper()


def test_valid_join_query():
    result = validate_sql(
        """
        SELECT c.name, SUM(o.total_amount) AS spending
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY c.name
        """
    )
    assert result["is_valid"] is True


def test_reject_delete_query():
    result = validate_sql(
        "DELETE FROM customers"
    )
    assert result["is_valid"] is False


def test_reject_update_query():
    result = validate_sql(
        "UPDATE customers SET city = 'Pune'"
    )
    assert result["is_valid"] is False


def test_reject_multiple_statements():
    result = validate_sql(
        "SELECT * FROM customers; DELETE FROM customers"
    )
    assert result["is_valid"] is False


def test_reject_unknown_table():
    result = validate_sql(
        "SELECT * FROM employee"
    )
    assert result["is_valid"] is False


def test_reject_empty_query():
    result = validate_sql("")
    assert result["is_valid"] is False


def test_existing_limit_preserved():
    result = validate_sql(
        "SELECT * FROM products LIMIT 5"
    )
    assert result["is_valid"] is True
    assert "LIMIT 5" in result["validated_sql"].upper()



def test_limit_cannot_exceed_maximum():
    result = validate_sql(
        "SELECT * FROM customers LIMIT 50000"
    )
    assert result["is_valid"] is True
    assert "LIMIT 1000" in result["validated_sql"].upper()


def test_reject_pg_sleep():
    result = validate_sql(
        "SELECT pg_sleep(10)"
    )
    assert result["is_valid"] is False


def test_reject_system_table():
    result = validate_sql(
        "SELECT * FROM pg_catalog.pg_tables"
    )
    assert result["is_valid"] is False


def test_reject_schema_qualified_table():
    result = validate_sql(
        "SELECT * FROM public.customers"
    )
    assert result["is_valid"] is False


def test_reject_select_into():
    result = validate_sql(
        "SELECT name INTO new_customers FROM customers"
    )
    assert result["is_valid"] is False


def test_reject_row_locking():
    result = validate_sql(
        "SELECT * FROM customers FOR UPDATE"
    )
    assert result["is_valid"] is False


def test_reject_union():
    result = validate_sql(
        "SELECT name FROM customers UNION SELECT product_name FROM products"
    )
    assert result["is_valid"] is False


def test_allow_safe_cte():
    result = validate_sql(
        """
        WITH customer_orders AS (
            SELECT customer_id, COUNT(*) AS total_orders
            FROM orders
            GROUP BY customer_id
        )
        SELECT * FROM customer_orders
        """
    )
    assert result["is_valid"] is True
