from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from backend.app.database import get_db
from backend.app.models import JobRole, JobRoleSkill, JobSource
from backend.app.schemas import JobRoleResponse, JobRoleSkillItem, JobSourceResponse, LiveJobItem, JobSyncResponse
from backend.app.services.job_service import search_live_jobs, sync_live_jobs_to_db

router = APIRouter(prefix="/job-roles", tags=["Job Roles"])

@router.get("", response_model=List[JobRoleResponse])
def get_job_roles(db: Session = Depends(get_db)):
    """Mengambil katalog posisi pekerjaan yang tersedia beserta daftar persyaratannya."""
    roles = db.query(JobRole).all()
    results = []
    
    for r in roles:
        req_items = []
        for jrs in r.requirements:
            req_items.append(JobRoleSkillItem(
                skill_id=jrs.skill.id,
                canonical_name=jrs.skill.canonical_name,
                category=jrs.skill.category,
                importance_type=jrs.importance_type,
                weight=jrs.weight,
                description=jrs.skill.description
            ))
            
        source_items = []
        for s in r.sources:
            source_items.append(JobSourceResponse(
                source_name=s.source_name,
                source_url=s.source_url,
                collected_at=s.collected_at,
                published_at=s.published_at,
                source_notes=s.source_notes
            ))
            
        results.append(JobRoleResponse(
            id=r.id,
            title=r.title,
            seniority=r.seniority,
            description=r.description,
            sector=r.sector,
            requirements=req_items,
            sources=source_items
        ))
        
    return results

@router.get("/external/live", response_model=List[LiveJobItem])
async def get_live_market_jobs(
    query: str = Query("backend", description="Kata kunci posisi pencarian lowongan"),
    limit: int = Query(10, ge=1, le=50, description="Batas jumlah lowongan yang diambil")
):
    """
    Mengambil lowongan kerja teknologi live secara real-time dari Public Job APIs (Himalayas & FreeHire).
    Bebas API Key.
    """
    jobs = await search_live_jobs(query=query, limit=limit)
    return jobs

@router.post("/{job_role_id}/sync-live", response_model=JobSyncResponse)
async def sync_live_jobs_for_role(
    job_role_id: int,
    query: str = Query("backend", description="Kata kunci kueri lowongan"),
    limit: int = Query(5, ge=1, le=20, description="Jumlah lowongan yang akan disinkronkan"),
    db: Session = Depends(get_db)
):
    """
    Menarik lowongan kerja live dari API eksternal dan menyimpannya secara otomatis ke tabel job_sources.
    Keahlian yang muncul di deskripsi lowongan akan diekstraksi menggunakan SkillNormalizer.
    """
    live_jobs = await search_live_jobs(query=query, limit=limit)
    sync_result = sync_live_jobs_to_db(db=db, job_role_id=job_role_id, live_jobs=live_jobs)
    if sync_result.get("status") == "error":
        raise HTTPException(status_code=404, detail=sync_result.get("message"))
    return JobSyncResponse(**sync_result)

@router.get("/{job_role_id}", response_model=JobRoleResponse)
def get_job_role_detail(job_role_id: int, db: Session = Depends(get_db)):
    """Mengambil detail satu posisi pekerjaan tertentu."""
    role = db.query(JobRole).filter_by(id=job_role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Posisi pekerjaan tidak ditemukan.")
    
    req_items = [
        JobRoleSkillItem(
            skill_id=jrs.skill.id,
            canonical_name=jrs.skill.canonical_name,
            category=jrs.skill.category,
            importance_type=jrs.importance_type,
            weight=jrs.weight,
            description=jrs.skill.description
        )
        for jrs in role.requirements
    ]
    
    source_items = [
        JobSourceResponse(
            source_name=s.source_name,
            source_url=s.source_url,
            collected_at=s.collected_at,
            published_at=s.published_at,
            source_notes=s.source_notes
        )
        for s in role.sources
    ]

    return JobRoleResponse(
        id=role.id,
        title=role.title,
        seniority=role.seniority,
        description=role.description,
        sector=role.sector,
        requirements=req_items,
        sources=source_items
    )
