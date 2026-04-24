from bs4 import BeautifulSoup
from firecrawl import Firecrawl
from dotenv import load_dotenv
import os

# Load environment
load_dotenv()

FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")

app = Firecrawl(api_key=FIRECRAWL_API_KEY)


# -----------------------------
# 🔗 NORMALIZE URL
# -----------------------------
def normalize_url(url: str) -> str:
    if not url:
        return ""

    url = url.strip()

    if not url.startswith("http"):
        url = "https://" + url

    return url


# -----------------------------
# 🌐 SCRAPE WEBSITE (Firecrawl only)
# -----------------------------
def scrape_website(url: str) -> str:
    if not FIRECRAWL_API_KEY:
        print("❌ Missing Firecrawl API key")
        return ""

    url = normalize_url(url)

    try:
        result = app.scrape(url)

        # Prefer markdown
        if hasattr(result, "markdown") and result.markdown:
            return result.markdown[:8000]

        # fallback to html
        if hasattr(result, "html") and result.html:
            return result.html[:8000]

    except Exception as e:
        print("❌ Scraping error:", e)

    return ""


# -----------------------------
# 🧹 CLEAN CONTENT
# -----------------------------
def clean_body_content(raw_content: str) -> str:
    if not raw_content:
        return ""

    soup = BeautifulSoup(raw_content, "html.parser")

    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    text = soup.get_text(separator=" ")

    # Remove extra spaces
    text = " ".join(text.split())

    return text[:2500]  # limit for LLM


# -----------------------------
# 🎯 FULL PIPELINE
# -----------------------------
def scrape_and_clean(url: str) -> str:
    raw = scrape_website(url)

    if not raw:
        return ""

    return clean_body_content(raw)