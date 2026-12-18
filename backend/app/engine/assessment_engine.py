"""Engine pemilihan soal adaptif, pengacakan opsi, dan skoring Weighted Mastery."""

import random
from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Set
from backend.app.data.question_bank import maybe_generate_parameterized_variant


@dataclass
class AssessmentEvaluation:
    weighted_score: int
    max_weighted_score: int
    percentage_score: float
    assessed_level: int
    correct_count: int
    total_questions: int
    question_results: List[Dict[str, Any]]


def shuffle_question_options(
    question: Dict[str, Any],
    rng: Optional[random.Random] = None,
) -> Dict[str, Any]:
    """Mengacak urutan opsi A/B/C/D tanpa merusak indeks jawaban yang benar."""
    r = rng or random.Random()
    options = list(question["options"])
    correct_idx = int(question["correct_option_index"])
    indexed = list(enumerate(options))
    r.shuffle(indexed)

    new_options = [opt for _, opt in indexed]
    new_correct_idx = next(
        new_i for new_i, (orig_i, _) in enumerate(indexed) if orig_i == correct_idx
    )

    copied = dict(question)
    copied["options"] = new_options
    copied["correct_option_index"] = new_correct_idx
    return copied


def select_questions_for_session(
    skill_questions: List[Dict[str, Any]],
    seen_question_ids: Optional[Set[str]] = None,
    skill_id: Optional[str] = None,
    prefer_dynamic: bool = False,
    rng: Optional[random.Random] = None,
) -> List[Dict[str, Any]]:
    """Memilih 1 soal berjenjang untuk setiap level (1..4) secara adil & anti-hafalan.

    - Memprioritaskan soal yang belum pernah dilihat pengguna (`seen_question_ids`).
    - Jika `prefer_dynamic=True` (misal saat retake atau variasi kode), menyisipkan
      soal varian berparameter jika tersedia untuk level tersebut.
    - Mengacak posisi opsi jawaban setiap soal agar posisi huruf tidak bisa dihafal.
    """
    r = rng or random.Random()
    seen = seen_question_ids or set()
    selected: List[Dict[str, Any]] = []

    for lvl in (1, 2, 3, 4):
        if prefer_dynamic and skill_id:
            dyn = maybe_generate_parameterized_variant(skill_id, lvl, r)
            if dyn is not None:
                selected.append(shuffle_question_options(dyn, r))
                continue

        candidates = [q for q in skill_questions if int(q["difficulty_level"]) == lvl]
        if not candidates:
            continue

        unseen = [q for q in candidates if q["id"] not in seen]
        pool = unseen if unseen else candidates
        chosen = r.choice(pool)
        selected.append(shuffle_question_options(chosen, r))

    return selected


def map_normalized_score_to_level(normalized_score_10: float) -> int:
    """Memetakan skor berbobot (skala 0..10) ke level kemahiran 1..4.

    - 0..2  -> Level 1 (Hanya Konsep)
    - 3..5  -> Level 2 (Praktisi Terbimbing)
    - 6..8  -> Level 3 (Praktisi Mandiri)
    - 9..10 -> Level 4 (Mahir)
    """
    if normalized_score_10 >= 9:
        return 4
    if normalized_score_10 >= 6:
        return 3
    if normalized_score_10 >= 3:
        return 2
    return 1


def calculate_weighted_mastery(
    rendered_questions: List[Dict[str, Any]],
    selected_indices: List[Optional[int]],
) -> AssessmentEvaluation:
    """Menghitung skor Weighted Mastery dan breakdown pembahasan per soal."""
    weighted_score = 0
    max_weighted_score = 0
    correct_count = 0
    question_results: List[Dict[str, Any]] = []

    for idx, q in enumerate(rendered_questions):
        diff = int(q["difficulty_level"])
        max_weighted_score += diff
        chosen = selected_indices[idx] if idx < len(selected_indices) else None
        correct_idx = int(q["correct_option_index"])
        is_correct = chosen is not None and int(chosen) == correct_idx

        if is_correct:
            weighted_score += diff
            correct_count += 1

        options = q["options"]
        chosen_text = options[chosen] if chosen is not None and 0 <= chosen < len(options) else None
        correct_text = options[correct_idx]

        question_results.append({
            "question_id": q["id"],
            "difficulty_level": diff,
            "question_text": q["question_text"],
            "code_snippet": q.get("code_snippet"),
            "selected_option_index": chosen,
            "selected_option_text": chosen_text,
            "correct_option_index": correct_idx,
            "correct_option_text": correct_text,
            "is_correct": is_correct,
            "earned_weight": diff if is_correct else 0,
            "max_weight": diff,
            "explanation": q["explanation"],
            "source": q.get("source", "Curated Standard"),
        })

    total_questions = len(rendered_questions)
    if max_weighted_score > 0:
        normalized_10 = (weighted_score / max_weighted_score) * 10.0
        percentage_score = round((weighted_score / max_weighted_score) * 100.0, 2)
    else:
        normalized_10 = 0.0
        percentage_score = 0.0

    assessed_level = map_normalized_score_to_level(normalized_10)

    return AssessmentEvaluation(
        weighted_score=weighted_score,
        max_weighted_score=max_weighted_score,
        percentage_score=percentage_score,
        assessed_level=assessed_level,
        correct_count=correct_count,
        total_questions=total_questions,
        question_results=question_results,
    )
