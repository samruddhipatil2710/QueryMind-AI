
import re


def normalize_question(question: str) -> str:
    """Normalize whitespace and casing."""
    return re.sub(r"\s+", " ", question.strip()).lower()


def detect_intent(question: str) -> str:
    """Identify the broad type of database request."""

    if any(word in question for word in [
        "top", "best", "highest", "lowest",
        "most", "least", "rank"
    ]):
        return "ranking"

    if any(word in question for word in [
        "trend", "monthly", "weekly", "daily",
        "over time", "growth"
    ]):
        return "trend"

    if any(word in question for word in [
        "compare", "comparison", "versus", "vs"
    ]):
        return "comparison"

    if any(word in question for word in [
        "total", "average", "sum", "count",
        "how many", "how much"
    ]):
        return "aggregation"

    if any(word in question for word in [
        "show", "list", "display", "find", "get"
    ]):
        return "retrieval"

    return "unknown"


def detect_metric(question: str):
    """Identify the requested business metric."""

    metric_patterns = {
        "revenue": [
            "revenue", "sales amount", "total sales",
            "total spending", "spending", "spent"
        ],
        "order_count": [
            "number of orders", "total orders",
            "orders", "how many orders"
        ],
        "customer_count": [
            "number of customers", "total customers",
            "how many customers"
        ],
        "quantity": [
            "units sold", "quantity sold",
            "items sold"
        ],
        "average_order_value": [
            "average order value", "average order amount"
        ],
    }

    for metric, keywords in metric_patterns.items():
        if any(keyword in question for keyword in keywords):
            return metric

    return None


def detect_group_by(question: str):
    """Identify a possible grouping dimension."""

    dimensions = {
        "city": ["city", "cities"],
        "category": ["category", "categories"],
        "status": ["status", "statuses"],
        "month": ["monthly", "by month", "each month"],
        "customer": ["customer", "customers"],
        "product": ["product", "products"],
    }

    for dimension, keywords in dimensions.items():
        if any(keyword in question for keyword in keywords):
            return dimension

    return None


def analyze_question(question: str) -> dict:
    normalized = normalize_question(question)

    return {
        "original_question": question,
        "normalized_question": normalized,
        "intent": detect_intent(normalized),
        "metric": detect_metric(normalized),
        "group_by": detect_group_by(normalized),
    }
