from langchain_text_splitters import CharacterTextSplitter
from services.llm_service import call_llm

def ask_from_chapter(chapter_text, question):

    splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_text(chapter_text)

    # 🔥 simple relevance scoring (keyword match)
    ranked_chunks = sorted(
        chunks,
        key=lambda x: sum(word.lower() in x.lower() for word in question.split()),
        reverse=True
    )

    # take top 3 relevant chunks
    context = "\n".join(ranked_chunks[:3])

    prompt = f"""
    You are a helpful teacher.

    Answer the question using ONLY the context below.

    If the answer is not in the context, say:
    "Answer not found in chapter."

    Context:
    {context}

    Question: {question}
    """

    return call_llm(prompt)