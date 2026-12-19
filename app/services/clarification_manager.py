
from uuid import uuid4


# Temporary in-memory session storage.
# Development only: sessions disappear when the server restarts.
clarification_sessions = {}


# Maps each clarification option to a structured metric.
OPTION_METRICS = {
    "Customers with the highest total spending": "revenue",
    "Customers with the most orders": "order_count",
    "Customers who purchase most frequently": "purchase_frequency",

    "Products generating the highest revenue": "revenue",
    "Products with the highest quantity sold": "quantity_sold",
    "Products with the highest order count": "order_count",
}


def create_clarification_session(
    original_question: str,
    clarification_question: str,
    options: list[str]
) -> str:

    session_id = str(uuid4())

    clarification_sessions[session_id] = {
        "original_question": original_question,
        "clarification_question": clarification_question,
        "options": options,
        "status": "pending"
    }

    return session_id


def resolve_clarification(
    session_id: str,
    answer: str
) -> dict:

    session = clarification_sessions.get(session_id)

    if session is None:
        return {
            "success": False,
            "resolved": False,
            "message": "Session not found or expired."
        }

    if session["status"] != "pending":
        return {
            "success": False,
            "resolved": False,
            "message": "This clarification has already been resolved."
        }

    normalized_answer = answer.strip().casefold()

    selected_option = next(
        (
            option for option in session["options"]
            if option.casefold() == normalized_answer
        ),
        None
    )

    if selected_option is None:
        return {
            "success": False,
            "resolved": False,
            "message": "Please select one of the available clarification options.",
            "options": session["options"]
        }

    metric = OPTION_METRICS.get(selected_option)

    if metric is None:
        return {
            "success": False,
            "resolved": False,
            "message": "Unable to map this answer to a supported metric."
        }

    original_question = session["original_question"]

    final_question = (
        f"{original_question.rstrip('?.!')} "
        f"ranked by {selected_option.lower()}."
    )

    session["status"] = "resolved"
    session["selected_option"] = selected_option
    session["metric"] = metric
    session["final_question"] = final_question

    return {
        "success": True,
        "resolved": True,
        "message": "Clarification successfully resolved.",
        "original_question": original_question,
        "final_question": final_question,
        "metric": metric
    }
