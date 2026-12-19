
from app.services.sql_executor import execute_sql


def test_execute_simple_select():
    result = execute_sql(
        "SELECT customer_id, name FROM customers LIMIT 5"
    )

    assert result["success"] is True
    assert result["row_count"] == 5
    assert "customer_id" in result["columns"]
    assert "name" in result["columns"]


def test_execute_join_query():
    result = execute_sql(
        """
        SELECT c.name, COUNT(o.order_id) AS total_orders
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY c.name
        LIMIT 5
        """
    )

    assert result["success"] is True
    assert result["row_count"] <= 5


def test_reject_delete_query():
    result = execute_sql(
        "DELETE FROM customers WHERE customer_id = 1"
    )

    assert result["success"] is False
    assert result["rows"] == []
    assert "SELECT" in result["message"]


def test_reject_unknown_table():
    result = execute_sql(
        "SELECT * FROM secret_table"
    )

    assert result["success"] is False
    assert result["rows"] == []
