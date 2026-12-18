import json
import sqlite3
import uuid
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from backend.app.main import app
from backend.app.database import SessionLocal, ensure_schema_migrations
from backend.app.data.micro_lessons import MICRO_LESSONS
from backend.app.models import LearningPlanItem

client = TestClient(app)


def _create_isolated_user():
    unique = uuid.uuid4().hex[:8]
    email = f"lesson_tester_{unique}@mahasiswa.ac.id"
    password = "LessonPass2026!"
    reg = client.post("/api/auth/register", json={
        "name": f"Lesson Tester {unique}",
        "email": email,
        "password": password,
        "target_career": "Junior Backend Developer",
    })
    assert reg.status_code == 201
    tok = client.post("/api/auth/token", data={"username": email, "password": password})
    assert tok.status_code == 200
    return {"Authorization": f"Bearer {tok.json()['access_token']}"}


def test_all_29_skills_have_micro_lessons():
    expected = {f"SKL-{i:02d}" for i in range(1, 30)}
    assert set(MICRO_LESSONS.keys()) == expected
    for sid, item in MICRO_LESSONS.items():
        assert len(item["title"]) >= 8
        assert len(item["summary"]) >= 20
        assert len(item["key_concepts"]) >= 2
        assert len(item["common_pitfalls"]) >= 1
        assert item["wiki_title_en"]


def test_lesson_endpoint_wikimedia_and_checkpoint_proof_of_learning_gate(monkeypatch):
    """
    Memastikan:
    1. GET /lesson mengembalikan Micro-Lesson, LearningResource resmi, Wikimedia summary (mock), dan 3 soal checkpoint.
    2. PUT status='Completed' dengan require_learning_proof=True ditolak (403) sebelum lulus Checkpoint.
    3. Checkpoint gagal (0/3) tidak meluluskan; Checkpoint lulus (3/3) otomatis set Completed & buka retake Tab 1.
    """
    async def _fake_wiki(skill_id: str, skill_name: str):
        return {
            "title": skill_name,
            "extract": f"{skill_name} adalah teknologi inti dalam pengembangan sistem modern.",
            "language": "ID",
            "url": f"https://id.wikipedia.org/wiki/{skill_name}",
            "source": "Wikimedia REST API (id.wikipedia.org)",
        }

    monkeypatch.setattr("backend.app.routes.learning_plans.fetch_wikipedia_summary", _fake_wiki)

    headers = _create_isolated_user()
    try:
        # Buat user_skill FastAPI yang gagal Tes Verifikasi (tested_level=1)
        assert client.post("/api/user-skills", headers=headers, json={
            "skill_input": "FastAPI",
            "self_assessed_level": 4,
        }).status_code == 201

        start_v = client.post("/api/assessments/SKL-02/start", headers=headers, json={"mode": "verification"})
        assert start_v.status_code == 201
        att_id = start_v.json()["attempt_id"]
        # Paksa gagal via DB payload supaya deterministik
        db = SessionLocal()
        try:
            from backend.app.models import SkillTestAttempt
            att = db.query(SkillTestAttempt).filter_by(id=att_id).first()
            payload = json.loads(att.questions_payload_json)
            wrong = [(int(q["correct_option_index"]) + 1) % 4 for q in payload]
        finally:
            db.close()

        assert client.post(
            f"/api/assessments/attempts/{att_id}/submit",
            headers=headers,
            json={"answers": wrong},
        ).status_code == 200

        # Tambahkan FastAPI ke Tab 4
        add_item = client.post("/api/learning-plans/items?job_role_id=1", headers=headers, json={
            "skill_id": "SKL-02",
            "target_week": 1,
        })
        assert add_item.status_code == 201
        item_id = add_item.json()["id"]
        assert add_item.json()["checkpoint_passed"] is False

        # Coba langsung Completed dengan require_learning_proof=True -> ditolak 403!
        blocked_done = client.put(f"/api/learning-plans/items/{item_id}", headers=headers, json={
            "status": "Completed",
            "require_learning_proof": True,
        })
        assert blocked_done.status_code == 403

        # Buka GET /lesson -> dapat Micro-Lesson + Wikipedia + 3 soal checkpoint
        lesson_res = client.get(f"/api/learning-plans/items/{item_id}/lesson", headers=headers)
        assert lesson_res.status_code == 200
        lesson_data = lesson_res.json()
        assert lesson_data["skill_id"] == "SKL-02"
        assert lesson_data["wikipedia"]["source"].startswith("Wikimedia REST API")
        assert len(lesson_data["checkpoint_questions"]) == 3
        assert all(q["hint"] for q in lesson_data["checkpoint_questions"])

        # Ambil kunci dari checkpoint_payload_json untuk simulasi gagal vs lulus
        db = SessionLocal()
        try:
            db_item = db.query(LearningPlanItem).filter_by(id=item_id).first()
            cp_qs = json.loads(db_item.checkpoint_payload_json)
            cp_correct = [int(q["correct_option_index"]) for q in cp_qs]
        finally:
            db.close()

        # Simulasi Checkpoint gagal (0/3 benar)
        cp_wrong = [(c + 1) % 4 for c in cp_correct]
        fail_res = client.post(
            f"/api/learning-plans/items/{item_id}/checkpoint",
            headers=headers,
            json={"answers": cp_wrong},
        )
        assert fail_res.status_code == 200
        assert fail_res.json()["passed"] is False
        assert fail_res.json()["item_status"] == "In Progress"
        assert fail_res.json()["retake_unlocked"] is False

        # Simulasi Checkpoint lulus (3/3 benar) -> otomatis Completed & buka kunci retake!
        pass_res = client.post(
            f"/api/learning-plans/items/{item_id}/checkpoint",
            headers=headers,
            json={"answers": cp_correct},
        )
        assert pass_res.status_code == 200
        pass_data = pass_res.json()
        assert pass_data["passed"] is True
        assert pass_data["item_status"] == "Completed"
        assert pass_data["retake_unlocked"] is True
        assert pass_data["synced_user_level"] == 1  # Tetap anti-bypass sampai lulus Tes Verifikasi!

        # Pastikan eligibility Tab 1 sekarang terbuka kembali
        elig = client.get("/api/assessments/SKL-02/eligibility", headers=headers)
        assert elig.status_code == 200
        assert elig.json()["can_take_verification"] is True
        assert elig.json()["has_roadmap_unlock"] is True
    finally:
        client.delete("/api/auth/me", headers=headers)


def test_legacy_migration_adds_checkpoint_columns_to_learning_plan_items(tmp_path):
    db_file = tmp_path / "legacy_lp.db"
    conn = sqlite3.connect(db_file)
    conn.execute("CREATE TABLE learning_plan_items (id INTEGER PRIMARY KEY, learning_plan_id INTEGER, skill_id TEXT, status TEXT)")
    conn.commit()
    conn.close()

    eng = create_engine(f"sqlite:///{db_file}")
    ensure_schema_migrations(eng)

    with eng.connect() as c:
        cols = {r[1] for r in c.execute(text("PRAGMA table_info(learning_plan_items)")).fetchall()}
    assert {"checkpoint_passed", "checkpoint_score", "checkpoint_passed_at", "checkpoint_payload_json"}.issubset(cols)
