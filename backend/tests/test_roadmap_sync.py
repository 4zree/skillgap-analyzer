import uuid
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def _create_isolated_user():
    unique = uuid.uuid4().hex[:8]
    email = f"roadmap_sync_{unique}@mahasiswa.ac.id"
    password = "PasswordSync2026!"
    reg = client.post("/api/auth/register", json={
        "name": f"Roadmap Tester {unique}",
        "email": email,
        "password": password,
        "target_career": "Junior Frontend Developer",
    })
    assert reg.status_code == 201
    tok = client.post("/api/auth/token", data={"username": email, "password": password})
    assert tok.status_code == 200
    return {"Authorization": f"Bearer {tok.json()['access_token']}"}


def test_roadmap_completed_syncs_to_user_skills_and_analysis():
    """
    Memastikan mengubah status item roadmap menjadi 'Completed' otomatis
    menambahkan/menaikkan skill ke Level 2 di user_skills dan memperbarui skor Tab 3.
    """
    headers = _create_isolated_user()
    try:
        # 1. Jalankan analisis awal untuk Frontend (role_id=2) -> masih 0%
        before = client.post("/api/analysis/run", headers=headers, json={"job_role_id": 2})
        assert before.status_code == 201
        assert before.json()["total_matched_skills"] == 0

        # 2. Tambahkan HTML5 (SKL-13) ke roadmap
        add_item = client.post("/api/learning-plans/items?job_role_id=2", headers=headers, json={
            "skill_id": "SKL-13",
            "target_week": 1,
        })
        assert add_item.status_code == 201
        item_id = add_item.json()["id"]

        # 3. Ubah status ke Completed -> harus tersinkron ke profil Level 2
        upd = client.put(f"/api/learning-plans/items/{item_id}", headers=headers, json={
            "status": "Completed",
            "evidence_url": "https://github.com/student/html5-landing",
        })
        assert upd.status_code == 200
        upd_data = upd.json()
        assert upd_data["status"] == "Completed"
        assert upd_data["profile_synced"] is True
        assert upd_data["synced_user_level"] == 2

        # 4. Pastikan user_skills sekarang mencatat SKL-13 Level 2 (Evidence-Backed)
        skills_res = client.get("/api/user-skills", headers=headers)
        assert skills_res.status_code == 200
        skl13 = next(s for s in skills_res.json() if s["skill_id"] == "SKL-13")
        assert skl13["self_assessed_level"] == 2
        assert skl13["verification_status"] == "Evidence-Backed"

        # 5. Jalankan analisis lagi -> SKL-13 harus berstatus Matched
        after = client.post("/api/analysis/run", headers=headers, json={"job_role_id": 2})
        assert after.status_code == 201
        after_data = after.json()
        assert after_data["total_matched_skills"] == 1
        assert after_data["simple_coverage_score"] > 0
        skl13_detail = next(d for d in after_data["details"] if d["skill_id"] == "SKL-13")
        assert skl13_detail["result_status"] == "Matched"
    finally:
        client.delete("/api/auth/me", headers=headers)


def test_roadmap_completed_preserves_higher_existing_level():
    """Memastikan sinkronisasi Completed tidak menurunkan level skill yang sudah >= 3."""
    headers = _create_isolated_user()
    try:
        assert client.post("/api/user-skills", headers=headers, json={
            "skill_input": "JavaScript",
            "self_assessed_level": 3,
        }).status_code == 201

        add_item = client.post("/api/learning-plans/items?job_role_id=2", headers=headers, json={
            "skill_id": "SKL-15",
            "target_week": 1,
        })
        assert add_item.status_code == 201
        item_id = add_item.json()["id"]

        upd = client.put(f"/api/learning-plans/items/{item_id}", headers=headers, json={
            "status": "Completed",
        })
        assert upd.status_code == 200
        assert upd.json()["synced_user_level"] == 3
    finally:
        client.delete("/api/auth/me", headers=headers)
