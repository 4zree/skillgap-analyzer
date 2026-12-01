import uuid
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def _create_isolated_user():
    unique = uuid.uuid4().hex[:8]
    email = f"ux_metrics_{unique}@mahasiswa.ac.id"
    password = "PasswordUX2026!"
    reg = client.post("/api/auth/register", json={
        "name": f"UX Tester {unique}",
        "email": email,
        "password": password,
        "target_career": "Junior Backend Developer",
    })
    assert reg.status_code == 201
    tok = client.post("/api/auth/token", data={"username": email, "password": password})
    assert tok.status_code == 200
    return {"Authorization": f"Bearer {tok.json()['access_token']}"}


def test_analysis_progress_delta_across_runs():
    """Menguji perhitungan simple_delta dan weighted_delta antar eksekusi analisis berurutan."""
    headers = _create_isolated_user()
    try:
        # Run 1: belum ada skill -> delta None
        r1 = client.post("/api/analysis/run", headers=headers, json={"job_role_id": 1})
        assert r1.status_code == 201
        d1 = r1.json()
        assert d1["simple_coverage_score"] == 0.0
        assert d1["previous_simple_score"] is None
        assert d1["simple_delta"] is None
        assert d1["weighted_delta"] is None

        # Tambahkan Python (SKL-01, Mandatory w=2) level 3
        assert client.post("/api/user-skills", headers=headers, json={
            "skill_input": "Python",
            "self_assessed_level": 3,
        }).status_code == 201

        # Run 2: delta harus positif
        r2 = client.post("/api/analysis/run", headers=headers, json={"job_role_id": 1})
        assert r2.status_code == 201
        d2 = r2.json()
        assert d2["previous_simple_score"] == 0.0
        assert d2["previous_weighted_score"] == 0.0
        assert d2["simple_delta"] == round(1 / 12 * 100, 2)
        assert d2["weighted_delta"] == round(2 / 20 * 100, 2)

        # GET /latest juga harus mengembalikan delta yang sama
        latest = client.get("/api/analysis/latest?job_role_id=1", headers=headers)
        assert latest.status_code == 200
        assert latest.json()["weighted_delta"] == d2["weighted_delta"]
    finally:
        client.delete("/api/auth/me", headers=headers)


def test_cross_role_fit_endpoint():
    """Menguji ringkasan kecocokan lintas peran untuk Career Fit Preview."""
    headers = _create_isolated_user()
    try:
        # Tambahkan React.js (SKL-16, wajib untuk Frontend role_id=2)
        assert client.post("/api/user-skills", headers=headers, json={
            "skill_input": "React",
            "self_assessed_level": 3,
        }).status_code == 201

        res = client.get("/api/analysis/cross-role-fit", headers=headers)
        assert res.status_code == 200
        items = res.json()
        assert len(items) == 3

        by_id = {item["job_role_id"]: item for item in items}
        assert by_id[1]["weighted_coverage_score"] == 0.0
        assert by_id[2]["weighted_coverage_score"] > 0.0
        assert by_id[2]["total_matched_skills"] == 1
        assert by_id[2]["total_required_skills"] == 10
    finally:
        client.delete("/api/auth/me", headers=headers)
