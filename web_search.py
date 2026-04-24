from typing import List, Optional
from firecrawl import Firecrawl
import os
from dotenv import load_dotenv

load_dotenv()

FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")

app = Firecrawl(api_key=FIRECRAWL_API_KEY)


# -----------------------------
# 🔍 FIRECRAWL SEARCH
# -----------------------------
def firecrawl_search(query: str, site: str = "", num_results: int = 5) -> List[str]:
    if not FIRECRAWL_API_KEY:
        print("❌ FIRECRAWL_API_KEY missing")
        return []

    try:
        final_query = f"site:{site} {query}" if site else query
        print(f"🔎 Searching: {final_query}")

        results = app.search(final_query + " guide explanation", limit=num_results)

        links = []

        for r in getattr(results, "web", []):
            url = getattr(r, "url", None)

            if url and url.startswith("http"):
                links.append(url)

        return links

    except Exception as e:
        print("❌ Firecrawl search error:", e)
        return []


# -----------------------------
# 🌐 MAIN SEARCH (SAFE WRAPPER)
# -----------------------------
def search_all(query: str, site: str = "", num_results: int = 5) -> List[str]:
    try:
        results = firecrawl_search(query, site, num_results)

        # 🔥 basic filtering
        results = [r for r in results if len(r) > 10]

        return results[:num_results]

    except Exception as e:
        print("❌ search_all error:", e)
        return []


# -----------------------------
# 🎯 GET TOP RESULT
# -----------------------------
def get_top_result(query: str, site: str = "") -> Optional[str]:
    results = search_all(f"{query} tutorial explained", ...)
    return results[0] if results else None


# -----------------------------
# 🎓 COURSE SEARCH (IMPROVED)
# -----------------------------
def search_courses(query: str, num_results: int = 5) -> List[str]:
    platforms = [
        "coursera.org",
        "udemy.com",
        "edx.org",
        "futurelearn.com"
    ]

    results = []

    try:
        for site in platforms:
            res = search_all(f"{query} course", site=site, num_results=2)
            results.extend(res)

        # 🔥 remove duplicates + clean
        unique = list(dict.fromkeys(results))

        return unique[:num_results]

    except Exception as e:
        print("❌ Course search error:", e)
        return []