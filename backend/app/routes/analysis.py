from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from backend.app.database import get_db
from backend.app.models import User, JobRole, Skill, UserSkill, AnalysisRun, AnalysisResult
from backend.app.schemas import (
    AnalysisRunRequest, AnalysisRunResponse, AnalysisResultDetail,
    CustomJDAnalysisRequest, CustomJDAnalysisResponse, CrossRoleFitItem
)
from backend.app.engine.gap_analyzer import evaluate_skill_gap
from backend.app.engine.normalizer import SkillNormalizer
from backend.app.engine.semantic_matcher import SemanticSkillMatcher, HybridSkillMatcher
from backend.app.routes.auth import get_current_active_user as get_current_user

router = APIRouter(prefix="/analysis", tags=["Gap Analysis"])

def _build_user_skills_payload(db: Session, user_id: int) -> List[dict]:
    user_skills_records = db.query(UserSkill).filter_by(user_id=user_id).all()
    return [
        {
            "skill_id": us.skill_id,
            "self_assessed_level": us.self_assessed_level,
            "tested_level": us.tested_level,
            "evidence_url": us.evidence_url,
            "verification_status": us.verification_status,
            "experience_notes": us.experience_notes,
        }
        for us in user_skills_records
    ]

def _compute_run_deltas(db: Session, user_id: int, job_role_id: int, current_run: AnalysisRun) -> dict:
    """Menghitung selisih skor terhadap eksekusi analisis sebelumnya untuk posisi yang sama."""
    prev_run = (
        db.query(AnalysisRun)
        .filter(
            AnalysisRun.user_id == user_id,
            AnalysisRun.job_role_id == job_role_id,
            AnalysisRun.id < current_run.id,
        )
        .order_by(AnalysisRun.id.desc())
        .first()
    )
    if not prev_run:
        return {}
    prev_simple = float(prev_run.simple_coverage_score)
    prev_weighted = float(prev_run.weighted_coverage_score)
    return {
        "previous_simple_score": prev_simple,
        "previous_weighted_score": prev_weighted,
        "simple_delta": round(float(current_run.simple_coverage_score) - prev_simple, 2),
        "weighted_delta": round(float(current_run.weighted_coverage_score) - prev_weighted, 2),
    }

@router.post("/run", response_model=AnalysisRunResponse, status_code=status.HTTP_201_CREATED)
def execute_gap_analysis(
    req: AnalysisRunRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Menjalankan proses analisis kesenjangan keterampilan (Gap Analysis Engine)
    antara profil keterampilan pengguna saat ini dan kebutuhan posisi target.
    """
    job_role = db.query(JobRole).filter_by(id=req.job_role_id).first()
    if not job_role:
        raise HTTPException(status_code=404, detail="Posisi pekerjaan target tidak ditemukan.")

    # 1. Siapkan data persyaratan posisi
    required_skills = [
        {
            "skill_id": jrs.skill.id,
            "canonical_name": jrs.skill.canonical_name,
            "category": jrs.skill.category,
            "importance_type": jrs.importance_type,
            "weight": jrs.weight
        }
        for jrs in job_role.requirements
    ]

    # 2. Siapkan data keterampilan pengguna saat ini
    user_skills = _build_user_skills_payload(db, current_user.id)

    # 3. Eksekusi engine evaluasi
    method_selected = req.method_name or "Rule-Based Baseline"
    eval_result = evaluate_skill_gap(required_skills, user_skills, method_name=method_selected)

    # 4. Simpan riwayat eksekusi analisis ke database
    run_record = AnalysisRun(
        user_id=current_user.id,
        job_role_id=job_role.id,
        method_name=method_selected,
        method_version="1.0",
        simple_coverage_score=eval_result.simple_coverage,
        weighted_coverage_score=eval_result.weighted_coverage,
        total_matched_skills=eval_result.total_matched,
        total_gap_skills=eval_result.total_gaps
    )
    db.add(run_record)
    db.flush()

    # 5. Simpan rincian hasil per keterampilan
    detail_responses: List[AnalysisResultDetail] = []
    for d in eval_result.details:
        result_entry = AnalysisResult(
            analysis_run_id=run_record.id,
            skill_id=d.skill_id,
            result_status=d.status,
            user_level=d.user_level,
            tested_level=d.tested_level,
            required_importance=d.required_importance,
            priority_level=d.priority_level,
            explanation=d.explanation
        )
        db.add(result_entry)
        
        detail_responses.append(AnalysisResultDetail(
            skill_id=d.skill_id,
            canonical_name=d.canonical_name,
            category=d.category,
            result_status=d.status,
            user_level=d.user_level,
            claimed_level=d.claimed_level,
            tested_level=d.tested_level,
            required_importance=d.required_importance,
            weight=d.weight,
            priority_level=d.priority_level,
            explanation=d.explanation,
            evidence_url=d.evidence_url,
            verification_status=d.verification_status
        ))

    db.commit()
    db.refresh(run_record)
    deltas = _compute_run_deltas(db, current_user.id, job_role.id, run_record)

    return AnalysisRunResponse(
        id=run_record.id,
        job_role_title=job_role.title,
        method_name=run_record.method_name,
        simple_coverage_score=float(run_record.simple_coverage_score),
        weighted_coverage_score=float(run_record.weighted_coverage_score),
        total_matched_skills=run_record.total_matched_skills,
        total_gap_skills=run_record.total_gap_skills,
        created_at=run_record.created_at,
        details=detail_responses,
        coverage_breakdown=eval_result.coverage_breakdown,
        **deltas
    )

@router.post("/custom-jd", response_model=CustomJDAnalysisResponse)
def evaluate_custom_job_description(
    req: CustomJDAnalysisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Mengekstrak kebutuhan skill kanonis dari teks lowongan kerja kustom (atau Live API)
    menggunakan SkillNormalizer (dan opsional SemanticSkillMatcher) lalu menghitung
    Simple & Weighted Coverage secara deterministik terhadap profil pengguna aktif.
    """
    combined_text = f"{req.job_title}\n{req.job_description}"
    normalizer = SkillNormalizer.from_database(db)
    rule_extracted_ids = normalizer.extract_skills_from_text(combined_text)

    method_selected = req.method_name or "Rule-Based Baseline"
    semantic_only_ids: List[str] = []
    if method_selected == "Hybrid Matching":
        hybrid_matcher = HybridSkillMatcher(
            normalizer=normalizer,
            fallback_threshold=0.16,
            ignore_negated=True,
        )
        hybrid_out = hybrid_matcher.extract_skills_hybrid(combined_text)
        rule_extracted_ids = hybrid_out["rule_skill_ids"]
        semantic_only_ids = hybrid_out["semantic_fallback_skill_ids"]
    elif method_selected == "Semantic Similarity":
        matcher = SemanticSkillMatcher(threshold=0.15)
        sem_ids = matcher.extract_skills_semantic(combined_text, ignore_negated=True)
        semantic_only_ids = sorted(sid for sid in sem_ids if sid not in rule_extracted_ids)

    all_skill_ids = list(dict.fromkeys([*rule_extracted_ids, *semantic_only_ids]))
    skills_by_id = {
        s.id: s for s in db.query(Skill).filter(Skill.id.in_(all_skill_ids)).all()
    } if all_skill_ids else {}

    required_skills = []
    for sid in rule_extracted_ids:
        skill = skills_by_id.get(sid)
        if skill:
            required_skills.append({
                "skill_id": skill.id,
                "canonical_name": skill.canonical_name,
                "category": skill.category,
                "importance_type": "Mandatory",
                "weight": 2
            })

    for sid in semantic_only_ids:
        skill = skills_by_id.get(sid)
        if skill:
            required_skills.append({
                "skill_id": skill.id,
                "canonical_name": skill.canonical_name,
                "category": skill.category,
                "importance_type": "Preferred",
                "weight": 1
            })

    if not required_skills:
        raise HTTPException(
            status_code=422,
            detail="Tidak ada keterampilan IT kanonis yang terdeteksi pada teks deskripsi lowongan ini. Coba sertakan istilah teknis seperti Python, SQL, React, Docker, dll."
        )

    user_skills = _build_user_skills_payload(db, current_user.id)
    eval_result = evaluate_skill_gap(required_skills, user_skills, method_name=method_selected)

    detail_responses = [
        AnalysisResultDetail(
            skill_id=d.skill_id,
            canonical_name=d.canonical_name,
            category=d.category,
            result_status=d.status,
            user_level=d.user_level,
            claimed_level=d.claimed_level,
            tested_level=d.tested_level,
            required_importance=d.required_importance,
            weight=d.weight,
            priority_level=d.priority_level,
            explanation=d.explanation,
            evidence_url=d.evidence_url,
            verification_status=d.verification_status
        )
        for d in eval_result.details
    ]

    return CustomJDAnalysisResponse(
        job_title=req.job_title.strip(),
        company=req.company.strip() if req.company else None,
        method_name=method_selected,
        extracted_skill_ids=[r["skill_id"] for r in required_skills],
        simple_coverage_score=eval_result.simple_coverage,
        weighted_coverage_score=eval_result.weighted_coverage,
        total_matched_skills=eval_result.total_matched,
        total_gap_skills=eval_result.total_gaps,
        created_at=datetime.now(timezone.utc),
        details=detail_responses,
        coverage_breakdown=eval_result.coverage_breakdown
    )

@router.get("/latest", response_model=AnalysisRunResponse)
def get_latest_analysis(
    job_role_id: int = 1,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Mengambil hasil analisis terakhir yang dijalankan untuk posisi tertentu."""
    last_run = (
        db.query(AnalysisRun)
        .filter_by(user_id=current_user.id, job_role_id=job_role_id)
        .order_by(AnalysisRun.created_at.desc(), AnalysisRun.id.desc())
        .first()
    )
    if not last_run:
        raise HTTPException(status_code=404, detail="Belum ada riwayat analisis untuk posisi ini.")

    user_skills_map = {
        us.skill_id: us
        for us in db.query(UserSkill).filter_by(user_id=current_user.id).all()
    }

    detail_responses = [
        AnalysisResultDetail(
            skill_id=r.skill.id,
            canonical_name=r.skill.canonical_name,
            category=r.skill.category,
            result_status=r.result_status,
            user_level=r.user_level,
            claimed_level=user_skills_map[r.skill.id].self_assessed_level if r.skill.id in user_skills_map else None,
            tested_level=r.tested_level if r.tested_level is not None else (
                user_skills_map[r.skill.id].tested_level if r.skill.id in user_skills_map else None
            ),
            required_importance=r.required_importance,
            weight=2 if r.required_importance == "Mandatory" else 1,
            priority_level=r.priority_level,
            explanation=r.explanation,
            evidence_url=user_skills_map[r.skill.id].evidence_url if r.skill.id in user_skills_map else None,
            verification_status=user_skills_map[r.skill.id].verification_status if r.skill.id in user_skills_map else "None"
        )
        for r in last_run.results
    ]

    total_req = len(last_run.results)
    matched_c = last_run.total_matched_skills
    mandatory_total = sum(1 for r in last_run.results if r.required_importance == "Mandatory")
    preferred_total = total_req - mandatory_total
    mandatory_matched = sum(1 for r in last_run.results if r.result_status == "Matched" and r.required_importance == "Mandatory")
    preferred_matched = sum(1 for r in last_run.results if r.result_status == "Matched" and r.required_importance == "Preferred")
    calc_matched_weight = (mandatory_matched * 2) + (preferred_matched * 1)
    calc_total_weight = (mandatory_total * 2) + (preferred_total * 1)
    verified_matched = sum(
        1 for d in detail_responses
        if d.result_status == "Matched" and d.verification_status == "Verified"
    )
    evidence_backed_matched = sum(
        1 for d in detail_responses
        if d.result_status == "Matched" and d.verification_status in ("Verified", "Evidence-Backed")
    )

    breakdown = {
        "simple_formula": "Simple Coverage = (Matched Skills / Total Required Skills) x 100%",
        "simple_calculation": f"({matched_c} / {total_req}) x 100% = {float(last_run.simple_coverage_score)}%",
        "weighted_formula": "Weighted Coverage = (Total Bobot Matched / Total Bobot Kebutuhan) x 100%",
        "weighted_calculation": f"Weighted Coverage = {float(last_run.weighted_coverage_score)}%",
        "weight_rules": "Mandatory: bobot w=2 | Preferred: bobot w=1",
        "total_required_skills": total_req,
        "total_matched_skills": matched_c,
        "total_gap_skills": last_run.total_gap_skills,
        "verified_matched_skills": verified_matched,
        "evidence_backed_matched_skills": evidence_backed_matched,
        "matched_weight": calc_matched_weight,
        "total_weight": calc_total_weight,
        "mandatory_count": mandatory_total,
        "preferred_count": preferred_total,
        "simple": {
            "matched_count": matched_c,
            "total_requirements": total_req,
            "score": float(last_run.simple_coverage_score)
        },
        "weighted": {
            "matched_weight": calc_matched_weight,
            "total_weight": calc_total_weight,
            "mandatory_weight_each": 2,
            "preferred_weight_each": 1,
            "mandatory_total": mandatory_total,
            "preferred_total": preferred_total,
            "mandatory_matched": mandatory_matched,
            "preferred_matched": preferred_matched,
            "score": float(last_run.weighted_coverage_score)
        },
        "disclaimer": "Skor ini merefleksikan cakupan kompetensi teridentifikasi secara transparan, bukan jaminan penerimaan kerja."
    }

    deltas = _compute_run_deltas(db, current_user.id, job_role_id, last_run)
    return AnalysisRunResponse(
        id=last_run.id,
        job_role_title=last_run.job_role.title,
        method_name=last_run.method_name,
        simple_coverage_score=float(last_run.simple_coverage_score),
        weighted_coverage_score=float(last_run.weighted_coverage_score),
        total_matched_skills=last_run.total_matched_skills,
        total_gap_skills=last_run.total_gap_skills,
        created_at=last_run.created_at,
        details=detail_responses,
        coverage_breakdown=breakdown,
        **deltas
    )

@router.get("/cross-role-fit", response_model=List[CrossRoleFitItem])
def get_cross_role_fit(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Menghitung ringkasan kecocokan profil pengguna di seluruh posisi katalog secara deterministik."""
    user_skills = _build_user_skills_payload(db, current_user.id)
    roles = db.query(JobRole).order_by(JobRole.id.asc()).all()
    results: List[CrossRoleFitItem] = []

    for role in roles:
        required_skills = [
            {
                "skill_id": jrs.skill.id,
                "canonical_name": jrs.skill.canonical_name,
                "category": jrs.skill.category,
                "importance_type": jrs.importance_type,
                "weight": jrs.weight,
            }
            for jrs in role.requirements
        ]
        eval_res = evaluate_skill_gap(required_skills, user_skills, method_name="Rule-Based Baseline")
        results.append(CrossRoleFitItem(
            job_role_id=role.id,
            title=role.title,
            simple_coverage_score=eval_res.simple_coverage,
            weighted_coverage_score=eval_res.weighted_coverage,
            total_matched_skills=eval_res.total_matched,
            total_required_skills=len(required_skills),
        ))
    return results
