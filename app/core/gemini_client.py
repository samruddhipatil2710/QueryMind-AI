
from google import genai

from app.core.config import settings


def get_gemini_client():
    """
    Create a Gemini API client.
    """

    if not settings.GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing. "
            "Please configure it in your .env file."
        )

    client = genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

    return client



def test_gemini_connection():
    """Test Gemini API connectivity."""

    client = None

    try:
        print("1. Creating Gemini client...", flush=True)

        client = get_gemini_client()

        print("2. Sending request to Gemini...", flush=True)

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents="Reply with exactly: QueryMind AI Gemini connection successful."
        )

        print("3. Gemini API connected successfully!", flush=True)
        print("Gemini response:", response.text, flush=True)

        return True

    except Exception as error:
        print("Gemini connection failed:", repr(error), flush=True)
        return False

    finally:
        if client:
            client.close()

