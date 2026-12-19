
from app.services.clarification_manager import (
    clarification_sessions,
    create_clarification_session,
    resolve_clarification
)


def setup_function():
    """Clear sessions before each test."""
    clarification_sessions.clear()


def test_create_session():
    session_id = create_clarification_session(
        original_question="Show me the best customers",
        clarification_question="What do you mean by best customers?",
        options=[
            "Customers with the highest total spending"
        ]
    )

    assert session_id in clarification_sessions
    assert clarification_sessions[session_id]["status"] == "pending"


def test_resolve_valid_answer():
    session_id = create_clarification_session(
        original_question="Show me the best customers",
        clarification_question="What do you mean by best customers?",
        options=[
            "Customers with the highest total spending"
        ]
    )

    result = resolve_clarification(
        session_id,
        "Customers with the highest total spending"
    )

    assert result["success"] is True
    assert result["resolved"] is True
    assert result["metric"] == "revenue"
    assert result["final_question"] is not None


def test_invalid_answer():
    session_id = create_clarification_session(
        original_question="Show me the best customers",
        clarification_question="What do you mean by best customers?",
        options=[
            "Customers with the highest total spending"
        ]
    )

    result = resolve_clarification(
        session_id,
        "Something else"
    )

    assert result["success"] is False
    assert result["resolved"] is False
    assert "options" in result


def test_unknown_session():
    result = resolve_clarification(
        "invalid-session",
        "Customers with the highest total spending"
    )

    assert result["success"] is False
    assert result["resolved"] is False


def test_session_cannot_be_resolved_twice():
    session_id = create_clarification_session(
        original_question="Show me the best customers",
        clarification_question="What do you mean by best customers?",
        options=[
            "Customers with the highest total spending"
        ]
    )

    first_result = resolve_clarification(
        session_id,
        "Customers with the highest total spending"
    )

    second_result = resolve_clarification(
        session_id,
        "Customers with the highest total spending"
    )

    assert first_result["success"] is True
    assert second_result["success"] is False
