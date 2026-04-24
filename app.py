import streamlit as st

from utils.pdf_processor import extract_text
from services.chapter_service import generate_all
from utils.storage import save_data, load_data
from services.rag_service import load_document, ask_question
from learning_engine import (
    get_weak_topics,
    next_learning_mode,
    get_difficulty,
    get_summary,
    init_progress,
    evaluate_answer,
    update_progress
)

st.set_page_config(page_title="AI Learning App", layout="wide")

st.markdown("## 📊 Learning Dashboard")


if "data" not in st.session_state:
    st.session_state.data = load_data()

if "progress" not in st.session_state:
    st.session_state.progress = init_progress()

if "quiz_done" not in st.session_state:
    st.session_state.quiz_done = set()

if "rag_ready" not in st.session_state:
    st.session_state.rag_ready = False

summary = get_summary(st.session_state.progress)

col1, col2, col3 = st.columns(3)

col1.metric("Total Attempts", summary["total_attempts"])
col2.metric("Correct", summary["total_correct"])
col3.metric("Accuracy", f"{summary['accuracy']*100:.1f}%")

mode = next_learning_mode(st.session_state.progress)

if mode == "revision":
    st.error("🧠 Revision Mode Activated (Focus on weak topics)")
else:
    st.success("🚀 Learning Mode")
# ---------------- CONFIG ---------------- #

st.title("📚 AI Learning App")

# ---------------- FILE UPLOAD ---------------- #

docs = st.file_uploader("Upload PDF", accept_multiple_files=True)

# ---------------- PROCESS PDF ---------------- #

if st.button("🚀 Process PDF"):
    if not docs:
        st.warning("Please upload a PDF first")
    else:
        with st.spinner("Processing PDF..."):

            text = extract_text(docs)

            # 🔥 Build RAG system
            try:
                load_document(text)
                st.session_state.rag_ready = True
            except Exception as e:
                st.error(f"RAG failed: {e}")
                st.stop()

            # 🔥 Generate structured chapters
            data = generate_all(text)

            if not data or not isinstance(data, list):
                st.error("❌ Chapter generation failed")

                if not data:
                   st.write("⚠️ LLM returned empty or invalid JSON")
                else:
                    st.write("⚠️ Unexpected format")

                st.stop()
                

            # Save + reset state
            save_data(data)
            st.session_state.data = data
            st.session_state.progress = init_progress()
            st.session_state.quiz_done = set()

            st.success("✅ Learning system ready (RAG + Chapters)")

# ---------------- PROGRESS ---------------- #

if st.session_state.data:

    progress = st.session_state.progress
    total_attempts = progress["total_correct"] + progress["total_wrong"]

    accuracy = (
        progress["total_correct"] / total_attempts
        if total_attempts > 0 else 0
    )

    st.progress(min(accuracy, 1.0))
    st.write(f"📊 Overall Accuracy: {accuracy * 100:.2f}%")
    weak_topics = get_weak_topics(st.session_state.progress)

    if weak_topics:
        st.warning("⚠️ You are weak in these chapters:")

    for wt in weak_topics:
        st.write(f"- {wt['chapter']} (Accuracy: {wt['accuracy']*100:.1f}%)")

# ---------------- GLOBAL RAG Q&A ---------------- #

if st.session_state.rag_ready:

    st.markdown("## 🤖 Ask Anything from PDF")

    global_q = st.text_input("Ask from entire document:", key="global_q")

    if global_q:
        with st.spinner("Searching..."):
            answer = ask_question(global_q)
            st.success(answer)

    st.divider()

# ---------------- CHAPTER DISPLAY ---------------- #

if st.session_state.data:

    mode = next_learning_mode(st.session_state.progress)

    chapters = st.session_state.data

    if mode == "revision":
        weak = get_weak_topics(st.session_state.progress)
        weak_titles = {w["chapter"] for w in weak}

        chapters = sorted(
            chapters,
            key=lambda ch: ch.get("title") not in weak_titles
    )

    for idx, chapter in enumerate(chapters):

        title = chapter.get("title", f"Chapter {idx+1}")
        content = chapter.get("content", "")
        quiz = chapter.get("quiz", [])

        with st.expander(f"📖 {title}"):
            st.write(content)

        # ---------------- QUIZ ---------------- #

        st.markdown("### 🧠 Quiz")

        user_answers = []

        for q_idx, q in enumerate(quiz):

            st.write(f"**Q{q_idx+1}: {q.get('question','')}**")

            user_ans = st.radio(
                "Choose:",
                q.get("options", []),
                key=f"{idx}_{q_idx}"
            )

            user_answers.append((user_ans, q))

        col1, col2 = st.columns(2)

        # ---------------- SUBMIT ---------------- #

        if col1.button("Submit Quiz", key=f"submit_{idx}"):

            score = 0

            for user_ans, q in user_answers:
                correct = q.get("answer", "")

                is_correct = evaluate_answer(correct, user_ans)

                if is_correct:
                    score += 1

                st.session_state.progress = update_progress(
                    st.session_state.progress,
                    title,
                    is_correct
                )

            percentage = (score / len(quiz)) * 100 if quiz else 0
            st.session_state.quiz_done.add(idx)

            st.write(f"### 🎯 Score: {percentage:.2f}%")

            # feedback
            for i, (user_ans, q) in enumerate(user_answers):
                correct = q.get("answer", "")

                if evaluate_answer(correct, user_ans):
                    st.success(f"Q{i+1}: Correct")
                else:
                    st.error(f"Q{i+1}: Wrong | Correct: {correct}")

            difficulty = get_difficulty(st.session_state.progress, title)

            st.write(f"🧠 Current Difficulty Level: {difficulty}")

            if percentage >= 70:
                st.success("🔥 Great performance! Moving to harder level.")
            elif percentage >= 40:
                st.warning("👍 performance. Keep practicing.")
            else:
                st.error("❌ Weak understanding. Revision recommended.")
                st.success("🎉 Chapter Passed!")

            if percentage < 40:
                st.info("📚 Recommendation: Re-read this chapter and try again.")
        # ---------------- RETRY ---------------- #

        if col2.button("Retry Quiz", key=f"retry_{idx}"):

            st.session_state.quiz_done.discard(idx)
            st.rerun()

        # ---------------- CHAPTER Q&A ---------------- #

        st.markdown("### ❓ Ask from this chapter")

        user_q = st.text_input("Ask something...", key=f"q_{idx}")

        if user_q:
            with st.spinner("Searching context..."):
                answer = ask_question(user_q)
                st.write(answer)

        st.divider()
