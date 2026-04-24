from services.llm_service import call_llm_with_router

def generate_quiz(chapter_text):

    prompt = f"""
    Generate 5 MCQs from this content.

    RULES:
    - 4 options (A–D)
    - Only ONE correct answer
    - Answer format: "A", "B", "C", or "D"

    Return STRICT JSON:
    [
      {{
        "question": "...",
        "options": [
          "A. ...",
          "B. ...",
          "C. ...",
          "D. ..."
        ],
        "answer": "A"
      }}
    ]

    Content:
    {chapter_text}
    """

    return call_llm_with_router(prompt)