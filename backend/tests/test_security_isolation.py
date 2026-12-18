import uuid
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.config import settings
from backend.app.engine.gap_analyzer import evaluate_skill_gap

client = TestClient(app)


def _register_and_get_token(prefix: str):
    unique = uuid.uuid4().hex[:8]
    email = f"{prefix}_{unique}@mahasiswa.ac.id"
    password = "StrongPassword2026!"
    reg = client.post("/api/auth/register", json={
        "name": f"User {prefix} {unique}",
        "email": email,
        "password": password,
        "target_career": "Junior Backend Developer",
    })
    assert reg.status_code == 201
    user_data = reg.json()

    tok_res = client.post("/api/auth/token", data={
        "username": email,
        "password": password,
    })
    assert tok_res.status_code == 200
    token = tok_res.json()["access_token"]
    return user_data, {"Authorization": f"Bearer {token}"}


def test_multi_user_jwt_isolation_across_core_routes():
    """
    Memastikan dua pengguna berbeda dengan Bearer JWT masing-masing memiliki data
    user-skills, analysis, learning-plans, dan neo4j yang terisolasi sepenuhnya.
    """
    user_a, headers_a = _register_and_get_token("isol_a")
    user_b, headers_b = _register_and_get_token("isol_b")

    try:
        # User A menambahkan Docker (SKL-08) level 3
        res_a_add = client.post("/api/user-skills", headers=headers_a, json={
            "skill_input": "Docker",
            "self_assessed_level": 3,
            "evidence_url": "https://github.com/usera/docker-demo",
        })
        assert res_a_add.status_code == 201

        # User B belum menambahkan skill apapun -> harus kosong (tidak bocor dari Rian atau User A)
        res_b_skills = client.get("/api/user-skills", headers=headers_b)
        assert res_b_skills.status_code == 200
        assert res_b_skills.json() == []

        # User A hanya melihat 1 skill miliknya
        res_a_skills = client.get("/api/user-skills", headers=headers_a)
        assert res_a_skills.status_code == 200
        assert len(res_a_skills.json()) == 1
        assert res_a_skills.json()[0]["skill_id"] == "SKL-08"

        # Analysis run untuk User B harus 0% matched, sedangkan User A > 0%
        res_b_analysis = client.post("/api/analysis/run", headers=headers_b, json={"job_role_id": 1})
        assert res_b_analysis.status_code == 201
        assert res_b_analysis.json()["total_matched_skills"] == 0

        res_a_analysis = client.post("/api/analysis/run", headers=headers_a, json={"job_role_id": 1})
        assert res_a_analysis.status_code == 201
        assert res_a_analysis.json()["total_matched_skills"] == 1

        # Neo4j queries endpoint harus menggunakan user_id sesuai token
        res_neo_b = client.get("/api/neo4j/queries?role_id=1", headers=headers_b)
        assert res_neo_b.status_code == 200
        assert res_neo_b.json()["user_id"] == user_b["id"]

        # Learning plan isolation: item User A tidak bisa diubah oleh User B
        item_res = client.post("/api/learning-plans/items?job_role_id=1", headers=headers_a, json={
            "skill_id": "SKL-01",
            "target_week": 1,
        })
        assert item_res.status_code == 201
        item_id = item_res.json()["id"]

        cross_update = client.put(f"/api/learning-plans/items/{item_id}", headers=headers_b, json={
            "status": "Completed",
        })
        assert cross_update.status_code == 404
    finally:
        client.delete("/api/auth/me", headers=headers_a)
        client.delete("/api/auth/me", headers=headers_b)


def test_idor_blocked_when_authenticated_with_jwt():
    """Memastikan user bertoken tidak bisa membaca atau menghapus akun user lain lewat query user_id."""
    user_a, headers_a = _register_and_get_token("idor_a")
    user_b, headers_b = _register_and_get_token("idor_b")

    try:
        res_get = client.get(f"/api/auth/me?user_id={user_b['id']}", headers=headers_a)
        assert res_get.status_code == 403

        res_del = client.delete(f"/api/auth/me?user_id={user_b['id']}", headers=headers_a)
        assert res_del.status_code == 403

        # Pastikan akun User B masih ada dan tetap bisa diakses
        res_b_me = client.get("/api/auth/me", headers=headers_b)
        assert res_b_me.status_code == 200
        assert res_b_me.json()["id"] == user_b["id"]
    finally:
        client.delete("/api/auth/me", headers=headers_a)
        client.delete("/api/auth/me", headers=headers_b)


def test_strict_auth_mode_rejects_anonymous_requests(monkeypatch):
    """Memastikan STRICT_AUTH=true menolak akses tanpa Bearer JWT dengan 401."""
    monkeypatch.setattr(settings, "STRICT_AUTH", True)

    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/user-skills").status_code == 401
    assert client.post("/api/analysis/run", json={"job_role_id": 1}).status_code == 401
    assert client.delete("/api/auth/me?user_id=1").status_code == 401


def test_gap_analyzer_verification_status_and_semantic_hints():
    """Memastikan verification_status dan Semantic hint terintegrasi di GapAnalyzer."""
    required = [
        {"skill_id": "SKL-01", "canonical_name": "Python", "importance_type": "Mandatory", "weight": 2},
        {"skill_id": "SKL-08", "canonical_name": "Docker", "importance_type": "Preferred", "weight": 1},
    ]
    user_skills = [
        {
            "skill_id": "SKL-01",
            "self_assessed_level": 3,
            "evidence_url": "https://github.com/user/py-app",
            "verification_status": "Verified",
            "experience_notes": "Membangun microservice dalam container dockerfile dan docker-compose untuk deployment",
        }
    ]
    res = evaluate_skill_gap(required, user_skills, method_name="Hybrid Matching")
    detail_map = {d.skill_id: d for d in res.details}

    assert detail_map["SKL-01"].verification_status == "Verified"
    assert "terverifikasi bukti github" in detail_map["SKL-01"].explanation.lower()
    assert res.coverage_breakdown["verified_matched_skills"] == 1
    assert res.coverage_breakdown["evidence_backed_matched_skills"] == 1
    assert "petunjuk semantik" in detail_map["SKL-08"].explanation.lower()


def test_default_demo_account_protected_from_deletion_and_uses_real_pbkdf2():
    """Memastikan akun demo bawaan diproteksi dari penghapusan dan login memakai PBKDF2 murni."""
    from backend.app.security import verify_password

    # Fallback mockhash lama tidak boleh lagi diterima
    assert verify_password("password123", "pbkdf2_sha256$mockhash$secure") is False

    # Login akun demo tetap berhasil dengan hash PBKDF2 yang di-seed
    tok_res = client.post("/api/auth/token", data={
        "username": settings.DEFAULT_USER_EMAIL,
        "password": "password123",
    })
    assert tok_res.status_code == 200
    demo_headers = {"Authorization": f"Bearer {tok_res.json()['access_token']}"}

    # Penghapusan akun demo bawaan harus ditolak dengan 403
    del_res = client.delete("/api/auth/me", headers=demo_headers)
    assert del_res.status_code == 403
    assert "diproteksi" in del_res.json()["detail"].lower()
