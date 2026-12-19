from app.services.sql_generator import generate_sql


def test_generate_customer_spending_sql():

    result = generate_sql(
        "Show me the top 5 customers by total spending"
    )

    assert result.sql_query
    assert "SELECT" in result.sql_query.upper()
    assert "customers" in result.sql_query.lower()
    assert "orders" in result.sql_query.lower()
    assert result.explanation