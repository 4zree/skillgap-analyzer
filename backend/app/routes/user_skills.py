from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Tuple
from datetime import datetime, timezone
from backend.app.database import get_db
from backend.app.models import User, Skill, UserSkill
from backend.app.schemas import (
    UserSkillCreate, UserSkillUpdate, UserSkillResponse, GitHubVerificationResponse,
    CVExtractedSkillItem, CVParseResponse, CVBatchImportRequest, CVBatchImportResponse
)
from backend.app.engine.normalizer import SkillNormalizer
from backend.app.services.github_service import verify_github_repo
from backend.app.services.cv_parser_service import extract_text_from_pdf_bytes, extract_github_urls
from backend.app.routes.auth import get_current_active_user as get_current_user

router = APIRouter(prefix="/user-skills", tags=["User Skills"])


def _to_user_skill_response(us: UserSkill, skill: Skill) -> UserSkillResponse:
    return UserSkillResponse(
        id=us.id,
        user_id=us.user_id,
        skill_id=skill.id,
        canonical_name=skill.canonical_name,
        category=skill.category,
        self_assessed_level=us.self_assessed_level,
        experience_notes=us.experience_notes,
        evidence_url=us.evidence_url,
        verification_status=us.verification_status,
        updated_at=us.updated_at
    )


def _upsert_user_skill(
    db: Session,
    user_id: int,
    skill: Skill,
    level: int,
    experience_notes: str | None,
    evidence_url: str | None,
) -> Tuple[UserSkill, bool]:
    existing = db.query(UserSkill).filter_by(user_id=user_id, skill_id=skill.id).first()
    cleaned_evidence = evidence_url.strip() if evidence_url and evidence_url.strip() else None
    verif_status = "Evidence-Backed" if cleaned_evidence else "Self-Reported"

    if existing:
        old_evidence = existing.evidence_url
        existing.self_assessed_level = level
        existing.experience_notes = experience_notes
        existing.evidence_url = cleaned_evidence
        if existing.verification_status != "Verified" or cleaned_evidence != old_evidence:
            existing.verification_status = verif_status
        existing.updated_at = datetime.now(timezone.utc)
        return existing, False

    new_skill = UserSkill(
        user_id=user_id,
        skill_id=skill.id,
        self_assessed_level=level,
        experience_notes=experience_notes,
        evidence_url=cleaned_evidence,
        verification_status=verif_status
    )
    db.add(new_skill)
    return new_skill, True

@router.get("", response_model=List[UserSkillResponse])
def get_user_skills(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Mengambil inventaris keterampilan yang dicatat oleh pengguna aktif."""
    user_skills = db.query(UserSkill).filter_by(user_id=current_user.id).all()
    results = []
    for us in user_skills:
        results.append(UserSkillResponse(
            id=us.id,
            user_id=us.user_id,
            skill_id=us.skill.id,
            canonical_name=us.skill.canonical_name,
            category=us.skill.category,
            self_assessed_level=us.self_assessed_level,
            experience_notes=us.experience_notes,
            evidence_url=us.evidence_url,
            verification_status=us.verification_status,
            updated_at=us.updated_at
        ))
    return results

@router.post("", response_model=UserSkillResponse, status_code=status.HTTP_201_CREATED)
def add_user_skill(
    payload: UserSkillCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Menambahkan keterampilan baru ke profil pengguna.
    Otomatis menormalkan input teks ('postgres' -> 'PostgreSQL').
    """
    normalizer = SkillNormalizer.from_database(db)
    skill_id = normalizer.normalize(payload.skill_input)
    
    if not skill_id:
        raise HTTPException(
            status_code=400,
            detail=f"Istilah '{payload.skill_input}' tidak dikenali dalam kamus keterampilan kanonis. Silakan periksa daftar keterampilan yang tersedia."
        )

    skill = db.query(Skill).filter_by(id=skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Keterampilan tidak ditemukan di sistem.")

    # Simpan atau perbarui keahlian secara atomik melalui helper bersama
    target_obj, _ = _upsert_user_skill(
        db=db,
        user_id=current_user.id,
        skill=skill,
        level=payload.self_assessed_level,
        experience_notes=payload.experience_notes,
        evidence_url=payload.evidence_url,
    )
    db.commit()
    db.refresh(target_obj)
    return _to_user_skill_response(target_obj, skill)


@router.post("/parse-cv", response_model=CVParseResponse)
async def parse_cv_pdf_zero_retention(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Mengekstrak keahlian kanonis dari dokumen CV/Resume PDF secara in-memory (zero-retention).
    File CV tidak pernah disimpan ke disk maupun basis data sesuai prinsip minimalisasi data UU PDP.
    """
    filename = file.filename or "resume.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Format berkas tidak didukung. Harap unggah berkas berformat .pdf."
        )

    raw_bytes = await file.read()
    try:
        extracted_text, page_count = extract_text_from_pdf_bytes(raw_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    finally:
        # Pastikan buffer byte CV langsung dilepas dari memori
        del raw_bytes
        await file.close()

    normalizer = SkillNormalizer.from_database(db)
    detected_ids = normalizer.extract_skills_from_text(extracted_text)
    detected_github_urls = extract_github_urls(extracted_text)

    existing_skill_ids = {
        us.skill_id
        for us in db.query(UserSkill.skill_id).filter_by(user_id=current_user.id).all()
    }

    skills_by_id = {
        s.id: s for s in db.query(Skill).filter(Skill.id.in_(detected_ids)).all()
    } if detected_ids else {}

    detected_items = [
        CVExtractedSkillItem(
            skill_id=sid,
            canonical_name=skills_by_id[sid].canonical_name,
            category=skills_by_id[sid].category,
            already_in_profile=(sid in existing_skill_ids),
            suggested_level=2
        )
        for sid in detected_ids
        if sid in skills_by_id
    ]

    return CVParseResponse(
        filename=filename,
        page_count=page_count,
        extracted_text_length=len(extracted_text),
        detected_skills=detected_items,
        detected_github_urls=detected_github_urls,
        zero_retention_notice="Berkas CV PDF diproses sementara di memori dan langsung dihapus (tidak disimpan ke server maupun basis data)."
    )


@router.post("/import-batch", response_model=CVBatchImportResponse, status_code=status.HTTP_201_CREATED)
def import_user_skills_batch(
    payload: CVBatchImportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Menyimpan sekumpulan keterampilan hasil konfirmasi parser CV dalam satu transaksi."""
    req_skill_ids = [item.skill_id for item in payload.items]
    skills_by_id = {
        s.id: s for s in db.query(Skill).filter(Skill.id.in_(req_skill_ids)).all()
    }

    missing_ids = [sid for sid in req_skill_ids if sid not in skills_by_id]
    if missing_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Skill ID tidak ditemukan dalam katalog: {', '.join(missing_ids)}"
        )

    imported_count = 0
    updated_count = 0
    saved_pairs: List[Tuple[UserSkill, Skill]] = []

    for item in payload.items:
        skill = skills_by_id[item.skill_id]
        obj, created = _upsert_user_skill(
            db=db,
            user_id=current_user.id,
            skill=skill,
            level=item.self_assessed_level,
            experience_notes=item.experience_notes,
            evidence_url=item.evidence_url,
        )
        if created:
            imported_count += 1
        else:
            updated_count += 1
        saved_pairs.append((obj, skill))

    db.commit()
    responses: List[UserSkillResponse] = []
    for obj, skill in saved_pairs:
        db.refresh(obj)
        responses.append(_to_user_skill_response(obj, skill))

    return CVBatchImportResponse(
        imported_count=imported_count,
        updated_count=updated_count,
        skills=responses
    )

@router.delete("/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_skill(
    skill_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Menghapus keterampilan dari profil pengguna."""
    item = db.query(UserSkill).filter_by(user_id=current_user.id, skill_id=skill_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Keterampilan tidak ditemukan dalam profil Anda.")
    db.delete(item)
    db.commit()
    return None

@router.post("/{skill_id}/verify-github", response_model=GitHubVerificationResponse)
async def verify_user_skill_github(
    skill_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Melakukan verifikasi otomatis terhadap URL repositori bukti di GitHub.
    Memeriksa eksistensi repositori publik, persentase bahasa koding, dan artefak file.
    Status keahlian akan ditingkatkan menjadi 'Verified' jika skor keyakinan >= 60%.
    """
    item = db.query(UserSkill).filter_by(user_id=current_user.id, skill_id=skill_id).first()
    if not item and skill_id.isdigit():
        item = db.query(UserSkill).filter_by(user_id=current_user.id, id=int(skill_id)).first()

    if not item:
        raise HTTPException(
            status_code=404,
            detail=f"Keterampilan '{skill_id}' tidak ditemukan dalam profil Anda."
        )

    if not item.evidence_url or not item.evidence_url.strip():
        raise HTTPException(
            status_code=400,
            detail="Keterampilan ini belum memiliki tautan bukti (evidence_url). Silakan tambahkan URL repositori GitHub terlebih dahulu."
        )

    # Jalankan audit repositori
    audit_res = await verify_github_repo(
        evidence_url=item.evidence_url,
        skill_id=item.skill_id,
        skill_name=item.skill.canonical_name if item.skill else None
    )

    # Perbarui status verifikasi di basis data
    item.verification_status = audit_res.get("status", item.verification_status)
    item.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(item)

    return GitHubVerificationResponse(**audit_res)

