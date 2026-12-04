
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

if not api_key:
    raise RuntimeError("GROQ_API_KEY not found in backend .env")

try:
    client = Groq(api_key=api_key)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": "Reply with exactly: Groq API connection successful."
            }
        ],
        temperature=0.2,
        max_completion_tokens=100
    )

    print("SUCCESS: Groq API connection established.")
    print("Model:", model)
    print("Response:", response.choices[0].message.content)

except Exception as e:
    print("GROQ API TEST FAILED")
    print("Error type:", type(e).__name__)
    print("Error:", str(e))
