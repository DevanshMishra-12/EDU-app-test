from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

# -----------------------------
# 🔑 API SETUP (INDEPENDENT)
# -----------------------------
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

MODELS = [
    "openai/gpt-4o-mini",
    "meta-llama/llama-3-8b-instruct",
    "google/gemma-7b-it"
]


# -----------------------------
# 🧠 INTERNAL LLM CALL
# -----------------------------
def web_call_llm(prompt: str, max_tokens: int = 600) -> str:
    for model in MODELS:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=max_tokens,
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            print(f"❌ {model} failed:", e)
            continue

    return "❌ LLM failed. Check API key / credits."


# -----------------------------
# 🧠 EXPLANATION (WEB)
# -----------------------------
def generate_web_explanation(content: str) -> str:
    content = content[:2000]

    prompt = f"""
You are an expert tutor.

Explain the content of the website in a clear and structured way.

Rules:
- Focus on clarity and simplicity 
- Do not talk about the website structure, only the content
- Use simple language
- Break into sections
- Give examples if possible

Content:
{content}
"""

    return web_call_llm(prompt, max_tokens=500)


# -----------------------------
# 💬 CHAT WITH CONTENT
# -----------------------------
def chat_with_web_content(content: str, question: str) -> str:
    content = content[:2000]

    prompt = f"""
You are an AI tutor.

Use ONLY the content below to answer the question.

If not found:
- Say "Not found in content"
- Then answer generally

Content:
{content}

Question:
{question}

Answer clearly.
"""

    return web_call_llm(prompt, max_tokens=500)