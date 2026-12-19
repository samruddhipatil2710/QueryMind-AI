from google import genai
from app.core.config import settings
from app.models.schemas import GeneratedSQL
from app.services.schema_retriever import format_schema_for_llm


def generate_sql(question: str) -> GeneratedSQL:

    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    try:
        database_schema = format_schema_for_llm()

        prompt = f"""
You are an expert PostgreSQL SQL developer.

Your task is to convert natural language questions
into accurate PostgreSQL SELECT queries.

DATABASE SCHEMA:
{database_schema}

USER QUESTION:
{question}

STRICT RULES:
1. Generate only PostgreSQL SELECT queries.
2. Use only tables and columns in the supplied schema.
3. Use correct JOIN conditions based on foreign keys.
4. Never generate INSERT, UPDATE, DELETE or DROP.
5. Never generate multiple SQL statements.
6. Add a reasonable LIMIT when retrieving records.
7. Do not invent columns or tables.
8. Return a short explanation of the query.

Return structured JSON with:
- sql_query
- explanation
"""

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_schema": GeneratedSQL
            }
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        result = GeneratedSQL.model_validate_json(response.text)

        return result

    finally:
        client.close()