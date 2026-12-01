import re
import httpx
from datetime import datetime, date, timezone
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from backend.app.models import JobRole, JobSource, Skill
from backend.app.engine.normalizer import SkillNormalizer

HIMALAYAS_API_BASE = "https://himalayas.app/jobs/api"
FREEHIRE_API_BASE = "https://freehire.me/api/v1/jobs"

async def fetch_himalayas_jobs(query: str = "backend", limit: int = 15) -> List[Dict[str, Any]]:
    """
    Mengambil lowongan kerja live dari Himalayas Remote Jobs API.
    Bebas token autentikasi (Public REST API).
    """
    timeout = httpx.Timeout(6.0, connect=3.0)
    headers = {"User-Agent": "SkillGap-Analyzer-Job-Sync/1.0"}
    results = []

    try:
        async with httpx.AsyncClient(headers=headers, timeout=timeout) as client:
            res = await client.get(f"{HIMALAYAS_API_BASE}?limit={limit}")
            if res.status_code == 200:
                data = res.json()
                jobs = data.get("jobs", [])
                q_lower = query.lower()
                for j in jobs:
                    title = j.get("title", "")
                    desc = j.get("description", "") or j.get("excerpt", "")
                    # Filter relevansi berdasarkan query
                    if q_lower in title.lower() or q_lower in desc.lower() or not query:
                        results.append({
                            "source_name": f"Himalayas: {j.get('companyName', 'Unknown')}",
                            "title": title,
                            "company": j.get("companyName"),
                            "url": j.get("applicationLink") or f"https://himalayas.app/jobs/{j.get('guid', '')}",
                            "description": desc,
                            "published_at": j.get("pubDate"),
                            "categories": j.get("categories", [])
                        })
    except Exception as e:
        print(f"[JobService] Himalayas fetch error: {e}")

    return results

async def fetch_freehire_jobs(query: str = "backend", limit: int = 15) -> List[Dict[str, Any]]:
    """
    Mengambil lowongan kerja live dari FreeHire API.
    Bebas token autentikasi (Public REST API).
    """
    timeout = httpx.Timeout(6.0, connect=3.0)
    headers = {"User-Agent": "SkillGap-Analyzer-Job-Sync/1.0"}
    results = []

    try:
        async with httpx.AsyncClient(headers=headers, timeout=timeout) as client:
            res = await client.get(f"{FREEHIRE_API_BASE}")
            if res.status_code == 200:
                data = res.json()
                jobs = data.get("data", [])
                q_lower = query.lower()
                for j in jobs:
                    title = j.get("title", "") or ""
                    desc = j.get("description", "") or ""
                    if q_lower in title.lower() or q_lower in desc.lower() or not query:
                        results.append({
                            "source_name": f"FreeHire: {j.get('company', 'Unknown')}",
                            "title": title,
                            "company": j.get("company"),
                            "url": j.get("url") or f"https://freehire.me/jobs/{j.get('public_slug', '')}",
                            "description": desc,
                            "published_at": j.get("posted_at"),
                            "categories": j.get("skills", [])
                        })
                        if len(results) >= limit:
                            break
    except Exception as e:
        print(f"[JobService] FreeHire fetch error: {e}")

    return results

async def search_live_jobs(query: str = "backend", limit: int = 10) -> List[Dict[str, Any]]:
    """
    Mencari lowongan kerja live lintas provider (Himalayas + FreeHire).
    """
    himalayas = await fetch_himalayas_jobs(query=query, limit=limit)
    freehire = await fetch_freehire_jobs(query=query, limit=limit)
    combined = himalayas + freehire
    return combined[:limit]

def sync_live_jobs_to_db(db: Session, job_role_id: int, live_jobs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Menyimpan lowongan live yang terkurasi ke dalam tabel job_sources.
    Melakukan ekstraksi keterampilan secara otomatis menggunakan SkillNormalizer.
    """
    role = db.query(JobRole).filter_by(id=job_role_id).first()
    if not role:
        return {"status": "error", "message": f"JobRole id {job_role_id} tidak ditemukan."}

    normalizer = SkillNormalizer.from_database(db)
    synced_count = 0
    extracted_skills_summary = {}

    for j in live_jobs:
        source_url = j.get("url")
        if not source_url:
            continue

        # Cek apakah lowongan sudah pernah tercatat sebelumnya (Deduplikasi)
        existing = db.query(JobSource).filter_by(source_url=source_url).first()
        if existing:
            continue

        raw_text = f"{j.get('title', '')} {j.get('description', '')}"
        # Bersihkan tag HTML dari deskripsi
        clean_desc = re.sub(r'<[^>]+>', ' ', raw_text)

        # Deteksi keahlian kanonis yang muncul di teks lowongan
        detected_skill_ids = normalizer.extract_skills_from_text(clean_desc)

        new_source = JobSource(
            job_role_id=role.id,
            source_name=j.get("source_name", "Live Job Market API"),
            source_url=source_url,
            collected_at=date.today(),
            source_notes=f"Title: {j.get('title', '')} | Terdeteksi {len(detected_skill_ids)} skills: {', '.join(detected_skill_ids)}",
            review_status="Auto-Synced"
        )
        db.add(new_source)
        synced_count += 1

        for sid in detected_skill_ids:
            extracted_skills_summary[sid] = extracted_skills_summary.get(sid, 0) + 1

    db.commit()

    return {
        "status": "success",
        "synced_jobs_count": synced_count,
        "role_title": role.title,
        "extracted_skills_frequency": extracted_skills_summary,
        "message": f"Berhasil menyinkronkan {synced_count} lowongan baru ke katalog posisi {role.title}."
    }
