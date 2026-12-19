
from fastapi import APIRouter

from app.models.schemas import (
    QuestionRequest,
    QuestionResponse,
    ClarificationRequest,
    ClarificationResponse,
    SQLExecutionResponse
)

from app.models.schemas import SQLExecutionResponse

from app.services.sql_generator import generate_sql
from app.services.sql_executor import execute_sql
from app.services.question_analyzer import analyze_question
from app.services.ambiguity_detector import detect_ambiguity


from app.services.clarification_manager import (
    create_clarification_session,
    resolve_clarification
)


router = APIRouter(
    prefix="/api/v1/questions",
    tags=["Question Analysis"]
)


@router.post("/analyze", response_model=QuestionResponse)
def analyze_user_question(request: QuestionRequest):

    # Step 1: Analyze the original question
    analysis = analyze_question(request.question)

    # Step 2: Detect ambiguity
    ambiguity = detect_ambiguity(analysis)

    # Step 3: Create a session if clarification is needed
    session_id = None

    if ambiguity["needs_clarification"]:

        session_id = create_clarification_session(
            original_question=request.question,
            clarification_question=ambiguity[
                "clarification_question"
            ],
            options=ambiguity["clarification_options"]
        )

    final_result = {
        **analysis,
        **ambiguity,
        "session_id": session_id
    }

    return {
        "success": True,
        "analysis": final_result
    }


@router.post(
    "/clarify",
    response_model=ClarificationResponse
)
def clarify_user_question(request: ClarificationRequest):

    # Step 1: Resolve the user's clarification
    result = resolve_clarification(
        session_id=request.session_id,
        answer=request.answer
    )

    # Step 2: If the answer is invalid, return the available options
    if not result["resolved"]:
        return {
            **result,
            "session_id": request.session_id,
            "original_question": result.get("original_question", ""),
            "final_question": None,
            "metric": None
        }

    final_question = result["final_question"]

    # Step 3: Generate SQL using Gemini
    try:
        generated_sql = generate_sql(final_question)
    except Exception:
        return {
            **result,
            "session_id": request.session_id,
            "success": False,
            "message": "SQL generation failed. Please try again later."
        }

    # Step 4: Validate and execute SQL
    execution_result = execute_sql(generated_sql.sql_query)

    # Step 5: Return the clarification and execution result
    return {
        **result,
        "session_id": request.session_id,
        "success": execution_result["success"],
        "generated_sql": execution_result.get("validated_sql"),
        "explanation": generated_sql.explanation,
        "columns": execution_result["columns"],
        "rows": execution_result["rows"],
        "row_count": execution_result["row_count"],
        "truncated": execution_result.get("truncated", False),
        "execution_time_ms": execution_result["execution_time_ms"],
        "message": execution_result["message"]
    }



@router.post(
    "/execute",
    response_model=SQLExecutionResponse
)
def execute_user_question(request: QuestionRequest):

    # Step 1: Analyze the question
    analysis = analyze_question(request.question)

    # Step 2: Detect ambiguity
    ambiguity = detect_ambiguity(analysis)

    # Step 3: Ask for clarification if required
    if ambiguity["needs_clarification"]:

        session_id = create_clarification_session(
            original_question=request.question,
            clarification_question=ambiguity[
                "clarification_question"
            ],
            options=ambiguity["clarification_options"]
        )

        return {
            "success": True,
            "question": request.question,
            "needs_clarification": True,
            "clarification_question": ambiguity[
                "clarification_question"
            ],
            "clarification_options": ambiguity[
                "clarification_options"
            ],
            "session_id": session_id,
            "message": "Please clarify your question."
        }

    # Step 4: Generate SQL using Gemini
    generated_sql = generate_sql(request.question)

    # Step 5: Validate and execute SQL
    execution_result = execute_sql(
        generated_sql.sql_query
    )

    # Step 6: Return the final response
    return {
        "success": execution_result["success"],
        "question": request.question,
        "generated_sql": execution_result.get(
            "validated_sql",
            generated_sql.sql_query
        ),
        "explanation": generated_sql.explanation,
        "columns": execution_result["columns"],
        "rows": execution_result["rows"],
        "row_count": execution_result["row_count"],
        "truncated": execution_result.get("truncated", False),
        "execution_time_ms": execution_result[
            "execution_time_ms"
        ],
        "message": execution_result["message"]
    }
