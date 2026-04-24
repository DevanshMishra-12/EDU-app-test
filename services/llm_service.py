from openai import OpenAI
import os
from dotenv import load_dotenv
import json
import re

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")  # ✅ fixed name
)

MODELS = [
    "openai/gpt-4o-mini",            # primary (good)
    "meta-llama/llama-3-8b-instruct", # fallback 1
    "google/gemma-7b-it"              # fallback 2
]

def is_valid_output(text):
    """Basic quality check"""
    if not text:
        return False
    if len(text) < 150:
        return False
    if "title" not in text.lower():
        return False
    return True


def call_llm(prompt):

    for model in MODELS:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=4000,
            )

            output = response.choices[0].message.content.strip()

            # ✅ Try parsing directly
            try:
                json.loads(output)
                return output
            except:
                pass

            # 🔥 FIX JSON
            fix_prompt = f"""
Convert this into valid JSON only.

NO explanation.

Text:
{output}
"""

            fix_response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": fix_prompt}],
            )

            fixed_output = fix_response.choices[0].message.content.strip()

            try:
                json.loads(fixed_output)
                return fixed_output
            except:
                continue

        except Exception as e:
            print(f"❌ {model} failed:", e)

    return ""

def safe_json_parse(text):
    """Extract JSON even if LLM adds extra text"""

    try:
        return json.loads(text)
    except:
        pass

    # try extracting JSON block
    match = re.search(r"\[.*\]|\{.*\}", text, re.DOTALL)

    if match:
        try:
            return json.loads(match.group())
        except:
            pass

    return None

