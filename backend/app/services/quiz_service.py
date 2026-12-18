"""Layanan orkestrasi asesmen keterampilan, kelayakan retake, dan integrasi opsional QuizAPI.io."""

import json
import math
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional, Set, Tuple
import httpx
from sqlalchemy.orm import Session
from backend.app.config import settings
from backend.app.models import Skill, UserSkill, SkillQuestion, SkillTestAttempt

QUIZAPI_BASE_URL = "https://quizapi.io/api/v1/questions"

# Pemetaan skill kanonis ke kategori/tag yang tersedia di QuizAPI.io
SKILL_TO_QUIZAPI_TAG: Dict[str, Dict[str, str]] = {
    "SKL-01": {"category": "Code", "tags": "Python"},
    "SKL-03": {"category": "SQL", "tags": "PostgreSQL"},
    "SKL-05": {"category": "DevOps", "tags": "Git"},
    "SKL-08": {"category": "Docker", "tags": "Docker"},
    "SKL-12": {"category": "Linux", "tags": "Linux"},
    "SKL-13": {"category": "Code", "tags": "HTML"},
    "SKL-15": {"category": "Code", "tags": "JavaScript"},
    "SKL-16": {"category": "Code", "tags": "React"},
    "SKL-22": {"category": "SQL", "tags": "SQL"},
}


def _as_utc(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def load_curated_questions_for_skill(db: Session, skill_id: str) -> List[Dict[str, Any]]:
    rows = db.query(SkillQuestion).filter_by(skill_id=skill_id).all()
    results = []
    for row in rows:
        results.append({
            "id": row.id,
            "skill_id": row.skill_id,
            "difficulty_level": row.difficulty_level,
            "question_type": row.question_type,
            "question_text": row.question_text,
            "code_snippet": row.code_snippet,
            "options": json.loads(row.options_json),
            "correct_option_index": row.correct_option_index,
            "hint": row.hint,
            "explanation": row.explanation,
            "source": row.source,
        })
    return results


def collect_seen_question_ids(db: Session, user_id: int, skill_id: str) -> Set[str]:
    attempts = (
        db.query(SkillTestAttempt)
        .filter_by(user_id=user_id, skill_id=skill_id)
        .order_by(SkillTestAttempt.id.desc())
        .limit(10)
        .all()
    )
    seen: Set[str] = set()
    for att in attempts:
        try:
            payload = json.loads(att.questions_payload_json or "[]")
            for q in payload:
                qid = q.get("id")
                if qid:
                    seen.add(qid)
        except json.JSONDecodeError:
            continue
    return seen


def check_verification_eligibility(
    db: Session,
    user_id: int,
    skill_id: str,
) -> Dict[str, Any]:
    """Menentukan apakah pengguna boleh memulai Mode Tes Verifikasi untuk skill ini."""
    skill = db.query(Skill).filter_by(id=skill_id).first()
    user_skill = db.query(UserSkill).filter_by(user_id=user_id, skill_id=skill_id).first()
    curated_count = db.query(SkillQuestion).filter_by(skill_id=skill_id).count()

    last_verif = (
        db.query(SkillTestAttempt)
        .filter_by(user_id=user_id, skill_id=skill_id, mode="verification", status="completed")
        .order_by(SkillTestAttempt.completed_at.desc(), SkillTestAttempt.id.desc())
        .first()
    )

    can_take = True
    blocked_reason = None
    remaining_minutes = None
    has_roadmap_unlock = False

    if not user_skill:
        can_take = False
        blocked_reason = "Tambahkan skill ini ke Profil Anda terlebih dahulu sebelum mengambil Tes Verifikasi."
    elif last_verif is not None:
        last_completed = _as_utc(last_verif.completed_at or last_verif.started_at)
        unlocked_at = _as_utc(user_skill.retake_unlocked_at)

        if unlocked_at and last_completed and unlocked_at > last_completed:
            has_roadmap_unlock = True
            can_take = True
        elif settings.QUIZ_RETAKE_COOLDOWN_MINUTES > 0 and last_completed:
            now_utc = datetime.now(timezone.utc)
            cooldown_delta = timedelta(minutes=settings.QUIZ_RETAKE_COOLDOWN_MINUTES)
            unlock_time = last_completed + cooldown_delta
            if now_utc < unlock_time:
                remaining_sec = (unlock_time - now_utc).total_seconds()
                remaining_minutes = max(1, math.ceil(remaining_sec / 60.0))
                can_take = False
                hours = remaining_minutes // 60
                mins = remaining_minutes % 60
                wait_str = f"{hours} jam {mins} menit" if hours > 0 else f"{mins} menit"
                blocked_reason = (
                    f"Uji Verifikasi ulang sedang dalam masa jeda ({wait_str} tersisa). "
                    f"Selesaikan modul {skill.canonical_name if skill else skill_id} di Tab 4 (Rencana Belajar) "
                    f"untuk membuka uji ulang segera, atau gunakan Mode Latihan Terbimbing kapan saja."
                )

    return {
        "skill_id": skill_id,
        "canonical_name": skill.canonical_name if skill else skill_id,
        "in_user_profile": user_skill is not None,
        "self_assessed_level": user_skill.self_assessed_level if user_skill else None,
        "tested_level": user_skill.tested_level if user_skill else None,
        "last_test_score": float(user_skill.last_test_score) if (user_skill and user_skill.last_test_score is not None) else None,
        "can_take_verification": can_take,
        "retake_blocked_reason": blocked_reason,
        "cooldown_remaining_minutes": remaining_minutes,
        "has_roadmap_unlock": has_roadmap_unlock,
        "total_curated_questions": curated_count,
        "quizapi_configured": bool(settings.QUIZAPI_KEY),
    }


async def fetch_quizapi_questions(skill_id: str, limit: int = 1) -> List[Dict[str, Any]]:
    """
    Integrasi opsional ke QuizAPI.io jika QUIZAPI_KEY diset di .env dan skill memiliki tag pemetaan.
    Selalu mengembalikan [] secara aman apabila key kosong, tag tidak ada, atau API gagal.
    """
    api_key = (settings.QUIZAPI_KEY or "").strip()
    mapping = SKILL_TO_QUIZAPI_TAG.get(skill_id)
    if not api_key or not mapping:
        return []

    timeout = httpx.Timeout(4.0, connect=2.0)
    headers = {"X-Api-Key": api_key, "Accept": "application/json"}
    params = {
        "category": mapping["category"],
        "tags": mapping["tags"],
        "limit": limit,
    }

    try:
        async with httpx.AsyncClient(headers=headers, timeout=timeout) as client:
            res = await client.get(QUIZAPI_BASE_URL, params=params)
            if res.status_code != 200:
                return []
            raw_items = res.json()
            if not isinstance(raw_items, list):
                return []

            normalized: List[Dict[str, Any]] = []
            diff_map = {"Easy": 1, "Medium": 2, "Hard": 3, "Expert": 4}
            for item in raw_items:
                if item.get("multiple_correct_answers") == "true":
                    continue
                answers_dict = item.get("answers") or {}
                correct_dict = item.get("correct_answers") or {}
                options: List[str] = []
                correct_idx: Optional[int] = None

                for key in ("answer_a", "answer_b", "answer_c", "answer_d"):
                    text_opt = answers_dict.get(key)
                    if text_opt:
                        idx = len(options)
                        options.append(str(text_opt))
                        if correct_dict.get(f"{key}_correct") == "true":
                            correct_idx = idx

                if len(options) == 4 and correct_idx is not None:
                    normalized.append({
                        "id": f"QUIZAPI-{item.get('id')}",
                        "skill_id": skill_id,
                        "difficulty_level": diff_map.get(item.get("difficulty") or "Medium", 2),
                        "question_type": "scenario",
                        "question_text": item.get("question") or "",
                        "code_snippet": None,
                        "options": options,
                        "correct_option_index": correct_idx,
                        "hint": item.get("tip") or "Analisis tiap opsi berdasarkan konsep inti teknologi ini.",
                        "explanation": item.get("explanation") or "Soal pengayaan eksternal dari QuizAPI.io.",
                        "source": "QuizAPI.io",
                    })
            return normalized
    except Exception:
        return []
