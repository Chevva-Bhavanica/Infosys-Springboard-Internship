
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY not found in backend .env")

try:
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model,
        contents="Reply with exactly: Gemini API connection successful."
    )

    print("SUCCESS: Gemini API connection established.")
    print("Model:", model)
    print("Response:", response.text)

except Exception as e:
    print("GEMINI API TEST FAILED")
    print("Error type:", type(e).__name__)
    print("Error:", str(e))
