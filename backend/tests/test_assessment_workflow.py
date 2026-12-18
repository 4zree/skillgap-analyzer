import json
import uuid
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.database import SessionLocal
from backend.app.models import SkillTestAttempt

client = TestClient(app)


def _create_user(target_career="Junior Backend Developer"):
    unique = uuid.uuid4().hex[:8]
    email = f"quiz_tester_{unique}@mahasiswa.ac.id"
    password = "QuizPassword2026!"
    reg = client.post("/api/auth/register", json={
        "name": f"Quiz Tester {unique}",
        "email": email,
        "password": password,
        "target_career": target_career,
    })
    assert reg.status_code == 201
    tok = client.post("/api/auth/token", data={"username": email, "password": password})
    assert tok.status_code == 200
    return {"Authorization": f"Bearer {tok.json()['access_token']}"}


def _get_correct_indices(attempt_id: int):
    db = SessionLocal()
    try:
        att = db.query(SkillTestAttempt).filter_by(id=attempt_id).first()
        payload = json.loads(att.questions_payload_json)
        return [int(q["correct_option_index"]) for q in payload]
    finally:
        db.close()


def test_verification_overclaim_drops_tab3_and_tab4_unlocks_retake():
    """
    Alur lengkap Opsi 2 + Anti-Manipulasi:
    1. Klaim FastAPI Level 4 -> Tab 3 awal Matched.
    2. Tes Verifikasi gagal (Level 1) -> Klaim tetap 4, tested_level=1 -> Tab 3 turun ke Needs Verification.
    3. Retake langsung ditolak (403 cooldown).
    4. Selesaikan modul FastAPI di Tab 4 -> TIDAK mem-bypass hasil tes, tetapi membuka kunci retake.
    5. Retake lulus semua -> tested_level=4 -> Tab 3 naik ke Matched!
    """
    headers = _create_user()
    try:
        # 1. Tambah FastAPI Level 4
        r_add = client.post("/api/user-skills", headers=headers, json={
            "skill_input": "FastAPI",
            "self_assessed_level": 4,
        })
        assert r_add.status_code == 201

        a1 = client.post("/api/analysis/run", headers=headers, json={"job_role_id": 1})
        assert a1.status_code == 201
        fastapi_1 = next(d for d in a1.json()["details"] if d["skill_id"] == "SKL-02")
        assert fastapi_1["result_status"] == "Matched"
        assert fastapi_1["claimed_level"] == 4
        assert fastapi_1["tested_level"] is None

        # 2. Mulai Tes Verifikasi (gagal semua jawaban)
        start_v1 = client.post("/api/assessments/SKL-02/start", headers=headers, json={"mode": "verification"})
        assert start_v1.status_code == 201
        v1_data = start_v1.json()
        assert len(v1_data["questions"]) == 4
        # Mode verification TIDAK boleh membocorkan hint
        assert all(q["hint"] is None for q in v1_data["questions"])

        # Endpoint /check ditolak di mode verification
        chk_blocked = client.post(
            f"/api/assessments/attempts/{v1_data['attempt_id']}/check",
            headers=headers,
            json={"question_index": 0, "selected_option_index": 0},
        )
        assert chk_blocked.status_code == 400

        correct_v1 = _get_correct_indices(v1_data["attempt_id"])
        wrong_answers = [(c + 1) % 4 for c in correct_v1]
        sub_v1 = client.post(
            f"/api/assessments/attempts/{v1_data['attempt_id']}/submit",
            headers=headers,
            json={"answers": wrong_answers},
        )
        assert sub_v1.status_code == 200
        sub_v1_data = sub_v1.json()
        assert sub_v1_data["assessed_level"] == 1
        assert sub_v1_data["claimed_level"] == 4
        assert sub_v1_data["new_tested_level"] == 1

        # Pastikan klaim awal tetap 4 di user-skills (Opsi 2)
        skills_res = client.get("/api/user-skills", headers=headers)
        skl02 = next(s for s in skills_res.json() if s["skill_id"] == "SKL-02")
        assert skl02["self_assessed_level"] == 4
        assert skl02["tested_level"] == 1

        # Tab 3 sekarang harus turun menjadi Needs Verification!
        a2 = client.post("/api/analysis/run", headers=headers, json={"job_role_id": 1})
        assert a2.status_code == 201
        fastapi_2 = next(d for d in a2.json()["details"] if d["skill_id"] == "SKL-02")
        assert fastapi_2["result_status"] == "Needs Verification"
        assert fastapi_2["user_level"] == 1
        assert fastapi_2["claimed_level"] == 4
        assert fastapi_2["tested_level"] == 1

        # 3. Cek eligibility & coba retake langsung -> diblokir cooldown (403)
        elig = client.get("/api/assessments/SKL-02/eligibility", headers=headers)
        assert elig.status_code == 200
        assert elig.json()["can_take_verification"] is False

        blocked_retake = client.post("/api/assessments/SKL-02/start", headers=headers, json={"mode": "verification"})
        assert blocked_retake.status_code == 403

        # 4. Tambahkan FastAPI ke Tab 4 & selesaikan modulnya -> membuka kunci retake tanpa bypass
        add_plan = client.post("/api/learning-plans/items?job_role_id=1", headers=headers, json={
            "skill_id": "SKL-02",
            "target_week": 1,
        })
        assert add_plan.status_code == 201
        item_id = add_plan.json()["id"]

        done_plan = client.put(f"/api/learning-plans/items/{item_id}", headers=headers, json={
            "status": "Completed",
            "completion_notes": "Sudah belajar routing & Pydantic FastAPI",
        })
        assert done_plan.status_code == 200
        assert done_plan.json()["retake_unlocked"] is True
        assert done_plan.json()["synced_user_level"] == 1  # Tetap 1 sampai lulus tes ulang!

        # 5. Retake sekarang diizinkan dan mendapat soal baru / dinamis
        elig2 = client.get("/api/assessments/SKL-02/eligibility", headers=headers)
        assert elig2.status_code == 200
        assert elig2.json()["can_take_verification"] is True
        assert elig2.json()["has_roadmap_unlock"] is True

        start_v2 = client.post("/api/assessments/SKL-02/start", headers=headers, json={"mode": "verification"})
        assert start_v2.status_code == 201
        v2_data = start_v2.json()
        v1_qids = {q["question_id"] for q in v1_data["questions"]}
        v2_qids = {q["question_id"] for q in v2_data["questions"]}
        assert v1_qids.isdisjoint(v2_qids)

        correct_v2 = _get_correct_indices(v2_data["attempt_id"])
        sub_v2 = client.post(
            f"/api/assessments/attempts/{v2_data['attempt_id']}/submit",
            headers=headers,
            json={"answers": correct_v2},
        )
        assert sub_v2.status_code == 200
        assert sub_v2.json()["new_tested_level"] == 4

        # Tab 3 sekarang kembali Matched dengan tested_level=4
        a3 = client.post("/api/analysis/run", headers=headers, json={"job_role_id": 1})
        assert a3.status_code == 201
        fastapi_3 = next(d for d in a3.json()["details"] if d["skill_id"] == "SKL-02")
        assert fastapi_3["result_status"] == "Matched"
        assert fastapi_3["tested_level"] == 4
    finally:
        client.delete("/api/auth/me", headers=headers)


def test_practice_mode_guided_check_and_underclaim_elevation():
    """
    1. Mode Latihan menyediakan hint & cek per soal tanpa mengubah Tab 3.
    2. Klaim awal Level 1 yang lulus Tes Verifikasi otomatis naik di Tab 3 menjadi Matched.
    """
    headers = _create_user()
    other_headers = _create_user()
    try:
        # Tambah Python Level 1 (Underclaim)
        assert client.post("/api/user-skills", headers=headers, json={
            "skill_input": "Python",
            "self_assessed_level": 1,
        }).status_code == 201

        # Mulai Mode Latihan
        p_start = client.post("/api/assessments/SKL-01/start", headers=headers, json={"mode": "practice"})
        assert p_start.status_code == 201
        p_data = p_start.json()
        assert all(q["hint"] for q in p_data["questions"])

        # Cek per soal langsung di Mode Latihan
        p_correct = _get_correct_indices(p_data["attempt_id"])
        chk = client.post(
            f"/api/assessments/attempts/{p_data['attempt_id']}/check",
            headers=headers,
            json={"question_index": 0, "selected_option_index": p_correct[0]},
        )
        assert chk.status_code == 200
        assert chk.json()["is_correct"] is True
        assert chk.json()["explanation"]

        # Isolasi IDOR: user lain tidak boleh mengakses attempt user ini
        idor_chk = client.post(
            f"/api/assessments/attempts/{p_data['attempt_id']}/check",
            headers=other_headers,
            json={"question_index": 0, "selected_option_index": 0},
        )
        assert idor_chk.status_code == 404

        # Submit Mode Latihan -> tidak mengubah tested_level di user_skills
        p_sub = client.post(
            f"/api/assessments/attempts/{p_data['attempt_id']}/submit",
            headers=headers,
            json={"answers": p_correct},
        )
        assert p_sub.status_code == 200
        assert p_sub.json()["new_tested_level"] is None

        # Sekarang ikut Tes Verifikasi & lulus semua -> Tab 3 naik dari Needs Verification ke Matched!
        v_start = client.post("/api/assessments/SKL-01/start", headers=headers, json={"mode": "verification"})
        assert v_start.status_code == 201
        v_correct = _get_correct_indices(v_start.json()["attempt_id"])
        v_sub = client.post(
            f"/api/assessments/attempts/{v_start.json()['attempt_id']}/submit",
            headers=headers,
            json={"answers": v_correct},
        )
        assert v_sub.status_code == 200
        assert v_sub.json()["new_tested_level"] == 4

        a_res = client.post("/api/analysis/run", headers=headers, json={"job_role_id": 1})
        assert a_res.status_code == 201
        py_detail = next(d for d in a_res.json()["details"] if d["skill_id"] == "SKL-01")
        assert py_detail["result_status"] == "Matched"
        assert py_detail["claimed_level"] == 1
        assert py_detail["tested_level"] == 4

        hist = client.get("/api/assessments/SKL-01/history", headers=headers)
        assert hist.status_code == 200
        assert len(hist.json()) == 2
    finally:
        client.delete("/api/auth/me", headers=headers)
        client.delete("/api/auth/me", headers=other_headers)
