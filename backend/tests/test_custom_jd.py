import uuid
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def _create_isolated_user():
    unique = uuid.uuid4().hex[:8]
    email = f"jd_test_{unique}@mahasiswa.ac.id"
    password = "PasswordJD2026!"
    reg = client.post("/api/auth/register", json={
        "name": f"JD Tester {unique}",
        "email": email,
        "password": password,
        "target_career": "Junior Backend Developer",
    })
    assert reg.status_code == 201
    tok = client.post("/api/auth/token", data={"username": email, "password": password})
    assert tok.status_code == 200
    return {"Authorization": f"Bearer {tok.json()['access_token']}"}


def test_custom_jd_extraction_and_deterministic_gap():
    """Menguji ekstraksi skill dari deskripsi lowongan kustom dan kalkulasi coverage deterministik."""
    headers = _create_isolated_user()
    try:
        # User hanya punya Python (SKL-01) level 3 dan Docker (SKL-08) level 1
        assert client.post("/api/user-skills", headers=headers, json={
            "skill_input": "Python",
            "self_assessed_level": 3,
            "evidence_url": "https://github.com/tester/py",
        }).status_code == 201
        assert client.post("/api/user-skills", headers=headers, json={
            "skill_input": "Docker",
            "self_assessed_level": 1,
        }).status_code == 201

        res = client.post("/api/analysis/custom-jd", headers=headers, json={
            "job_title": "Backend Python Developer",
            "company": "Nusantara Tech",
            "job_description": (
                "We need a Backend Developer experienced with Python, FastAPI, "
                "PostgreSQL, and Docker containerization."
            ),
            "method_name": "Rule-Based Baseline",
        })
        assert res.status_code == 200
        data = res.json()

        assert data["job_title"] == "Backend Python Developer"
        assert data["company"] == "Nusantara Tech"
        assert set(["SKL-01", "SKL-02", "SKL-03", "SKL-08"]).issubset(set(data["extracted_skill_ids"]))

        detail_map = {d["skill_id"]: d for d in data["details"]}
        assert detail_map["SKL-01"]["result_status"] == "Matched"
        assert detail_map["SKL-08"]["result_status"] == "Needs Verification"
        assert detail_map["SKL-02"]["result_status"] == "Missing Gap"

        total = len(data["details"])
        expected_simple = round((1 / total) * 100, 2)
        assert data["simple_coverage_score"] == expected_simple
        assert data["coverage_breakdown"]["simple"]["total_requirements"] == total
    finally:
        client.delete("/api/auth/me", headers=headers)


def test_custom_jd_hybrid_mode_detects_semantic_skills():
    """Menguji mode Hybrid Matching mampu mendeteksi kebutuhan tambahan secara semantik."""
    headers = _create_isolated_user()
    try:
        res = client.post("/api/analysis/custom-jd", headers=headers, json={
            "job_title": "Platform Engineer",
            "job_description": (
                "Build microservice with Python and in-memory caching session storage "
                "using automated testing assertion suites."
            ),
            "method_name": "Hybrid Matching",
        })
        assert res.status_code == 200
        data = res.json()
        assert "SKL-01" in data["extracted_skill_ids"]
        assert len(data["extracted_skill_ids"]) >= 2
    finally:
        client.delete("/api/auth/me", headers=headers)


def test_custom_jd_no_skills_returns_422():
    """Menguji penolakan deskripsi lowongan yang tidak mengandung skill IT kanonis."""
    headers = _create_isolated_user()
    try:
        res = client.post("/api/analysis/custom-jd", headers=headers, json={
            "job_title": "Office Receptionist",
            "job_description": "Menyambut tamu kantor, mengelola jadwal rapat, dan mengarsipkan surat masuk harian.",
            "method_name": "Rule-Based Baseline",
        })
        assert res.status_code == 422
    finally:
        client.delete("/api/auth/me", headers=headers)
