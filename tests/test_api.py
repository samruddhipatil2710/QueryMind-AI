
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.main import app
from app.api import routes


client = TestClient(app)


def test_execute_ambiguous_question(monkeypatch):
    monkeypatch.setattr(
        routes,
        "analyze_question",
        lambda question: {"intent": "customer_ranking"}
    )

    monkeypatch.setattr(
        routes,
        "detect_ambiguity",
        lambda analysis: {
            "needs_clarification": True,
            "clarification_question": "What do you mean by best customers?",
            "clarification_options": [
                "Customers with the highest total spending",
                "Customers with the most orders",
                "Customers who purchase most frequently"
            ]
        }
    )

    monkeypatch.setattr(
        routes,
        "create_clarification_session",
        lambda **kwargs: "test-session-123"
    )

    response = client.post(
        "/api/v1/questions/execute",
        json={"question": "Show me the best customers"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["needs_clarification"] is True
    assert data["session_id"] == "test-session-123"
    assert len(data["clarification_options"]) == 3


def test_execute_clear_question(monkeypatch):
    monkeypatch.setattr(
        routes,
        "analyze_question",
        lambda question: {"intent": "customer_information"}
    )

    monkeypatch.setattr(
        routes,
        "detect_ambiguity",
        lambda analysis: {"needs_clarification": False}
    )

    monkeypatch.setattr(
        routes,
        "generate_sql",
        lambda question: SimpleNamespace(
            sql_query="SELECT * FROM customers LIMIT 10",
            explanation="Retrieve customers."
        )
    )

    monkeypatch.setattr(
        routes,
        "execute_sql",
        lambda sql: {
            "success": True,
            "validated_sql": "SELECT * FROM customers LIMIT 10",
            "message": "SQL query executed successfully.",
            "columns": ["customer_id", "name"],
            "rows": [
                {"customer_id": 1, "name": "Test Customer"}
            ],
            "row_count": 1,
            "truncated": False,
            "execution_time_ms": 12.5
        }
    )

    response = client.post(
        "/api/v1/questions/execute",
        json={"question": "Show me all customers"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["row_count"] == 1
    assert data["generated_sql"] is not None
    assert data["columns"] == ["customer_id", "name"]


def test_clarify_and_execute_question(monkeypatch):
    monkeypatch.setattr(
        routes,
        "resolve_clarification",
        lambda session_id, answer: {
            "success": True,
            "resolved": True,
            "message": "Clarification successfully resolved.",
            "original_question": "Show me the best customers",
            "final_question": "Show me the best customers ranked by total spending.",
            "metric": "revenue"
        }
    )

    monkeypatch.setattr(
        routes,
        "generate_sql",
        lambda question: SimpleNamespace(
            sql_query="SELECT * FROM customers LIMIT 10",
            explanation="Retrieve customers by spending."
        )
    )

    monkeypatch.setattr(
        routes,
        "execute_sql",
        lambda sql: {
            "success": True,
            "validated_sql": "SELECT * FROM customers LIMIT 10",
            "message": "SQL query executed successfully.",
            "columns": ["customer_id", "name"],
            "rows": [{"customer_id": 1, "name": "Test Customer"}],
            "row_count": 1,
            "truncated": False,
            "execution_time_ms": 15.0
        }
    )

    response = client.post(
        "/api/v1/questions/clarify",
        json={
            "session_id": "test-session-123",
            "answer": "Customers with the highest total spending"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["resolved"] is True
    assert data["metric"] == "revenue"
    assert data["row_count"] == 1
    assert data["generated_sql"] is not None


def test_clarify_invalid_answer(monkeypatch):
    monkeypatch.setattr(
        routes,
        "resolve_clarification",
        lambda session_id, answer: {
            "success": False,
            "resolved": False,
            "message": "Please select one of the available clarification options.",
            "options": ["Customers with the highest total spending"]
        }
    )

    response = client.post(
        "/api/v1/questions/clarify",
        json={
            "session_id": "test-session-123",
            "answer": "Something else"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["resolved"] is False
    assert data["success"] is False
    assert len(data["options"]) == 1
