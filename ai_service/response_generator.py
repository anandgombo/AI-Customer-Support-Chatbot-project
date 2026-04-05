import os

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


def generate_ai_response(message: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    print("response_generator API KEY:", "YES" if api_key else "NO")

    if not api_key:
        return "OpenAI API key not configured. Please add OPENAI_API_KEY in the .env file."

    if OpenAI is None:
        return "OpenAI package is not installed. Run: pip install openai"

    try:
        client = OpenAI(api_key=api_key)

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional, polite, and helpful customer support assistant."
                },
                {
                    "role": "user",
                    "content": message
                }
            ],
            temperature=0.4,
            max_tokens=200,
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"AI response generation failed: {str(e)}"