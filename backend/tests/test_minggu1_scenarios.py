import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from backend.app.main import app
from backend.app.database import get_db, SessionLocal
from backend.app.models import User
from backend.app.security import hash_password, create_access_token

client = TestClient(app)

def setup_module():
    """Memastikan user uji aktif di database."""
    db = SessionLocal()
    try:
        user = db.query(User).filter_by(email="rian@mahasiswa.ac.id").first()
        if not user:
            user = User(
                name="Rian (Mahasiswa Informatika)",
                email="rian@mahasiswa.ac.id",
                password_hash=hash_password("password123"),
                target_career="Junior Backend Developer",
                is_active=1
            )
            db.add(user)
        else:
            user.password_hash = hash_password("password123")
            user.is_active = 1
        db.commit()
    finally:
        db.close()

def test_healthcheck_endpoint():
    """Menguji ketersediaan endpoint healthcheck untuk Docker dan load balancer."""
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert "service" in data
    assert "version" in data

def test_jwt_login_token_success():
    """Menguji penerbitan JWT Access Token melalui POST /api/auth/token (OAuth2 Bearer Flow)."""
    res = client.post("/api/auth/token", data={
        "username": "rian@mahasiswa.ac.id",
        "password": "password123"
    })
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["token_type"].lower() == "bearer"
    assert data["expires_in"] == 24 * 3600
    assert data["user"]["email"] == "rian@mahasiswa.ac.id"
    assert data["user"]["is_active"] == 1

def test_jwt_login_invalid_password():
    """Menguji penolakan kredensial salah dengan status 401 Unauthorized."""
    res = client.post("/api/auth/token", data={
        "username": "rian@mahasiswa.ac.id",
        "password": "WrongPassword999!"
    })
    assert res.status_code == 401
    assert "tidak valid" in res.json()["detail"].lower()
    assert "bearer" in res.headers.get("www-authenticate", "").lower()

def test_jwt_login_nonexistent_email():
    """Menguji penolakan email yang belum terdaftar dengan status 401 Unauthorized."""
    res = client.post("/api/auth/token", data={
        "username": "ghost_user_not_found@kampus.ac.id",
        "password": "password123"
    })
    assert res.status_code == 401

def test_jwt_verify_token_protected_endpoint():
    """Menguji akses endpoint privat dengan token Bearer JWT yang sah."""
    # 1. Login untuk dapat token
    login_res = client.post("/api/auth/token", data={
        "username": "rian@mahasiswa.ac.id",
        "password": "password123"
    })
    token = login_res.json()["access_token"]

    # 2. Akses endpoint privat
    auth_headers = {"Authorization": f"Bearer {token}"}
    res = client.get("/api/auth/verify-token", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["email"] == "rian@mahasiswa.ac.id"

def test_jwt_verify_token_rejected_without_header():
    """Menguji penolakan request tanpa header Authorization pada endpoint berproteksi ketat."""
    res = client.get("/api/auth/verify-token")
    assert res.status_code == 401

def test_jwt_verify_token_rejected_with_tampered_token():
    """Menguji penolakan token yang rusak atau dipalsukan tanda tangannya."""
    tampered_headers = {"Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.tampered.signature"}
    res = client.get("/api/auth/verify-token", headers=tampered_headers)
    assert res.status_code == 401

def test_jwt_inactive_account_rejected():
    """Menguji penolakan akun yang berstatus nonaktif (is_active = 0) dengan status 403 Forbidden."""
    db = SessionLocal()
    try:
        inactive_user = db.query(User).filter_by(email="inactive@mahasiswa.ac.id").first()
        if not inactive_user:
            inactive_user = User(
                name="Akun Nonaktif",
                email="inactive@mahasiswa.ac.id",
                password_hash=hash_password("password123"),
                is_active=0
            )
            db.add(inactive_user)
        else:
            inactive_user.is_active = 0
        db.commit()
    finally:
        db.close()

    res = client.post("/api/auth/token", data={
        "username": "inactive@mahasiswa.ac.id",
        "password": "password123"
    })
    assert res.status_code == 403
    assert "dinonaktifkan" in res.json()["detail"].lower()

def test_catalog_role_frontend_developer():
    """
    Menguji Katalog Junior Frontend Developer (Role ID: 2):
    - Tepat 10 keahlian
    - 6 Mandatory (bobot 2) = 12
    - 4 Preferred (bobot 1) = 4
    - Total bobot = 16
    """
    res = client.get("/api/job-roles/2")
    assert res.status_code == 200
    role = res.json()
    assert role["title"] == "Junior Frontend Developer"
    assert role["seniority"] == "Junior"
    
    reqs = role["requirements"]
    assert len(reqs) == 10

    mand_skills = [r for r in reqs if r["importance_type"] == "Mandatory"]
    pref_skills = [r for r in reqs if r["importance_type"] == "Preferred"]
    
    assert len(mand_skills) == 6
    assert all(m["weight"] == 2 for m in mand_skills)
    
    assert len(pref_skills) == 4
    assert all(p["weight"] == 1 for p in pref_skills)

    total_weight = sum(r["weight"] for r in reqs)
    assert total_weight == 16

    mand_names = {m["canonical_name"] for m in mand_skills}
    assert "HTML5" in mand_names
    assert "CSS3" in mand_names
    assert "JavaScript" in mand_names
    assert "React.js" in mand_names
    assert "REST API Client" in mand_names
    assert "Responsive Web Design" in mand_names

def test_catalog_role_data_analyst():
    """
    Menguji Katalog Junior Data Analyst (Role ID: 3):
    - Tepat 10 keahlian
    - 6 Mandatory (bobot 2) = 12
    - 4 Preferred (bobot 1) = 4
    - Total bobot = 16
    """
    res = client.get("/api/job-roles/3")
    assert res.status_code == 200
    role = res.json()
    assert role["title"] == "Junior Data Analyst"
    assert role["seniority"] == "Junior"
    
    reqs = role["requirements"]
    assert len(reqs) == 10

    mand_skills = [r for r in reqs if r["importance_type"] == "Mandatory"]
    pref_skills = [r for r in reqs if r["importance_type"] == "Preferred"]
    
    assert len(mand_skills) == 6
    assert all(m["weight"] == 2 for m in mand_skills)
    
    assert len(pref_skills) == 4
    assert all(p["weight"] == 1 for p in pref_skills)

    total_weight = sum(r["weight"] for r in reqs)
    assert total_weight == 16

    mand_names = {m["canonical_name"] for m in mand_skills}
    assert "Python" in mand_names
    assert "SQL" in mand_names
    assert "Pandas" in mand_names
    assert "Data Cleaning" in mand_names
    assert "Statistics" in mand_names
    assert "Data Visualization" in mand_names

def test_catalog_backend_developer_intact():
    """Menguji konsistensi Katalog Junior Backend Developer (Role ID: 1): 12 keahlian, total bobot 20."""
    res = client.get("/api/job-roles/1")
    assert res.status_code == 200
    role = res.json()
    assert role["title"] == "Junior Backend Developer"
    assert len(role["requirements"]) == 12
    total_weight = sum(r["weight"] for r in role["requirements"])
    assert total_weight == 20

def test_gap_analysis_execution_all_three_roles():
    """
    Menguji eksekusi mesin analisis kesenjangan (Gap Analysis) untuk ketiga role:
    Backend (Role 1), Frontend (Role 2), dan Data Analyst (Role 3).
    """
    for r_id in [1, 2, 3]:
        res = client.post("/api/analysis/run", json={
            "job_role_id": r_id,
            "method_name": "Rule-Based Baseline"
        })
        assert res.status_code == 201
        data = res.json()
        assert "simple_coverage_score" in data
        assert "weighted_coverage_score" in data
        assert "total_matched_skills" in data
        assert "total_gap_skills" in data
        assert len(data["details"]) > 0
