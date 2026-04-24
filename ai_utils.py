import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

URL = "https://openrouter.ai/api/v1/chat/completions"


# =========================
# 🧠 SUMMARIZE / EXPLAIN CONTENT
# =========================
def summarize_content(content: str) -> str:
    if not OPENROUTER_API_KEY:
        return "❌ API key not set."

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"""
    You are a helpful teacher.

    Explain the following content in a simple, clear way.
    - Make it easy to understand
    - Use examples if possible
    - Keep it structured

    Content:
    {content}
    """

    try:
        response = requests.post(
            URL,
            headers=headers,
            data=json.dumps({
                "model": "deepseek/deepseek-v3.2-speciale",
                "messages": [
                    {"role": "system", "content": "You are an expert teacher."},
                    {"role": "user", "content": prompt}
                ]
            }),
            timeout=60
        )

        data = response.json()

        if "choices" not in data:
            return f"❌ API Error: {data}"

        return data["choices"][0]["message"]["content"]

    except Exception as e:
        return f"❌ Request failed: {e}"


# =========================
# 💬 DOUBT SOLVING (CHAT)
# =========================
def ask_question(context: str, question: str) -> str:
    if not OPENROUTER_API_KEY:
        return "❌ API key not set."

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"""
    Use the following content to answer the question.

    Content:
    {context}

    Question:
    {question}
    """

    try:
        response = requests.post(
            URL,
            headers=headers,
            data=json.dumps({
                "model": "deepseek/deepseek-v3.2-speciale",
                "messages": [
                    {"role": "system", "content": "You are a helpful tutor."},
                    {"role": "user", "content": prompt}
                ]
            }),
            timeout=60
        )

        data = response.json()

        if "choices" not in data:
            return f"❌ API Error: {data}"

        return data["choices"][0]["message"]["content"]

    except Exception as e:
        return f"❌ Request failed: {e}"