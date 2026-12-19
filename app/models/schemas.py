
from typing import Optional
from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class QuestionAnalysis(BaseModel):
    original_question: str
    normalized_question: str
    intent: str
    metric: Optional[str] = None
    group_by: Optional[str] = None
    needs_clarification: bool = False
    clarification_question: Optional[str] = None
    clarification_options: list[str] = Field(default_factory=list)
    session_id: Optional[str] = None


class QuestionResponse(BaseModel):
    success: bool
    analysis: QuestionAnalysis


class ClarificationRequest(BaseModel):
    session_id: str
    answer: str = Field(min_length=1, max_length=300)



class ClarificationResponse(BaseModel):
    success: bool
    session_id: str
    resolved: bool
    message: str
    original_question: str = ""
    final_question: Optional[str] = None
    metric: Optional[str] = None
    options: list[str] = Field(default_factory=list)

class GeneratedSQL(BaseModel):
    sql_query: str
    explanation: str
