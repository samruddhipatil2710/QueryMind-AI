
from types import SimpleNamespace

from app.services import sql_generator


def test_generate_customer_spending_sql(monkeypatch):

    # Mock the schema retrieval
    monkeypatch.setattr(
        sql_generator,
        "format_schema_for_llm",
        lambda: "customers and orders database schema"
    )

    # Mock Gemini response
    mock_response = SimpleNamespace(
        text=(
            '{"sql_query": "SELECT customers.customer_id, '
            'SUM(orders.total_amount) AS total_spending '
            'FROM customers JOIN orders '
            'ON customers.customer_id = orders.customer_id '
            'GROUP BY customers.customer_id '
            'ORDER BY total_spending DESC LIMIT 5", '
            '"explanation": "Find top 5 customers by total spending."}'
        )
    )

    # Mock Gemini client
    class MockModels:

        def generate_content(self, **kwargs):
            return mock_response

    class MockClient:

        def __init__(self):
            self.models = MockModels()
            self.closed = False

        def close(self):
            self.closed = True

    mock_client = MockClient()

    monkeypatch.setattr(
        sql_generator.genai,
        "Client",
        lambda **kwargs: mock_client
    )

    # Execute the actual SQL generator function
    result = sql_generator.generate_sql(
        "Show me the top 5 customers by total spending"
    )

    assert result.sql_query
    assert "SELECT" in result.sql_query.upper()
    assert "customers" in result.sql_query.lower()
    assert "orders" in result.sql_query.lower()
    assert result.explanation
    assert mock_client.closed is True
