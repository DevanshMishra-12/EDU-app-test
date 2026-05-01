from io import BytesIO
from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from learning_engine import (
    evaluate_answer,
    get_difficulty,
    get_summary,
    get_weak_topics,
    init_progress,
    next_learning_mode,
    update_progress,
)
from services.chapter_service import generate_all
from services.rag_service import ask_question, load_document
from utils.pdf_processor import extract_text
from utils.storage import load_data, save_data
from web_llm import chat_with_web_content, generate_web_explanation
from web_scraper import scrape_and_clean
from web_search import search_all, search_courses


app = FastAPI(title="AI Learning App API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionRequest(BaseModel):
    question: str


class QuizSubmission(BaseModel):
    chapter_index: int
    answers: list[str]


class WebSearchRequest(BaseModel):
    query: str
    mode: str = "Both"
    site: str = ""


class WebContentRequest(BaseModel):
    url: str


class WebChatRequest(BaseModel):
    content: str
    question: str


STATE: dict[str, Any] = {
    "chapters": load_data() or [],
    "progress": init_progress(),
    "rag_ready": False,
}


def serialize_dashboard() -> dict[str, Any]:
    summary = get_summary(STATE["progress"])
    weak_topics = get_weak_topics(STATE["progress"])
    chapters = []

    for idx, chapter in enumerate(STATE["chapters"]):
        title = chapter.get("title", f"Chapter {idx + 1}")
        chapters.append(
            {
                "index": idx,
                "title": title,
                "content": chapter.get("content", ""),
                "quiz": chapter.get("quiz", []),
                "difficulty": get_difficulty(STATE["progress"], title),
            }
        )

    return {
        "summary": summary,
        "weak_topics": weak_topics,
        "mode": next_learning_mode(STATE["progress"]),
        "rag_ready": STATE["rag_ready"],
        "chapter_count": len(chapters),
        "chapters": chapters,
    }


@app.get("/api/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/dashboard")
def get_dashboard() -> dict[str, Any]:
    return serialize_dashboard()


@app.post("/api/process-pdf")
async def process_pdf(files: list[UploadFile] = File(...)) -> dict[str, Any]:
    if not files:
        raise HTTPException(status_code=400, detail="Please upload at least one PDF.")

    buffered_files = []

    for file in files:
        if not file.filename or not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are supported.")

        content = await file.read()
        if not content:
            continue

        pdf_buffer = BytesIO(content)
        pdf_buffer.name = file.filename
        buffered_files.append(pdf_buffer)

    if not buffered_files:
        raise HTTPException(status_code=400, detail="Uploaded files were empty.")

    text = extract_text(buffered_files)
    if not text:
        raise HTTPException(
            status_code=400,
            detail="Could not extract any text from the uploaded PDF files.",
        )

    try:
        load_document(text)
        STATE["rag_ready"] = True
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"RAG setup failed: {exc}") from exc

    chapters = generate_all(text)
    if not chapters or not isinstance(chapters, list):
        raise HTTPException(status_code=500, detail="Chapter generation failed.")

    save_data(chapters)
    STATE["chapters"] = chapters
    STATE["progress"] = init_progress()

    return {
        "message": "Learning system ready.",
        "text_length": len(text),
        "dashboard": serialize_dashboard(),
    }


@app.post("/api/quiz/submit")
def submit_quiz(payload: QuizSubmission) -> dict[str, Any]:
    chapters = STATE["chapters"]
    if payload.chapter_index < 0 or payload.chapter_index >= len(chapters):
        raise HTTPException(status_code=404, detail="Chapter not found.")

    chapter = chapters[payload.chapter_index]
    quiz = chapter.get("quiz", [])

    if len(payload.answers) != len(quiz):
        raise HTTPException(
            status_code=400,
            detail="Answer count does not match the chapter quiz.",
        )

    results = []
    score = 0
    title = chapter.get("title", f"Chapter {payload.chapter_index + 1}")

    for idx, question in enumerate(quiz):
        selected = payload.answers[idx]
        correct = question.get("answer", "")
        is_correct = evaluate_answer(correct, selected)

        STATE["progress"] = update_progress(STATE["progress"], title, is_correct)

        if is_correct:
            score += 1

        results.append(
            {
                "question": question.get("question", f"Question {idx + 1}"),
                "selected": selected,
                "correct": correct,
                "is_correct": is_correct,
            }
        )

    percentage = (score / len(quiz)) * 100 if quiz else 0

    return {
        "score": score,
        "percentage": round(percentage, 2),
        "difficulty": get_difficulty(STATE["progress"], title),
        "results": results,
        "dashboard": serialize_dashboard(),
    }


@app.post("/api/ask")
def ask_anything(payload: QuestionRequest) -> dict[str, str]:
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    if not STATE["rag_ready"]:
        raise HTTPException(status_code=400, detail="Process a PDF before asking questions.")

    return {"answer": ask_question(question)}


@app.post("/api/web/search")
def web_search(payload: WebSearchRequest) -> dict[str, Any]:
    query = payload.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Topic cannot be empty.")

    mode = payload.mode if payload.mode in {"Articles", "Courses", "Both"} else "Both"
    site = payload.site.strip()

    candidates: list[str] = []
    courses: list[str] = []

    try:
        education_query = f"{query} tutorial explained for beginners"

        if mode in {"Articles", "Both"}:
            candidates = search_all(education_query, site=site, num_results=5)

        if mode in {"Courses", "Both"}:
            courses = search_courses(query)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Search failed: {exc}") from exc

    return {
        "query": query,
        "mode": mode,
        "site": site,
        "articles": candidates,
        "courses": courses,
    }


@app.post("/api/web/content")
def web_content(payload: WebContentRequest) -> dict[str, str]:
    url = payload.url.strip()
    if not url:
        raise HTTPException(status_code=400, detail="URL cannot be empty.")

    content = scrape_and_clean(url)
    if not content:
        raise HTTPException(status_code=500, detail="Failed to extract content from the URL.")

    explanation = generate_web_explanation(content)

    return {
        "url": url,
        "content": content,
        "explanation": explanation,
    }


@app.post("/api/web/chat")
def web_chat(payload: WebChatRequest) -> dict[str, str]:
    question = payload.question.strip()
    content = payload.content.strip()

    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    if not content:
        raise HTTPException(status_code=400, detail="Content is required for topic chat.")

    return {"answer": chat_with_web_content(content, question)}
