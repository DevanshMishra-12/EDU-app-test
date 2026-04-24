import streamlit as st
import pandas as pd

from web_search import search_all, search_courses
from web_scraper import scrape_and_clean
from web_llm import generate_web_explanation, chat_with_web_content


# -----------------------------
# ⚙️ PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="AI Education Assistant", layout="wide")

st.markdown("""
# 🎓 AI Learning Assistant

### Learn smarter with:
- 📄 Articles
- 🎓 Courses
- 🧠 AI explanations
- 💬 Interactive chat
""")


# -----------------------------
# 🎛️ SIDEBAR CONTROLS
# -----------------------------
st.sidebar.title("⚙️ Controls")

mode = st.sidebar.radio(
    "Mode",
    ["Articles", "Courses", "Both"]
)

site_choice = st.sidebar.selectbox(
    "Filter Site",
    ("All Sites", "wikipedia.org", "geeksforgeeks.org", "tutorialspoint.com", "khanacademy.org")
)

site_filter = "" if site_choice == "All Sites" else site_choice

query = st.sidebar.text_input("Enter topic")


# -----------------------------
# 🔥 SESSION STATE INIT
# -----------------------------
if "candidates" not in st.session_state:
    st.session_state.candidates = []

if "courses" not in st.session_state:
    st.session_state.courses = []

if "searched" not in st.session_state:
    st.session_state.searched = False

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "last_url" not in st.session_state:
    st.session_state.last_url = None

if "last_site" not in st.session_state:
    st.session_state.last_site = site_filter


# -----------------------------
# 🔁 RESET ON SITE CHANGE
# -----------------------------
if site_filter != st.session_state.last_site:
    st.session_state.candidates = []
    st.session_state.courses = []
    st.session_state.searched = False
    st.session_state.last_site = site_filter


# -----------------------------
# 🔍 SEARCH BUTTON
# -----------------------------
if st.sidebar.button("Search & Explore", disabled=not query.strip()):

    with st.spinner("🔍 Searching best resources..."):

        try:
            education_query = f"{query} tutorial explained for beginners"

            candidates = []
            courses = []

            if mode in ["Articles", "Both"]:
                candidates = search_all(education_query, site=site_filter, num_results=5)

            if mode in ["Courses", "Both"]:
                courses = search_courses(query)

            # ✅ SAVE STATE
            st.session_state.candidates = candidates
            st.session_state.courses = courses
            st.session_state.searched = True

        except Exception as e:
            st.error(f"❌ Search failed: {e}")


# -----------------------------
# 📦 LOAD STATE
# -----------------------------
candidates = st.session_state.candidates
courses = st.session_state.courses
searched = st.session_state.searched


# -----------------------------
# 🎓 COURSES
# -----------------------------
if searched and mode in ["Courses", "Both"]:
    st.subheader("🎓 Certification Courses")

    if courses:
        for i, course in enumerate(courses, 1):
            st.markdown(f"**{i}.** [{course}]({course})")
    else:
        st.info("No courses found.")


# -----------------------------
# 📄 ARTICLES
# -----------------------------
if searched and mode in ["Articles", "Both"]:
    if not candidates:
        st.error("❌ No article results found. Try a different topic or remove site filter.")
    else:
        st.subheader("📄 Learning Articles")

        # 🔹 classify links
        def classify_url(url):
            if "youtube.com" in url or "youtu.be" in url:
                return "YouTube"
            return "Website"

        # 🔹 create table
        data = [{"Link": url, "Type": classify_url(url)} for url in candidates]
        df = pd.DataFrame(data)

        st.dataframe(df, use_container_width=True)

        # 🔹 select link
        selected_url = st.selectbox(
            "🔗 Choose an article to learn from:",
            candidates
        )

        # 🔥 RESET CHAT IF URL CHANGES
        if selected_url != st.session_state.last_url:
            st.session_state.chat_history = []
            st.session_state.last_url = selected_url

        st.markdown(f"### 🌐 Selected URL:\n{selected_url}")

        try:
            with st.spinner("🔄 Fetching and processing content..."):
                cleaned_content = scrape_and_clean(selected_url)

            cleaned_content = cleaned_content[:2000]  # 🔥 token safe

            if not cleaned_content:
                st.error("❌ Failed to extract content.")
            else:
                # -----------------------------
                # 📄 RAW CONTENT
                # -----------------------------
                with st.expander("📄 View Extracted Content"):
                    st.text_area("Content", cleaned_content, height=250)

                # -----------------------------
                # 🧠 AI EXPLANATION
                # -----------------------------
                st.subheader("🧠 AI Explanation")

                with st.spinner("Generating explanation..."):
                    explanation = generate_web_explanation(cleaned_content)

                st.markdown(f"""
                <div style="
                padding:15px;
                background-color:#1e293b;
                color:white;
                border-radius:10px;
                border-left:5px solid #3b82f6;
                ">
                {explanation}
                </div>
                """, unsafe_allow_html=True)

                # -----------------------------
                # 💬 CHAT WITH CONTENT
                # -----------------------------
                st.subheader("💬 Ask Questions")

                user_question = st.text_input("Ask something about this topic")

                if user_question:
                    answer = chat_with_web_content(cleaned_content, user_question)
                    st.session_state.chat_history.append((user_question, answer))

                # 🔹 display chat
                for q, a in st.session_state.chat_history:
                    st.markdown(f"**🧑 You:** {q}")
                    st.markdown(f"**🤖 AI:** {a}")

        except Exception as e:
            st.error(f"❌ Processing failed: {e}")


# -----------------------------
# FOOTER
# -----------------------------
st.markdown("---")
st.markdown("Built by Devansh Mishra 🚀")