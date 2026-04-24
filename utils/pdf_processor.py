from PyPDF2 import PdfReader
from sqlalchemy import text

def extract_text(docs):
    full_text = []

    for pdf in docs:
        try:
            reader = PdfReader(pdf)

            for page in reader.pages:
                try:
                    content = page.extract_text()
                    if content:
                        full_text.append(content)
                except Exception:
                    continue  # skip broken page

        except Exception:
            continue  # skip broken file

    text = "\n".join(full_text)
    text = " ".join(text.split())
    return text.strip()