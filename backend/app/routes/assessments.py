"""Router endpoint untuk Asesmen Keterampilan Terbimbing (Mode Latihan & Tes Verifikasi)."""

import json
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import User, Skill, UserSkill, SkillTestAttempt
from backend.app.schemas import (
    AssessmentEligibilityResponse,
    AssessmentStartRequest,
    AssessmentQuestionPublic,
    AssessmentSessionResponse,
    PracticeCheckRequest,
    PracticeCheckResponse,
    AssessmentSubmitRequest,
    AssessmentSubmitResponse,
    AssessmentQuestionResultItem,
    AssessmentHistoryItem,
)
from backend.app.engine.assessment_engine import (
    select_questions_for_session,
    calculate_weighted_mastery,
    shuffle_question_options,
)
from backend.app.services.quiz_service import (
    load_curated_questions_for_skill,
    collect_seen_question_ids,
    check_verification_eligibility,
    fetch_quizapi_questions,
)
from backend.app.routes.auth import get_current_active_user as get_current_user

router = APIRouter(prefix="/assessments", tags=["Skill Assessments"])


def _get_skill_or_404(db: Session, skill_id: str) -> Skill:
    skill = db.query(Skill).filter_by(id=skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail=f"Keterampilan '{skill_id}' tidak ditemukan.")
    return skill


@router.get("/{skill_id}/eligibility", response_model=AssessmentEligibilityResponse)
def get_assessment_eligibility(
    skill_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Memeriksa status hasil tes terakhir dan kelayakan mengambil Tes Verifikasi ulang."""
    _get_skill_or_404(db, skill_id)
    info = check_verification_eligibility(db, current_user.id, skill_id)
    return AssessmentEligibilityResponse(**info)


@router.post("/{skill_id}/start", response_model=AssessmentSessionResponse, status_code=status.HTTP_201_CREATED)
async def start_assessment_session(
    skill_id: str,
    req: AssessmentStartRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Memulai sesi asesmen untuk suatu keterampilan:
    - mode='practice': bebas diulang kapan saja, menyediakan hint & cek jawaban instan, tidak mengubah Tab 3.
    - mode='verification': mengikuti aturan kelayakan retake, menyembunyikan hint/pembahasan sampai submit, dan hasilnya memperbarui Tab 3.
    """
    skill = _get_skill_or_404(db, skill_id)

    if req.mode == "verification":
        elig = check_verification_eligibility(db, current_user.id, skill_id)
        if not elig["can_take_verification"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=elig["retake_blocked_reason"] or "Belum memenuhi syarat untuk Tes Verifikasi ulang.",
            )

    all_questions = load_curated_questions_for_skill(db, skill_id)
    if not all_questions:
        raise HTTPException(status_code=404, detail="Bank soal belum tersedia untuk keterampilan ini.")

    seen_ids = collect_seen_question_ids(db, current_user.id, skill_id)
    has_prior = len(seen_ids) > 0

    selected = select_questions_for_session(
        skill_questions=all_questions,
        seen_question_ids=seen_ids,
        skill_id=skill_id,
        prefer_dynamic=(has_prior and req.mode == "verification"),
    )

    # Opsional pengayaan 1 soal dari QuizAPI.io bila diminta & API key aktif
    if req.include_external:
        ext_questions = await fetch_quizapi_questions(skill_id, limit=1)
        if ext_questions:
            ext_q = shuffle_question_options(ext_questions[0])
            target_lvl = ext_q["difficulty_level"]
            for i, q in enumerate(selected):
                if q["difficulty_level"] == target_lvl:
                    selected[i] = ext_q
                    break

    attempt = SkillTestAttempt(
        user_id=current_user.id,
        skill_id=skill_id,
        mode=req.mode,
        status="in_progress",
        questions_payload_json=json.dumps(selected, ensure_ascii=False),
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    public_questions = [
        AssessmentQuestionPublic(
            index=idx,
            question_id=q["id"],
            difficulty_level=q["difficulty_level"],
            question_type=q.get("question_type", "scenario"),
            question_text=q["question_text"],
            code_snippet=q.get("code_snippet"),
            options=q["options"],
            hint=q["hint"] if req.mode == "practice" else None,
            source=q.get("source", "Curated Standard"),
        )
        for idx, q in enumerate(selected)
    ]

    return AssessmentSessionResponse(
        attempt_id=attempt.id,
        skill_id=skill.id,
        canonical_name=skill.canonical_name,
        mode=attempt.mode,
        questions=public_questions,
    )


@router.post("/attempts/{attempt_id}/check", response_model=PracticeCheckResponse)
def check_practice_question(
    attempt_id: int,
    payload: PracticeCheckRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Memeriksa jawaban satu soal langsung di Mode Latihan Terbimbing (gaya NetAcad/Neo4j)."""
    attempt = db.query(SkillTestAttempt).filter_by(id=attempt_id).first()
    if not attempt or attempt.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Sesi asesmen tidak ditemukan.")

    if attempt.mode != "practice":
        raise HTTPException(
            status_code=400,
            detail="Pemeriksaan jawaban per soal hanya tersedia pada Mode Latihan Terbimbing.",
        )

    questions = json.loads(attempt.questions_payload_json)
    if payload.question_index >= len(questions):
        raise HTTPException(status_code=400, detail="Indeks soal tidak valid.")

    q = questions[payload.question_index]
    correct_idx = int(q["correct_option_index"])
    return PracticeCheckResponse(
        is_correct=(payload.selected_option_index == correct_idx),
        correct_option_index=correct_idx,
        explanation=q["explanation"],
    )


@router.post("/attempts/{attempt_id}/submit", response_model=AssessmentSubmitResponse)
def submit_assessment_attempt(
    attempt_id: int,
    payload: AssessmentSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Menilai seluruh jawaban sesi asesmen dan memperbarui tested_level bila mode='verification'."""
    attempt = db.query(SkillTestAttempt).filter_by(id=attempt_id).first()
    if not attempt or attempt.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Sesi asesmen tidak ditemukan.")

    if attempt.status == "completed":
        raise HTTPException(status_code=400, detail="Sesi asesmen ini sudah diselesaikan sebelumnya.")

    questions = json.loads(attempt.questions_payload_json)
    if len(payload.answers) != len(questions):
        raise HTTPException(
            status_code=400,
            detail=f"Jumlah jawaban ({len(payload.answers)}) harus sama dengan jumlah soal ({len(questions)}).",
        )

    for ans in payload.answers:
        if ans is not None and (ans < 0 or ans > 3):
            raise HTTPException(status_code=400, detail="Pilihan jawaban harus di antara indeks 0 s/d 3.")

    eval_res = calculate_weighted_mastery(questions, payload.answers)
    now_utc = datetime.now(timezone.utc)

    attempt.answers_json = json.dumps(payload.answers)
    attempt.weighted_score = eval_res.weighted_score
    attempt.max_weighted_score = eval_res.max_weighted_score
    attempt.percentage_score = eval_res.percentage_score
    attempt.assessed_level = eval_res.assessed_level
    attempt.status = "completed"
    attempt.completed_at = now_utc

    user_skill = db.query(UserSkill).filter_by(user_id=current_user.id, skill_id=attempt.skill_id).first()
    claimed_level = user_skill.self_assessed_level if user_skill else None
    prev_tested = user_skill.tested_level if user_skill else None
    new_tested = prev_tested

    if attempt.mode == "verification" and user_skill:
        user_skill.tested_level = eval_res.assessed_level
        user_skill.last_test_score = eval_res.percentage_score
        user_skill.last_tested_at = now_utc
        # Konsumsi tiket unlock dari Tab 4 jika ada
        user_skill.retake_unlocked_at = None
        user_skill.updated_at = now_utc
        new_tested = eval_res.assessed_level

        if eval_res.assessed_level >= 2:
            if claimed_level is not None and eval_res.assessed_level < claimed_level:
                impact_summary = (
                    f"Klaim Anda Level {claimed_level}, hasil Tes Verifikasi adalah Level {eval_res.assessed_level}. "
                    f"Di Tab 3 skill tetap berstatus Matched dengan catatan terverifikasi Level {eval_res.assessed_level}."
                )
            else:
                impact_summary = (
                    f"Selamat! Skill terverifikasi pada Level {eval_res.assessed_level} dan di Tab 3 berstatus Matched."
                )
        else:
            impact_summary = (
                f"Hasil Tes Verifikasi menunjukkan Level 1 ({eval_res.percentage_score}%). "
                f"Di Tab 3 status skill ini menjadi Needs Verification; selesaikan modul di Tab 4 untuk membuka Tes Ulang."
            )
    else:
        impact_summary = (
            f"Mode Latihan selesai dengan skor {eval_res.percentage_score}% (setara Level {eval_res.assessed_level}). "
            f"Mode Latihan tidak mengubah skor maupun status Tab 3."
        )

    db.commit()
    skill = db.query(Skill).filter_by(id=attempt.skill_id).first()

    return AssessmentSubmitResponse(
        attempt_id=attempt.id,
        skill_id=attempt.skill_id,
        canonical_name=skill.canonical_name if skill else attempt.skill_id,
        mode=attempt.mode,
        weighted_score=eval_res.weighted_score,
        max_weighted_score=eval_res.max_weighted_score,
        percentage_score=eval_res.percentage_score,
        assessed_level=eval_res.assessed_level,
        correct_count=eval_res.correct_count,
        total_questions=eval_res.total_questions,
        claimed_level=claimed_level,
        previous_tested_level=prev_tested,
        new_tested_level=new_tested,
        tab3_impact_summary=impact_summary,
        results=[AssessmentQuestionResultItem(**r) for r in eval_res.question_results],
    )


@router.get("/{skill_id}/history", response_model=List[AssessmentHistoryItem])
def get_assessment_history(
    skill_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mengambil riwayat percobaan latihan & tes verifikasi pengguna untuk skill tertentu."""
    _get_skill_or_404(db, skill_id)
    rows = (
        db.query(SkillTestAttempt)
        .filter_by(user_id=current_user.id, skill_id=skill_id)
        .order_by(SkillTestAttempt.id.desc())
        .limit(15)
        .all()
    )
    return [
        AssessmentHistoryItem(
            id=r.id,
            skill_id=r.skill_id,
            mode=r.mode,
            status=r.status,
            percentage_score=float(r.percentage_score) if r.percentage_score is not None else None,
            assessed_level=r.assessed_level,
            started_at=r.started_at,
            completed_at=r.completed_at,
        )
        for r in rows
    ]
