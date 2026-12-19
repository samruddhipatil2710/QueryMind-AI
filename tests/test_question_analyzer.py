
from app.services.question_analyzer import analyze_question
from app.services.ambiguity_detector import detect_ambiguity


def test_clear_question():
    result = analyze_question("Show total sales by city")

    assert result["intent"] == "aggregation"
    assert result["metric"] == "revenue"
    assert result["group_by"] == "city"


def test_ambiguous_customer_question():
    result = analyze_question("Show me the best customers")
    ambiguity = detect_ambiguity(result)

    assert ambiguity["needs_clarification"] is True
    assert len(ambiguity["clarification_options"]) == 3


def test_product_ambiguity():
    result = analyze_question("Show the best products")
    ambiguity = detect_ambiguity(result)

    assert ambiguity["needs_clarification"] is True


def test_customer_ranking_by_spending():
    result = analyze_question(
        "Show top customers by total spending"
    )
    ambiguity = detect_ambiguity(result)

    assert result["intent"] == "ranking"
    assert result["metric"] == "revenue"
    assert ambiguity["needs_clarification"] is False
