# Edu-cap.ai Learning App

A polished AI learning platform that transforms PDF study material into chapters, quizzes, and interactive topic exploration.

## Project Structure

- `api_server.py`: FastAPI backend powering document processing, quiz generation, and topic exploration APIs.
- `frontend/`: React + Vite frontend with the new simplified homepage and learning UI.
- `app.py` / `main.py`: Legacy Streamlit entry points for the original interface.

## Key Features

* 📄 Upload PDFs and convert into structured chapters
* 🧠 AI-generated explanations and quizzes
* 🔍 RAG-based question answering
* 📊 Learning analytics dashboard
* 🎯 Adaptive learning (weak topic detection + revision mode)
* 🌐 Web-based learning assistant (articles + courses)

## 🧠 Tech Stack
- Python 3.10+
- Node.js 18+ and npm
- Create a local Python virtual environment for backend dependencies
* Python
* Streamlit
* LangChain
* FAISS (Vector Database)
* OpenRouter (LLMs)
* HuggingFace Embeddings

## Environment Variables

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=your_key
FIRECRAWL_API_KEY=your_key
```

## Run Backend

From the project root:

```bash
pip install -r requirements.txt
uvicorn api_server:app --reload
```

Then open:

- `http://127.0.0.1:8000`
- Health check: `http://127.0.0.1:8000/api/health`

## Run Frontend

From `frontend/`:

```bash
cd frontend
npm install
npm run dev
```

Open the app at:

- `http://127.0.0.1:5173`

The frontend proxies API requests to the backend via Vite config.

## Legacy Streamlit UI

If you want the original UI, run one of these from the project root:

```bash
streamlit run main.py
```

or

```bash
streamlit run app.py
```

## Cleanup and GitHub Readiness

- Local Python environments are excluded from source control.
- Logs, temporary files, and OS artifacts are ignored.
- The frontend now includes a polished `package.json` manifest for React development.

## API Endpoints

- `GET /api/health`
- `GET /api/dashboard`
- `POST /api/process-pdf`
- `POST /api/quiz/submit`
- `POST /api/ask`
