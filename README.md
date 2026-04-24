# 📚 AI Learning App

An intelligent AI-powered learning system that converts PDFs into structured chapters, quizzes, and adaptive learning experiences.

---

## 🚀 Features

* 📄 Upload PDFs and convert into structured chapters
* 🧠 AI-generated explanations and quizzes
* 🔍 RAG-based question answering
* 📊 Learning analytics dashboard
* 🎯 Adaptive learning (weak topic detection + revision mode)
* 🌐 Web-based learning assistant (articles + courses)

---

## 🧠 Tech Stack

* Python
* Streamlit
* LangChain
* FAISS (Vector Database)
* OpenRouter (LLMs)
* HuggingFace Embeddings

---

## ⚙️ How It Works

1. Upload PDF
2. Text extraction + chunking
3. LLM generates chapters + quizzes
4. FAISS stores embeddings
5. User interacts via:

   * Quiz system
   * Q&A (RAG)
6. System tracks progress and adapts learning

---

## 📊 Adaptive Learning Features

* Weak topic detection
* Difficulty adjustment
* Revision mode
* Performance tracking

---

## 🛠️ Setup

```bash
git clone <repo>
cd AI-Learning-App

pip install -r requirements.txt
```

Create `.env` file:

```
OPENROUTER_API_KEY=your_key
FIRECRAWL_API_KEY=your_key
```

Run:

```bash
streamlit run app.py
```

---

## 🌍 Future Improvements

* User authentication
* Spaced repetition
* Voice-based learning
* Flashcards generation

---

## 👨‍💻 Author

Devansh Mishra
# EDU-app-test
# EDU-app-test
