import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.security import hash_password, verify_password

client = TestClient(app)

def test_pbkdf2_hashing():
    """Menguji keandalan PBKDF2-HMAC-SHA256 password hashing & verification."""
    raw_pass = "RahasiaSiswa123!"
    hashed = hash_password(raw_pass)
    
    assert hashed != raw_pass
    assert hashed.startswith("pbkdf2_sha256$100000$")
    parts = hashed.split("$")
    assert len(parts) == 4
    algorithm, iterations, salt, hash_hex = parts
    assert algorithm == "pbkdf2_sha256"
    assert iterations == "100000"
    assert len(salt) == 32  # 16 bytes hex
    assert len(hash_hex) == 64 # 32 bytes sha256 hex
    
    # Correct password verification
    assert verify_password(raw_pass, hashed) is True
    # Wrong password verification
    assert verify_password("SalahPassword", hashed) is False
    # Empty string verification
    assert verify_password("", hashed) is False

def test_privacy_policy_endpoint():
    """Menguji endpoint transparansi kebijakan privasi dan tata kelola data (Bab 10)."""
    res = client.get("/api/auth/privacy-policy")
    assert res.status_code == 200
    data = res.json()
    assert data["title"] == "Kebijakan Privasi & Tata Kelola Data SkillGap Analyzer"
    assert data["version"] == "1.0.0"
    assert "disclaimer" in data
    assert "data_retention_policy" in data
    assert len(data["user_rights"]) >= 3
    assert "anonymization_status" in data

def test_auth_registration_and_login():
    """Menguji pendaftaran user baru, pencegahan duplikasi email, dan login."""
    test_email = "test_fase7_unique@mahasiswa.ac.id"
    test_pass = "BackendDev2026!"
    
    # 1. Register new user
    res_reg = client.post("/api/auth/register", json={
        "name": "Mahasiswa Uji Fase 7",
        "email": test_email,
        "password": test_pass,
        "target_career": "Junior Backend Developer"
    })
    # Could be 201 or 400 if already exists from prior run
    assert res_reg.status_code in [201, 400]
    
    # 2. Duplicate registration attempt must fail with 400
    res_dup = client.post("/api/auth/register", json={
        "name": "Mahasiswa Uji Duplikat",
        "email": test_email,
        "password": test_pass,
        "target_career": "Junior Backend Developer"
    })
    assert res_dup.status_code == 400
    assert "sudah terdaftar" in res_dup.json()["detail"].lower()

    # 3. Login with wrong password
    res_fail = client.post("/api/auth/login", json={
        "email": test_email,
        "password": "WrongPassword!"
    })
    assert res_fail.status_code == 401
    
    # 4. Login with correct password
    res_ok = client.post("/api/auth/login", json={
        "email": test_email,
        "password": test_pass
    })
    assert res_ok.status_code == 200
    login_data = res_ok.json()
    assert login_data["email"] == test_email
    assert "id" in login_data
    assert login_data["name"] == "Mahasiswa Uji Fase 7"

def test_formula_explainability_breakdown():
    """Menguji transparansi matematis perhitungan Simple Coverage dan Weighted Coverage."""
    res = client.post("/api/analysis/run", json={
        "job_role_id": 1,
        "method_name": "Rule-Based Baseline"
    })
    assert res.status_code == 201
    data = res.json()
    
    assert "coverage_breakdown" in data
    cb = data["coverage_breakdown"]
    
    # Simple coverage identity
    assert "simple" in cb
    simple = cb["simple"]
    assert simple["total_requirements"] == 12
    assert simple["matched_count"] == data["total_matched_skills"]
    expected_simple = round((simple["matched_count"] / 12) * 100, 2)
    assert simple["score"] == expected_simple
    assert data["simple_coverage_score"] == expected_simple
    
    # Weighted coverage identity
    assert "weighted" in cb
    weighted = cb["weighted"]
    assert weighted["total_weight"] == 20
    assert weighted["mandatory_weight_each"] == 2
    assert weighted["preferred_weight_each"] == 1
    assert weighted["mandatory_total"] == 8
    assert weighted["preferred_total"] == 4
    
    calc_matched_weight = (weighted["mandatory_matched"] * 2) + (weighted["preferred_matched"] * 1)
    assert weighted["matched_weight"] == calc_matched_weight
    expected_weighted = round((calc_matched_weight / 20) * 100, 2)
    assert weighted["score"] == expected_weighted
    assert data["weighted_coverage_score"] == expected_weighted

def test_get_skill_detail_and_resources():
    """Menguji endpoint detail keahlian dan ketersediaan sumber belajar terverifikasi."""
    res = client.get("/api/skills/SKL-01")
    assert res.status_code == 200
    skill = res.json()
    assert skill["id"] == "SKL-01"
    assert skill["canonical_name"] == "Python"
    assert skill["category"] == "Programming Language"
    assert len(skill["learning_resources"]) >= 1
    assert "resource_url" in skill["learning_resources"][0]

def test_input_sanitization_and_injection_safety():
    """Menguji ketahanan sistem terhadap karakter khusus dan upaya injeksi teks."""
    malicious_input = "<script>alert('xss')</script> OR 1=1 --"
    res = client.post("/api/skills/normalize", json={"query": malicious_input})
    assert res.status_code == 200
    data = res.json()
    assert data["matched"] is False

def test_right_to_be_forgotten():
    """Menguji hak penghapusan akun permanen (Right to be Forgotten - Bab 10)."""
    disposable_email = "disposable_user_fase7@ac.id"
    res_reg = client.post("/api/auth/register", json={
        "name": "Pengguna Sementara",
        "email": disposable_email,
        "password": "Password123!",
        "target_career": "Junior Backend Developer"
    })
    assert res_reg.status_code in [201, 400]
    
    # Login as this user
    res_login = client.post("/api/auth/login", json={
        "email": disposable_email,
        "password": "Password123!"
    })
    assert res_login.status_code == 200
    user_id = res_login.json()["id"]
    
    # Delete user profile (Right to be Forgotten)
    res_del = client.delete(f"/api/auth/me?user_id={user_id}")
    assert res_del.status_code == 200
    assert "dihapus secara permanen" in res_del.json()["message"]
    
    # Login again should fail with 401
    res_login_after = client.post("/api/auth/login", json={
        "email": disposable_email,
        "password": "Password123!"
    })
    assert res_login_after.status_code == 401
