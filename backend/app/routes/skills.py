from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from backend.app.database import get_db
from backend.app.models import Skill
from backend.app.schemas import SkillResponse, DevToArticleItem
from backend.app.engine.normalizer import SkillNormalizer
from backend.app.services.learning_service import fetch_devto_articles

router = APIRouter(prefix="/skills", tags=["Skills"])

class NormalizeRequest(BaseModel):
    query: str

class NormalizeResponse(BaseModel):
    query: str
    cleaned: str
    matched: bool
    canonical_skill_id: str | None = None
    canonical_name: str | None = None
    category: str | None = None

@router.get("", response_model=List[SkillResponse])
def get_all_skills(db: Session = Depends(get_db)):
    """Mengambil seluruh daftar keterampilan kanonis dan aliasnya."""
    skills = db.query(Skill).all()
    return skills

@router.get("/{skill_id}", response_model=SkillResponse)
def get_skill_by_id(skill_id: str, db: Session = Depends(get_db)):
    """Mengambil detail satu keterampilan kanonis beserta sumber belajarnya."""
    skill = db.query(Skill).filter_by(id=skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill tidak ditemukan.")
    return skill

@router.post("/normalize", response_model=NormalizeResponse)
def test_normalize_skill(req: NormalizeRequest, db: Session = Depends(get_db)):
    """Menguji modul normalisasi teks terhadap kamus alias."""
    normalizer = SkillNormalizer.from_database(db)
    cleaned = normalizer.clean_text(req.query)
    skill_id = normalizer.normalize(req.query)
    
    if skill_id:
        skill = db.query(Skill).filter_by(id=skill_id).first()
        return NormalizeResponse(
            query=req.query,
            cleaned=cleaned,
            matched=True,
            canonical_skill_id=skill.id,
            canonical_name=skill.canonical_name,
            category=skill.category
        )
    return NormalizeResponse(
        query=req.query,
        cleaned=cleaned,
        matched=False,
        canonical_skill_id=None,
        canonical_name=None,
        category=None
    )

@router.get("/{skill_id}/articles", response_model=List[DevToArticleItem])
async def get_skill_tutorials(
    skill_id: str,
    limit: int = Query(5, ge=1, le=20, description="Jumlah artikel yang diambil"),
    db: Session = Depends(get_db)
):
    """
    Mengambil artikel tutorial praktis real-time untuk keterampilan kanonis dari Dev.to REST API.
    Bebas API Key.
    """
    skill = db.query(Skill).filter_by(id=skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail=f"Skill '{skill_id}' tidak ditemukan.")

    articles = await fetch_devto_articles(skill_id=skill.id, limit=limit)
    return articles

