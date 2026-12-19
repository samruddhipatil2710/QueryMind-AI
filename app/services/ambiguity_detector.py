
def detect_ambiguity(analysis: dict) -> dict:
    """
    Detect questions that require clarification
    before SQL generation.
    """

    question = analysis["normalized_question"]
    intent = analysis["intent"]
    metric = analysis["metric"]

    # Ambiguous customer ranking
    if (
        intent == "ranking"
        and "customer" in question
        and metric is None
    ):
        return {
            "needs_clarification": True,
            "clarification_question": (
                "What do you mean by the best customers?"
            ),
            "clarification_options": [
                "Customers with the highest total spending",
                "Customers with the most orders",
                "Customers who purchase most frequently"
            ]
        }

    # Ambiguous product ranking
    if (
        intent == "ranking"
        and "product" in question
        and metric is None
    ):
        return {
            "needs_clarification": True,
            "clarification_question": (
                "How should I identify the best products?"
            ),
            "clarification_options": [
                "Products generating the highest revenue",
                "Products with the highest quantity sold",
                "Products with the highest order count"
            ]
        }

    # Unknown intent
    if intent == "unknown":
        return {
            "needs_clarification": True,
            "clarification_question": (
                "Could you clarify what information "
                "you want to retrieve?"
            ),
            "clarification_options": [
                "Customer information",
                "Product information",
                "Order information",
                "Sales information"
            ]
        }

    return {
        "needs_clarification": False,
        "clarification_question": None,
        "clarification_options": []
    }
