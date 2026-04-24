from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

from services.llm_service import call_llm


# -----------------------------
# 1. EMBEDDING MODEL
# -----------------------------
EMBEDDINGS = None


def get_embeddings():
    global EMBEDDINGS

    if EMBEDDINGS is None:
        try:
            EMBEDDINGS = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
        except ImportError as exc:
            raise RuntimeError(
                "RAG setup requires the 'sentence-transformers' package. "
                "Install project dependencies with `pip install -r requirements.txt` "
                "or run `pip install sentence-transformers`."
            ) from exc

    return EMBEDDINGS


# -----------------------------
# 2. BUILD VECTOR DB
# -----------------------------
def build_vector_db(text):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_text(text)

    db = FAISS.from_texts(chunks, get_embeddings())
    return db


# -----------------------------
# 3. SAVE DB IN MEMORY
# -----------------------------
VECTOR_DB = None


def load_document(text):
    global VECTOR_DB
    VECTOR_DB = build_vector_db(text)
    return "Document indexed successfully"


# -----------------------------
# 4. ASK QUESTION (RAG CORE)
# -----------------------------
def ask_question(question):
    global VECTOR_DB

    if VECTOR_DB is None:
        return "Please upload and process PDF first."

    docs = VECTOR_DB.similarity_search(question, k=4)

    context = "\n\n".join([d.page_content for d in docs])

    prompt = f"""
You are an expert AI tutor.

Follow this structure STRICTLY and return as CLEAN TEXT (NOT JSON):

---------------------

📌 Direct Answer:
<short answer>

📖 Explanation:
<detailed explanation>

🧠 Key Points:
- point 1
- point 2

🗺️ Mind Map:
Main Topic
 ├── Subtopic 1
 ├── Subtopic 2

📚 Source:
<context / general knowledge>

---------------------

RULES:
- DO NOT return JSON
- DO NOT use curly braces
- Return clean readable text

---------------------

CONTEXT:
{context}

QUESTION:
{question}
"""

    return call_llm(prompt)
