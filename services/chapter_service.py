import json
import re
from services.llm_service import call_llm

def clean_text(text):
    import re
    text = re.sub(r'\s+', ' ', text)
    return text.strip()
# ---------------- TEXT SPLITTER ---------------- #

from utils.chunker import split_chunks


# ---------------- JSON CLEANER ---------------- #

def clean_json(text):
    """
    Extract JSON from messy LLM output
    """
    text = text.strip()

    # remove markdown if present
    text = text.replace("```json", "").replace("```", "")

    # try direct parse
    try:
        return json.loads(text)
    except:
        pass

    # extract JSON array using regex
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except:
            pass

    return []

def validate_chapter(ch):
    if not isinstance(ch, dict):
        return False

    if "title" not in ch or "content" not in ch or "quiz" not in ch:
        return False

    if not isinstance(ch["quiz"], list):
        return False

    for q in ch["quiz"]:
        if not all(k in q for k in ["question", "options", "answer"]):
            return False

    return True

# ---------------- GENERATE SINGLE CHUNK ---------------- #

def generate_chunk(chunk):

    prompt = f"""
You are an expert teacher who explains topics in depth like a textbook.

Your goal is to convert the content into detailed learning chapters.

---------------------
STRICT RULES:
- Output ONLY valid JSON
- No explanation outside JSON
- No markdown

Each chapter MUST:
- Be at least 300–600 words
- Explain concepts step-by-step
- Include examples
- Include intuition (WHY things work)
- Include real-world applications if possible

DO NOT:
- Write short summaries
- Skip explanations
- Be vague

---------------------
FORMAT:

[
  {{
    "title": "Clear and specific chapter title",
    "content": "DETAILED explanation (minimum 300 words)",
    "quiz": [
      {{
        "question": "Conceptual question",
        "options": [
          "A. ...",
          "B. ...",
          "C. ...",
          "D. ..."
        ],
        "answer": "A"
      }}
    ]
  }}
]

---------------------
CONTENT:
{chunk}
"""

    output = call_llm(prompt)

    data = clean_json(output)

    # 🔥 retry once if failed
    # 🔥 Retry mechanism (max 2 retries)
    for attempt in range(2):
        if data:
            break

        fix_prompt = f"""
Convert the following into VALID JSON ONLY.

STRICT RULES:
- Output ONLY JSON
- No explanation
- No markdown

Text:
{output}
"""

        output = call_llm(fix_prompt)
        data = clean_json(output)

    return data
# ---------------- MAIN FUNCTION ---------------- #

def generate_all(text):

    text = clean_text(text)
    chunks = split_chunks(text)

    all_chapters = []

    for i, chunk in enumerate(chunks[:5]):

        context_window = ""

        if i > 0:
            context_window += chunks[i-1][:500]

        if i < len(chunks) - 1:
            context_window += chunks[i+1][:500]

        combined_input = context_window + "\n\n" + chunk

        data = generate_chunk(combined_input)  # limit for speed

        if isinstance(data, list) and data:
            for ch in data:
                if validate_chapter(ch):
                    all_chapters.append(ch)
        else:
            print(f"⚠️ Chunk {i} failed")

    # 🔥 fallback (prevents app crash)
    if not all_chapters:
        return [{
            "title": "Content Processing Failed",
            "content": "We couldn't structure this document. Try again with a smaller or cleaner PDF.",
            "quiz": []
        }]
    
    unique_titles = set()
    filtered = []

    merged = []

    for ch in all_chapters:
        if merged and len(merged[-1]["content"]) < 800:
            merged[-1]["content"] += "\n\n" + ch["content"]
        else:
            merged.append(ch)

        all_chapters = merged
    for ch in all_chapters:
        title = ch.get("title", "").strip().lower()

        if title and title not in unique_titles:
            unique_titles.add(title)
            filtered.append(ch)

    all_chapters = filtered

    for ch in all_chapters:
        content = ch.get("content", "")

    if len(content) > 1500:
        ch["content"] = content[:1500] + "..."

    return all_chapters