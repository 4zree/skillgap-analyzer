from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date, datetime, timezone
from backend.app.database import get_db
from backend.app.models import User, JobRole, Skill, LearningResource, LearningPlan, LearningPlanItem, UserSkill
from backend.app.schemas import (
    LearningPlanResponse, LearningPlanItemCreate, 
    LearningPlanItemUpdate, LearningPlanItemResponse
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

@router.get("", response_model=LearningPlanResponse)
def get_active_learning_plan(
    job_role_id: int = 1,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Mengambil roadmap rencana belajar aktif pengguna untuk target posisi saat ini."""
    plan = get_or_create_plan(current_user, job_role_id, db)
    
    item_responses = []
    for item in plan.items:
        item_responses.append(LearningPlanItemResponse(
            id=item.id,
            skill_id=item.skill.id,
            canonical_name=item.skill.canonical_name,
            resource_title=item.resource.title if item.resource else "Modul Belajar Terkurasi",
            resource_url=item.resource.resource_url if item.resource else None,
            resource_type=item.resource.resource_type if item.resource else "General",
            target_week=item.target_week,
            status=item.status,
            completion_notes=item.completion_notes,
            evidence_url=item.evidence_url
        ))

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

    # Cek apakah skill sudah ada di roadmap
    existing_item = db.query(LearningPlanItem).filter_by(learning_plan_id=plan.id, skill_id=skill.id).first()
    if existing_item:
        raise HTTPException(status_code=400, detail="Keterampilan ini sudah ada dalam rencana belajar Anda.")

    # Ambil resource default jika tidak diisi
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

    return LearningPlanItemResponse(
        id=new_item.id,
        skill_id=skill.id,
        canonical_name=skill.canonical_name,
        resource_title=new_item.resource.title if new_item.resource else "Modul Belajar Terkurasi",
        resource_url=new_item.resource.resource_url if new_item.resource else None,
        resource_type=new_item.resource.resource_type if new_item.resource else "General",
        target_week=new_item.target_week,
        status=new_item.status,
        completion_notes=new_item.completion_notes,
        evidence_url=new_item.evidence_url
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
    Jika status diubah ke 'Completed' (dan sync_to_profile=True), keterampilan otomatis disinkronkan
    ke profil user_skills minimal ke Level 2 agar hasil analisis Tab 3 langsung terbarui.
    """
    item = db.query(LearningPlanItem).filter_by(id=item_id).first()
    if not item or item.learning_plan.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Item rencana belajar tidak ditemukan.")

    if payload.status:
        item.status = payload.status
    if payload.completion_notes is not None:
        item.completion_notes = payload.completion_notes
    if payload.evidence_url is not None:
        cleaned_ev = payload.evidence_url.strip()
        item.evidence_url = cleaned_ev or None

    profile_synced = False
    synced_user_level = None

    if item.status == "Completed" and payload.sync_to_profile:
        user_skill = db.query(UserSkill).filter_by(
            user_id=current_user.id,
            skill_id=item.skill_id
        ).first()
        evidence_link = item.evidence_url.strip() if item.evidence_url and item.evidence_url.strip() else None

        if user_skill:
            if user_skill.self_assessed_level < 2:
                user_skill.self_assessed_level = 2
            if evidence_link and evidence_link != user_skill.evidence_url:
                user_skill.evidence_url = evidence_link
                if user_skill.verification_status != "Verified":
                    user_skill.verification_status = "Evidence-Backed"
            if not user_skill.experience_notes:
                user_skill.experience_notes = item.completion_notes or "Diselesaikan melalui Rencana Belajar Terarah"
            user_skill.updated_at = datetime.now(timezone.utc)
            synced_user_level = user_skill.self_assessed_level
        else:
            new_us = UserSkill(
                user_id=current_user.id,
                skill_id=item.skill_id,
                self_assessed_level=2,
                experience_notes=item.completion_notes or "Diselesaikan melalui Rencana Belajar Terarah",
                evidence_url=evidence_link,
                verification_status="Evidence-Backed" if evidence_link else "Self-Reported",
            )
            db.add(new_us)
            synced_user_level = 2
        profile_synced = True

    item.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(item)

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
        synced_user_level=synced_user_level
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
