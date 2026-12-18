import json
from datetime import date, datetime, timezone
from typing import List, Optional, Tuple
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import User, JobRole, Skill, LearningResource, LearningPlan, LearningPlanItem, UserSkill
from backend.app.schemas import (
    LearningPlanResponse, LearningPlanItemCreate,
    LearningPlanItemUpdate, LearningPlanItemResponse,
    WikipediaSummaryItem, MicroLessonContent, LearningLessonResponse,
    AssessmentQuestionPublic, CheckpointSubmitRequest, CheckpointSubmitResponse,
    AssessmentQuestionResultItem,
)
from backend.app.engine.assessment_engine import calculate_weighted_mastery
from backend.app.services.lesson_service import (
    get_micro_lesson_content,
    fetch_wikipedia_summary,
    build_module_checkpoint_questions,
)
from backend.app.routes.auth import get_current_active_user as get_current_user

router = APIRouter(prefix="/learning-plans", tags=["Learning Plans"])


def get_or_create_plan(user: User, job_role_id: int, db: Session) -> LearningPlan:
    plan = db.query(LearningPlan).filter_by(user_id=user.id, job_role_id=job_role_id, status="Active").first()
    if not plan:
        job_role = db.query(JobRole).filter_by(id=job_role_id).first()
        plan = LearningPlan(
            user_id=user.id,
            job_role_id=job_role_id,
            title=f"Rencana Belajar {job_role.title if job_role else 'Target'}",
            start_date=date.today(),
            status="Active"
        )
        db.add(plan)
        db.commit()
        db.refresh(plan)
    return plan


def _has_verified_github(db: Session, user_id: int, skill_id: str) -> bool:
    us = db.query(UserSkill).filter_by(user_id=user_id, skill_id=skill_id).first()
    return bool(us and us.verification_status == "Verified")


def _to_plan_item_response(
    item: LearningPlanItem,
    has_verified_github: bool = False,
    profile_synced: bool = False,
    synced_user_level: Optional[int] = None,
    retake_unlocked: bool = False,
) -> LearningPlanItemResponse:
    return LearningPlanItemResponse(
        id=item.id,
        skill_id=item.skill.id,
        canonical_name=item.skill.canonical_name,
        resource_title=item.resource.title if item.resource else "Modul Belajar Terkurasi",
        resource_url=item.resource.resource_url if item.resource else None,
        resource_type=item.resource.resource_type if item.resource else "General",
        target_week=item.target_week,
        status=item.status,
        completion_notes=item.completion_notes,
        evidence_url=item.evidence_url,
        profile_synced=profile_synced,
        synced_user_level=synced_user_level,
        retake_unlocked=retake_unlocked,
        checkpoint_passed=bool(item.checkpoint_passed),
        checkpoint_score=float(item.checkpoint_score) if item.checkpoint_score is not None else None,
        checkpoint_passed_at=item.checkpoint_passed_at,
        has_verified_github=has_verified_github,
    )


def _sync_completed_item_to_profile(
    db: Session,
    user_id: int,
    item: LearningPlanItem,
    now_utc: datetime,
) -> Tuple[bool, Optional[int], bool]:
    """Menyinkronkan penyelesaian modul ke user_skills atau membuka kunci retake Tab 1."""
    user_skill = db.query(UserSkill).filter_by(user_id=user_id, skill_id=item.skill_id).first()
    evidence_link = item.evidence_url.strip() if item.evidence_url and item.evidence_url.strip() else None

    if user_skill:
        # Anti-shortcut: jika sebelumnya gagal Tes Verifikasi (tested_level < 2),
        # penyelesaian modul membuka kunci Tes Ulang tanpa mem-bypass hasil tes.
        if user_skill.tested_level is not None and user_skill.tested_level < 2:
            user_skill.retake_unlocked_at = now_utc
            if evidence_link and evidence_link != user_skill.evidence_url:
                user_skill.evidence_url = evidence_link
                if user_skill.verification_status != "Verified":
                    user_skill.verification_status = "Evidence-Backed"
            user_skill.updated_at = now_utc
            return False, user_skill.tested_level, True

        if user_skill.self_assessed_level < 2:
            user_skill.self_assessed_level = 2
        if evidence_link and evidence_link != user_skill.evidence_url:
            user_skill.evidence_url = evidence_link
            if user_skill.verification_status != "Verified":
                user_skill.verification_status = "Evidence-Backed"
        if not user_skill.experience_notes:
            user_skill.experience_notes = item.completion_notes or "Diselesaikan melalui Rencana Belajar Terarah"
        user_skill.retake_unlocked_at = now_utc
        user_skill.updated_at = now_utc
        return True, user_skill.self_assessed_level, True

    new_us = UserSkill(
        user_id=user_id,
        skill_id=item.skill_id,
        self_assessed_level=2,
        retake_unlocked_at=now_utc,
        experience_notes=item.completion_notes or "Diselesaikan melalui Rencana Belajar Terarah",
        evidence_url=evidence_link,
        verification_status="Evidence-Backed" if evidence_link else "Self-Reported",
    )
    db.add(new_us)
    return True, 2, True


@router.get("", response_model=LearningPlanResponse)
def get_active_learning_plan(
    job_role_id: int = 1,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Mengambil roadmap rencana belajar aktif pengguna untuk target posisi saat ini."""
    plan = get_or_create_plan(current_user, job_role_id, db)
    verified_skill_ids = {
        us.skill_id
        for us in db.query(UserSkill).filter_by(user_id=current_user.id, verification_status="Verified").all()
    }
    item_responses = [
        _to_plan_item_response(item, has_verified_github=(item.skill_id in verified_skill_ids))
        for item in plan.items
    ]

    return LearningPlanResponse(
        id=plan.id,
        title=plan.title,
        job_role_title=plan.job_role.title,
        start_date=plan.start_date,
        target_date=plan.target_date,
        status=plan.status,
        items=item_responses
    )


@router.post("/items", response_model=LearningPlanItemResponse, status_code=status.HTTP_201_CREATED)
def add_item_to_plan(
    payload: LearningPlanItemCreate,
    job_role_id: int = 1,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Menambahkan kesenjangan keterampilan ke dalam rencana belajar aktif."""
    plan = get_or_create_plan(current_user, job_role_id, db)

    skill = db.query(Skill).filter_by(id=payload.skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Keterampilan tidak ditemukan.")

    existing_item = db.query(LearningPlanItem).filter_by(learning_plan_id=plan.id, skill_id=skill.id).first()
    if existing_item:
        raise HTTPException(status_code=400, detail="Keterampilan ini sudah ada dalam rencana belajar Anda.")

    res_id = payload.resource_id
    if not res_id:
        default_res = db.query(LearningResource).filter_by(skill_id=skill.id).first()
        if default_res:
            res_id = default_res.id

    new_item = LearningPlanItem(
        learning_plan_id=plan.id,
        skill_id=skill.id,
        resource_id=res_id,
        target_week=payload.target_week,
        status="To Do",
        completion_notes=payload.completion_notes
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    return _to_plan_item_response(
        new_item,
        has_verified_github=_has_verified_github(db, current_user.id, skill.id),
    )


@router.get("/items/{item_id}/lesson", response_model=LearningLessonResponse)
async def get_learning_item_lesson(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Menyediakan Micro-Lesson terstruktur, ringkasan konseptual live dari Wikimedia REST API,
    tautan sumber resmi LearningResource, serta 3 soal Checkpoint Pemahaman.
    """
    item = db.query(LearningPlanItem).filter_by(id=item_id).first()
    if not item or item.learning_plan.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Item rencana belajar tidak ditemukan.")

    skill = item.skill
    lesson_raw = get_micro_lesson_content(skill.id, skill.canonical_name)
    wiki_data = await fetch_wikipedia_summary(skill.id, skill.canonical_name)

    checkpoint_qs = build_module_checkpoint_questions(db, skill.id, count=3)
    item.checkpoint_payload_json = json.dumps(checkpoint_qs, ensure_ascii=False)
    item.updated_at = datetime.now(timezone.utc)
    db.commit()

    public_qs = [
        AssessmentQuestionPublic(
            index=idx,
            question_id=q["id"],
            difficulty_level=q["difficulty_level"],
            question_type=q.get("question_type", "scenario"),
            question_text=q["question_text"],
            code_snippet=q.get("code_snippet"),
            options=q["options"],
            hint=q["hint"],
            source=q.get("source", "Curated Standard"),
        )
        for idx, q in enumerate(checkpoint_qs)
    ]

    return LearningLessonResponse(
        item_id=item.id,
        skill_id=skill.id,
        canonical_name=skill.canonical_name,
        category=skill.category,
        status=item.status,
        checkpoint_passed=bool(item.checkpoint_passed),
        checkpoint_score=float(item.checkpoint_score) if item.checkpoint_score is not None else None,
        official_resource_title=item.resource.title if item.resource else None,
        official_resource_url=item.resource.resource_url if item.resource else None,
        official_resource_type=item.resource.resource_type if item.resource else None,
        lesson=MicroLessonContent(
            title=lesson_raw["title"],
            summary=lesson_raw["summary"],
            key_concepts=lesson_raw["key_concepts"],
            code_example=lesson_raw.get("code_example"),
            code_caption=lesson_raw.get("code_caption"),
            common_pitfalls=lesson_raw.get("common_pitfalls", []),
        ),
        wikipedia=WikipediaSummaryItem(**wiki_data) if wiki_data else None,
        checkpoint_questions=public_qs,
    )


@router.post("/items/{item_id}/checkpoint", response_model=CheckpointSubmitResponse)
def submit_learning_item_checkpoint(
    item_id: int,
    payload: CheckpointSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Menilai jawaban Checkpoint Pemahaman di Tab 4.
    Jika lulus (>= 2 dari 3 soal benar), modul otomatis disahkan menjadi 'Completed'
    dan menyinkronkan profil / membuka kunci Tes Verifikasi Ulang di Tab 1.
    """
    item = db.query(LearningPlanItem).filter_by(id=item_id).first()
    if not item or item.learning_plan.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Item rencana belajar tidak ditemukan.")

    if not item.checkpoint_payload_json:
        raise HTTPException(
            status_code=400,
            detail="Buka modal 'Pelajari Modul' terlebih dahulu untuk memuat soal Checkpoint.",
        )

    questions = json.loads(item.checkpoint_payload_json)
    if len(payload.answers) != len(questions):
        raise HTTPException(
            status_code=400,
            detail=f"Jumlah jawaban ({len(payload.answers)}) harus sama dengan jumlah soal checkpoint ({len(questions)}).",
        )

    for ans in payload.answers:
        if ans is not None and (ans < 0 or ans > 3):
            raise HTTPException(status_code=400, detail="Pilihan jawaban tidak valid.")

    eval_res = calculate_weighted_mastery(questions, payload.answers)
    passed = eval_res.correct_count >= min(2, eval_res.total_questions)
    now_utc = datetime.now(timezone.utc)
    pct_correct = round((eval_res.correct_count / eval_res.total_questions) * 100.0, 2) if eval_res.total_questions > 0 else 0.0

    profile_synced = False
    synced_user_level = None
    retake_unlocked = False

    if passed:
        item.checkpoint_passed = 1
        item.checkpoint_score = pct_correct
        item.checkpoint_passed_at = now_utc
        item.status = "Completed"
        profile_synced, synced_user_level, retake_unlocked = _sync_completed_item_to_profile(
            db, current_user.id, item, now_utc
        )
        msg = (
            f"Lulus Checkpoint ({eval_res.correct_count}/{eval_res.total_questions} benar)! "
            f"Modul {item.skill.canonical_name} disahkan Completed."
        )
    else:
        if item.status == "To Do":
            item.status = "In Progress"
        msg = (
            f"Belum lulus Checkpoint ({eval_res.correct_count}/{eval_res.total_questions} benar, minimal 2 benar). "
            f"Pelajari pembahasan di bawah dan coba ulangi modul."
        )

    item.updated_at = now_utc
    db.commit()
    db.refresh(item)

    return CheckpointSubmitResponse(
        item_id=item.id,
        skill_id=item.skill_id,
        canonical_name=item.skill.canonical_name,
        passed=passed,
        correct_count=eval_res.correct_count,
        total_questions=eval_res.total_questions,
        percentage_score=pct_correct,
        item_status=item.status,
        profile_synced=profile_synced,
        synced_user_level=synced_user_level,
        retake_unlocked=retake_unlocked,
        message=msg,
        results=[AssessmentQuestionResultItem(**r) for r in eval_res.question_results],
    )


@router.put("/items/{item_id}", response_model=LearningPlanItemResponse)
def update_plan_item(
    item_id: int,
    payload: LearningPlanItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Memperbarui status pengerjaan modul belajar ('To Do', 'In Progress', 'Completed') dan bukti penyelesaian.
    Bila `require_learning_proof=True`, status 'Completed' mewajibkan lulus Checkpoint Modul atau GitHub Verified.
    """
    item = db.query(LearningPlanItem).filter_by(id=item_id).first()
    if not item or item.learning_plan.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Item rencana belajar tidak ditemukan.")

    verified_github = _has_verified_github(db, current_user.id, item.skill_id)
    if (
        payload.status == "Completed"
        and payload.require_learning_proof
        and not item.checkpoint_passed
        and not verified_github
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                f"Untuk menandai modul '{item.skill.canonical_name}' Completed, selesaikan dulu "
                f"'Pelajari Modul & Checkpoint' (minimal 2/3 benar) atau verifikasi repositori GitHub Anda."
            ),
        )

    if payload.status:
        item.status = payload.status
    if payload.completion_notes is not None:
        item.completion_notes = payload.completion_notes
    if payload.evidence_url is not None:
        cleaned_ev = payload.evidence_url.strip()
        item.evidence_url = cleaned_ev or None

    profile_synced = False
    synced_user_level = None
    retake_unlocked = False

    if item.status == "Completed" and payload.sync_to_profile:
        now_utc = datetime.now(timezone.utc)
        profile_synced, synced_user_level, retake_unlocked = _sync_completed_item_to_profile(
            db, current_user.id, item, now_utc
        )

    item.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(item)

    return _to_plan_item_response(
        item,
        has_verified_github=verified_github,
        profile_synced=profile_synced,
        synced_user_level=synced_user_level,
        retake_unlocked=retake_unlocked,
    )


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_plan_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Menghapus item dari rencana belajar."""
    item = db.query(LearningPlanItem).filter_by(id=item_id).first()
    if not item or item.learning_plan.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Item rencana belajar tidak ditemukan.")
    db.delete(item)
    db.commit()
    return None
