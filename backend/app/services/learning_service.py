import httpx
from typing import List, Dict, Any, Optional

DEVTO_API_BASE = "https://dev.to/api/articles"

# Pemetaan ID Keterampilan kanonis ke tag resmi Dev.to
SKILL_TO_DEVTO_TAG = {
    "SKL-01": "python",
    "SKL-02": "fastapi",
    "SKL-03": "postgres",
    "SKL-04": "api",
    "SKL-05": "git",
    "SKL-06": "programming",
    "SKL-07": "security",
    "SKL-08": "docker",
    "SKL-09": "redis",
    "SKL-10": "testing",
    "SKL-11": "architecture",
    "SKL-12": "devops",
    # Frontend Tags
    "SKL-13": "html",
    "SKL-14": "css",
    "SKL-15": "javascript",
    "SKL-16": "react",
    "SKL-17": "api",
    "SKL-18": "css",
    "SKL-19": "tailwindcss",
    "SKL-20": "testing",
    "SKL-21": "redux",
    # Data Analyst Tags
    "SKL-22": "sql",
    "SKL-23": "pandas",
    "SKL-24": "datascience",
    "SKL-25": "datascience",
    "SKL-26": "dataviz",
    "SKL-27": "python",
    "SKL-28": "python",
    "SKL-29": "dataengineering"
}

async def fetch_devto_articles(skill_id: str, limit: int = 5) -> List[Dict[str, Any]]:
    """
    Mengambil artikel tutorial dan praktik terbaik dari Dev.to REST API secara live.
    Public REST API, tidak memerlukan API key.
    """
    tag = SKILL_TO_DEVTO_TAG.get(skill_id, "programming")
    timeout = httpx.Timeout(5.0, connect=2.5)
    headers = {"User-Agent": "SkillGap-Analyzer-Learning-Module/1.0"}

    try:
        async with httpx.AsyncClient(headers=headers, timeout=timeout) as client:
            url = f"{DEVTO_API_BASE}?tag={tag}&per_page={limit}&top=30"
            res = await client.get(url)
            if res.status_code == 200:
                raw_articles = res.json()
                articles = []
                for item in raw_articles:
                    articles.append({
                        "id": item.get("id"),
                        "title": item.get("title"),
                        "description": item.get("description"),
                        "url": item.get("url"),
                        "readable_publish_date": item.get("readable_publish_date"),
                        "reading_time_minutes": item.get("reading_time_minutes"),
                        "tags": item.get("tag_list", []),
                        "reactions_count": item.get("public_reactions_count", 0),
                        "author": item.get("user", {}).get("name", "Unknown Developer")
                    })
                return articles
    except Exception as e:
        print(f"[LearningService] Dev.to fetch error: {e}")

    return []
