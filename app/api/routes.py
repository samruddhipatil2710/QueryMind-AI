
from fastapi import APIRouter

from app.models.schemas import (
    QuestionRequest,
    QuestionResponse,
    ClarificationRequest,
    ClarificationResponse
)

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

    result = resolve_clarification(
        session_id=request.session_id,
        answer=request.answer
    )

    return {
        **result,
        "session_id": request.session_id,
        "original_question": result.get(
            "original_question", ""
        ),
        "final_question": result.get("final_question"),
        "metric": result.get("metric")
    }
