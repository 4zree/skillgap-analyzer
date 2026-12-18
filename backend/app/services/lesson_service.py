"""Layanan Micro-Lesson Tab 4, integrasi Wikimedia REST API, dan Checkpoint Pemahaman."""

import random
from typing import Dict, Any, List, Optional
import httpx
from sqlalchemy.orm import Session
from backend.app.data.micro_lessons import MICRO_LESSONS
from backend.app.engine.assessment_engine import shuffle_question_options
from backend.app.services.quiz_service import load_curated_questions_for_skill

WIKIMEDIA_USER_AGENT = "SkillGapAnalyzer/1.0 (https://github.com/skillgap-analyzer; capstone@skillgap.local)"


def get_micro_lesson_content(skill_id: str, skill_name: str) -> Dict[str, Any]:
    lesson = MICRO_LESSONS.get(skill_id)
    if lesson:
        return lesson
    return {
        "title": f"Modul Dasar {skill_name}",
        "summary": f"Pelajari konsep inti, pola penggunaan praktis, dan kesalahan umum pada {skill_name}.",
        "key_concepts": [
            f"Pahami peran utama dan kasus penggunaan {skill_name}.",
            f"Latih implementasi dasar {skill_name} melalui mini proyek atau referensi resmi.",
        ],
        "code_example": None,
        "code_caption": None,
        "common_pitfalls": [
            "Mengabaikan praktik terbaik dasar dan penanganan error saat implementasi.",
        ],
        "wiki_title_id": skill_name.replace(" ", "_"),
        "wiki_title_en": skill_name.replace(" ", "_"),
    }


async def fetch_wikipedia_summary(skill_id: str, skill_name: str) -> Optional[Dict[str, Any]]:
    """
    Mengambil ringkasan konseptual resmi dari Wikimedia REST API (gratis tanpa API key).
    Mencoba Wikipedia bahasa Indonesia terlebih dahulu lalu fallback ke bahasa Inggris.
    """
    lesson = get_micro_lesson_content(skill_id, skill_name)
    candidates = [
        ("id", lesson.get("wiki_title_id")),
        ("en", lesson.get("wiki_title_en")),
    ]
    headers = {
        "User-Agent": WIKIMEDIA_USER_AGENT,
        "Accept": "application/json",
    }
    timeout = httpx.Timeout(3.5, connect=2.0)

    try:
        async with httpx.AsyncClient(headers=headers, timeout=timeout, follow_redirects=True) as client:
            for lang, title in candidates:
                if not title:
                    continue
                url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{title}"
                res = await client.get(url)
                if res.status_code == 200:
                    data = res.json()
                    extract = (data.get("extract") or "").strip()
                    if extract:
                        page_url = (
                            (data.get("content_urls") or {}).get("desktop", {}).get("page")
                            or f"https://{lang}.wikipedia.org/wiki/{title}"
                        )
                        return {
                            "title": data.get("title") or skill_name,
                            "extract": extract,
                            "language": lang.upper(),
                            "url": page_url,
                            "source": f"Wikimedia REST API ({lang}.wikipedia.org)",
                        }
    except Exception:
        return None
    return None


def build_module_checkpoint_questions(
    db: Session,
    skill_id: str,
    count: int = 3,
    rng: Optional[random.Random] = None,
) -> List[Dict[str, Any]]:
    """Memilih 3 soal terkurasi (Level 1, 2, 3) untuk Checkpoint Pemahaman di Tab 4."""
    r = rng or random.Random()
    all_qs = load_curated_questions_for_skill(db, skill_id)
    selected: List[Dict[str, Any]] = []
    for lvl in (1, 2, 3):
        pool = [q for q in all_qs if int(q["difficulty_level"]) == lvl]
        if pool:
            selected.append(shuffle_question_options(r.choice(pool), r))
    return selected[:count]
